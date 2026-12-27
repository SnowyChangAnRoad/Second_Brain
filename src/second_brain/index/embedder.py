"""M2.3 本地 embedding 适配层：模型加载、批量编码、sqlite-vec 写入与向量检索。

设计要点：
- 模型加载只发生在本模块；数据库、分块器与测试都不直接初始化模型。
- 生产入口 `create_embedder()`；离线测试使用显式 `fake=True` 的确定性 fake。
- `chunk_vec_map` 是唯一业务映射（`vec_rowid` 只是 sqlite-vec 的内部 rowid）。
- 所有向量读写与查询都保留 `visibility`，默认 scope 为 `public`。
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from second_brain.index import db, fts
from second_brain.models import Scope, VaultDocument

DEFAULT_MODEL_NAME = "BAAI/bge-small-zh-v1.5"
DEFAULT_DIMENSION = 512
DEFAULT_BATCH_SIZE = 16
MODEL_DIMENSIONS: dict[str, int] = {
    "BAAI/bge-small-zh-v1.5": 512,
    "BAAI/bge-m3": 1024,
}

_VEC_DIM_RE = re.compile(r"embedding\s+float\[(\d+)\]")


class EmbeddingError(RuntimeError):
    """embedding 模型、维度或向量内容不合法。"""


@runtime_checkable
class Embedder(Protocol):
    """embedding 适配接口；实现必须保证输出顺序与输入顺序一致。"""

    @property
    def model_name(self) -> str: ...

    @property
    def dimension(self) -> int: ...

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]: ...


# ---------------------------------------------------------------------------
# Fake embedder（仅离线测试 / 离线验收使用，绝不是生产默认实现）
# ---------------------------------------------------------------------------


class FakeEmbedder:
    """确定性 fake embedder：同一文本恒得同一向量，不同文本向量不同。"""

    def __init__(
        self,
        model_name: str = DEFAULT_MODEL_NAME,
        dimension: int = DEFAULT_DIMENSION,
    ) -> None:
        if dimension <= 0:
            raise ValueError("dimension must be positive")
        self._model_name = model_name
        self._dimension = dimension

    @property
    def model_name(self) -> str:
        return self._model_name

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        return [self._vector(text) for text in texts]

    def _vector(self, text: str) -> list[float]:
        seed = hashlib.sha256(f"{self._model_name}\x00{text}".encode()).digest()
        values: list[float] = []
        counter = 0
        while len(values) < self._dimension:
            block = hashlib.sha256(seed + counter.to_bytes(4, "big")).digest()
            values.extend(round(byte / 127.5 - 1.0, 6) for byte in block)
            counter += 1
        return values[: self._dimension]


# ---------------------------------------------------------------------------
# 真实本地模型
# ---------------------------------------------------------------------------


class SentenceTransformerEmbedder:
    """基于 sentence-transformers 的本地模型封装（懒加载，单例复用）。"""

    def __init__(
        self,
        model_name: str = DEFAULT_MODEL_NAME,
        *,
        dimension: int | None = None,
        device: str | None = None,
        batch_size: int = DEFAULT_BATCH_SIZE,
        local_files_only: bool = True,
    ) -> None:
        resolved = dimension if dimension is not None else MODEL_DIMENSIONS.get(model_name)
        if resolved is None:
            raise EmbeddingError(
                f"未知模型 '{model_name}'：请显式传入 dimension，或在 MODEL_DIMENSIONS 中登记"
            )
        if resolved <= 0:
            raise ValueError("dimension must be positive")
        self._model_name = model_name
        self._dimension = resolved
        self._device = device
        self._batch_size = max(1, batch_size)
        self._local_files_only = local_files_only
        self._model: Any | None = None

    @property
    def model_name(self) -> str:
        return self._model_name

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def device(self) -> str:
        """实际使用的设备：显式指定优先，否则 GPU 可用时用 cuda，否则 CPU。"""
        if self._device:
            return self._device
        try:
            import torch
        except ImportError:
            return "cpu"
        return "cuda" if torch.cuda.is_available() else "cpu"

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        model = self._ensure_model()
        try:
            matrix = model.encode(
                list(texts),
                batch_size=self._batch_size,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=False,
            )
        except Exception as exc:  # 模型推理失败必须显式暴露，不能伪造向量。
            raise EmbeddingError(f"本地模型 {self._model_name} 编码失败: {exc}") from exc
        vectors = [[float(value) for value in row] for row in matrix]
        validate_vectors(self, vectors, expected_count=len(texts))
        return vectors

    def _ensure_model(self):
        if self._model is not None:
            return self._model
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise EmbeddingError(
                "未安装 sentence-transformers；请安装可选依赖 embed-gpu 或 embed-cpu"
            ) from exc
        device = self.device
        try:
            model = SentenceTransformer(
                self._model_name,
                device=device,
                local_files_only=self._local_files_only,
            )
        except Exception as exc:
            raise EmbeddingError(
                f"加载本地模型 {self._model_name} 失败（device={device}，"
                f"local_files_only={self._local_files_only}）: {exc}"
            ) from exc
        actual = model.get_sentence_embedding_dimension()
        if actual is not None and int(actual) != self._dimension:
            raise EmbeddingError(
                f"模型 {self._model_name} 实际维度 {actual} 与配置维度 {self._dimension} 不一致"
            )
        self._model = model
        return model


def create_embedder(
    model_name: str = DEFAULT_MODEL_NAME,
    *,
    dimension: int | None = None,
    fake: bool = False,
    device: str | None = None,
    batch_size: int = DEFAULT_BATCH_SIZE,
    local_files_only: bool = True,
) -> Embedder:
    """生产/测试统一入口：`fake=True` 才会返回确定性 fake embedder。"""
    if fake:
        resolved = dimension if dimension is not None else MODEL_DIMENSIONS.get(model_name)
        if resolved is None:
            resolved = DEFAULT_DIMENSION
        return FakeEmbedder(model_name=model_name, dimension=resolved)
    return SentenceTransformerEmbedder(
        model_name,
        dimension=dimension,
        device=device,
        batch_size=batch_size,
        local_files_only=local_files_only,
    )


# ---------------------------------------------------------------------------
# 向量校验与序列化
# ---------------------------------------------------------------------------


def validate_vectors(
    embedder: Embedder,
    vectors: Sequence[Sequence[float]],
    *,
    expected_count: int | None = None,
) -> None:
    """校验数量、维度与数值有限性；不符合契约立即失败。"""
    if expected_count is not None and len(vectors) != expected_count:
        raise EmbeddingError(f"向量数量 {len(vectors)} 与输入数量 {expected_count} 不一致")
    for index, vector in enumerate(vectors):
        if len(vector) != embedder.dimension:
            raise EmbeddingError(
                f"第 {index} 条向量维度 {len(vector)} 与模型 {embedder.model_name} "
                f"维度 {embedder.dimension} 不一致"
            )
        if not all(math.isfinite(float(value)) for value in vector):
            raise EmbeddingError(f"第 {index} 条向量包含非有限数值")


def _to_sql_vector(vector: Sequence[float]) -> str:
    return json.dumps([float(value) for value in vector], ensure_ascii=False)


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# meta 与模型一致性
# ---------------------------------------------------------------------------


def _meta_get(conn: sqlite3.Connection, key: str) -> str | None:
    row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    return row["value"] if row is not None else None


def _meta_set(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        "INSERT INTO meta (key, value, updated_at) VALUES (?, ?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
        (key, value, _now()),
    )


def _vec_table_dimension(conn: sqlite3.Connection) -> int:
    row = conn.execute("SELECT sql FROM sqlite_master WHERE name = 'vec_chunks'").fetchone()
    match = _VEC_DIM_RE.search(row["sql"] or "") if row is not None else None
    if match is None:
        raise EmbeddingError("无法从 sqlite_master 解析 vec_chunks 维度，请用 init_db() 初始化")
    return int(match.group(1))


def ensure_model_meta(conn: sqlite3.Connection, embedder: Embedder) -> None:
    """校验 vec 表维度与已存模型；拒绝混用不同模型，并记录当前模型信息。"""
    table_dim = _vec_table_dimension(conn)
    if table_dim != embedder.dimension:
        raise EmbeddingError(
            f"vec_chunks 维度 {table_dim} 与模型 {embedder.model_name} 维度 "
            f"{embedder.dimension} 不一致；请用 init_db(dimension={embedder.dimension}) 重建索引"
        )

    stored_model = _meta_get(conn, "embedding_model")
    stored_dim = _meta_get(conn, "embedding_dim")
    if stored_model is not None and stored_model != embedder.model_name:
        existing = conn.execute("SELECT count(*) AS n FROM chunk_vec_map").fetchone()["n"]
        if existing:
            raise EmbeddingError(
                f"数据库已有 {existing} 条 {stored_model} 向量，拒绝混用 {embedder.model_name}；"
                "请删除 data/brain.db 后全量重建"
            )
    if stored_dim is not None and stored_dim != str(embedder.dimension):
        raise EmbeddingError(
            f"数据库记录的 embedding_dim={stored_dim} 与当前维度 {embedder.dimension} 不一致"
        )

    if stored_model != embedder.model_name or stored_dim != str(embedder.dimension):
        with conn:
            _meta_set(conn, "embedding_model", embedder.model_name)
            _meta_set(conn, "embedding_dim", str(embedder.dimension))


# ---------------------------------------------------------------------------
# 向量写入
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _ChunkRow:
    chunk_id: str
    doc_id: str
    content: str
    content_hash: str
    visibility: str


@dataclass(frozen=True)
class _VectorRef:
    """重建 chunks 前捕获的旧映射，用于正文未变时复用已有向量。"""

    chunk_id: str
    content_hash: str
    vec_rowid: int
    updated_at: str


def _load_chunks(conn: sqlite3.Connection, doc_id: str) -> list[_ChunkRow]:
    rows = conn.execute(
        "SELECT chunk_id, doc_id, content, content_hash, visibility FROM chunks "
        "WHERE doc_id = ? ORDER BY chunk_index",
        (doc_id,),
    ).fetchall()
    return [
        _ChunkRow(
            chunk_id=row["chunk_id"],
            doc_id=row["doc_id"],
            content=row["content"],
            content_hash=row["content_hash"],
            visibility=row["visibility"],
        )
        for row in rows
    ]


def _load_reusable(
    conn: sqlite3.Connection, doc_id: str, model_name: str
) -> dict[str, _VectorRef]:
    rows = conn.execute(
        "SELECT m.chunk_id, m.vec_rowid, m.updated_at, c.content_hash "
        "FROM chunk_vec_map m JOIN chunks c ON c.chunk_id = m.chunk_id "
        "WHERE m.doc_id = ? AND m.model_name = ?",
        (doc_id, model_name),
    ).fetchall()
    return {
        row["chunk_id"]: _VectorRef(
            chunk_id=row["chunk_id"],
            content_hash=row["content_hash"],
            vec_rowid=int(row["vec_rowid"]),
            updated_at=row["updated_at"],
        )
        for row in rows
    }


def _load_mapped_rowids(conn: sqlite3.Connection, doc_id: str, model_name: str) -> set[int]:
    rows = conn.execute(
        "SELECT vec_rowid FROM chunk_vec_map WHERE doc_id = ? AND model_name = ?",
        (doc_id, model_name),
    ).fetchall()
    return {int(row["vec_rowid"]) for row in rows}


def _vec_rowids(conn: sqlite3.Connection) -> set[int]:
    return {int(row["rowid"]) for row in conn.execute("SELECT rowid FROM vec_chunks")}


def iter_batches(items: Sequence[Any], batch_size: int) -> Iterator[Sequence[Any]]:
    """按固定大小切分序列，保持原始顺序。"""
    size = max(1, batch_size)
    for start in range(0, len(items), size):
        yield items[start : start + size]


def _chunk_embeddings(
    embedder: Embedder,
    pending: Sequence[_ChunkRow],
    *,
    batch_size: int,
) -> Iterator[list[tuple[_ChunkRow, list[float]]]]:
    """小批量编码，逐批产出且批内顺序与 `pending` 顺序严格一致。"""
    for batch in iter_batches(pending, batch_size):
        vectors = embedder.embed_texts([chunk.content for chunk in batch])
        validate_vectors(embedder, vectors, expected_count=len(batch))
        yield list(zip(batch, vectors, strict=True))


def _write_vectors(
    conn: sqlite3.Connection,
    embedder: Embedder,
    batch: Sequence[tuple[_ChunkRow, list[float]]],
) -> int:
    """写入一批 (chunk, vector)：先取 vec_rowid 映射，再写向量。"""
    written = 0
    with conn:
        for chunk, vector in batch:
            cursor = conn.execute(
                "INSERT INTO chunk_vec_map (chunk_id, doc_id, visibility, model_name, updated_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (chunk.chunk_id, chunk.doc_id, chunk.visibility, embedder.model_name, _now()),
            )
            vec_rowid = int(cursor.lastrowid)
            conn.execute(
                "INSERT INTO vec_chunks (rowid, embedding) VALUES (?, ?)",
                (vec_rowid, _to_sql_vector(vector)),
            )
            conn.execute(
                "UPDATE chunks SET embedded_at = ? WHERE chunk_id = ?",
                (_now(), chunk.chunk_id),
            )
            written += 1
    return written


def _sync_vectors(
    conn: sqlite3.Connection,
    doc_id: str,
    embedder: Embedder,
    *,
    reusable: dict[str, _VectorRef],
    batch_size: int,
) -> dict[str, int]:
    chunks = _load_chunks(conn, doc_id)
    mapped = _load_mapped_rowids(conn, doc_id, embedder.model_name)
    counts = {"embedded": 0, "skipped": 0, "reused": 0, "removed": 0}
    pending: list[_ChunkRow] = []
    kept_rowids: set[int] = set()

    with conn:
        # 1. 正文未变的 chunk 复用旧向量（chunks 被重建导致映射被外键级联删除）。
        for chunk in chunks:
            ref = reusable.get(chunk.chunk_id)
            if ref is not None and ref.content_hash == chunk.content_hash:
                kept_rowids.add(ref.vec_rowid)
                if ref.vec_rowid in mapped:
                    counts["skipped"] += 1
                    continue
                conn.execute(
                    "INSERT OR REPLACE INTO chunk_vec_map "
                    "(vec_rowid, chunk_id, doc_id, visibility, model_name, updated_at) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        ref.vec_rowid,
                        chunk.chunk_id,
                        doc_id,
                        chunk.visibility,
                        embedder.model_name,
                        ref.updated_at,
                    ),
                )
                counts["reused"] += 1
                continue
            if chunk.chunk_id in mapped:
                counts["skipped"] += 1
                continue
            pending.append(chunk)

        # 2. 正文变化或 chunk 被删除时清理旧向量，避免孤儿向量。
        stale = [
            ref.vec_rowid
            for ref in reusable.values()
            if ref.vec_rowid not in kept_rowids and ref.vec_rowid not in mapped
        ]
        if stale:
            conn.executemany("DELETE FROM vec_chunks WHERE rowid = ?", [(r,) for r in stale])
            counts["removed"] += len(stale)

    # 3. 小批量编码并写入；每批事务独立，避免推理期间长时间持有写锁。
    for batch in _chunk_embeddings(embedder, pending, batch_size=batch_size):
        counts["embedded"] += _write_vectors(conn, embedder, batch)

    return counts


def sync_document(
    conn: sqlite3.Connection,
    doc: VaultDocument,
    embedder: Embedder,
    *,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> dict[str, int]:
    """同步单个文档的 pages/chunks/FTS 与向量，返回动作计数。

    `fts.sync_document()` 会重建 chunks（外键级联清空旧映射），因此先捕获
    旧映射，再在正文未变时恢复，避免仅元数据变化就重新向量化。
    """
    doc_id = doc.frontmatter.id
    ensure_model_meta(conn, embedder)
    reusable = _load_reusable(conn, doc_id, embedder.model_name)
    counts = {"insert": 0, "update": 0, "skip": 0}
    counts[fts.sync_document(conn, doc)] = 1
    counts.update(
        _sync_vectors(conn, doc_id, embedder, reusable=reusable, batch_size=batch_size)
    )
    return counts


def sync_document_vectors(
    conn: sqlite3.Connection,
    doc_id: str,
    embedder: Embedder,
    *,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> dict[str, int]:
    """仅同步已入库文档的向量（chunks 必须先由 FTS 层写入）。"""
    ensure_model_meta(conn, embedder)
    return _sync_vectors(
        conn, doc_id, embedder, reusable=_load_reusable(conn, doc_id, embedder.model_name),
        batch_size=batch_size,
    )


def sync_vault(
    conn: sqlite3.Connection,
    vault_root: Path | str,
    embedder: Embedder,
    *,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> dict[str, int]:
    """全量同步 Vault 到 pages/chunks/FTS/向量，并在结尾清扫孤儿向量。"""
    totals = {
        "insert": 0,
        "update": 0,
        "skip": 0,
        "embedded": 0,
        "skipped_vectors": 0,
        "reused": 0,
        "removed": 0,
        "orphan_vectors": 0,
    }
    for doc in db.load_vault_documents(vault_root):
        counts = sync_document(conn, doc, embedder, batch_size=batch_size)
        for key in ("insert", "update", "skip", "reused", "removed"):
            totals[key] += counts.get(key, 0)
        totals["embedded"] += counts.get("embedded", 0)
        totals["skipped_vectors"] += counts.get("skipped", 0)
    ensure_model_meta(conn, embedder)
    with conn:
        totals["orphan_vectors"] = sweep_orphan_vectors(conn)
    return totals


def sweep_orphan_vectors(conn: sqlite3.Connection) -> int:
    """删除没有任何 `chunk_vec_map` 引用的向量行，返回清理条数。"""
    mapped = _load_all_mapped_rowids(conn)
    orphans = sorted(rowid for rowid in _vec_rowids(conn) if rowid not in mapped)
    if orphans:
        conn.executemany("DELETE FROM vec_chunks WHERE rowid = ?", [(r,) for r in orphans])
    return len(orphans)


def _load_all_mapped_rowids(conn: sqlite3.Connection) -> set[int]:
    rows = conn.execute("SELECT vec_rowid FROM chunk_vec_map").fetchall()
    return {int(row["vec_rowid"]) for row in rows}


# ---------------------------------------------------------------------------
# 向量查询
# ---------------------------------------------------------------------------


def search_chunks_by_vector(
    conn: sqlite3.Connection,
    embedder: Embedder,
    query: str,
    *,
    scope: Scope = Scope.PUBLIC,
    limit: int = 10,
    oversample: int = 4,
) -> list[dict[str, Any]]:
    """最小向量查询；JOIN `chunk_vec_map`/`chunks`/`pages` 三重校验 visibility。

    sqlite-vec 的 KNN 先截断再过滤，因此按 `oversample` 放大候选集，
    再用 SQL 过滤 scope；返回顺序按距离升序，结果稳定。
    """
    if not query.strip() or limit <= 0:
        return []
    ensure_model_meta(conn, embedder)
    probe = embedder.embed_texts([query])
    validate_vectors(embedder, probe, expected_count=1)

    fetch = max(limit + 10, limit * max(1, oversample))
    candidates = conn.execute(
        "SELECT rowid AS vec_rowid, distance FROM vec_chunks "
        "WHERE embedding MATCH ? AND k = ? ORDER BY distance",
        (_to_sql_vector(probe[0]), fetch),
    ).fetchall()
    if not candidates:
        return []

    distances = {int(row["vec_rowid"]): float(row["distance"]) for row in candidates}
    placeholders = ",".join("?" for _ in distances)
    params: list[Any] = list(distances)
    clause = ""
    if scope != Scope.ALL:
        clause = " AND m.visibility = ? AND c.visibility = ? AND p.visibility = ?"
        params.extend([scope.value] * 3)
    rows = conn.execute(
        "SELECT m.vec_rowid, m.chunk_id, m.doc_id, m.visibility, m.model_name, "
        "c.heading_path, c.content, p.title, p.vault_path "
        "FROM chunk_vec_map m "
        "JOIN chunks c ON c.chunk_id = m.chunk_id "
        "JOIN pages p ON p.doc_id = m.doc_id "
        f"WHERE m.vec_rowid IN ({placeholders}){clause}",
        params,
    ).fetchall()

    ordered = sorted(rows, key=lambda row: (distances[int(row["vec_rowid"])], row["chunk_id"]))
    return [
        {
            "chunk_id": row["chunk_id"],
            "doc_id": row["doc_id"],
            "visibility": row["visibility"],
            "model_name": row["model_name"],
            "title": row["title"],
            "vault_path": row["vault_path"],
            "heading_path": row["heading_path"],
            "content": row["content"],
            "distance": distances[int(row["vec_rowid"])],
            "score": -distances[int(row["vec_rowid"])],
            "rank": rank,
        }
        for rank, row in enumerate(ordered[:limit], start=1)
    ]
