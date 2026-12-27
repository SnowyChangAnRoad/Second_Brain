"""M1.6 Trilium 只读快照适配器（按白名单分支导出私有笔记）。"""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterable, Sequence
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from bs4 import BeautifulSoup
from markdownify import markdownify

from second_brain.adapters._markdown import Entry, output_directory, write_batch
from second_brain.models import (
    SourceAnchor,
    SourceDocument,
    SourceType,
    Visibility,
    compute_source_hash,
    normalize_text,
)

SNAPSHOT_ROOT = Path(__file__).resolve().parents[3] / "data" / "snapshots"

_EMBEDDED_IMAGE_RE = re.compile(r"data:image/[^\s;,)\"']+;base64,", re.IGNORECASE)
_NOTE_ID_RE = re.compile(r"[^a-z0-9_-]+")
_DATE_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})"
    r"(?:[T ](?P<time>\d{2}:\d{2}:\d{2})(?P<frac>\.\d+)?(?P<tz>Z|[+-]\d{2}:?\d{2})?)?$"
)
_EMBEDDED_PLACEHOLDER = "![embedded image stripped]()"

_REQUIRED_NOTE_COLUMNS = frozenset(
    {
        "noteId",
        "title",
        "type",
        "isDeleted",
        "isProtected",
        "dateCreated",
        "dateModified",
        "blobId",
    }
)
_REQUIRED_BRANCH_COLUMNS = frozenset({"noteId", "parentNoteId", "isDeleted"})
_REQUIRED_BLOB_COLUMNS = frozenset({"blobId", "content"})
_REQUIRED_ATTRIBUTE_COLUMNS = frozenset({"noteId", "type", "name"})


@dataclass(frozen=True)
class _Note:
    note_id: str
    title: str
    kind: str
    blob_id: str | None
    date_created: str
    date_modified: str
    protected: bool


# ---------------------------------------------------------------------------
# 参数与快照路径校验
# ---------------------------------------------------------------------------


def _root_ids(values: Sequence[str] | str) -> list[str]:
    items: Iterable[object] = [values] if isinstance(values, str) else values
    roots: list[str] = []
    for value in items:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("include_root_note_ids must contain non-empty note IDs")
        roots.append(value)
    if not roots:
        raise ValueError("include_root_note_ids must not be empty")
    return list(dict.fromkeys(roots))


def _exclude_label_set(values: Sequence[str] | str) -> set[str]:
    items: Iterable[object] = [values] if isinstance(values, str) else values
    labels: set[str] = set()
    for value in items:
        if not isinstance(value, str):
            raise ValueError("exclude_labels must contain strings")
        label = value.strip()
        if label:
            labels.add(label)
    return labels


def _include_type_set(values: Sequence[str] | str) -> set[str]:
    items: Iterable[object] = [values] if isinstance(values, str) else values
    kinds: set[str] = set()
    for value in items:
        if not isinstance(value, str):
            raise ValueError("include_types must contain strings")
        kinds.add(value)
    return kinds


def _validate_snapshot(snapshot_db: Path | str) -> Path:
    """仅允许项目 data/snapshots 内的普通快照文件。"""
    path = Path(snapshot_db)
    if any(part.is_symlink() or part.is_junction() for part in (path, *path.parents)):
        raise ValueError("unsafe Trilium snapshot path")
    if not path.is_file():
        raise ValueError("Trilium snapshot not found")
    resolved = path.resolve()
    root = SNAPSHOT_ROOT.resolve()
    if root not in resolved.parents:
        raise ValueError("Trilium snapshot must be inside data/snapshots")
    if resolved.stat().st_nlink != 1:
        raise ValueError("unsafe Trilium snapshot file")
    return resolved


def _connect_readonly(db_path: Path) -> sqlite3.Connection:
    uri = db_path.as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.execute("PRAGMA query_only = ON")
    return conn


# ---------------------------------------------------------------------------
# 结构校验与元数据读取
# ---------------------------------------------------------------------------


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {str(row[1]) for row in conn.execute(f'PRAGMA table_info("{table}")')}


def _require_columns(conn: sqlite3.Connection, table: str, required: frozenset[str]) -> set[str]:
    columns = _columns(conn, table)
    if not columns:
        raise ValueError(f"Trilium schema mismatch: missing table {table}")
    missing = sorted(required - columns)
    if missing:
        raise ValueError(f"Trilium schema mismatch: {table} missing columns: {', '.join(missing)}")
    return columns


def _read_notes(conn: sqlite3.Connection) -> dict[str, _Note]:
    _require_columns(conn, "notes", _REQUIRED_NOTE_COLUMNS)
    rows = conn.execute(
        "SELECT noteId, title, type, dateCreated, dateModified, blobId, isProtected "
        "FROM notes WHERE COALESCE(isDeleted, 0) = 0"
    )
    notes: dict[str, _Note] = {}
    for note_id, title, kind, created, modified, blob_id, is_protected in rows:
        if not note_id:
            continue
        notes[str(note_id)] = _Note(
            note_id=str(note_id),
            title=str(title or ""),
            kind=str(kind or ""),
            blob_id=None if blob_id is None else str(blob_id),
            date_created=str(created or ""),
            date_modified=str(modified or ""),
            protected=bool(is_protected),
        )
    return notes


def _read_branches(conn: sqlite3.Connection, notes: dict[str, _Note]) -> dict[str, list[str]]:
    columns = _require_columns(conn, "branches", _REQUIRED_BRANCH_COLUMNS)
    order = "notePosition, noteId" if "notePosition" in columns else "noteId"
    adjacency: dict[str, list[str]] = {}
    rows = conn.execute(
        "SELECT parentNoteId, noteId FROM branches "
        f"WHERE COALESCE(isDeleted, 0) = 0 ORDER BY {order}"
    )
    for parent, child in rows:
        if parent in notes and child in notes and parent != child:
            adjacency.setdefault(str(parent), []).append(str(child))
    return adjacency


def _label_excluded(conn: sqlite3.Connection, labels: set[str]) -> set[str]:
    columns = _require_columns(conn, "attributes", _REQUIRED_ATTRIBUTE_COLUMNS)
    query = "SELECT noteId, name FROM attributes WHERE type = 'label'"
    if "isDeleted" in columns:
        query += " AND COALESCE(isDeleted, 0) = 0"
    return {
        str(note_id)
        for note_id, name in conn.execute(query)
        if note_id and str(name) in labels
    }


def _excluded_notes(
    conn: sqlite3.Connection,
    notes: dict[str, _Note],
    adjacency: dict[str, list[str]],
    labels: set[str],
) -> set[str]:
    """先算排除集合：受保护或命中排除标签的节点及其后代全局排除。"""
    seeds = {note_id for note_id, note in notes.items() if note.protected}
    if labels:
        seeds |= _label_excluded(conn, labels)
    excluded: set[str] = set()
    pending = list(seeds)
    while pending:
        note_id = pending.pop()
        if note_id in excluded or note_id not in notes:
            continue
        excluded.add(note_id)
        pending.extend(adjacency.get(note_id, ()))
    return excluded


def _select_note_ids(
    roots: Sequence[str],
    notes: dict[str, _Note],
    adjacency: dict[str, list[str]],
    kinds: set[str],
    excluded: set[str],
) -> list[str]:
    selected: list[str] = []
    visited: set[str] = set()
    pending = list(reversed(roots))
    while pending:
        note_id = pending.pop()
        if note_id in visited:
            continue
        visited.add(note_id)
        if note_id in excluded or note_id not in notes:
            continue
        if notes[note_id].kind in kinds:
            selected.append(note_id)
        pending.extend(reversed(adjacency.get(note_id, ())))
    return sorted(selected)


# ---------------------------------------------------------------------------
# 正文读取与转换
# ---------------------------------------------------------------------------


def _decode_body(note_id: str, content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, bytes):
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError(f"Trilium note {note_id} body is not valid UTF-8") from exc
    raise ValueError(f"Trilium note {note_id} body has unsupported type")


def _read_bodies(
    conn: sqlite3.Connection, notes: dict[str, _Note], selected: Sequence[str]
) -> dict[str, str]:
    """仅按入选 ID 参数化查询正文，缺失关联时在写盘前报错。"""
    _require_columns(conn, "blobs", _REQUIRED_BLOB_COLUMNS)
    blob_ids: list[str] = []
    for note_id in selected:
        blob_id = notes[note_id].blob_id
        if not blob_id:
            raise ValueError(f"Trilium note {note_id} has no blob association")
        blob_ids.append(blob_id)
    unique = list(dict.fromkeys(blob_ids))
    placeholders = ",".join("?" * len(unique))
    rows = conn.execute(
        f"SELECT blobId, content FROM blobs WHERE blobId IN ({placeholders})", unique
    )
    found = {str(blob_id): content for blob_id, content in rows}
    bodies: dict[str, str] = {}
    for note_id, blob_id in zip(selected, blob_ids, strict=True):
        if blob_id not in found:
            raise ValueError(f"Trilium blob missing for note {note_id}")
        bodies[note_id] = _decode_body(note_id, found[blob_id])
    return bodies


def _html_to_markdown(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    tokens: list[str] = []
    for index, img in enumerate(soup.find_all("img")):
        src = str(img.get("src") or "")
        if src.strip().lower().startswith("data:image/"):
            token = f"SBEMBEDDEDIMAGE{index}TOKEN"
            tokens.append(token)
            img.replace_with(soup.new_string(f"\n\n{token}\n\n"))
    converted = markdownify(str(soup), heading_style="ATX")
    for token in tokens:
        converted = converted.replace(token, _EMBEDDED_PLACEHOLDER)
    return converted


def _fenced(content: str, language: str) -> str:
    longest = max((len(match) for match in re.findall(r"`+", content)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}{language}\n{content}\n{fence}"


def _convert_body(note_id: str, kind: str, body: str) -> str:
    if kind == "text":
        content = _html_to_markdown(body)
    elif kind in {"code", "mermaid"}:
        if _EMBEDDED_IMAGE_RE.search(body):
            raise ValueError(f"Trilium note {note_id} contains embedded image data")
        content = _fenced(body, "mermaid" if kind == "mermaid" else "")
    else:
        raise ValueError(f"Trilium note {note_id} has unsupported type '{kind}'")
    normalized = normalize_text(content)
    if _EMBEDDED_IMAGE_RE.search(normalized):
        raise ValueError(f"Trilium note {note_id} still contains embedded image data")
    return normalized


def _to_iso(value: str, note_id: str) -> str:
    match = _DATE_RE.match(value.strip())
    if not match:
        raise ValueError(f"Trilium note {note_id} has an invalid date")
    date_part = match.group("date")
    if not match.group("time"):
        return date_part
    result = f"{date_part}T{match.group('time')}{match.group('frac') or ''}"
    tz = match.group("tz")
    if tz == "Z":
        return f"{result}Z"
    if tz:
        digits = tz[1:].replace(":", "")
        return f"{result}{tz[0]}{digits[:2]}:{digits[2:]}"
    return result


def _document_ids(selected: Sequence[str]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for note_id in selected:
        suffix = _NOTE_ID_RE.sub("", note_id.lower())
        if not suffix:
            raise ValueError(f"Trilium note {note_id} cannot form a document id")
        if suffix in mapping and mapping[suffix] != note_id:
            raise ValueError(f"Trilium note IDs collide after normalization: {note_id}")
        mapping[suffix] = note_id
    return {note_id: f"trilium_{suffix}" for suffix, note_id in mapping.items()}


def _revision_counts(conn: sqlite3.Connection, selected: Sequence[str]) -> dict[str, int]:
    columns = _require_columns(conn, "revisions", frozenset({"noteId"}))
    placeholders = ",".join("?" * len(selected))
    query = f"SELECT noteId, COUNT(*) FROM revisions WHERE noteId IN ({placeholders})"
    if "isDeleted" in columns:
        query += " AND COALESCE(isDeleted, 0) = 0"
    query += " GROUP BY noteId"
    return {str(note_id): int(count) for note_id, count in conn.execute(query, list(selected))}


def _build_documents(
    conn: sqlite3.Connection,
    notes: dict[str, _Note],
    selected: Sequence[str],
    *,
    include_revisions_summary: bool,
) -> list[SourceDocument]:
    if not selected:
        return []
    ids = _document_ids(selected)
    bodies = _read_bodies(conn, notes, selected)
    revisions = _revision_counts(conn, selected) if include_revisions_summary else {}
    documents: list[SourceDocument] = []
    for note_id in selected:
        note = notes[note_id]
        title = note.title.strip()
        if not title:
            raise ValueError(f"Trilium note {note_id} has an empty title")
        created = _to_iso(note.date_created, note_id)
        modified = _to_iso(note.date_modified, note_id)
        content = _convert_body(note_id, note.kind, bodies[note_id])
        source_path = f"trilium://{note_id}"
        count = revisions.get(note_id, 0) if include_revisions_summary else None
        doc_id = ids[note_id]
        documents.append(
            SourceDocument(
                id=doc_id,
                title=title,
                content=content,
                source_type=SourceType.TRILIUM,
                source_path=source_path,
                source_hash=compute_source_hash(content),
                visibility=Visibility.PRIVATE,
                updated_at=modified,
                created_at=created,
                source_anchor=SourceAnchor(
                    source_type=SourceType.TRILIUM,
                    source_path=source_path,
                    note_id=note_id,
                    date_created=created,
                    date_modified=modified,
                    revision_count=count,
                    revision_summary=f"共 {count} 次修订" if count is not None else None,
                ),
                suggested_rel_path=f"{doc_id}.md",
            )
        )
    return documents


# ---------------------------------------------------------------------------
# 两个公开入口
# ---------------------------------------------------------------------------


def load_trilium_documents(
    snapshot_db: Path | str,
    *,
    include_root_note_ids: Sequence[str],
    exclude_labels: Sequence[str] = (),
    include_types: Sequence[str] = ("text", "code", "mermaid"),
    include_revisions_summary: bool = False,
) -> list[SourceDocument]:
    """按白名单根分支导出的只读文档列表；不写盘。"""
    roots = _root_ids(include_root_note_ids)
    labels = _exclude_label_set(exclude_labels)
    kinds = _include_type_set(include_types)
    db_path = _validate_snapshot(snapshot_db)
    with closing(_connect_readonly(db_path)) as conn:
        notes = _read_notes(conn)
        if any(root not in notes for root in roots):
            raise ValueError("include_root_note_ids contains unknown or deleted notes")
        adjacency = _read_branches(conn, notes)
        excluded = _excluded_notes(conn, notes, adjacency, labels)
        selected = _select_note_ids(roots, notes, adjacency, kinds, excluded)
        return _build_documents(
            conn, notes, selected, include_revisions_summary=include_revisions_summary
        )


def sync_trilium_vault(
    snapshot_db: Path | str,
    vault_root: Path | str,
    *,
    include_root_note_ids: Sequence[str],
    exclude_labels: Sequence[str] = (),
    include_types: Sequence[str] = ("text", "code", "mermaid"),
    include_revisions_summary: bool = False,
) -> list[Path]:
    """写入 vault/private/raw/trilium，仅返回本次实际写入的路径。"""
    documents = load_trilium_documents(
        snapshot_db,
        include_root_note_ids=include_root_note_ids,
        exclude_labels=exclude_labels,
        include_types=include_types,
        include_revisions_summary=include_revisions_summary,
    )
    output = output_directory(Path(snapshot_db).parent, Path(vault_root), "private", "trilium")
    return write_batch(output, [Entry(doc, use_mtime=False) for doc in documents])
