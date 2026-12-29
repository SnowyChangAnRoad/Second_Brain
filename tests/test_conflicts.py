"""M3.3-B 证据、身份与冲突判定离线单测（纯函数，无网络、无文件、无数据库）。"""

from __future__ import annotations

from dataclasses import replace

import pytest

from second_brain.core.conflicts import (
    EvidenceResult,
    classify_pair,
    fact_identity,
    identity_payload,
    is_explicit_change,
    make_fact_id,
    make_review_id,
    normalize_compare_text,
    verify_evidence,
)
from second_brain.llm.client import ExtractedFact
from second_brain.models import ConflictType, FactRecord, FactStatus, Visibility

BODY = "参见[[星桥|项目页]]。\n自2026-04-01起，星桥生产环境的默认端口由8080改为9000。"
QUOTE = "自2026-04-01起，星桥生产环境的默认端口由8080改为9000。"
TIMESTAMP = "2026-12-28T00:00:00+00:00"


def _item(**overrides) -> ExtractedFact:
    item = ExtractedFact(
        topic="星桥网络",
        subject="星桥生产环境",
        predicate="默认端口",
        object="9000",
        statement="星桥生产环境自2026-04-01起默认端口为9000。",
        valid_from="2026-04-01",
        valid_to=None,
        evidence_quote=QUOTE,
        confidence=0.99,
    )
    return replace(item, **overrides) if overrides else item


def _old(**overrides) -> FactRecord:
    record = FactRecord(
        fact_id="fact_old",
        topic="星桥网络",
        subject="星桥生产环境",
        predicate="默认端口",
        object="8080",
        statement="星桥生产环境默认端口为8080。",
        visibility=Visibility.PUBLIC,
        source_doc_id="ff_old",
        evidence_quote="星桥生产环境的默认端口为8080。",
        evidence_anchor="L1-L1",
        valid_from="2026-01-01",
        valid_to=None,
        status=FactStatus.CURRENT,
        supersedes_id=None,
        confidence=0.9,
        extracted_by="mock",
        created_at=TIMESTAMP,
        updated_at=TIMESTAMP,
    )
    return record.model_copy(update=overrides) if overrides else record


def _new(**overrides) -> FactRecord:
    record = _old(
        fact_id="fact_new",
        object="9000",
        statement="星桥生产环境自2026-04-01起默认端口为9000。",
        source_doc_id="ff_new",
        evidence_quote=QUOTE,
        evidence_anchor="L2-L2",
        valid_from="2026-04-01",
    )
    return record.model_copy(update=overrides) if overrides else record


# ---------------------------------------------------------------------------
# 证据核验
# ---------------------------------------------------------------------------


def test_contract_sample_anchor_is_l2_l2() -> None:
    result = verify_evidence(BODY, _item())
    assert result == EvidenceResult(anchor="L2-L2", reason=None)
    assert result.ok is True


def test_multiline_quote_spans_lines() -> None:
    body = "标题行\n第一句，\n第二句。\n"
    item = _item(
        evidence_quote="第一句，\n第二句。",
        valid_from=None,
    )
    assert verify_evidence(body, item).anchor == "L2-L3"


def test_duplicate_quote_uses_first_occurrence() -> None:
    body = "背景。\n重复摘录。\n中间。\n重复摘录。\n"
    item = _item(evidence_quote="重复摘录。", valid_from=None)
    assert verify_evidence(body, item).anchor == "L2-L2"


def test_quote_not_found_is_rejected() -> None:
    result = verify_evidence(BODY, _item(object="9001", evidence_quote=QUOTE.replace("9000", "9001")))
    assert result.ok is False
    assert result.reason == "quote_not_found"


def test_empty_quote_is_rejected() -> None:
    assert verify_evidence(BODY, _item(evidence_quote="")).reason == "quote_empty"


def test_date_must_appear_verbatim_in_quote() -> None:
    result = verify_evidence(BODY, _item(valid_from="2026-04-02"))
    assert result.ok is False
    assert result.reason == "date_not_in_quote"


def test_chinese_full_date_is_accepted() -> None:
    body = "说明行。\n自 2026 年 4 月 1 日起，星桥生产环境的默认端口由8080改为9000。"
    quote = "自 2026 年 4 月 1 日起，星桥生产环境的默认端口由8080改为9000。"
    result = verify_evidence(body, _item(evidence_quote=quote))
    assert result == EvidenceResult(anchor="L2-L2", reason=None)


def test_incomplete_chinese_date_is_rejected() -> None:
    body = "说明行。\n自 2026 年 4 月 1 日起，星桥生产环境的默认端口由8080改为9000。"
    quote = "自 2026 年 4 月 1 日起，星桥生产环境的默认端口由8080改为9000。"
    assert verify_evidence(body, _item(evidence_quote=quote, valid_from="2026-04-02")).reason == (
        "date_not_in_quote"
    )


def test_valid_to_is_checked_too() -> None:
    result = verify_evidence(BODY, _item(valid_to="2026-05-01"))
    assert result.reason == "date_not_in_quote"


def test_dotted_date_in_heading_is_accepted() -> None:
    body = "## 2026.8.21\n\n星桥生产环境的默认端口由8080改为9000。\n"
    quote = "## 2026.8.21\n\n星桥生产环境的默认端口由8080改为9000。"
    result = verify_evidence(body, _item(evidence_quote=quote, valid_from="2026-08-21"))
    assert result == EvidenceResult(anchor="L1-L3", reason=None)


def test_slash_date_is_accepted() -> None:
    body = "记录。\n2026/8/21 默认端口由8080改为9000。"
    quote = "2026/8/21 默认端口由8080改为9000。"
    result = verify_evidence(body, _item(evidence_quote=quote, valid_from="2026-08-21"))
    assert result == EvidenceResult(anchor="L2-L2", reason=None)


def test_dotted_date_must_match_exactly() -> None:
    body = "## 2026.8.21\n\n默认端口为9000。\n"
    quote = "## 2026.8.21\n\n默认端口为9000。"
    result = verify_evidence(body, _item(evidence_quote=quote, valid_from="2026-08-22"))
    assert result.reason == "date_not_in_quote"


# ---------------------------------------------------------------------------
# 身份
# ---------------------------------------------------------------------------


def test_identity_payload_order_is_fixed() -> None:
    assert identity_payload("ff_new", _item()) == [
        "ff_new",
        "星桥网络",
        "星桥生产环境",
        "默认端口",
        "9000",
        "星桥生产环境自2026-04-01起默认端口为9000。",
        "2026-04-01",
        None,
        QUOTE,
    ]


def test_identity_is_stable_and_ignores_confidence() -> None:
    first = fact_identity("ff_new", _item())
    second = fact_identity("ff_new", _item(confidence=0.1))
    assert first == second
    assert len(first) == 64
    assert first.islower()


def test_identity_changes_with_source_and_dates() -> None:
    base = fact_identity("ff_new", _item())
    assert fact_identity("ff_other", _item()) != base
    assert fact_identity("ff_new", _item(valid_to="2026-05-01")) != base
    assert fact_identity("ff_new", _item(evidence_quote=QUOTE + "补充")) != base


def test_fact_and_review_ids_are_prefixed_full_digests() -> None:
    fact_id = make_fact_id("ff_new", _item())
    assert fact_id.startswith("fact_")
    assert fact_id.removeprefix("fact_") == fact_identity("ff_new", _item())

    forward = make_review_id("fact_new", "fact_old")
    backward = make_review_id("fact_old", "fact_new")
    assert forward.startswith("review_")
    assert len(forward.removeprefix("review_")) == 64
    assert forward != backward


def test_same_claim_from_different_sources_keeps_separate_ids() -> None:
    assert make_fact_id("ff_a", _item()) != make_fact_id("ff_b", _item())


def test_identity_rejects_blank_source() -> None:
    with pytest.raises(ValueError):
        fact_identity("", _item())


# ---------------------------------------------------------------------------
# 冲突判定（P 末尾案例）
# ---------------------------------------------------------------------------


def test_contract_sample_is_supersedes_candidate() -> None:
    assert classify_pair(_old(), _new()) == ConflictType.SUPERSEDES_CANDIDATE


def test_statement_without_dates_is_contradiction() -> None:
    new = _new(
        valid_from=None,
        evidence_quote="星桥生产环境的默认端口为9000。",
        statement="星桥生产环境的默认端口为9000。",
    )
    assert new.valid_from is None and new.valid_to is None
    assert classify_pair(_old(), new) == ConflictType.CONTRADICTION


def test_different_environment_is_not_a_conflict() -> None:
    new = _new(subject="星桥测试环境")
    assert classify_pair(_old(), new) is None


def test_touching_intervals_do_not_conflict() -> None:
    old = _old(valid_to="2026-04-01")
    assert classify_pair(old, _new()) is None


def test_separated_intervals_do_not_conflict() -> None:
    old = _old(valid_from="2025-01-01", valid_to="2025-06-01")
    new = _new(valid_from="2026-04-01")
    assert classify_pair(old, new) is None


def test_unknown_dates_are_treated_as_possible_overlap() -> None:
    old = _old(valid_from=None, valid_to=None)
    new = _new(valid_from=None, valid_to=None, evidence_quote="默认端口为9000。")
    assert classify_pair(old, new) == ConflictType.CONTRADICTION


def test_numeric_substring_is_not_explicit_change() -> None:
    old = _old(object="80")
    new = _new(
        object="9000",
        evidence_quote="端口由8080改为9000。",
        valid_from="2026-04-01",
    )
    # 旧值 80 只作为 8080 的子串出现，不得当作明确变更。
    assert is_explicit_change(old, new) is False
    assert classify_pair(old, new) == ConflictType.CONTRADICTION


def test_new_value_trailing_digit_boundary() -> None:
    old = _old(object="80")
    new = _new(
        object="900",
        evidence_quote="端口由80改为9000。",
        valid_from="2026-04-01",
    )
    # 新值 900 只是 9000 的前缀，尾部边界缺失会误判为明确变更。
    assert is_explicit_change(old, new) is False
    assert classify_pair(old, new) == ConflictType.CONTRADICTION


def test_explicit_change_variants_are_accepted() -> None:
    for phrase in ("由8080调整为9000", "从8080切换为9000", "由 8080 改为 9000"):
        new = _new(evidence_quote=f"端口{phrase}。", valid_from="2026-04-01")
        assert is_explicit_change(_old(), new) is True
        assert classify_pair(_old(), new) == ConflictType.SUPERSEDES_CANDIDATE


@pytest.mark.parametrize("limiter", ["拟", "计划", "可能", "未", "并非"])
def test_limiter_blocks_explicit_change(limiter) -> None:
    new = _new(
        evidence_quote=f"{limiter}由8080改为9000，尚未执行。",
        valid_from="2026-04-01",
    )
    assert is_explicit_change(_old(), new) is False
    assert classify_pair(_old(), new) == ConflictType.CONTRADICTION


def test_same_or_reversed_start_date_is_not_supersede() -> None:
    same_day = _new(valid_from="2026-01-01")
    assert classify_pair(_old(), same_day) == ConflictType.CONTRADICTION
    earlier = _new(valid_from="2025-12-01")
    assert classify_pair(_old(), earlier) == ConflictType.CONTRADICTION


def test_missing_new_start_date_still_allows_nomination() -> None:
    new = _new(valid_from=None)
    assert classify_pair(_old(), new) == ConflictType.SUPERSEDES_CANDIDATE


def test_same_object_is_not_a_conflict() -> None:
    assert classify_pair(_old(), _new(object="8080")) is None


def test_other_visibility_and_status_are_skipped() -> None:
    assert classify_pair(_old(), _new(visibility=Visibility.PRIVATE)) is None
    assert classify_pair(_old(status=FactStatus.SUPERSEDED), _new()) is None
    assert classify_pair(_old(predicate="监听端口"), _new()) is None
    assert classify_pair(_old(topic="其他主题"), _new()) is None


def test_compare_normalization_keeps_case_and_units() -> None:
    assert normalize_compare_text("  A   B ") == "A B"
    assert classify_pair(_old(object="8080 GB"), _new(object="8080 gb")) == ConflictType.CONTRADICTION
    assert classify_pair(_old(object="Port"), _new(object="port")) == ConflictType.CONTRADICTION


def test_different_sources_same_claim_is_not_conflict() -> None:
    assert classify_pair(_old(source_doc_id="ff_a"), _new(source_doc_id="ff_b", object="8080")) is None


def test_multi_value_addition_is_supplement() -> None:
    old = _old(predicate="标签", object="Python", evidence_quote="标签：Python。")
    new = _new(
        predicate="标签",
        object="RAG",
        evidence_quote="标签新增RAG。",
        valid_from=None,
        statement="标签包含RAG。",
    )
    assert classify_pair(old, new) is None


@pytest.mark.parametrize("signal", ["不再", "取消", "移除", "不支持", "替代"])
def test_multi_value_removal_is_contradiction(signal) -> None:
    old = _old(predicate="支持平台", object="Windows", evidence_quote="支持平台：Windows。")
    new = _new(
        predicate="支持平台",
        object="Linux",
        evidence_quote=f"{signal}Windows，改用Linux。",
        valid_from=None,
    )
    assert classify_pair(old, new) == ConflictType.CONTRADICTION


def test_non_multi_value_predicate_different_value_is_contradiction() -> None:
    old = _old(predicate="部署方式", object="Docker")
    new = _new(predicate="部署方式", object="裸机", evidence_quote="部署方式为裸机。", valid_from=None)
    assert classify_pair(old, new) == ConflictType.CONTRADICTION


def test_explicit_change_on_multi_value_predicate_prefers_supersede() -> None:
    old = _old(predicate="标签", object="Python", evidence_quote="标签：Python。")
    new = _new(
        predicate="标签",
        object="Rust",
        evidence_quote="标签由Python改为Rust。",
        valid_from="2026-04-01",
    )
    assert classify_pair(old, new) == ConflictType.SUPERSEDES_CANDIDATE
