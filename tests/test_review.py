"""M3.4-A 人工审核离线单测：四种裁决、三代链、拒绝无副作用与裁决后重跑/恢复。"""

from __future__ import annotations

from pathlib import Path

import pytest

from second_brain.core import wiki_store
from second_brain.core.conflicts import make_review_id
from second_brain.core.ingest import ingest_document
from second_brain.core.review import (
    Decision,
    ReviewError,
    list_review_queue,
    main,
    resolve_group,
)
from second_brain.core.temporal import fact_from_row, resolve_topic
from second_brain.index import db
from second_brain.index.db import init_db
from second_brain.index.embedder import FakeEmbedder
from second_brain.llm.client import (
    ExtractedFact,
    ExtractionPayload,
    ExtractionResponse,
)
from second_brain.models import (
    ReviewStatus,
    Scope,
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    render_vault_markdown,
)

BODY_ONE = "自2026-01-01起，星桥生产环境的默认端口为8080。"
BODY_TWO = "自2026-04-01起，星桥生产环境的默认端口由8080改为9000。"
BODY_THREE = "自2026-06-01起，星桥生产环境的默认端口由9000改为10000。"
BODY_NODATE = "星桥生产环境的默认端口由8080改为9000。"


class MockClient:
    model_name = "mock-model"
    temperature = 0.1
    max_tokens = 512

    def __init__(self, responses: dict[str, dict]) -> None:
        self.responses = responses
        self.calls: list[str] = []

    def extract(self, *, title: str, body: str, visibility: Visibility) -> ExtractionResponse:
        self.calls.append(title)
        data = self.responses[title]
        payload = ExtractionPayload(
            summary=data.get("summary", ""),
            entities=tuple(data.get("entities", ())),
            wikilinks=tuple(data.get("wikilinks", ())),
            facts=tuple(ExtractedFact(**item) for item in data.get("facts", ())),
        )
        return ExtractionResponse(
            payload=payload, prompt_tokens=3, completion_tokens=2, latency_ms=1
        )


def _fact_data(
    *,
    obj: str,
    valid_from: str | None,
    quote: str,
    valid_to: str | None = None,
) -> dict:
    return {
        "topic": "星桥网络",
        "subject": "星桥生产环境",
        "predicate": "默认端口",
        "object": obj,
        "statement": f"星桥生产环境的默认端口为{obj}。",
        "valid_from": valid_from,
        "valid_to": valid_to,
        "evidence_quote": quote,
        "confidence": 0.9,
    }


def _payload(fact: dict) -> dict:
    return {"summary": "端口记录。", "entities": ["星桥"], "wikilinks": [], "facts": [fact]}


def _write_raw(vault: Path, rel: str, *, doc_id: str, title: str, body: str) -> Path:
    fm = VaultFrontmatter(
        id=doc_id,
        title=title,
        source_type=SourceType.FIREFLY,
        source_path=f"posts/{doc_id}.md",
        source_hash=compute_source_hash(body),
        visibility=Visibility.PUBLIC,
        updated_at="2026-12-01",
        layer=VaultLayer.RAW,
    )
    path = vault / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_vault_markdown(fm, body), encoding="utf-8", newline="\n")
    return path


@pytest.fixture()
def ws(tmp_path: Path) -> dict:
    vault = tmp_path / "vault"
    _write_raw(vault, "public/raw/firefly/ff_one.md", doc_id="ff_one", title="端口一", body=BODY_ONE)
    _write_raw(vault, "public/raw/firefly/ff_two.md", doc_id="ff_two", title="端口二", body=BODY_TWO)
    _write_raw(
        vault, "public/raw/firefly/ff_three.md", doc_id="ff_three", title="端口三", body=BODY_THREE
    )
    _write_raw(
        vault,
        "public/raw/firefly/ff_nodate.md",
        doc_id="ff_nodate",
        title="端口无日期",
        body=BODY_NODATE,
    )
    client = MockClient(
        {
            "端口一": _payload(_fact_data(obj="8080", valid_from="2026-01-01", quote=BODY_ONE)),
            "端口二": _payload(_fact_data(obj="9000", valid_from="2026-04-01", quote=BODY_TWO)),
            "端口三": _payload(_fact_data(obj="10000", valid_from="2026-06-01", quote=BODY_THREE)),
            "端口无日期": _payload(_fact_data(obj="9000", valid_from=None, quote=BODY_NODATE)),
        }
    )
    conn = init_db(tmp_path / "brain.db")
    try:
        yield {
            "vault": vault,
            "conn": conn,
            "client": client,
            "embedder": FakeEmbedder(),
            "tmp": tmp_path,
        }
    finally:
        conn.close()


def _ingest(ws, rel: str):
    return ingest_document(
        ws["conn"],
        rel,
        vault_root=ws["vault"],
        client=ws["client"],
        embedder=ws["embedder"],
        scope=Scope.PUBLIC,
    )


def _facts(conn) -> dict:
    return {
        row["fact_id"]: fact_from_row(row)
        for row in conn.execute("SELECT * FROM facts ORDER BY fact_id")
    }


def _pending(ws) -> list:
    return list_review_queue(ws["conn"], scope=Scope.PUBLIC)


def _seed_conflict(ws, *, rel: str = "firefly/ff_two.md"):
    _ingest(ws, "firefly/ff_one.md")
    _ingest(ws, rel)
    pending = _pending(ws)
    assert len(pending) == 1
    return pending[0]


def _snapshot_bytes(ws) -> dict:
    return {
        path.relative_to(ws["vault"]).as_posix(): path.read_bytes()
        for path in sorted((ws["vault"] / "public/wiki").glob("*.md"))
    }


# ---------------------------------------------------------------------------
# 队列
# ---------------------------------------------------------------------------


def test_list_only_pending_and_scoped(ws) -> None:
    item = _seed_conflict(ws)
    assert [entry.review_id for entry in _pending(ws)] == [item.review_id]
    assert list_review_queue(ws["conn"], scope=Scope.PRIVATE) == []


# ---------------------------------------------------------------------------
# 四种裁决
# ---------------------------------------------------------------------------


def test_accepted_supersede_moves_pointer_and_closes_review(ws) -> None:
    item = _seed_conflict(ws)
    facts_before = _facts(ws["conn"])
    new = facts_before[item.proposed_fact_id]
    old = facts_before[item.existing_fact_id]

    result = resolve_group(
        ws["conn"],
        new.fact_id,
        decisions={item.review_id: Decision(ReviewStatus.ACCEPTED_SUPERSEDE, "本人核实")},
        vault_root=ws["vault"],
        embedder=ws["embedder"],
    )

    assert result.accepted_predecessor == old.fact_id
    facts = _facts(ws["conn"])
    assert facts[old.fact_id].status.value == "superseded"
    assert facts[old.fact_id].valid_to == "2026-04-01"
    assert facts[new.fact_id].status.value == "current"
    assert facts[new.fact_id].supersedes_id == old.fact_id

    row = ws["conn"].execute(
        "SELECT status, resolution_note, resolved_at FROM review_queue WHERE review_id = ?",
        (item.review_id,),
    ).fetchone()
    assert row["status"] == "accepted_supersede"
    assert row["resolution_note"] == "本人核实"
    assert row["resolved_at"]
    assert _pending(ws) == []

    assert [fact.fact_id for fact in resolve_topic(ws["conn"], "星桥网络")] == [new.fact_id]
    history = resolve_topic(ws["conn"], "星桥网络", as_of="2026-02-01")
    assert [fact.fact_id for fact in history] == [old.fact_id]

    new_wiki = db.load_vault_document(
        ws["vault"] / "public/wiki/wiki_public_ff_two.md", vault_root=ws["vault"]
    )
    old_wiki = db.load_vault_document(
        ws["vault"] / "public/wiki/wiki_public_ff_one.md", vault_root=ws["vault"]
    )
    assert new_wiki.frontmatter.status.value == "active"
    assert "现行" in new_wiki.body
    assert "已被替代" in old_wiki.body
    assert "待审候选" not in new_wiki.body


def test_rejected_keep_old_retracts_new(ws) -> None:
    item = _seed_conflict(ws)
    before = _facts(ws["conn"])
    new, old = before[item.proposed_fact_id], before[item.existing_fact_id]

    resolve_group(
        ws["conn"],
        new.fact_id,
        decisions={item.review_id: "rejected_keep_old"},
        vault_root=ws["vault"],
        embedder=ws["embedder"],
    )

    facts = _facts(ws["conn"])
    assert facts[new.fact_id].status.value == "retracted"
    assert facts[new.fact_id].supersedes_id is None
    assert facts[old.fact_id] == old
    row = ws["conn"].execute(
        "SELECT status FROM review_queue WHERE review_id = ?", (item.review_id,)
    ).fetchone()
    assert row["status"] == "rejected_keep_old"


def test_coexist_keeps_both_current(ws) -> None:
    item = _seed_conflict(ws)
    before = _facts(ws["conn"])
    new, old = before[item.proposed_fact_id], before[item.existing_fact_id]

    resolve_group(
        ws["conn"],
        new.fact_id,
        decisions={item.review_id: Decision(ReviewStatus.COEXIST, "两者并存")},
        vault_root=ws["vault"],
        embedder=ws["embedder"],
    )

    facts = _facts(ws["conn"])
    assert facts[new.fact_id].status.value == "current"
    assert facts[new.fact_id].supersedes_id is None
    assert facts[old.fact_id].status.value == "current"
    assert facts[old.fact_id].valid_to is None
    assert {fact.fact_id for fact in resolve_topic(ws["conn"], "星桥网络")} == {
        new.fact_id,
        old.fact_id,
    }


def test_dismissed_only_closes_review(ws) -> None:
    item = _seed_conflict(ws)
    before = _facts(ws["conn"])

    resolve_group(
        ws["conn"],
        item.proposed_fact_id,
        decisions={item.review_id: Decision(ReviewStatus.DISMISSED, "重复提出")},
        vault_root=ws["vault"],
        embedder=ws["embedder"],
    )

    assert _facts(ws["conn"]) == before
    row = ws["conn"].execute(
        "SELECT status, resolution_note FROM review_queue WHERE review_id = ?",
        (item.review_id,),
    ).fetchone()
    assert (row["status"], row["resolution_note"]) == ("dismissed", "重复提出")


# ---------------------------------------------------------------------------
# 三代链
# ---------------------------------------------------------------------------


def test_three_generation_approval(ws) -> None:
    _ingest(ws, "firefly/ff_one.md")
    _ingest(ws, "firefly/ff_two.md")
    first = _pending(ws)[0]
    resolve_group(
        ws["conn"],
        first.proposed_fact_id,
        decisions={first.review_id: "accepted_supersede"},
        vault_root=ws["vault"],
        embedder=ws["embedder"],
    )

    _ingest(ws, "firefly/ff_three.md")
    second = _pending(ws)[0]
    resolve_group(
        ws["conn"],
        second.proposed_fact_id,
        decisions={second.review_id: "accepted_supersede"},
        vault_root=ws["vault"],
        embedder=ws["embedder"],
    )

    facts = _facts(ws["conn"])
    chain = {}
    current = second.proposed_fact_id
    while current is not None:
        chain[current] = facts[current]
        current = facts[current].supersedes_id
    assert len(chain) == 3
    assert [fact.status.value for fact in chain.values()] == [
        "current",
        "superseded",
        "superseded",
    ]
    assert facts[first.existing_fact_id].valid_to == "2026-04-01"
    assert facts[first.proposed_fact_id].valid_to == "2026-06-01"
    assert [fact.object for fact in resolve_topic(ws["conn"], "星桥网络")] == ["10000"]


# ---------------------------------------------------------------------------
# 拒绝路径
# ---------------------------------------------------------------------------


def test_unknown_effective_date_requires_human(ws) -> None:
    _ingest(ws, "firefly/ff_one.md")
    _ingest(ws, "firefly/ff_nodate.md")
    item = _pending(ws)[0]
    before_facts = _facts(ws["conn"])
    before_files = _snapshot_bytes(ws)

    with pytest.raises(ReviewError, match="unknown_effective_date"):
        resolve_group(
            ws["conn"],
            item.proposed_fact_id,
            decisions={item.review_id: "accepted_supersede"},
            vault_root=ws["vault"],
            embedder=ws["embedder"],
        )
    assert _facts(ws["conn"]) == before_facts
    assert _snapshot_bytes(ws) == before_files

    resolve_group(
        ws["conn"],
        item.proposed_fact_id,
        decisions={item.review_id: "accepted_supersede"},
        vault_root=ws["vault"],
        effective_date="2026-04-01",
        embedder=ws["embedder"],
    )
    facts = _facts(ws["conn"])
    assert facts[item.proposed_fact_id].valid_from == "2026-04-01"
    assert facts[item.existing_fact_id].valid_to == "2026-04-01"


def _insert_fact(
    conn,
    fact_id: str,
    *,
    obj: str,
    status: str,
    supersedes_id: str | None,
    valid_from: str | None,
) -> None:
    conn.execute(
        "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, visibility, "
        "source_doc_id, evidence_quote, evidence_anchor, valid_from, valid_to, status, "
        "supersedes_id, confidence, extracted_by, created_at, updated_at) "
        "VALUES (?, '星桥网络', '星桥生产环境', '默认端口', ?, ?, 'public', 'ff_one', ?, '', ?, "
        "NULL, ?, ?, 0.9, 'mock', '2026-12-01', '2026-12-01')",
        (fact_id, obj, f"默认端口为{obj}。", f"默认端口为{obj}。", valid_from, status, supersedes_id),
    )
    conn.commit()


def test_cycle_is_rejected_without_side_effects(ws) -> None:
    _ingest(ws, "firefly/ff_one.md")
    old_id = next(iter(_facts(ws["conn"])))
    _insert_fact(
        ws["conn"],
        "fact_cycle_new",
        obj="9000",
        status="needs_review",
        supersedes_id=old_id,
        valid_from="2026-04-01",
    )
    ws["conn"].execute(
        "UPDATE facts SET supersedes_id = 'fact_cycle_new' WHERE fact_id = ?", (old_id,)
    )
    ws["conn"].commit()
    review_id = make_review_id("fact_cycle_new", old_id)
    ws["conn"].execute(
        "INSERT INTO review_queue (review_id, visibility, topic, conflict_type, existing_fact_id, "
        "proposed_fact_id, reason, status, created_at) VALUES (?, 'public', '星桥网络', "
        "'supersedes_candidate', ?, 'fact_cycle_new', 'explicit_change', 'pending', '2026-12-01')",
        (review_id, old_id),
    )
    ws["conn"].commit()
    before_facts = _facts(ws["conn"])
    before_files = _snapshot_bytes(ws)

    with pytest.raises(ReviewError, match="cycle_detected"):
        resolve_group(
            ws["conn"],
            "fact_cycle_new",
            decisions={review_id: "accepted_supersede"},
            vault_root=ws["vault"],
            embedder=ws["embedder"],
        )
    assert _facts(ws["conn"]) == before_facts
    assert _snapshot_bytes(ws) == before_files


def test_multi_pair_partial_or_conflicting_submission_is_rejected(ws) -> None:
    _ingest(ws, "firefly/ff_one.md")
    old_id = next(iter(_facts(ws["conn"])))
    _insert_fact(
        ws["conn"],
        "fact_second_old",
        obj="7000",
        status="current",
        supersedes_id=None,
        valid_from=None,
    )
    _ingest(ws, "firefly/ff_two.md")
    pending = _pending(ws)
    assert len(pending) == 2
    proposed = pending[0].proposed_fact_id
    before = _facts(ws["conn"])
    before_files = _snapshot_bytes(ws)

    with pytest.raises(ReviewError, match="incomplete_group"):
        resolve_group(
            ws["conn"],
            proposed,
            decisions={pending[0].review_id: "coexist"},
            vault_root=ws["vault"],
            embedder=ws["embedder"],
        )
    with pytest.raises(ReviewError, match="multiple_predecessors"):
        resolve_group(
            ws["conn"],
            proposed,
            decisions={item.review_id: "accepted_supersede" for item in pending},
            vault_root=ws["vault"],
            embedder=ws["embedder"],
        )
    with pytest.raises(ReviewError, match="conflicting_combination"):
        resolve_group(
            ws["conn"],
            proposed,
            decisions={
                pending[0].review_id: "accepted_supersede",
                pending[1].review_id: "rejected_keep_old",
            },
            vault_root=ws["vault"],
            embedder=ws["embedder"],
        )
    assert pending[0].existing_fact_id in before and pending[1].existing_fact_id in before
    assert old_id in before
    assert _facts(ws["conn"]) == before
    assert _snapshot_bytes(ws) == before_files

    # 全部并存是允许的组合。
    resolve_group(
        ws["conn"],
        proposed,
        decisions={item.review_id: "coexist" for item in pending},
        vault_root=ws["vault"],
        embedder=ws["embedder"],
    )
    facts = _facts(ws["conn"])
    assert facts[proposed].status.value == "current"
    assert facts[proposed].supersedes_id is None


def test_cross_scope_reference_is_rejected(ws) -> None:
    _ingest(ws, "firefly/ff_one.md")
    conn = ws["conn"]
    conn.execute(
        "INSERT INTO pages (doc_id, layer, visibility, source_type, source_path, vault_path, "
        "source_hash, file_hash, title, updated_at, indexed_at) VALUES "
        "('plan_x', 'raw', 'private', 'plan', 'p.md', 'private/raw/plan/plan_x.md', "
        "'sha256:" + "0" * 64 + "', 'sha256:" + "0" * 64 + "', '私有', '2026-12-01', '2026-12-01')"
    )
    conn.execute(
        "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, visibility, "
        "source_doc_id, evidence_quote, created_at, updated_at) VALUES "
        "('fact_private', '星桥网络', '星桥生产环境', '默认端口', '7000', '私有事实', 'private', "
        "'plan_x', '私有摘录', '2026-12-01', '2026-12-01')"
    )
    conn.execute(
        "INSERT INTO review_queue (review_id, visibility, topic, conflict_type, existing_fact_id, "
        "proposed_fact_id, reason, status, created_at) VALUES ('review_cross', 'public', '星桥网络', "
        "'contradiction', 'fact_private', ?, 'probe', 'pending', '2026-12-01')",
        (next(iter(_facts(conn))),),
    )
    conn.commit()

    with pytest.raises(ReviewError, match="cross_scope_reference"):
        resolve_group(
            conn,
            next(iter(_facts(conn))),
            decisions={"review_cross": "coexist"},
            vault_root=ws["vault"],
            embedder=ws["embedder"],
        )
    row = conn.execute(
        "SELECT status FROM review_queue WHERE review_id = 'review_cross'"
    ).fetchone()
    assert row["status"] == "pending"


# ---------------------------------------------------------------------------
# 裁决后重跑与恢复
# ---------------------------------------------------------------------------


def test_rerun_after_decision_and_restore_preserve_decisions(ws, tmp_path: Path) -> None:
    item = _seed_conflict(ws)
    resolve_group(
        ws["conn"],
        item.proposed_fact_id,
        decisions={item.review_id: Decision("accepted_supersede", "本人核实")},
        vault_root=ws["vault"],
        embedder=ws["embedder"],
    )
    decided = _facts(ws["conn"])
    calls_before = len(ws["client"].calls)

    rerun = _ingest(ws, "firefly/ff_two.md")
    assert rerun.action == "skip"
    assert len(ws["client"].calls) == calls_before
    assert _facts(ws["conn"]) == decided
    assert _pending(ws) == []

    restored = init_db(tmp_path / "restored.db")
    try:
        db.index_vault(restored, ws["vault"])
        wiki_store.restore_scope(restored, vault_root=ws["vault"], scope="public")
        assert _facts(restored) == decided
        row = restored.execute(
            "SELECT status, resolution_note FROM review_queue WHERE review_id = ?",
            (item.review_id,),
        ).fetchone()
        assert (row["status"], row["resolution_note"]) == ("accepted_supersede", "本人核实")
    finally:
        restored.close()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def test_cli_list_and_resolve(ws, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    item = _seed_conflict(ws)
    db_path = ws["tmp"] / "brain.db"
    config_path = tmp_path / "config.toml"
    config_path.write_text(
        "[paths]\n"
        f'vault_dir = "{ws["vault"].as_posix()}"\n'
        f'db_path = "{db_path.as_posix()}"\n',
        encoding="utf-8",
    )
    monkeypatch.setenv("SB_CONFIG_PATH", str(config_path))
    monkeypatch.setattr(
        "second_brain.core.ingest._build_embedder", lambda config: FakeEmbedder()
    )

    assert main(["list", "--scope", "public"]) == 0
    assert (
        main(
            [
                "resolve",
                "--proposed-fact-id",
                item.proposed_fact_id,
                "--decision",
                f"{item.review_id}=accepted_supersede:人工核实",
                "--scope",
                "public",
            ]
        )
        == 0
    )

    reopened = init_db(db_path)
    try:
        row = reopened.execute(
            "SELECT status, resolution_note FROM review_queue WHERE review_id = ?",
            (item.review_id,),
        ).fetchone()
        assert (row["status"], row["resolution_note"]) == ("accepted_supersede", "人工核实")
        facts = {
            row["fact_id"]: row
            for row in reopened.execute("SELECT * FROM facts")
        }
        assert facts[item.existing_fact_id]["status"] == "superseded"
        assert facts[item.proposed_fact_id]["status"] == "current"
    finally:
        reopened.close()

    assert main(["list", "--scope", "public"]) == 0


def test_cli_rejects_missing_decision(ws, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    item = _seed_conflict(ws)
    config_path = tmp_path / "config.toml"
    config_path.write_text(
        "[paths]\n"
        f'vault_dir = "{ws["vault"].as_posix()}"\n'
        f'db_path = "{(ws["tmp"] / "brain.db").as_posix()}"\n',
        encoding="utf-8",
    )
    monkeypatch.setenv("SB_CONFIG_PATH", str(config_path))
    monkeypatch.setattr(
        "second_brain.core.ingest._build_embedder", lambda config: FakeEmbedder()
    )

    # 无 --decision 时不批准任何项。
    assert main(["resolve", "--proposed-fact-id", item.proposed_fact_id]) == 1
    # 非法决定码同样被拒绝。
    assert (
        main(
            [
                "resolve",
                "--proposed-fact-id",
                item.proposed_fact_id,
                "--decision",
                f"{item.review_id}=pending",
            ]
        )
        == 1
    )
    assert _pending(ws) != []
