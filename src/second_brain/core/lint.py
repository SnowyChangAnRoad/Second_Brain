"""M3.4-B 零 LLM 体检：死链、孤儿页、索引漂移与同主题时序冲突。

契约来源：docs/contracts/vault_and_schema.md（V 第一、二、八节）、
docs/contracts/prompt_specs.md（P 4.2 冲突表）、docs/contracts/schema.sql（D）、
前卡 `index/graph.py`、`core/conflicts.py`、`core/ingest.py`。

边界纪律：
- 只读。禁止调用 LLM、初始化真实向量模型、自动改文件或数据库。
- 局部 `--path` 检查只覆盖指定来源与其生成页，不对未覆盖部分宣称通过。
- 问题描述只含 ID、相对路径与原因码，不回显正文。
"""

from __future__ import annotations

import argparse
import re
import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from second_brain.core import conflicts, ingest, wiki_store
from second_brain.core.temporal import fact_from_row
from second_brain.index import db, graph
from second_brain.models import (
    FactStatus,
    LintIssue,
    LintReport,
    LintRule,
    LintSeverity,
    Scope,
    Visibility,
    compute_source_hash,
)

CHECKED_LINK_TYPES = ("wikilink", "markdown", "supersedes")
_INDEX_LINE_RE = re.compile(
    r"^- \[(?P<title>.+?)\]\((?P<link>[^)]+)\) · `(?P<doc_id>[^`]+)` · "
    r"(?P<updated>\S+) · (?P<status>[a-z_]+)"
)


class LintRunError(Exception):
    """体检无法开始的运行错误（库或配置缺失），与扫描发现的问题区分。"""


@dataclass(frozen=True, slots=True)
class FileEntry:
    doc_id: str
    layer: str
    source_type: str
    vault_path: str
    index_link: str
    file_hash: str
    source_hash: str
    title: str
    updated_at: str
    status: str
    visibility: str


def _visibility(scope: Scope | Visibility | str) -> Visibility:
    if isinstance(scope, Visibility):
        return scope
    try:
        resolved = Scope(str(scope))
    except ValueError:
        raise LintRunError("invalid_scope") from None
    if resolved == Scope.ALL:
        raise LintRunError("scope_all_rejected")
    return Visibility(resolved.value)


def _issue(
    rule: LintRule,
    *,
    message: str,
    severity: LintSeverity,
    doc_id: str | None = None,
    vault_path: str | None = None,
    detail: dict | None = None,
) -> LintIssue:
    return LintIssue(
        rule=rule,
        severity=severity,
        doc_id=doc_id,
        vault_path=vault_path,
        message=message,
        detail=detail or {},
    )


# ---------------------------------------------------------------------------
# 文件与页面镜像
# ---------------------------------------------------------------------------


def _scan_files(
    vault_root: Path,
    visibility: Visibility,
    *,
    selected: set[str] | None,
    issues: list[LintIssue],
) -> dict[str, FileEntry]:
    base = vault_root / visibility.value
    files: dict[str, FileEntry] = {}
    for layer in ("raw", "wiki"):
        directory = base / layer
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("**/*.md"), key=lambda item: item.as_posix()):
            rel = path.relative_to(base).as_posix()
            vault_rel = f"{visibility.value}/{rel}"
            try:
                doc = db.load_vault_document(path, vault_root=vault_root)
            except ValueError:
                issues.append(
                    _issue(
                        LintRule.INDEX_DRIFT,
                        message="文件无法解析为合法 Vault 文档",
                        severity=LintSeverity.ERROR,
                        vault_path=vault_rel,
                        detail={"reason": "unparsable_file"},
                    )
                )
                continue
            fm = doc.frontmatter
            if selected is not None and fm.id not in selected:
                continue
            entry = FileEntry(
                doc_id=fm.id,
                layer=fm.layer.value,
                source_type=fm.source_type.value,
                vault_path=vault_rel,
                index_link=rel,
                file_hash=doc.file_hash,
                source_hash=fm.source_hash,
                title=fm.title,
                updated_at=fm.updated_at,
                status=fm.status.value,
                visibility=fm.visibility.value,
            )
            files[fm.id] = entry
            if compute_source_hash(doc.body) != fm.source_hash:
                issues.append(
                    _issue(
                        LintRule.INDEX_DRIFT,
                        message="正文与 frontmatter 声明的 source_hash 不一致",
                        severity=LintSeverity.ERROR,
                        doc_id=fm.id,
                        vault_path=vault_rel,
                        detail={"reason": "source_hash_mismatch"},
                    )
                )
    return files


def _page_rows(
    conn: sqlite3.Connection, visibility: Visibility, *, selected: set[str] | None
) -> dict[str, sqlite3.Row]:
    rows = conn.execute(
        "SELECT * FROM pages WHERE visibility = ? ORDER BY doc_id", (visibility.value,)
    ).fetchall()
    result: dict[str, sqlite3.Row] = {}
    for row in rows:
        if selected is not None and row["doc_id"] not in selected:
            continue
        result[str(row["doc_id"])] = row
    return result


def _parse_index(text: str) -> dict[str, dict[str, str]]:
    entries: dict[str, dict[str, str]] = {}
    for line in text.splitlines():
        match = _INDEX_LINE_RE.match(line.strip())
        if match:
            entries[match.group("doc_id")] = {
                "title": match.group("title"),
                "link": match.group("link"),
                "updated_at": match.group("updated"),
                "status": match.group("status"),
            }
    return entries


# ---------------------------------------------------------------------------
# 四条规则
# ---------------------------------------------------------------------------


def _check_dead_links(
    conn: sqlite3.Connection,
    *,
    visibility: Visibility,
    selected: set[str] | None,
) -> list[LintIssue]:
    index = graph.build_target_index_from_db(conn, visibility=visibility)
    placeholders = ",".join("?" for _ in CHECKED_LINK_TYPES)
    rows = conn.execute(
        "SELECT l.link_id, l.src_doc_id, l.dst_doc_id, l.raw_target, l.link_type, "
        "l.is_resolved, p.visibility AS src_visibility, p.vault_path AS src_path "
        "FROM links l JOIN pages p ON p.doc_id = l.src_doc_id "
        f"WHERE l.visibility = ? AND l.link_type IN ({placeholders}) ORDER BY l.link_id",
        (visibility.value, *CHECKED_LINK_TYPES),
    ).fetchall()

    issues: list[LintIssue] = []
    for row in rows:
        if selected is not None and row["src_doc_id"] not in selected:
            continue
        if row["src_visibility"] != visibility.value:
            continue
        raw_target = row["raw_target"]
        resolved = index.resolve(raw_target, visibility.value)
        ambiguous = index.is_ambiguous(raw_target, visibility.value)
        dst = row["dst_doc_id"]
        reason: str | None = None
        if ambiguous:
            reason = "ambiguous_target"
        elif row["link_type"] == "supersedes":
            page = conn.execute(
                "SELECT visibility FROM pages WHERE doc_id = ?", (raw_target,)
            ).fetchone()
            if page is None:
                reason = "unresolved_target"
            elif page["visibility"] != visibility.value:
                reason = "out_of_scope_target"
            elif dst != raw_target or not row["is_resolved"]:
                reason = "stale_target"
        elif dst is None:
            reason = "unresolved_target" if resolved is None else "stale_unresolved"
        elif resolved is None:
            reason = "missing_target"
        elif resolved != dst:
            reason = "stale_target"
        else:
            target = conn.execute(
                "SELECT visibility, vault_path FROM pages WHERE doc_id = ?", (dst,)
            ).fetchone()
            if target is None:
                reason = "missing_target"
            elif target["visibility"] != visibility.value:
                reason = "out_of_scope_target"
        if reason is None:
            continue
        issues.append(
            _issue(
                LintRule.DEAD_LINK,
                message=f"双链目标无法唯一解析（{reason}）",
                severity=LintSeverity.ERROR,
                doc_id=str(row["src_doc_id"]),
                vault_path=str(row["src_path"]),
                detail={
                    "reason": reason,
                    "link_type": row["link_type"],
                    "raw_target": raw_target,
                },
            )
        )
    return issues


def _check_orphans(
    conn: sqlite3.Connection,
    *,
    visibility: Visibility,
    selected: set[str] | None,
) -> list[LintIssue]:
    wiki_rows = conn.execute(
        "SELECT doc_id, vault_path FROM pages WHERE visibility = ? AND layer = 'wiki' "
        "ORDER BY doc_id",
        (visibility.value,),
    ).fetchall()
    link_rows = conn.execute(
        "SELECT l.src_doc_id, l.dst_doc_id FROM links l "
        "JOIN pages s ON s.doc_id = l.src_doc_id "
        "JOIN pages d ON d.doc_id = l.dst_doc_id "
        "WHERE l.visibility = ? AND l.link_type = 'wikilink' AND l.is_resolved = 1 "
        "AND l.dst_doc_id IS NOT NULL AND l.src_doc_id != l.dst_doc_id "
        "AND s.visibility = ? AND d.visibility = ?",
        (visibility.value, visibility.value, visibility.value),
    ).fetchall()
    linked: set[str] = set()
    for row in link_rows:
        linked.add(str(row["src_doc_id"]))
        linked.add(str(row["dst_doc_id"]))

    issues: list[LintIssue] = []
    for row in wiki_rows:
        doc_id = str(row["doc_id"])
        if selected is not None and doc_id not in selected:
            continue
        if doc_id in linked:
            continue
        issues.append(
            _issue(
                LintRule.ORPHAN_PAGE,
                message="生成页没有任何有效同域关联链接",
                severity=LintSeverity.WARNING,
                doc_id=doc_id,
                vault_path=str(row["vault_path"]),
                detail={"reason": "no_valid_link"},
            )
        )
    return issues


def _check_index_drift(
    conn: sqlite3.Connection,
    *,
    vault_root: Path,
    visibility: Visibility,
    selected: set[str] | None,
    issues: list[LintIssue],
) -> None:
    files = _scan_files(vault_root, visibility, selected=selected, issues=issues)
    pages = _page_rows(conn, visibility, selected=selected)

    for doc_id, entry in files.items():
        page = pages.get(doc_id)
        if page is None:
            issues.append(
                _issue(
                    LintRule.INDEX_DRIFT,
                    message="文件存在但缺少 pages 记录",
                    severity=LintSeverity.ERROR,
                    doc_id=doc_id,
                    vault_path=entry.vault_path,
                    detail={"reason": "missing_page"},
                )
            )
            continue
        mismatches: list[str] = []
        if page["vault_path"] != entry.vault_path:
            mismatches.append("vault_path")
        if page["file_hash"] != entry.file_hash:
            mismatches.append("file_hash")
        if page["source_hash"] != entry.source_hash:
            mismatches.append("source_hash")
        if page["layer"] != entry.layer:
            mismatches.append("layer")
        if page["source_type"] != entry.source_type:
            mismatches.append("source_type")
        if page["title"] != entry.title:
            mismatches.append("title")
        if page["status"] != entry.status:
            mismatches.append("status")
        if page["updated_at"] != entry.updated_at:
            mismatches.append("updated_at")
        if page["visibility"] != entry.visibility:
            mismatches.append("visibility")
        if mismatches:
            issues.append(
                _issue(
                    LintRule.INDEX_DRIFT,
                    message="文件与 pages 元数据不一致",
                    severity=LintSeverity.ERROR,
                    doc_id=doc_id,
                    vault_path=entry.vault_path,
                    detail={"reason": "metadata_mismatch", "fields": mismatches},
                )
            )

    for doc_id, page in pages.items():
        if doc_id in files:
            continue
        issues.append(
            _issue(
                LintRule.INDEX_DRIFT,
                message="pages 记录没有对应文件",
                severity=LintSeverity.ERROR,
                doc_id=doc_id,
                vault_path=str(page["vault_path"]),
                detail={"reason": "missing_file"},
            )
        )

    index_path = vault_root / visibility.value / ingest.INDEX_NAME
    if not index_path.is_file():
        issues.append(
            _issue(
                LintRule.INDEX_DRIFT,
                message="目录索引文件缺失",
                severity=LintSeverity.ERROR,
                vault_path=f"{visibility.value}/{ingest.INDEX_NAME}",
                detail={"reason": "missing_index"},
            )
        )
        return
    entries = _parse_index(index_path.read_text(encoding="utf-8"))
    for doc_id, entry in files.items():
        index_entry = entries.get(doc_id)
        if index_entry is None:
            issues.append(
                _issue(
                    LintRule.INDEX_DRIFT,
                    message="目录索引缺少页面条目",
                    severity=LintSeverity.ERROR,
                    doc_id=doc_id,
                    vault_path=entry.vault_path,
                    detail={"reason": "missing_index_entry"},
                )
            )
            continue
        drift_fields: list[str] = []
        if index_entry["link"] != entry.index_link:
            drift_fields.append("link")
        if index_entry["updated_at"] != entry.updated_at:
            drift_fields.append("updated_at")
        if index_entry["status"] != entry.status:
            drift_fields.append("status")
        if index_entry["title"] != entry.title:
            drift_fields.append("title")
        if drift_fields:
            issues.append(
                _issue(
                    LintRule.INDEX_DRIFT,
                    message="目录索引条目与文件不一致",
                    severity=LintSeverity.ERROR,
                    doc_id=doc_id,
                    vault_path=entry.vault_path,
                    detail={"reason": "index_entry_mismatch", "fields": drift_fields},
                )
            )
    for doc_id in entries:
        if selected is not None:
            break
        if doc_id not in files:
            issues.append(
                _issue(
                    LintRule.INDEX_DRIFT,
                    message="目录索引存在无对应文件的陈旧条目",
                    severity=LintSeverity.ERROR,
                    doc_id=doc_id,
                    vault_path=entries[doc_id]["link"],
                    detail={"reason": "stale_index_entry"},
                )
            )


def _decided_coexist(
    conn: sqlite3.Connection, first: str, second: str, *, visibility: Visibility
) -> bool:
    row = conn.execute(
        "SELECT 1 FROM review_queue WHERE visibility = ? AND status = 'coexist' AND "
        "((proposed_fact_id = ? AND existing_fact_id = ?) OR "
        "(proposed_fact_id = ? AND existing_fact_id = ?)) LIMIT 1",
        (visibility.value, first, second, second, first),
    ).fetchone()
    return row is not None


def _check_temporal(
    conn: sqlite3.Connection,
    *,
    visibility: Visibility,
    selected_sources: set[str] | None,
) -> list[LintIssue]:
    rows = conn.execute(
        "SELECT * FROM facts WHERE visibility = ? AND status = ? ORDER BY fact_id",
        (visibility.value, FactStatus.CURRENT.value),
    ).fetchall()
    facts = [fact_from_row(row) for row in rows]
    issues: list[LintIssue] = []
    seen: set[tuple[str, str]] = set()
    for position, left in enumerate(facts):
        for right in facts[position + 1 :]:
            if conflicts.normalize_compare_text(left.topic) != conflicts.normalize_compare_text(
                right.topic
            ):
                continue
            pair = tuple(sorted((left.fact_id, right.fact_id)))
            if pair in seen:
                continue
            seen.add(pair)
            if selected_sources is not None and not (
                {left.source_doc_id, right.source_doc_id} & selected_sources
            ):
                continue
            if left.supersedes_id == right.fact_id or right.supersedes_id == left.fact_id:
                continue
            if _decided_coexist(conn, left.fact_id, right.fact_id, visibility=visibility):
                continue
            conflict = conflicts.classify_pair(left, right)
            if conflict is None:
                conflict = conflicts.classify_pair(right, left)
            if conflict is None:
                continue
            issues.append(
                _issue(
                    LintRule.TEMPORAL_CONFLICT,
                    message="同主题两条未关联的 current 事实疑似冲突",
                    severity=LintSeverity.WARNING,
                    doc_id=left.source_doc_id,
                    detail={
                        "reason": conflict.value,
                        "topic": left.topic,
                        "fact_ids": [left.fact_id, right.fact_id],
                    },
                )
            )
    return issues


# ---------------------------------------------------------------------------
# 入口
# ---------------------------------------------------------------------------


def _selected_ids(
    vault_root: Path, visibility: Visibility, paths: Sequence[str | Path] | None
) -> tuple[set[str] | None, set[str] | None]:
    if not paths:
        return None, None
    selected: set[str] = set()
    sources: set[str] = set()
    for raw in paths:
        resolved, _ = ingest.resolve_raw_path(vault_root, visibility, raw)
        doc = db.load_vault_document(resolved, vault_root=vault_root)
        raw_id = doc.frontmatter.id
        selected.add(raw_id)
        selected.add(wiki_store.wiki_doc_id(raw_id, visibility))
        sources.add(raw_id)
    return selected, sources


def lint_vault(
    conn: sqlite3.Connection,
    *,
    vault_root: Path | str,
    scope: Scope = Scope.PUBLIC,
    paths: Sequence[str | Path] | None = None,
) -> LintReport:
    """只读体检；`paths` 限定时仅检查这些来源及其生成页。"""
    visibility = _visibility(scope)
    root = Path(vault_root)
    if not root.is_dir():
        raise LintRunError("vault_missing")
    selected, selected_sources = _selected_ids(root, visibility, paths)

    issues: list[LintIssue] = []
    issues.extend(_check_dead_links(conn, visibility=visibility, selected=selected))
    issues.extend(_check_orphans(conn, visibility=visibility, selected=selected))
    _check_index_drift(
        conn,
        vault_root=root,
        visibility=visibility,
        selected=selected,
        issues=issues,
    )
    issues.extend(
        _check_temporal(
            conn,
            visibility=visibility,
            selected_sources=selected_sources,
        )
    )

    checked_pages = len(
        _page_rows(conn, visibility, selected=selected)
    )
    issues.sort(
        key=lambda issue: (
            issue.rule.value,
            issue.doc_id or "",
            issue.vault_path or "",
            issue.message,
        )
    )
    return LintReport(scope=Scope(visibility.value), checked_pages=checked_pages, issues=issues)


# ---------------------------------------------------------------------------
# 命令行
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m second_brain.core.lint",
        description="Second Brain M3 零 LLM 体检：死链 / 孤儿页 / 索引漂移 / 时序冲突",
    )
    parser.add_argument("--scope", choices=("public", "private"), default="public")
    parser.add_argument(
        "--path",
        action="append",
        default=[],
        help="相对该 scope 的 raw 根路径，可重复；限定时只检查这些来源及其生成页",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = ingest.load_runtime_config()
    vault_root, db_path = ingest._config_paths(config)
    if not Path(db_path).is_file():
        print("FAIL: database_missing")
        return 2
    try:
        conn = db.connect(db_path)
    except Exception as exc:  # noqa: BLE001 - 运行失败与扫描发现问题分开
        print(f"FAIL: {type(exc).__name__}")
        return 2
    try:
        report = lint_vault(
            conn,
            vault_root=vault_root,
            scope=Scope(args.scope),
            paths=list(args.path) or None,
        )
    except LintRunError as exc:
        print(f"FAIL: {exc}")
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: {type(exc).__name__}")
        return 2
    finally:
        conn.close()

    errors = [issue for issue in report.issues if issue.severity == LintSeverity.ERROR]
    warnings = [issue for issue in report.issues if issue.severity == LintSeverity.WARNING]
    limited = f" limited_to={len(args.path)}" if args.path else ""
    print(
        f"scope={report.scope.value} checked_pages={report.checked_pages} "
        f"errors={len(errors)} warnings={len(warnings)} ok={report.ok}{limited}"
    )
    for rule in LintRule:
        rule_issues = [issue for issue in report.issues if issue.rule == rule]
        if rule_issues:
            print(f"{rule.value}={len(rule_issues)}")
    for issue in report.issues:
        print(
            f"{issue.rule.value} {issue.severity.value} doc_id={issue.doc_id or '-'} "
            f"path={issue.vault_path or '-'} reason={issue.detail.get('reason', '-')}"
        )
    return 0 if report.ok else 1


if __name__ == "__main__":  # pragma: no cover - 命令行入口
    raise SystemExit(main())
