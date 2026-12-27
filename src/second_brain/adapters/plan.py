"""M1.3 学习计划工作区只读适配器。"""

from __future__ import annotations

import contextlib
import hashlib
import re
from datetime import date, datetime
from pathlib import Path, PurePosixPath
from typing import Any

from second_brain.adapters._markdown import Entry, output_directory, read_source, scan, write_batch
from second_brain.models import SourceDocument, SourceType, Visibility, compute_source_hash

_FILENAME_DATE_RE = re.compile(r"(?<!\d)(\d{4})[-_.]?(\d{2})[-_.]?(\d{2})(?!\d)")
_FILENAME_WEEK_RE = re.compile(r"(?:week|w)[\s_-]*(\d{1,2})(?!\d)", re.IGNORECASE)
_SLUG_RE = re.compile(r"[^a-z0-9]+")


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
    rel_path, meta, body = read_source(path, Path(root), required=False)
    filename_stem = PurePosixPath(rel_path).stem
    raw_title = meta.get("title")
    title = str(raw_title).strip() if raw_title is not None else ""
    mtime = datetime.fromtimestamp(path.stat().st_mtime).astimezone().replace(microsecond=0)
    doc_id = _make_plan_id(rel_path)
    return SourceDocument(
        id=doc_id,
        title=title or filename_stem.strip(),
        content=body,
        source_type=SourceType.PLAN,
        source_path=rel_path,
        source_hash=compute_source_hash(body),
        visibility=Visibility.PRIVATE,
        updated_at=mtime.isoformat(),
        tags=meta.get("tags", []),
        suggested_rel_path=f"{doc_id}.md",
        extra=_extract_filename_meta(filename_stem),
    )


def load_plan_documents(source_dir: Path, *, glob: str = "**/*.md") -> list[SourceDocument]:
    """扫描学习计划目录，按相对路径排序返回全部 `SourceDocument`。"""
    return [parse_plan_file(path, root=source_dir) for path in scan(Path(source_dir), glob)]


def sync_plan_vault(
    source_dir: Path,
    vault_root: Path,
    *,
    glob: str = "**/*.md",
) -> list[Path]:
    """同步到 private/raw/plan，仅返回正文或有效元数据变化时写入的路径。"""
    output = output_directory(Path(source_dir), Path(vault_root), "private", "plan")
    return write_batch(output, [Entry(doc) for doc in load_plan_documents(source_dir, glob=glob)])
