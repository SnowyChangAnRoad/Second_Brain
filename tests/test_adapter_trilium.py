"""M1.7 Trilium 适配器离线单测（tmp_path 合成微型 SQLite，不提交二进制库）。"""

from __future__ import annotations

import hashlib
import sqlite3
from collections.abc import Sequence
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import pytest

from second_brain.adapters import trilium as trilium_adapter
from second_brain.adapters.trilium import load_trilium_documents, sync_trilium_vault
from second_brain.models import compute_source_hash, parse_vault_markdown

FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "trilium_sample"
SCHEMA_SQL = (FIXTURE_DIR / "schema.sql").read_text(encoding="utf-8")

CREATED = "2026-11-15 08:00:00.000"
MODIFIED = "2026-11-16 09:30:00.000+0800"
CREATED_ISO = "2026-11-15T08:00:00.000"
MODIFIED_ISO = "2026-11-16T09:30:00.000+08:00"

HTML_BODY = (
    "<h2>合成小标题</h2>"
    '<p>中文正文，参见 <a href="https://example.com/doc">外部链接</a>。</p>'
    "<ul><li>第一项</li><li>第二项</li></ul>"
    '<p><img src="https://example.com/pic.png" alt="外链图"></p>'
    '<p><img src="data:image/png;base64,QUJDREVGRw==" alt="内嵌图"></p>'
)
HTML_MARKDOWN = (
    "## 合成小标题\n\n"
    "中文正文，参见 [外部链接](https://example.com/doc)。\n\n"
    "* 第一项\n* 第二项\n\n"
    "![外链图](https://example.com/pic.png)\n\n"
    "![embedded image stripped]()"
)
CODE_BODY = 'def check(value):\n    if value < 10:\n        return "<tag> `tick`"'
CODE_MARKDOWN = '```\ndef check(value):\n    if value < 10:\n        return "<tag> `tick`"\n```'
MERMAID_BODY = "graph TD\n    A[开始] --> B[结束]"
MERMAID_MARKDOWN = "```mermaid\ngraph TD\n    A[开始] --> B[结束]\n```"


# ---------------------------------------------------------------------------
# 合成快照构造
# ---------------------------------------------------------------------------


def _write_db(
    path: Path,
    *,
    notes: Sequence[tuple[object, ...]],
    branches: Sequence[tuple[object, ...]],
    blobs: Sequence[tuple[object, ...]],
    attributes: Sequence[tuple[object, ...]] = (),
    revisions: Sequence[tuple[object, ...]] = (),
    schema: str = SCHEMA_SQL,
) -> None:
    with closing(sqlite3.connect(path)) as conn:
        conn.executescript(schema)
        conn.executemany(
            "INSERT INTO notes (noteId, title, type, isDeleted, isProtected, blobId,"
            " dateCreated, dateModified) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            notes,
        )
        conn.executemany(
            "INSERT INTO branches (branchId, noteId, parentNoteId, notePosition, isDeleted)"
            " VALUES (?, ?, ?, ?, ?)",
            branches,
        )
        conn.executemany("INSERT INTO blobs (blobId, content) VALUES (?, ?)", blobs)
        conn.executemany(
            "INSERT INTO attributes (attributeId, noteId, type, name, value, isDeleted)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            attributes,
        )
        conn.executemany(
            "INSERT INTO revisions (revisionId, noteId, isDeleted) VALUES (?, ?, ?)",
            revisions,
        )
        conn.commit()


def _exec(db: Path, sql: str) -> None:
    with closing(sqlite3.connect(db)) as conn:
        conn.executescript(sql)
        conn.commit()


def _db_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _parse(target: Path, vault: Path):
    raw = target.read_bytes()
    return parse_vault_markdown(
        raw.decode("utf-8"),
        vault_path=target.relative_to(vault).as_posix(),
        file_bytes=raw,
    )


def _base_rows() -> dict[str, list[tuple[object, ...]]]:
    # RootA 为不受支持的目录类型；Outside 不相连且正文不是合法 UTF-8。
    notes = [
        ("RootA", "根目录", "doc", 0, 0, None, CREATED, MODIFIED),
        ("AbC1", "合成标题", "text", 0, 0, "blob77", CREATED, MODIFIED),
        ("C2", "代码笔记", "code", 0, 0, "blobC2", CREATED, MODIFIED),
        ("M3", "流程图", "mermaid", 0, 0, "blobM3", CREATED, MODIFIED),
        ("Outside", "外部笔记", "text", 0, 0, "blobOut", CREATED, MODIFIED),
    ]
    branches = [
        ("b-root", "RootA", "none", 0, 0),
        ("b-abc", "AbC1", "RootA", 10, 0),
        ("b-code", "C2", "RootA", 20, 0),
        ("b-mermaid", "M3", "RootA", 30, 0),
        ("b-outside", "Outside", "none", 0, 0),
    ]
    blobs = [
        ("blob77", HTML_BODY),
        ("blobC2", CODE_BODY),
        ("blobM3", MERMAID_BODY),
        ("blobOut", b"\xff\xfe\x80"),
    ]
    return {"notes": notes, "branches": branches, "blobs": blobs}


@dataclass(frozen=True)
class _Env:
    db: Path
    vault: Path
    snapshot_dir: Path
    root: Path

    def build(
        self,
        notes: Sequence[tuple[object, ...]],
        branches: Sequence[tuple[object, ...]],
        blobs: Sequence[tuple[object, ...]],
        *,
        attributes: Sequence[tuple[object, ...]] = (),
        revisions: Sequence[tuple[object, ...]] = (),
        schema: str = SCHEMA_SQL,
        name: str = "custom.db",
    ) -> Path:
        db = self.snapshot_dir / name
        _write_db(
            db,
            notes=notes,
            branches=branches,
            blobs=blobs,
            attributes=attributes,
            revisions=revisions,
            schema=schema,
        )
        return db


@pytest.fixture()
def env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> _Env:
    snapshot_dir = tmp_path / "data" / "snapshots"
    snapshot_dir.mkdir(parents=True)
    monkeypatch.setattr(trilium_adapter, "SNAPSHOT_ROOT", snapshot_dir)
    db = snapshot_dir / "trilium_backup.db"
    _write_db(db, **_base_rows())
    return _Env(db=db, vault=tmp_path / "vault", snapshot_dir=snapshot_dir, root=tmp_path)


# ---------------------------------------------------------------------------
# 范围
# ---------------------------------------------------------------------------


def test_empty_or_whitespace_roots_rejected(env: _Env) -> None:
    for roots in ([], (), [""], ["   "]):
        with pytest.raises(ValueError):
            load_trilium_documents(env.db, include_root_note_ids=roots)
    with pytest.raises(ValueError):
        sync_trilium_vault(env.db, env.vault, include_root_note_ids=[])
    assert not env.vault.exists()


def test_unknown_root_rejected(env: _Env) -> None:
    with pytest.raises(ValueError):
        load_trilium_documents(env.db, include_root_note_ids=["Nope"])


def test_deleted_root_rejected(env: _Env) -> None:
    db = env.build(
        notes=[("DelRoot", "已删除根", "text", 1, 0, "bDel", CREATED, MODIFIED)],
        branches=[("b-root", "DelRoot", "none", 0, 0)],
        blobs=[("bDel", "正文")],
        name="deleted_root.db",
    )
    with pytest.raises(ValueError):
        load_trilium_documents(db, include_root_note_ids=["DelRoot"])


def test_whitelist_root_itself_exported(env: _Env) -> None:
    docs = load_trilium_documents(env.db, include_root_note_ids=["AbC1"])
    assert [doc.id for doc in docs] == ["trilium_abc1"]
    assert docs[0].source_path == "trilium://AbC1"


def test_root_scope_exports_exact_id_set(env: _Env) -> None:
    docs = load_trilium_documents(env.db, include_root_note_ids=["RootA"])
    assert {doc.source_path.removeprefix("trilium://") for doc in docs} == {"AbC1", "C2", "M3"}
    assert {doc.id for doc in docs} == {"trilium_abc1", "trilium_c2", "trilium_m3"}


def test_deleted_edges_unconnected_and_ancestors_not_exported(env: _Env) -> None:
    db = env.build(
        notes=[
            ("Above", "父节点", "text", 0, 0, "bAbove", CREATED, MODIFIED),
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("Keep", "保留", "text", 0, 0, "bKeep", CREATED, MODIFIED),
            ("Gone", "已删除笔记", "text", 1, 0, "bGone", CREATED, MODIFIED),
            ("Edge", "删除边", "text", 0, 0, "bEdge", CREATED, MODIFIED),
            ("Outside", "不相连", "text", 0, 0, "bOut", CREATED, MODIFIED),
        ],
        branches=[
            ("b0", "RootA", "Above", 0, 0),
            ("b1", "Keep", "RootA", 0, 0),
            ("b2", "Gone", "RootA", 1, 0),
            ("b3", "Edge", "RootA", 2, 1),
            ("b4", "Outside", "none", 0, 0),
        ],
        blobs=[
            ("bAbove", "父正文"),
            ("bKeep", "保留正文"),
            ("bGone", "已删正文"),
            ("bEdge", "边正文"),
            ("bOut", "外部正文"),
        ],
        name="scope.db",
    )
    docs = load_trilium_documents(db, include_root_note_ids=["RootA"])
    assert [doc.source_path for doc in docs] == ["trilium://Keep"]


# ---------------------------------------------------------------------------
# 图结构
# ---------------------------------------------------------------------------


def test_multiparent_overlap_and_cycle_visit_once(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根A", "doc", 0, 0, None, CREATED, MODIFIED),
            ("RootB", "根B", "doc", 0, 0, None, CREATED, MODIFIED),
            ("X", "多父节点", "text", 0, 0, "bX", CREATED, MODIFIED),
            ("Y", "回边节点", "text", 0, 0, "bY", CREATED, MODIFIED),
        ],
        branches=[
            ("b1", "X", "RootA", 0, 0),
            ("b2", "X", "RootB", 0, 0),
            ("b3", "Y", "X", 0, 0),
            ("b4", "RootA", "Y", 0, 0),
        ],
        blobs=[("bX", "X 正文"), ("bY", "Y 正文")],
        name="graph.db",
    )
    docs = load_trilium_documents(db, include_root_note_ids=["RootA", "RootB"])
    assert [doc.source_path for doc in docs] == ["trilium://X", "trilium://Y"]


def test_exclude_label_prunes_descendants_even_via_clone(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("Keep", "保留", "text", 0, 0, "bKeep", CREATED, MODIFIED),
            ("Tagged", "排除标签", "text", 0, 0, "bTagged", CREATED, MODIFIED),
            ("Child", "被排除后代", "text", 0, 0, "bChild", CREATED, MODIFIED),
            ("Sibling", "兄弟", "text", 0, 0, "bSibling", CREATED, MODIFIED),
            ("OtherCase", "大小写不同", "text", 0, 0, "bOther", CREATED, MODIFIED),
        ],
        branches=[
            ("b1", "Keep", "RootA", 0, 0),
            ("b2", "Tagged", "RootA", 1, 0),
            ("b3", "Child", "Tagged", 0, 0),
            ("b4", "Child", "Keep", 0, 0),
            ("b5", "Sibling", "RootA", 2, 0),
            ("b6", "OtherCase", "RootA", 3, 0),
        ],
        blobs=[
            ("bKeep", "保留正文"),
            ("bTagged", "标签正文"),
            ("bChild", "后代正文"),
            ("bSibling", "兄弟正文"),
            ("bOther", "大小写正文"),
        ],
        attributes=[
            ("a1", "Tagged", "label", "excludeFromSecondBrain", "", 0),
            ("a2", "OtherCase", "label", "ExcludeFromSecondBrain", "", 0),
            ("a3", "Keep", "label", "excludeFromSecondBrain2", "", 0),
        ],
        name="labels.db",
    )
    docs = load_trilium_documents(
        db, include_root_note_ids=["RootA"], exclude_labels=["excludeFromSecondBrain"]
    )
    assert [doc.source_path for doc in docs] == [
        "trilium://Keep",
        "trilium://OtherCase",
        "trilium://Sibling",
    ]


def test_exclude_labels_require_attribute_table(env: _Env) -> None:
    _exec(env.db, "DROP TABLE attributes")
    with pytest.raises(ValueError, match="attributes"):
        sync_trilium_vault(
            env.db,
            env.vault,
            include_root_note_ids=["RootA"],
            exclude_labels=["excludeFromSecondBrain"],
        )
    assert not env.vault.exists()


def test_protected_branch_and_descendants_excluded_without_reading_body(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("Secret", "受保护", "text", 0, 1, "bSecret", CREATED, MODIFIED),
            ("Sub", "受保护后代", "text", 0, 0, "bSub", CREATED, MODIFIED),
            ("Keep", "保留", "text", 0, 0, "bKeep", CREATED, MODIFIED),
        ],
        branches=[
            ("b1", "Secret", "RootA", 0, 0),
            ("b2", "Sub", "Secret", 0, 0),
            ("b3", "Keep", "RootA", 1, 0),
        ],
        # Secret 的正文不是合法 UTF-8：若误读正文会先失败。
        blobs=[("bSecret", b"\xff\xfe\x80"), ("bSub", "子正文"), ("bKeep", "保留正文")],
        name="protected.db",
    )
    docs = load_trilium_documents(db, include_root_note_ids=["RootA"])
    assert [doc.source_path for doc in docs] == ["trilium://Keep"]
    assert load_trilium_documents(db, include_root_note_ids=["Secret"]) == []


# ---------------------------------------------------------------------------
# 正文
# ---------------------------------------------------------------------------


def test_text_html_to_markdown_matches_fixed_expectation(env: _Env) -> None:
    docs = {doc.source_path: doc for doc in load_trilium_documents(env.db, include_root_note_ids=["RootA"])}
    doc = docs["trilium://AbC1"]
    assert doc.content == HTML_MARKDOWN
    assert doc.source_hash == compute_source_hash(HTML_MARKDOWN)
    assert "base64" not in doc.content
    assert doc.content.count("![embedded image stripped]()") == 1


def test_utf8_blob_body_is_readable(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("Bin", "BLOB 笔记", "text", 0, 0, "bBin", CREATED, MODIFIED),
        ],
        branches=[("b1", "Bin", "RootA", 0, 0)],
        blobs=[("bBin", "<p>BLOB 正文</p>".encode())],
        name="blob.db",
    )
    docs = load_trilium_documents(db, include_root_note_ids=["RootA"])
    assert [doc.content for doc in docs] == ["BLOB 正文"]


def test_code_and_mermaid_fences(env: _Env) -> None:
    docs = {doc.source_path: doc for doc in load_trilium_documents(env.db, include_root_note_ids=["RootA"])}
    assert docs["trilium://C2"].content == CODE_MARKDOWN
    assert "<tag>" in docs["trilium://C2"].content
    assert docs["trilium://M3"].content == MERMAID_MARKDOWN
    assert docs["trilium://M3"].content.startswith("```mermaid\n")


def test_fence_longer_than_backtick_run(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("Z", "反引号", "code", 0, 0, "bZ", CREATED, MODIFIED),
        ],
        branches=[("b1", "Z", "RootA", 0, 0)],
        blobs=[("bZ", 'print("````")')],
        name="fence.db",
    )
    (doc,) = load_trilium_documents(db, include_root_note_ids=["RootA"])
    assert doc.content.splitlines()[0] == "`````"
    assert doc.content.endswith("`````")


def test_residual_embedded_image_in_text_rejected_before_write(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("Bad", "残留内嵌图", "text", 0, 0, "bBad", CREATED, MODIFIED),
        ],
        branches=[("b1", "Bad", "RootA", 0, 0)],
        blobs=[("bBad", '<p><a href="data:image/png;base64,AAAA">链接</a></p>')],
        name="residual_text.db",
    )
    with pytest.raises(ValueError, match="embedded image"):
        sync_trilium_vault(db, env.vault, include_root_note_ids=["RootA"])
    assert not env.vault.exists()


def test_residual_embedded_image_in_code_rejected(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("Bad", "残留内嵌图", "code", 0, 0, "bBad", CREATED, MODIFIED),
        ],
        branches=[("b1", "Bad", "RootA", 0, 0)],
        blobs=[("bBad", 'url = "data:image/png;base64,AAAA"')],
        name="residual_code.db",
    )
    with pytest.raises(ValueError, match="embedded image"):
        load_trilium_documents(db, include_root_note_ids=["RootA"])


# ---------------------------------------------------------------------------
# 来源
# ---------------------------------------------------------------------------


def test_vault_roundtrip_fields_and_anchor(env: _Env) -> None:
    written = sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"])
    assert len(written) == 3
    assert sorted(path.relative_to(env.vault).as_posix() for path in written) == [
        "private/raw/trilium/trilium_abc1.md",
        "private/raw/trilium/trilium_c2.md",
        "private/raw/trilium/trilium_m3.md",
    ]
    assert not (env.vault / "public").exists()

    target = env.vault / "private" / "raw" / "trilium" / "trilium_abc1.md"
    parsed = _parse(target, env.vault)
    frontmatter = parsed.frontmatter
    assert frontmatter.id == "trilium_abc1"
    assert frontmatter.visibility.value == "private"
    assert frontmatter.source_type.value == "trilium"
    assert frontmatter.source_path == "trilium://AbC1"
    assert frontmatter.layer.value == "raw"
    assert parsed.body == HTML_MARKDOWN
    assert frontmatter.source_hash == compute_source_hash(parsed.body)
    assert frontmatter.created_at == CREATED_ISO
    assert frontmatter.updated_at == MODIFIED_ISO
    assert frontmatter.source_anchor is not None
    assert frontmatter.source_anchor.note_id == "AbC1"
    assert frontmatter.source_anchor.date_created == CREATED_ISO
    assert frontmatter.source_anchor.date_modified == MODIFIED_ISO
    assert frontmatter.source_anchor.revision_count is None
    assert frontmatter.source_anchor.revision_summary is None
    assert str(env.root) not in target.read_text(encoding="utf-8")


def test_revisions_disabled_runs_without_table(env: _Env) -> None:
    _exec(env.db, "DROP TABLE revisions")
    docs = load_trilium_documents(env.db, include_root_note_ids=["RootA"])
    assert all(doc.source_anchor.revision_count is None for doc in docs)
    with pytest.raises(ValueError, match="revisions"):
        load_trilium_documents(
            env.db, include_root_note_ids=["RootA"], include_revisions_summary=True
        )


def test_revisions_summary_counts_valid_rows_only(env: _Env) -> None:
    _exec(
        env.db,
        "INSERT INTO revisions (revisionId, noteId, isDeleted) VALUES "
        "('r1', 'AbC1', 0), ('r2', 'AbC1', 0), ('r3', 'AbC1', 1);",
    )
    docs = {
        doc.source_path: doc
        for doc in load_trilium_documents(
            env.db, include_root_note_ids=["RootA"], include_revisions_summary=True
        )
    }
    assert docs["trilium://AbC1"].source_anchor.revision_count == 2
    assert docs["trilium://AbC1"].source_anchor.revision_summary == "共 2 次修订"
    assert docs["trilium://C2"].source_anchor.revision_count == 0
    assert docs["trilium://C2"].source_anchor.revision_summary == "共 0 次修订"


# ---------------------------------------------------------------------------
# 只读与幂等
# ---------------------------------------------------------------------------


def test_database_bytes_unchanged(env: _Env) -> None:
    before = _db_hash(env.db)
    load_trilium_documents(env.db, include_root_note_ids=["RootA"])
    sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"])
    assert _db_hash(env.db) == before


def test_sync_writes_three_then_returns_empty(env: _Env) -> None:
    first = sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"])
    assert len(first) == 3
    state = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in first}

    assert sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"]) == []
    assert all((path.read_bytes(), path.stat().st_mtime_ns) == saved for path, saved in state.items())


def test_metadata_change_rewrites_only_that_file(env: _Env) -> None:
    targets = sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"])
    abc = next(path for path in targets if path.name == "trilium_abc1.md")
    others = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in targets if path != abc}
    before_hash = _parse(abc, env.vault).frontmatter.source_hash

    _exec(
        env.db,
        "UPDATE notes SET title = '更新后的标题', "
        "dateModified = '2026-12-01 10:00:00.000+0800' WHERE noteId = 'AbC1';",
    )
    assert sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"]) == [abc]

    updated = _parse(abc, env.vault)
    assert updated.frontmatter.title == "更新后的标题"
    assert updated.frontmatter.updated_at == "2026-12-01T10:00:00.000+08:00"
    assert updated.frontmatter.source_hash == before_hash
    assert all((path.read_bytes(), path.stat().st_mtime_ns) == saved for path, saved in others.items())


# ---------------------------------------------------------------------------
# 失败边界
# ---------------------------------------------------------------------------


def test_snapshot_outside_project_rejected(env: _Env) -> None:
    outside = env.root / "outside.db"
    _write_db(outside, **_base_rows())
    with pytest.raises(ValueError):
        load_trilium_documents(outside, include_root_note_ids=["RootA"])

    escaped = env.snapshot_dir / ".." / ".." / "outside.db"
    with pytest.raises(ValueError):
        load_trilium_documents(escaped, include_root_note_ids=["RootA"])
    assert not env.vault.exists()


def test_symlinked_snapshot_rejected(env: _Env) -> None:
    link = env.snapshot_dir / "link.db"
    try:
        link.symlink_to(env.db)
    except OSError:
        pytest.skip("file symlink unavailable")
    with pytest.raises(ValueError):
        load_trilium_documents(link, include_root_note_ids=["RootA"])


def test_missing_required_column_reported(env: _Env) -> None:
    _exec(env.db, "ALTER TABLE notes DROP COLUMN blobId")
    with pytest.raises(ValueError) as excinfo:
        sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"])
    assert "notes" in str(excinfo.value)
    assert "blobId" in str(excinfo.value)
    assert not env.vault.exists()


def test_missing_blob_fails_before_write(env: _Env) -> None:
    _exec(env.db, "DELETE FROM blobs WHERE blobId = 'blob77'")
    with pytest.raises(ValueError, match="blob"):
        sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"])
    assert not env.vault.exists()


def test_selected_invalid_utf8_blob_fails_before_write(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("Bad", "坏编码", "text", 0, 0, "bBad", CREATED, MODIFIED),
        ],
        branches=[("b1", "Bad", "RootA", 0, 0)],
        blobs=[("bBad", b"\xff\xfe\x80")],
        name="invalid_utf8.db",
    )
    with pytest.raises(ValueError, match="UTF-8"):
        sync_trilium_vault(db, env.vault, include_root_note_ids=["RootA"])
    assert not env.vault.exists()


def test_normalized_id_collision_rejected(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("AbC1", "大写", "text", 0, 0, "bUpper", CREATED, MODIFIED),
            ("abc1", "小写", "text", 0, 0, "bLower", CREATED, MODIFIED),
        ],
        branches=[("b1", "AbC1", "RootA", 0, 0), ("b2", "abc1", "RootA", 1, 0)],
        blobs=[("bUpper", "大写正文"), ("bLower", "小写正文")],
        name="collision.db",
    )
    with pytest.raises(ValueError, match="collide"):
        load_trilium_documents(db, include_root_note_ids=["RootA"])


def test_note_id_without_ascii_suffix_rejected(env: _Env) -> None:
    db = env.build(
        notes=[
            ("RootA", "根", "doc", 0, 0, None, CREATED, MODIFIED),
            ("中文", "中文 ID", "text", 0, 0, "bCn", CREATED, MODIFIED),
        ],
        branches=[("b1", "中文", "RootA", 0, 0)],
        blobs=[("bCn", "正文")],
        name="empty_id.db",
    )
    with pytest.raises(ValueError):
        load_trilium_documents(db, include_root_note_ids=["RootA"])


def test_foreign_target_not_overwritten(env: _Env) -> None:
    targets = sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"])
    abc = next(path for path in targets if path.name == "trilium_abc1.md")
    original = abc.read_bytes()
    tampered = original.replace(b"trilium://AbC1", b"trilium://Other")
    assert tampered != original
    abc.write_bytes(tampered)
    before = {path: path.read_bytes() for path in targets}

    _exec(env.db, "UPDATE notes SET title = '触发写入' WHERE noteId = 'C2';")
    with pytest.raises(ValueError, match="Conflicting"):
        sync_trilium_vault(env.db, env.vault, include_root_note_ids=["RootA"])
    assert abc.read_bytes() == tampered
    assert all(path.read_bytes() == data for path, data in before.items())
