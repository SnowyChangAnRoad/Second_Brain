"""M1.3 学习计划适配器离线单测（使用合成脱敏夹具）。"""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

import pytest

from second_brain.adapters.plan import (
    load_plan_documents,
    parse_plan_file,
    sync_plan_vault,
)
from second_brain.models import (
    VaultLayer,
    compute_source_hash,
    parse_vault_markdown,
)

FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "plan_sample"
PLAIN_REL = "2026-11-15-week03-rag-plan.md"
CN_REL = "20261226 复习计划.md"


def _sha8(rel_path: str) -> str:
    return hashlib.sha256(rel_path.encode("utf-8")).hexdigest()[:8]


# ---------------------------------------------------------------------------
# 解析
# ---------------------------------------------------------------------------


def test_parse_plain_note_uses_filename_title() -> None:
    doc = parse_plan_file(FIXTURE_DIR / PLAIN_REL, root=FIXTURE_DIR)
    assert (
        doc.id
        == "plan_2026_11_15_week03_rag_plan_"
        + hashlib.sha256(PLAIN_REL.encode("utf-8")).hexdigest()[:8]
    )
    assert doc.title == "2026-11-15-week03-rag-plan"
    assert doc.source_type.value == "plan"
    assert doc.source_path == PLAIN_REL
    assert doc.visibility.value == "private"
    assert doc.status.value == "active"
    assert doc.tags == []
    assert doc.published_at is None
    assert doc.suggested_rel_path == f"{doc.id}.md"


def test_updated_at_from_mtime_and_extra_filename_meta() -> None:
    doc = parse_plan_file(FIXTURE_DIR / PLAIN_REL, root=FIXTURE_DIR)
    assert doc.updated_at
    assert "T" in doc.updated_at
    assert doc.extra == {"filename_date": "2026-11-15", "filename_week": 3}


def test_source_hash_matches_body() -> None:
    path = FIXTURE_DIR / PLAIN_REL
    doc = parse_plan_file(path, root=FIXTURE_DIR)
    expected = compute_source_hash(path.read_text(encoding="utf-8"))
    assert doc.source_hash == expected
    assert doc.source_hash.startswith("sha256:")


def test_frontmatter_is_stripped_and_parsed() -> None:
    rel = "weekly/with-frontmatter.md"
    path = FIXTURE_DIR / "weekly" / "with-frontmatter.md"
    doc = parse_plan_file(path, root=FIXTURE_DIR)
    assert (
        doc.id
        == "plan_weekly_with_frontmatter_" + hashlib.sha256(rel.encode("utf-8")).hexdigest()[:8]
    )
    assert doc.title == "合成周计划"
    assert doc.tags == ["plan", "sample"]
    assert doc.source_path == rel
    assert "title:" not in doc.content
    assert "正文：带 frontmatter 的合成学习计划笔记。" in doc.content
    assert doc.source_hash == compute_source_hash(doc.content)
    assert doc.extra == {}


def test_chinese_filename_id_keeps_ascii_slug_and_hash_suffix() -> None:
    doc = parse_plan_file(FIXTURE_DIR / CN_REL, root=FIXTURE_DIR)
    assert doc.id == f"plan_20261226_{_sha8(CN_REL)}"
    assert doc.title == "20261226 复习计划"
    assert doc.extra == {"filename_date": "2026-12-26"}


def test_visibility_always_private_in_rendered_markdown() -> None:
    doc = parse_plan_file(FIXTURE_DIR / PLAIN_REL, root=FIXTURE_DIR)
    rendered = doc.to_vault_markdown(layer=VaultLayer.RAW)
    assert "visibility: private" in rendered
    assert "source_type: plan" in rendered
    assert str(FIXTURE_DIR) not in rendered


def test_load_sorted_by_rel_path() -> None:
    docs = load_plan_documents(FIXTURE_DIR)
    assert [d.source_path for d in docs] == sorted(
        [PLAIN_REL, CN_REL, "weekly/with-frontmatter.md"]
    )
    assert all(d.visibility.value == "private" for d in docs)


def test_missing_source_dir_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_plan_documents(tmp_path / "missing")


# ---------------------------------------------------------------------------
# 落盘与幂等
# ---------------------------------------------------------------------------


def test_sync_writes_private_vault_and_roundtrip(tmp_path: Path) -> None:
    vault_root = tmp_path / "vault"
    written = sync_plan_vault(FIXTURE_DIR, vault_root)
    output_dir = vault_root / "private" / "raw" / "plan"
    assert len(written) == 3
    assert sorted(p.name for p in output_dir.iterdir()) == sorted(p.name for p in written)
    assert not (vault_root / "public").exists()

    target = output_dir / f"{load_plan_documents(FIXTURE_DIR)[0].id}.md"
    raw_bytes = target.read_bytes()
    assert not raw_bytes.startswith(b"\xef\xbb\xbf")
    assert b"\r\n" not in raw_bytes

    parsed = parse_vault_markdown(
        raw_bytes.decode("utf-8"),
        vault_path=f"private/raw/plan/{target.name}",
        file_bytes=raw_bytes,
    )
    fm = parsed.frontmatter
    assert fm.visibility.value == "private"
    assert fm.source_type.value == "plan"
    assert fm.updated_at
    assert fm.extra == {"filename_date": "2026-11-15", "filename_week": 3}
    assert str(tmp_path) not in raw_bytes.decode("utf-8")
    assert str(FIXTURE_DIR) not in raw_bytes.decode("utf-8")


def test_sync_idempotent_and_source_untouched(tmp_path: Path) -> None:
    source_files = sorted(FIXTURE_DIR.rglob("*.md"))
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in source_files}

    vault_root = tmp_path / "vault"
    first = sync_plan_vault(FIXTURE_DIR, vault_root)
    second = sync_plan_vault(FIXTURE_DIR, vault_root)

    assert len(first) == 3
    assert second == []
    output_files = list((vault_root / "private" / "raw" / "plan").glob("*.md"))
    assert len(output_files) == 3

    after = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in source_files}
    assert after == before


def test_sync_updates_changed_source_without_duplicates(tmp_path: Path) -> None:
    source_dir = tmp_path / "source"
    shutil.copytree(FIXTURE_DIR, source_dir)
    vault_root = tmp_path / "vault"

    assert len(sync_plan_vault(source_dir, vault_root)) == 3

    note = source_dir / "weekly" / "with-frontmatter.md"
    note.write_text(
        note.read_text(encoding="utf-8").replace("合成周计划", "合成周计划 v2"),
        encoding="utf-8",
    )
    written = sync_plan_vault(source_dir, vault_root)
    assert len(written) == 1
    assert written[0].name.startswith("plan_weekly_with_frontmatter_")
    output_files = list((vault_root / "private" / "raw" / "plan").glob("*.md"))
    assert len(output_files) == 3
    assert "title: 合成周计划 v2" in written[0].read_text(encoding="utf-8")


def test_mtime_metadata_and_body(tmp_path: Path) -> None:
    import os

    source = tmp_path / "source"
    source.mkdir()
    note = source / "demo.md"
    vault = tmp_path / "vault"
    body = "\n    code"
    note.write_text("---\ntitle: Demo\ntags: sample\n---\n" + body, encoding="utf-8")
    (target,) = sync_plan_vault(source, vault)
    before = target.read_bytes(), target.stat().st_mtime_ns
    first = parse_vault_markdown(
        before[0].decode(), vault_path=target.relative_to(vault).as_posix()
    )
    assert first.body == body
    assert first.frontmatter.tags == ["sample"]
    os.utime(note, (1700000000, 1700000000))
    assert sync_plan_vault(source, vault) == []
    assert (target.read_bytes(), target.stat().st_mtime_ns) == before
    note.write_text("---\ntitle: Edit\ntags: [sample, sample]\n---\n" + body, encoding="utf-8")
    assert sync_plan_vault(source, vault) == [target]
    edited = parse_vault_markdown(
        target.read_text(encoding="utf-8"), vault_path=target.relative_to(vault).as_posix()
    )
    assert edited.frontmatter.source_hash == first.frontmatter.source_hash
    assert edited.frontmatter.title == "Edit"
    note.write_text(note.read_text(encoding="utf-8").replace("    code", "code"), encoding="utf-8")
    assert sync_plan_vault(source, vault) == [target]
    assert parse_plan_file(note, root=source).source_hash != first.frontmatter.source_hash


def test_plan_conflict_prevents_partial_write(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    vault = tmp_path / "vault"
    (source / "z.md").write_bytes(b"body")
    (target,) = sync_plan_vault(source, vault)
    other = target.read_bytes().replace(b"source_path: z.md", b"source_path: other.md")
    target.write_bytes(other)
    (source / "a.md").write_bytes(b"new")
    with pytest.raises(ValueError, match="Conflicting"):
        sync_plan_vault(source, vault)
    assert list(target.parent.iterdir()) == [target]
    assert target.read_bytes() == other
