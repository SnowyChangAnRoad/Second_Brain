"""M3.3-B 证据核验、事实身份与冲突判定纯函数。

契约来源：docs/contracts/prompt_specs.md（P 第 3、4 节与末尾案例）。

设计要点：
- 纯函数：不访问网络、文件系统或数据库，不调用 LLM。
- 证据必须在送入模型的同一正文中逐字命中，不模糊匹配、不推算日期。
- 事实身份只由固定顺序的九项决定，不含置信度、锚点、运行时间或裁决后的日期。
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from second_brain.core.temporal import intervals_overlap, normalize_date
from second_brain.models import ConflictType, FactRecord, FactStatus

MULTI_VALUE_PREDICATES = frozenset({"标签", "支持平台", "成员"})
# P 4.2：含这些限定词时不按“明确变更”处理。
_LIMITERS = ("拟", "计划", "可能", "未", "并非")
# P 4.2：对象或摘录出现否定/替换信号时不能走多值补充分支。
_NEGATION_SIGNALS = ("不再", "取消", "移除", "不支持", "替代", "并非")

_ISO_DATE_RE = re.compile(r"(?<!\d)(\d{4}-\d{2}-\d{2})(?!\d)")
_CN_DATE_RE = re.compile(r"(\d{4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日")
# 笔记里常见的点分/斜杠日期（如 `### 2026.8.21`、`2026/8/21`），年份限 19/20 开头避免误伤版本号。
_DOT_DATE_RE = re.compile(r"(?<!\d)((?:19|20)\d{2})[./](\d{1,2})[./](\d{1,2})(?!\d)")
_WHITESPACE_RE = re.compile(r"\s+")


class FactLike(Protocol):
    """抽取临时结构与 `FactRecord` 共有的只读字段。"""

    topic: str
    subject: str
    predicate: str
    object: str
    statement: str
    valid_from: str | None
    valid_to: str | None
    evidence_quote: str


@dataclass(frozen=True, slots=True)
class EvidenceResult:
    """证据核验结果：成功给出行锚点，失败给出稳定原因码。"""

    anchor: str | None = None
    reason: str | None = None

    @property
    def ok(self) -> bool:
        return self.anchor is not None


def normalize_compare_text(text: str) -> str:
    """只去首尾空白并合并连续空白；保留大小写、单位、版本和否定。"""
    return _WHITESPACE_RE.sub(" ", text.strip())


def _date_in_quote(iso_date: str, quote: str) -> bool:
    for match in _ISO_DATE_RE.finditer(quote):
        if match.group(1) == iso_date:
            return True
    year, month, day = iso_date.split("-")
    for match in _CN_DATE_RE.finditer(quote):
        if (match.group(1), int(match.group(2)), int(match.group(3))) == (
            year,
            int(month),
            int(day),
        ):
            return True
    for match in _DOT_DATE_RE.finditer(quote):
        if (match.group(1), int(match.group(2)), int(match.group(3))) == (
            year,
            int(month),
            int(day),
        ):
            return True
    return False


def verify_evidence(body: str, item: FactLike) -> EvidenceResult:
    """在正文中逐字定位摘录并核对非空日期，返回 `L起-L止` 或拒绝原因。

    重复命中取第一次；行号以正文首行为 1。日期只认完整 ISO 或完整中文年月日，
    不在摘录中就不通过，也不做推算。
    """
    if not isinstance(body, str):
        raise TypeError("body 必须是字符串")
    quote = item.evidence_quote
    if not isinstance(quote, str) or not quote:
        return EvidenceResult(reason="quote_empty")
    start = body.find(quote)
    if start < 0:
        return EvidenceResult(reason="quote_not_found")

    for value in (item.valid_from, item.valid_to):
        if value is None:
            continue
        iso = normalize_date(value, field="valid_from/valid_to")
        if not _date_in_quote(iso, quote):
            return EvidenceResult(reason="date_not_in_quote")

    end = start + len(quote) - 1
    start_line = body.count("\n", 0, start) + 1
    end_line = body.count("\n", 0, end) + 1
    return EvidenceResult(anchor=f"L{start_line}-L{end_line}")


def identity_payload(source_doc_id: str, item: FactLike) -> list[str | None]:
    """固定顺序的原始身份数组；日期用 ISO 或 null。"""
    if not isinstance(source_doc_id, str) or not source_doc_id.strip():
        raise ValueError("source_doc_id 必须是非空字符串")
    return [
        source_doc_id,
        item.topic,
        item.subject,
        item.predicate,
        item.object,
        item.statement,
        normalize_date(item.valid_from, field="valid_from"),
        normalize_date(item.valid_to, field="valid_to"),
        item.evidence_quote,
    ]


def _compact_digest(payload: list[str | None]) -> str:
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def identity_digest(identity: Sequence[str | None]) -> str:
    """对固定顺序身份数组计算完整摘要（快照校验复用同一口径）。"""
    return _compact_digest(list(identity))


def fact_identity(source_doc_id: str, item: FactLike) -> str:
    """返回完整 SHA-256 摘要（64 位小写十六进制）。"""
    return _compact_digest(identity_payload(source_doc_id, item))


def make_fact_id(source_doc_id: str, item: FactLike) -> str:
    """稳定事实 ID：`fact_` + 完整身份摘要。"""
    return f"fact_{fact_identity(source_doc_id, item)}"


def make_review_id(proposed_fact_id: str, existing_fact_id: str) -> str:
    """审核 ID：`review_` + 对 `[proposed, existing]` 计算的完整摘要。"""
    if not proposed_fact_id or not existing_fact_id:
        raise ValueError("审核 ID 需要新旧事实 ID")
    return f"review_{_compact_digest([proposed_fact_id, existing_fact_id])}"


def _explicit_change_pattern(old_value: str, new_value: str) -> re.Pattern[str]:
    pattern = (
        r"(?:从|由)\s*"
        + re.escape(old_value)
        + r"\s*(?:改为|调整为|切换为)\s*"
        + re.escape(new_value)
    )
    # 新值以 ASCII 数字或字母结尾时补尾部边界，避免 old=80/new=900 命中“改为9000”。
    if new_value[-1].isascii() and new_value[-1].isalnum():
        pattern += r"(?![0-9A-Za-z])"
    return re.compile(pattern)


def is_explicit_change(old: FactRecord, new: FactRecord) -> bool:
    """同句“从/由 + 完整旧值 + 改为/调整为/切换为 + 完整新值”，且时间不逆序。"""
    quote = new.evidence_quote
    if not quote or any(limiter in quote for limiter in _LIMITERS):
        return False
    old_value = normalize_compare_text(old.object)
    new_value = normalize_compare_text(new.object)
    if not old_value or not new_value:
        return False
    if not _explicit_change_pattern(old_value, new_value).search(quote):
        return False
    if old.valid_from is not None and new.valid_from is not None:
        # 双方起点已知时新起点必须严格晚于旧起点。
        return new.valid_from > old.valid_from
    return True


def is_multi_value_addition(old: FactRecord, new: FactRecord) -> bool:
    """首版可多值谓词的纯新增：无否定或替代信号才算补充信息。"""
    if normalize_compare_text(old.predicate) not in MULTI_VALUE_PREDICATES:
        return False
    text = f"{new.object}\n{new.evidence_quote}"
    return not any(signal in text for signal in _NEGATION_SIGNALS)


def classify_pair(old: FactRecord, new: FactRecord) -> ConflictType | None:
    """按 P 4.2 表格从上到下首个命中返回冲突类型；不调用 LLM。"""
    if old.visibility != new.visibility:
        return None
    if old.status != FactStatus.CURRENT:
        return None
    if normalize_compare_text(old.topic) != normalize_compare_text(new.topic):
        return None
    if normalize_compare_text(old.subject) != normalize_compare_text(new.subject):
        return None
    if normalize_compare_text(old.predicate) != normalize_compare_text(new.predicate):
        return None
    if normalize_compare_text(old.object) == normalize_compare_text(new.object):
        return None
    if not intervals_overlap(old, new):
        return None
    if is_explicit_change(old, new):
        return ConflictType.SUPERSEDES_CANDIDATE
    if is_multi_value_addition(old, new):
        return None
    return ConflictType.CONTRADICTION


__all__ = [
    "MULTI_VALUE_PREDICATES",
    "EvidenceResult",
    "FactLike",
    "classify_pair",
    "fact_identity",
    "identity_digest",
    "identity_payload",
    "is_explicit_change",
    "is_multi_value_addition",
    "make_fact_id",
    "make_review_id",
    "normalize_compare_text",
    "verify_evidence",
]
