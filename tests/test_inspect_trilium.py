"""M1.4 Trilium 只读分支探查脚本离线单测（tmp_path 动态生成微型 SQLite 夹具）。"""

from __future__ import annotations

import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "inspect_trilium.py"


@pytest.fixture(autouse=True)
def _project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    local = tmp_path / "scripts" / SCRIPT.name
    local.parent.mkdir()
    shutil.copyfile(SCRIPT, local)
    monkeypatch.setattr(sys.modules[__name__], "SCRIPT", local)
    monkeypatch.setattr(sys.modules[__name__], "REPO_ROOT", tmp_path)


CANARY_BODY = "CANARY_" + "PRIVATE_BODY_MUST_NOT_APPEAR"


def _build_sample_db(db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE notes (
                noteId TEXT PRIMARY KEY,
                title TEXT,
                type TEXT,
                isDeleted INTEGER DEFAULT 0,
                dateCreated TEXT,
                dateModified TEXT
            );
            CREATE TABLE branches (
                branchId TEXT PRIMARY KEY,
                noteId TEXT,
                parentNoteId TEXT,
                notePosition INTEGER DEFAULT 0
            );
            CREATE TABLE blobs (
                blobId TEXT PRIMARY KEY,
                noteId TEXT,
                content TEXT
            );
            """
        )
        notes = [
            ("root", "Root", "text", 0, "2026-11-15 08:00:00.000", "2026-11-16 09:30:00.000"),
            ("comp1", "计算机笔记", "text", 0, "2026-11-15 08:01:00", "2026-11-15 10:00:00"),
            ("c1", "索引笔记", "text", 0, "2026-11-15 08:02:00", "2026-11-15 08:30:00"),
            ("essay1", "随笔", "mermaid", 0, "2026-11-15 08:03:00", "2026-11-15 08:04:00"),
            ("del1", "已删除笔记", "text", 1, "2026-11-15 08:05:00", "2026-11-15 08:06:00"),
            ("template1", "模板", "text", 0, "2026-11-15 08:07:00", "2026-11-15 08:08:00"),
        ]
        conn.executemany("INSERT INTO notes VALUES (?, ?, ?, ?, ?, ?)", notes)
        branches = [
            ("b-root", "root", "none", 0),
            ("b-comp", "comp1", "root", 10),
            ("b-c1", "c1", "comp1", 10),
            ("b-essay", "essay1", "root", 20),
            ("b-del", "del1", "root", 30),
            ("b-tpl", "template1", "comp1", 20),
        ]
        conn.executemany("INSERT INTO branches VALUES (?, ?, ?, ?)", branches)
        conn.execute(
            "INSERT INTO blobs VALUES (?, ?, ?)", ("blob1", "c1", f"# 私密正文\n{CANARY_BODY}\n")
        )
        conn.commit()
    finally:
        conn.close()


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=REPO_ROOT,
        check=False,
    )


def _init_paths(tmp_path: Path) -> tuple[Path, Path, Path, Path]:
    backup = tmp_path / "trilium_src" / "backup-daily.db"
    backup.parent.mkdir(parents=True)
    _build_sample_db(backup)
    snapshot = tmp_path / "data" / "snapshots" / "trilium_backup.db"
    report = snapshot.parent / "trilium_tree.md"
    return backup, snapshot, report, tmp_path / "config.local.toml"


# ---------------------------------------------------------------------------
# CLI 端到端
# ---------------------------------------------------------------------------


def test_cli_with_explicit_paths(tmp_path: Path) -> None:
    backup, snapshot, report, _ = _init_paths(tmp_path)
    before = (backup.read_bytes(), backup.stat().st_mtime_ns)

    proc = _run_cli(
        "--backup-db",
        str(backup),
        "--snapshot-db",
        str(snapshot),
        "--report",
        str(report),
    )
    assert proc.returncode == 0, proc.stderr
    assert snapshot.is_file()
    assert report.is_file()
    assert snapshot.read_bytes() == backup.read_bytes()

    after = (backup.read_bytes(), backup.stat().st_mtime_ns)
    assert after == before

    text = report.read_text(encoding="utf-8")
    assert "计算机笔记" in text and "comp1" in text
    assert "type=text" in text
    assert "索引笔记" in text and "c1" in text
    assert "**随笔** `essay1` | type=mermaid | children=0" in text
    assert "**Root** `root` | type=text | children=2 |" in text
    assert "2026-11-15 08:00 ~ 2026-11-16 09:30" in text
    assert "已删除笔记" not in text and "del1" not in text
    assert CANARY_BODY not in text
    assert CANARY_BODY not in proc.stdout
    assert str(tmp_path) not in text

    assert "notes=6" in proc.stdout
    assert "roots=1" in proc.stdout


def test_tree_indentation_reflects_hierarchy(tmp_path: Path) -> None:
    backup, snapshot, report, _ = _init_paths(tmp_path)
    proc = _run_cli(
        "--backup-db", str(backup), "--snapshot-db", str(snapshot), "--report", str(report)
    )
    assert proc.returncode == 0, proc.stderr
    lines = report.read_text(encoding="utf-8").splitlines()
    root_line = next(line for line in lines if "`root`" in line)
    comp_line = next(line for line in lines if "`comp1`" in line)
    c1_line = next(line for line in lines if "`c1`" in line)
    assert root_line.startswith("- **Root**")
    assert comp_line.startswith("  - **计算机笔记**")
    assert c1_line.startswith("    - **索引笔记**")
    assert "children=2" in root_line
    assert "children=2" in comp_line
    assert "children=0" in c1_line


def test_cli_reads_config_when_args_absent(tmp_path: Path) -> None:
    backup, snapshot, report, cfg_path = _init_paths(tmp_path)
    cfg_path.write_text(
        "[paths]\n"
        'snapshots_dir = "' + snapshot.parent.as_posix() + '"\n'
        "[sources.trilium]\n"
        'backup_db_path = "' + backup.as_posix() + '"\n'
        'snapshot_db_path = "' + snapshot.as_posix() + '"\n',
        encoding="utf-8",
    )
    proc = _run_cli("--config", str(cfg_path))
    assert proc.returncode == 0, proc.stderr
    assert snapshot.is_file()
    assert report.is_file()
    text = report.read_text(encoding="utf-8")
    assert "笔记总数（含已删除）: 6" in text
    assert "有效笔记数: 5" in text


def test_cli_overrides_config_paths(tmp_path: Path) -> None:
    backup, snapshot, report, cfg_path = _init_paths(tmp_path)
    other_backup = tmp_path / "other" / "backup.db"
    cfg_path.write_text(
        '[sources.trilium]\nbackup_db_path = "' + other_backup.as_posix() + '"\n',
        encoding="utf-8",
    )
    proc = _run_cli(
        "--config",
        str(cfg_path),
        "--backup-db",
        str(backup),
        "--snapshot-db",
        str(snapshot),
        "--report",
        str(report),
    )
    assert proc.returncode == 0, proc.stderr
    assert report.is_file()
    assert not other_backup.exists()


def test_cli_missing_backup_fails(tmp_path: Path) -> None:
    cfg_path = tmp_path / "empty.toml"
    cfg_path.write_text("[sources.trilium]\n", encoding="utf-8")
    proc = _run_cli("--config", str(cfg_path), "--snapshot-db", str(tmp_path / "s.db"))
    assert proc.returncode != 0
    assert "backup_db_path" in proc.stderr


@pytest.mark.parametrize(
    "case", ["source_snapshot", "source_report", "same", "escape", "other", "hardlink"]
)
def test_reject_before_copy(tmp_path: Path, case: str) -> None:
    backup, snapshot, report, _ = _init_paths(tmp_path)
    snapshot.parent.mkdir(parents=True)
    backup = backup.rename(snapshot.parent / backup.name)
    snapshot.write_bytes(b"old")
    before = backup.read_bytes()
    if case == "source_snapshot":
        snapshot = backup
    elif case == "source_report":
        report = backup
    elif case == "same":
        report = snapshot
    elif case == "escape":
        report = snapshot.parent / ".." / "bad.md"
    elif case == "other":
        snapshot = tmp_path / "other/data/snapshots/bad.db"
    else:
        report.hardlink_to(backup)
    proc = _run_cli(
        "--backup-db", str(backup), "--snapshot-db", str(snapshot), "--report", str(report)
    )
    assert proc.returncode != 0
    assert backup.read_bytes() == before
    assert (tmp_path / "data/snapshots/trilium_backup.db").read_bytes() == b"old"
    assert not (tmp_path / "other").exists()
    assert not (tmp_path / "data/bad.md").exists()


def test_linked_directory(tmp_path: Path) -> None:
    backup, snapshot, _, _ = _init_paths(tmp_path)
    try:
        (tmp_path / "data").symlink_to(backup.parent, target_is_directory=True)
    except OSError:
        pytest.skip("directory symlink unavailable")
    assert _run_cli("--backup-db", str(backup)).returncode != 0
    assert not snapshot.exists()


def test_clones_cycle_and_deleted_branch(tmp_path: Path) -> None:
    backup, _, report, _ = _init_paths(tmp_path)
    with closing(sqlite3.connect(backup)) as conn:
        conn.executescript("""
            ALTER TABLE branches ADD COLUMN isDeleted INTEGER DEFAULT 0;
            INSERT INTO branches VALUES ('clone', 'c1', 'essay1', 1, 0),
              ('dup', 'c1', 'essay1', 2, 0), ('dead', 'template1', 'essay1', 3, 1),
              ('cycle', 'root', 'c1', 4, 0);
        """)
    proc = _run_cli("--backup-db", str(backup))
    assert proc.returncode == 0, proc.stderr
    text = report.read_text(encoding="utf-8")
    assert "notes=6 active=5 roots=1" in proc.stdout
    assert "mermaid=1, text=4" in text
    assert text.count("`c1`") == 2
    assert text.count("`template1`") == text.count("`root`") == 1
    assert "`root` | type=text | children=2 | descendants=4" in text
    assert "`essay1` | type=mermaid | children=1" in text
