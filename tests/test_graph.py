"""M2.4 双链、supersedes、标签、实体与邻居查询离线单测（临时目录 + 脱敏合成文档）。"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from second_brain.index import fts, graph
from second_brain.index.db import init_db
from second_brain.models import (
    Scope,
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    render_vault_markdown,
)

PUBLIC_A = "public/raw/firefly/ff_alpha.md"
PUBLIC_B = "public/raw/firefly/ff_beta.md"
PUBLIC_C = "public/raw/firefly/ff_gamma.md"
PRIVATE_REL = "private/raw/plan/plan_delta.md"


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


def _build(conn, vault: Path) -> dict[str, int]:
    fts.sync_vault(conn, vault)
    return graph.sync_vault(conn, vault)


def _links(conn, doc_id: str) -> list:
    return conn.execute(
        "SELECT src_doc_id, dst_doc_id, raw_target, link_type, visibility, is_resolved "
        "FROM links WHERE src_doc_id = ? ORDER BY link_id",
        (doc_id,),
    ).fetchall()


@pytest.fixture()
def conn(tmp_path: Path):
    connection = init_db(tmp_path / "brain.db")
    try:
        yield connection
    finally:
        connection.close()


# ---------------------------------------------------------------------------
# 解析
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("source, target", [(PUBLIC_A, PUBLIC_B), (PUBLIC_B, PUBLIC_A)])
def test_full_sync_resolves_in_either_order(tmp_path: Path, conn, source, target) -> None:
    vault = tmp_path / "vault"
    src = Path(source).stem
    dst = Path(target).stem
    _write_doc(vault, source, doc_id=src, body=f"[[{dst}]]", supersedes=[dst], entities=["共享"])
    path = _write_doc(vault, target, doc_id=dst, body="目标", entities=["共享", "独有"])
    sql = "SELECT supersedes_id FROM pages WHERE doc_id = ?"
    _build(conn, vault)
    assert conn.execute(sql, (src,)).fetchone()[0] == dst
    before = conn.total_changes
    _build(conn, vault)
    assert conn.total_changes == before

    path.unlink()
    _build(conn, vault)
    assert conn.execute(sql, (src,)).fetchone()[0] is None
    assert [(r["dst_doc_id"], r["is_resolved"]) for r in _links(conn, src)] == [(None, 0)] * 2
    assert [r[0] for r in conn.execute("SELECT name FROM entities")] == ["共享"]
    assert not conn.execute("PRAGMA foreign_key_check").fetchall()

    _write_doc(vault, target, doc_id=dst, body="恢复目标")
    _build(conn, vault)
    assert conn.execute(sql, (src,)).fetchone()[0] == dst
    assert [(r["dst_doc_id"], r["is_resolved"]) for r in _links(conn, src)] == [(dst, 1)] * 2


def test_full_sync_clears_invalid_supersedes(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body="甲", supersedes=["plan_delta"])
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body="乙", supersedes=["ff_alpha", "ff_missing"])
    _write_doc(vault, PRIVATE_REL, doc_id="plan_delta", body="丙",
               visibility=Visibility.PRIVATE, source_type=SourceType.PLAN)
    fts.sync_vault(conn, vault)
    conn.execute("UPDATE pages SET supersedes_id = 'plan_delta'")
    graph.sync_vault(conn, vault)
    assert not conn.execute("SELECT 1 FROM pages WHERE supersedes_id IS NOT NULL").fetchall()
    assert _links(conn, "ff_alpha")[0]["is_resolved"] == 0
    assert [r["is_resolved"] for r in _links(conn, "ff_beta")] == [1, 0]


def test_parse_wikilinks_keeps_real_target() -> None:
    links = graph.parse_wikilinks("见 [[ff_beta]] 与 [[ff_gamma|伽马笔记]]。\n\n另见 [[ff_missing]]。")

    assert [link.raw_target for link in links] == ["ff_beta", "ff_gamma", "ff_missing"]
    assert [link.display for link in links] == ["ff_beta", "伽马笔记", "ff_missing"]
    assert links[1].raw_target != links[1].display
    assert "[[ff_beta]]" in links[0].context
    assert "[[ff_missing]]" not in links[0].context


def test_dead_links_are_kept_with_null_dst(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body="参见 [[ff_beta]] 与 [[ff_missing]]。")
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body="被引用页。")
    _build(conn, vault)

    rows = _links(conn, "ff_alpha")
    assert len(rows) == 2
    assert (rows[0]["dst_doc_id"], rows[0]["is_resolved"]) == ("ff_beta", 1)
    assert (rows[0]["link_type"], rows[0]["visibility"]) == ("wikilink", "public")
    assert (rows[1]["dst_doc_id"], rows[1]["is_resolved"], rows[1]["raw_target"]) == (
        None,
        0,
        "ff_missing",
    )


def test_display_text_is_not_used_as_target(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body="参见 [[ff_beta|完全不同的显示词]]。")
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body="目标页。")
    _build(conn, vault)

    link = _links(conn, "ff_alpha")[0]
    assert (link["raw_target"], link["dst_doc_id"], link["is_resolved"]) == ("ff_beta", "ff_beta", 1)


def test_target_resolves_by_title_and_alias(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body="见 [[文档乙]] 与 [[乙别名]]。")
    _write_doc(
        vault,
        PUBLIC_B,
        doc_id="ff_beta",
        title="文档乙",
        aliases=["乙别名"],
        body="目标页。",
    )
    _build(conn, vault)

    rows = _links(conn, "ff_alpha")
    assert [row["dst_doc_id"] for row in rows] == ["ff_beta", "ff_beta"]
    assert [row["is_resolved"] for row in rows] == [1, 1]


# ---------------------------------------------------------------------------
# supersedes 与标签
# ---------------------------------------------------------------------------


def test_supersedes_links_preserve_order(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        PUBLIC_A,
        doc_id="ff_alpha",
        supersedes=["ff_old", "ff_missing"],
        body="更新后的版本。",
    )
    _write_doc(vault, PUBLIC_B, doc_id="ff_old", body="旧版内容。")
    _build(conn, vault)

    rows = conn.execute(
        "SELECT raw_target, dst_doc_id, is_resolved FROM links "
        "WHERE link_type = 'supersedes' ORDER BY link_id"
    ).fetchall()
    assert [row["raw_target"] for row in rows] == ["ff_old", "ff_missing"]
    assert (rows[0]["dst_doc_id"], rows[0]["is_resolved"]) == ("ff_old", 1)
    assert (rows[1]["dst_doc_id"], rows[1]["is_resolved"]) == (None, 0)
    assert conn.execute(
        "SELECT supersedes_id FROM pages WHERE doc_id = ?", ("ff_alpha",)
    ).fetchone()["supersedes_id"] is None


def test_tags_keep_order_and_dedupe(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        PUBLIC_A,
        doc_id="ff_alpha",
        tags=["乙", "甲", "乙", " 甲 "],
        body="正文与标签无关。",
    )
    _build(conn, vault)

    tags_json = conn.execute(
        "SELECT tags_json FROM pages WHERE doc_id = ?", ("ff_alpha",)
    ).fetchone()["tags_json"]
    assert json.loads(tags_json) == ["乙", "甲"]


# ---------------------------------------------------------------------------
# 实体
# ---------------------------------------------------------------------------


def test_tag_only_update_and_noop_sync(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body="[[ff_beta]]", tags=["旧标签", "共享"])
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body="乙", entities=["共享"])
    _build(conn, vault)
    assert {r["name"] for r in graph.list_entities(conn, "ff_alpha")} == {"旧标签", "共享"}
    link_id = conn.execute("SELECT link_id FROM links").fetchone()[0]

    _write_doc(
        vault, PUBLIC_A, doc_id="ff_alpha", body="[[ff_beta]]",
        tags=["新标签", "RAG"], entities=["rag"],
    )
    _build(conn, vault)
    assert {r["name"] for r in graph.list_entities(conn, "ff_alpha")} == {"新标签", "rag"}
    assert {r[0] for r in conn.execute("SELECT name FROM entities")} == {"新标签", "rag", "共享"}
    assert conn.execute("SELECT link_id FROM links").fetchone()[0] == link_id
    before = conn.total_changes
    graph.sync_vault(conn, vault)
    assert conn.total_changes == before


def test_late_id_and_alias_change_recheck_unchanged_source(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault, PUBLIC_A, doc_id="ff_alpha", body="[[旧名]] [[新名]] [[ff_beta]]",
        supersedes=["ff_beta"],
    )
    _write_doc(vault, PUBLIC_C, doc_id="ff_gamma", body="丙", aliases=["旧名", "ff_beta"])
    _build(conn, vault)
    sql = "SELECT supersedes_id FROM pages WHERE doc_id = 'ff_alpha'"
    assert conn.execute(sql).fetchone()[0] is None
    assert [(r["dst_doc_id"], r["is_resolved"]) for r in _links(conn, "ff_alpha")] == [
        ("ff_gamma", 1), (None, 0), ("ff_gamma", 1), (None, 0),
    ]

    _write_doc(vault, PUBLIC_C, doc_id="ff_gamma", body="丙", aliases=["新名", "ff_beta"])
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body="乙")
    _build(conn, vault)
    assert conn.execute(sql).fetchone()[0] == "ff_beta"
    assert [(r["dst_doc_id"], r["is_resolved"]) for r in _links(conn, "ff_alpha")] == [
        (None, 0), ("ff_gamma", 1), ("ff_beta", 1), ("ff_beta", 1),
    ]


def test_entities_are_reused_across_documents(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", entities=["混合检索", "Jieba"], body="甲。")
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", entities=[" jieba "], body="乙。")
    _build(conn, vault)

    rows = conn.execute(
        "SELECT entity_id, name, normalized_name, entity_type, visibility "
        "FROM entities ORDER BY normalized_name"
    ).fetchall()
    assert [row["normalized_name"] for row in rows] == ["jieba", "混合检索"]
    assert all(row["entity_type"] == "concept" for row in rows)
    assert all(row["visibility"] == "public" for row in rows)
    assert conn.execute("SELECT count(*) FROM page_entities").fetchone()[0] == 3

    jieba_id = next(row["entity_id"] for row in rows if row["normalized_name"] == "jieba")
    pair_docs = [
        row["doc_id"]
        for row in conn.execute(
            "SELECT doc_id FROM page_entities WHERE entity_id = ? ORDER BY doc_id", (jieba_id,)
        )
    ]
    assert pair_docs == ["ff_alpha", "ff_beta"]

    before = sorted(row["entity_id"] for row in rows)
    _build(conn, vault)
    after = sorted(
        row["entity_id"] for row in conn.execute("SELECT entity_id FROM entities")
    )
    assert before == after


def test_relations_do_not_accumulate_on_reindex(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        PUBLIC_A,
        doc_id="ff_alpha",
        body="参见 [[ff_beta]]。",
        entities=["混合检索"],
    )
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body="目标页。", entities=["混合检索"])

    _build(conn, vault)
    first = {
        table: conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        for table in ("links", "entities", "page_entities")
    }
    graph.sync_vault(conn, vault)
    second = {
        table: conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        for table in ("links", "entities", "page_entities")
    }

    assert first == second == {"links": 1, "entities": 1, "page_entities": 2}


def test_body_update_drops_stale_relations(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        PUBLIC_A,
        doc_id="ff_alpha",
        body="参见 [[ff_beta]]。",
        entities=["旧实体"],
    )
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body="目标页。")
    _write_doc(vault, PUBLIC_C, doc_id="ff_gamma", body="另一页。")
    _build(conn, vault)
    assert [row["dst_doc_id"] for row in _links(conn, "ff_alpha")] == ["ff_beta"]

    _write_doc(
        vault,
        PUBLIC_A,
        doc_id="ff_alpha",
        body="改为参见 [[ff_gamma]]。",
        entities=["新实体"],
    )
    _build(conn, vault)

    assert [row["dst_doc_id"] for row in _links(conn, "ff_alpha")] == ["ff_gamma"]
    names = [row["name"] for row in graph.list_entities(conn, "ff_alpha")]
    assert names == ["新实体"]
    assert conn.execute(
        "SELECT count(*) FROM entities WHERE name = ?", ("旧实体",)
    ).fetchone()[0] == 0


# ---------------------------------------------------------------------------
# 邻居查询
# ---------------------------------------------------------------------------


def test_neighbors_depth_one_and_two(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body="指向 [[ff_beta]]。")
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body="指向 [[ff_gamma]]。")
    _write_doc(vault, PUBLIC_C, doc_id="ff_gamma", body="链尾。")
    _build(conn, vault)

    one = graph.get_neighbors(conn, "ff_alpha", depth=1)
    assert [(hit["doc_id"], hit["depth"], hit["via_doc_id"]) for hit in one] == [
        ("ff_beta", 1, "ff_alpha")
    ]
    assert one[0]["path"] == ["ff_alpha", "ff_beta"]

    two = graph.get_neighbors(conn, "ff_alpha", depth=2)
    assert [(hit["doc_id"], hit["depth"]) for hit in two] == [("ff_beta", 1), ("ff_gamma", 2)]
    assert two[1]["path"] == ["ff_alpha", "ff_beta", "ff_gamma"]
    assert two[1]["via_doc_id"] == "ff_beta"


def test_neighbors_are_stably_ordered(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body="指向 [[ff_gamma]] 与 [[ff_beta]]。")
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body="乙。")
    _write_doc(vault, PUBLIC_C, doc_id="ff_gamma", body="丙。")
    _build(conn, vault)

    first = [hit["doc_id"] for hit in graph.get_neighbors(conn, "ff_alpha", depth=1)]
    second = [hit["doc_id"] for hit in graph.get_neighbors(conn, "ff_alpha", depth=1)]
    assert first == second == ["ff_beta", "ff_gamma"]


def test_invalid_depth_is_rejected(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body="孤立页。")
    _build(conn, vault)

    for depth in (0, 3, -1):
        with pytest.raises(ValueError):
            graph.get_neighbors(conn, "ff_alpha", depth=depth)


def test_public_neighbors_never_cross_into_private(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body="公开页。")
    _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_delta",
        body="私密页不应被公开邻居查到。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    _build(conn, vault)

    # 跨可见性双链不解析，public 文档不会指向 private 页面。
    assert graph.get_neighbors(conn, "ff_alpha", depth=2) == []
    assert graph.get_neighbors(conn, "ff_alpha", depth=2, scope=Scope.PRIVATE) == []

    # 即便存在跨可见性的坏链，SQL 层过滤也必须拦住。
    with conn:
        conn.execute(
            "INSERT INTO links (src_doc_id, dst_doc_id, raw_target, link_type, visibility, "
            "context, is_resolved) VALUES (?, ?, ?, 'wikilink', 'public', '', 1)",
            ("ff_alpha", "plan_delta", "plan_delta"),
        )
    assert graph.get_neighbors(conn, "ff_alpha", depth=2) == []
    assert [hit["doc_id"] for hit in graph.get_neighbors(conn, "ff_alpha", depth=2, scope=Scope.ALL)] == [
        "plan_delta"
    ]


def test_entity_reads_respect_scope(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", entities=["公开实体"], body="公开页。")
    _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_delta",
        entities=["私有实体"],
        body="私有页。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    _build(conn, vault)

    assert [row["name"] for row in graph.list_entities(conn, "ff_alpha")] == ["公开实体"]
    assert graph.list_entities(conn, "plan_delta") == []
    assert [row["name"] for row in graph.list_entities(conn, "plan_delta", scope=Scope.PRIVATE)] == [
        "私有实体"
    ]


# ---------------------------------------------------------------------------
# M3.3-A 唯一解析与定域读取
# ---------------------------------------------------------------------------


def test_ambiguous_title_is_never_guessed(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_one", title="同名页", body="甲。")
    _write_doc(vault, PUBLIC_B, doc_id="ff_two", title="同名页", body="乙。")
    _write_doc(vault, PUBLIC_C, doc_id="ff_src", title="来源页", body="参见 [[同名页]]。")
    _build(conn, vault)

    rows = _links(conn, "ff_src")
    assert [(row["dst_doc_id"], row["is_resolved"]) for row in rows] == [(None, 0)]
    # 未解析原目标必须保留供检查，不能挑最小 ID。
    assert rows[0]["raw_target"] == "同名页"


def test_exact_doc_id_wins_over_ambiguous_title(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_one", title="同名页", body="甲。")
    _write_doc(vault, PUBLIC_B, doc_id="ff_two", title="同名页", body="乙。")
    _write_doc(vault, PUBLIC_C, doc_id="ff_src", title="来源页", body="见 [[ff_two]]。")
    _build(conn, vault)

    assert [(row["dst_doc_id"], row["is_resolved"]) for row in _links(conn, "ff_src")] == [
        ("ff_two", 1)
    ]


def test_alias_collision_is_ambiguous(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_one", title="甲页", aliases=["共享别名"], body="甲。")
    _write_doc(vault, PUBLIC_B, doc_id="ff_two", title="乙页", aliases=["共享别名"], body="乙。")
    _write_doc(vault, PUBLIC_C, doc_id="ff_src", title="来源页", body="见 [[共享别名]]。")
    _build(conn, vault)

    assert [(row["dst_doc_id"], row["is_resolved"]) for row in _links(conn, "ff_src")] == [
        (None, 0)
    ]


def test_same_page_repeated_hits_stay_unique(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(
        vault,
        PUBLIC_B,
        doc_id="ff_beta",
        title="唯一页",
        aliases=["唯一页", "另一个称呼"],
        body="目标页。",
    )
    _write_doc(
        vault,
        PUBLIC_A,
        doc_id="ff_alpha",
        title="来源页",
        body="见 [[唯一页]] 与 [[另一个称呼]] 与 [[ff_beta]]。",
    )
    _build(conn, vault)

    rows = _links(conn, "ff_alpha")
    assert [(row["dst_doc_id"], row["is_resolved"]) for row in rows] == [
        ("ff_beta", 1),
        ("ff_beta", 1),
        ("ff_beta", 1),
    ]


def test_same_title_in_other_scope_does_not_compete(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", title="星桥", body="公开目标。")
    _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_delta",
        title="星桥",
        body="私有目标。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", title="来源页", body="见 [[星桥]]。")
    _build(conn, vault)

    assert [(row["dst_doc_id"], row["is_resolved"]) for row in _links(conn, "ff_alpha")] == [
        ("ff_beta", 1)
    ]


def test_late_target_then_unique_then_ambiguous_then_restored(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", title="来源页", body="见 [[共用名]]。")
    _build(conn, vault)
    assert [(row["dst_doc_id"], row["is_resolved"]) for row in _links(conn, "ff_alpha")] == [
        (None, 0)
    ]

    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", title="共用名", body="迟到目标。")
    _build(conn, vault)
    assert [(row["dst_doc_id"], row["is_resolved"]) for row in _links(conn, "ff_alpha")] == [
        ("ff_beta", 1)
    ]

    clash = _write_doc(vault, PUBLIC_C, doc_id="ff_gamma", title="共用名", body="另一个同名页。")
    _build(conn, vault)
    assert [(row["dst_doc_id"], row["is_resolved"]) for row in _links(conn, "ff_alpha")] == [
        (None, 0)
    ]

    clash.unlink()
    _build(conn, vault)
    assert [(row["dst_doc_id"], row["is_resolved"]) for row in _links(conn, "ff_alpha")] == [
        ("ff_beta", 1)
    ]


def test_target_index_from_db_is_scope_limited(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", title="公开页", body="公开。")
    _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_delta",
        title="私有页",
        body="私有。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    _build(conn, vault)

    public_index = graph.build_target_index_from_db(conn, visibility="public")
    assert public_index.resolve("公开页", "public") == "ff_beta"
    assert public_index.resolve("ff_beta", "public") == "ff_beta"
    # 定域索引里根本没有私有页面，既不解析标题也不解析 ID。
    assert public_index.resolve("私有页", "public") is None
    assert public_index.resolve("plan_delta", "public") is None

    private_index = graph.build_target_index_from_db(conn, visibility=Visibility.PRIVATE)
    assert private_index.resolve("私有页", "private") == "plan_delta"
    assert private_index.resolve("公开页", "private") is None

    with pytest.raises(ValueError):
        graph.build_target_index_from_db(conn, visibility="all")


def test_scoped_sync_document_uses_injected_index(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", title="公开页", body="公开。")
    private_path = _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_delta",
        title="公开页",
        body="私有。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    source = _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", title="来源页", body="见 [[公开页]]。")
    fts.sync_vault(conn, vault)

    docs = {doc.vault_path: doc for doc in graph.db.load_vault_documents(vault)}
    public_index = graph.build_target_index_from_db(conn, visibility="public")
    graph.sync_document(conn, docs["public/raw/firefly/ff_alpha.md"], targets=public_index)

    assert [(row["dst_doc_id"], row["is_resolved"]) for row in _links(conn, "ff_alpha")] == [
        ("ff_beta", 1)
    ]
    assert private_path.exists() and source.exists()

