"""M1-A Firefly 公开博客适配器离线单测（使用合成脱敏夹具）。"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from second_brain.adapters.firefly import (
    load_firefly_documents,
    parse_firefly_file,
    sync_firefly_vault,
)
from second_brain.models import (
    DocumentStatus,
    VaultLayer,
    compute_source_hash,
    parse_vault_markdown,
)

FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "firefly_sample"


def _body_after_frontmatter(raw_text: str) -> str:
    text = raw_text.lstrip("\ufeff")
    assert text.startswith("---")
    end = text.index("\n---", 3) + len("\n---")
    return text[end:]


# ---------------------------------------------------------------------------
# 解析
# ---------------------------------------------------------------------------


def test_parse_frontmatter_fields() -> None:
    doc = parse_firefly_file(FIXTURE_DIR / "hello-world.md", root=FIXTURE_DIR)
    assert doc.id == "ff_hello_world"
    assert doc.title == "Hello World"
    assert doc.source_type.value == "firefly"
    assert doc.source_path == "hello-world.md"
    assert doc.visibility.value == "public"
    assert doc.status == DocumentStatus.ACTIVE
    assert doc.tags == ["note", "blog"]
    assert doc.description == "A short public demo post for the adapter tests."
    assert doc.published_at == "2026-05-01"
    assert doc.updated_at == "2026-05-01"
    assert doc.suggested_rel_path == "ff_hello_world.md"


def test_source_hash_matches_normalized_body() -> None:
    path = FIXTURE_DIR / "hello-world.md"
    doc = parse_firefly_file(path, root=FIXTURE_DIR)
    expected = compute_source_hash(_body_after_frontmatter(path.read_text(encoding="utf-8")))
    assert doc.source_hash == expected
    assert doc.source_hash.startswith("sha256:")
    assert len(doc.source_hash) == len("sha256:") + 64


def test_nested_relative_path_and_id() -> None:
    doc = parse_firefly_file(FIXTURE_DIR / "notes" / "rag-notes.md", root=FIXTURE_DIR)
    assert doc.source_path == "notes/rag-notes.md"
    assert doc.id == "ff_notes_rag_notes"
    assert doc.title == "RAG Notes"
    assert doc.tags == ["rag", "retrieval"]
    assert doc.published_at == "2026-06-15T10:00:00+08:00"


def test_visibility_always_public_in_rendered_markdown() -> None:
    doc = parse_firefly_file(FIXTURE_DIR / "hello-world.md", root=FIXTURE_DIR)
    rendered = doc.to_vault_markdown(layer=VaultLayer.RAW)
    assert "visibility: public" in rendered
    assert "layer: raw" in rendered
    assert str(FIXTURE_DIR) not in rendered


def test_load_skips_drafts_and_is_sorted() -> None:
    docs = load_firefly_documents(FIXTURE_DIR)
    assert [d.id for d in docs] == ["ff_hello_world", "ff_notes_rag_notes"]
    assert all(d.status == DocumentStatus.ACTIVE for d in docs)
    assert all(d.visibility.value == "public" for d in docs)


def test_missing_frontmatter_raises(tmp_path: Path) -> None:
    bad = tmp_path / "no-fm.md"
    bad.write_text("# Just body\n", encoding="utf-8")
    with pytest.raises(ValueError, match="frontmatter"):
        parse_firefly_file(bad, root=tmp_path)


def test_missing_title_raises(tmp_path: Path) -> None:
    bad = tmp_path / "no-title.md"
    bad.write_text("---\npublished: 2026-01-01\n---\nbody\n", encoding="utf-8")
    with pytest.raises(ValueError, match="title"):
        parse_firefly_file(bad, root=tmp_path)


def test_missing_source_dir_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_firefly_documents(tmp_path / "missing")


# ---------------------------------------------------------------------------
# 落盘与幂等
# ---------------------------------------------------------------------------


def test_sync_writes_vault_markdown_roundtrip(tmp_path: Path) -> None:
    vault_root = tmp_path / "vault"
    written = sync_firefly_vault(FIXTURE_DIR, vault_root)
    output_dir = vault_root / "public" / "raw" / "firefly"
    assert sorted(p.name for p in written) == ["ff_hello_world.md", "ff_notes_rag_notes.md"]
    assert sorted(p.name for p in output_dir.iterdir()) == [
        "ff_hello_world.md",
        "ff_notes_rag_notes.md",
    ]

    target = output_dir / "ff_hello_world.md"
    raw_bytes = target.read_bytes()
    assert not raw_bytes.startswith(b"\xef\xbb\xbf")
    assert b"\r\n" not in raw_bytes

    parsed = parse_vault_markdown(
        raw_bytes.decode("utf-8"),
        vault_path="public/raw/firefly/ff_hello_world.md",
        file_bytes=raw_bytes,
    )
    fm = parsed.frontmatter
    assert fm.id == "ff_hello_world"
    assert fm.visibility.value == "public"
    assert fm.source_type.value == "firefly"
    assert fm.source_path == "hello-world.md"
    assert fm.published_at == "2026-05-01"
    assert fm.description == "A short public demo post for the adapter tests."
    assert fm.tags == ["note", "blog"]
    assert "这是用于测试的合成公开样例内容" in parsed.body
    assert str(tmp_path) not in raw_bytes.decode("utf-8")
    assert str(FIXTURE_DIR) not in raw_bytes.decode("utf-8")


def test_sync_idempotent_and_source_untouched(tmp_path: Path) -> None:
    source_files = sorted(FIXTURE_DIR.rglob("*.md"))
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in source_files}

    vault_root = tmp_path / "vault"
    first = sync_firefly_vault(FIXTURE_DIR, vault_root)
    second = sync_firefly_vault(FIXTURE_DIR, vault_root)

    assert len(first) == 2
    assert second == []
    output_files = list((vault_root / "public" / "raw" / "firefly").glob("*.md"))
    assert len(output_files) == 2

    after = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in source_files}
    assert after == before


def test_sync_updates_changed_source_without_duplicates(tmp_path: Path) -> None:
    source_dir = tmp_path / "source"
    shutil.copytree(FIXTURE_DIR, source_dir)
    vault_root = tmp_path / "vault"

    assert len(sync_firefly_vault(source_dir, vault_root)) == 2

    post = source_dir / "hello-world.md"
    post.write_text(
        post.read_text(encoding="utf-8").replace("Hello World", "Hello World v2", 1),
        encoding="utf-8",
    )
    written = sync_firefly_vault(source_dir, vault_root)
    assert [p.name for p in written] == ["ff_hello_world.md"]
    output_files = list((vault_root / "public" / "raw" / "firefly").glob("*.md"))
    assert len(output_files) == 2
    assert "title: Hello World v2" in written[0].read_text(encoding="utf-8")
