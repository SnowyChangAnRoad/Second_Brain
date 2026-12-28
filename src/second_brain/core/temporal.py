"""M3.2-B 事实时序：有效态查询、正式替代链与环检测、区间重叠判定。

契约来源：docs/contracts/prompt_specs.md（P 第 4 节）、
docs/contracts/vault_and_schema.md（V 第七节）、docs/contracts/schema.sql（D 的 facts）。

设计要点：
- 只读。本模块不替用户改变任何事实状态，写入由 M3.4 的人工裁决完成。
- `current` 表示尚未被替代，不代表任意查询日期都有效；带日期查询按左闭右开
  `[valid_from, valid_to)` 过滤，未知边界视为无界，不凭空补日期。
- 待审指针只是候选，不参与正式替代链；跨范围引用与断链也不构成合法链。
"""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Mapping, Sequence
from datetime import date
from typing import Any

from second_brain.models import FactRecord, FactStatus, Scope, Visibility

# 正式替代链只由已裁决的 current / superseded 事实构成。
FORMAL_STATUSES = frozenset({FactStatus.CURRENT, FactStatus.SUPERSEDED})
_HISTORY_STATUSES = (FactStatus.CURRENT.value, FactStatus.SUPERSEDED.value)
_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


class TemporalError(Exception):
    """时序查询与环检测错误基类；消息只含 ID 与原因码。"""


class TemporalCycleError(TemporalError):
    """正式替代链中检测到环（含模拟新增边会成环）。"""


class TemporalScopeError(TemporalError):
    """范围参数非法（例如 all 不能用于需要单一可见性的写入判定）。"""


def normalize_date(value: str | date | None, *, field: str = "as_of") -> str | None:
    """把 `date` 或 `YYYY-MM-DD` 规范为 ISO 字符串；非法值直接拒绝。"""
    if value is None:
        return None
    if isinstance(value, date):
        return value.isoformat()
    text = str(value).strip()
    if not _DATE_RE.fullmatch(text):
        raise ValueError(f"{field} 必须是 YYYY-MM-DD 格式的真实日期")
    try:
        parsed = date.fromisoformat(text)
    except ValueError:
        raise ValueError(f"{field} 必须是 YYYY-MM-DD 格式的真实日期") from None
    return parsed.isoformat()


def _visibilities(scope: Scope | Visibility | str) -> tuple[str, ...]:
    """把 scope 展开为各自独立查询的 visibility 列表，绝不混查后再过滤。"""
    if isinstance(scope, Visibility):
        return (scope.value,)
    try:
        resolved = Scope(scope)
    except ValueError:
        raise TemporalScopeError("scope 只接受 public、private 或 all") from None
    if resolved == Scope.ALL:
        return (Visibility.PUBLIC.value, Visibility.PRIVATE.value)
    return (resolved.value,)


def _single_visibility(visibility: Visibility | str) -> str:
    if isinstance(visibility, Visibility):
        return visibility.value
    try:
        return Visibility(str(visibility)).value
    except ValueError:
        raise TemporalScopeError("visibility 只接受 public 或 private") from None


def fact_from_row(row: sqlite3.Row | Mapping[str, Any]) -> FactRecord:
    """把 `facts` 行映射为 `FactRecord`。"""
    return FactRecord(
        fact_id=row["fact_id"],
        topic=row["topic"],
        subject=row["subject"],
        predicate=row["predicate"],
        object=row["object"],
        statement=row["statement"],
        visibility=Visibility(row["visibility"]),
        source_doc_id=row["source_doc_id"],
        evidence_quote=row["evidence_quote"],
        evidence_anchor=row["evidence_anchor"],
        valid_from=row["valid_from"],
        valid_to=row["valid_to"],
        status=FactStatus(row["status"]),
        supersedes_id=row["supersedes_id"],
        confidence=float(row["confidence"]),
        extracted_by=row["extracted_by"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def load_fact(
    conn: sqlite3.Connection,
    fact_id: str,
    *,
    scope: Scope = Scope.PUBLIC,
) -> FactRecord | None:
    """按 ID 与范围读取单个事实；跨范围一律视为不存在。"""
    params: list[Any] = [fact_id]
    clause = ""
    if _visibilities(scope) != (Visibility.PUBLIC.value, Visibility.PRIVATE.value):
        clause = " AND visibility = ?"
        params.append(_visibilities(scope)[0])
    row = conn.execute(f"SELECT * FROM facts WHERE fact_id = ?{clause}", params).fetchone()
    return fact_from_row(row) if row is not None else None


def _bounds(value: Any) -> tuple[str | None, str | None]:
    """从二元组、映射或事实对象取出 `[valid_from, valid_to)` 边界。"""
    if isinstance(value, Mapping):
        return value.get("valid_from"), value.get("valid_to")
    if isinstance(value, (tuple, list)) and len(value) == 2:
        return value[0], value[1]
    return getattr(value, "valid_from", None), getattr(value, "valid_to", None)


def intervals_overlap(a: Any, b: Any) -> bool:
    """任一已知终点不晚于另一已知起点即确定分离，其余视为可能重叠。"""
    a_from, a_to = _bounds(a)
    b_from, b_to = _bounds(b)
    if a_to is not None and b_from is not None and a_to <= b_from:
        return False
    return not (b_to is not None and a_from is not None and b_to <= a_from)


def _in_range(fact: FactRecord, as_of: str) -> bool:
    """左闭右开 `[valid_from, valid_to)`；未知边界按无界处理。"""
    if fact.valid_from is not None and as_of < fact.valid_from:
        return False
    return not (fact.valid_to is not None and as_of >= fact.valid_to)


def resolve_topic(
    conn: sqlite3.Connection,
    topic: str,
    *,
    scope: Scope = Scope.PUBLIC,
    as_of: str | date | None = None,
) -> list[FactRecord]:
    """返回该主题的有效事实。

    默认（`as_of=None`）返回全部 `current`，按 `fact_id` 稳定排序，不取最新一条。
    显式日期时同时筛选 `current` 与正式 `superseded` 历史；待审、撤回、争议
    事实任何情况下都不返回。每个 visibility 独立查询，不跨范围混出。
    """
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("topic 必须是非空字符串")
    moment = normalize_date(as_of)

    facts: list[FactRecord] = []
    for visibility in _visibilities(scope):
        _assert_topic_chain_acyclic(conn, topic, visibility)
        if moment is None:
            rows = conn.execute(
                "SELECT * FROM facts WHERE topic = ? AND visibility = ? AND status = ? "
                "ORDER BY fact_id",
                (topic, visibility, FactStatus.CURRENT.value),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM facts WHERE topic = ? AND visibility = ? "
                "AND status IN (?, ?) ORDER BY fact_id",
                (topic, visibility, *_HISTORY_STATUSES),
            ).fetchall()
        selected = [fact_from_row(row) for row in rows]
        if moment is not None:
            selected = [fact for fact in selected if _in_range(fact, moment)]
        facts.extend(selected)

    return sorted(facts, key=lambda fact: fact.fact_id)


def formal_chain(
    conn: sqlite3.Connection,
    fact_id: str,
    *,
    visibility: Visibility | str,
    limit: int = 64,
) -> list[str]:
    """从 `fact_id` 沿正式前驱回溯，返回 `[自身, 前驱, ...]`（不含非法边）。

    断链、跨范围引用与待审指针都不延伸这条链。
    """
    scope = _single_visibility(visibility)
    chain = [fact_id]
    seen = {fact_id}
    current = fact_id
    for _ in range(limit):
        row = conn.execute(
            "SELECT supersedes_id, status, visibility FROM facts WHERE fact_id = ?", (current,)
        ).fetchone()
        if row is None or row["visibility"] != scope:
            break
        if FactStatus(row["status"]) not in FORMAL_STATUSES:
            break
        predecessor = row["supersedes_id"]
        if predecessor is None:
            break
        target = conn.execute(
            "SELECT visibility FROM facts WHERE fact_id = ?", (predecessor,)
        ).fetchone()
        if target is None or target["visibility"] != scope:
            break
        chain.append(predecessor)
        if predecessor in seen:
            return chain
        seen.add(predecessor)
        current = predecessor
    return chain


def assert_no_cycle(
    conn: sqlite3.Connection,
    *,
    proposed_fact_id: str,
    existing_fact_id: str,
    visibility: Visibility | str,
) -> None:
    """模拟新增「新 → 旧」正式边：自环、遇到新端或既有环一律报错。

    只读操作：不修改任何行，错误时调用方无需回滚。
    """
    scope = _single_visibility(visibility)
    if proposed_fact_id == existing_fact_id:
        raise TemporalCycleError(
            f"自环：fact_id={proposed_fact_id} 不能替代自身（visibility={scope}）"
        )

    seen: set[str] = set()
    current = existing_fact_id
    for _ in range(64):
        if current == proposed_fact_id:
            raise TemporalCycleError(
                "成环：fact_id="
                f"{proposed_fact_id} 的前驱链经过自身（existing={existing_fact_id}, "
                f"visibility={scope}）"
            )
        if current in seen:
            raise TemporalCycleError(
                f"既有环：fact_id={current} 的正式前驱链已闭合（visibility={scope}）"
            )
        seen.add(current)
        row = conn.execute(
            "SELECT supersedes_id, status, visibility FROM facts WHERE fact_id = ?", (current,)
        ).fetchone()
        if row is None:
            return
        if row["visibility"] != scope:
            # 断链与跨范围引用都不构成合法链，回溯到此为止。
            return
        if FactStatus(row["status"]) not in FORMAL_STATUSES:
            return
        predecessor = row["supersedes_id"]
        if predecessor is None:
            return
        current = predecessor
    raise TemporalCycleError(f"替代链超过长度上限，疑似成环（visibility={scope}）")


def _assert_topic_chain_acyclic(
    conn: sqlite3.Connection, topic: str, visibility: str
) -> None:
    """读取主题前校验正式链，避免只查 current 就漏掉纯环。"""
    rows = conn.execute(
        "SELECT fact_id, supersedes_id, status FROM facts "
        "WHERE topic = ? AND visibility = ? AND supersedes_id IS NOT NULL ORDER BY fact_id",
        (topic, visibility),
    ).fetchall()
    if not rows:
        return
    for row in rows:
        if FactStatus(row["status"]) not in FORMAL_STATUSES:
            continue
        chain = formal_chain(conn, row["fact_id"], visibility=visibility)
        if chain[-1] in chain[:-1]:
            raise TemporalCycleError(
                f"成环：topic={topic} 的正式替代链包含 {chain[-1]}（visibility={visibility}）"
            )


def latest_superseded(
    conn: sqlite3.Connection,
    topic: str,
    *,
    visibility: Visibility | str,
) -> Sequence[FactRecord]:
    """返回该主题在指定范围内的 `superseded` 历史，按 `fact_id` 排序。"""
    scope = _single_visibility(visibility)
    rows = conn.execute(
        "SELECT * FROM facts WHERE topic = ? AND visibility = ? AND status = ? ORDER BY fact_id",
        (topic, scope, FactStatus.SUPERSEDED.value),
    ).fetchall()
    return [fact_from_row(row) for row in rows]


__all__ = [
    "FORMAL_STATUSES",
    "TemporalCycleError",
    "TemporalError",
    "TemporalScopeError",
    "assert_no_cycle",
    "fact_from_row",
    "formal_chain",
    "intervals_overlap",
    "latest_superseded",
    "load_fact",
    "normalize_date",
    "resolve_topic",
]
