"""M3.3-D 编译主流程离线单测：单篇/批量、指纹跳过、冲突、范围隔离与 CLI。"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from second_brain.core import wiki_store
from second_brain.core.ingest import (
    IngestError,
    ingest_batch,
    ingest_document,
    main,
    preflight,
    resolve_raw_path,
)
from second_brain.core.temporal import fact_from_row
from second_brain.index import db, fts, graph
from second_brain.index.db import init_db
from second_brain.index.embedder import FakeEmbedder, search_chunks_by_vector
from second_brain.llm.client import (
    ExtractedFact,
    ExtractionPayload,
    ExtractionResponse,
    LLMClient,
    LLMResponseError,
)
from second_brain.models import (
    IngestResult,
    Scope,
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    render_vault_markdown,
)

BODY_BETA = "自2026-01-01起，星桥生产环境的默认端口为8080。"
BODY_ALPHA = "参见[[ff_gamma|项目页]]。\n自2026-04-01起，星桥生产环境的默认端口由8080改为9000。"
BODY_GAMMA = "项目说明页。\n标签：星桥。"
QUOTE_BETA = "自2026-01-01起，星桥生产环境的默认端口为8080。"
QUOTE_ALPHA = "自2026-04-01起，星桥生产环境的默认端口由8080改为9000。"


class MockClient:
    """离线 mock：按标题返回抽取结果，并记录每次调用。"""

    model_name = "mock-model"
    temperature = 0.1
    max_tokens = 512

    def __init__(self, responses: dict[str, dict] | None = None) -> None:
        self.responses = responses or {}
        self.calls: list[dict] = []
        self.error: Exception | None = None
        self.extra_body: dict | None = None

    def extract(self, *, title: str, body: str, visibility: Visibility) -> ExtractionResponse:
        self.calls.append({"title": title, "body": body, "visibility": visibility})
        if self.error is not None:
            raise self.error
        data = self.responses.get(title)
        if data is None:
            raise AssertionError(f"mock 没有为标题准备响应：{title}")
        payload = ExtractionPayload(
            summary=data.get("summary", ""),
            entities=tuple(data.get("entities", ())),
            wikilinks=tuple(data.get("wikilinks", ())),
            facts=tuple(ExtractedFact(**item) for item in data.get("facts", ())),
        )
        return ExtractionResponse(
            payload=payload, prompt_tokens=11, completion_tokens=7, latency_ms=5
        )


def _payload_fact(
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
        "confidence": 0.9,
    }


def _beta_payload() -> dict:
    return {
        "summary": "星桥生产环境端口为8080。",
        "entities": ["星桥"],
        "wikilinks": [],
        "facts": [_payload_fact(obj="8080", valid_from="2026-01-01", quote=QUOTE_BETA)],
    }


def _alpha_payload() -> dict:
    return {
        "summary": "星桥生产环境端口改为9000。",
        "entities": ["星桥"],
        "wikilinks": ["ff_gamma"],
        "facts": [_payload_fact(obj="9000", valid_from="2026-04-01", quote=QUOTE_ALPHA)],
    }


def _gamma_payload() -> dict:
    return {"summary": "星桥项目说明页。", "entities": ["星桥"], "wikilinks": [], "facts": []}


def _write_raw(
    vault: Path,
    rel: str,
    *,
    doc_id: str,
    title: str,
    body: str,
    visibility: Visibility = Visibility.PUBLIC,
    source_type: SourceType = SourceType.FIREFLY,
) -> Path:
    fm = VaultFrontmatter(
        id=doc_id,
        title=title,
        source_type=source_type,
        source_path=f"posts/{doc_id}.md",
        source_hash=compute_source_hash(body),
        visibility=visibility,
        updated_at="2026-12-01",
        layer=VaultLayer.RAW,
    )
    path = vault / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_vault_markdown(fm, body), encoding="utf-8", newline="\n")
    return path


@pytest.fixture()
def workspace(tmp_path: Path):
    vault = tmp_path / "vault"
    _write_raw(
        vault,
        "public/raw/firefly/ff_beta.md",
        doc_id="ff_beta",
        title="星桥网络旧版",
        body=BODY_BETA,
    )
    _write_raw(
        vault,
        "public/raw/firefly/ff_alpha.md",
        doc_id="ff_alpha",
        title="星桥网络",
        body=BODY_ALPHA,
    )
    _write_raw(
        vault,
        "public/raw/firefly/ff_gamma.md",
        doc_id="ff_gamma",
        title="星桥项目页",
        body=BODY_GAMMA,
    )
    conn = init_db(tmp_path / "brain.db")
    embedder = FakeEmbedder()
    client = MockClient(
        {
            "星桥网络旧版": _beta_payload(),
            "星桥网络": _alpha_payload(),
            "星桥项目页": _gamma_payload(),
        }
    )
    try:
        yield {
            "vault": vault,
            "conn": conn,
            "embedder": embedder,
            "client": client,
            "tmp": tmp_path,
        }
    finally:
        conn.close()


def _run(ws, rel: str) -> IngestResult:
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


def _reviews(conn) -> list:
    return conn.execute(
        "SELECT review_id, conflict_type, status, proposed_fact_id, existing_fact_id, topic "
        "FROM review_queue ORDER BY review_id"
    ).fetchall()


def _insert_fact(
    conn,
    fact_id: str,
    *,
    source: str,
    obj: str,
    valid_from: str | None = None,
    valid_to: str | None = None,
) -> None:
    """直接写入一条现行事实，用于构造多旧值场景。"""
    conn.execute(
        "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, visibility, "
        "source_doc_id, evidence_quote, evidence_anchor, valid_from, valid_to, status, "
        "confidence, extracted_by, created_at, updated_at) "
        "VALUES (?, '星桥网络', '星桥生产环境', '默认端口', ?, ?, 'public', ?, ?, '', ?, ?, "
        "'current', 0.9, 'mock', '2026-12-01', '2026-12-01')",
        (
            fact_id,
            obj,
            f"星桥生产环境的默认端口为{obj}。",
            source,
            f"默认端口为{obj}。",
            valid_from,
            valid_to,
        ),
    )
    conn.commit()


# ---------------------------------------------------------------------------
# 单篇、空事实与部分拒绝
# ---------------------------------------------------------------------------


def test_single_document_ingest_writes_truth_and_indexes(workspace) -> None:
    ws = workspace
    raw_before = (ws["vault"] / "public/raw/firefly/ff_beta.md").read_bytes()
    result = _run(ws, "firefly/ff_beta.md")

    assert result.action == "ingest"
    assert result.visibility == Visibility.PUBLIC
    assert result.facts_extracted == 1
    assert result.wiki_path == "public/wiki/wiki_public_ff_beta.md"

    wiki_path = ws["vault"] / "public/wiki/wiki_public_ff_beta.md"
    assert wiki_path.is_file()
    doc = db.load_vault_document(wiki_path, vault_root=ws["vault"])
    assert doc.frontmatter.source_type == SourceType.WIKI
    assert doc.frontmatter.layer == VaultLayer.WIKI
    assert doc.frontmatter.summary == "星桥生产环境端口为8080。"
    assert doc.frontmatter.entities == ["星桥"]
    assert "## 摘要" in doc.body and "## 主张" in doc.body

    facts = _facts(ws["conn"])
    assert len(facts) == 1
    fact = next(iter(facts.values()))
    assert fact.status.value == "current"
    assert fact.supersedes_id is None
    assert fact.valid_from == "2026-01-01"
    assert fact.evidence_anchor == "L1-L1"

    pages = {
        row["doc_id"] for row in ws["conn"].execute("SELECT doc_id FROM pages ORDER BY doc_id")
    }
    assert {"ff_beta", "wiki_public_ff_beta"} <= pages
    chunks = ws["conn"].execute(
        "SELECT count(*) FROM chunks WHERE doc_id = 'wiki_public_ff_beta'"
    ).fetchone()[0]
    assert chunks > 0
    vectors = ws["conn"].execute(
        "SELECT count(*) FROM chunk_vec_map WHERE doc_id = 'wiki_public_ff_beta'"
    ).fetchone()[0]
    assert vectors == chunks

    log = (ws["vault"] / "public/log.md").read_text(encoding="utf-8")
    assert "`ingest`" in log and "doc_id=ff_beta" in log
    index_md = (ws["vault"] / "public/index.md").read_text(encoding="utf-8")
    assert "wiki_public_ff_beta" in index_md and "ff_beta" in index_md

    rows = ws["conn"].execute("SELECT action, status, prompt_tokens FROM ingest_log").fetchall()
    assert [tuple(row) for row in rows] == [("ingest", "ok", 11)]
    assert (ws["vault"] / "public/raw/firefly/ff_beta.md").read_bytes() == raw_before

    # FTS 与向量都能查到生成页。
    hits = fts.search_pages(ws["conn"], "端口", scope=Scope.PUBLIC)
    assert any(hit["doc_id"] == "wiki_public_ff_beta" for hit in hits)
    vector_hits = search_chunks_by_vector(
        ws["conn"], ws["embedder"], "默认端口", scope=Scope.PUBLIC
    )
    assert vector_hits


def test_empty_facts_is_success(workspace) -> None:
    result = _run(workspace, "firefly/ff_gamma.md")
    assert result.action == "ingest"
    assert result.facts_extracted == 0
    assert _facts(workspace["conn"]) == {}
    assert _reviews(workspace["conn"]) == []
    doc = db.load_vault_document(
        workspace["vault"] / "public/wiki/wiki_public_ff_gamma.md", vault_root=workspace["vault"]
    )
    assert "（本篇未抽取到原子事实）" in doc.body


def test_partial_rejection_keeps_other_facts(workspace) -> None:
    ws = workspace
    ws["client"].responses["星桥项目页"] = {
        "summary": "混合结果。",
        "entities": [],
        "wikilinks": [],
        "facts": [
            _payload_fact(obj="9000", valid_from=None, quote="标签：星桥。"),
            _payload_fact(obj="7000", valid_from=None, quote="原文中不存在这句话。"),
        ],
    }
    result = _run(ws, "firefly/ff_gamma.md")

    assert result.action == "ingest"
    assert result.facts_extracted == 1
    facts = _facts(ws["conn"])
    assert len(facts) == 1
    assert next(iter(facts.values())).object == "9000"
    log = (ws["vault"] / "public/log.md").read_text(encoding="utf-8")
    assert "rejected=" in log and "quote_not_found:1" in log


# ---------------------------------------------------------------------------
# 冲突与审核
# ---------------------------------------------------------------------------


def test_same_document_conflict_is_queued(workspace) -> None:
    ws = workspace
    ws["client"].responses["星桥项目页"] = {
        "summary": "同篇冲突。",
        "entities": [],
        "wikilinks": [],
        "facts": [
            _payload_fact(obj="8080", valid_from=None, quote=BODY_GAMMA.splitlines()[0]),
            _payload_fact(obj="9000", valid_from=None, quote="标签：星桥。"),
        ],
    }
    _run(ws, "firefly/ff_gamma.md")

    facts = sorted(_facts(ws["conn"]).values(), key=lambda item: item.fact_id)
    assert [fact.status.value for fact in facts] == ["current", "needs_review"]
    reviews = _reviews(ws["conn"])
    assert len(reviews) == 1
    assert reviews[0]["conflict_type"] == "contradiction"
    assert reviews[0]["status"] == "pending"
    assert reviews[0]["proposed_fact_id"] == facts[1].fact_id
    assert facts[1].supersedes_id == facts[0].fact_id


def test_contract_sample_supersedes_candidate(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    _run(ws, "firefly/ff_alpha.md")

    facts = sorted(_facts(ws["conn"]).values(), key=lambda item: item.created_at)
    by_object = {fact.object: fact for fact in facts}
    assert by_object["8080"].status.value == "current"
    assert by_object["9000"].status.value == "needs_review"
    reviews = _reviews(ws["conn"])
    assert len(reviews) == 1
    assert reviews[0]["conflict_type"] == "supersedes_candidate"
    assert reviews[0]["proposed_fact_id"] == by_object["9000"].fact_id
    assert reviews[0]["existing_fact_id"] == by_object["8080"].fact_id
    assert by_object["9000"].supersedes_id == by_object["8080"].fact_id

    wiki = db.load_vault_document(
        ws["vault"] / "public/wiki/wiki_public_ff_alpha.md", vault_root=ws["vault"]
    )
    assert wiki.frontmatter.status.value == "needs_review"
    assert "待审候选" in wiki.body


def test_multiple_old_values_queue_all_pairs(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    _insert_fact(ws["conn"], "fact_old_second", source="ff_beta", obj="7000")
    ws["client"].responses["星桥网络"] = {
        "summary": "新值。",
        "entities": [],
        "wikilinks": [],
        "facts": [_payload_fact(obj="9000", valid_from=None, quote=QUOTE_ALPHA)],
    }
    _run(ws, "firefly/ff_alpha.md")

    reviews = _reviews(ws["conn"])
    assert len(reviews) == 2
    assert {row["status"] for row in reviews} == {"pending"}
    old_ids = sorted(row["existing_fact_id"] for row in reviews)
    proposed = {row["proposed_fact_id"] for row in reviews}
    assert len(proposed) == 1
    new_fact = _facts(ws["conn"])[proposed.pop()]
    assert new_fact.status.value == "needs_review"
    assert new_fact.supersedes_id == old_ids[0]
    assert new_fact.supersedes_id == min(old_ids)


# ---------------------------------------------------------------------------
# 幂等、指纹与恢复
# ---------------------------------------------------------------------------


def test_rerun_with_unchanged_fingerprint_skips_without_llm(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    calls_after_first = len(ws["client"].calls)
    facts_before = _facts(ws["conn"])
    wiki_before = (ws["vault"] / "public/wiki/wiki_public_ff_beta.md").read_bytes()
    log_before = (ws["vault"] / "public/log.md").read_bytes()

    second = _run(ws, "firefly/ff_beta.md")

    assert second.action == "skip"
    assert len(ws["client"].calls) == calls_after_first
    assert _facts(ws["conn"]) == facts_before
    assert (ws["vault"] / "public/wiki/wiki_public_ff_beta.md").read_bytes() == wiki_before
    log_after = (ws["vault"] / "public/log.md").read_bytes()
    assert log_after.startswith(log_before)
    actions = [row[0] for row in ws["conn"].execute("SELECT action FROM ingest_log ORDER BY rowid")]
    assert actions == ["ingest", "skip"]


def test_body_change_reextracts_and_keeps_unmentioned_history(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    old_fact = next(iter(_facts(ws["conn"]).values()))

    new_body = BODY_BETA + "\n新增说明：默认端口保持不变。"
    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_beta.md",
        doc_id="ff_beta",
        title="星桥网络旧版",
        body=new_body,
    )
    ws["client"].responses["星桥网络旧版"] = {
        "summary": "更新后的摘要。",
        "entities": ["星桥"],
        "wikilinks": [],
        "facts": [],
    }
    result = _run(ws, "firefly/ff_beta.md")

    assert result.action == "update"
    assert result.facts_extracted == 0
    assert _facts(ws["conn"]) == {old_fact.fact_id: old_fact}
    log = (ws["vault"] / "public/log.md").read_text(encoding="utf-8")
    assert "unmentioned=1" in log


def test_lost_database_is_recovered_without_llm(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    calls_after_first = len(ws["client"].calls)
    facts_before = _facts(ws["conn"])
    with ws["conn"]:
        ws["conn"].execute("DELETE FROM facts")

    result = _run(ws, "firefly/ff_beta.md")

    assert result.action == "skip"
    assert len(ws["client"].calls) == calls_after_first
    assert _facts(ws["conn"]) == facts_before


def test_llm_failure_keeps_previous_artifacts(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    wiki_path = ws["vault"] / "public/wiki/wiki_public_ff_beta.md"
    wiki_before = wiki_path.read_bytes()
    facts_before = _facts(ws["conn"])

    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_beta.md",
        doc_id="ff_beta",
        title="星桥网络旧版",
        body=BODY_BETA + "\n补充一句。",
    )
    ws["client"].error = LLMResponseError("truncated_response")
    result = _run(ws, "firefly/ff_beta.md")

    assert result.action == "error"
    assert result.error == "LLMResponseError:truncated_response"
    assert wiki_path.read_bytes() == wiki_before
    assert _facts(ws["conn"]) == facts_before


# ---------------------------------------------------------------------------
# 双链、范围隔离与批量
# ---------------------------------------------------------------------------


def test_late_target_link_is_re_resolved(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    _run(ws, "firefly/ff_alpha.md")
    link = ws["conn"].execute(
        "SELECT dst_doc_id, is_resolved, raw_target FROM links "
        "WHERE src_doc_id = 'wiki_public_ff_alpha' AND link_type = 'wikilink'"
    ).fetchone()
    assert (link["dst_doc_id"], link["is_resolved"]) == (None, 0)
    assert link["raw_target"] == "ff_gamma"

    _run(ws, "firefly/ff_gamma.md")
    resolved = ws["conn"].execute(
        "SELECT dst_doc_id, is_resolved FROM links "
        "WHERE src_doc_id = 'wiki_public_ff_alpha' AND link_type = 'wikilink'"
    ).fetchone()
    assert (resolved["dst_doc_id"], resolved["is_resolved"]) == ("ff_gamma", 1)
    neighbors = graph.get_neighbors(ws["conn"], "wiki_public_ff_alpha", depth=1)
    assert [hit["doc_id"] for hit in neighbors] == ["ff_gamma"]


def test_private_sentinel_is_never_read_or_sent(workspace) -> None:
    ws = workspace
    sentinel = "PRIVATE-SENTINEL-绝密"
    _write_raw(
        ws["vault"],
        "private/raw/plan/plan_demo.md",
        doc_id="plan_demo",
        title="私有计划",
        body=f"{sentinel}\n星桥生产环境的默认端口为7000。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    with ws["conn"]:
        db.index_vault(ws["conn"], ws["vault"])
        ws["conn"].execute(
            "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, "
            "visibility, source_doc_id, evidence_quote, created_at, updated_at) "
            "VALUES ('fact_private', '星桥网络', '星桥生产环境', '默认端口', '7000', '私有事实', "
            "'private', 'plan_demo', '私有摘录', '2026-12-01', '2026-12-01')"
        )

    _run(ws, "firefly/ff_alpha.md")

    assert _reviews(ws["conn"]) == []
    new_fact = next(fact for fact in _facts(ws["conn"]).values() if fact.object == "9000")
    assert new_fact.status.value == "current"
    for call in ws["client"].calls:
        assert sentinel not in call["body"]
        assert call["visibility"] == Visibility.PUBLIC


def test_batch_dedupes_and_keeps_independent_results(workspace) -> None:
    ws = workspace
    results = ingest_batch(
        ws["conn"],
        ["firefly/ff_beta.md", "firefly/ff_beta.md", "firefly/missing.md"],
        vault_root=ws["vault"],
        client=ws["client"],
        embedder=ws["embedder"],
        scope=Scope.PUBLIC,
    )
    assert [result.action for result in results] == ["ingest", "error"]
    assert results[1].error in {"not_a_markdown_file", "invalid_path"}
    assert len(ws["client"].calls) == 1


def test_path_traversal_is_rejected(workspace) -> None:
    ws = workspace
    for bad in ("../outside.md", "/abs/path.md", "firefly/../../escape.md", "C:/x.md"):
        with pytest.raises(IngestError):
            resolve_raw_path(ws["vault"], Scope.PUBLIC, bad)
        result = _run(ws, bad)
        assert result.action == "error"
        assert result.error in {"invalid_path", "path_escape", "not_a_markdown_file"}


def test_all_scope_is_rejected(workspace) -> None:
    ws = workspace
    result = ingest_document(
        ws["conn"],
        "firefly/ff_beta.md",
        vault_root=ws["vault"],
        client=ws["client"],
        embedder=ws["embedder"],
        scope=Scope.ALL,
    )
    assert result.action == "error"
    assert result.error == "scope_all_rejected"
    assert ws["client"].calls == []


def test_source_hash_mismatch_is_rejected(workspace) -> None:
    ws = workspace
    path = ws["vault"] / "public/raw/firefly/ff_beta.md"
    path.write_text(path.read_text(encoding="utf-8") + "\n篡改正文。", encoding="utf-8")

    result = _run(ws, "firefly/ff_beta.md")
    assert result.action == "error"
    assert result.error == "source_hash_mismatch"
    assert ws["client"].calls == []


def test_index_and_log_do_not_lose_previous_pages(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    _run(ws, "firefly/ff_gamma.md")
    index_md = (ws["vault"] / "public/index.md").read_text(encoding="utf-8")
    assert "ff_beta" in index_md and "ff_gamma" in index_md
    log = (ws["vault"] / "public/log.md").read_text(encoding="utf-8")
    assert log.count("doc_id=ff_beta") == 1 and log.count("doc_id=ff_gamma") == 1


# ---------------------------------------------------------------------------
# dry-run 与 CLI
# ---------------------------------------------------------------------------


def test_preflight_has_zero_side_effects(workspace) -> None:
    ws = workspace
    entries = preflight(
        ["firefly/ff_beta.md", "firefly/missing.md"],
        vault_root=ws["vault"],
        scope=Scope.PUBLIC,
    )
    assert entries[0].doc_id == "ff_beta" and entries[0].error is None
    assert entries[1].error is not None
    assert not (ws["vault"] / "public/wiki").exists()
    assert not (ws["vault"] / "public/index.md").exists()
    assert ws["client"].calls == []


def test_cli_help_and_argument_rules(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as help_info:
        main(["--help"])
    assert help_info.value.code == 0
    assert main(["--scope", "public"]) == 2
    assert main(["--scope", "public", "--path", "a.md", "--all-raw"]) == 2


def test_cli_dry_run_uses_config_without_creating_database(
    workspace, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = workspace
    db_path = tmp_path / "cli" / "brain.db"
    config_path = tmp_path / "config.toml"
    config_path.write_text(
        "[paths]\n"
        f'vault_dir = "{ws["vault"].as_posix()}"\n'
        f'db_path = "{db_path.as_posix()}"\n',
        encoding="utf-8",
    )
    monkeypatch.setenv("SB_CONFIG_PATH", str(config_path))

    code = main(["--scope", "public", "--all-raw", "--dry-run"])
    assert code == 0
    assert not db_path.exists()
    assert not (ws["vault"] / "public/wiki").exists()

    code_bad = main(["--scope", "public", "--path", "../escape.md", "--dry-run"])
    assert code_bad == 1


# ---------------------------------------------------------------------------
# R2 回修回归：多旧值配对、重抽保留、来源漂移、指纹与双链
# ---------------------------------------------------------------------------


def test_mixed_old_facts_only_queue_real_conflict(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    _insert_fact(
        ws["conn"],
        "fact_old_gap",
        source="ff_beta",
        obj="7000",
        valid_from="2025-01-01",
        valid_to="2026-03-01",
    )
    _run(ws, "firefly/ff_alpha.md")

    baseline = next(fact for fact in _facts(ws["conn"]).values() if fact.object == "8080")
    reviews = _reviews(ws["conn"])
    # 区间确定分离的旧值不建候选；新事实仍为 needs_review 并只用真实冲突对建审核项。
    assert len(reviews) == 1
    assert reviews[0]["conflict_type"] == "supersedes_candidate"
    assert reviews[0]["existing_fact_id"] == baseline.fact_id


def test_mixed_old_facts_keep_each_pair_type(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    _insert_fact(ws["conn"], "fact_old_7000", source="ff_beta", obj="7000")
    _run(ws, "firefly/ff_alpha.md")

    baseline = next(fact for fact in _facts(ws["conn"]).values() if fact.object == "8080")
    reviews = _reviews(ws["conn"])
    assert len(reviews) == 2
    # 每条审核项的 conflict_type 必须与自己的旧事实一一对应，不得串值。
    assert {row["existing_fact_id"]: row["conflict_type"] for row in reviews} == {
        baseline.fact_id: "supersedes_candidate",
        "fact_old_7000": "contradiction",
    }
    proposed = {row["proposed_fact_id"] for row in reviews}
    assert len(proposed) == 1
    new_fact = _facts(ws["conn"])[proposed.pop()]
    assert new_fact.status.value == "needs_review"
    assert new_fact.supersedes_id == min(baseline.fact_id, "fact_old_7000")


def test_reextract_keeps_unmentioned_history_across_rebuild(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    old_fact = next(iter(_facts(ws["conn"]).values()))

    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_beta.md",
        doc_id="ff_beta",
        title="星桥网络旧版",
        body=BODY_BETA + "\n补充一句说明。",
    )
    ws["client"].responses["星桥网络旧版"] = {
        "summary": "重抽后未提到旧主张。",
        "entities": [],
        "wikilinks": [],
        "facts": [],
    }
    assert _run(ws, "firefly/ff_beta.md").action == "update"

    snapshot = wiki_store.load_snapshot_for_raw(
        "ff_beta", vault_root=ws["vault"], scope=Visibility.PUBLIC
    )
    assert snapshot is not None
    assert [entry.fact.fact_id for entry in snapshot.facts] == [old_fact.fact_id]
    log = (ws["vault"] / "public/log.md").read_text(encoding="utf-8")
    assert "unmentioned=1" in log

    calls = len(ws["client"].calls)
    assert _run(ws, "firefly/ff_beta.md").action == "skip"
    assert len(ws["client"].calls) == calls

    with ws["conn"]:
        ws["conn"].execute("DELETE FROM facts")
    assert _run(ws, "firefly/ff_beta.md").action == "skip"
    assert _facts(ws["conn"]) == {old_fact.fact_id: old_fact}


def test_source_drift_blocks_update_and_keeps_truth(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_beta.md")
    wiki_path = ws["vault"] / "public/wiki/wiki_public_ff_beta.md"
    wiki_before = wiki_path.read_bytes()
    facts_before = _facts(ws["conn"])

    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_beta.md",
        doc_id="ff_beta",
        title="星桥网络旧版",
        body="端口配置整段重写，原句已删除。",
    )
    ws["client"].responses["星桥网络旧版"] = {
        "summary": "改写。",
        "entities": [],
        "wikilinks": [],
        "facts": [],
    }
    result = _run(ws, "firefly/ff_beta.md")

    assert result.action == "error"
    assert result.error == "source_drift"
    assert wiki_path.read_bytes() == wiki_before
    assert _facts(ws["conn"]) == facts_before


def test_extra_body_change_updates_fingerprint(workspace) -> None:
    ws = workspace
    assert _run(ws, "firefly/ff_beta.md").action == "ingest"
    calls = len(ws["client"].calls)

    ws["client"].extra_body = {"thinking": {"type": "disabled"}}
    result = _run(ws, "firefly/ff_beta.md")

    assert result.action == "update"
    assert len(ws["client"].calls) == calls + 1


def test_unique_title_link_writes_doc_id(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_gamma.md")
    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_delta.md",
        doc_id="ff_delta",
        title="关联页",
        body="参考[[星桥项目页]]。",
    )
    ws["client"].responses["关联页"] = {
        "summary": "关联说明。",
        "entities": [],
        "wikilinks": ["星桥项目页"],
        "facts": [],
    }
    assert _run(ws, "firefly/ff_delta.md").action == "ingest"

    wiki = db.load_vault_document(
        ws["vault"] / "public/wiki/wiki_public_ff_delta.md", vault_root=ws["vault"]
    )
    assert "[[ff_gamma]]" in wiki.body
    link = ws["conn"].execute(
        "SELECT dst_doc_id, is_resolved FROM links "
        "WHERE src_doc_id = 'wiki_public_ff_delta' AND link_type = 'wikilink'"
    ).fetchone()
    assert (link["dst_doc_id"], link["is_resolved"]) == ("ff_gamma", 1)


def test_ambiguous_and_unresolved_links_keep_raw_target(workspace) -> None:
    ws = workspace
    _run(ws, "firefly/ff_gamma.md")
    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_gamma2.md",
        doc_id="ff_gamma2",
        title="星桥项目页",
        body="重复标题页。",
    )
    _run(ws, "firefly/ff_gamma2.md")

    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_delta.md",
        doc_id="ff_delta",
        title="关联页",
        body="参考[[星桥项目页]]与[[不存在的页]]。",
    )
    ws["client"].responses["关联页"] = {
        "summary": "关联说明。",
        "entities": [],
        "wikilinks": ["星桥项目页", "不存在的页"],
        "facts": [],
    }
    assert _run(ws, "firefly/ff_delta.md").action == "ingest"

    wiki = db.load_vault_document(
        ws["vault"] / "public/wiki/wiki_public_ff_delta.md", vault_root=ws["vault"]
    )
    assert "[[星桥项目页]]" in wiki.body and "[[不存在的页]]" in wiki.body
    assert "[[ff_gamma]]" not in wiki.body
    rows = ws["conn"].execute(
        "SELECT raw_target, dst_doc_id, is_resolved FROM links "
        "WHERE src_doc_id = 'wiki_public_ff_delta' AND link_type = 'wikilink' ORDER BY raw_target"
    ).fetchall()
    assert [tuple(row) for row in rows] == [("不存在的页", None, 0), ("星桥项目页", None, 0)]


class _TransportResponse:
    def __init__(self, content: str) -> None:
        self.choices = [
            SimpleNamespace(
                message=SimpleNamespace(content=content), finish_reason="stop"
            )
        ]
        self.usage = SimpleNamespace(prompt_tokens=3, completion_tokens=4)


class _Transport:
    """只替代传输层；授权判定仍由真实 `LLMClient` 执行。"""

    def __init__(self, content: str) -> None:
        self.content = content
        self.calls = 0

    @property
    def chat(self):
        return self

    @property
    def completions(self):
        return self

    def create(self, **_kwargs):
        self.calls += 1
        return _TransportResponse(self.content)


def test_private_scope_requires_authorized_endpoint(
    workspace, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = workspace
    _write_raw(
        ws["vault"],
        "private/raw/plan/plan_demo.md",
        doc_id="plan_demo",
        title="私有计划",
        body=BODY_BETA,
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    transport = _Transport(json.dumps(_beta_payload(), ensure_ascii=False))

    def _run_private(client: LLMClient) -> IngestResult:
        return ingest_document(
            ws["conn"],
            "plan/plan_demo.md",
            vault_root=ws["vault"],
            client=client,
            embedder=ws["embedder"],
            scope=Scope.PRIVATE,
        )

    monkeypatch.delenv("SB_LLM_PRIVATE_ENDPOINTS", raising=False)
    blocked = _run_private(LLMClient(client=transport, base_url="https://private.example/v1"))
    assert blocked.action == "error"
    assert blocked.error == "LLMPrivateEndpointError"
    assert transport.calls == 0

    monkeypatch.setenv("SB_LLM_PRIVATE_ENDPOINTS", "https://private.example/v1")
    allowed = _run_private(LLMClient(client=transport, base_url="https://private.example/v1"))
    assert allowed.action == "ingest"
    assert transport.calls == 1


def test_batch_failure_is_written_to_log_and_ingest_log(workspace) -> None:
    ws = workspace
    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_delta.md",
        doc_id="ff_delta",
        title="未准备响应的页",
        body="无人应答的正文。",
    )
    results = ingest_batch(
        ws["conn"],
        ["firefly/ff_delta.md"],
        vault_root=ws["vault"],
        client=ws["client"],
        embedder=ws["embedder"],
        scope=Scope.PUBLIC,
    )

    assert [result.action for result in results] == ["error"]
    log = (ws["vault"] / "public/log.md").read_text(encoding="utf-8")
    assert "doc_id=ff_delta" in log and "`error`" in log
    rows = ws["conn"].execute("SELECT action, status FROM ingest_log").fetchall()
    assert [tuple(row) for row in rows] == [("error", "failed")]
