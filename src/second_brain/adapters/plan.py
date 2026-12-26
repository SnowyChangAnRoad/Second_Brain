"""M1.3 学习计划工作区只读适配器。

扫描学习计划目录下的 Markdown 笔记，保留相对路径、标题、修改时间与文件名
中的日期/周次信息，幂等写入 `vault/private/raw/plan/<id>.md`。严格只读源目录。
"""

from __future__ import annotations

import contextlib
import hashlib
import re
from datetime import date, datetime
from pathlib import Path, PurePosixPath
from typing import Any

import yaml

from second_brain.models import (
    DocumentStatus,
    SourceDocument,
    SourceType,
    Visibility,
    compute_source_hash,
)

_FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.DOTALL)
_FILENAME_DATE_RE = re.compile(r"(?<!\d)(\d{4})[-_.]?(\d{2})[-_.]?(\d{2})(?!\d)")
_FILENAME_WEEK_RE = re.compile(r"(?:week|w)[\s_-]*(\d{1,2})(?!\d)", re.IGNORECASE)
_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _parse_frontmatter(text: str, rel_path: str) -> tuple[dict[str, Any], str]:
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    parsed = yaml.safe_load(match.group(1))
    if not isinstance(parsed, dict):
        raise ValueError(f"Frontmatter must be a YAML mapping in '{rel_path}'")
    return parsed, text[match.end() :]


def _make_plan_id(rel_path: str) -> str:
    stem = PurePosixPath(rel_path).with_suffix("").as_posix()
    slug = _SLUG_RE.sub("_", stem.lower()).strip("_-")
    slug = re.sub(r"_+", "_", slug)[:64].strip("_-")
    short_hash = hashlib.sha256(rel_path.encode("utf-8")).hexdigest()[:8]
    return f"plan_{slug}_{short_hash}" if slug else f"plan_{short_hash}"


def _extract_filename_meta(stem: str) -> dict[str, Any]:
    extra: dict[str, Any] = {}
    date_match = _FILENAME_DATE_RE.search(stem)
    if date_match:
        year, month, day = (int(g) for g in date_match.groups())
        with contextlib.suppress(ValueError):
            extra["filename_date"] = date(year, month, day).isoformat()
    week_match = _FILENAME_WEEK_RE.search(stem)
    if week_match:
        extra["filename_week"] = int(week_match.group(1))
    return extra


def parse_plan_file(path: Path, *, root: Path) -> SourceDocument:
    """解析单个学习计划 Markdown 文件为 `SourceDocument`（不修改源文件）。"""
    path = Path(path)
    root = Path(root)
    rel_path = path.resolve().relative_to(root.resolve()).as_posix()

    raw_bytes = path.read_bytes()
    text = raw_bytes.decode("utf-8").lstrip("\ufeff")
    frontmatter, body = _parse_frontmatter(text, rel_path)

    filename_stem = PurePosixPath(rel_path).stem
    raw_title = frontmatter.get("title")
    title = str(raw_title).strip() if raw_title is not None else ""
    if not title:
        title = filename_stem.strip()

    raw_tags = frontmatter.get("tags")
    if raw_tags is None:
        tags: list[str] = []
    elif isinstance(raw_tags, str):
        tags = [raw_tags]
    elif isinstance(raw_tags, list):
        tags = raw_tags
    else:
        raise ValueError(f"Frontmatter field 'tags' must be a list in '{rel_path}'")

    mtime = datetime.fromtimestamp(path.stat().st_mtime).astimezone().replace(microsecond=0)
    extra = _extract_filename_meta(filename_stem)
    doc_id = _make_plan_id(rel_path)

    return SourceDocument(
        id=doc_id,
        title=title,
        content=body,
        source_type=SourceType.PLAN,
        source_path=rel_path,
        source_hash=compute_source_hash(body),
        visibility=Visibility.PRIVATE,
        updated_at=mtime.isoformat(),
        tags=tags,
        status=DocumentStatus.ACTIVE,
        suggested_rel_path=f"{doc_id}.md",
        extra=extra,
    )


def load_plan_documents(source_dir: Path, *, glob: str = "**/*.md") -> list[SourceDocument]:
    """扫描学习计划目录，按相对路径排序返回全部 `SourceDocument`。"""
    source_dir = Path(source_dir)
    if not source_dir.is_dir():
        raise FileNotFoundError(f"Plan source directory not found: {source_dir}")

    files = sorted(
        (p for p in source_dir.glob(glob) if p.is_file()),
        key=lambda p: p.relative_to(source_dir).as_posix(),
    )
    return [parse_plan_file(path, root=source_dir) for path in files]


def sync_plan_vault(
    source_dir: Path,
    vault_root: Path,
    *,
    glob: str = "**/*.md",
) -> list[Path]:
    """将学习计划笔记幂等写入 `<vault_root>/private/raw/plan/<id>.md`。

    仅当落盘字节发生变化时才写文件；返回本次实际写入的文件路径列表。
    """
    output_dir = Path(vault_root) / "private" / "raw" / "plan"
    output_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for doc in load_plan_documents(source_dir, glob=glob):
        rendered = doc.to_vault_markdown()
        target = output_dir / f"{doc.id}.md"
        new_bytes = rendered.encode("utf-8")
        if target.exists() and target.read_bytes() == new_bytes:
            continue
        target.write_bytes(new_bytes)
        written.append(target)
    return written
