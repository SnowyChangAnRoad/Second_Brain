"""M2.2 FTS5 中文预分词索引离线单测（临时目录 + 脱敏合成文档）。"""

from __future__ import annotations

from pathlib import Path

import pytest

from second_brain.index.db import init_db
from second_brain.index.fts import search_chunks, search_pages, sync_document, sync_vault
from second_brain.models import (
    Scope,
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    render_vault_markdown,
)

PUBLIC_REL = "public/raw/firefly/ff_hybrid.md"
PRIVATE_REL = "private/raw/plan/plan_private.md"


def _write_doc(
    vault: Path,
    rel: str,
    *,
    doc_id: str,
    body: str,
    visibility: Visibility = Visibility.PUBLIC,
    source_type: SourceType = SourceType.FIREFLY,
    title: str = "合成文档",
    **fields,
) -> Path:
    fm = VaultFrontmatter(
        id=doc_id,
        title=title,
        source_type=source_type,
        source_path=f"sample/{doc_id}.md",
        source_hash=compute_source_hash(body),
        visibility=visibility,
        updated_at="2026-12-01",
        layer=VaultLayer.RAW,
        **fields,
    )
    path = vault / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_vault_markdown(fm, body), encoding="utf-8", newline="\n")
    return path


@pytest.fixture()
def conn(tmp_path: Path):
    connection = init_db(tmp_path / "brain.db")
    try:
        yield connection
    finally:
        connection.close()


def _sync_one(conn, vault: Path, rel: str) -> str:
    from second_brain.index.db import load_vault_documents

    doc = next(d for d in load_vault_documents(vault) if d.vault_path == rel)
    return sync_document(conn, doc)


# ---------------------------------------------------------------------------
# 写入与查询
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("table", ["pages_fts", "chunks_fts"])
@pytest.mark.parametrize("column, stale", [("visibility", "private"), ("layer", "wiki")])
def test_sync_repairs_stale_scope_and_layer(tmp_path: Path, conn, table, column, stale) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_hybrid", body="同步测试")
    sync_vault(conn, vault)
    conn.execute(f"UPDATE {table} SET {column} = ?", (stale,))
    assert sync_vault(conn, vault)["update"] == 1
    assert tuple(conn.execute(f"SELECT visibility, layer FROM {table}").fetchone()) == (
        "public", "raw",
    )
    before = conn.total_changes
    assert sync_vault(conn, vault)["skip"] == 1
    assert conn.total_changes == before


@pytest.mark.parametrize("table", ["pages_fts", "chunks_fts"])
def test_sync_repairs_duplicate_rows(tmp_path: Path, conn, table) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_hybrid", body="duplicatecheck")
    sync_vault(conn, vault)
    conn.execute(f"INSERT INTO {table} SELECT * FROM {table}")
    assert conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 2
    assert sync_vault(conn, vault)["update"] == 1
    assert len(search_pages(conn, "duplicatecheck")) == 1
    assert len(search_chunks(conn, "duplicatecheck")) == 1
    before = conn.total_changes
    assert sync_vault(conn, vault)["skip"] == 1
    assert conn.total_changes == before


def test_chinese_query_hits_pages_and_chunks(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        PUBLIC_REL,
        doc_id="ff_hybrid",
        title="混合检索方案",
        body="混合检索结合了全文检索与向量召回。",
    )
    assert sync_vault(conn, vault) == {"insert": 1, "update": 0, "skip": 0}

    pages = search_pages(conn, "混合检索")
    assert pages
    assert pages[0]["doc_id"] == "ff_hybrid"
    assert pages[0]["rank"] == 1
    assert pages[0]["visibility"] == "public"

    chunks = search_chunks(conn, "混合检索")
    assert chunks
    assert chunks[0]["doc_id"] == "ff_hybrid"
    assert chunks[0]["chunk_id"].startswith("ff_hybrid#c")
    assert chunks[0]["content"]
    assert {"chunk_id", "doc_id", "score", "rank"} <= set(chunks[0])

    row = conn.execute("SELECT visibility, layer FROM pages_fts").fetchone()
    assert (row["visibility"], row["layer"]) == ("public", "raw")


def test_english_and_numbers_searchable(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        PUBLIC_REL,
        doc_id="ff_mixed",
        body="RAG 系统使用 PyTorch 2.0 构建。",
    )
    sync_vault(conn, vault)

    assert search_pages(conn, "PyTorch")
    assert search_chunks(conn, "PyTorch")
    assert search_pages(conn, "2.0")
    assert search_chunks(conn, "RAG")


def test_title_summary_and_tags_are_searchable(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        PUBLIC_REL,
        doc_id="ff_meta",
        title="向量数据库",
        summary="摘要独有内容",
        tags=["标签独有"],
        body="# 其他\n\n正文与检索词无关。",
    )
    sync_vault(conn, vault)

    assert [hit["doc_id"] for hit in search_pages(conn, "向量数据库")] == ["ff_meta"]
    assert [hit["doc_id"] for hit in search_pages(conn, "摘要独有")] == ["ff_meta"]
    assert [hit["doc_id"] for hit in search_pages(conn, "标签独有")] == ["ff_meta"]


def test_visibility_isolation_on_both_tables(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_public", body="公开文档记录普通内容。")
    _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_private",
        title="私有记录",
        body="金丝雀私密词仅存在于私有库。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    sync_vault(conn, vault)

    assert search_pages(conn, "金丝雀私密词") == []
    assert search_chunks(conn, "金丝雀私密词") == []
    assert search_pages(conn, "金丝雀私密词", scope=Scope.PRIVATE)
    assert search_chunks(conn, "金丝雀私密词", scope=Scope.PRIVATE)
    assert search_pages(conn, "金丝雀私密词", scope=Scope.ALL)
    assert search_pages(conn, "公开文档", scope=Scope.PRIVATE) == []


def test_results_are_stably_ordered(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, "public/raw/firefly/ff_a.md", doc_id="ff_a", body="共同主题词出现在这里。")
    _write_doc(vault, "public/raw/firefly/ff_b.md", doc_id="ff_b", body="共同主题词也出现在这里。")
    sync_vault(conn, vault)

    first = search_pages(conn, "共同主题词")
    second = search_pages(conn, "共同主题词")

    assert [hit["doc_id"] for hit in first] == [hit["doc_id"] for hit in second] == ["ff_a", "ff_b"]
    assert [hit["rank"] for hit in first] == [1, 2]
    assert len(search_pages(conn, "共同主题词", limit=1)) == 1


def test_empty_and_unmatched_queries_return_empty(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_hybrid", body="混合检索说明。")
    sync_vault(conn, vault)

    assert search_pages(conn, "") == []
    assert search_pages(conn, "   ") == []
    assert search_chunks(conn, "") == []
    assert search_chunks(conn, "zznottfoundzz") == []
    assert search_pages(conn, "混合检索", limit=0) == []


# ---------------------------------------------------------------------------
# 幂等与增量
# ---------------------------------------------------------------------------


def test_repeat_sync_skips_without_duplicate_fts_rows(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_hybrid", body="混合检索说明。")
    _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_private",
        body="私有笔记正文。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    assert sync_vault(conn, vault) == {"insert": 2, "update": 0, "skip": 0}
    assert sync_vault(conn, vault) == {"insert": 0, "update": 0, "skip": 2}

    assert conn.execute("SELECT count(*) FROM pages_fts").fetchone()[0] == 2
    chunk_total = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
    assert conn.execute("SELECT count(*) FROM chunks_fts").fetchone()[0] == chunk_total


def test_body_update_removes_old_terms(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        PUBLIC_REL,
        doc_id="ff_hybrid",
        body="# 检索\n\n混合检索方案说明。",
    )
    sync_vault(conn, vault)
    assert search_chunks(conn, "混合检索")

    _write_doc(
        vault,
        PUBLIC_REL,
        doc_id="ff_hybrid",
        body="# 语义搜索\n\n语义搜索方案说明。",
    )
    assert _sync_one(conn, vault, PUBLIC_REL) == "update"

    assert search_chunks(conn, "混合检索") == []
    assert search_pages(conn, "混合检索") == []
    assert search_chunks(conn, "语义搜索")

    page_rows = conn.execute("SELECT count(*) FROM pages_fts").fetchone()[0]
    assert page_rows == 1
    chunk_rows = conn.execute("SELECT count(*) FROM chunks_fts").fetchone()[0]
    assert chunk_rows == conn.execute("SELECT count(*) FROM chunks").fetchone()[0]


def test_frontmatter_cosmetic_change_does_not_rebuild_fts(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    target = _write_doc(
        vault,
        PUBLIC_REL,
        doc_id="ff_hybrid",
        title="合成标题",
        body="# 主题\n\n正文内容。",
    )
    sync_vault(conn, vault)
    before = conn.execute("SELECT rowid FROM pages_fts WHERE doc_id = ?", ("ff_hybrid",)).fetchone()[0]

    text = target.read_text(encoding="utf-8")
    target.write_text(text.replace("---\n", "---\n# 仅排版注释\n", 1), encoding="utf-8", newline="\n")

    assert _sync_one(conn, vault, PUBLIC_REL) == "update"
    after = conn.execute("SELECT rowid FROM pages_fts WHERE doc_id = ?", ("ff_hybrid",)).fetchone()[0]
    assert after == before
    assert conn.execute("SELECT count(*) FROM pages_fts").fetchone()[0] == 1
