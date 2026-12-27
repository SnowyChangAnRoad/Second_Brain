"""FTS5 中文预分词索引：页面级/分块级写入、按文档增量同步与最小查询。"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from second_brain.index import db
from second_brain.index.tokenizer import build_match_query, tokenize
from second_brain.models import Scope, VaultDocument

_PAGE_SEG_COLUMNS = "title_seg, summary_seg, tags_seg, body_seg"
_CHUNK_SEG_COLUMNS = "heading_path_seg, content_seg"


def _page_segments(doc: VaultDocument) -> tuple[str, str, str, str]:
    fm = doc.frontmatter
    return (
        tokenize(fm.title),
        tokenize(fm.summary),
        tokenize("\n".join(fm.tags)),
        tokenize(doc.body),
    )


def _stored_chunks(conn: sqlite3.Connection, doc_id: str) -> list[sqlite3.Row]:
    return conn.execute(
        "SELECT chunk_id, heading_path, content FROM chunks "
        "WHERE doc_id = ? ORDER BY chunk_index",
        (doc_id,),
    ).fetchall()


def _page_fts_rows(conn: sqlite3.Connection, doc_id: str) -> list[sqlite3.Row]:
    return conn.execute(
        f"SELECT {_PAGE_SEG_COLUMNS} FROM pages_fts WHERE doc_id = ?", (doc_id,)
    ).fetchall()


def _chunk_fts_rows(conn: sqlite3.Connection, doc_id: str) -> list[sqlite3.Row]:
    return conn.execute(
        f"SELECT chunk_id, {_CHUNK_SEG_COLUMNS} FROM chunks_fts WHERE doc_id = ?", (doc_id,)
    ).fetchall()


def _expected_chunk_segments(
    conn: sqlite3.Connection, doc_id: str
) -> dict[str, tuple[str, str]]:
    return {
        row["chunk_id"]: (tokenize(row["heading_path"]), tokenize(row["content"]))
        for row in _stored_chunks(conn, doc_id)
    }


def _actual_chunk_segments(conn: sqlite3.Connection, doc_id: str) -> dict[str, tuple[str, str]]:
    return {
        row["chunk_id"]: (row["heading_path_seg"], row["content_seg"])
        for row in _chunk_fts_rows(conn, doc_id)
    }


def _fts_matches(conn: sqlite3.Connection, doc: VaultDocument) -> bool:
    """FTS 行与当前文档及已存分块是否完全一致（无需重建）。"""
    doc_id = doc.frontmatter.id
    page_rows = _page_fts_rows(conn, doc_id)
    if len(page_rows) != 1 or tuple(page_rows[0]) != _page_segments(doc):
        return False
    expected = _expected_chunk_segments(conn, doc_id)
    actual = _actual_chunk_segments(conn, doc_id)
    return len(expected) == len(actual) and expected == actual


def _sync_page_fts(conn: sqlite3.Connection, doc: VaultDocument) -> None:
    """仅在分词字段变化时替换页面级 FTS 行，避免无意义重建。"""
    fm = doc.frontmatter
    segments = _page_segments(doc)
    existing = _page_fts_rows(conn, fm.id)
    if len(existing) == 1 and tuple(existing[0]) == segments:
        return
    conn.execute("DELETE FROM pages_fts WHERE doc_id = ?", (fm.id,))
    conn.execute(
        "INSERT INTO pages_fts (doc_id, visibility, layer, "
        f"{_PAGE_SEG_COLUMNS}) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (fm.id, fm.visibility.value, fm.layer.value, *segments),
    )


def _sync_chunks_fts(conn: sqlite3.Connection, doc: VaultDocument) -> None:
    """仅在分块分词字段变化时替换块级 FTS 行，重复运行不产生重复命中。"""
    fm = doc.frontmatter
    expected = _expected_chunk_segments(conn, fm.id)
    actual = _actual_chunk_segments(conn, fm.id)
    if len(expected) == len(actual) and expected == actual:
        return
    conn.execute("DELETE FROM chunks_fts WHERE doc_id = ?", (fm.id,))
    conn.executemany(
        "INSERT INTO chunks_fts (chunk_id, doc_id, visibility, layer, "
        f"{_CHUNK_SEG_COLUMNS}) VALUES (?, ?, ?, ?, ?, ?)",
        [
            (chunk_id, fm.id, fm.visibility.value, fm.layer.value, *segments)
            for chunk_id, segments in expected.items()
        ],
    )


def sync_document(conn: sqlite3.Connection, doc: VaultDocument) -> str:
    """同步单个文档的 pages/chunks 与 FTS 行，返回 insert / update / skip。"""
    prior = conn.execute(
        "SELECT file_hash FROM pages WHERE doc_id = ?", (doc.frontmatter.id,)
    ).fetchone()
    if prior is not None and prior["file_hash"] == doc.file_hash and _fts_matches(conn, doc):
        return "skip"

    db.index_document(conn, doc)
    with conn:
        _sync_page_fts(conn, doc)
        _sync_chunks_fts(conn, doc)
    return "update" if prior is not None else "insert"


def sync_vault(conn: sqlite3.Connection, vault_root: Path | str) -> dict[str, int]:
    """全量同步 Vault 到 pages/chunks 与 FTS，返回各动作计数。"""
    counts = {"insert": 0, "update": 0, "skip": 0}
    for doc in db.load_vault_documents(vault_root):
        counts[sync_document(conn, doc)] += 1
    return counts


def _scope_clause(scope: Scope, *columns: str) -> tuple[str, list[str]]:
    if scope == Scope.ALL:
        return "", []
    clause = "".join(f" AND {column} = ?" for column in columns)
    return clause, [scope.value] * len(columns)


def search_pages(
    conn: sqlite3.Connection,
    query: str,
    *,
    scope: Scope = Scope.PUBLIC,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """页面级 FTS 查询；结果按相关度与 doc_id 稳定排序。"""
    match = build_match_query(query)
    if not match or limit <= 0:
        return []
    clause, params = _scope_clause(scope, "pages_fts.visibility", "p.visibility")
    rows = conn.execute(
        "SELECT pages_fts.doc_id, pages_fts.visibility, pages_fts.layer, "
        "p.title, p.summary, bm25(pages_fts) AS bm25_score "
        "FROM pages_fts JOIN pages p ON p.doc_id = pages_fts.doc_id "
        f"WHERE pages_fts MATCH ?{clause} "
        "ORDER BY bm25_score ASC, pages_fts.doc_id ASC LIMIT ?",
        (match, *params, limit),
    ).fetchall()
    return [
        {
            "doc_id": row["doc_id"],
            "visibility": row["visibility"],
            "layer": row["layer"],
            "title": row["title"],
            "summary": row["summary"],
            "score": -float(row["bm25_score"]),
            "rank": rank,
        }
        for rank, row in enumerate(rows, start=1)
    ]


def search_chunks(
    conn: sqlite3.Connection,
    query: str,
    *,
    scope: Scope = Scope.PUBLIC,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """分块级 FTS 查询；JOIN chunks/pages 校验 visibility 并回填正文。"""
    match = build_match_query(query)
    if not match or limit <= 0:
        return []
    clause, params = _scope_clause(scope, "chunks_fts.visibility", "c.visibility", "p.visibility")
    rows = conn.execute(
        "SELECT chunks_fts.chunk_id, chunks_fts.doc_id, chunks_fts.visibility, "
        "chunks_fts.layer, c.heading_path, c.content, bm25(chunks_fts) AS bm25_score "
        "FROM chunks_fts "
        "JOIN chunks c ON c.chunk_id = chunks_fts.chunk_id "
        "JOIN pages p ON p.doc_id = chunks_fts.doc_id "
        f"WHERE chunks_fts MATCH ?{clause} "
        "ORDER BY bm25_score ASC, chunks_fts.chunk_id ASC LIMIT ?",
        (match, *params, limit),
    ).fetchall()
    return [
        {
            "chunk_id": row["chunk_id"],
            "doc_id": row["doc_id"],
            "visibility": row["visibility"],
            "layer": row["layer"],
            "heading_path": row["heading_path"],
            "content": row["content"],
            "score": -float(row["bm25_score"]),
            "rank": rank,
        }
        for rank, row in enumerate(rows, start=1)
    ]
