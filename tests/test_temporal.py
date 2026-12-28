"""M3.2-B 事实时序离线单测：有效态、边界日、候选不生效、环检测与跨范围隔离。"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from second_brain.core.temporal import (
    TemporalCycleError,
    assert_no_cycle,
    formal_chain,
    intervals_overlap,
    load_fact,
    resolve_topic,
)
from second_brain.index.db import init_db
from second_brain.models import Scope, Visibility

TOPIC = "星桥网络"
SUBJECT = "星桥生产环境"
PREDICATE = "默认端口"
SOURCE = "ff_doc"
_ZERO_HASH = "sha256:" + "0" * 64


@pytest.fixture()
def conn(tmp_path: Path):
    connection = init_db(tmp_path / "brain.db")
    try:
        yield connection
    finally:
        connection.close()


def _page(conn, doc_id: str = SOURCE, visibility: str = "public") -> None:
    conn.execute(
        "INSERT OR IGNORE INTO pages (doc_id, layer, visibility, source_type, source_path, "
        "vault_path, source_hash, file_hash, title, updated_at, indexed_at) "
        "VALUES (?, 'raw', ?, 'firefly', ?, ?, ?, ?, ?, '2026-12-01', '2026-12-01')",
        (
            doc_id,
            visibility,
            f"sample/{doc_id}.md",
            f"{visibility}/raw/firefly/{doc_id}.md",
            _ZERO_HASH,
            _ZERO_HASH,
            doc_id,
        ),
    )


def _fact(
    conn,
    fact_id: str,
    *,
    topic: str = TOPIC,
    subject: str = SUBJECT,
    predicate: str = PREDICATE,
    obj: str = "8080",
    valid_from: str | None = None,
    valid_to: str | None = None,
    status: str = "current",
    supersedes_id: str | None = None,
    visibility: str = "public",
    source_doc_id: str = SOURCE,
) -> None:
    _page(conn, source_doc_id, visibility)
    conn.execute(
        "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, visibility, "
        "source_doc_id, evidence_quote, evidence_anchor, valid_from, valid_to, status, "
        "supersedes_id, confidence, extracted_by, created_at, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, '', ?, ?, ?, ?, 0.9, 'mock', "
        "'2026-12-01T00:00:00+00:00', '2026-12-01T00:00:00+00:00')",
        (
            fact_id,
            topic,
            subject,
            predicate,
            obj,
            f"{subject}{predicate}为{obj}。",
            visibility,
            source_doc_id,
            f"{subject}的{predicate}为{obj}。",
            valid_from,
            valid_to,
            status,
            supersedes_id,
        ),
    )
    conn.commit()


def _ids(facts) -> list[str]:
    return [fact.fact_id for fact in facts]


# ---------------------------------------------------------------------------
# 有效态查询
# ---------------------------------------------------------------------------


def test_current_only_and_stable_order(conn) -> None:
    _fact(conn, "fact_b", obj="9000")
    _fact(conn, "fact_a", obj="8080")

    assert _ids(resolve_topic(conn, TOPIC)) == ["fact_a", "fact_b"]

    _fact(conn, "fact_c", obj="7000", supersedes_id="fact_a")
    conn.execute("UPDATE facts SET status = 'superseded' WHERE fact_id = 'fact_a'")
    conn.commit()

    # 默认只返回 current，不取最新一条，也不混入历史。
    assert _ids(resolve_topic(conn, TOPIC)) == ["fact_b", "fact_c"]


def test_b_over_a_chain_uses_requested_date(conn) -> None:
    _fact(conn, "fact_a", obj="8080", valid_from="2026-01-01", valid_to="2026-04-01")
    conn.execute("UPDATE facts SET status = 'superseded' WHERE fact_id = 'fact_a'")
    _fact(
        conn, "fact_b", obj="9000", valid_from="2026-04-01", supersedes_id="fact_a"
    )
    conn.commit()

    assert _ids(resolve_topic(conn, TOPIC)) == ["fact_b"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-02-01")) == ["fact_a"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-04-01")) == ["fact_b"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2025-12-31")) == []


def test_three_generation_chain(conn) -> None:
    _fact(conn, "fact_a", obj="8080", valid_from="2026-01-01", valid_to="2026-04-01")
    _fact(
        conn,
        "fact_b",
        obj="9000",
        valid_from="2026-04-01",
        valid_to="2026-06-01",
        status="superseded",
        supersedes_id="fact_a",
    )
    conn.execute("UPDATE facts SET status = 'superseded' WHERE fact_id = 'fact_a'")
    _fact(conn, "fact_c", obj="10000", valid_from="2026-06-01", supersedes_id="fact_b")
    conn.commit()

    assert _ids(resolve_topic(conn, TOPIC)) == ["fact_c"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-02-01")) == ["fact_a"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-04-01")) == ["fact_b"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-05-31")) == ["fact_b"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-06-01")) == ["fact_c"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2027-01-01")) == ["fact_c"]


def test_interval_boundaries_are_left_closed_right_open(conn) -> None:
    _fact(conn, "fact_b", valid_from="2026-04-01", valid_to="2026-05-01")

    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-03-31")) == []
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-04-01")) == ["fact_b"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-04-30")) == ["fact_b"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-05-01")) == []


def test_unknown_boundaries_are_not_filled_in(conn) -> None:
    _fact(conn, "fact_open", valid_from=None, valid_to=None)
    _fact(conn, "fact_only_to", valid_to="2026-04-01")

    assert _ids(resolve_topic(conn, TOPIC)) == ["fact_only_to", "fact_open"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-01-01")) == ["fact_only_to", "fact_open"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-04-01")) == ["fact_open"]

    for fact in resolve_topic(conn, TOPIC, as_of="2026-01-01"):
        assert fact.valid_from is None or fact.valid_from == "2026-04-01"
    assert resolve_topic(conn, TOPIC, as_of="2026-04-01")[0].valid_from is None


def test_multiple_concurrent_values_are_all_returned(conn) -> None:
    _fact(conn, "fact_a", predicate="支持平台", obj="Windows")
    _fact(conn, "fact_b", predicate="支持平台", obj="Linux")

    facts = resolve_topic(conn, TOPIC)
    assert _ids(facts) == ["fact_a", "fact_b"]
    assert {fact.object for fact in facts} == {"Windows", "Linux"}


def test_pending_candidate_pointer_is_not_effective(conn) -> None:
    _fact(conn, "fact_old", obj="8080", valid_from="2026-01-01")
    _fact(
        conn,
        "fact_new",
        obj="9000",
        valid_from="2026-04-01",
        status="needs_review",
        supersedes_id="fact_old",
    )

    assert _ids(resolve_topic(conn, TOPIC)) == ["fact_old"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-05-01")) == ["fact_old"]
    assert load_fact(conn, "fact_new").supersedes_id == "fact_old"


def test_retracted_and_disputed_are_excluded(conn) -> None:
    _fact(conn, "fact_keep", obj="8080")
    _fact(conn, "fact_retracted", obj="9000", status="retracted")
    _fact(conn, "fact_disputed", obj="7000", status="disputed")

    assert _ids(resolve_topic(conn, TOPIC)) == ["fact_keep"]
    assert _ids(resolve_topic(conn, TOPIC, as_of="2026-12-01")) == ["fact_keep"]


def test_invalid_as_of_is_rejected(conn) -> None:
    _fact(conn, "fact_a")
    for value in ("2026-02-30", "2026/02/01", "20260201"):
        with pytest.raises(ValueError):
            resolve_topic(conn, TOPIC, as_of=value)

    assert _ids(resolve_topic(conn, TOPIC, as_of=date(2026, 2, 1))) == ["fact_a"]


# ---------------------------------------------------------------------------
# 跨范围隔离
# ---------------------------------------------------------------------------


def test_private_facts_never_leak_into_public_scope(conn) -> None:
    _fact(conn, "fact_public", obj="8080")
    _fact(
        conn,
        "fact_private",
        obj="9000",
        visibility="private",
        source_doc_id="plan_doc",
    )

    assert _ids(resolve_topic(conn, TOPIC)) == ["fact_public"]
    assert _ids(resolve_topic(conn, TOPIC, scope=Scope.PRIVATE)) == ["fact_private"]
    assert _ids(resolve_topic(conn, TOPIC, scope=Scope.ALL)) == [
        "fact_private",
        "fact_public",
    ]
    assert load_fact(conn, "fact_private") is None
    assert load_fact(conn, "fact_private", scope=Scope.PRIVATE) is not None


def test_cross_scope_pointer_is_not_a_legal_chain(conn) -> None:
    _fact(conn, "fact_private", visibility="private", source_doc_id="plan_doc")
    _fact(
        conn,
        "fact_public",
        status="superseded",
        visibility="public",
        supersedes_id="fact_private",
    )

    # 跨范围前驱不得当作合法链，回溯立即停止，不误报成环。
    assert formal_chain(conn, "fact_public", visibility="public") == ["fact_public"]
    assert_no_cycle(
        conn,
        proposed_fact_id="fact_new",
        existing_fact_id="fact_public",
        visibility=Visibility.PUBLIC,
    )


# ---------------------------------------------------------------------------
# 环检测
# ---------------------------------------------------------------------------


def test_self_cycle_is_rejected(conn) -> None:
    _fact(conn, "fact_a", status="superseded")
    with pytest.raises(TemporalCycleError, match="自环"):
        assert_no_cycle(
            conn,
            proposed_fact_id="fact_a",
            existing_fact_id="fact_a",
            visibility="public",
        )


def test_multi_node_cycle_is_rejected(conn) -> None:
    _fact(conn, "fact_a", status="superseded")
    _fact(conn, "fact_b", status="superseded", supersedes_id="fact_a")
    _fact(conn, "fact_c", status="current", supersedes_id="fact_b")

    with pytest.raises(TemporalCycleError, match="成环"):
        assert_no_cycle(
            conn,
            proposed_fact_id="fact_a",
            existing_fact_id="fact_c",
            visibility=Visibility.PUBLIC,
        )


def test_cycle_simulation_writes_nothing(conn) -> None:
    _fact(conn, "fact_a", status="superseded")
    _fact(conn, "fact_b", status="current", supersedes_id="fact_a")
    before = [tuple(row) for row in conn.execute("SELECT * FROM facts ORDER BY fact_id")]

    with pytest.raises(TemporalCycleError):
        assert_no_cycle(
            conn,
            proposed_fact_id="fact_a",
            existing_fact_id="fact_b",
            visibility="public",
        )

    after = [tuple(row) for row in conn.execute("SELECT * FROM facts ORDER BY fact_id")]
    assert after == before


def test_resolve_topic_detects_pure_cycle(conn) -> None:
    # 两条都已是 superseded，仅查 current 会漏掉这个纯环，因此读取时也要检查。
    _fact(conn, "fact_a", status="superseded")
    _fact(conn, "fact_b", status="superseded", supersedes_id="fact_a")
    conn.execute("UPDATE facts SET supersedes_id = 'fact_b' WHERE fact_id = 'fact_a'")
    conn.commit()

    with pytest.raises(TemporalCycleError):
        resolve_topic(conn, TOPIC)


def test_pending_pointer_does_not_participate_in_chain(conn) -> None:
    _fact(conn, "fact_old", status="current")
    _fact(conn, "fact_new", status="needs_review", supersedes_id="fact_old")

    assert formal_chain(conn, "fact_old", visibility="public") == ["fact_old"]
    assert formal_chain(conn, "fact_new", visibility="public") == ["fact_new"]
    assert_no_cycle(
        conn,
        proposed_fact_id="fact_new",
        existing_fact_id="fact_old",
        visibility="public",
    )


# ---------------------------------------------------------------------------
# 区间重叠
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("left", "right", "expected"),
    [
        ((None, None), (None, None), True),
        (("2026-01-01", None), ("2026-04-01", None), True),
        (("2026-01-01", "2026-04-01"), ("2026-04-01", None), False),
        (("2026-04-01", None), ("2026-01-01", "2026-04-01"), False),
        (("2026-01-01", "2026-04-01"), ("2026-03-01", "2026-05-01"), True),
        (("2026-01-01", "2026-02-01"), ("2026-03-01", "2026-04-01"), False),
        ((None, "2026-02-01"), ("2026-02-01", None), False),
        (("2026-01-01", None), (None, None), True),
    ],
)
def test_intervals_overlap(left, right, expected) -> None:
    assert intervals_overlap(left, right) is expected
    assert intervals_overlap(right, left) is expected


def test_intervals_overlap_accepts_fact_records(conn) -> None:
    _fact(conn, "fact_a", valid_from="2026-01-01", valid_to="2026-04-01")
    fact = load_fact(conn, "fact_a")

    assert intervals_overlap(fact, ("2026-03-01", "2026-06-01")) is True
    assert intervals_overlap(fact, ("2026-04-01", None)) is False
