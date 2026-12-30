"""M4.2 core/retrieve.py 离线单测（4 模式召回、RRF、重排、图扩展与参数门禁）。"""

from __future__ import annotations

import math
from collections.abc import Sequence
from pathlib import Path

import pytest

from second_brain.core.retrieve import (
    DEFAULT_RERANKER_MODEL,
    CrossEncoderReranker,
    FakeReranker,
    RetrievalConfigError,
    RetrievalError,
    RetrieveConfig,
    _rrf_fuse,
    create_reranker,
    retrieve,
)
from second_brain.index import embedder as embedder_mod
from second_brain.index import graph
from second_brain.index.db import init_db
from second_brain.models import (
    RetrievalHit,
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
    tags: list[str] | None = None,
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
        tags=tags or [],
    )
    path = vault / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_vault_markdown(fm, body), encoding="utf-8", newline="\n")
    return path


class _CountingEmbedder:
    """包装 FakeEmbedder 以统计编码调用次数。"""

    def __init__(self) -> None:
        self._inner = embedder_mod.create_embedder(fake=True)
        self.calls: int = 0

    @property
    def model_name(self) -> str:
        return self._inner.model_name

    @property
    def dimension(self) -> int:
        return self._inner.dimension

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        self.calls += 1
        return self._inner.embed_texts(texts)


class _ConstantReranker:
    """返回固定分数的测试用重排器。"""

    def __init__(self, scores: Sequence[float] | None = None) -> None:
        self._scores = list(scores) if scores is not None else None
        self.calls: int = 0
        self.last_passages: list[str] = []

    @property
    def model_name(self) -> str:
        return "test/constant-reranker"

    def score_pairs(self, query: str, passages: Sequence[str]) -> list[float]:
        self.calls += 1
        self.last_passages = list(passages)
        if self._scores is not None:
            return list(self._scores)
        return [-2.5 - idx for idx in range(len(passages))]


def _setup_corpus(tmp_path: Path):
    vault = tmp_path / "vault"
    conn = init_db(tmp_path / "brain.db")
    emb = _CountingEmbedder()

    _write_doc(
        vault,
        "public/raw/firefly/ff_rag.md",
        doc_id="ff_rag",
        title="混合检索与 RRF",
        body="混合检索结合全文检索与向量检索，使用 RRF 融合排序。参考 [[ff_graph]]。",
    )
    _write_doc(
        vault,
        "public/wiki/wiki_rag.md",
        doc_id="wiki_rag",
        title="混合检索摘要页",
        body="这是混合检索的编译摘要，介绍 RRF 融合和渐进披露。",
        source_type=SourceType.WIKI,
        layer=VaultLayer.WIKI,
    )
    _write_doc(
        vault,
        "public/raw/firefly/ff_graph.md",
        doc_id="ff_graph",
        title="知识图谱邻域",
        body="一跳邻居文档，记录图谱遍历策略。进一步参见 [[ff_hop2]]。",
    )
    _write_doc(
        vault,
        "public/raw/firefly/ff_hop2.md",
        doc_id="ff_hop2",
        title="二跳延伸节点",
        body="二跳邻居文档，讨论衰减系数与扩展上限。",
    )
    _write_doc(
        vault,
        "private/raw/plan/plan_secret.md",
        doc_id="plan_secret",
        title="私有学习计划",
        body="私有内容：混合检索与 RRF 个人复习秘密计划。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )

    embedder_mod.sync_vault(conn, vault, emb)
    graph.sync_vault(conn, vault)
    emb.calls = 0
    return conn, emb


# ---------------------------------------------------------------------------
# 4 模式切换与分数字段
# ---------------------------------------------------------------------------


def test_four_retrieval_modes_and_score_fields(tmp_path: Path) -> None:
    conn, emb = _setup_corpus(tmp_path)
    reranker = create_reranker(fake=True)
    cfg = RetrieveConfig(graph_expand=False, top_k=5)

    fts_hits = retrieve(conn, "混合检索 RRF", scope=Scope.PUBLIC, mode=RetrieveMode.FTS, config=cfg)
    assert fts_hits
    for hit in fts_hits:
        assert hit.visibility == Visibility.PUBLIC
        assert hit.fts_score is not None
        assert hit.score == pytest.approx(hit.fts_score)
        assert hit.vec_score is None
        assert hit.rrf_score is None
        assert hit.rerank_score is None
        assert hit.via_graph is False

    vec_hits = retrieve(
        conn, "混合检索 RRF", scope=Scope.PUBLIC, mode=RetrieveMode.VEC, embedder=emb, config=cfg
    )
    assert vec_hits
    for hit in vec_hits:
        assert hit.visibility == Visibility.PUBLIC
        assert hit.vec_score is not None
        assert hit.score == pytest.approx(hit.vec_score)
        assert hit.fts_score is None
        assert hit.rrf_score is None
        assert hit.rerank_score is None
        assert hit.via_graph is False

    hybrid_hits = retrieve(
        conn, "混合检索 RRF", scope=Scope.PUBLIC, mode=RetrieveMode.HYBRID, embedder=emb, config=cfg
    )
    assert hybrid_hits
    for hit in hybrid_hits:
        assert hit.visibility == Visibility.PUBLIC
        assert hit.rrf_score is not None
        assert hit.score == pytest.approx(hit.rrf_score)
        assert hit.rerank_score is None
        assert hit.via_graph is False

    rerank_hits = retrieve(
        conn,
        "混合检索 RRF",
        scope=Scope.PUBLIC,
        mode=RetrieveMode.HYBRID_RERANK,
        embedder=emb,
        reranker=reranker,
        config=cfg,
    )
    assert rerank_hits
    for hit in rerank_hits:
        assert hit.visibility == Visibility.PUBLIC
        assert hit.rrf_score is not None
        assert hit.rerank_score is not None
        assert hit.score == pytest.approx(hit.rerank_score)
        assert hit.via_graph is False


# ---------------------------------------------------------------------------
# RRF 数值与确定性排序
# ---------------------------------------------------------------------------


def test_rrf_fuse_exact_scores_and_deterministic_tie_break() -> None:
    def _hit(chunk_id: str, *, fts_score: float | None = None, vec_score: float | None = None):
        return RetrievalHit(
            chunk_id=chunk_id,
            doc_id=chunk_id.split("#")[0],
            vault_path=f"public/raw/firefly/{chunk_id.split('#')[0]}.md",
            title="标题",
            visibility=Visibility.PUBLIC,
            layer=VaultLayer.RAW,
            content="正文",
            score=fts_score if fts_score is not None else (vec_score or 0.0),
            fts_score=fts_score,
            vec_score=vec_score,
        )

    fts_hits = [_hit("c1#c0000", fts_score=5.0), _hit("c2#c0000", fts_score=3.0)]
    vec_hits = [_hit("c3#c0000", vec_score=-0.1), _hit("c1#c0000", vec_score=-0.2)]

    fused = _rrf_fuse(fts_hits, vec_hits, rrf_k=60)
    by_id = {h.chunk_id: h for h in fused}

    assert by_id["c1#c0000"].rrf_score == pytest.approx(1.0 / 61 + 1.0 / 62)
    assert by_id["c1#c0000"].fts_score == pytest.approx(5.0)
    assert by_id["c1#c0000"].vec_score == pytest.approx(-0.2)
    assert by_id["c2#c0000"].rrf_score == pytest.approx(1.0 / 62)
    assert by_id["c2#c0000"].vec_score is None
    assert by_id["c3#c0000"].rrf_score == pytest.approx(1.0 / 61)
    assert by_id["c3#c0000"].fts_score is None
    assert [h.chunk_id for h in fused] == ["c1#c0000", "c3#c0000", "c2#c0000"]

    # 同分按 chunk_id 稳定排序
    tied_fts = [_hit("b#c0000", fts_score=2.0), _hit("a#c0000", fts_score=2.0)]
    tied_vec = [_hit("a#c0000", vec_score=-0.5), _hit("b#c0000", vec_score=-0.5)]
    tied = _rrf_fuse(tied_fts, tied_vec, rrf_k=60)
    assert [h.chunk_id for h in tied] == ["a#c0000", "b#c0000"]


# ---------------------------------------------------------------------------
# 严禁静默降级、空查询与参数校验
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("mode", [RetrieveMode.VEC, RetrieveMode.HYBRID, RetrieveMode.HYBRID_RERANK])
def test_missing_embedder_raises_config_error(tmp_path: Path, mode: RetrieveMode) -> None:
    conn, _ = _setup_corpus(tmp_path)
    reranker = create_reranker(fake=True)
    with pytest.raises(RetrievalConfigError):
        retrieve(conn, "混合检索", scope=Scope.PUBLIC, mode=mode, embedder=None, reranker=reranker)


def test_missing_reranker_raises_config_error(tmp_path: Path) -> None:
    conn, emb = _setup_corpus(tmp_path)
    with pytest.raises(RetrievalConfigError):
        retrieve(
            conn,
            "混合检索",
            scope=Scope.PUBLIC,
            mode=RetrieveMode.HYBRID_RERANK,
            embedder=emb,
            reranker=None,
        )


def test_empty_query_returns_empty_without_model_calls(tmp_path: Path) -> None:
    conn, emb = _setup_corpus(tmp_path)
    reranker = _ConstantReranker()
    result = retrieve(
        conn,
        "   \t\n ",
        scope=Scope.PUBLIC,
        mode=RetrieveMode.HYBRID_RERANK,
        embedder=emb,
        reranker=reranker,
    )
    assert result == []
    assert emb.calls == 0
    assert reranker.calls == 0


def test_invalid_scope_mode_and_config_rejected(tmp_path: Path) -> None:
    conn, emb = _setup_corpus(tmp_path)
    with pytest.raises(RetrievalConfigError):
        retrieve(conn, "检索", scope="invalid")
    with pytest.raises(RetrievalConfigError):
        retrieve(conn, "检索", mode="invalid")
    with pytest.raises(RetrievalConfigError):
        RetrieveConfig(top_k=0)
    with pytest.raises(RetrievalConfigError):
        RetrieveConfig(graph_depth=3)
    with pytest.raises(RetrievalConfigError):
        RetrieveConfig(graph_decay=1.0)
    with pytest.raises(RetrievalConfigError):
        RetrieveConfig(rrf_k=False)  # type: ignore[arg-type]

    # mode 参数显式覆盖 config.mode
    cfg = RetrieveConfig(mode=RetrieveMode.VEC, graph_expand=False)
    hits = retrieve(conn, "混合检索", scope=Scope.PUBLIC, mode="fts", config=cfg)
    assert hits and all(h.fts_score is not None and h.vec_score is None for h in hits)
    assert emb.calls == 0


# ---------------------------------------------------------------------------
# layer 过滤（SQL 层先过滤）
# ---------------------------------------------------------------------------


def test_layer_filter_across_modes(tmp_path: Path) -> None:
    conn, emb = _setup_corpus(tmp_path)
    wiki_cfg = RetrieveConfig(layer=VaultLayer.WIKI, graph_expand=False, top_k=5)
    raw_cfg = RetrieveConfig(layer=VaultLayer.RAW, graph_expand=False, top_k=5)

    for mode in (RetrieveMode.FTS, RetrieveMode.VEC, RetrieveMode.HYBRID):
        wiki_hits = retrieve(conn, "混合检索", scope=Scope.PUBLIC, mode=mode, embedder=emb, config=wiki_cfg)
        assert wiki_hits
        assert all(h.layer == VaultLayer.WIKI for h in wiki_hits)

        raw_hits = retrieve(conn, "混合检索", scope=Scope.PUBLIC, mode=mode, embedder=emb, config=raw_cfg)
        assert raw_hits
        assert all(h.layer == VaultLayer.RAW for h in raw_hits)


# ---------------------------------------------------------------------------
# 图邻域扩展（1–2 跳、去重、负分保护与不挤占 top_k）
# ---------------------------------------------------------------------------


def test_graph_expansion_toggle_and_hops(tmp_path: Path) -> None:
    conn, emb = _setup_corpus(tmp_path)

    # 关闭图扩展：仅返回直接命中
    off_cfg = RetrieveConfig(mode=RetrieveMode.FTS, top_k=1, graph_expand=False)
    off_hits = retrieve(conn, "RRF 融合排序", scope=Scope.PUBLIC, config=off_cfg)
    assert len(off_hits) == 1
    assert off_hits[0].doc_id == "ff_rag"
    assert off_hits[0].via_graph is False

    # 开启 1 跳扩展：ff_rag -> ff_graph 追加在主召回后，不挤占 top_k
    hop1_cfg = RetrieveConfig(mode=RetrieveMode.FTS, top_k=1, graph_expand=True, graph_depth=1)
    hop1_hits = retrieve(conn, "RRF 融合排序", scope=Scope.PUBLIC, config=hop1_cfg)
    assert hop1_hits[0].doc_id == "ff_rag"
    assert hop1_hits[0].via_graph is False
    graph_ids_1 = [h.doc_id for h in hop1_hits if h.via_graph]
    assert graph_ids_1 == ["ff_graph"]
    assert hop1_hits[1].score == pytest.approx(hop1_hits[0].score * 0.5)

    # 开启 2 跳扩展：应包含 ff_graph（1 跳）与 ff_hop2（2 跳）
    hop2_cfg = RetrieveConfig(mode=RetrieveMode.FTS, top_k=1, graph_expand=True, graph_depth=2)
    hop2_hits = retrieve(conn, "RRF 融合排序", scope=Scope.PUBLIC, config=hop2_cfg)
    graph_hits_2 = [h for h in hop2_hits if h.via_graph]
    assert [h.doc_id for h in graph_hits_2] == ["ff_graph", "ff_hop2"]
    assert graph_hits_2[0].score > graph_hits_2[1].score

    # 负分（hybrid_rerank 返回负 logit）时图扩展分数仍严格低于主召回
    neg_reranker = _ConstantReranker()
    neg_cfg = RetrieveConfig(
        mode=RetrieveMode.HYBRID_RERANK,
        top_k=1,
        rerank_keep_k=1,
        graph_expand=True,
        graph_depth=2,
    )
    neg_hits = retrieve(
        conn, "RRF 融合排序", scope=Scope.PUBLIC, embedder=emb, reranker=neg_reranker, config=neg_cfg
    )
    primary = [h for h in neg_hits if not h.via_graph]
    expanded = [h for h in neg_hits if h.via_graph]
    assert primary and expanded
    min_primary = min(h.score for h in primary)
    assert all(h.score < min_primary for h in expanded)


# ---------------------------------------------------------------------------
# Reranker 契约与异常校验
# ---------------------------------------------------------------------------


def test_reranker_factory_and_invalid_outputs(tmp_path: Path) -> None:
    fake = create_reranker(fake=True)
    assert isinstance(fake, FakeReranker)
    assert fake.model_name == f"fake/{DEFAULT_RERANKER_MODEL}"
    assert fake.score_pairs("检索", ["检索系统", "无关文本"])[0] > fake.score_pairs("检索", ["检索系统", "无关文本"])[1]

    real = create_reranker(fake=False, device="cpu")
    assert isinstance(real, CrossEncoderReranker)
    assert real.device == "cpu"

    conn, emb = _setup_corpus(tmp_path)
    cfg = RetrieveConfig(mode=RetrieveMode.HYBRID_RERANK, graph_expand=False, top_k=2, rerank_top_n=2)

    # 返回数量不匹配
    with pytest.raises(RetrievalError):
        retrieve(conn, "混合检索", scope=Scope.PUBLIC, embedder=emb, reranker=_ConstantReranker([1.0]), config=cfg)

    # 返回 NaN
    with pytest.raises(RetrievalError):
        retrieve(
            conn,
            "混合检索",
            scope=Scope.PUBLIC,
            embedder=emb,
            reranker=_ConstantReranker([math.nan, 0.5]),
            config=cfg,
        )


# ---------------------------------------------------------------------------
# 基本 scope 隔离
# ---------------------------------------------------------------------------


def test_public_scope_never_returns_private_docs(tmp_path: Path) -> None:
    conn, emb = _setup_corpus(tmp_path)
    # 即使人为注入一条 public -> private 链接，public scope 下图扩展也必须 0 泄漏
    conn.execute(
        "INSERT INTO links (src_doc_id, dst_doc_id, raw_target, link_type, visibility, context, is_resolved) "
        "VALUES ('ff_rag', 'plan_secret', 'plan_secret', 'wikilink', 'public', '', 1)"
    )
    conn.commit()

    reranker = create_reranker(fake=True)
    for mode in (RetrieveMode.FTS, RetrieveMode.VEC, RetrieveMode.HYBRID, RetrieveMode.HYBRID_RERANK):
        hits = retrieve(
            conn,
            "混合检索 私有学习计划",
            scope=Scope.PUBLIC,
            mode=mode,
            embedder=emb,
            reranker=reranker,
            config=RetrieveConfig(graph_expand=True, graph_depth=2),
        )
        assert hits
        assert all(h.visibility == Visibility.PUBLIC for h in hits)
        assert all(h.doc_id != "plan_secret" for h in hits)
