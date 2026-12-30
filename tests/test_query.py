"""M4.2 core/query.py 离线单测（渐进披露、时序警示、拒答、引用校验与私有端点门禁）。"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from second_brain.core.query import QueryConfig, QueryConfigError, query
from second_brain.core.retrieve import RetrieveConfig
from second_brain.core.temporal import TemporalCycleError
from second_brain.index import embedder as embedder_mod
from second_brain.index import graph
from second_brain.index.chunker import estimate_tokens
from second_brain.index.db import init_db
from second_brain.llm.client import LLMClient, LLMPrivateEndpointError
from second_brain.models import (
    RetrieveMode,
    Scope,
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    render_vault_markdown,
)


def _write_doc(
    vault: Path,
    rel: str,
    *,
    doc_id: str,
    title: str,
    body: str,
    visibility: Visibility = Visibility.PUBLIC,
    source_type: SourceType = SourceType.FIREFLY,
    layer: VaultLayer = VaultLayer.RAW,
    summary: str = "",
) -> Path:
    fm = VaultFrontmatter(
        id=doc_id,
        title=title,
        source_type=source_type,
        source_path=f"sample/{doc_id}.md",
        source_hash=compute_source_hash(body),
        visibility=visibility,
        updated_at="2026-12-01",
        layer=layer,
        summary=summary,
    )
    path = vault / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_vault_markdown(fm, body), encoding="utf-8", newline="\n")
    return path


def _insert_fact(
    conn,
    *,
    fact_id: str,
    topic: str,
    subject: str,
    predicate: str,
    obj: str,
    statement: str,
    visibility: str = "public",
    source_doc_id: str,
    evidence_quote: str = "原文证据",
    evidence_anchor: str = "L1-L1",
    valid_from: str | None = None,
    valid_to: str | None = None,
    status: str = "current",
    supersedes_id: str | None = None,
) -> None:
    conn.execute(
        "INSERT INTO facts ("
        "fact_id, topic, subject, predicate, object, statement, visibility, "
        "source_doc_id, evidence_quote, evidence_anchor, valid_from, valid_to, "
        "status, supersedes_id, confidence, extracted_by, created_at, updated_at"
        ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0.95, 'test', '2026-12-01', '2026-12-01')",
        (
            fact_id,
            topic,
            subject,
            predicate,
            obj,
            statement,
            visibility,
            source_doc_id,
            evidence_quote,
            evidence_anchor,
            valid_from,
            valid_to,
            status,
            supersedes_id,
        ),
    )
    conn.commit()


class _FakeOpenAIClient:
    """捕获请求并按预设 JSON 响应的离线 OpenAI 替身。"""

    def __init__(self, reply_fn) -> None:
        self._reply_fn = reply_fn
        self.calls: list[dict[str, Any]] = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        user_payload = json.loads(kwargs["messages"][1]["content"])
        reply_dict = self._reply_fn(user_payload)
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    finish_reason="stop",
                    message=SimpleNamespace(content=json.dumps(reply_dict, ensure_ascii=False)),
                )
            ],
            usage=SimpleNamespace(prompt_tokens=123, completion_tokens=45),
        )


def _make_llm(reply_fn, *, authorized_private_endpoints: list[str] | None = None):
    fake_openai = _FakeOpenAIClient(reply_fn)
    llm = LLMClient(
        client=fake_openai,
        base_url="https://api.deepseek.com/v1",
        authorized_private_endpoints=authorized_private_endpoints or [],
        max_retries=0,
    )
    return llm, fake_openai


def _setup_kb(tmp_path: Path):
    vault = tmp_path / "vault"
    conn = init_db(tmp_path / "brain.db")
    emb = embedder_mod.create_embedder(fake=True)

    _write_doc(
        vault,
        "public/raw/firefly/ff_old_port.md",
        doc_id="ff_old_port",
        title="星桥网络早期配置",
        body="自2026-01-01起，星桥生产环境的默认端口为8080。参见 [[ff_new_port]]。",
        summary="记录星桥生产环境早期默认端口8080。",
    )
    _write_doc(
        vault,
        "public/raw/firefly/ff_new_port.md",
        doc_id="ff_new_port",
        title="星桥网络端口变更",
        body="自2026-04-01起，星桥生产环境的默认端口由8080改为9000。",
        summary="记录星桥生产环境默认端口升级为9000。",
    )
    _write_doc(
        vault,
        "public/wiki/wiki_port.md",
        doc_id="wiki_port",
        title="星桥网络总览",
        body="星桥网络编译摘要页：生产环境当前默认端口为9000。",
        source_type=SourceType.WIKI,
        layer=VaultLayer.WIKI,
        summary="星桥网络编译总览摘要。",
    )
    _write_doc(
        vault,
        "private/raw/plan/plan_private.md",
        doc_id="plan_private",
        title="私有端口笔记",
        body="私有备忘：星桥生产环境内部运维脚本说明。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )

    embedder_mod.sync_vault(conn, vault, emb)
    graph.sync_vault(conn, vault)

    _insert_fact(
        conn,
        fact_id="F1",
        topic="星桥网络",
        subject="星桥生产环境",
        predicate="默认端口",
        obj="8080",
        statement="星桥生产环境自2026-01-01起默认端口为8080。",
        source_doc_id="ff_old_port",
        valid_from="2026-01-01",
        valid_to="2026-04-01",
        status="superseded",
    )
    _insert_fact(
        conn,
        fact_id="F2",
        topic="星桥网络",
        subject="星桥生产环境",
        predicate="默认端口",
        obj="9000",
        statement="星桥生产环境自2026-04-01起默认端口为9000。",
        source_doc_id="ff_new_port",
        valid_from="2026-04-01",
        valid_to=None,
        status="current",
        supersedes_id="F1",
    )
    # 待审事实绝不应作为有效结论送入上下文
    _insert_fact(
        conn,
        fact_id="F_PENDING",
        topic="星桥网络",
        subject="星桥生产环境",
        predicate="默认端口",
        obj="9999",
        statement="待审猜测端口9999。",
        source_doc_id="ff_new_port",
        status="needs_review",
    )
    return conn, emb, vault


# ---------------------------------------------------------------------------
# 渐进披露、token 预算与 prefer_wiki
# ---------------------------------------------------------------------------


def test_progressive_disclosure_token_budget_and_prefer_wiki(tmp_path: Path) -> None:
    vault = tmp_path / "vault"
    conn = init_db(tmp_path / "brain.db")
    emb = embedder_mod.create_embedder(fake=True)

    long_raw = "检索架构详解 " + ("段落内容用于测试裁剪与预算控制。" * 40)
    _write_doc(
        vault,
        "public/raw/firefly/ff_long1.md",
        doc_id="ff_long1",
        title="检索架构原始长文一",
        body=long_raw,
    )
    _write_doc(
        vault,
        "public/raw/firefly/ff_long2.md",
        doc_id="ff_long2",
        title="检索架构原始长文二",
        body=long_raw,
    )
    _write_doc(
        vault,
        "public/wiki/wiki_arch.md",
        doc_id="wiki_arch",
        title="检索架构编译页",
        body="检索架构编译精简摘要：采用混合检索与渐进披露。",
        source_type=SourceType.WIKI,
        layer=VaultLayer.WIKI,
    )
    embedder_mod.sync_vault(conn, vault, emb)
    graph.sync_vault(conn, vault)

    captured: dict[str, Any] = {}

    def _reply(payload: dict[str, Any]) -> dict[str, Any]:
        captured.update(payload)
        first_id = payload["evidences"][0]["evidence_id"]
        first_text = payload["evidences"][0]["content"]
        return {
            "answer": "采用混合检索与渐进披露。",
            "refused": False,
            "refusal_reason": None,
            "citations": [{"evidence_id": first_id, "quote": first_text[:30]}],
        }

    llm, _ = _make_llm(_reply)
    cfg = QueryConfig(
        retrieve=RetrieveConfig(mode=RetrieveMode.FTS, top_k=5, graph_expand=False),
        token_budget=220,
        prefer_wiki=True,
    )
    result = query(conn, "检索架构", scope=Scope.PUBLIC, llm_client=llm, config=cfg)

    assert result.refused is False
    assert result.expanded_count <= result.retrieved_count
    assert result.prompt_tokens == 123
    assert result.completion_tokens == 45
    assert captured["evidences"][0]["layer"] == "wiki"

    total_est = sum(
        estimate_tokens(f"{e['title']} {e['heading_path']} {e['content']}")
        for e in captured["evidences"]
    )
    assert total_est <= cfg.token_budget


def test_oversized_single_evidence_truncates_safely(tmp_path: Path) -> None:
    vault = tmp_path / "vault"
    conn = init_db(tmp_path / "brain.db")
    emb = embedder_mod.create_embedder(fake=True)

    giant_body = "超长单块测试 " + ("这是非常长的一段连续中文技术说明。" * 50)
    _write_doc(
        vault,
        "public/raw/firefly/ff_giant.md",
        doc_id="ff_giant",
        title="超长文档",
        body=giant_body,
    )
    embedder_mod.sync_vault(conn, vault, emb)

    captured: dict[str, Any] = {}

    def _reply(payload: dict[str, Any]) -> dict[str, Any]:
        captured.update(payload)
        first = payload["evidences"][0]
        return {
            "answer": "已依据截断证据作答。",
            "refused": False,
            "refusal_reason": None,
            "citations": [{"evidence_id": first["evidence_id"], "quote": "超长单块测试"}],
        }

    llm, _ = _make_llm(_reply)
    cfg = QueryConfig(
        retrieve=RetrieveConfig(mode=RetrieveMode.FTS, top_k=1, graph_expand=False),
        token_budget=200,
    )
    result = query(conn, "超长单块测试", scope=Scope.PUBLIC, llm_client=llm, config=cfg)
    assert result.refused is False
    assert result.expanded_count == 1
    assert captured["evidences"][0]["content"].endswith("...[truncated]")


# ---------------------------------------------------------------------------
# 旧口径警示、as_of 历史查询与环保护
# ---------------------------------------------------------------------------


def test_superseded_warnings_and_current_fact_answer(tmp_path: Path) -> None:
    conn, emb, _ = _setup_kb(tmp_path)
    captured: dict[str, Any] = {}

    def _reply(payload: dict[str, Any]) -> dict[str, Any]:
        captured.update(payload)
        current_fact = next(f for f in payload["facts"] if f["fact_id"] == "F2")
        return {
            "answer": "星桥生产环境当前默认端口为 9000（旧口径 8080 已自 2026-04-01 起替代）。",
            "refused": False,
            "refusal_reason": None,
            "citations": [
                {"evidence_id": current_fact["evidence_id"], "quote": current_fact["statement"]}
            ],
        }

    llm, _ = _make_llm(_reply)
    result = query(
        conn,
        "星桥生产环境默认端口 8080",
        scope=Scope.PUBLIC,
        mode=RetrieveMode.FTS,
        llm_client=llm,
    )

    assert result.refused is False
    assert "9000" in result.answer
    fact_ids = {f["fact_id"] for f in captured["facts"]}
    assert "F2" in fact_ids
    assert "F_PENDING" not in fact_ids

    assert len(result.superseded_warnings) == 1
    warn = result.superseded_warnings[0]
    assert warn.topic == "星桥网络"
    assert warn.old_fact_id == "F1"
    assert warn.current_fact_id == "F2"
    assert "2026-04-01" in warn.reason

    assert len(result.citations) == 1
    assert result.citations[0].doc_id == "ff_new_port"
    assert result.citations[0].vault_path == "public/raw/firefly/ff_new_port.md"
    assert result.citations[0].chunk_id is None


def test_historical_as_of_and_temporal_cycle_error(tmp_path: Path) -> None:
    conn, _, _ = _setup_kb(tmp_path)
    captured: dict[str, Any] = {}

    def _reply(payload: dict[str, Any]) -> dict[str, Any]:
        captured.update(payload)
        f1 = next(f for f in payload["facts"] if f["fact_id"] == "F1")
        return {
            "answer": "在 2026-02-01 时点，星桥生产环境默认端口为 8080。",
            "refused": False,
            "refusal_reason": None,
            "citations": [{"evidence_id": f1["evidence_id"], "quote": f1["statement"]}],
        }

    llm, _ = _make_llm(_reply)
    result = query(
        conn,
        "星桥生产环境默认端口",
        scope=Scope.PUBLIC,
        mode=RetrieveMode.FTS,
        llm_client=llm,
        as_of="2026-02-01",
    )
    assert result.refused is False
    assert captured["as_of"] == "2026-02-01"
    assert [f["fact_id"] for f in captured["facts"]] == ["F1"]

    # 构造环状正式链：F1 -> F2 -> F1，必须原样抛出 TemporalCycleError
    conn.execute("UPDATE facts SET supersedes_id = 'F2' WHERE fact_id = 'F1'")
    conn.commit()
    with pytest.raises(TemporalCycleError):
        query(conn, "星桥生产环境默认端口", scope=Scope.PUBLIC, mode=RetrieveMode.FTS, llm_client=llm)


# ---------------------------------------------------------------------------
# 5 类拒答路径与 Citation 真实性校验
# ---------------------------------------------------------------------------


def test_pre_llm_refusals_do_not_call_llm(tmp_path: Path) -> None:
    conn, _, _ = _setup_kb(tmp_path)
    llm, fake_openai = _make_llm(lambda _p: {})

    # 1. 空问题（允许 llm_client=None）
    r_empty = query(conn, "   ", scope=Scope.PUBLIC, mode=RetrieveMode.FTS, llm_client=None)
    assert r_empty.refused is True
    assert r_empty.refusal_reason == "empty_question"
    assert r_empty.citations == []

    # 2. 库外无关词（无证据）
    r_none = query(
        conn, "量子纠缠暗物质飞船", scope=Scope.PUBLIC, mode=RetrieveMode.FTS, llm_client=None
    )
    assert r_none.refused is True
    assert r_none.refusal_reason == "no_evidence"
    assert r_none.citations == []

    # 3. 低于模式阈值（且无有效事实）
    vault = tmp_path / "vault2"
    conn2 = init_db(tmp_path / "brain2.db")
    emb = embedder_mod.create_embedder(fake=True)
    _write_doc(
        vault,
        "public/raw/firefly/ff_only.md",
        doc_id="ff_only",
        title="普通笔记",
        body="这里记录了普通日志内容。",
    )
    embedder_mod.sync_vault(conn2, vault, emb)
    high_threshold = QueryConfig(
        retrieve=RetrieveConfig(mode=RetrieveMode.FTS, graph_expand=False),
        min_fts_score=9999.0,
    )
    r_low = query(conn2, "普通日志", scope=Scope.PUBLIC, llm_client=llm, config=high_threshold)
    assert r_low.refused is True
    assert r_low.refusal_reason == "low_evidence_score"
    assert r_low.citations == []
    assert len(fake_openai.calls) == 0


def test_llm_refusal_and_citation_anti_hallucination(tmp_path: Path) -> None:
    conn, _, _ = _setup_kb(tmp_path)

    # 4. LLM 显式拒答
    llm_refuse, _ = _make_llm(
        lambda _p: {
            "answer": "知识库未包含相关信息，无法回答。",
            "refused": True,
            "refusal_reason": "insufficient_evidence",
            "citations": [],
        }
    )
    r_refuse = query(conn, "星桥网络", scope=Scope.PUBLIC, mode=RetrieveMode.FTS, llm_client=llm_refuse)
    assert r_refuse.refused is True
    assert r_refuse.refusal_reason == "insufficient_evidence"
    assert r_refuse.citations == []

    # 5. 仅返回伪造 evidence_id -> 强制转 unverified_citations 拒答
    llm_bogus, _ = _make_llm(
        lambda _p: {
            "answer": "编造的回答",
            "refused": False,
            "refusal_reason": None,
            "citations": [{"evidence_id": "E999", "quote": "不存在的引用"}],
        }
    )
    r_bogus = query(conn, "星桥网络", scope=Scope.PUBLIC, mode=RetrieveMode.FTS, llm_client=llm_bogus)
    assert r_bogus.refused is True
    assert r_bogus.refusal_reason == "unverified_citations"
    assert r_bogus.citations == []

    # 6. 混合伪造引用 + 篡改 quote + 重复引用：丢弃伪造、安全回退 quote、去重
    def _mixed_reply(payload: dict[str, Any]) -> dict[str, Any]:
        e1 = payload["evidences"][0]["evidence_id"]
        return {
            "answer": "星桥网络端口已更新。",
            "refused": False,
            "refusal_reason": None,
            "citations": [
                {"evidence_id": "E999", "quote": "幻觉"},
                {"evidence_id": e1, "quote": "完全篡改的不存在摘录"},
                {"evidence_id": e1, "quote": "重复引用"},
            ],
        }

    llm_mixed, _ = _make_llm(_mixed_reply)
    r_mixed = query(conn, "星桥网络", scope=Scope.PUBLIC, mode=RetrieveMode.FTS, llm_client=llm_mixed)
    assert r_mixed.refused is False
    assert len(r_mixed.citations) == 1
    assert r_mixed.citations[0].quote != "完全篡改的不存在摘录"
    assert len(r_mixed.citations[0].quote) > 0


# ---------------------------------------------------------------------------
# scope="all" 私有端点门禁与配置校验
# ---------------------------------------------------------------------------


def test_scope_all_with_private_evidence_triggers_endpoint_gate(tmp_path: Path) -> None:
    conn, _, _ = _setup_kb(tmp_path)
    llm, fake_openai = _make_llm(
        lambda p: {
            "answer": "回答",
            "refused": False,
            "refusal_reason": None,
            "citations": [{"evidence_id": p["evidences"][0]["evidence_id"], "quote": "星桥"}],
        },
        authorized_private_endpoints=[],
    )

    # scope=all 且命中 private 文档 -> 必须按 PRIVATE 校验端点并直接拒绝，不发请求
    with pytest.raises(LLMPrivateEndpointError):
        query(conn, "内部运维脚本 星桥", scope=Scope.ALL, mode=RetrieveMode.FTS, llm_client=llm)
    assert len(fake_openai.calls) == 0

    # scope=public 同一未授权端点可正常回答公开内容
    r_pub = query(conn, "星桥网络", scope=Scope.PUBLIC, mode=RetrieveMode.FTS, llm_client=llm)
    assert r_pub.refused is False
    assert len(fake_openai.calls) == 1


def test_missing_llm_client_and_invalid_config(tmp_path: Path) -> None:
    conn, _, _ = _setup_kb(tmp_path)
    with pytest.raises(QueryConfigError):
        query(conn, "星桥网络", scope=Scope.PUBLIC, mode=RetrieveMode.FTS, llm_client=None)
    with pytest.raises(QueryConfigError):
        QueryConfig(token_budget=50)
    with pytest.raises(QueryConfigError):
        query(conn, "星桥网络", scope="bad_scope")
    with pytest.raises(ValueError):
        query(conn, "星桥网络", scope=Scope.PUBLIC, as_of="2026-99-99")
