"""M3.4-A 人工审核：待审队列读取、整组裁决与真源持久化。

契约来源：docs/contracts/prompt_specs.md（P 4.3 裁决表）、
docs/contracts/vault_and_schema.md（V 第七节状态机）、docs/contracts/schema.sql（D）、
前卡 `core/temporal.py`、`core/wiki_store.py`、`core/ingest.py`。

边界纪律：
- 无默认批准，LLM 不参与裁决；只由本人通过 CLI 提交决定。
- 多对冲突必须一次核清整组；最多批准一个前驱，其余需明确并存。
- 未知生效日必须由本人核实，绝不用编译时间或今天代替。
- 事实与队列在同一 SQL 事务内更新；真源快照先写并可回滚。
"""

from __future__ import annotations

import argparse
import re
import sqlite3
import uuid
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from second_brain.core import ingest, wiki_store
from second_brain.core.temporal import (
    TemporalCycleError,
    assert_no_cycle,
    fact_from_row,
    normalize_date,
)
from second_brain.index import db, fts, graph
from second_brain.index import embedder as embedder_ops
from second_brain.models import (
    FactRecord,
    FactStatus,
    ReviewItem,
    ReviewStatus,
    Scope,
    Visibility,
)

REVIEW_ACTIONS = frozenset(
    {
        ReviewStatus.ACCEPTED_SUPERSEDE,
        ReviewStatus.REJECTED_KEEP_OLD,
        ReviewStatus.COEXIST,
        ReviewStatus.DISMISSED,
    }
)

_LINK_LINE_RE = re.compile(r"^- \[\[(.+?)\]\]$", re.MULTILINE)


class ReviewError(Exception):
    """裁决拒绝；只带稳定错误码，不携带正文或标题。"""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, slots=True)
class Decision:
    """单个审核项的人工决定与备注。"""

    status: ReviewStatus | str
    note: str = ""

    def resolve_status(self) -> ReviewStatus:
        try:
            resolved = ReviewStatus(str(self.status))
        except ValueError:
            raise ReviewError("invalid_decision") from None
        if resolved not in REVIEW_ACTIONS:
            raise ReviewError("invalid_decision")
        return resolved


@dataclass(frozen=True, slots=True)
class GroupResolution:
    """一次整组裁决的结果摘要。"""

    proposed_fact_id: str
    statuses: dict[str, str]
    accepted_predecessor: str | None
    facts: tuple[FactRecord, ...]
    reviews: tuple[ReviewItem, ...]


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _visibility(scope: Scope | Visibility | str) -> Visibility:
    if isinstance(scope, Visibility):
        return scope
    try:
        resolved = Scope(str(scope))
    except ValueError:
        raise ReviewError("invalid_scope") from None
    if resolved == Scope.ALL:
        raise ReviewError("scope_all_rejected")
    return Visibility(resolved.value)


def _load_fact(
    conn: sqlite3.Connection, fact_id: str, *, visibility: Visibility
) -> FactRecord | None:
    row = conn.execute(
        "SELECT * FROM facts WHERE fact_id = ? AND visibility = ?",
        (fact_id, visibility.value),
    ).fetchone()
    return fact_from_row(row) if row is not None else None


def _review_from_row(row: sqlite3.Row) -> ReviewItem:
    return ReviewItem.model_validate(dict(row))


def list_review_queue(
    conn: sqlite3.Connection, *, scope: Scope = Scope.PUBLIC
) -> list[ReviewItem]:
    """默认只列 `pending` 审核项；每个可见范围独立查询。"""
    visibility = _visibility(scope)
    rows = conn.execute(
        "SELECT * FROM review_queue WHERE visibility = ? AND status = ? ORDER BY review_id",
        (visibility.value, ReviewStatus.PENDING.value),
    ).fetchall()
    return [_review_from_row(row) for row in rows]


def _group_reviews(
    conn: sqlite3.Connection, proposed_fact_id: str, *, visibility: Visibility
) -> list[ReviewItem]:
    rows = conn.execute(
        "SELECT * FROM review_queue WHERE proposed_fact_id = ? AND visibility = ? "
        "ORDER BY review_id",
        (proposed_fact_id, visibility.value),
    ).fetchall()
    return [_review_from_row(row) for row in rows]


def _links_from_body(body: str) -> list[str]:
    """从既有生成页正文的「相关」小节取回已核实双链。"""
    sections = body.split("## 相关", 1)
    if len(sections) < 2:
        return []
    tail = sections[1].split("## 来源", 1)[0]
    return _LINK_LINE_RE.findall(tail)


def _raw_vault_path(conn: sqlite3.Connection, snapshot: wiki_store.WikiSnapshot) -> str:
    row = conn.execute(
        "SELECT vault_path FROM pages WHERE doc_id = ?", (snapshot.raw_doc_id,)
    ).fetchone()
    if row is not None:
        return str(row["vault_path"])
    return f"{snapshot.visibility.value}/raw/{snapshot.raw_doc_id}.md"


def _with_updates(
    conn: sqlite3.Connection,
    snapshot: wiki_store.WikiSnapshot,
    *,
    facts: Mapping[str, FactRecord],
    reviews: Mapping[str, ReviewItem],
) -> wiki_store.WikiSnapshot:
    """在保留原始身份数组的前提下更新事实与审核快照。"""
    entries = tuple(
        wiki_store.FactSnapshot(entry.identity, facts.get(entry.fact.fact_id, entry.fact))
        for entry in snapshot.facts
    )
    updated_reviews = tuple(
        reviews.get(item.review_id, item) for item in snapshot.reviews
    )
    body = wiki_store.render_wiki_body(
        raw_doc_id=snapshot.raw_doc_id,
        raw_vault_path=_raw_vault_path(conn, snapshot),
        summary=snapshot.summary,
        facts=[entry.fact for entry in entries],
        reviews=updated_reviews,
        links=_links_from_body(snapshot.body),
    )
    return wiki_store.WikiSnapshot(
        raw_doc_id=snapshot.raw_doc_id,
        wiki_doc_id=snapshot.wiki_doc_id,
        visibility=snapshot.visibility,
        vault_path=snapshot.vault_path,
        title=snapshot.title,
        fingerprint=snapshot.fingerprint,
        body=body,
        summary=snapshot.summary,
        entities=snapshot.entities,
        facts=entries,
        reviews=updated_reviews,
    )


def _group_targets(
    conn: sqlite3.Connection,
    group: Sequence[ReviewItem],
    *,
    visibility: Visibility,
) -> dict[str, FactRecord]:
    fact_ids = {
        fact_id
        for item in group
        for fact_id in (item.proposed_fact_id, item.existing_fact_id)
        if fact_id
    }
    facts: dict[str, FactRecord] = {}
    for fact_id in sorted(fact_ids):
        fact = _load_fact(conn, fact_id, visibility=visibility)
        if fact is None:
            raise ReviewError("cross_scope_reference")
        facts[fact_id] = fact
    return facts


def _validate_effective_date(
    *,
    new: FactRecord,
    old: FactRecord,
    effective_date: str | date | None,
) -> str:
    try:
        moment = normalize_date(effective_date, field="effective_date")
    except ValueError:
        raise ReviewError("invalid_date") from None
    if new.valid_from is None:
        if moment is None:
            raise ReviewError("unknown_effective_date")
    elif moment is not None and moment != new.valid_from:
        raise ReviewError("effective_date_mismatch")
    else:
        moment = new.valid_from

    assert moment is not None
    if old.valid_from is not None and moment <= old.valid_from:
        raise ReviewError("reversed_time")
    if old.valid_to is not None and moment >= old.valid_to:
        raise ReviewError("interval_separated")
    if new.valid_to is not None and moment >= new.valid_to:
        raise ReviewError("invalid_interval")
    return moment


def _normalize_decisions(
    decisions: Mapping[str, Decision | ReviewStatus | str],
) -> dict[str, Decision]:
    normalized: dict[str, Decision] = {}
    for review_id, raw in decisions.items():
        decision = raw if isinstance(raw, Decision) else Decision(raw)  # type: ignore[arg-type]
        decision.resolve_status()
        normalized[review_id] = decision
    return normalized


def _apply_group(
    conn: sqlite3.Connection,
    *,
    group: Sequence[ReviewItem],
    decisions: Mapping[str, Decision],
    facts: dict[str, FactRecord],
    visibility: Visibility,
    effective_date: str | date | None,
    now: str,
) -> tuple[dict[str, FactRecord], dict[str, ReviewItem], str | None]:
    statuses = {item.review_id: decisions[item.review_id].resolve_status() for item in group}
    verdicts = set(statuses.values())
    approved = [item for item in group if statuses[item.review_id] == ReviewStatus.ACCEPTED_SUPERSEDE]

    if len(approved) > 1:
        raise ReviewError("multiple_predecessors")
    if approved:
        if verdicts - {ReviewStatus.ACCEPTED_SUPERSEDE, ReviewStatus.COEXIST}:
            raise ReviewError("conflicting_combination")
    elif len(verdicts) > 1:
        raise ReviewError("conflicting_combination")

    proposed_ids = {item.proposed_fact_id for item in group}
    if len(proposed_ids) != 1 or None in proposed_ids:
        raise ReviewError("invalid_group")
    proposed_id = next(iter(proposed_ids))
    new_fact = facts.get(proposed_id)
    if new_fact is None:
        raise ReviewError("cross_scope_reference")

    updates: dict[str, FactRecord] = {}
    resolved_reviews: dict[str, ReviewItem] = {}
    predecessor: str | None = None

    if approved:
        review = approved[0]
        predecessor = review.existing_fact_id
        old_fact = facts.get(predecessor or "")
        if old_fact is None:
            raise ReviewError("cross_scope_reference")
        if old_fact.status != FactStatus.CURRENT:
            raise ReviewError("predecessor_not_current")
        moment = _validate_effective_date(
            new=new_fact, old=old_fact, effective_date=effective_date
        )
        try:
            assert_no_cycle(
                conn,
                proposed_fact_id=new_fact.fact_id,
                existing_fact_id=old_fact.fact_id,
                visibility=visibility,
            )
        except TemporalCycleError:
            raise ReviewError("cycle_detected") from None
        new_fact = new_fact.model_copy(
            update={
                "status": FactStatus.CURRENT,
                "supersedes_id": old_fact.fact_id,
                "valid_from": moment,
                "updated_at": now,
            }
        )
        old_fact = old_fact.model_copy(
            update={
                "status": FactStatus.SUPERSEDED,
                "valid_to": moment,
                "updated_at": now,
            }
        )
        updates[new_fact.fact_id] = new_fact
        updates[old_fact.fact_id] = old_fact
    elif verdicts == {ReviewStatus.COEXIST}:
        new_fact = new_fact.model_copy(
            update={
                "status": FactStatus.CURRENT,
                "supersedes_id": None,
                "updated_at": now,
            }
        )
        updates[new_fact.fact_id] = new_fact
    elif verdicts == {ReviewStatus.REJECTED_KEEP_OLD}:
        new_fact = new_fact.model_copy(
            update={
                "status": FactStatus.RETRACTED,
                "supersedes_id": None,
                "updated_at": now,
            }
        )
        updates[new_fact.fact_id] = new_fact
    # dismissed：只关闭审核，事实状态保持不变。

    for item in group:
        decision = decisions[item.review_id]
        resolved_reviews[item.review_id] = item.model_copy(
            update={
                "status": statuses[item.review_id],
                "resolution_note": decision.note,
                "resolved_at": now,
            }
        )
    return updates, resolved_reviews, predecessor


def _owned_snapshots(
    conn: sqlite3.Connection,
    *,
    vault_root: Path,
    visibility: Visibility,
    fact_ids: Iterable[str],
) -> dict[str, wiki_store.WikiSnapshot]:
    """按事实归属找到对应生成页快照；同页只读一次。"""
    doc_ids: set[str] = set()
    for fact_id in fact_ids:
        row = conn.execute(
            "SELECT source_doc_id FROM facts WHERE fact_id = ? AND visibility = ?",
            (fact_id, visibility.value),
        ).fetchone()
        if row is None:
            raise ReviewError("cross_scope_reference")
        doc_ids.add(str(row["source_doc_id"]))
    snapshots: dict[str, wiki_store.WikiSnapshot] = {}
    for doc_id in sorted(doc_ids):
        snapshot = wiki_store.load_snapshot_for_raw(
            doc_id, vault_root=vault_root, scope=visibility
        )
        if snapshot is None:
            raise ReviewError("snapshot_missing")
        snapshots[doc_id] = snapshot
    return snapshots


def _resync_documents(
    conn: sqlite3.Connection,
    *,
    vault_root: Path,
    visibility: Visibility,
    doc_ids: Iterable[str],
    embedder: Any | None,
) -> None:
    targets = graph.build_target_index_from_db(conn, visibility=visibility)
    for doc_id in sorted(set(doc_ids)):
        row = conn.execute("SELECT vault_path FROM pages WHERE doc_id = ?", (doc_id,)).fetchone()
        if row is None:
            continue
        path = vault_root / str(row["vault_path"])
        if not path.is_file():
            continue
        doc = db.load_vault_document(path, vault_root=vault_root)
        if embedder is not None:
            embedder_ops.sync_document(conn, doc, embedder)
        else:
            fts.sync_document(conn, doc)
        graph.sync_document(conn, doc, targets=targets)


def resolve_group(
    conn: sqlite3.Connection,
    proposed_fact_id: str,
    *,
    decisions: Mapping[str, Decision | ReviewStatus | str],
    vault_root: Path | str,
    scope: Scope = Scope.PUBLIC,
    effective_date: str | date | None = None,
    embedder: Any | None = None,
) -> GroupResolution:
    """核清整组配对并落库；任何校验失败都不改变数据库与快照。"""
    visibility = _visibility(scope)
    root = Path(vault_root)
    normalized = _normalize_decisions(decisions)
    if not normalized:
        raise ReviewError("incomplete_group")

    group = _group_reviews(conn, proposed_fact_id, visibility=visibility)
    if not group:
        raise ReviewError("unknown_review")
    pending = [item for item in group if item.status == ReviewStatus.PENDING]
    if len(pending) != len(group):
        raise ReviewError("already_resolved")
    group_ids = {item.review_id for item in group}
    if set(normalized) - group_ids:
        raise ReviewError("unknown_review")
    if group_ids - set(normalized):
        raise ReviewError("incomplete_group")
    for item in group:
        if item.proposed_fact_id != proposed_fact_id:
            raise ReviewError("invalid_group")
        if not item.existing_fact_id:
            raise ReviewError("invalid_group")

    facts = _group_targets(conn, group, visibility=visibility)
    now = _now()
    updates, resolved_reviews, predecessor = _apply_group(
        conn,
        group=group,
        decisions=normalized,
        facts=dict(facts),
        visibility=visibility,
        effective_date=effective_date,
        now=now,
    )

    # 先更新真源快照（多页写入自带校验与回滚），再在一个 SQL 事务里写事实与队列。
    owners = _owned_snapshots(
        conn,
        vault_root=root,
        visibility=visibility,
        fact_ids=set(facts) | set(updates),
    )
    previous: list[wiki_store.WikiSnapshot] = []
    updated_snapshots: list[wiki_store.WikiSnapshot] = []
    for doc_id, snapshot in owners.items():
        local_facts = {key: value for key, value in updates.items() if value.source_doc_id == doc_id}
        local_reviews = {
            key: value
            for key, value in resolved_reviews.items()
            if key in {item.review_id for item in snapshot.reviews}
        }
        updated = _with_updates(
            conn, snapshot, facts=local_facts, reviews=local_reviews
        )
        previous.append(snapshot)
        updated_snapshots.append(updated)

    wiki_store.write_snapshots(updated_snapshots, vault_root=root)

    try:
        with conn:
            for fact in updates.values():
                conn.execute(
                    "UPDATE facts SET status = ?, supersedes_id = ?, valid_from = ?, "
                    "valid_to = ?, updated_at = ? WHERE fact_id = ?",
                    (
                        fact.status.value,
                        fact.supersedes_id,
                        fact.valid_from,
                        fact.valid_to,
                        fact.updated_at,
                        fact.fact_id,
                    ),
                )
            for item in resolved_reviews.values():
                conn.execute(
                    "UPDATE review_queue SET status = ?, resolution_note = ?, resolved_at = ? "
                    "WHERE review_id = ?",
                    (item.status.value, item.resolution_note, item.resolved_at, item.review_id),
                )
    except Exception as exc:  # noqa: BLE001 - 数据库失败要尽力还原真源
        rollback_error: Exception | None = None
        try:
            wiki_store.write_snapshots(previous, vault_root=root)
        except Exception as restore_exc:  # noqa: BLE001
            rollback_error = restore_exc
        if rollback_error is not None:
            raise ReviewError("persist_failed_unrolled") from exc
        raise ReviewError("persist_failed") from exc

    _resync_documents(
        conn,
        vault_root=root,
        visibility=visibility,
        doc_ids=[snapshot.wiki_doc_id for snapshot in updated_snapshots],
        embedder=embedder,
    )
    ingest.refresh_index(root, visibility)

    statuses = {item.review_id: item.status.value for item in resolved_reviews.values()}
    log_doc_id = facts[proposed_fact_id].source_doc_id
    ingest.append_log(
        root,
        visibility,
        f"- `{datetime.now(ingest.LOCAL_TZ).isoformat(timespec='seconds')}` | `review` | `ok` | "
        f"`doc_id={log_doc_id}` | `facts={len(updates)}` | `reviews={len(resolved_reviews)}` | "
        f"`status={','.join(sorted(set(statuses.values())))}` | "
        f"`detail=proposed={proposed_fact_id}`",
    )
    with conn:
        conn.execute(
            "INSERT INTO ingest_log (run_id, doc_id, visibility, action, source_hash, model, "
            "prompt_tokens, completion_tokens, latency_ms, status, detail, created_at) "
            "VALUES (?, ?, ?, 'review', NULL, '', 0, 0, 0, 'ok', ?, ?)",
            (
                f"run_{uuid.uuid4().hex}",
                log_doc_id,
                visibility.value,
                f"decisions={len(resolved_reviews)}",
                now,
            ),
        )

    return GroupResolution(
        proposed_fact_id=proposed_fact_id,
        statuses=statuses,
        accepted_predecessor=predecessor,
        facts=tuple(sorted(updates.values(), key=lambda item: item.fact_id)),
        reviews=tuple(
            sorted(resolved_reviews.values(), key=lambda item: item.review_id)
        ),
    )


# ---------------------------------------------------------------------------
# 命令行
# ---------------------------------------------------------------------------


def _parse_decisions(items: Sequence[str]) -> dict[str, Decision]:
    parsed: dict[str, Decision] = {}
    for raw in items:
        text = raw.strip()
        if "=" not in text:
            raise ReviewError("invalid_decision")
        review_id, _, rest = text.partition("=")
        review_id = review_id.strip()
        if not review_id:
            raise ReviewError("invalid_decision")
        if review_id in parsed:
            raise ReviewError("duplicate_decision")
        status_text, _, note = rest.partition(":")
        parsed[review_id] = Decision(status_text.strip(), note.strip())
    return parsed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m second_brain.core.review",
        description="Second Brain M3 人工审核：列出待审冲突与整组裁决",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    list_parser = sub.add_parser("list", help="列出待审冲突项")
    list_parser.add_argument("--scope", choices=("public", "private"), default="public")

    resolve_parser = sub.add_parser("resolve", help="整组裁决一个待审新事实")
    resolve_parser.add_argument("--proposed-fact-id", required=True)
    resolve_parser.add_argument(
        "--decision",
        action="append",
        default=[],
        metavar="REVIEW_ID=STATUS[:NOTE]",
        help="每个配对一条决定，可重复",
    )
    resolve_parser.add_argument("--effective-date", default=None, help="本人核实的生效日")
    resolve_parser.add_argument("--scope", choices=("public", "private"), default="public")
    return parser


def _open_connection(args: argparse.Namespace) -> tuple[sqlite3.Connection, Path, Any | None]:
    config = ingest.load_runtime_config()
    vault_root, db_path = ingest._config_paths(config)
    if args.command == "list":
        conn = db.init_db(db_path)
        return conn, vault_root, None
    embedder = ingest._build_embedder(config)
    conn = db.init_db(db_path, dimension=embedder.dimension)
    return conn, vault_root, embedder


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        visibility = _visibility(args.scope)
    except ReviewError as exc:
        print(f"FAIL: {exc.code}")
        return 2
    try:
        conn, vault_root, embedder = _open_connection(args)
    except Exception as exc:  # noqa: BLE001 - 缺配置立即停
        print(f"FAIL: {type(exc).__name__}")
        return 1

    try:
        if args.command == "list":
            items = list_review_queue(conn, scope=Scope(visibility.value))
            print(f"scope={visibility.value} pending={len(items)}")
            for item in items:
                print(
                    f"{item.review_id} proposed={item.proposed_fact_id} "
                    f"existing={item.existing_fact_id} type={item.conflict_type.value}"
                )
            return 0

        decisions = _parse_decisions(args.decision)
        result = resolve_group(
            conn,
            args.proposed_fact_id,
            decisions=decisions,
            vault_root=vault_root,
            scope=Scope(visibility.value),
            effective_date=args.effective_date,
            embedder=embedder,
        )
        print(
            f"proposed={result.proposed_fact_id} reviews={len(result.reviews)} "
            f"accepted_predecessor={result.accepted_predecessor or '-'}"
        )
        return 0
    except ReviewError as exc:
        print(f"FAIL: {exc.code}")
        return 1
    except Exception as exc:  # noqa: BLE001 - 稳定错误码，不回显正文
        print(f"FAIL: {type(exc).__name__}")
        return 1
    finally:
        conn.close()


if __name__ == "__main__":  # pragma: no cover - 命令行入口
    raise SystemExit(main())
