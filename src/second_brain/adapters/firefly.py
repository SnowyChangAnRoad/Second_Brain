"""M1.2 Firefly 公开博客只读适配器。"""

from __future__ import annotations

from datetime import UTC, date, datetime
from pathlib import Path, PurePosixPath
from typing import Any

from second_brain.adapters._markdown import Entry, output_directory, read_source, scan, write_batch
from second_brain.models import (
    DocumentStatus,
    SourceDocument,
    SourceType,
    Visibility,
    compute_source_hash,
    make_safe_id,
)


def _to_iso_str(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, date):
        return value.isoformat()
    return str(value).strip() or None


def _is_draft(frontmatter: dict[str, Any]) -> bool:
    value = frontmatter.get("draft", False)
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes"}
    return bool(value)


def _parse(path: Path, root: Path) -> Entry:
    rel_path, meta, body = read_source(path, root, required=True)
    title = str(meta.get("title") or "").strip()
    if not title:
        raise ValueError(f"Missing required frontmatter field 'title' in '{rel_path}'")

    published_at = _to_iso_str(meta.get("published"))
    updated = _to_iso_str(meta.get("updated")) or published_at
    stem = PurePosixPath(rel_path).with_suffix("").as_posix()
    legacy_id = make_safe_id("ff", stem.replace("/", "_").replace("-", "_"))
    doc_id = make_safe_id("ff", rel_path, always_hash=True)
    doc = SourceDocument(
        id=doc_id,
        title=title,
        content=body,
        source_type=SourceType.FIREFLY,
        source_path=rel_path,
        source_hash=compute_source_hash(body),
        visibility=Visibility.PUBLIC,
        updated_at=updated or datetime.fromtimestamp(path.stat().st_mtime, tz=UTC).isoformat(),
        tags=meta.get("tags", []),
        status=DocumentStatus.DRAFT if _is_draft(meta) else DocumentStatus.ACTIVE,
        published_at=published_at,
        description=str(meta.get("description") or "").strip(),
        suggested_rel_path=f"{doc_id}.md",
    )
    return Entry(doc, legacy_id, use_mtime=updated is None)


def parse_firefly_file(path: Path, *, root: Path) -> SourceDocument:
    """解析单个博客，保留草稿状态。"""
    return _parse(Path(path), Path(root)).doc


def load_firefly_documents(source_dir: Path, *, glob: str = "**/*.md") -> list[SourceDocument]:
    """按相对路径排序返回非草稿博客。"""
    docs = (parse_firefly_file(p, root=source_dir) for p in scan(Path(source_dir), glob))
    return [doc for doc in docs if doc.status != DocumentStatus.DRAFT]


def sync_firefly_vault(
    source_dir: Path,
    vault_root: Path,
    *,
    glob: str = "**/*.md",
) -> list[Path]:
    """同步公开博客并撤下同源草稿与旧 ID 副本，仅返回实际写入的路径。"""
    source = Path(source_dir)
    output = output_directory(source, Path(vault_root), "public", "firefly")
    return write_batch(output, [_parse(p, source) for p in scan(source, glob)])
