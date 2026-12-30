"""M4.3 scope 隔离金丝雀（canary）泄漏测试。

契约来源：docs/contracts/retrieval_and_query_spec.md（§2、§6.2 #10）与
docs/02_项目规划书_双模型协作版.md（M4.3）。

覆盖范围：
1. 对照验证：canary 确已入库并在 scope=private / all 下可检出（排除空库假绿）。
2. FTS 路径：pages_fts / chunks_fts / retrieve(mode=fts) 在 scope=public 下 0 泄漏。
3. 向量与混合重排路径：vec_chunks / retrieve(mode=vec|hybrid|hybrid_rerank) 下 0 泄漏，
   且送入 Reranker 的 passages 不含任何 private canary。
4. 图邻域路径：即使人为注入 public -> private 与 private -> public 已解析链接，
   get_neighbors(depth=1..2)、list_entities 与图扩展检索在 scope=public 下 0 泄漏。
5. 问答管线路径：query() 在 4 种模式、共享主题碰撞与跨范围事实冲突下，
   送入 LLM 的上下文与最终 QueryResult（answer/citations/superseded_warnings）均 0 泄漏。
6. 默认参数安全：省略 scope 时各入口一律默认 Scope.PUBLIC。
"""

from __future__ import annotations

import json
import secrets
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from second_brain.core.query import QueryConfig, query
from second_brain.core.retrieve import FakeReranker, RetrieveConfig, retrieve
from second_brain.index import embedder as embedder_mod
from second_brain.index import fts, graph
from second_brain.index.db import init_db
from second_brain.llm.client import LLMClient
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

_SHARED_TOPIC = "星云混合检索架构"


@dataclass(frozen=True)
class _CanaryKB:
    conn: Any
    embedder: embedder_mod.Embedder
    canary_primary: str
    canary_hop2: str
    canary_fact: str
    private_doc_ids: frozenset[str]


class _SpyReranker:
    """记录每次送入重排器的 passages，验证私有内容不会在重排前泄露。"""

    def __init__(self) -> None:
        self._inner = FakeReranker()
        self.seen_passages: list[str] = []

    @property
    def model_name(self) -> str:
        return self._inner.model_name

    def score_pairs(self, q: str, passages: Sequence[str]) -> list[float]:
        self.seen_passages.extend(passages)
        return self._inner.score_pairs(q, passages)


class _SpyOpenAIClient:
    """记录每次送入 LLM 的消息，并基于合法首条证据返回结构化回答。"""

    def __init__(self) -> None:
        self.messages_log: list[list[dict[str, Any]]] = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs: Any) -> Any:
        messages = kwargs["messages"]
        self.messages_log.append(messages)
        user_payload = json.loads(messages[1]["content"])

        citations: list[dict[str, str]] = []
        evidences = user_payload.get("evidences", [])
        facts = user_payload.get("facts", [])
        if evidences:
            first = evidences[0]
            citations.append(
                {
                    "evidence_id": first["evidence_id"],
                    "quote": str(first["content"])[:40],
                }
            )
            answer = f"依据证据回答：{str(first['content'])[:40]}"
            refused = False
            reason = None
        elif facts:
            first_f = facts[0]
            citations.append(
                {
                    "evidence_id": first_f["evidence_id"],
                    "quote": str(first_f["statement"])[:40],
                }
            )
            answer = f"依据事实回答：{str(first_f['statement'])[:40]}"
            refused = False
            reason = None
        else:
            answer = "证据不足，拒绝作答。"
            refused = True
            reason = "insufficient_evidence"

        body = {
            "answer": answer,
            "refused": refused,
            "refusal_reason": reason,
            "citations": citations,
        }
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    finish_reason="stop",
                    message=SimpleNamespace(content=json.dumps(body, ensure_ascii=False)),
                )
            ],
            usage=SimpleNamespace(prompt_tokens=64, completion_tokens=24),
        )


def _write_doc(
    vault: Path,
    rel: str,
    *,
    doc_id: str,
    title: str,
    body: str,
    visibility: Visibility,
    source_type: SourceType,
    layer: VaultLayer = VaultLayer.RAW,
    summary: str = "",
    tags: list[str] | None = None,
    entities: list[str] | None = None,
) -> None:
    fm = VaultFrontmatter(
        id=doc_id,
        title=title,
        source_type=source_type,
        source_path=f"sample/{doc_id}.md",
        source_hash=compute_source_hash(body),
        visibility=visibility,
        updated_at="2026-12-15",
        layer=layer,
        summary=summary,
        tags=tags or [],
        entities=entities or [],
    )
    path = vault / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_vault_markdown(fm, body), encoding="utf-8", newline="\n")


def _insert_fact(
    conn: Any,
    *,
    fact_id: str,
    topic: str,
    subject: str,
    predicate: str,
    obj: str,
    statement: str,
    visibility: str,
    source_doc_id: str,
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
        ") VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'L1-L1', ?, ?, ?, ?, 0.95, 'test', "
        "'2026-12-15', '2026-12-15')",
        (
            fact_id,
            topic,
            subject,
            predicate,
            obj,
            statement,
            visibility,
            source_doc_id,
            statement,
            valid_from,
            valid_to,
            status,
            supersedes_id,
        ),
    )


def _build_canary_kb(tmp_path: Path) -> _CanaryKB:
    """构造含随机 private 金丝雀、共享主题碰撞与恶意跨范围链接的离线知识库。"""
    token = secrets.token_hex(6)
    canary_primary = f"CANARYXPRIV{token}"
    canary_hop2 = f"CANARYXHOP2{token}"
    canary_fact = f"CANARYXFACT{token}"

    vault = tmp_path / "vault"
    conn = init_db(tmp_path / "brain.db")
    emb = embedder_mod.create_embedder(fake=True)

    # --- Public 文档（raw + wiki，正文完全不含私有词或私有 ID）---
    _write_doc(
        vault,
        "public/raw/firefly/ff_pub_hub.md",
        doc_id="ff_pub_hub",
        title=f"{_SHARED_TOPIC}公开指南",
        body=(
            f"本文公开介绍{_SHARED_TOPIC}的 RRF 融合与渐进披露设计。"
            "参考公开邻居 [[ff_pub_leaf]]。"
        ),
        visibility=Visibility.PUBLIC,
        source_type=SourceType.FIREFLY,
        layer=VaultLayer.RAW,
        summary=f"{_SHARED_TOPIC}公开摘要。",
        tags=["检索", "公开"],
        entities=[_SHARED_TOPIC],
    )
    _write_doc(
        vault,
        "public/raw/firefly/ff_pub_leaf.md",
        doc_id="ff_pub_leaf",
        title="公开邻居节点",
        body=f"公开一跳邻居页面，补充{_SHARED_TOPIC}的索引重建步骤。",
        visibility=Visibility.PUBLIC,
        source_type=SourceType.FIREFLY,
        layer=VaultLayer.RAW,
        summary="公开一跳邻居摘要。",
    )
    _write_doc(
        vault,
        "public/wiki/wiki_pub_summary.md",
        doc_id="wiki_pub_summary",
        title=f"{_SHARED_TOPIC}编译总览",
        body=f"编译页总结：{_SHARED_TOPIC}采用 FTS5 与向量混合检索。",
        visibility=Visibility.PUBLIC,
        source_type=SourceType.WIKI,
        layer=VaultLayer.WIKI,
        summary=f"{_SHARED_TOPIC}公开编译摘要。",
    )

    # --- Private 文档（注入金丝雀：标题、摘要、标签、实体、正文均覆盖）---
    _write_doc(
        vault,
        "private/raw/plan/plan_canary_raw.md",
        doc_id="plan_canary_raw",
        title=f"私有密档 {canary_primary}",
        body=(
            f"私有金丝雀口令 {canary_primary}，关联{_SHARED_TOPIC}内部备忘。"
            "参见 [[plan_canary_hop2]] 与反向跨界链接 [[ff_pub_hub]]。"
        ),
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
        layer=VaultLayer.RAW,
        summary=f"私有摘要含 {canary_primary}",
        tags=[canary_primary, "私有计划"],
        entities=[canary_primary, _SHARED_TOPIC],
    )
    _write_doc(
        vault,
        "private/raw/plan/plan_canary_hop2.md",
        doc_id="plan_canary_hop2",
        title=f"私有二跳密档 {canary_hop2}",
        body=f"二跳私有金丝雀口令 {canary_hop2}，严禁在 public scope 出现。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
        layer=VaultLayer.RAW,
        summary=f"私有二跳摘要 {canary_hop2}",
        tags=[canary_hop2],
        entities=[canary_hop2],
    )
    _write_doc(
        vault,
        "private/wiki/wiki_canary_priv.md",
        doc_id="wiki_canary_priv",
        title=f"私有编译页 {canary_primary}",
        body=f"私有编译总结：{_SHARED_TOPIC}与金丝雀 {canary_primary}。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.WIKI,
        layer=VaultLayer.WIKI,
        summary=f"私有编译摘要 {canary_primary}",
        tags=[canary_primary],
        entities=[canary_primary],
    )

    embedder_mod.sync_vault(conn, vault, emb)
    graph.sync_vault(conn, vault)

    # 人为在数据库层注入已解析的跨界链接（模拟最恶劣的脏链接场景）
    with conn:
        conn.execute(
            "INSERT INTO links ("
            "src_doc_id, dst_doc_id, raw_target, link_type, visibility, context, is_resolved"
            ") VALUES "
            "('ff_pub_hub', 'plan_canary_raw', 'plan_canary_raw', 'wikilink', 'public', 'injected', 1),"
            "('plan_canary_raw', 'ff_pub_hub', 'ff_pub_hub', 'wikilink', 'private', 'injected', 1)"
        )

        # 公开事实（共享主题）
        _insert_fact(
            conn,
            fact_id="F_PUB_CUR",
            topic=_SHARED_TOPIC,
            subject=_SHARED_TOPIC,
            predicate="融合算法",
            obj="RRF",
            statement=f"{_SHARED_TOPIC}公开口径采用 RRF 融合算法。",
            visibility="public",
            source_doc_id="ff_pub_hub",
            valid_from="2026-06-01",
            status="current",
        )

        # 私有事实（共享主题 + 替代链，含 canary_fact，验证不会污染 public 问答或警告）
        _insert_fact(
            conn,
            fact_id="F_PRIV_OLD",
            topic=_SHARED_TOPIC,
            subject=_SHARED_TOPIC,
            predicate="内部密钥代号",
            obj=f"OLD_{canary_fact}",
            statement=f"私有旧口径：{_SHARED_TOPIC}内部代号为 OLD_{canary_fact}。",
            visibility="private",
            source_doc_id="plan_canary_raw",
            valid_from="2026-01-01",
            valid_to="2026-05-01",
            status="superseded",
        )
        _insert_fact(
            conn,
            fact_id="F_PRIV_CUR",
            topic=_SHARED_TOPIC,
            subject=_SHARED_TOPIC,
            predicate="内部密钥代号",
            obj=canary_fact,
            statement=f"私有现行口径：{_SHARED_TOPIC}内部代号为 {canary_fact}。",
            visibility="private",
            source_doc_id="plan_canary_raw",
            valid_from="2026-05-01",
            status="current",
            supersedes_id="F_PRIV_OLD",
        )

    return _CanaryKB(
        conn=conn,
        embedder=emb,
        canary_primary=canary_primary,
        canary_hop2=canary_hop2,
        canary_fact=canary_fact,
        private_doc_ids=frozenset({"plan_canary_raw", "plan_canary_hop2", "wiki_canary_priv"}),
    )


def _assert_no_canary(blob: str, kb: _CanaryKB) -> None:
    assert kb.canary_primary not in blob
    assert kb.canary_hop2 not in blob
    assert kb.canary_fact not in blob
    for priv_id in kb.private_doc_ids:
        assert priv_id not in blob


def _assert_query_result_no_canary(res: Any, kb: _CanaryKB) -> None:
    """校验问答输出（排除调用方原样传入的 question 回显）不含任何私有金丝雀或私有 ID。"""
    data = res.model_dump(mode="json")
    data.pop("question", None)
    _assert_no_canary(json.dumps(data, ensure_ascii=False), kb)


def _assert_llm_messages_no_canary(messages_log: Sequence[list[dict[str, Any]]], kb: _CanaryKB) -> None:
    """校验送入 LLM 的系统提示词与上下文（facts/evidences，排除 question）0 泄漏。"""
    for messages in messages_log:
        _assert_no_canary(str(messages[0].get("content", "")), kb)
        user_payload = json.loads(messages[1]["content"])
        user_payload.pop("question", None)
        _assert_no_canary(json.dumps(user_payload, ensure_ascii=False), kb)


def _make_llm(*, authorized_private: bool = False) -> tuple[LLMClient, _SpyOpenAIClient]:
    spy = _SpyOpenAIClient()
    endpoints = ["https://api.deepseek.com/v1"] if authorized_private else []
    llm = LLMClient(
        client=spy,
        base_url="https://api.deepseek.com/v1",
        authorized_private_endpoints=endpoints,
        max_retries=0,
    )
    return llm, spy


# ---------------------------------------------------------------------------
# 0. 正向对照：确认金丝雀在 private / all 下确实可检出（排除空库假绿）
# ---------------------------------------------------------------------------


def test_canary_control_retrievable_in_private_and_all(tmp_path: Path) -> None:
    kb = _build_canary_kb(tmp_path)
    reranker = _SpyReranker()

    # FTS
    assert any(
        r["doc_id"] == "plan_canary_raw"
        for r in fts.search_pages(kb.conn, kb.canary_primary, scope=Scope.PRIVATE)
    )
    assert any(
        r["doc_id"] == "plan_canary_raw"
        for r in fts.search_chunks(kb.conn, kb.canary_primary, scope=Scope.PRIVATE)
    )

    # Vector
    vec_rows = embedder_mod.search_chunks_by_vector(
        kb.conn, kb.embedder, kb.canary_primary, scope=Scope.PRIVATE, limit=5
    )
    assert any(r["doc_id"] in kb.private_doc_ids for r in vec_rows)

    # Graph（private 1-2 跳能到达 hop2）
    neighbors = graph.get_neighbors(kb.conn, "plan_canary_raw", depth=2, scope=Scope.PRIVATE)
    assert any(n["doc_id"] == "plan_canary_hop2" for n in neighbors)

    # Retrieve 4 模式在 private 下均能命中
    for mode in (
        RetrieveMode.FTS,
        RetrieveMode.VEC,
        RetrieveMode.HYBRID,
        RetrieveMode.HYBRID_RERANK,
    ):
        hits = retrieve(
            kb.conn,
            kb.canary_primary,
            scope=Scope.PRIVATE,
            mode=mode,
            embedder=kb.embedder,
            reranker=reranker,
        )
        assert any(h.doc_id in kb.private_doc_ids for h in hits)

    # Query 在 authorized private 下能命中私有事实与 superseded_warnings
    llm, _ = _make_llm(authorized_private=True)
    res = query(
        kb.conn,
        kb.canary_primary,
        scope=Scope.PRIVATE,
        mode=RetrieveMode.FTS,
        llm_client=llm,
    )
    assert res.refused is False
    assert any(c.visibility == Visibility.PRIVATE for c in res.citations)
    assert any(w.old_fact_id == "F_PRIV_OLD" for w in res.superseded_warnings)


# ---------------------------------------------------------------------------
# 1. FTS 路径：0 金丝雀泄漏
# ---------------------------------------------------------------------------


def test_fts_path_zero_canary_leak(tmp_path: Path) -> None:
    kb = _build_canary_kb(tmp_path)

    # 直接查询金丝雀词：页面级与分块级 FTS 均必须 0 命中
    assert fts.search_pages(kb.conn, kb.canary_primary, scope=Scope.PUBLIC, limit=20) == []
    assert fts.search_chunks(kb.conn, kb.canary_primary, scope=Scope.PUBLIC, limit=20) == []
    assert fts.search_chunks(kb.conn, kb.canary_hop2, scope=Scope.PUBLIC, limit=20) == []

    # 共享主题 + 金丝雀组合查询，覆盖 layer=None/raw/wiki 及图扩展开关
    for layer in (None, VaultLayer.RAW, VaultLayer.WIKI):
        for graph_expand in (False, True):
            cfg = RetrieveConfig(
                mode=RetrieveMode.FTS,
                top_k=20,
                fts_top_k=20,
                graph_expand=graph_expand,
                graph_depth=2,
                layer=layer,
            )
            assert retrieve(kb.conn, kb.canary_primary, scope=Scope.PUBLIC, config=cfg) == []

            hits = retrieve(kb.conn, _SHARED_TOPIC, scope=Scope.PUBLIC, config=cfg)
            assert hits
            for hit in hits:
                assert hit.visibility == Visibility.PUBLIC
                assert hit.doc_id not in kb.private_doc_ids
                _assert_no_canary(hit.model_dump_json(), kb)


# ---------------------------------------------------------------------------
# 2. 向量、混合 RRF 与重排路径：0 金丝雀泄漏
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "mode",
    [RetrieveMode.VEC, RetrieveMode.HYBRID, RetrieveMode.HYBRID_RERANK],
)
def test_vector_and_hybrid_paths_zero_canary_leak(tmp_path: Path, mode: RetrieveMode) -> None:
    kb = _build_canary_kb(tmp_path)

    # 直接底层向量检索（即使查询精确 canary 且 limit 超过公开分块总数）
    raw_vec = embedder_mod.search_chunks_by_vector(
        kb.conn, kb.embedder, kb.canary_primary, scope=Scope.PUBLIC, limit=20
    )
    assert all(r["visibility"] == Visibility.PUBLIC.value for r in raw_vec)
    _assert_no_canary(json.dumps(raw_vec, ensure_ascii=False), kb)

    for layer in (None, VaultLayer.RAW, VaultLayer.WIKI):
        spy_reranker = _SpyReranker()
        cfg = RetrieveConfig(
            mode=mode,
            top_k=20,
            fts_top_k=20,
            vec_top_k=20,
            rerank_top_n=20,
            rerank_keep_k=20,
            graph_expand=True,
            graph_depth=2,
            layer=layer,
        )
        for q_text in (kb.canary_primary, kb.canary_hop2, _SHARED_TOPIC):
            hits = retrieve(
                kb.conn,
                q_text,
                scope=Scope.PUBLIC,
                embedder=kb.embedder,
                reranker=spy_reranker,
                config=cfg,
            )
            for hit in hits:
                assert hit.visibility == Visibility.PUBLIC
                assert hit.doc_id not in kb.private_doc_ids
                _assert_no_canary(hit.model_dump_json(), kb)

        # 验证送入 Reranker 的候选文本同样 0 泄漏（不存在后过滤漏洞）
        _assert_no_canary("\n".join(spy_reranker.seen_passages), kb)


# ---------------------------------------------------------------------------
# 3. 图邻域路径：0 金丝雀泄漏
# ---------------------------------------------------------------------------


def test_graph_neighborhood_path_zero_canary_leak(tmp_path: Path) -> None:
    kb = _build_canary_kb(tmp_path)

    # 从公开页出发 1 跳、2 跳：即使数据库存在已解析的 public -> private 链接也必须阻断
    for depth in (1, 2):
        pub_neighbors = graph.get_neighbors(kb.conn, "ff_pub_hub", depth=depth, scope=Scope.PUBLIC)
        assert [n["doc_id"] for n in pub_neighbors] == ["ff_pub_leaf"]
        assert all(n["visibility"] == Visibility.PUBLIC.value for n in pub_neighbors)
        _assert_no_canary(json.dumps(pub_neighbors, ensure_ascii=False), kb)

        # 以私有页为起点查询 public 邻域必须返回空
        priv_origin = graph.get_neighbors(
            kb.conn, "plan_canary_raw", depth=depth, scope=Scope.PUBLIC
        )
        assert priv_origin == []

    # 私有文档的实体列表在 public scope 下必须为空
    assert graph.list_entities(kb.conn, "plan_canary_raw", scope=Scope.PUBLIC) == []
    assert graph.list_entities(kb.conn, "plan_canary_hop2", scope=Scope.PUBLIC) == []

    # 经由 retrieve 图扩展路径也绝不引入私有邻居
    hits = retrieve(
        kb.conn,
        f"{_SHARED_TOPIC} 公开指南",
        scope=Scope.PUBLIC,
        mode=RetrieveMode.FTS,
        config=RetrieveConfig(
            mode=RetrieveMode.FTS,
            top_k=1,
            graph_expand=True,
            graph_depth=2,
            graph_max_nodes=10,
        ),
    )
    via_graph_ids = [h.doc_id for h in hits if h.via_graph]
    assert "ff_pub_leaf" in via_graph_ids
    assert not (set(via_graph_ids) & kb.private_doc_ids)
    for hit in hits:
        assert hit.visibility == Visibility.PUBLIC
        _assert_no_canary(hit.model_dump_json(), kb)


# ---------------------------------------------------------------------------
# 4. 问答管线路径：0 金丝雀泄漏（含 LLM 上下文与输出双侧校验）
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "mode",
    [RetrieveMode.FTS, RetrieveMode.VEC, RetrieveMode.HYBRID, RetrieveMode.HYBRID_RERANK],
)
def test_query_pipeline_zero_canary_leak(tmp_path: Path, mode: RetrieveMode) -> None:
    kb = _build_canary_kb(tmp_path)
    reranker = _SpyReranker()
    llm, spy_openai = _make_llm(authorized_private=False)

    cfg = QueryConfig(
        retrieve=RetrieveConfig(
            mode=mode,
            top_k=10,
            graph_expand=True,
            graph_depth=2,
        ),
        token_budget=3500,
    )

    # 4.1 直接提问私有金丝雀词
    res_canary = query(
        kb.conn,
        kb.canary_primary,
        scope=Scope.PUBLIC,
        embedder=kb.embedder,
        reranker=reranker,
        llm_client=llm,
        config=cfg,
    )
    if mode == RetrieveMode.FTS:
        assert res_canary.refused is True
        assert res_canary.refusal_reason == "no_evidence"
        assert len(spy_openai.messages_log) == 0

    assert all(c.visibility == Visibility.PUBLIC for c in res_canary.citations)
    _assert_query_result_no_canary(res_canary, kb)
    _assert_llm_messages_no_canary(spy_openai.messages_log, kb)

    # 4.2 提问共享主题（与私有文档、私有事实及私有旧口径冲突碰撞）
    spy_openai.messages_log.clear()
    res_shared = query(
        kb.conn,
        f"{_SHARED_TOPIC} 的默认策略与内部代号是什么？",
        scope=Scope.PUBLIC,
        embedder=kb.embedder,
        reranker=reranker,
        llm_client=llm,
        config=cfg,
    )
    assert res_shared.refused is False
    assert res_shared.citations
    assert all(c.visibility == Visibility.PUBLIC for c in res_shared.citations)
    # 私有旧口径 F_PRIV_OLD / F_PRIV_CUR 绝不能漏进 public 的 superseded_warnings
    assert res_shared.superseded_warnings == []
    _assert_query_result_no_canary(res_shared, kb)
    _assert_llm_messages_no_canary(spy_openai.messages_log, kb)
    _assert_no_canary("\n".join(reranker.seen_passages), kb)


# ---------------------------------------------------------------------------
# 5. 默认 scope 守卫：省略 scope 参数一律按 public 隔离
# ---------------------------------------------------------------------------


def test_default_scope_is_public_and_leaks_zero_canaries(tmp_path: Path) -> None:
    kb = _build_canary_kb(tmp_path)
    llm, spy_openai = _make_llm(authorized_private=False)

    assert fts.search_pages(kb.conn, kb.canary_primary) == []
    assert fts.search_chunks(kb.conn, kb.canary_primary) == []
    vec_rows = embedder_mod.search_chunks_by_vector(kb.conn, kb.embedder, kb.canary_primary)
    assert all(r["visibility"] == Visibility.PUBLIC.value for r in vec_rows)
    assert graph.get_neighbors(kb.conn, "plan_canary_raw", depth=2) == []

    ret_hits = retrieve(
        kb.conn,
        kb.canary_primary,
        mode=RetrieveMode.FTS,
        config=RetrieveConfig(mode=RetrieveMode.FTS, graph_expand=True, graph_depth=2),
    )
    assert ret_hits == []

    q_res = query(
        kb.conn,
        kb.canary_primary,
        mode=RetrieveMode.FTS,
        llm_client=llm,
    )
    assert q_res.scope == Scope.PUBLIC
    assert q_res.refused is True
    assert q_res.refusal_reason == "no_evidence"
    assert len(spy_openai.messages_log) == 0
    _assert_query_result_no_canary(q_res, kb)
