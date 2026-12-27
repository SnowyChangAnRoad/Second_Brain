"""Firefly 离线测试，仅使用合成样例。"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

import pytest

from second_brain.adapters import firefly
from second_brain.adapters.firefly import (
    load_firefly_documents,
    parse_firefly_file,
    sync_firefly_vault,
)
from second_brain.adapters.plan import sync_plan_vault
from second_brain.models import DocumentStatus, compute_source_hash, parse_vault_markdown

FIXTURE_DIR = Path(__file__).resolve().parent / "fixtures" / "firefly_sample"
HELLO = "ff_hello-world_md_" + hashlib.sha256(b"hello-world.md").hexdigest()[:8]
NOTES = "ff_notes_rag-notes_md_" + hashlib.sha256(b"notes/rag-notes.md").hexdigest()[:8]
POST = b"---\ntitle: Demo\n---\n    code\n"
DRAFT = b"---\ntitle: Demo\ndraft: true\n---\nprivate edit"


def test_parse_frontmatter_fields() -> None:
    path = FIXTURE_DIR / "hello-world.md"
    doc = parse_firefly_file(path, root=FIXTURE_DIR)
    assert doc.id == HELLO
    assert doc.title == "Hello World"
    assert doc.source_type.value == "firefly"
    assert doc.source_path == "hello-world.md"
    assert doc.visibility.value == "public"
    assert doc.status == DocumentStatus.ACTIVE
    assert doc.tags == ["note", "blog"]
    assert doc.description == "A short public demo post for the adapter tests."
    assert doc.published_at == doc.updated_at == "2026-05-01"
    assert doc.suggested_rel_path == f"{HELLO}.md"
    body = path.read_text(encoding="utf-8").split("\n---\n", 1)[1]
    assert doc.source_hash == compute_source_hash(body)
    assert doc.source_hash.startswith("sha256:") and len(doc.source_hash) == 71


def test_nested_relative_path_and_id() -> None:
    doc = parse_firefly_file(FIXTURE_DIR / "notes" / "rag-notes.md", root=FIXTURE_DIR)
    assert doc.source_path == "notes/rag-notes.md"
    assert doc.id == NOTES
    assert doc.title == "RAG Notes"
    assert doc.tags == ["rag", "retrieval"]
    assert doc.published_at == "2026-06-15T10:00:00+08:00"


def test_load_skips_drafts_and_is_sorted() -> None:
    docs = load_firefly_documents(FIXTURE_DIR)
    assert [d.id for d in docs] == [HELLO, NOTES]
    assert all(d.status == DocumentStatus.ACTIVE for d in docs)
    assert all(d.visibility.value == "public" for d in docs)


@pytest.mark.parametrize(
    ("data", "error"), [(b"body", "frontmatter"), (b"---\ntags: []\n---", "title")]
)
def test_invalid_source(tmp_path: Path, data: bytes, error: str) -> None:
    bad = tmp_path / "bad.md"
    bad.write_bytes(data)
    with pytest.raises(ValueError, match=error):
        parse_firefly_file(bad, root=tmp_path)


def test_missing_source_dir_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_firefly_documents(tmp_path / "missing")


def test_sync_writes_vault_markdown_roundtrip(tmp_path: Path) -> None:
    vault = tmp_path / "vault"
    output = vault / "public" / "raw" / "firefly"
    written = sync_firefly_vault(FIXTURE_DIR, vault)
    assert written == [output / f"{HELLO}.md", output / f"{NOTES}.md"]
    assert set(output.iterdir()) == set(written)
    raw = written[0].read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf") and b"\r\n" not in raw
    parsed = parse_vault_markdown(
        raw.decode(), vault_path=written[0].relative_to(vault).as_posix(), file_bytes=raw
    )
    fm = parsed.frontmatter
    assert fm.id == HELLO
    assert fm.visibility.value == "public" and fm.layer.value == "raw"
    assert fm.source_type.value == "firefly"
    assert fm.source_path == "hello-world.md"
    assert fm.published_at == "2026-05-01"
    assert fm.description == "A short public demo post for the adapter tests."
    assert fm.tags == ["note", "blog"]
    assert "这是用于测试的合成公开样例内容" in parsed.body
    assert str(tmp_path) not in raw.decode() and str(FIXTURE_DIR) not in raw.decode()


def test_sync_idempotent_and_source_untouched(tmp_path: Path) -> None:
    source_files = sorted(FIXTURE_DIR.rglob("*.md"))
    before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in source_files}
    vault = tmp_path / "vault"
    assert len(sync_firefly_vault(FIXTURE_DIR, vault)) == 2
    assert sync_firefly_vault(FIXTURE_DIR, vault) == []
    assert {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in source_files} == before


@pytest.fixture
def source(tmp_path: Path) -> Path:
    root = tmp_path / "source"
    root.mkdir()
    (root / "a-b.md").write_bytes(POST)
    return root


def test_metadata_and_leading_whitespace(source: Path, tmp_path: Path) -> None:
    vault = tmp_path / "vault"
    post = source / "a-b.md"
    (target,) = sync_firefly_vault(source, vault)
    first = parse_vault_markdown(
        target.read_text(encoding="utf-8"), vault_path=target.relative_to(vault).as_posix()
    )
    assert first.body == "    code"
    os.utime(post, (1700000000, 1700000000))
    assert sync_firefly_vault(source, vault) == []
    post.write_bytes(POST.replace(b"Demo", b"Edited"))
    assert sync_firefly_vault(source, vault) == [target]
    second = parse_vault_markdown(
        target.read_text(encoding="utf-8"), vault_path=target.relative_to(vault).as_posix()
    )
    assert second.frontmatter.title == "Edited"
    assert first.frontmatter.source_hash == second.frontmatter.source_hash
    post.write_bytes(POST.replace(b"Demo", b"Edited\nupdated: 2026-01-01"))
    assert sync_firefly_vault(source, vault) == [target]
    post.write_bytes(post.read_bytes().replace(b"    code", b"\n    code"))
    assert sync_firefly_vault(source, vault) == [target]
    assert (
        parse_vault_markdown(
            target.read_text(encoding="utf-8"), vault_path=target.relative_to(vault).as_posix()
        ).body
        == "\n    code"
    )


def test_full_relative_path_prevents_slug_collisions(source: Path, tmp_path: Path) -> None:
    (source / "a").mkdir()
    (source / "a/b.md").write_bytes(POST)
    (source / "a_b.md").write_bytes(POST)
    docs = load_firefly_documents(source)
    assert len({d.id for d in docs}) == 3
    for doc in docs:
        assert doc.id.endswith(hashlib.sha256(doc.source_path.encode()).hexdigest()[:8])
    assert len(sync_firefly_vault(source, tmp_path / "vault")) == 3


def test_duplicate_preflight(source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (source / "z.md").write_bytes(POST)
    monkeypatch.setattr(firefly, "make_safe_id", lambda *args, **kwargs: "ff_duplicate")
    vault = tmp_path / "vault"
    with pytest.raises(ValueError, match="Duplicate"):
        sync_firefly_vault(source, vault)
    assert not vault.exists()


def test_foreign_target_blocks_entire_batch(source: Path, tmp_path: Path) -> None:
    vault = tmp_path / "vault"
    (target,) = sync_firefly_vault(source, vault)
    other = target.read_bytes().replace(b"source_path: a-b.md", b"source_path: other.md")
    target.write_bytes(other)
    (source / "0.md").write_bytes(POST)
    with pytest.raises(ValueError, match="Conflicting"):
        sync_firefly_vault(source, vault)
    assert list(target.parent.iterdir()) == [target]
    assert target.read_bytes() == other


@pytest.mark.parametrize("draft", [True, False])
def test_legacy_migration_and_withdrawal(source: Path, tmp_path: Path, draft: bool) -> None:
    vault = tmp_path / "vault"
    (target,) = sync_firefly_vault(source, vault)
    legacy = target.with_name("ff_a_b.md")
    legacy.write_bytes(target.read_bytes().replace(target.stem.encode(), b"ff_a_b"))
    if draft:
        (source / "a-b.md").write_bytes(DRAFT)
    else:
        target.unlink()
    assert sync_firefly_vault(source, vault) == ([] if draft else [target])
    assert target.exists() != draft
    assert not legacy.exists()
    assert sync_firefly_vault(source, vault) == []


@pytest.mark.parametrize("change", [b"other.md", b"manual", b"modified"])
def test_draft_preserves_unowned_files(source: Path, tmp_path: Path, change: bytes) -> None:
    vault = tmp_path / "vault"
    (target,) = sync_firefly_vault(source, vault)
    old = target.read_bytes()
    if change == b"other.md":
        old = old.replace(b"source_path: a-b.md", b"source_path: other.md")
    elif change == b"manual":
        old = b"manual"
    else:
        old += change
    target.write_bytes(old)
    legacy = target.with_name("ff_a_b.md")
    foreign = old.replace(target.stem.encode(), b"ff_a_b")
    legacy.write_bytes(foreign)
    (source / "a-b.md").write_bytes(DRAFT)
    assert sync_firefly_vault(source, vault) == []
    assert target.read_bytes() == old and legacy.read_bytes() == foreign


@pytest.mark.parametrize("sync", [sync_firefly_vault, sync_plan_vault])
def test_reject_overlap(source: Path, tmp_path: Path, sync) -> None:
    for vault in (source, source / "vault", tmp_path):
        with pytest.raises(ValueError, match="overlap"):
            sync(source, vault)
    assert list(source.iterdir()) == [source / "a-b.md"]


@pytest.mark.parametrize("sync", [sync_firefly_vault, sync_plan_vault])
@pytest.mark.parametrize("kind", ["source", "target", "symlink"])
def test_reject_file_links(source: Path, tmp_path: Path, sync, kind: str) -> None:
    vault = tmp_path / "vault"
    (target,) = sync(source, vault)
    outside = tmp_path / "outside.md"
    outside.write_bytes(POST)
    link = source / "link.md" if kind == "source" else target
    if link == target:
        target.unlink()
    if kind == "symlink":
        try:
            link.symlink_to(outside)
        except OSError as exc:
            pytest.skip(str(exc))
    else:
        link.hardlink_to(outside)
    with pytest.raises(ValueError, match="link"):
        sync(source, vault)
    assert outside.read_bytes() == POST
