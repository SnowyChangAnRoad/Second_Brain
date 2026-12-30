"""M4.2 混合检索、本地重排与 1–2 跳图邻域扩展引擎。

契约来源：docs/contracts/retrieval_and_query_spec.md（§2–§4）、
docs/contracts/schema.sql 与 src/second_brain/models.py。

设计要点：
- 只读 SQLite 派生索引，不调用 LLM，不写数据库，不读写 vault/ 文件。
- 默认 scope 恒为 public；当 scope != all 时所有 SQL 均先按 visibility 过滤。
- 严禁静默降级：缺 embedder / reranker 时立即抛出 RetrievalConfigError。
"""

from __future__ import annotations

import hashlib
import json
import math
import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Any, Protocol, runtime_checkable

from second_brain.index import embedder as embedder_mod
from second_brain.index import fts, graph
from second_brain.index.embedder import Embedder
from second_brain.index.tokenizer import build_match_query, tokenize
from second_brain.models import RetrievalHit, RetrieveMode, Scope, VaultLayer, Visibility

DEFAULT_RERANKER_MODEL = "BAAI/bge-reranker-base"


class RetrievalError(RuntimeError):
    """检索层错误基类；消息不得泄露私钥或私有正文。"""


class RetrievalConfigError(RetrievalError, ValueError):
    """参数非法或所选模式缺少必要组件（如 vec/hybrid 缺 embedder，hybrid_rerank 缺 reranker）。"""


def _check_int(value: Any, *, name: str, minimum: int, maximum: int | None = None) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise RetrievalConfigError(f"{name} 必须是整数")
    if value < minimum:
        raise RetrievalConfigError(f"{name} 必须 >= {minimum}")
    if maximum is not None and value > maximum:
        raise RetrievalConfigError(f"{name} 必须 <= {maximum}")
    return value


def _resolve_scope(scope: Scope | str) -> Scope:
    if isinstance(scope, Scope):
        return scope
    if not isinstance(scope, str):
        raise RetrievalConfigError("scope 只接受 public、private 或 all")
    try:
        return Scope(scope)
    except ValueError:
        raise RetrievalConfigError("scope 只接受 public、private 或 all") from None


def _resolve_mode(mode: RetrieveMode | str) -> RetrieveMode:
    if isinstance(mode, RetrieveMode):
        return mode
    if not isinstance(mode, str):
        raise RetrievalConfigError("mode 只接受 fts、vec、hybrid 或 hybrid_rerank")
    try:
        return RetrieveMode(mode)
    except ValueError:
        raise RetrievalConfigError("mode 只接受 fts、vec、hybrid 或 hybrid_rerank") from None


def _resolve_layer(layer: VaultLayer | str | None) -> VaultLayer | None:
    if layer is None:
        return None
    if isinstance(layer, VaultLayer):
        return layer
    if not isinstance(layer, str):
        raise RetrievalConfigError("layer 只接受 raw、wiki 或 None")
    try:
        return VaultLayer(layer)
    except ValueError:
        raise RetrievalConfigError("layer 只接受 raw、wiki 或 None") from None


@dataclass(frozen=True, slots=True)
class RetrieveConfig:
    """块级检索、RRF 融合、本地重排与图邻域扩展配置。"""

    mode: RetrieveMode = RetrieveMode.HYBRID
    top_k: int = 10
    fts_top_k: int = 20
    vec_top_k: int = 20
    rrf_k: int = 60
    rerank_top_n: int = 20
    rerank_keep_k: int = 6
    graph_expand: bool = True
    graph_depth: int = 1
    graph_max_nodes: int = 10
    graph_seed_docs: int = 3
    graph_decay: float = 0.5
    layer: VaultLayer | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "mode", _resolve_mode(self.mode))
        object.__setattr__(self, "layer", _resolve_layer(self.layer))
        _check_int(self.top_k, name="top_k", minimum=1)
        _check_int(self.fts_top_k, name="fts_top_k", minimum=1)
        _check_int(self.vec_top_k, name="vec_top_k", minimum=1)
        _check_int(self.rrf_k, name="rrf_k", minimum=1)
        _check_int(self.rerank_top_n, name="rerank_top_n", minimum=1)
        _check_int(self.rerank_keep_k, name="rerank_keep_k", minimum=1)
        if not isinstance(self.graph_expand, bool):
            raise RetrievalConfigError("graph_expand 必须是布尔值")
        _check_int(
            self.graph_depth,
            name="graph_depth",
            minimum=graph.MIN_DEPTH,
            maximum=graph.MAX_DEPTH,
        )
        _check_int(self.graph_max_nodes, name="graph_max_nodes", minimum=0)
        _check_int(self.graph_seed_docs, name="graph_seed_docs", minimum=1)
        if isinstance(self.graph_decay, bool) or not isinstance(self.graph_decay, (int, float)):
            raise RetrievalConfigError("graph_decay 必须是 (0, 1) 之间的有限浮点数")
        decay = float(self.graph_decay)
        if not math.isfinite(decay) or not (0.0 < decay < 1.0):
            raise RetrievalConfigError("graph_decay 必须是 (0, 1) 之间的有限浮点数")
        object.__setattr__(self, "graph_decay", decay)


# ---------------------------------------------------------------------------
# Reranker 适配层
# ---------------------------------------------------------------------------


@runtime_checkable
class Reranker(Protocol):
    """本地重排器适配接口。"""

    @property
    def model_name(self) -> str: ...

    def score_pairs(self, query: str, passages: Sequence[str]) -> list[float]:
        """返回与 passages 等长的有限实数相关性分数（越大越相关）。"""
        ...


class FakeReranker:
    """确定性离线 reranker（仅供单测与无模型 CI 使用，绝非生产默认）。"""

    def __init__(self, model_name: str = DEFAULT_RERANKER_MODEL) -> None:
        self._model_name = f"fake/{model_name}"

    @property
    def model_name(self) -> str:
        return self._model_name

    def score_pairs(self, query: str, passages: Sequence[str]) -> list[float]:
        if not passages:
            return []
        q_tokens = set(tokenize(query).split())
        scores: list[float] = []
        for passage in passages:
            p_tokens = set(tokenize(passage).split())
            overlap = len(q_tokens & p_tokens) / len(q_tokens) if q_tokens else 0.0
            digest = hashlib.sha256(
                f"{self._model_name}\x00{query}\x00{passage}".encode()
            ).digest()
            tie_break = (int.from_bytes(digest[:4], "big") / (2**32)) * 1e-4
            scores.append(round(overlap + tie_break, 8))
        return scores


class CrossEncoderReranker:
    """基于 sentence-transformers CrossEncoder 的本地重排器（懒加载）。"""

    def __init__(
        self,
        model_name: str = DEFAULT_RERANKER_MODEL,
        *,
        device: str | None = None,
        local_files_only: bool = True,
    ) -> None:
        if not isinstance(model_name, str) or not model_name.strip():
            raise RetrievalConfigError("reranker model_name 不得为空")
        self._model_name = model_name.strip()
        self._device = device
        self._local_files_only = local_files_only
        self._model: Any | None = None

    @property
    def model_name(self) -> str:
        return self._model_name

    @property
    def device(self) -> str:
        if self._device:
            return self._device
        try:
            import torch
        except ImportError:
            return "cpu"
        return "cuda" if torch.cuda.is_available() else "cpu"

    def _ensure_model(self) -> Any:
        if self._model is not None:
            return self._model
        try:
            from sentence_transformers import CrossEncoder
        except ImportError as exc:
            raise RetrievalError(
                "未安装 sentence-transformers；请安装可选依赖 embed-gpu 或 embed-cpu"
            ) from exc
        device = self.device
        try:
            model = CrossEncoder(
                self._model_name,
                device=device,
                local_files_only=self._local_files_only,
            )
        except Exception as exc:
            raise RetrievalError(
                f"加载本地重排模型 {self._model_name} 失败（device={device}，"
                f"local_files_only={self._local_files_only}）: {exc}"
            ) from exc
        self._model = model
        return model

    def score_pairs(self, query: str, passages: Sequence[str]) -> list[float]:
        if not passages:
            return []
        model = self._ensure_model()
        pairs = [(query, passage) for passage in passages]
        try:
            raw = model.predict(pairs, show_progress_bar=False)
        except Exception as exc:
            raise RetrievalError(f"本地重排模型 {self._model_name} 推理失败: {exc}") from exc
        return _validate_rerank_scores(raw, expected_count=len(passages))


def create_reranker(
    model_name: str = DEFAULT_RERANKER_MODEL,
    *,
    fake: bool = False,
    device: str | None = None,
    local_files_only: bool = True,
) -> Reranker:
    """生产/测试统一入口：`fake=True` 才会返回确定性离线 reranker。"""
    if fake:
        return FakeReranker(model_name=model_name)
    return CrossEncoderReranker(
        model_name=model_name,
        device=device,
        local_files_only=local_files_only,
    )


def _validate_rerank_scores(raw_scores: Any, *, expected_count: int) -> list[float]:
    try:
        items = list(raw_scores)
    except TypeError as exc:
        raise RetrievalError("reranker 返回结果不可迭代") from exc
    if len(items) != expected_count:
        raise RetrievalError(
            f"reranker 返回分数数量 {len(items)} 与候选数量 {expected_count} 不一致"
        )
    validated: list[float] = []
    for idx, value in enumerate(items):
        if isinstance(value, bool):
            raise RetrievalError(f"reranker 第 {idx} 项分数类型非法")
        try:
            number = float(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise RetrievalError(f"reranker 第 {idx} 项分数无法转为浮点数") from exc
        if not math.isfinite(number):
            raise RetrievalError(f"reranker 第 {idx} 项分数为非有限数值")
        validated.append(number)
    return validated


# ---------------------------------------------------------------------------
# 内部通道：FTS5 / 向量 / RRF / 重排 / 图扩展
# ---------------------------------------------------------------------------


def _fetch_pages_meta(
    conn: sqlite3.Connection,
    doc_ids: Sequence[str],
    *,
    scope: Scope,
) -> dict[str, sqlite3.Row]:
    unique_ids = sorted(set(doc_ids))
    if not unique_ids:
        return {}
    placeholders = ",".join("?" for _ in unique_ids)
    params: list[Any] = list(unique_ids)
    clause = ""
    if scope != Scope.ALL:
        clause = " AND visibility = ?"
        params.append(scope.value)
    rows = conn.execute(
        f"SELECT doc_id, title, vault_path, layer, visibility FROM pages "
        f"WHERE doc_id IN ({placeholders}){clause}",
        params,
    ).fetchall()
    return {row["doc_id"]: row for row in rows}


def _fetch_chunk_layers(
    conn: sqlite3.Connection,
    chunk_ids: Sequence[str],
    *,
    scope: Scope,
) -> dict[str, str]:
    unique_ids = sorted(set(chunk_ids))
    if not unique_ids:
        return {}
    placeholders = ",".join("?" for _ in unique_ids)
    params: list[Any] = list(unique_ids)
    clause = ""
    if scope != Scope.ALL:
        clause = " AND c.visibility = ? AND p.visibility = ?"
        params.extend([scope.value, scope.value])
    rows = conn.execute(
        "SELECT c.chunk_id, c.layer FROM chunks c "
        "JOIN pages p ON p.doc_id = c.doc_id "
        f"WHERE c.chunk_id IN ({placeholders}){clause}",
        params,
    ).fetchall()
    return {row["chunk_id"]: row["layer"] for row in rows}


def _fts_channel(
    conn: sqlite3.Connection,
    query: str,
    *,
    scope: Scope,
    limit: int,
    layer: VaultLayer | None,
) -> list[RetrievalHit]:
    if layer is None:
        raw_rows = fts.search_chunks(conn, query, scope=scope, limit=limit)
        if not raw_rows:
            return []
        pages = _fetch_pages_meta(conn, [r["doc_id"] for r in raw_rows], scope=scope)
        hits: list[RetrievalHit] = []
        for row in raw_rows:
            page = pages.get(row["doc_id"])
            if page is None:
                continue
            fts_score = float(row["score"])
            hits.append(
                RetrievalHit(
                    chunk_id=row["chunk_id"],
                    doc_id=row["doc_id"],
                    vault_path=page["vault_path"],
                    title=page["title"],
                    visibility=Visibility(page["visibility"]),
                    layer=VaultLayer(page["layer"]),
                    heading_path=row["heading_path"],
                    content=row["content"],
                    score=fts_score,
                    fts_score=fts_score,
                    vec_score=None,
                    rrf_score=None,
                    rerank_score=None,
                    via_graph=False,
                )
            )
    else:
        match = build_match_query(query)
        if not match or limit <= 0:
            return []
        params: list[Any] = [match, layer.value, layer.value, layer.value]
        vis_clause = ""
        if scope != Scope.ALL:
            vis_clause = " AND chunks_fts.visibility = ? AND c.visibility = ? AND p.visibility = ?"
            params.extend([scope.value, scope.value, scope.value])
        params.append(limit)
        rows = conn.execute(
            "SELECT chunks_fts.chunk_id, chunks_fts.doc_id, chunks_fts.visibility, "
            "chunks_fts.layer, c.heading_path, c.content, p.title, p.vault_path, "
            "bm25(chunks_fts) AS bm25_score "
            "FROM chunks_fts "
            "JOIN chunks c ON c.chunk_id = chunks_fts.chunk_id "
            "JOIN pages p ON p.doc_id = chunks_fts.doc_id "
            "WHERE chunks_fts MATCH ? "
            "AND chunks_fts.layer = ? AND c.layer = ? AND p.layer = ?"
            f"{vis_clause} "
            "ORDER BY bm25_score ASC, chunks_fts.chunk_id ASC LIMIT ?",
            params,
        ).fetchall()
        hits = [
            RetrievalHit(
                chunk_id=row["chunk_id"],
                doc_id=row["doc_id"],
                vault_path=row["vault_path"],
                title=row["title"],
                visibility=Visibility(row["visibility"]),
                layer=VaultLayer(row["layer"]),
                heading_path=row["heading_path"],
                content=row["content"],
                score=-float(row["bm25_score"]),
                fts_score=-float(row["bm25_score"]),
                vec_score=None,
                rrf_score=None,
                rerank_score=None,
                via_graph=False,
            )
            for row in rows
        ]

    hits.sort(key=lambda h: (-(h.fts_score if h.fts_score is not None else -math.inf), h.chunk_id))
    return hits


def _vec_channel(
    conn: sqlite3.Connection,
    embedder: Embedder,
    query: str,
    *,
    scope: Scope,
    limit: int,
    layer: VaultLayer | None,
    oversample: int = 4,
) -> list[RetrievalHit]:
    if layer is None:
        raw_rows = embedder_mod.search_chunks_by_vector(
            conn,
            embedder,
            query,
            scope=scope,
            limit=limit,
            oversample=oversample,
        )
        if not raw_rows:
            return []
        layers = _fetch_chunk_layers(conn, [r["chunk_id"] for r in raw_rows], scope=scope)
        hits: list[RetrievalHit] = []
        for row in raw_rows:
            chunk_layer = layers.get(row["chunk_id"])
            if chunk_layer is None:
                continue
            vec_score = float(row["score"])
            hits.append(
                RetrievalHit(
                    chunk_id=row["chunk_id"],
                    doc_id=row["doc_id"],
                    vault_path=row["vault_path"],
                    title=row["title"],
                    visibility=Visibility(row["visibility"]),
                    layer=VaultLayer(chunk_layer),
                    heading_path=row["heading_path"],
                    content=row["content"],
                    score=vec_score,
                    fts_score=None,
                    vec_score=vec_score,
                    rrf_score=None,
                    rerank_score=None,
                    via_graph=False,
                )
            )
    else:
        if limit <= 0:
            return []
        embedder_mod.ensure_model_meta(conn, embedder)
        probe = embedder.embed_texts([query])
        embedder_mod.validate_vectors(embedder, probe, expected_count=1)
        sql_vec = json.dumps([float(v) for v in probe[0]], ensure_ascii=False)
        fetch = max(limit, min(4096, limit * max(1, oversample)))
        rows = conn.execute(
            "WITH allowed AS ("
            " SELECT m.vec_rowid, m.chunk_id, m.doc_id, m.visibility, c.layer"
            " FROM chunk_vec_map m"
            " JOIN chunks c ON c.chunk_id = m.chunk_id AND c.doc_id = m.doc_id"
            " JOIN pages p ON p.doc_id = c.doc_id"
            " WHERE m.model_name = ? AND m.visibility = c.visibility AND c.visibility = p.visibility"
            " AND (? = 'all' OR m.visibility = ?)"
            " AND c.layer = ? AND p.layer = ?"
            "), nearest AS MATERIALIZED ("
            " SELECT rowid AS vec_rowid, distance FROM vec_chunks"
            " WHERE embedding MATCH ? AND k = ? AND rowid IN (SELECT vec_rowid FROM allowed)"
            ") SELECT a.*, n.distance, c.heading_path, c.content, p.title, p.vault_path"
            " FROM nearest n JOIN allowed a ON a.vec_rowid = n.vec_rowid"
            " JOIN chunks c ON c.chunk_id = a.chunk_id JOIN pages p ON p.doc_id = a.doc_id"
            " ORDER BY n.distance, a.chunk_id LIMIT ?",
            (
                embedder.model_name,
                scope.value,
                scope.value,
                layer.value,
                layer.value,
                sql_vec,
                fetch,
                limit,
            ),
        ).fetchall()
        hits = [
            RetrievalHit(
                chunk_id=row["chunk_id"],
                doc_id=row["doc_id"],
                vault_path=row["vault_path"],
                title=row["title"],
                visibility=Visibility(row["visibility"]),
                layer=VaultLayer(row["layer"]),
                heading_path=row["heading_path"],
                content=row["content"],
                score=-float(row["distance"]),
                fts_score=None,
                vec_score=-float(row["distance"]),
                rrf_score=None,
                rerank_score=None,
                via_graph=False,
            )
            for row in rows
        ]

    hits.sort(key=lambda h: (-(h.vec_score if h.vec_score is not None else -math.inf), h.chunk_id))
    return hits


def _rrf_fuse(
    fts_hits: Sequence[RetrievalHit],
    vec_hits: Sequence[RetrievalHit],
    *,
    rrf_k: int,
) -> list[RetrievalHit]:
    by_id: dict[str, RetrievalHit] = {}
    fts_rank: dict[str, int] = {}
    fts_scores: dict[str, float] = {}
    vec_rank: dict[str, int] = {}
    vec_scores: dict[str, float] = {}

    for rank, hit in enumerate(fts_hits, start=1):
        by_id.setdefault(hit.chunk_id, hit)
        fts_rank[hit.chunk_id] = rank
        if hit.fts_score is not None:
            fts_scores[hit.chunk_id] = hit.fts_score

    for rank, hit in enumerate(vec_hits, start=1):
        by_id.setdefault(hit.chunk_id, hit)
        vec_rank[hit.chunk_id] = rank
        if hit.vec_score is not None:
            vec_scores[hit.chunk_id] = hit.vec_score

    fused: list[RetrievalHit] = []
    for chunk_id, base in by_id.items():
        score = 0.0
        if chunk_id in fts_rank:
            score += 1.0 / (rrf_k + fts_rank[chunk_id])
        if chunk_id in vec_rank:
            score += 1.0 / (rrf_k + vec_rank[chunk_id])
        fused.append(
            base.model_copy(
                update={
                    "score": score,
                    "fts_score": fts_scores.get(chunk_id),
                    "vec_score": vec_scores.get(chunk_id),
                    "rrf_score": score,
                    "rerank_score": None,
                    "via_graph": False,
                }
            )
        )

    fused.sort(
        key=lambda h: (
            -(h.rrf_score if h.rrf_score is not None else -math.inf),
            -(h.fts_score if h.fts_score is not None else -math.inf),
            -(h.vec_score if h.vec_score is not None else -math.inf),
            h.chunk_id,
        )
    )
    return fused


def _rerank_hits(
    query: str,
    candidates: Sequence[RetrievalHit],
    reranker: Reranker,
    *,
    keep_k: int,
) -> list[RetrievalHit]:
    if not candidates:
        return []
    passages = [
        "\n".join(part for part in (hit.title, hit.heading_path, hit.content) if part).strip()
        for hit in candidates
    ]
    scores = _validate_rerank_scores(
        reranker.score_pairs(query, passages),
        expected_count=len(candidates),
    )
    reranked = [
        hit.model_copy(update={"rerank_score": score, "score": score})
        for hit, score in zip(candidates, scores, strict=True)
    ]
    reranked.sort(
        key=lambda h: (
            -(h.rerank_score if h.rerank_score is not None else -math.inf),
            -(h.rrf_score if h.rrf_score is not None else 0.0),
            h.chunk_id,
        )
    )
    return reranked[:keep_k]


def _expand_graph_hits(
    conn: sqlite3.Connection,
    primary_hits: Sequence[RetrievalHit],
    *,
    scope: Scope,
    config: RetrieveConfig,
) -> list[RetrievalHit]:
    if not config.graph_expand or config.graph_max_nodes <= 0 or not primary_hits:
        return []

    primary_doc_ids = {hit.doc_id for hit in primary_hits}
    doc_max_score: dict[str, float] = {}
    seed_order: list[str] = []
    for hit in primary_hits:
        if hit.doc_id not in doc_max_score:
            seed_order.append(hit.doc_id)
            doc_max_score[hit.doc_id] = hit.score
        elif hit.score > doc_max_score[hit.doc_id]:
            doc_max_score[hit.doc_id] = hit.score

    seeds = seed_order[: config.graph_seed_docs]
    min_primary_score = min(hit.score for hit in primary_hits)

    # doc_id -> (depth, expanded_score)
    candidates: dict[str, tuple[int, float]] = {}
    for seed_doc_id in seeds:
        seed_score = doc_max_score[seed_doc_id]
        neighbors = graph.get_neighbors(
            conn,
            seed_doc_id,
            depth=config.graph_depth,
            scope=scope,
        )
        for neighbor in neighbors:
            nb_doc_id = neighbor["doc_id"]
            if nb_doc_id in primary_doc_ids:
                continue
            if config.layer is not None and neighbor["layer"] != config.layer.value:
                continue
            depth = int(neighbor["depth"])
            if seed_score > 0.0:
                expanded_score = seed_score * (config.graph_decay**depth)
            else:
                expanded_score = min(min_primary_score, 0.0) - 1.0 * depth

            existing = candidates.get(nb_doc_id)
            if existing is None or (
                depth < existing[0] or (depth == existing[0] and expanded_score > existing[1])
            ):
                candidates[nb_doc_id] = (depth, expanded_score)

    if not candidates:
        return []

    ranked_docs = sorted(
        candidates.items(),
        key=lambda item: (-item[1][1], item[1][0], item[0]),
    )[: config.graph_max_nodes]

    expanded_hits: list[RetrievalHit] = []
    for doc_id, (_depth, expanded_score) in ranked_docs:
        params: list[Any] = [doc_id]
        clauses = ["c.doc_id = ?"]
        if scope != Scope.ALL:
            clauses.append("c.visibility = ? AND p.visibility = ?")
            params.extend([scope.value, scope.value])
        if config.layer is not None:
            clauses.append("c.layer = ? AND p.layer = ?")
            params.extend([config.layer.value, config.layer.value])
        where_sql = " AND ".join(clauses)
        row = conn.execute(
            "SELECT c.chunk_id, c.doc_id, c.visibility, c.layer, c.heading_path, c.content, "
            "p.title, p.vault_path "
            "FROM chunks c JOIN pages p ON p.doc_id = c.doc_id "
            f"WHERE {where_sql} "
            "ORDER BY c.chunk_index ASC LIMIT 1",
            params,
        ).fetchone()
        if row is None:
            continue
        expanded_hits.append(
            RetrievalHit(
                chunk_id=row["chunk_id"],
                doc_id=row["doc_id"],
                vault_path=row["vault_path"],
                title=row["title"],
                visibility=Visibility(row["visibility"]),
                layer=VaultLayer(row["layer"]),
                heading_path=row["heading_path"],
                content=row["content"],
                score=expanded_score,
                fts_score=None,
                vec_score=None,
                rrf_score=None,
                rerank_score=None,
                via_graph=True,
            )
        )
    return expanded_hits


# ---------------------------------------------------------------------------
# 主入口
# ---------------------------------------------------------------------------


def retrieve(
    conn: sqlite3.Connection,
    query: str,
    *,
    scope: Scope | str = Scope.PUBLIC,
    mode: RetrieveMode | str | None = None,
    embedder: Embedder | None = None,
    reranker: Reranker | None = None,
    config: RetrieveConfig | None = None,
) -> list[RetrievalHit]:
    """按指定 scope 与 4 种检索模式执行块级召回及可选图邻域扩展。"""
    resolved_scope = _resolve_scope(scope)
    if config is None:
        resolved_mode = RetrieveMode.HYBRID if mode is None else _resolve_mode(mode)
        cfg = RetrieveConfig(mode=resolved_mode)
    else:
        if not isinstance(config, RetrieveConfig):
            raise RetrievalConfigError("config 必须是 RetrieveConfig 实例")
        cfg = replace(config, mode=_resolve_mode(mode)) if mode is not None else config

    if not isinstance(query, str):
        raise RetrievalConfigError("query 必须是字符串")

    if (
        cfg.mode in (RetrieveMode.VEC, RetrieveMode.HYBRID, RetrieveMode.HYBRID_RERANK)
        and embedder is None
    ):
        raise RetrievalConfigError(f"mode={cfg.mode.value} 必须提供 embedder，严禁静默降级")
    if cfg.mode == RetrieveMode.HYBRID_RERANK and reranker is None:
        raise RetrievalConfigError("mode=hybrid_rerank 必须提供 reranker，严禁静默降级")

    if not query.strip():
        return []

    if cfg.mode == RetrieveMode.FTS:
        primary = _fts_channel(
            conn,
            query,
            scope=resolved_scope,
            limit=cfg.fts_top_k,
            layer=cfg.layer,
        )[: cfg.top_k]
    elif cfg.mode == RetrieveMode.VEC:
        assert embedder is not None
        primary = _vec_channel(
            conn,
            embedder,
            query,
            scope=resolved_scope,
            limit=cfg.vec_top_k,
            layer=cfg.layer,
        )[: cfg.top_k]
    elif cfg.mode == RetrieveMode.HYBRID:
        assert embedder is not None
        fts_hits = _fts_channel(
            conn,
            query,
            scope=resolved_scope,
            limit=cfg.fts_top_k,
            layer=cfg.layer,
        )
        vec_hits = _vec_channel(
            conn,
            embedder,
            query,
            scope=resolved_scope,
            limit=cfg.vec_top_k,
            layer=cfg.layer,
        )
        primary = _rrf_fuse(fts_hits, vec_hits, rrf_k=cfg.rrf_k)[: cfg.top_k]
    else:
        assert embedder is not None
        assert reranker is not None
        fts_hits = _fts_channel(
            conn,
            query,
            scope=resolved_scope,
            limit=cfg.fts_top_k,
            layer=cfg.layer,
        )
        vec_hits = _vec_channel(
            conn,
            embedder,
            query,
            scope=resolved_scope,
            limit=cfg.vec_top_k,
            layer=cfg.layer,
        )
        fused = _rrf_fuse(fts_hits, vec_hits, rrf_k=cfg.rrf_k)[: cfg.rerank_top_n]
        if not fused:
            return []
        primary = _rerank_hits(
            query,
            fused,
            reranker,
            keep_k=min(cfg.top_k, cfg.rerank_keep_k),
        )

    graph_hits = _expand_graph_hits(conn, primary, scope=resolved_scope, config=cfg)
    return [*primary, *graph_hits]


__all__ = [
    "DEFAULT_RERANKER_MODEL",
    "CrossEncoderReranker",
    "FakeReranker",
    "Reranker",
    "RetrievalConfigError",
    "RetrievalError",
    "RetrieveConfig",
    "create_reranker",
    "retrieve",
]
