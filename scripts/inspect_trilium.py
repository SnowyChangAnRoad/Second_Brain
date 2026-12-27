"""M1.4 复制 Trilium 备份，仅从只读快照导出分支元数据。"""

from __future__ import annotations

import argparse
import shutil
import sqlite3
import sys
import tomllib
from collections import Counter
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = REPO_ROOT / "config.local.toml"
DEFAULT_SNAPSHOT = REPO_ROOT / "data" / "snapshots" / "trilium_backup.db"
DEFAULT_REPORT = REPO_ROOT / "data" / "snapshots" / "trilium_tree.md"


@dataclass
class NoteNode:
    note_id: str
    title: str
    note_type: str
    date_created: str = ""
    date_modified: str = ""
    children: list[NoteNode] = field(default_factory=list)


def _resolve_cli_path(value: str | None, base: Path) -> Path | None:
    if not value:
        return None
    return base / Path(value).expanduser()


def _load_config(config_path: Path) -> dict:
    if not config_path.is_file():
        return {}
    try:
        with config_path.open("rb") as fh:
            return tomllib.load(fh)
    except tomllib.TOMLDecodeError as exc:
        raise SystemExit(f"invalid config TOML: {config_path}: {exc}") from exc


def resolve_paths(
    *, config_path: Path, backup_db: str | None, snapshot_db: str | None, report: str | None
) -> tuple[Path, Path, Path]:
    cfg = {} if backup_db and snapshot_db else _load_config(config_path)
    trilium = cfg.get("sources", {}).get("trilium", {})
    base = config_path.absolute().parent
    backup = _resolve_cli_path(backup_db, Path.cwd())
    if backup is None:
        cfg_backup = trilium.get("backup_db_path")
        if not cfg_backup or "REPLACE_WITH_LOCAL_PATH" in str(cfg_backup):
            raise SystemExit(
                "missing backup_db_path: pass --backup-db or set [sources.trilium].backup_db_path"
            )
        backup = base / Path(cfg_backup).expanduser()

    snapshot = _resolve_cli_path(snapshot_db, Path.cwd()) or _resolve_cli_path(
        trilium.get("snapshot_db_path"), base
    )
    if snapshot is None:
        directory = _resolve_cli_path(cfg.get("paths", {}).get("snapshots_dir"), base)
        snapshot = directory / DEFAULT_SNAPSHOT.name if directory else DEFAULT_SNAPSHOT
    report_path = _resolve_cli_path(report, Path.cwd()) or snapshot.parent / DEFAULT_REPORT.name
    return backup, snapshot, report_path


def _validate_paths(backup: Path, snapshot: Path, report: Path | None = None) -> None:
    root = REPO_ROOT / "data" / "snapshots"
    paths = [backup, snapshot] if report is None else [backup, snapshot, report]
    for path in paths:
        if any(p.is_symlink() or p.is_junction() for p in (path, *path.parents)):
            raise SystemExit("linked Trilium paths are not allowed")
        if path.exists() and (not path.is_file() or path.stat().st_nlink > 1):
            raise SystemExit("expected an unlinked regular file")
        if any(p.exists() and not p.is_dir() for p in path.parents):
            raise SystemExit("invalid Trilium parent directory")
    if not backup.is_file():
        raise SystemExit(f"Trilium backup database not found: {backup}")
    for output in paths[1:]:
        if root not in output.parents or root not in output.resolve().parents:
            raise SystemExit("outputs must be inside project data/snapshots")
        if any(
            part.endswith((".", " ")) or ":" in part or Path(part).is_reserved()
            for part in output.relative_to(root).parts
        ):
            raise SystemExit("invalid output path")
    resolved = [p.resolve() for p in paths]
    if len(set(resolved)) != len(paths) or any(
        parent in resolved for path in resolved for parent in path.parents
    ):
        raise SystemExit("backup, snapshot and report must be distinct")


def copy_snapshot(backup_db: Path, snapshot_db: Path, report: Path | None = None) -> None:
    _validate_paths(backup_db, snapshot_db, report)
    snapshot_db.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(backup_db, snapshot_db)


def _fmt_date(value: str) -> str:
    return value.strip().replace("T", " ")[:16]


def _table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}


def read_tree(snapshot_db: Path) -> tuple[list[NoteNode], dict[str, int], int]:
    """保留每个 ID 的唯一节点及全部有效边；渲染时按当前路径断环。"""
    _validate_paths_for_read(snapshot_db)
    uri = snapshot_db.resolve().as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as conn:
        conn.execute("PRAGMA query_only = ON")
        note_cols = _table_columns(conn, "notes")
        branch_cols = _table_columns(conn, "branches")
        if not {"noteId", "title", "type"} <= note_cols:
            raise SystemExit("unexpected Trilium schema: missing notes columns")
        if not {"noteId", "parentNoteId"} <= branch_cols:
            raise SystemExit("unexpected Trilium schema: missing branches columns")
        fields = [
            "noteId",
            "title",
            "type",
            "isDeleted" if "isDeleted" in note_cols else "0",
            "dateCreated" if "dateCreated" in note_cols else "''",
            "dateModified" if "dateModified" in note_cols else "''",
        ]
        notes: dict[str, NoteNode] = {}
        total = conn.execute("SELECT COUNT(DISTINCT noteId) FROM notes").fetchone()[0]
        for nid, title, kind, deleted, created, modified in conn.execute(
            f"SELECT {', '.join(fields)} FROM notes"
        ):
            if not nid or int(deleted or 0):
                continue
            notes[nid] = NoteNode(
                nid,
                str(title or "").replace("\r", " ").replace("\n", " ").strip(),
                str(kind or ""),
                _fmt_date(created or ""),
                _fmt_date(modified or ""),
            )

        order = "notePosition" if "notePosition" in branch_cols else "noteId"
        where = "WHERE COALESCE(isDeleted, 0) = 0" if "isDeleted" in branch_cols else ""
        children: set[str] = set()
        for parent, child in conn.execute(
            f"SELECT parentNoteId, noteId FROM branches {where} ORDER BY {order}, noteId"
        ):
            if parent not in notes or child not in notes or parent == child:
                continue
            if notes[child] not in notes[parent].children:
                notes[parent].children.append(notes[child])
                children.add(child)

    roots = [notes[nid] for nid in sorted(notes.keys() - children)]
    # 无自然根的环也要在报告中可见。
    covered = set()
    for node in [*roots, *notes.values()]:
        if node.note_id not in covered:
            if node.note_id in children:
                roots.append(node)
            covered.update(_reachable(node))
    counts = Counter(node.note_type for node in notes.values())
    return roots, dict(sorted(counts.items())), total


def _validate_paths_for_read(path: Path) -> None:
    root = REPO_ROOT / "data" / "snapshots"
    if (
        root not in path.resolve().parents
        or path.stat().st_nlink > 1
        or any(p.is_symlink() or p.is_junction() for p in (path, *path.parents))
    ):
        raise SystemExit("expected a local snapshot in data/snapshots")


def _reachable(node: NoteNode) -> set[str]:
    seen = set()
    pending = [node]
    while pending:
        current = pending.pop()
        if current.note_id not in seen:
            seen.add(current.note_id)
            pending.extend(current.children)
    return seen


def _render_node(node: NoteNode, ancestors: set[str], lines: list[str]) -> None:
    indent = "  " * len(ancestors)
    date_range = (
        f"{node.date_created} ~ {node.date_modified}" if node.date_created else node.date_modified
    )
    title = node.title or "(untitled)"
    lines.append(
        f"{indent}- **{title}** `{node.note_id}` | type={node.note_type} "
        f"| children={len(node.children)} | descendants={len(_reachable(node)) - 1} | {date_range}"
    )
    ancestors.add(node.note_id)
    for child in node.children:
        if child.note_id not in ancestors:
            _render_node(child, ancestors, lines)
    ancestors.remove(node.note_id)


def _snapshot_label(snapshot_db: Path) -> str:
    return snapshot_db.resolve().relative_to(REPO_ROOT).as_posix()


def render_report(
    roots: list[NoteNode],
    type_counts: dict[str, int],
    *,
    snapshot_db: Path,
    total_notes: int,
    active_notes: int,
) -> str:
    lines = [
        "# Trilium 分支树报告",
        "",
        f"> 只读快照: `{_snapshot_label(snapshot_db)}`（仅元数据，不含正文内容）",
        "",
        "## 概览",
        "",
        f"- 笔记总数（含已删除）: {total_notes}",
        f"- 有效笔记数: {active_notes}",
        f"- 根节点数: {len(roots)}",
        "- 类型分布: " + ", ".join(f"{k}={v}" for k, v in type_counts.items()),
        "",
        "## 分支树",
        "",
    ]
    for root in roots:
        _render_node(root, set(), lines)
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect Trilium backup via read-only snapshot")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="路径配置 TOML")
    parser.add_argument("--backup-db", default=None, help="Trilium 备份库路径（只读源）")
    parser.add_argument("--snapshot-db", default=None, help="快照副本输出路径")
    parser.add_argument("--report", default=None, help="树形报告输出路径")
    args = parser.parse_args(argv)

    backup_db, snapshot_db, report_path = resolve_paths(
        config_path=Path(args.config),
        backup_db=args.backup_db,
        snapshot_db=args.snapshot_db,
        report=args.report,
    )
    copy_snapshot(backup_db, snapshot_db, report_path)
    roots, type_counts, total_notes = read_tree(snapshot_db)
    active_notes = sum(type_counts.values())
    report = render_report(
        roots,
        type_counts,
        snapshot_db=snapshot_db,
        total_notes=total_notes,
        active_notes=active_notes,
    )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_bytes(report.encode("utf-8"))
    print(
        f"report={_snapshot_label(report_path)} notes={total_notes} "
        f"active={active_notes} roots={len(roots)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
