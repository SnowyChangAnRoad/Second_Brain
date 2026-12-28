"""SQLite 派生索引基础设施：连接配置、schema 初始化、Vault 读取与 pages/chunks 写入。"""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import sqlite_vec

from second_brain.index.chunker import chunk_markdown, estimate_tokens
from second_brain.models import VaultDocument, parse_vault_markdown

DEFAULT_EMBEDDING_DIM = 512
SCHEMA_PATH = Path(__file__).resolve().parents[3] / "docs" / "contracts" / "schema.sql"
VAULT_SCOPES = ("public", "private")
VAULT_LAYERS = ("raw", "wiki")

_PAGE_UPSERT = """
INSERT INTO pages (
    doc_id, layer, visibility, source_type, source_path, vault_path,
    source_hash, file_hash, title, summary, status, supersedes_id,
    tags_json, frontmatter_json, word_count, created_at, updated_at, indexed_at
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(doc_id) DO UPDATE SET
    layer = excluded.layer,
    visibility = excluded.visibility,
    source_type = excluded.source_type,
    source_path = excluded.source_path,
    vault_path = excluded.vault_path,
    source_hash = excluded.source_hash,
    file_hash = excluded.file_hash,
    title = excluded.title,
    summary = excluded.summary,
    status = excluded.status,
    supersedes_id = excluded.supersedes_id,
    tags_json = excluded.tags_json,
    frontmatter_json = excluded.frontmatter_json,
    word_count = excluded.word_count,
    created_at = excluded.created_at,
    updated_at = excluded.updated_at,
    indexed_at = excluded.indexed_at
"""

_CHUNK_INSERT = """
INSERT INTO chunks (
    chunk_id, doc_id, visibility, layer, chunk_index, heading_path,
    content, content_hash, char_start, char_end, token_estimate
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
"""


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def connect(db_path: Path | str) -> sqlite3.Connection:
    """建立已配置 PRAGMA 并加载 sqlite-vec 的数据库连接。"""
    if str(db_path) != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 5000")
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    return conn


def init_db(
    db_path: Path | str,
    *,
    dimension: int = DEFAULT_EMBEDDING_DIM,
    schema_path: Path | str = SCHEMA_PATH,
) -> sqlite3.Connection:
    """执行契约 `schema.sql` 建表并返回连接；`dimension` 仅替换 vec 维度。"""
    if dimension <= 0:
        raise ValueError("dimension must be positive")
    conn = connect(db_path)
    ddl = Path(schema_path).read_text(encoding="utf-8")
    if dimension != DEFAULT_EMBEDDING_DIM:
        ddl = ddl.replace("embedding float[512]", f"embedding float[{dimension}]")
    try:
        conn.executescript(ddl)
    except Exception:
        conn.close()
        raise
    return conn


def iter_vault_paths(vault_root: Path | str) -> list[Path]:
    """列出 `vault/{public,private}/{raw,wiki}/` 下的 `.md` 文件（按相对路径排序）。"""
    root = Path(vault_root)
    if not root.is_dir():
        raise FileNotFoundError(f"Vault directory not found: {root}")
    paths: list[Path] = []
    for scope in VAULT_SCOPES:
        for layer in VAULT_LAYERS:
            base = root / scope / layer
            if base.is_dir():
                paths.extend(p for p in base.glob("**/*.md") if p.is_file())
    return sorted(paths, key=lambda p: p.relative_to(root).as_posix())


def load_vault_document(path: Path | str, *, vault_root: Path | str) -> VaultDocument:
    """读取单个 Vault Markdown；解析错误（含路径与 frontmatter 不一致）直接抛出。"""
    root = Path(vault_root)
    file_path = Path(path)
    rel = file_path.resolve().relative_to(root.resolve()).as_posix()
    data = file_path.read_bytes()
    try:
        return parse_vault_markdown(
            data.decode("utf-8"), vault_path=rel, file_bytes=data
        )
    except ValueError as exc:
        raise ValueError(f"Invalid vault document '{rel}': {exc}") from exc


def load_vault_documents(vault_root: Path | str) -> list[VaultDocument]:
    """按稳定顺序读取全部 Vault 文档。"""
    root = Path(vault_root)
    return [load_vault_document(p, vault_root=root) for p in iter_vault_paths(root)]


def _delete_vectors(conn: sqlite3.Connection, doc_id: str) -> None:
    # vec0 没有外键，必须在级联删除映射之前取得 rowid。
    rows = conn.execute(
        "SELECT vec_rowid FROM chunk_vec_map WHERE doc_id = ?", (doc_id,)
    ).fetchall()
    if rows:
        conn.executemany("DELETE FROM vec_chunks WHERE rowid = ?", rows)


def _delete_page(conn: sqlite3.Connection, doc_id: str) -> None:
    _delete_vectors(conn, doc_id)
    conn.execute("DELETE FROM pages_fts WHERE doc_id = ?", (doc_id,))
    conn.execute("DELETE FROM chunks_fts WHERE doc_id = ?", (doc_id,))
    conn.execute(
        "UPDATE links SET dst_doc_id = NULL, is_resolved = 0 WHERE dst_doc_id = ?", (doc_id,)
    )
    # 在外键清空页面引用之前，记录本页提及或指向本页的实体。
    affected = conn.execute(
        "SELECT entity_id FROM page_entities WHERE doc_id = ? "
        "UNION SELECT entity_id FROM entities WHERE page_doc_id = ?",
        (doc_id, doc_id),
    ).fetchall()
    conn.execute("DELETE FROM pages WHERE doc_id = ?", (doc_id,))
    conn.executemany(
        "DELETE FROM entities WHERE entity_id = ? AND page_doc_id IS NULL AND NOT EXISTS "
        "(SELECT 1 FROM page_entities pe WHERE pe.entity_id = entities.entity_id)",
        affected,
    )


def prune_missing_pages(conn: sqlite3.Connection, live_doc_ids: set[str]) -> None:
    """仅在完整扫描成功后调用；空集合表示 Vault 确实为空。"""
    missing = {row[0] for row in conn.execute("SELECT doc_id FROM pages")} - live_doc_ids
    if missing:
        with conn:
            for doc_id in missing:
                _delete_page(conn, doc_id)


def _resolve_supersedes(
    conn: sqlite3.Connection, targets: list[str], visibility: str
) -> str | None:
    if len(targets) != 1:
        return None
    row = conn.execute(
        "SELECT doc_id FROM pages WHERE doc_id = ? AND visibility = ?", (targets[0], visibility)
    ).fetchone()
    return row["doc_id"] if row is not None else None


def index_document(conn: sqlite3.Connection, doc: VaultDocument) -> str:
    """写入单个文档的 pages 与 chunks，返回 insert / update / skip。"""
    fm = doc.frontmatter
    existing = conn.execute(
        "SELECT file_hash, source_hash, visibility, layer, vault_path FROM pages WHERE doc_id = ?",
        (fm.id,),
    ).fetchone()
    if existing and existing["file_hash"] == doc.file_hash and existing["vault_path"] == doc.vault_path:
        return "skip"

    replace_chunks = existing is None or existing["source_hash"] != fm.source_hash
    chunks = (
        chunk_markdown(doc.body, doc_id=fm.id, visibility=fm.visibility, layer=fm.layer)
        if replace_chunks else []
    )
    page_row = (
        fm.id,
        fm.layer.value,
        fm.visibility.value,
        fm.source_type.value,
        fm.source_path,
        doc.vault_path,
        fm.source_hash,
        doc.file_hash,
        fm.title,
        fm.summary,
        fm.status.value,
        _resolve_supersedes(conn, fm.supersedes, fm.visibility.value),
        json.dumps(fm.tags, ensure_ascii=False),
        json.dumps(fm.to_frontmatter_dict(), ensure_ascii=False, sort_keys=True),
        estimate_tokens(doc.body),
        fm.created_at,
        fm.updated_at,
        _now(),
    )
    chunk_rows = [
        (
            c.chunk_id,
            c.doc_id,
            c.visibility.value,
            c.layer.value,
            c.chunk_index,
            c.heading_path,
            c.content,
            c.content_hash,
            c.char_start,
            c.char_end,
            c.token_estimate,
        )
        for c in chunks
    ]
    with conn:
        displaced = conn.execute(
            "SELECT doc_id FROM pages WHERE vault_path = ? AND doc_id != ?",
            (doc.vault_path, fm.id),
        ).fetchone()
        if displaced:
            _delete_page(conn, displaced[0])
            if page_row[11] == displaced[0]:
                page_row = (*page_row[:11], None, *page_row[12:])
        conn.execute(_PAGE_UPSERT, page_row)
        if existing is None or existing["visibility"] != fm.visibility.value:
            # 目标可能晚于引用它的页面入库，或已迁移到另一 scope。
            conn.execute(
                "UPDATE pages SET supersedes_id = NULL "
                "WHERE supersedes_id = ? AND visibility != ?",
                (fm.id, fm.visibility.value),
            )
            conn.execute(
                "UPDATE pages SET supersedes_id = ? WHERE visibility = ? "
                "AND supersedes_id IS NOT ? "
                "AND json_array_length(frontmatter_json, '$.supersedes') = 1 "
                "AND json_extract(frontmatter_json, '$.supersedes[0]') = ?",
                (fm.id, fm.visibility.value, fm.id, fm.id),
            )
        if replace_chunks:
            if existing:
                # embedder 已缓存旧映射，重分块后会按相同 ID 和内容哈希恢复映射。
                hashes = {chunk.chunk_id: chunk.content_hash for chunk in chunks}
                old = conn.execute(
                    "SELECT m.vec_rowid, c.chunk_id, c.content_hash FROM chunks c "
                    "JOIN chunk_vec_map m ON m.chunk_id = c.chunk_id WHERE c.doc_id = ?",
                    (fm.id,),
                ).fetchall()
                conn.executemany(
                    "DELETE FROM vec_chunks WHERE rowid = ?",
                    [(r[0],) for r in old if hashes.get(r[1]) != r[2]],
                )
                conn.execute("DELETE FROM chunks WHERE doc_id = ?", (fm.id,))
            conn.executemany(_CHUNK_INSERT, chunk_rows)
        elif existing["visibility"] != fm.visibility.value or existing["layer"] != fm.layer.value:
            conn.execute(
                "UPDATE chunks SET visibility = ?, layer = ? WHERE doc_id = ?",
                (fm.visibility.value, fm.layer.value, fm.id),
            )
            if existing["visibility"] != fm.visibility.value:
                conn.execute(
                    "UPDATE chunk_vec_map SET visibility = ? WHERE doc_id = ?",
                    (fm.visibility.value, fm.id),
                )
    return "update" if existing is not None else "insert"


def index_vault(conn: sqlite3.Connection, vault_root: Path | str) -> dict[str, int]:
    """全量扫描 Vault 并写入索引，返回各动作计数。"""
    counts = {"insert": 0, "update": 0, "skip": 0}
    docs = load_vault_documents(vault_root)
    for doc in docs:
        counts[index_document(conn, doc)] += 1
    prune_missing_pages(conn, {doc.frontmatter.id for doc in docs})
    return counts
