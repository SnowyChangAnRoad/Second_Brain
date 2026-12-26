"""M1.2 Firefly 公开博客只读适配器。

将 Firefly `content/posts` 下的 Markdown 博客解析为标准 `SourceDocument`，
并幂等写入 `vault/public/raw/firefly/<id>.md`。严格只读源目录。
"""

from __future__ import annotations

import re
from datetime import UTC, date, datetime
from pathlib import Path, PurePosixPath
from typing import Any

import yaml

from second_brain.models import (
    DocumentStatus,
    SourceDocument,
    SourceType,
    Visibility,
    compute_source_hash,
    make_safe_id,
)

_FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.DOTALL)


def _to_iso_str(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = str(value).strip()
    return text or None


def _parse_frontmatter(text: str, rel_path: str) -> tuple[dict[str, Any], str]:
    match = _FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError(f"Missing YAML frontmatter in '{rel_path}'")
    parsed = yaml.safe_load(match.group(1))
    if not isinstance(parsed, dict):
        raise ValueError(f"Frontmatter must be a YAML mapping in '{rel_path}'")
    return parsed, text[match.end() :]


def _is_draft(frontmatter: dict[str, Any]) -> bool:
    value = frontmatter.get("draft", False)
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes"}
    return bool(value)


def parse_firefly_file(path: Path, *, root: Path) -> SourceDocument:
    """解析单个 Firefly Markdown 文件为 `SourceDocument`（不修改源文件）。

    draft 文档返回 `status=DRAFT`，由 `load_firefly_documents` 过滤跳过。
    """
    path = Path(path)
    root = Path(root)
    rel_path = path.resolve().relative_to(root.resolve()).as_posix()

    raw_bytes = path.read_bytes()
    text = raw_bytes.decode("utf-8").lstrip("\ufeff")
    frontmatter, body = _parse_frontmatter(text, rel_path)

    raw_title = frontmatter.get("title")
    title = str(raw_title).strip() if raw_title is not None else ""
    if not title:
        raise ValueError(f"Missing required frontmatter field 'title' in '{rel_path}'")

    published_at = _to_iso_str(frontmatter.get("published"))
    updated_at = _to_iso_str(frontmatter.get("updated")) or published_at
    if updated_at is None:
        mtime = datetime.fromtimestamp(path.stat().st_mtime, tz=UTC)
        updated_at = mtime.isoformat()

    raw_tags = frontmatter.get("tags")
    if raw_tags is None:
        tags: list[str] | None = []
    elif isinstance(raw_tags, str):
        tags = [raw_tags]
    elif isinstance(raw_tags, list):
        tags = raw_tags
    else:
        raise ValueError(f"Frontmatter field 'tags' must be a list in '{rel_path}'")

    description = frontmatter.get("description")
    description_text = str(description).strip() if description is not None else ""

    stem = PurePosixPath(rel_path).with_suffix("").as_posix()
    key = stem.replace("/", "_").replace("-", "_")
    doc_id = make_safe_id("ff", key)

    status = DocumentStatus.DRAFT if _is_draft(frontmatter) else DocumentStatus.ACTIVE

    return SourceDocument(
        id=doc_id,
        title=title,
        content=body,
        source_type=SourceType.FIREFLY,
        source_path=rel_path,
        source_hash=compute_source_hash(body),
        visibility=Visibility.PUBLIC,
        updated_at=updated_at,
        tags=tags or [],
        status=status,
        published_at=published_at,
        description=description_text,
        suggested_rel_path=f"{doc_id}.md",
    )


def load_firefly_documents(source_dir: Path, *, glob: str = "**/*.md") -> list[SourceDocument]:
    """扫描源目录下全部 Firefly 博客，跳过 draft，按相对路径排序返回。"""
    source_dir = Path(source_dir)
    if not source_dir.is_dir():
        raise FileNotFoundError(f"Firefly source directory not found: {source_dir}")

    files = sorted(
        (p for p in source_dir.glob(glob) if p.is_file()),
        key=lambda p: p.relative_to(source_dir).as_posix(),
    )

    documents: list[SourceDocument] = []
    for path in files:
        doc = parse_firefly_file(path, root=source_dir)
        if doc.status == DocumentStatus.DRAFT:
            continue
        documents.append(doc)
    return documents


def sync_firefly_vault(
    source_dir: Path,
    vault_root: Path,
    *,
    glob: str = "**/*.md",
) -> list[Path]:
    """将 Firefly 博客幂等写入 `<vault_root>/public/raw/firefly/<id>.md`。

    仅当落盘字节发生变化时才写文件；返回本次实际写入的文件路径列表。
    """
    output_dir = Path(vault_root) / "public" / "raw" / "firefly"
    output_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for doc in load_firefly_documents(source_dir, glob=glob):
        rendered = doc.to_vault_markdown()
        target = output_dir / f"{doc.id}.md"
        new_bytes = rendered.encode("utf-8")
        if target.exists() and target.read_bytes() == new_bytes:
            continue
        target.write_bytes(new_bytes)
        written.append(target)
    return written
