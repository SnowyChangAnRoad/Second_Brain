"""M3.4-C 离线集成门禁：完整流程、裁决、删库恢复、重跑与故障注入。

全部使用 tmp_path、合成 Markdown、临时 SQLite、mock LLM 与 fake 向量；
不读真实 Vault、不联网、不调用真实模型。
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import pytest

from second_brain.core import wiki_store
from second_brain.core.conflicts import make_fact_id
from second_brain.core.ingest import ingest_document
from second_brain.core.lint import lint_vault
from second_brain.core.review import Decision, ReviewError, list_review_queue, resolve_group
from second_brain.core.temporal import fact_from_row, formal_chain
from second_brain.index import db, graph
from second_brain.index import embedder as embedder_ops
from second_brain.index.db import init_db
from second_brain.index.embedder import EmbeddingError, FakeEmbedder
from second_brain.llm.client import (
    ExtractedFact,
    ExtractionPayload,
    ExtractionResponse,
)
from second_brain.models import (
    FactRecord,
    ReviewItem,
    Scope,
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_bytes_hash,
    compute_source_hash,
    render_vault_markdown,
)

BODY_F1 = "自2026-01-01起，星桥生产环境的默认端口为8080。"
BODY_F2 = "参见[[星桥|项目页]]。\n自2026-04-01起，星桥生产环境的默认端口由8080改为9000。"
BODY_F3 = "自2026-06-01起，星桥生产环境的默认端口由9000改为10000。"
BODY_STATEMENT = "星桥生产环境的默认端口为7777。"
BODY_ENV = "自2026-04-01起，星桥测试环境的默认端口为7000。"
BODY_TOUCH = "自2026-07-01起，星桥生产环境的备用端口为6000。"
BODY_BAD_QUOTE = "原始正文只说端口。"
BODY_COEXIST = "星桥生产环境的默认端口为8888。"
BODY_DISMISS = "星桥生产环境的默认端口为6666。"
BODY_PUBLIC_GUARD = "自2026-04-01起，星桥预发环境的默认端口为7100。"
SENTINEL = "PRIVATE-SENTINEL-XYZ"


def _fact_data(
    *,
    obj: str,
    valid_from: str | None,
    quote: str,
    topic: str = "星桥网络",
    subject: str = "星桥生产环境",
    predicate: str = "默认端口",
    valid_to: str | None = None,
) -> dict:
    return {
        "topic": topic,
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "statement": f"{subject}的{predicate}为{obj}。",
        "valid_from": valid_from,
        "valid_to": valid_to,
        "evidence_quote": quote,
        "confidence": 0.95,
    }


def _payload(facts: list[dict], wikilinks: tuple[str, ...] = ()) -> dict:
    return {
        "summary": "星桥端口记录。",
        "entities": ["星桥"],
        "wikilinks": list(wikilinks),
        "facts": facts,
    }


DOCS: dict[str, dict[str, Any]] = {
    "firefly/ff_f1.md": {
        "doc_id": "ff_f1",
        "title": "星桥网络基线",
        "body": BODY_F1,
        "payload": _payload([_fact_data(obj="8080", valid_from="2026-01-01", quote=BODY_F1)]),
    },
    "firefly/ff_f2.md": {
        "doc_id": "ff_f2",
        "title": "星桥网络变更",
        "body": BODY_F2,
        "payload": _payload(
            [_fact_data(obj="9000", valid_from="2026-04-01", quote=BODY_F2.splitlines()[1])],
            ("星桥",),
        ),
    },
    "firefly/ff_f3.md": {
        "doc_id": "ff_f3",
        "title": "星桥网络三代",
        "body": BODY_F3,
        "payload": _payload([_fact_data(obj="10000", valid_from="2026-06-01", quote=BODY_F3)]),
    },
    "firefly/ff_statement.md": {
        "doc_id": "ff_statement",
        "title": "仅陈述端口",
        "body": BODY_STATEMENT,
        "payload": _payload([_fact_data(obj="7777", valid_from=None, quote=BODY_STATEMENT)]),
    },
    "firefly/ff_env.md": {
        "doc_id": "ff_env",
        "title": "测试环境端口",
        "body": BODY_ENV,
        "payload": _payload(
            [
                _fact_data(
                    obj="7000",
                    valid_from="2026-04-01",
                    quote=BODY_ENV,
                    subject="星桥测试环境",
                )
            ]
        ),
    },
    "firefly/ff_touch.md": {
        "doc_id": "ff_touch",
        "title": "备用端口相接",
        "body": BODY_TOUCH,
        "payload": _payload(
            [
                _fact_data(
                    obj="6000",
                    valid_from="2026-07-01",
                    quote=BODY_TOUCH,
                    predicate="备用端口",
                )
            ]
        ),
    },
    "firefly/ff_badquote.md": {
        "doc_id": "ff_badquote",
        "title": "错误摘录",
        "body": BODY_BAD_QUOTE,
        "payload": _payload(
            [_fact_data(obj="9000", valid_from=None, quote="这句不在正文中。")]
        ),
    },
    "firefly/ff_coexist.md": {
        "doc_id": "ff_coexist",
        "title": "并存端口",
        "body": BODY_COEXIST,
        "payload": _payload([_fact_data(obj="8888", valid_from=None, quote=BODY_COEXIST)]),
    },
    "firefly/ff_dismiss.md": {
        "doc_id": "ff_dismiss",
        "title": "关闭端口",
        "body": BODY_DISMISS,
        "payload": _payload([_fact_data(obj="6666", valid_from=None, quote=BODY_DISMISS)]),
    },
    "firefly/ff_guard.md": {
        "doc_id": "ff_guard",
        "title": "预发环境端口",
        "body": BODY_PUBLIC_GUARD,
        "payload": _payload(
            [
                _fact_data(
                    obj="7100",
                    valid_from="2026-04-01",
                    quote=BODY_PUBLIC_GUARD,
                    subject="星桥预发环境",
                )
            ]
        ),
    },
    "plan/plan_private.md": {
        "doc_id": "plan_private",
        "title": "私有端口笔记",
        "body": f"{SENTINEL}\n自2026-04-01起，星桥生产环境的默认端口为7000。",
        "visibility": Visibility.PRIVATE,
        "source_type": SourceType.PLAN,
        "payload": _payload(
            [
                _fact_data(
                    obj="7000",
                    valid_from="2026-04-01",
                    quote="自2026-04-01起，星桥生产环境的默认端口为7000。",
                )
            ]
        ),
    },
    "firefly/ff_star.md": {
        "doc_id": "ff_star",
        "title": "星桥",
        "body": "星桥项目说明页。",
        "payload": _payload([]),
    },
}

PRIVATE_DOC = "plan/plan_private.md"


class MockClient:
    model_name = "mock-model"
    temperature = 0.1
    max_tokens = 512

    def __init__(self, responses: dict[str, dict]) -> None:
        self.responses = responses
        self.calls: list[dict] = []

    def extract(self, *, title: str, body: str, visibility: Visibility) -> ExtractionResponse:
        self.calls.append({"title": title, "body": body, "visibility": visibility})
        data = self.responses.get(title)
        if data is None:
            payload = ExtractionPayload(
                summary="", entities=(), wikilinks=(), facts=()
            )
        else:
            payload = ExtractionPayload(
                summary=data.get("summary", ""),
                entities=tuple(data.get("entities", ())),
                wikilinks=tuple(data.get("wikilinks", ())),
                facts=tuple(ExtractedFact(**item) for item in data.get("facts", ())),
            )
        return ExtractionResponse(
            payload=payload, prompt_tokens=13, completion_tokens=5, latency_ms=2
        )


class Harness:
    def __init__(self, tmp_path: Path, keys: list[str]) -> None:
        self.tmp = tmp_path
        self.vault = tmp_path / "vault"
        for rel in keys:
            self._write(rel, DOCS[rel])
        self.conn = init_db(tmp_path / "scope_a.db")
        self.embedder = FakeEmbedder()
        self.client = MockClient(
            {spec["title"]: spec.get("payload", {}) for spec in DOCS.values()}
        )

    def _write(self, rel: str, spec: dict) -> None:
        scope = "private" if spec.get("visibility") == Visibility.PRIVATE else "public"
        visibility = spec.get("visibility", Visibility.PUBLIC)
        source_type = spec.get("source_type", SourceType.FIREFLY)
        fm = VaultFrontmatter(
            id=spec["doc_id"],
            title=spec["title"],
            source_type=source_type,
            source_path=f"posts/{spec['doc_id']}.md",
            source_hash=compute_source_hash(spec["body"]),
            visibility=visibility,
            updated_at="2026-12-01",
            layer=VaultLayer.RAW,
        )
        path = self.vault / scope / "raw" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_vault_markdown(fm, spec["body"]), encoding="utf-8", newline="\n")

    def ingest(self, rel: str, *, scope: Scope = Scope.PUBLIC):
        return ingest_document(
            self.conn,
            rel,
            vault_root=self.vault,
            client=self.client,
            embedder=self.embedder,
            scope=scope,
        )

    def facts(self) -> dict[str, FactRecord]:
        return {
            row["fact_id"]: fact_from_row(row)
            for row in self.conn.execute("SELECT * FROM facts ORDER BY fact_id")
        }

    def fact_by_object(self, obj: str) -> FactRecord:
        matches = [fact for fact in self.facts().values() if fact.object == obj]
        assert len(matches) == 1, f"对象 {obj} 命中 {len(matches)} 条事实"
        return matches[0]

    def reviews(self, *, status: str | None = None) -> list[ReviewItem]:
        sql = "SELECT * FROM review_queue"
        params: tuple = ()
        if status is not None:
            sql += " WHERE status = ?"
            params = (status,)
        sql += " ORDER BY review_id"
        return [
            ReviewItem.model_validate(dict(row)) for row in self.conn.execute(sql, params)
        ]

    def pending(self) -> list[ReviewItem]:
        return list_review_queue(self.conn, scope=Scope.PUBLIC)

    def resolve(self, proposed: str, decisions: dict[str, Any], **kwargs: Any):
        return resolve_group(
            self.conn,
            proposed,
            decisions=decisions,
            vault_root=self.vault,
            embedder=self.embedder,
            **kwargs,
        )

    def close(self) -> None:
        self.conn.close()


@pytest.fixture()
def make_harness(tmp_path: Path):
    created: list[Harness] = []

    def factory(keys: list[str]) -> Harness:
        instance = Harness(tmp_path, keys)
        created.append(instance)
        return instance

    try:
        yield factory
    finally:
        for instance in created:
            instance.close()


def _raw_digests(vault: Path) -> dict[str, str]:
    """只统计 raw 真源文件集合与逐文件字节摘要。"""
    return {
        path.relative_to(vault).as_posix(): compute_bytes_hash(path.read_bytes())
        for path in sorted(vault.glob("*/raw/**/*.md"))
    }


def _log_text(harness: Harness) -> str:
    path = harness.vault / "public/log.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _wiki_text(harness: Harness, rel: str) -> str:
    return (harness.vault / "public/wiki" / rel).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. 标准变更、仅陈述、不同环境、区间相接、错误摘录、重放、批准
# ---------------------------------------------------------------------------


def test_standard_changes_and_sql_truth(make_harness) -> None:
    harness = make_harness(
        [
            "firefly/ff_star.md",
            "firefly/ff_f1.md",
            "firefly/ff_f2.md",
            "firefly/ff_statement.md",
            "firefly/ff_env.md",
            "firefly/ff_touch.md",
            "firefly/ff_badquote.md",
        ]
    )
    harness.ingest("firefly/ff_star.md")
    result = harness.ingest("firefly/ff_f1.md")
    assert result.action == "ingest"
    baseline = harness.fact_by_object("8080")
    assert baseline.status.value == "current"
    assert baseline.evidence_anchor == "L1-L1"
    assert baseline.source_doc_id == "ff_f1"

    # 变更样例：锚点 L2-L2、needs_review、一条 pending、旧事实不变。
    assert harness.ingest("firefly/ff_f2.md").action == "ingest"
    changed = harness.fact_by_object("9000")
    assert changed.evidence_anchor == "L2-L2"
    assert changed.status.value == "needs_review"
    assert changed.supersedes_id == baseline.fact_id
    assert harness.facts()[baseline.fact_id] == baseline
    pending = harness.pending()
    assert len(pending) == 1
    assert pending[0].conflict_type.value == "supersedes_candidate"
    assert pending[0].existing_fact_id == baseline.fact_id
    assert pending[0].proposed_fact_id == changed.fact_id

    wiki_f2 = _wiki_text(harness, "wiki_public_ff_f2.md")
    # `[[星桥|项目页]]` 在 ff_star 已入库时唯一解析为 doc_id。
    assert "待审候选" in wiki_f2 and "[[ff_star]]" in wiki_f2
    assert "[[星桥]]" not in wiki_f2
    log = _log_text(harness)
    assert "doc_id=ff_f2" in log and "`ingest`" in log

    # 人工批准：旧变 superseded 且 valid_to 取新 valid_from。
    harness.resolve(
        changed.fact_id,
        {pending[0].review_id: "accepted_supersede"},
    )
    facts = harness.facts()
    assert facts[baseline.fact_id].status.value == "superseded"
    assert facts[baseline.fact_id].valid_to == "2026-04-01"
    assert facts[changed.fact_id].status.value == "current"
    assert facts[changed.fact_id].supersedes_id == baseline.fact_id
    assert harness.reviews(status="accepted_supersede")
    assert harness.pending() == []

    # 仅陈述：两日期为 null，产生 contradiction。
    harness.ingest("firefly/ff_statement.md")
    statement = harness.fact_by_object("7777")
    assert statement.valid_from is None and statement.valid_to is None
    statement_review = harness.pending()
    assert len(statement_review) == 1
    assert statement_review[0].conflict_type.value == "contradiction"

    # 不同环境：主体不同，零审核项。
    reviews_before = len(harness.reviews())
    harness.ingest("firefly/ff_env.md")
    env_fact = harness.fact_by_object("7000")
    assert env_fact.status.value == "current"
    assert len(harness.reviews()) == reviews_before

    # 区间相接：旧终点等于新起点，确定分离。
    with harness.conn:
        harness.conn.execute(
            "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, "
            "visibility, source_doc_id, evidence_quote, valid_from, valid_to, status, "
            "confidence, extracted_by, created_at, updated_at) VALUES "
            "('fact_touch_old', '区间主题', '星桥生产环境', '备用端口', '5000', '旧值', "
            "'public', 'ff_f1', '旧摘录', '2025-01-01', '2026-07-01', 'current', 0.9, 'mock', "
            "'2026-12-01', '2026-12-01')"
        )
    reviews_before = len(harness.reviews())
    harness.ingest("firefly/ff_touch.md")
    touch_fact = harness.fact_by_object("6000")
    assert touch_fact.status.value == "current"
    assert touch_fact.supersedes_id is None
    assert len(harness.reviews()) == reviews_before

    # 错误摘录：整条拒绝，不写事实或审核。
    facts_before = harness.facts()
    bad = harness.ingest("firefly/ff_badquote.md")
    assert bad.action == "ingest" and bad.facts_extracted == 0
    assert harness.facts() == facts_before
    assert "quote_not_found:1" in _log_text(harness)

    # 重放：指纹不变，跳过且不重开审核。
    counts = (
        len(harness.facts()),
        len(harness.reviews()),
        len(harness.client.calls),
    )
    replay = harness.ingest("firefly/ff_f2.md")
    assert replay.action == "skip"
    assert (
        len(harness.facts()),
        len(harness.reviews()),
        len(harness.client.calls),
    ) == counts


# ---------------------------------------------------------------------------
# 2. 三代链、驳回、并存、关闭与删库恢复
# ---------------------------------------------------------------------------


def test_three_generation_decisions_and_restore(make_harness, tmp_path: Path) -> None:
    harness = make_harness(
        [
            "firefly/ff_star.md",
            "firefly/ff_f1.md",
            "firefly/ff_f2.md",
            "firefly/ff_f3.md",
            "firefly/ff_statement.md",
            "firefly/ff_coexist.md",
            "firefly/ff_dismiss.md",
        ]
    )
    harness.ingest("firefly/ff_star.md")
    harness.ingest("firefly/ff_f1.md")
    harness.ingest("firefly/ff_f2.md")
    first = harness.pending()[0]
    harness.resolve(first.proposed_fact_id, {first.review_id: "accepted_supersede"})

    harness.ingest("firefly/ff_f3.md")
    second = harness.pending()[0]
    harness.resolve(second.proposed_fact_id, {second.review_id: "accepted_supersede"})

    f1 = harness.fact_by_object("8080")
    f2 = harness.fact_by_object("9000")
    f3 = harness.fact_by_object("10000")
    chain = formal_chain(harness.conn, f3.fact_id, visibility="public")
    assert chain == [f3.fact_id, f2.fact_id, f1.fact_id]
    facts = harness.facts()
    assert facts[f1.fact_id].valid_to == "2026-04-01"
    assert facts[f2.fact_id].valid_to == "2026-06-01"
    assert facts[f3.fact_id].status.value == "current"

    # 驳回：新事实 retracted，旧事实不变，不形成正式边。
    harness.ingest("firefly/ff_statement.md")
    reject_review = harness.pending()[0]
    old_before = harness.facts()[reject_review.existing_fact_id]
    harness.resolve(
        reject_review.proposed_fact_id,
        {reject_review.review_id: "rejected_keep_old"},
    )
    rejected = harness.facts()[reject_review.proposed_fact_id]
    assert rejected.status.value == "retracted"
    assert rejected.supersedes_id is None
    assert harness.facts()[reject_review.existing_fact_id] == old_before

    # 并存：两者 current，新事实指针置空。
    harness.ingest("firefly/ff_coexist.md")
    coexist_review = harness.pending()[0]
    harness.resolve(
        coexist_review.proposed_fact_id,
        {coexist_review.review_id: "coexist"},
    )
    coexist_fact = harness.facts()[coexist_review.proposed_fact_id]
    assert coexist_fact.status.value == "current"
    assert coexist_fact.supersedes_id is None
    assert harness.facts()[coexist_review.existing_fact_id].status.value == "current"

    # 关闭：只关闭审核并写备注，事实保持 needs_review。
    harness.ingest("firefly/ff_dismiss.md")
    dismiss_group = harness.pending()
    assert len(dismiss_group) == 2
    proposed = {item.proposed_fact_id for item in dismiss_group}
    assert len(proposed) == 1
    dismiss_fact_id = proposed.pop()
    before_dismiss = harness.facts()[dismiss_fact_id]
    harness.resolve(
        dismiss_fact_id,
        {item.review_id: Decision("dismissed", "重复提出") for item in dismiss_group},
    )
    after_dismiss = harness.facts()[dismiss_fact_id]
    assert after_dismiss.status.value == "needs_review"
    assert after_dismiss.updated_at == before_dismiss.updated_at
    dismissed = harness.reviews(status="dismissed")
    assert len(dismissed) == 2
    assert {item.resolution_note for item in dismissed} == {"重复提出"}
    assert all(item.resolved_at for item in dismissed)

    # 失效链接与目录检查也应通过（存档页仍保留）。
    report = lint_vault(harness.conn, vault_root=harness.vault, scope=Scope.PUBLIC)
    assert [issue for issue in report.issues if issue.severity.value == "error"] == []

    expected_facts = harness.facts()
    expected_reviews = {item.review_id: item for item in harness.reviews()}

    # 关闭临时库 A，使用另一个空临时库 B：先按范围重建 pages/chunks/FTS/向量/图谱。
    restored = init_db(tmp_path / "scope_b.db")
    try:
        public_docs = [
            doc
            for doc in db.load_vault_documents(harness.vault)
            if doc.frontmatter.visibility == Visibility.PUBLIC
        ]
        for doc in public_docs:
            embedder_ops.sync_document(restored, doc, harness.embedder)
        targets = graph.build_target_index_from_db(restored, visibility="public")
        for doc in public_docs:
            graph.sync_document(restored, doc, targets=targets)

        calls_before = len(harness.client.calls)
        report_restore = wiki_store.restore_scope(
            restored, vault_root=harness.vault, scope="public"
        )
        assert len(harness.client.calls) == calls_before

        assert report_restore.facts == len(expected_facts)
        assert report_restore.reviews == len(expected_reviews)
        restored_facts = {
            row["fact_id"]: fact_from_row(row)
            for row in restored.execute("SELECT * FROM facts ORDER BY fact_id")
        }
        assert restored_facts == expected_facts
        restored_reviews = {
            row["review_id"]: ReviewItem.model_validate(dict(row))
            for row in restored.execute("SELECT * FROM review_queue ORDER BY review_id")
        }
        assert restored_reviews == expected_reviews
        for fact_id, fact in expected_facts.items():
            # 经历人工裁决后事实快照会更新，ID 仍绑定最初的不可变身份数组。
            assert fact_id.startswith("fact_") and len(fact_id) == len("fact_") + 64
            assert restored_facts[fact_id].evidence_quote == fact.evidence_quote
            assert restored_facts[fact_id].valid_from == fact.valid_from
            assert restored_facts[fact_id].valid_to == fact.valid_to
            assert restored_facts[fact_id].supersedes_id == fact.supersedes_id

        # 二次恢复不重复。
        again = wiki_store.restore_scope(restored, vault_root=harness.vault, scope="public")
        assert again.facts == report_restore.facts
        assert restored.execute("SELECT count(*) FROM facts").fetchone()[0] == len(
            expected_facts
        )
    finally:
        restored.close()


# ---------------------------------------------------------------------------
# 3. 跨范围隔离与 raw 字节不变
# ---------------------------------------------------------------------------


def test_scope_isolation_and_raw_bytes(make_harness) -> None:
    harness = make_harness(
        [
            "firefly/ff_star.md",
            "firefly/ff_f1.md",
            "firefly/ff_f2.md",
            "plan/plan_private.md",
            "firefly/ff_guard.md",
        ]
    )
    before = _raw_digests(harness.vault)

    harness.ingest("firefly/ff_star.md")
    harness.ingest("firefly/ff_f1.md")
    harness.ingest("firefly/ff_f2.md")
    pending = harness.pending()
    harness.resolve(pending[0].proposed_fact_id, {pending[0].review_id: "accepted_supersede"})

    private = harness.ingest(PRIVATE_DOC, scope=Scope.PRIVATE)
    assert private.visibility == Visibility.PRIVATE
    private_fact = harness.fact_by_object("7000")
    assert private_fact.visibility == Visibility.PRIVATE

    public_calls = len(
        [call for call in harness.client.calls if call["visibility"] == Visibility.PUBLIC]
    )
    guard = harness.ingest("firefly/ff_guard.md")
    assert guard.action == "ingest"
    assert guard.reviews_queued == 0
    public_calls_after = len(
        [call for call in harness.client.calls if call["visibility"] == Visibility.PUBLIC]
    )
    assert public_calls_after == public_calls + 1

    for call in harness.client.calls:
        if call["visibility"] == Visibility.PUBLIC:
            assert SENTINEL not in call["body"]
    for item in harness.reviews():
        assert item.existing_fact_id is not None
        assert item.existing_fact_id != private_fact.fact_id
        assert item.proposed_fact_id != private_fact.fact_id

    for path in (harness.vault / "public/wiki").glob("*.md"):
        assert SENTINEL not in path.read_text(encoding="utf-8")
    rows = harness.conn.execute(
        "SELECT evidence_quote FROM facts WHERE visibility = 'public'"
    ).fetchall()
    assert all(SENTINEL not in row["evidence_quote"] for row in rows)

    assert _raw_digests(harness.vault) == before


# ---------------------------------------------------------------------------
# 4. 重跑与故障注入
# ---------------------------------------------------------------------------


def test_rerun_and_fault_injection(make_harness, monkeypatch: pytest.MonkeyPatch) -> None:
    harness = make_harness(["firefly/ff_f1.md", "firefly/ff_f2.md"])
    harness.ingest("firefly/ff_f1.md")
    harness.ingest("firefly/ff_f2.md")
    log_before = _log_text(harness).encode("utf-8")
    vector_rows_before = {
        tuple(row)
        for row in harness.conn.execute("SELECT chunk_id, vec_rowid FROM chunk_vec_map")
    }
    embedded_before = {
        tuple(row)
        for row in harness.conn.execute("SELECT chunk_id, embedded_at FROM chunks ORDER BY chunk_id")
    }
    facts_before = harness.facts()
    calls_before = len(harness.client.calls)

    rerun = harness.ingest("firefly/ff_f1.md")
    assert rerun.action == "skip"
    assert harness.facts() == facts_before
    assert len(harness.client.calls) == calls_before
    assert {
        tuple(row)
        for row in harness.conn.execute("SELECT chunk_id, vec_rowid FROM chunk_vec_map")
    } == vector_rows_before
    assert {
        tuple(row)
        for row in harness.conn.execute("SELECT chunk_id, embedded_at FROM chunks ORDER BY chunk_id")
    } == embedded_before
    log_after = _log_text(harness).encode("utf-8")
    assert log_after.startswith(log_before)

    # 写失败：真源写入被拒绝时不得落任何事实或审核。
    bad_spec = {
        "doc_id": "ff_writefail",
        "title": "写失败样例",
        "body": "星桥生产环境的默认端口为1234。",
    }
    harness._write("firefly/ff_writefail.md", bad_spec)
    harness.client.responses["写失败样例"] = _payload(
        [_fact_data(obj="1234", valid_from=None, quote=bad_spec["body"])]
    )

    real_write = wiki_store._atomic_write_bytes

    def deny_wiki_write(path: Path, data: bytes) -> bytes | None:
        if path.name == "wiki_public_ff_writefail.md":
            raise OSError("injected write failure")
        return real_write(path, data)

    monkeypatch.setattr(wiki_store, "_atomic_write_bytes", deny_wiki_write)
    failed = harness.ingest("firefly/ff_writefail.md")
    assert failed.action == "error"
    assert failed.error in {"OSError", "wiki_write_failed"}
    assert harness.facts() == facts_before
    assert not (harness.vault / "public/wiki/wiki_public_ff_writefail.md").exists()
    monkeypatch.setattr(wiki_store, "_atomic_write_bytes", real_write)
    retry = harness.ingest("firefly/ff_writefail.md")
    assert retry.action == "ingest"

    # 索引失败：真源与事实已落盘，返回 error；下次运行零重复恢复。
    index_spec = {
        "doc_id": "ff_indexfail",
        "title": "索引失败样例",
        "body": "星桥生产环境的默认端口为4321。",
    }
    harness._write("firefly/ff_indexfail.md", index_spec)
    harness.client.responses["索引失败样例"] = _payload(
        [_fact_data(obj="4321", valid_from=None, quote=index_spec["body"])]
    )
    real_sync = embedder_ops.sync_document

    def deny_sync(*args: Any, **kwargs: Any):
        raise EmbeddingError("injected index failure")

    monkeypatch.setattr(embedder_ops, "sync_document", deny_sync)
    broken = harness.ingest("firefly/ff_indexfail.md")
    assert broken.action == "error"
    assert broken.error == "embedding_failed"
    assert (harness.vault / "public/wiki/wiki_public_ff_indexfail.md").is_file()
    calls_after_failure = len(harness.client.calls)
    monkeypatch.setattr(embedder_ops, "sync_document", real_sync)

    recovered = harness.ingest("firefly/ff_indexfail.md")
    assert recovered.action in {"update", "skip"}
    assert len(harness.client.calls) == calls_after_failure
    rows = harness.conn.execute(
        "SELECT count(*) FROM facts WHERE source_doc_id = 'ff_indexfail'"
    ).fetchone()[0]
    assert rows == 1
    summary = lint_vault(harness.conn, vault_root=harness.vault, scope=Scope.PUBLIC)
    assert [issue for issue in summary.issues if issue.rule.value == "index_drift"] == []


def test_cycle_approval_is_rejected(make_harness) -> None:
    harness = make_harness(["firefly/ff_f1.md"])
    harness.ingest("firefly/ff_f1.md")
    seed = next(iter(harness.facts().values()))
    with harness.conn:
        harness.conn.execute(
            "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, "
            "visibility, source_doc_id, evidence_quote, valid_from, status, supersedes_id, "
            "confidence, extracted_by, created_at, updated_at) VALUES "
            "('fact_cycle_new', '环主题', '星桥生产环境', '默认端口', '9000', '环值', 'public', "
            "'ff_f1', '环摘录', '2026-04-01', 'needs_review', ?, 0.9, 'mock', "
            "'2026-12-01', '2026-12-01')",
            (seed.fact_id,),
        )
        harness.conn.execute(
            "UPDATE facts SET supersedes_id = 'fact_cycle_new' WHERE fact_id = ?",
            (seed.fact_id,),
        )
        harness.conn.execute(
            "INSERT INTO review_queue (review_id, visibility, topic, conflict_type, "
            "existing_fact_id, proposed_fact_id, reason, status, created_at) VALUES "
            "('review_cycle', 'public', '环主题', 'supersedes_candidate', ?, "
            "'fact_cycle_new', 'explicit_change', 'pending', '2026-12-01')",
            (seed.fact_id,),
        )
    facts_before = harness.facts()
    wiki_before = _wiki_text(harness, "wiki_public_ff_f1.md")

    with pytest.raises(ReviewError, match="cycle_detected"):
        harness.resolve("fact_cycle_new", {"review_cycle": "accepted_supersede"})

    assert harness.facts() == facts_before
    assert _wiki_text(harness, "wiki_public_ff_f1.md") == wiki_before


def test_reextract_unmentioned_history_survives_rebuild(make_harness, tmp_path: Path) -> None:
    harness = make_harness(["firefly/ff_star.md", "firefly/ff_f1.md", "firefly/ff_f2.md"])
    harness.ingest("firefly/ff_star.md")
    harness.ingest("firefly/ff_f1.md")
    harness.ingest("firefly/ff_f2.md")
    pending = harness.pending()
    assert len(pending) == 1

    baseline = harness.fact_by_object("8080")
    # 正文保留原摘录，但本次抽取不再提到它：历史事实必须原样留存。
    harness._write(
        "firefly/ff_f1.md",
        {**DOCS["firefly/ff_f1.md"], "body": BODY_F1 + "\n补充说明：端口维持不变。"},
    )
    harness.client.responses["星桥网络基线"] = _payload([])
    assert harness.ingest("firefly/ff_f1.md").action == "update"

    assert baseline.fact_id in harness.facts()
    snapshot = wiki_store.load_snapshot_for_raw(
        "ff_f1", vault_root=harness.vault, scope=Visibility.PUBLIC
    )
    assert snapshot is not None
    assert [entry.fact.fact_id for entry in snapshot.facts] == [baseline.fact_id]
    assert "unmentioned=1" in _log_text(harness)

    calls = len(harness.client.calls)
    assert harness.ingest("firefly/ff_f1.md").action == "skip"
    assert len(harness.client.calls) == calls

    expected_facts = harness.facts()
    expected_reviews = {item.review_id: item for item in harness.reviews()}
    assert baseline.fact_id in expected_facts

    restored = init_db(tmp_path / "scope_history.db")
    try:
        public_docs = [
            doc
            for doc in db.load_vault_documents(harness.vault)
            if doc.frontmatter.visibility == Visibility.PUBLIC
        ]
        for doc in public_docs:
            embedder_ops.sync_document(restored, doc, harness.embedder)
        targets = graph.build_target_index_from_db(restored, visibility="public")
        for doc in public_docs:
            graph.sync_document(restored, doc, targets=targets)

        calls_before = len(harness.client.calls)
        report = wiki_store.restore_scope(restored, vault_root=harness.vault, scope="public")
        assert len(harness.client.calls) == calls_before
        assert report.facts == len(expected_facts)

        restored_facts = {
            row["fact_id"]: fact_from_row(row)
            for row in restored.execute("SELECT * FROM facts ORDER BY fact_id")
        }
        restored_reviews = {
            row["review_id"]: ReviewItem.model_validate(dict(row))
            for row in restored.execute("SELECT * FROM review_queue ORDER BY review_id")
        }
        assert restored_facts == expected_facts
        assert restored_reviews == expected_reviews
        assert restored_facts[baseline.fact_id].evidence_anchor == baseline.evidence_anchor
    finally:
        restored.close()


def test_source_drift_keeps_truth_untouched(make_harness) -> None:
    harness = make_harness(["firefly/ff_f1.md"])
    harness.ingest("firefly/ff_f1.md")
    facts_before = harness.facts()
    wiki_before = _wiki_text(harness, "wiki_public_ff_f1.md")

    harness._write(
        "firefly/ff_f1.md",
        {**DOCS["firefly/ff_f1.md"], "body": "端口配置整段重写，原句已删除。"},
    )
    harness.client.responses["星桥网络基线"] = _payload([])
    result = harness.ingest("firefly/ff_f1.md")

    assert result.action == "error"
    assert result.error == "source_drift"
    assert harness.facts() == facts_before
    assert _wiki_text(harness, "wiki_public_ff_f1.md") == wiki_before
    assert harness.reviews() == []


def test_sql_fact_ids_and_review_ids_are_stable(make_harness) -> None:
    harness = make_harness(["firefly/ff_f1.md", "firefly/ff_f2.md"])
    harness.ingest("firefly/ff_f1.md")
    fact = harness.fact_by_object("8080")
    assert fact.fact_id == make_fact_id("ff_f1", fact)
    assert fact.fact_id.startswith("fact_")
    assert len(fact.fact_id) == len("fact_") + 64
    for review in harness.reviews():
        assert review.review_id.startswith("review_")
        assert len(review.review_id) == len("review_") + 64
        assert isinstance(review, ReviewItem)
    digests = {
        hashlib.sha256(row["fact_id"].encode()).hexdigest()
        for row in harness.conn.execute("SELECT fact_id FROM facts")
    }
    assert digests
