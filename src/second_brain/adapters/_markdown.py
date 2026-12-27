"""Shared read-only Markdown input and preflighted raw-vault writes."""

import re
import stat
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

import yaml

from second_brain.models import (
    DocumentStatus,
    SourceDocument,
    VaultLayer,
    compute_source_hash,
    parse_vault_markdown,
)

_HEADER = re.compile(r"\A---\n(.*?)\n---(?:\n|\Z)", re.DOTALL)


def _reject_links(path: Path) -> None:
    for part in (*reversed(path.absolute().parents), path):
        if part.is_symlink() or part.is_junction():
            raise ValueError(f"Unsafe link: {part.name}")


def _regular_file(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f"Unsafe file or link: {path.name}")
    return True


def scan(source: Path, glob: str) -> list[Path]:
    _reject_links(source)
    if not source.is_dir():
        raise FileNotFoundError(f"Source directory not found: {source}")
    if ".." in Path(glob).parts:
        raise ValueError("Unsafe glob")
    files = []
    for path in source.glob(glob):
        _reject_links(path)
        if not path.is_dir():
            files.append(path)
    return sorted(files, key=lambda p: p.relative_to(source).as_posix())


def read_source(path: Path, root: Path, *, required: bool) -> tuple[str, dict[str, Any], str]:
    _reject_links(path)
    rel = path.resolve().relative_to(root.resolve()).as_posix()
    if rel != rel.strip() or not _regular_file(path):
        raise ValueError(f"Unsafe source path: {rel}")
    text = path.read_text(encoding="utf-8-sig")
    match = _HEADER.match(text)
    if not match:
        if required:
            raise ValueError(f"Missing YAML frontmatter in '{rel}'")
        return rel, {}, text
    meta = yaml.safe_load(match[1])
    if not isinstance(meta, dict):
        raise ValueError(f"Frontmatter must be a YAML mapping in '{rel}'")
    if not isinstance(meta.get("tags"), (str, list, type(None))):
        raise ValueError(f"Invalid tags in '{rel}'")
    # SourceDocument normalizes scalar/list tags. Only consume the delimiter's newline.
    return rel, meta, text[match.end() :]


def output_directory(source: Path, vault: Path, scope: str, adapter: str) -> Path:
    output = vault / scope / "raw" / adapter
    _reject_links(output)
    src, dest = source.resolve(), vault.resolve()
    if src.is_relative_to(dest) or dest.is_relative_to(src):
        raise ValueError("Source and vault directories overlap")
    return output


@dataclass(frozen=True)
class Entry:
    doc: SourceDocument
    legacy_id: str | None = None
    use_mtime: bool = True


def _inspect(path: Path, entry: Entry, *, cleanup: bool) -> bool:
    """Whether to remove (cleanup) or write (active target). Never trust a filename alone."""
    if not _regular_file(path):
        return not cleanup
    doc = entry.doc
    try:
        old = parse_vault_markdown(
            path.read_text(encoding="utf-8"),
            vault_path=path.relative_to(path.parents[3]).as_posix(),
        )
    except (ValueError, yaml.YAMLError) as exc:
        if cleanup:
            return False
        raise ValueError(f"Invalid existing target: {path.name}") from exc
    fm = old.frontmatter
    owned = (
        fm.id == path.stem
        and fm.source_type == doc.source_type
        and fm.source_path == doc.source_path
        and fm.visibility == doc.visibility
        and fm.layer == VaultLayer.RAW
        and fm.status == DocumentStatus.ACTIVE
        and compute_source_hash(old.body) == fm.source_hash
    )
    if cleanup:
        return owned
    if not owned:
        raise ValueError(f"Conflicting source or modified target: {path.name}")
    expected = doc.to_frontmatter()
    if entry.use_mtime:
        expected.updated_at = fm.updated_at
    return expected != fm


def write_batch(output: Path, entries: list[Entry]) -> list[Path]:
    writes: dict[Path, bytes] = {}
    removals: set[Path] = set()
    seen: set[str] = set()
    for entry in entries:
        doc = entry.doc
        if doc.id in seen:
            raise ValueError(f"Duplicate document id: {doc.id}")
        seen.add(doc.id)
        target = output / f"{doc.id}.md"
        if doc.status == DocumentStatus.DRAFT:
            if _inspect(target, entry, cleanup=True):
                removals.add(target)
        elif _inspect(target, entry, cleanup=False):
            writes[target] = doc.to_vault_markdown().encode("utf-8")
        if entry.legacy_id and entry.legacy_id != doc.id:
            legacy = output / f"{entry.legacy_id}.md"
            if _inspect(legacy, entry, cleanup=True):
                removals.add(legacy)

    if writes:
        output.mkdir(parents=True, exist_ok=True)
    for target, data in writes.items():
        with NamedTemporaryFile(dir=output, delete=False) as temp:
            temp.write(data)
        staged = Path(temp.name)
        try:
            staged.replace(target)
        finally:
            staged.unlink(missing_ok=True)
    for path in removals:
        path.unlink()
    return list(writes)
