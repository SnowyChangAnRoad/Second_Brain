"""M1.4 Trilium 只读分支探查脚本。

将配置的 Trilium 备份数据库复制到快照路径（绝不直接以写模式打开原备份），
再以 `mode=ro` 只读打开快照，导出树形分支报告到 `data/snapshots/trilium_tree.md`。
报告仅包含 noteId、标题、类型、子节点数与日期范围，**绝不输出正文内容**。

用法：
  uv run python scripts/inspect_trilium.py
  uv run python scripts/inspect_trilium.py --backup-db <path> --snapshot-db <path> --report <path>
"""

from __future__ import annotations

import argparse
import shutil
import sqlite3
import sys
import tomllib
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
    p = Path(value).expanduser()
    return p if p.is_absolute() else (base / p)


def _load_config(config_path: Path) -> dict:
    if not config_path.is_file():
        return {}
    try:
        with config_path.open("rb") as fh:
            return tomllib.load(fh)
    except tomllib.TOMLDecodeError as exc:
        raise SystemExit(f"invalid config TOML: {config_path}: {exc}") from exc


def resolve_paths(
    *,
    config_path: Path,
    backup_db: str | None,
    snapshot_db: str | None,
    report: str | None,
) -> tuple[Path, Path, Path]:
    cfg_cache: dict | None = None

    def get_cfg() -> dict:
        nonlocal cfg_cache
        if cfg_cache is None:
            cfg_cache = _load_config(config_path)
        return cfg_cache

    base = config_path.parent

    backup = _resolve_cli_path(backup_db, Path.cwd())
    if backup is None:
        trilium = get_cfg().get("sources", {}).get("trilium", {})
        cfg_backup = trilium.get("backup_db_path")
        if not cfg_backup or "REPLACE_WITH_LOCAL_PATH" in str(cfg_backup):
            raise SystemExit(
                "missing backup_db_path: pass --backup-db or set [sources.trilium].backup_db_path"
            )
        backup = _resolve_cli_path(str(cfg_backup), base)

    snapshot = _resolve_cli_path(snapshot_db, Path.cwd())
    if snapshot is None:
        cfg = get_cfg()
        trilium = cfg.get("sources", {}).get("trilium", {})
        paths_cfg = cfg.get("paths", {})
        cfg_snapshot = trilium.get("snapshot_db_path")
        if cfg_snapshot:
            snapshot = _resolve_cli_path(str(cfg_snapshot), base)
        else:
            snapshots_dir = paths_cfg.get("snapshots_dir")
            snapshot = (
                _resolve_cli_path(str(snapshots_dir), base) / "trilium_backup.db"
                if snapshots_dir
                else DEFAULT_SNAPSHOT
            )

    report_path = _resolve_cli_path(report, Path.cwd())
    if report_path is None:
        report_path = (
            snapshot.parent / "trilium_tree.md" if snapshot != DEFAULT_SNAPSHOT else DEFAULT_REPORT
        )

    return backup, snapshot, report_path


def copy_snapshot(backup_db: Path, snapshot_db: Path) -> None:
    """把原备份复制到快照路径（仅读取原文件）。"""
    if not backup_db.is_file():
        raise SystemExit(f"Trilium backup database not found: {backup_db}")
    snapshot_db.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(backup_db, snapshot_db)


def _fmt_date(value: str) -> str:
    text = value.strip().replace("T", " ")
    return text[:16] if len(text) >= 16 else text


def _table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return {row[1] for row in rows}


def read_tree(snapshot_db: Path) -> tuple[list[NoteNode], dict[str, int]]:
    """只读打开快照库，构造未删除笔记的树结构并返回 (roots, type_counts)。"""
    uri = f"file:{snapshot_db.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        conn.execute("PRAGMA query_only = ON")
        note_cols = _table_columns(conn, "notes")
        branch_cols = _table_columns(conn, "branches")
        if not {"noteId", "title", "type"} <= note_cols:
            raise SystemExit("unexpected Trilium schema: missing notes columns")
        if not {"noteId", "parentNoteId"} <= branch_cols:
            raise SystemExit("unexpected Trilium schema: missing branches columns")

        has_deleted = "isDeleted" in note_cols
        date_created_col = "dateCreated" if "dateCreated" in note_cols else None
        date_modified_col = "dateModified" if "dateModified" in note_cols else None
        select_parts = [
            "noteId",
            "title",
            "type",
            "isDeleted" if has_deleted else "0 AS isDeleted",
            f"{date_created_col} AS dateCreated" if date_created_col else "'' AS dateCreated",
            f"{date_modified_col} AS dateModified" if date_modified_col else "'' AS dateModified",
        ]
        note_rows = conn.execute(f"SELECT {', '.join(select_parts)} FROM notes").fetchall()

        type_counts: dict[str, int] = {}
        notes: dict[str, NoteNode] = {}
        for note_id, title, note_type, is_deleted, d_created, d_modified in note_rows:
            type_counts[str(note_type)] = type_counts.get(str(note_type), 0) + 1
            if int(is_deleted or 0) != 0:
                continue
            notes[str(note_id)] = NoteNode(
                note_id=str(note_id),
                title=str(title or "").replace("\r", " ").replace("\n", " ").strip(),
                note_type=str(note_type or ""),
                date_created=_fmt_date(str(d_created or "")),
                date_modified=_fmt_date(str(d_modified or "")),
            )

        order_expr = "notePosition" if "notePosition" in branch_cols else "rowid"
        branch_rows = conn.execute(
            f"SELECT parentNoteId, noteId FROM branches ORDER BY {order_expr}, noteId"
        ).fetchall()
    finally:
        conn.close()

    child_ids: dict[str, list[str]] = {}
    child_set: set[str] = set()
    for parent_id, note_id in branch_rows:
        parent_key, note_key = str(parent_id), str(note_id)
        if parent_key not in notes or note_key not in notes or parent_key == note_key:
            continue
        siblings = child_ids.setdefault(parent_key, [])
        if note_key not in siblings:
            siblings.append(note_key)
            child_set.add(note_key)

    roots = [nid for nid in sorted(notes) if nid not in child_set]

    def attach(note_id: str, seen: set[str]) -> NoteNode:
        node = notes[note_id]
        for cid in child_ids.get(note_id, []):
            if cid in seen:
                continue
            seen.add(cid)
            node.children.append(attach(cid, seen))
        return node

    root_nodes = [attach(nid, {nid}) for nid in roots]
    return root_nodes, dict(sorted(type_counts.items()))


def _render_node(node: NoteNode, depth: int, lines: list[str]) -> None:
    indent = "  " * depth
    date_range = (
        f"{node.date_created} ~ {node.date_modified}" if node.date_created else node.date_modified
    )
    title = node.title or "(untitled)"
    lines.append(
        f"{indent}- **{title}** `{node.note_id}` | type={node.note_type} "
        f"| children={len(node.children)} | {date_range}"
    )
    for child in node.children:
        _render_node(child, depth + 1, lines)


def _snapshot_label(snapshot_db: Path) -> str:
    try:
        return snapshot_db.resolve().relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return snapshot_db.name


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
        _render_node(root, 0, lines)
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
    copy_snapshot(backup_db, snapshot_db)
    roots, type_counts = read_tree(snapshot_db)
    active_notes = sum(1 + _count_descendants(r) for r in roots)
    total_notes = sum(type_counts.values())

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


def _count_descendants(node: NoteNode) -> int:
    return sum(1 + _count_descendants(child) for child in node.children)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
