"""M2.1 数据库基础、Vault 读取与 pages/chunks 写入离线单测（临时目录 + 脱敏合成文档）。"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from second_brain.index.chunker import estimate_tokens
from second_brain.index.db import (
    connect,
    index_document,
    index_vault,
    init_db,
    load_vault_documents,
)
from second_brain.models import (
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    render_vault_markdown,
)

BODY = "# 一级标题\n\n第一段正文。\n\n## 二级标题\n\n第二段正文。"


def _write_doc(
    vault: Path,
    rel: str,
    *,
    doc_id: str,
    body: str = BODY,
    visibility: Visibility = Visibility.PUBLIC,
    source_type: SourceType = SourceType.FIREFLY,
    layer: VaultLayer = VaultLayer.RAW,
    title: str = "合成文档",
    source_path: str | None = None,
    **fields,
) -> Path:
    fm = VaultFrontmatter(
        id=doc_id,
        title=title,
        source_type=source_type,
        source_path=source_path or f"sample/{doc_id}.md",
        source_hash=compute_source_hash(body),
        visibility=visibility,
        updated_at=fields.pop("updated_at", "2026-12-01"),
        layer=layer,
        **fields,
    )
    path = vault / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_vault_markdown(fm, body), encoding="utf-8", newline="\n")
    return path


def _vec(dim: int) -> str:
    return "[" + ",".join(["0.1"] * dim) + "]"


@pytest.fixture()
def conn(tmp_path: Path):
    connection = init_db(tmp_path / "db" / "brain.db")
    try:
        yield connection
    finally:
        connection.close()


# ---------------------------------------------------------------------------
# 连接与 schema
# ---------------------------------------------------------------------------


def test_connection_pragmas_and_contract_tables(tmp_path: Path) -> None:
    connection = init_db(tmp_path / "brain.db")
    try:
        assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert connection.execute("PRAGMA synchronous").fetchone()[0] == 1
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert connection.execute("PRAGMA busy_timeout").fetchone()[0] == 5000

        names = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master").fetchall()
        }
        for table in (
            "meta",
            "pages",
            "chunks",
            "pages_fts",
            "chunks_fts",
            "chunk_vec_map",
            "vec_chunks",
            "entities",
            "page_entities",
            "links",
            "facts",
            "review_queue",
            "ingest_log",
        ):
            assert table in names

        connection.execute(
            "INSERT INTO vec_chunks(rowid, embedding) VALUES (1, ?)", (_vec(512),)
        )
        assert connection.execute("SELECT count(*) FROM vec_chunks").fetchone()[0] == 1
    finally:
        connection.close()

    reopened = connect(tmp_path / "brain.db")
    try:
        assert reopened.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert reopened.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    finally:
        reopened.close()


def test_custom_embedding_dimension(tmp_path: Path) -> None:
    connection = init_db(tmp_path / "brain.db", dimension=1024)
    try:
        connection.execute(
            "INSERT INTO vec_chunks(rowid, embedding) VALUES (1, ?)", (_vec(1024),)
        )
        with pytest.raises(sqlite3.OperationalError):
            connection.execute(
                "INSERT INTO vec_chunks(rowid, embedding) VALUES (2, ?)", (_vec(512),)
            )
    finally:
        connection.close()


# ---------------------------------------------------------------------------
# Vault 读取
# ---------------------------------------------------------------------------


def test_load_vault_documents_scopes_layers_and_order(tmp_path: Path) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, "public/raw/firefly/ff_public.md", doc_id="ff_public")
    _write_doc(
        vault,
        "private/raw/plan/plan_private.md",
        doc_id="plan_private",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    _write_doc(
        vault,
        "public/wiki/wiki_public.md",
        doc_id="wiki_public",
        source_type=SourceType.MANUAL,
        layer=VaultLayer.WIKI,
    )
    # 白名单目录之外的文件必须被忽略（内容非法，一旦误读就会报错）。
    ignored = vault / "public" / "notes" / "ignored.md"
    ignored.parent.mkdir(parents=True)
    ignored.write_text("not a vault document", encoding="utf-8")

    docs = load_vault_documents(vault)

    assert [d.vault_path for d in docs] == [
        "private/raw/plan/plan_private.md",
        "public/raw/firefly/ff_public.md",
        "public/wiki/wiki_public.md",
    ]
    assert [d.frontmatter.visibility for d in docs] == [
        Visibility.PRIVATE,
        Visibility.PUBLIC,
        Visibility.PUBLIC,
    ]
    assert [d.frontmatter.layer for d in docs] == [
        VaultLayer.RAW,
        VaultLayer.RAW,
        VaultLayer.WIKI,
    ]


def test_visibility_mismatch_is_not_swallowed(tmp_path: Path) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        "public/raw/firefly/bad.md",
        doc_id="ff_bad",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.MANUAL,
    )

    with pytest.raises(ValueError, match="Invalid vault document"):
        load_vault_documents(vault)


def test_missing_frontmatter_raises(tmp_path: Path) -> None:
    vault = tmp_path / "vault"
    target = vault / "public" / "raw" / "firefly" / "plain.md"
    target.parent.mkdir(parents=True)
    target.write_text("# 无 frontmatter\n\n正文。", encoding="utf-8", newline="\n")

    with pytest.raises(ValueError, match="Missing YAML frontmatter"):
        load_vault_documents(vault)


# ---------------------------------------------------------------------------
# pages / chunks 写入
# ---------------------------------------------------------------------------


def _index_single(vault: Path, conn, rel: str = "public/raw/firefly/ff_demo.md"):
    path = vault / rel
    doc = next(d for d in load_vault_documents(vault) if d.vault_path == rel)
    return path, doc, index_document(conn, doc)


def test_page_fields_follow_contract(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        "public/raw/firefly/ff_demo.md",
        doc_id="ff_demo",
        title="合成标题",
        tags=["plan", "sample", "plan"],
        summary="合成摘要",
        created_at="2026-11-01",
    )
    _, doc, action = _index_single(vault, conn)

    assert action == "insert"
    row = conn.execute("SELECT * FROM pages WHERE doc_id = ?", ("ff_demo",)).fetchone()
    fm = doc.frontmatter
    assert row["doc_id"] == "ff_demo"
    assert row["layer"] == "raw"
    assert row["visibility"] == "public"
    assert row["source_type"] == "firefly"
    assert row["source_path"] == "sample/ff_demo.md"
    assert row["vault_path"] == "public/raw/firefly/ff_demo.md"
    assert row["source_hash"] == fm.source_hash
    assert row["file_hash"] == doc.file_hash
    assert row["title"] == "合成标题"
    assert row["summary"] == "合成摘要"
    assert row["status"] == "active"
    assert row["supersedes_id"] is None
    assert json.loads(row["tags_json"]) == ["plan", "sample"]
    frontmatter = json.loads(row["frontmatter_json"])
    assert frontmatter["id"] == "ff_demo"
    assert frontmatter["tags"] == ["plan", "sample"]
    assert row["word_count"] == estimate_tokens(doc.body)
    assert row["created_at"] == "2026-11-01"
    assert row["updated_at"] == "2026-12-01"
    assert row["indexed_at"]


def test_chunks_keep_heading_path_and_char_offsets(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, "public/raw/firefly/ff_demo.md", doc_id="ff_demo")
    _, doc, _ = _index_single(vault, conn)

    rows = conn.execute(
        "SELECT * FROM chunks WHERE doc_id = ? ORDER BY chunk_index", ("ff_demo",)
    ).fetchall()
    assert len(rows) == 2
    assert [r["chunk_index"] for r in rows] == [0, 1]
    assert [r["heading_path"] for r in rows] == ["一级标题", "一级标题 > 二级标题"]
    assert [r["chunk_id"] for r in rows] == ["ff_demo#c0000", "ff_demo#c0001"]
    for row in rows:
        assert row["visibility"] == "public"
        assert row["layer"] == "raw"
        assert row["content"] == doc.body[row["char_start"] : row["char_end"]]
        assert row["content_hash"] == compute_source_hash(row["content"])
        assert row["token_estimate"] > 0


def test_reindex_same_content_skips_without_duplicates(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, "public/raw/firefly/ff_demo.md", doc_id="ff_demo")
    _, doc, first = _index_single(vault, conn)
    before = conn.execute("SELECT indexed_at FROM pages WHERE doc_id = ?", ("ff_demo",)).fetchone()

    second = index_document(conn, doc)

    assert (first, second) == ("insert", "skip")
    assert conn.execute("SELECT count(*) FROM pages").fetchone()[0] == 1
    assert conn.execute("SELECT count(*) FROM chunks").fetchone()[0] == 2
    after = conn.execute("SELECT indexed_at FROM pages WHERE doc_id = ?", ("ff_demo",)).fetchone()
    assert after["indexed_at"] == before["indexed_at"]


def test_body_change_replaces_old_chunks(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, "public/raw/firefly/ff_demo.md", doc_id="ff_demo")
    _index_single(vault, conn)

    new_body = "# 一级标题\n\n更新后的第一段。\n\n## 二级标题\n\n更新后的第二段。"
    _write_doc(vault, "public/raw/firefly/ff_demo.md", doc_id="ff_demo", body=new_body)
    _, doc, action = _index_single(vault, conn)

    assert action == "update"
    rows = conn.execute(
        "SELECT content, char_start, char_end FROM chunks WHERE doc_id = ? ORDER BY chunk_index",
        ("ff_demo",),
    ).fetchall()
    assert len(rows) == 2
    contents = [r["content"] for r in rows]
    assert "更新后的第一段。" in contents[0]
    assert "更新后的第二段。" in contents[1]
    assert all("第一段正文。" not in c for c in contents)
    for row in rows:
        assert row["content"] == doc.body[row["char_start"] : row["char_end"]]
    page = conn.execute("SELECT file_hash, source_hash FROM pages WHERE doc_id = ?", ("ff_demo",)).fetchone()
    assert page["file_hash"] == doc.file_hash
    assert page["source_hash"] == doc.frontmatter.source_hash


def test_vault_path_unique_when_doc_id_changes(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, "public/raw/firefly/ff_demo.md", doc_id="ff_old")
    stack = [d for d in load_vault_documents(vault)]
    index_document(conn, stack[0])

    _write_doc(vault, "public/raw/firefly/ff_demo.md", doc_id="ff_new")
    index_document(conn, load_vault_documents(vault)[0])

    rows = conn.execute("SELECT doc_id FROM pages").fetchall()
    assert [r["doc_id"] for r in rows] == ["ff_new"]
    assert conn.execute("SELECT doc_id FROM chunks").fetchall()[0]["doc_id"] == "ff_new"


def test_supersedes_id_reference_rules(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, "public/raw/firefly/ff_a.md", doc_id="ff_a")
    _write_doc(
        vault,
        "public/raw/firefly/ff_b.md",
        doc_id="ff_b",
        supersedes=["ff_a"],
    )
    _write_doc(
        vault,
        "public/raw/firefly/ff_c.md",
        doc_id="ff_c",
        supersedes=["ff_missing"],
    )
    _write_doc(
        vault,
        "public/raw/firefly/ff_d.md",
        doc_id="ff_d",
        supersedes=["ff_a", "ff_c"],
    )
    index_vault(conn, vault)

    rows = {
        r["doc_id"]: r["supersedes_id"]
        for r in conn.execute("SELECT doc_id, supersedes_id FROM pages").fetchall()
    }
    assert rows == {
        "ff_a": None,
        "ff_b": "ff_a",
        "ff_c": None,
        "ff_d": None,
    }


def test_index_vault_counts_and_visibility(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, "public/raw/firefly/ff_public.md", doc_id="ff_public")
    _write_doc(
        vault,
        "private/raw/plan/plan_private.md",
        doc_id="plan_private",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )

    assert index_vault(conn, vault) == {"insert": 2, "update": 0, "skip": 0}
    assert index_vault(conn, vault) == {"insert": 0, "update": 0, "skip": 2}

    counts = dict(
        conn.execute("SELECT visibility, count(*) FROM pages GROUP BY visibility").fetchall()
    )
    assert counts == {"public": 1, "private": 1}
    chunk_counts = dict(
        conn.execute("SELECT visibility, count(*) FROM chunks GROUP BY visibility").fetchall()
    )
    assert chunk_counts == {"public": 2, "private": 2}
