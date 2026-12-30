"""M4.2 渐进披露、时序消解与问答管线。

契约来源：docs/contracts/retrieval_and_query_spec.md（§2、§5）、
docs/contracts/schema.sql 与 src/second_brain/models.py。

设计要点：
- 两阶段渐进披露：Stage 1 探测索引摘要、分块召回与原子事实；Stage 2 按 token_budget 裁剪装填。
- 时序消解按 (visibility, topic) 独立执行；环状正式链原样抛出 TemporalCycleError。
- 严格校验模型引用真实性（防幻觉引用），无法核验时强制拒答。
- 隐私门禁：凡上下文含任意 private 证据，整次问答按 Visibility.PRIVATE 校验端点授权。
"""

from __future__ import annotations

import math
import sqlite3
import time
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from datetime import date
from typing import Any

from second_brain.core import temporal
from second_brain.core.retrieve import (
    Reranker,
    RetrieveConfig,
    _resolve_mode,
    _resolve_scope,
    retrieve,
)
from second_brain.index import fts
from second_brain.index.chunker import estimate_tokens
from second_brain.index.embedder import Embedder
from second_brain.index.tokenizer import tokenize
from second_brain.models import (
    Citation,
    FactRecord,
    FactStatus,
    QueryResult,
    RetrievalHit,
    RetrieveMode,
    Scope,
    SupersededWarning,
    VaultLayer,
    Visibility,
    normalize_text,
)

_TRUNCATION_SUFFIX = "...[truncated]"
_UNVERIFIED_REFUSAL_ANSWER = "现有知识库证据不足以可靠回答该问题，已拒绝作答。"
_EMPTY_QUESTION_ANSWER = "问题为空，无法执行检索与作答。"
_NO_EVIDENCE_ANSWER = "未在知识库中检索到相关证据，无法回答该问题。"
_LOW_SCORE_ANSWER = "检索到的证据相关性不足，已拒绝作答。"


class QueryError(RuntimeError):
    """问答管线错误基类；消息不得泄露私钥或私有正文。"""


class QueryConfigError(QueryError, ValueError):
    """问答配置或入参非法，或进入生成阶段时缺少 llm_client。"""


def _check_int(value: Any, *, name: str, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise QueryConfigError(f"{name} 必须是整数")
    if value < minimum:
        raise QueryConfigError(f"{name} 必须 >= {minimum}")
    return value


def _check_float(value: Any, *, name: str, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise QueryConfigError(f"{name} 必须是有限浮点数")
    number = float(value)
    if not math.isfinite(number):
        raise QueryConfigError(f"{name} 必须是有限浮点数")
    if minimum is not None and number < minimum:
        raise QueryConfigError(f"{name} 必须 >= {minimum}")
    return number


@dataclass(frozen=True, slots=True)
class QueryConfig:
    """渐进披露与问答管线配置。"""

    retrieve: RetrieveConfig = field(default_factory=RetrieveConfig)
    token_budget: int = 3500
    index_top_k: int = 8
    max_facts: int = 20
    min_evidence_score: float = 0.01
    min_fts_score: float = 0.0
    max_vec_distance: float = 1.5
    min_rerank_score: float = -5.0
    prefer_wiki: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.retrieve, RetrieveConfig):
            raise QueryConfigError("retrieve 必须是 RetrieveConfig 实例")
        _check_int(self.token_budget, name="token_budget", minimum=200)
        _check_int(self.index_top_k, name="index_top_k", minimum=1)
        _check_int(self.max_facts, name="max_facts", minimum=0)
        object.__setattr__(
            self,
            "min_evidence_score",
            _check_float(self.min_evidence_score, name="min_evidence_score"),
        )
        object.__setattr__(
            self,
            "min_fts_score",
            _check_float(self.min_fts_score, name="min_fts_score"),
        )
        object.__setattr__(
            self,
            "max_vec_distance",
            _check_float(self.max_vec_distance, name="max_vec_distance", minimum=0.0),
        )
        object.__setattr__(
            self,
            "min_rerank_score",
            _check_float(self.min_rerank_score, name="min_rerank_score"),
        )
        if not isinstance(self.prefer_wiki, bool):
            raise QueryConfigError("prefer_wiki 必须是布尔值")


@dataclass(frozen=True, slots=True)
class _EvidenceEntry:
    """送入模型的单条只读证据元数据，用于回填权威 Citation。"""

    evidence_id: str
    doc_id: str
    vault_path: str
    title: str
    visibility: Visibility
    chunk_id: str | None
    heading_path: str
    text: str
    score: float


# ---------------------------------------------------------------------------
# Stage 1 辅助：页面元数据、原子事实探测与时序消解
# ---------------------------------------------------------------------------


def _fetch_pages_by_ids(
    conn: sqlite3.Connection,
    doc_ids: Sequence[str],
    *,
    scope: Scope,
) -> dict[str, sqlite3.Row]:
    unique_ids = sorted(set(doc_ids))
    if not unique_ids:
        return {}
    placeholders = ",".join("?" for _ in unique_ids)
    params: list[Any] = list(unique_ids)
    clause = ""
    if scope != Scope.ALL:
        clause = " AND visibility = ?"
        params.append(scope.value)
    rows = conn.execute(
        f"SELECT doc_id, title, vault_path, layer, visibility, summary FROM pages "
        f"WHERE doc_id IN ({placeholders}){clause}",
        params,
    ).fetchall()
    return {row["doc_id"]: row for row in rows}


def _detect_candidate_topics(
    conn: sqlite3.Connection,
    question: str,
    matched_doc_ids: set[str],
    *,
    scope: Scope,
) -> list[tuple[str, str]]:
    """SQL 层按 scope 过滤探测相关 (visibility, topic)，排除未裁决/撤回事实。"""
    params: list[Any] = [FactStatus.CURRENT.value, FactStatus.SUPERSEDED.value]
    clause = ""
    if scope != Scope.ALL:
        clause = " AND visibility = ?"
        params.append(scope.value)
    rows = conn.execute(
        "SELECT visibility, topic, subject, source_doc_id FROM facts "
        f"WHERE status IN (?, ?){clause} ORDER BY visibility, topic, fact_id",
        params,
    ).fetchall()

    q_tokens = set(tokenize(question).split())
    topics: set[tuple[str, str]] = set()
    for row in rows:
        vis = row["visibility"]
        topic = row["topic"]
        if row["source_doc_id"] in matched_doc_ids:
            topics.add((vis, topic))
            continue
        if q_tokens:
            field_tokens = set(tokenize(topic).split()) | set(tokenize(row["subject"]).split())
            if q_tokens & field_tokens:
                topics.add((vis, topic))
    return sorted(topics)


def _trace_current_successor(
    conn: sqlite3.Connection,
    old_fact_id: str,
    *,
    visibility: str,
    limit: int = 64,
) -> FactRecord | None:
    """在同 visibility 内沿 supersedes_id 反向追溯至最终 current 事实。"""
    current_id = old_fact_id
    seen = {old_fact_id}
    for _ in range(limit):
        rows = conn.execute(
            "SELECT * FROM facts "
            "WHERE supersedes_id = ? AND visibility = ? AND status IN (?, ?) "
            "ORDER BY fact_id",
            (current_id, visibility, FactStatus.CURRENT.value, FactStatus.SUPERSEDED.value),
        ).fetchall()
        if not rows:
            return None
        next_fact: FactRecord | None = None
        for row in rows:
            candidate = temporal.fact_from_row(row)
            if candidate.status == FactStatus.CURRENT:
                return candidate
            if candidate.fact_id not in seen and next_fact is None:
                next_fact = candidate
        if next_fact is None:
            return None
        seen.add(next_fact.fact_id)
        current_id = next_fact.fact_id
    return None


def _resolve_facts_and_warnings(
    conn: sqlite3.Connection,
    candidate_topics: Sequence[tuple[str, str]],
    matched_doc_ids: set[str],
    *,
    as_of: str | None,
) -> tuple[list[FactRecord], list[FactRecord], list[SupersededWarning]]:
    """按 (visibility, topic) 独立执行时序消解并构造 superseded_warnings。"""
    effective_by_id: dict[str, FactRecord] = {}
    superseded_context_by_id: dict[str, FactRecord] = {}
    warnings_by_key: dict[tuple[str, str], SupersededWarning] = {}

    for vis_str, topic in candidate_topics:
        vis_enum = Visibility(vis_str)
        resolved = temporal.resolve_topic(
            conn,
            topic,
            scope=Scope(vis_str),
            as_of=as_of,
        )
        for fact in resolved:
            effective_by_id[fact.fact_id] = fact

        superseded_list = temporal.latest_superseded(conn, topic, visibility=vis_enum)
        for old_f in superseded_list:
            if old_f.source_doc_id not in matched_doc_ids and not resolved:
                continue
            cur_f = _trace_current_successor(conn, old_f.fact_id, visibility=vis_str)
            if cur_f is not None and cur_f.valid_from:
                reason = f"自 {cur_f.valid_from} 起已被最新事实替代"
            elif cur_f is not None:
                reason = "已被最新有效事实替代"
            else:
                reason = "该事实已标记为过期（superseded）"

            key = (old_f.topic, old_f.fact_id)
            warnings_by_key[key] = SupersededWarning(
                topic=old_f.topic,
                old_fact_id=old_f.fact_id,
                old_statement=old_f.statement,
                current_fact_id=cur_f.fact_id if cur_f is not None else None,
                current_statement=cur_f.statement if cur_f is not None else None,
                reason=reason,
            )
            if as_of is None:
                if cur_f is not None:
                    effective_by_id[cur_f.fact_id] = cur_f
                superseded_context_by_id[old_f.fact_id] = old_f

    effective_facts = sorted(effective_by_id.values(), key=lambda f: f.fact_id)
    superseded_context = [
        fact
        for fact in sorted(superseded_context_by_id.values(), key=lambda f: f.fact_id)
        if fact.fact_id not in effective_by_id
    ]
    warnings = [warnings_by_key[key] for key in sorted(warnings_by_key)]
    return effective_facts, superseded_context, warnings


def _below_mode_threshold(
    primary_hits: Sequence[RetrievalHit],
    *,
    mode: RetrieveMode,
    config: QueryConfig,
) -> bool:
    if not primary_hits:
        return True
    max_score = max(hit.score for hit in primary_hits)
    if mode == RetrieveMode.FTS:
        return max_score < config.min_fts_score
    if mode == RetrieveMode.VEC:
        return max_score < -config.max_vec_distance
    if mode == RetrieveMode.HYBRID:
        return max_score < config.min_evidence_score
    return max_score < config.min_rerank_score


# ---------------------------------------------------------------------------
# Stage 2 辅助：渐进披露与 token 预算裁剪
# ---------------------------------------------------------------------------


def _truncate_to_budget(text: str, max_tokens: int) -> str:
    if max_tokens <= 0:
        return ""
    if estimate_tokens(text) <= max_tokens:
        return text
    suffix_tokens = estimate_tokens(_TRUNCATION_SUFFIX)
    if max_tokens <= suffix_tokens:
        return _TRUNCATION_SUFFIX[: max(1, max_tokens)]
    lo, hi = 1, len(text)
    best = text[:1]
    while lo <= hi:
        mid = (lo + hi) // 2
        candidate = text[:mid] + _TRUNCATION_SUFFIX
        if estimate_tokens(candidate) <= max_tokens:
            best = candidate
            lo = mid + 1
        else:
            hi = mid - 1
    return best


def _fact_token_cost(fact: FactRecord, *, status_label: str) -> int:
    text = (
        f"{fact.topic} {fact.subject} {fact.predicate} {fact.object} "
        f"{fact.statement} {status_label} {fact.valid_from or ''} {fact.valid_to or ''}"
    )
    return max(1, estimate_tokens(text))


def _build_context(
    conn: sqlite3.Connection,
    *,
    scope: Scope,
    config: QueryConfig,
    effective_facts: Sequence[FactRecord],
    superseded_facts: Sequence[FactRecord],
    page_hits: Sequence[dict[str, Any]],
    hits: Sequence[RetrievalHit],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, _EvidenceEntry], int]:
    """按 P1(事实) → P2(摘要) → P3(主召回分块) → P4(图扩展分块) 在 token_budget 内装填。"""
    budget = config.token_budget
    used_tokens = 0
    evidence_map: dict[str, _EvidenceEntry] = {}
    facts_payload: list[dict[str, Any]] = []
    evidences_payload: list[dict[str, Any]] = []

    # 预加载事实与页面摘要对应的权威页面元数据（SQL 层带 visibility 过滤）
    needed_doc_ids = [
        *(f.source_doc_id for f in effective_facts),
        *(f.source_doc_id for f in superseded_facts),
        *(p["doc_id"] for p in page_hits),
    ]
    pages_meta = _fetch_pages_by_ids(conn, needed_doc_ids, scope=scope)

    # --- P1: 原子事实（上限 25% token_budget，最多 max_facts 条）---
    p1_cap = max(1, int(budget * 0.25))
    p1_used = 0
    fact_seq = 0
    ordered_facts: list[tuple[FactRecord, str]] = [
        *((fact, fact.status.value) for fact in effective_facts),
        *((fact, FactStatus.SUPERSEDED.value) for fact in superseded_facts),
    ]
    for fact, status_label in ordered_facts:
        if len(facts_payload) >= config.max_facts:
            break
        page = pages_meta.get(fact.source_doc_id)
        if page is None:
            continue
        cost = _fact_token_cost(fact, status_label=status_label)
        if p1_used + cost > p1_cap or used_tokens + cost > budget:
            continue
        fact_seq += 1
        fid = f"F{fact_seq}"
        facts_payload.append(
            {
                "evidence_id": fid,
                "fact_id": fact.fact_id,
                "topic": fact.topic,
                "subject": fact.subject,
                "predicate": fact.predicate,
                "object": fact.object,
                "statement": fact.statement,
                "status": status_label,
                "valid_from": fact.valid_from,
                "valid_to": fact.valid_to,
                "source_doc_id": fact.source_doc_id,
            }
        )
        evidence_map[fid] = _EvidenceEntry(
            evidence_id=fid,
            doc_id=fact.source_doc_id,
            vault_path=page["vault_path"],
            title=page["title"],
            visibility=fact.visibility,
            chunk_id=None,
            heading_path=fact.evidence_anchor,
            text=fact.statement,
            score=fact.confidence,
        )
        p1_used += cost
        used_tokens += cost

    # --- P2: 命中页面摘要（上限 15% token_budget）---
    p2_cap = max(1, int(budget * 0.15))
    p2_used = 0
    ev_seq = 0
    summary_candidates = [p for p in page_hits if str(p.get("summary", "")).strip()]
    if config.prefer_wiki:
        summary_candidates.sort(
            key=lambda p: (
                p["layer"] != VaultLayer.WIKI.value,
                -float(p["score"]),
                p["doc_id"],
            )
        )
    else:
        summary_candidates.sort(key=lambda p: (-float(p["score"]), p["doc_id"]))

    for page_hit in summary_candidates:
        page = pages_meta.get(page_hit["doc_id"])
        if page is None:
            continue
        summary_text = str(page_hit["summary"]).strip()
        cost = max(1, estimate_tokens(f"{page['title']} {summary_text}"))
        if p2_used + cost > p2_cap or used_tokens + cost > budget:
            continue
        ev_seq += 1
        eid = f"E{ev_seq}"
        evidences_payload.append(
            {
                "evidence_id": eid,
                "doc_id": page["doc_id"],
                "title": page["title"],
                "layer": page["layer"],
                "heading_path": "",
                "content": summary_text,
                "via_graph": False,
            }
        )
        evidence_map[eid] = _EvidenceEntry(
            evidence_id=eid,
            doc_id=page["doc_id"],
            vault_path=page["vault_path"],
            title=page["title"],
            visibility=Visibility(page["visibility"]),
            chunk_id=None,
            heading_path="",
            text=summary_text,
            score=float(page_hit["score"]),
        )
        p2_used += cost
        used_tokens += cost

    # --- P3: 主召回分块展开（via_graph=False）---
    primary_hits = [h for h in hits if not h.via_graph]
    if config.prefer_wiki:
        primary_hits.sort(
            key=lambda h: (h.layer != VaultLayer.WIKI, -h.score, h.chunk_id)
        )

    seen_chunks: set[str] = set()
    p3_added = 0
    for hit in primary_hits:
        if hit.chunk_id in seen_chunks:
            continue
        seen_chunks.add(hit.chunk_id)
        header_cost = estimate_tokens(f"{hit.title} {hit.heading_path}")
        content_text = hit.content
        cost = max(1, header_cost + estimate_tokens(content_text))
        if used_tokens + cost > budget:
            if p3_added == 0 and not evidences_payload:
                remaining = budget - used_tokens - header_cost
                if remaining > 0:
                    content_text = _truncate_to_budget(content_text, remaining)
                    cost = max(1, header_cost + estimate_tokens(content_text))
                else:
                    continue
            else:
                continue
        ev_seq += 1
        eid = f"E{ev_seq}"
        evidences_payload.append(
            {
                "evidence_id": eid,
                "doc_id": hit.doc_id,
                "title": hit.title,
                "layer": hit.layer.value,
                "heading_path": hit.heading_path,
                "content": content_text,
                "via_graph": False,
            }
        )
        evidence_map[eid] = _EvidenceEntry(
            evidence_id=eid,
            doc_id=hit.doc_id,
            vault_path=hit.vault_path,
            title=hit.title,
            visibility=hit.visibility,
            chunk_id=hit.chunk_id,
            heading_path=hit.heading_path,
            text=content_text,
            score=hit.score,
        )
        used_tokens += cost
        p3_added += 1

    # --- P4: 图邻域扩展分块（via_graph=True，仅消耗剩余预算）---
    for hit in hits:
        if not hit.via_graph or hit.chunk_id in seen_chunks:
            continue
        seen_chunks.add(hit.chunk_id)
        cost = max(1, estimate_tokens(f"{hit.title} {hit.heading_path} {hit.content}"))
        if used_tokens + cost > budget:
            continue
        ev_seq += 1
        eid = f"E{ev_seq}"
        evidences_payload.append(
            {
                "evidence_id": eid,
                "doc_id": hit.doc_id,
                "title": hit.title,
                "layer": hit.layer.value,
                "heading_path": hit.heading_path,
                "content": hit.content,
                "via_graph": True,
            }
        )
        evidence_map[eid] = _EvidenceEntry(
            evidence_id=eid,
            doc_id=hit.doc_id,
            vault_path=hit.vault_path,
            title=hit.title,
            visibility=hit.visibility,
            chunk_id=hit.chunk_id,
            heading_path=hit.heading_path,
            text=hit.content,
            score=hit.score,
        )
        used_tokens += cost

    expanded_count = len(evidences_payload) if evidences_payload else len(facts_payload)
    return facts_payload, evidences_payload, evidence_map, expanded_count


# ---------------------------------------------------------------------------
# Citation 真实性校验
# ---------------------------------------------------------------------------


def _verify_citations(
    raw_citations: Sequence[Any],
    evidence_map: dict[str, _EvidenceEntry],
) -> list[Citation]:
    verified: list[Citation] = []
    seen_keys: set[tuple[str, str | None]] = set()
    for item in raw_citations:
        entry = evidence_map.get(item.evidence_id)
        if entry is None:
            continue
        dedupe_key = (entry.doc_id, entry.chunk_id)
        if dedupe_key in seen_keys:
            continue
        seen_keys.add(dedupe_key)

        norm_entry = normalize_text(entry.text)
        norm_quote = normalize_text(item.quote)
        quote = norm_quote[:120] if (norm_quote and norm_quote in norm_entry) else norm_entry[:120]
        verified.append(
            Citation(
                doc_id=entry.doc_id,
                vault_path=entry.vault_path,
                title=entry.title,
                visibility=entry.visibility,
                chunk_id=entry.chunk_id,
                heading_path=entry.heading_path,
                quote=quote,
                score=entry.score,
            )
        )
    return verified


def _latency_ms(started: float) -> int:
    return max(0, int((time.perf_counter() - started) * 1000))


# ---------------------------------------------------------------------------
# 主入口
# ---------------------------------------------------------------------------


def query(
    conn: sqlite3.Connection,
    question: str,
    *,
    scope: Scope | str = Scope.PUBLIC,
    mode: RetrieveMode | str | None = None,
    embedder: Embedder | None = None,
    reranker: Reranker | None = None,
    llm_client: Any | None = None,
    config: QueryConfig | None = None,
    as_of: str | date | None = None,
) -> QueryResult:
    """执行两阶段渐进披露、时序消解、问答生成与引用核验。"""
    started = time.perf_counter()
    try:
        resolved_scope = _resolve_scope(scope)
    except ValueError as exc:
        raise QueryConfigError(str(exc)) from None

    if config is None:
        base_mode = RetrieveMode.HYBRID if mode is None else _resolve_mode(mode)
        cfg = QueryConfig(retrieve=RetrieveConfig(mode=base_mode))
    else:
        if not isinstance(config, QueryConfig):
            raise QueryConfigError("config 必须是 QueryConfig 实例")
        if mode is not None:
            cfg = replace(config, retrieve=replace(config.retrieve, mode=_resolve_mode(mode)))
        else:
            cfg = config

    effective_mode = cfg.retrieve.mode
    moment = temporal.normalize_date(as_of)

    if not isinstance(question, str):
        raise QueryConfigError("question 必须是字符串")
    if not question.strip():
        return QueryResult(
            question=question,
            scope=resolved_scope,
            mode=effective_mode,
            answer=_EMPTY_QUESTION_ANSWER,
            citations=[],
            superseded_warnings=[],
            refused=True,
            refusal_reason="empty_question",
            latency_ms=_latency_ms(started),
        )

    # --- Stage 1: 索引摘要 + 块级召回 + 原子事实与时序消解 ---
    page_hits = fts.search_pages(
        conn,
        question,
        scope=resolved_scope,
        limit=cfg.index_top_k,
    )
    hits = retrieve(
        conn,
        question,
        scope=resolved_scope,
        mode=effective_mode,
        embedder=embedder,
        reranker=reranker,
        config=cfg.retrieve,
    )
    retrieved_count = len(hits)

    matched_doc_ids = {p["doc_id"] for p in page_hits} | {h.doc_id for h in hits}
    candidate_topics = _detect_candidate_topics(
        conn,
        question,
        matched_doc_ids,
        scope=resolved_scope,
    )
    effective_facts, superseded_context, warnings = _resolve_facts_and_warnings(
        conn,
        candidate_topics,
        matched_doc_ids,
        as_of=moment,
    )

    # --- 前置拒答（零 LLM 调用）---
    if not hits and not effective_facts:
        return QueryResult(
            question=question,
            scope=resolved_scope,
            mode=effective_mode,
            answer=_NO_EVIDENCE_ANSWER,
            citations=[],
            superseded_warnings=warnings,
            refused=True,
            refusal_reason="no_evidence",
            retrieved_count=retrieved_count,
            expanded_count=0,
            latency_ms=_latency_ms(started),
        )

    primary_hits = [h for h in hits if not h.via_graph]
    if not effective_facts and _below_mode_threshold(
        primary_hits, mode=effective_mode, config=cfg
    ):
        return QueryResult(
            question=question,
            scope=resolved_scope,
            mode=effective_mode,
            answer=_LOW_SCORE_ANSWER,
            citations=[],
            superseded_warnings=warnings,
            refused=True,
            refusal_reason="low_evidence_score",
            retrieved_count=retrieved_count,
            expanded_count=0,
            latency_ms=_latency_ms(started),
        )

    if llm_client is None:
        raise QueryConfigError("进入问答生成阶段必须提供 llm_client")

    # --- Stage 2: 按 token_budget 裁剪展开 ---
    facts_payload, evidences_payload, evidence_map, expanded_count = _build_context(
        conn,
        scope=resolved_scope,
        config=cfg,
        effective_facts=effective_facts,
        superseded_facts=superseded_context,
        page_hits=page_hits,
        hits=hits,
    )

    # 隐私门禁：凡私有范围或上下文混入任意 private 证据，必须按 PRIVATE 校验端点
    has_private_evidence = any(
        entry.visibility == Visibility.PRIVATE for entry in evidence_map.values()
    )
    llm_visibility = (
        Visibility.PRIVATE
        if (resolved_scope == Scope.PRIVATE or has_private_evidence)
        else Visibility.PUBLIC
    )

    response = llm_client.answer(
        question=question,
        context={
            "as_of": moment,
            "facts": facts_payload,
            "evidences": evidences_payload,
        },
        visibility=llm_visibility,
    )
    prompt_tokens = response.prompt_tokens if response.prompt_tokens is not None else 0
    completion_tokens = response.completion_tokens if response.completion_tokens is not None else 0

    payload = response.payload
    if payload.refused:
        reason = (payload.refusal_reason or "").strip() or "insufficient_evidence"
        return QueryResult(
            question=question,
            scope=resolved_scope,
            mode=effective_mode,
            answer=payload.answer,
            citations=[],
            superseded_warnings=warnings,
            refused=True,
            refusal_reason=reason,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            latency_ms=_latency_ms(started),
            retrieved_count=retrieved_count,
            expanded_count=expanded_count,
        )

    verified_citations = _verify_citations(payload.citations, evidence_map)
    if not verified_citations:
        return QueryResult(
            question=question,
            scope=resolved_scope,
            mode=effective_mode,
            answer=_UNVERIFIED_REFUSAL_ANSWER,
            citations=[],
            superseded_warnings=warnings,
            refused=True,
            refusal_reason="unverified_citations",
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            latency_ms=_latency_ms(started),
            retrieved_count=retrieved_count,
            expanded_count=expanded_count,
        )

    return QueryResult(
        question=question,
        scope=resolved_scope,
        mode=effective_mode,
        answer=payload.answer,
        citations=verified_citations,
        superseded_warnings=warnings,
        refused=False,
        refusal_reason=None,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        latency_ms=_latency_ms(started),
        retrieved_count=retrieved_count,
        expanded_count=expanded_count,
    )


__all__ = [
    "QueryConfig",
    "QueryConfigError",
    "QueryError",
    "query",
]
