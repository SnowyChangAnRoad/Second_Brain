"""M3.3-D 编译主流程：单篇/批量 ingest、指纹跳过、真源落盘、事实与审核事务、目录与日志。

契约来源：docs/contracts/prompt_specs.md（P）、docs/contracts/vault_and_schema.md（V）、
docs/contracts/schema.sql（D）、src/second_brain/models.py（M），以及前卡的
`core/temporal.py`、`core/conflicts.py`、`core/wiki_store.py`。

边界纪律：
- 只处理显式授权的单一可见范围，拒绝 `all`；路径必须落在该范围 raw 根目录内。
- 不为子集使用 `sync_vault` / `index_vault` / `prune_missing_pages` 做全库扫描。
- 真源先落盘，再由独立 SQL 事务写入事实与审核，最后做派生同步、目录与日志。
- 日志与返回值只含 ID、计数与错误码，不回显正文、标题或本机绝对路径。
"""

from __future__ import annotations

import argparse
import os
import sqlite3
import tomllib
import uuid
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from second_brain.core import conflicts, wiki_store
from second_brain.core.temporal import fact_from_row
from second_brain.index import db, fts, graph
from second_brain.index import embedder as embedder_ops
from second_brain.index.embedder import EmbeddingError, create_embedder
from second_brain.llm.client import (
    SYSTEM_PROMPT,
    LLMClient,
    LLMError,
    LLMRequestError,
    LLMResponseError,
)
from second_brain.models import (
    ConflictType,
    FactRecord,
    FactStatus,
    IngestResult,
    ReviewItem,
    ReviewStatus,
    Scope,
    SourceType,
    VaultDocument,
    VaultLayer,
    Visibility,
    compute_source_hash,
)

LOCAL_TZ = timezone(timedelta(hours=8))
DEFAULT_DB_PATH = "data/brain.db"
DEFAULT_VAULT_DIR = "vault"
DEFAULT_MODEL_NAME = "BAAI/bge-small-zh-v1.5"
DEFAULT_DIMENSION = 512
DEFAULT_BATCH_SIZE = 32
INDEX_NAME = "index.md"
LOG_NAME = "log.md"

_FACT_UPSERT = """
INSERT INTO facts (
    fact_id, topic, subject, predicate, object, statement, visibility, source_doc_id,
    evidence_quote, evidence_anchor, valid_from, valid_to, status, supersedes_id,
    confidence, extracted_by, created_at, updated_at
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(fact_id) DO UPDATE SET
    topic = excluded.topic,
    subject = excluded.subject,
    predicate = excluded.predicate,
    object = excluded.object,
    statement = excluded.statement,
    visibility = excluded.visibility,
    source_doc_id = excluded.source_doc_id,
    evidence_quote = excluded.evidence_quote,
    evidence_anchor = excluded.evidence_anchor,
    valid_from = excluded.valid_from,
    valid_to = excluded.valid_to,
    status = excluded.status,
    supersedes_id = excluded.supersedes_id,
    confidence = excluded.confidence,
    extracted_by = excluded.extracted_by,
    created_at = excluded.created_at,
    updated_at = excluded.updated_at
"""

_REVIEW_UPSERT = """
INSERT INTO review_queue (
    review_id, visibility, topic, conflict_type, existing_fact_id, proposed_fact_id,
    reason, evidence_summary, status, resolution_note, created_at, resolved_at
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(review_id) DO UPDATE SET
    visibility = excluded.visibility,
    topic = excluded.topic,
    conflict_type = excluded.conflict_type,
    existing_fact_id = excluded.existing_fact_id,
    proposed_fact_id = excluded.proposed_fact_id,
    reason = excluded.reason,
    evidence_summary = excluded.evidence_summary,
    status = excluded.status,
    resolution_note = excluded.resolution_note,
    created_at = excluded.created_at,
    resolved_at = excluded.resolved_at
"""


class IngestError(Exception):
    """编译流程的稳定错误码；不携带正文、标题或绝对路径。"""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _log_time() -> str:
    return datetime.now(LOCAL_TZ).isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# 范围、路径与运行配置
# ---------------------------------------------------------------------------


def scope_visibility(scope: Scope | Visibility | str) -> Visibility:
    """M3 写操作每次只接受 public 或 private；拒绝 all。"""
    if isinstance(scope, Visibility):
        return scope
    try:
        resolved = Scope(str(scope))
    except ValueError:
        raise IngestError("invalid_scope") from None
    if resolved == Scope.ALL:
        raise IngestError("scope_all_rejected")
    return Visibility(resolved.value)


def raw_root(vault_root: Path | str, scope: Scope | Visibility | str) -> Path:
    return Path(vault_root) / scope_visibility(scope).value / "raw"


def resolve_raw_path(
    vault_root: Path | str, scope: Scope | Visibility | str, rel_path: str | Path
) -> tuple[Path, str]:
    """把相对该范围 raw 根的路径解析为真实文件，拒绝穿越与链接逃逸。"""
    visibility = scope_visibility(scope)
    text = str(rel_path).replace("\\", "/").strip()
    if not text or text.startswith("/") or ":" in text:
        raise IngestError("invalid_path")
    parts = text.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise IngestError("invalid_path")
    base = Path(vault_root) / visibility.value / "raw"
    base_resolved = base.resolve()
    candidate = (base / text).resolve()
    if not candidate.is_relative_to(base_resolved):
        raise IngestError("path_escape")
    if not candidate.is_file() or candidate.suffix.lower() != ".md":
        raise IngestError("not_a_markdown_file")
    rel = candidate.relative_to(base_resolved).as_posix()
    return candidate, rel


def list_raw_paths(
    vault_root: Path | str,
    scope: Scope | Visibility | str,
    *,
    source_type: SourceType | None = None,
) -> list[str]:
    """列出该范围 raw 根下全部 `.md` 的相对路径（按稳定顺序）。"""
    base = raw_root(vault_root, scope)
    if not base.is_dir():
        return []
    paths: list[str] = []
    for candidate in sorted(base.glob("**/*.md"), key=lambda p: p.as_posix()):
        paths.append(candidate.relative_to(base).as_posix())
    if source_type is None:
        return paths
    filtered: list[str] = []
    for rel in paths:
        doc = db.load_vault_document(base / rel, vault_root=Path(vault_root))
        if doc.frontmatter.source_type == source_type:
            filtered.append(rel)
    return filtered


def load_runtime_config() -> dict[str, Any]:
    """读取本地配置：显式 `SB_CONFIG_PATH` 优先且不回退，否则用本地/示例配置。"""
    explicit = os.environ.get("SB_CONFIG_PATH")
    candidates = [explicit] if explicit else ["config.local.toml", "config.example.toml"]
    for candidate in candidates:
        path = Path(candidate)
        if path.is_file():
            with path.open("rb") as stream:
                return tomllib.load(stream)
    return {}


def _config_paths(config: dict[str, Any]) -> tuple[Path, Path]:
    paths = config.get("paths", {}) if isinstance(config, dict) else {}
    vault = Path(str(paths.get("vault_dir", DEFAULT_VAULT_DIR)))
    database = Path(str(paths.get("db_path", DEFAULT_DB_PATH)))
    return vault, database


def _config_embedding(config: dict[str, Any]) -> tuple[str, int, int]:
    section = config.get("embedding", {}) if isinstance(config, dict) else {}
    model = str(section.get("model_name", DEFAULT_MODEL_NAME))
    dimension = int(section.get("dimension", DEFAULT_DIMENSION))
    batch_size = int(section.get("batch_size", DEFAULT_BATCH_SIZE))
    return model, dimension, batch_size


# ---------------------------------------------------------------------------
# 指纹与客户端元数据
# ---------------------------------------------------------------------------


def _client_model(client: Any) -> str:
    for attr in ("model_name", "model", "_model"):
        value = getattr(client, attr, None)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return "unknown"


def _client_parameters(client: Any) -> dict[str, Any]:
    params: dict[str, Any] = {}
    for public, private in (("temperature", "_temperature"), ("max_tokens", "_max_tokens")):
        value = getattr(client, public, None)
        if value is None:
            value = getattr(client, private, None)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            params[public] = value
    # 开关 thinking 等供应商专有参数会改变输出，必须进入指纹，否则会误判 skip。
    extra_body = getattr(client, "extra_body", None)
    if extra_body is None:
        extra_body = getattr(client, "_extra_body", None)
    if isinstance(extra_body, dict) and extra_body:
        params["extra_body"] = extra_body
    return params


def compute_document_fingerprint(client: Any, *, title: str, body: str) -> str:
    return wiki_store.compute_fingerprint(
        title=title,
        body=body,
        model=_client_model(client),
        system_prompt=SYSTEM_PROMPT,
        parameters=_client_parameters(client),
    )


# ---------------------------------------------------------------------------
# 目录与日志
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class IndexEntry:
    layer: str
    source_type: str
    doc_id: str
    title: str
    rel_link: str
    updated_at: str
    status: str
    summary: str


def _one_line(text: str, limit: int = 120) -> str:
    collapsed = " ".join(text.split())
    return collapsed[:limit]


def collect_scope_entries(vault_root: Path | str, scope: Scope | Visibility | str) -> list[IndexEntry]:
    """扫描同范围 raw/wiki 全部 Markdown；任何一篇无法解析都阻断正式写入。"""
    visibility = scope_visibility(scope)
    base = Path(vault_root) / visibility.value
    entries: list[IndexEntry] = []
    for layer in (VaultLayer.RAW, VaultLayer.WIKI):
        directory = base / layer.value
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("**/*.md"), key=lambda p: p.as_posix()):
            try:
                doc = db.load_vault_document(path, vault_root=Path(vault_root))
            except ValueError as exc:
                raise IngestError("index_incomplete") from exc
            fm = doc.frontmatter
            if fm.visibility != visibility or fm.layer != layer:
                raise IngestError("index_incomplete")
            entries.append(
                IndexEntry(
                    layer=layer.value,
                    source_type=fm.source_type.value,
                    doc_id=fm.id,
                    title=fm.title,
                    rel_link=path.relative_to(base).as_posix(),
                    updated_at=fm.updated_at,
                    status=fm.status.value,
                    summary=_one_line(fm.summary or fm.description),
                )
            )
    return entries


def render_index(entries: Sequence[IndexEntry], *, scope: Scope | Visibility | str) -> str:
    visibility = scope_visibility(scope)
    lines = [
        f"# {visibility.value} 知识库目录",
        "",
        "> 由 `ingest` 确定性生成，请勿手工编辑。",
        "",
    ]
    for layer in (VaultLayer.WIKI.value, VaultLayer.RAW.value):
        subset = [entry for entry in entries if entry.layer == layer]
        lines.extend([f"## {layer}", ""])
        if not subset:
            lines.extend(["（暂无页面）", ""])
            continue
        for source_type in sorted({entry.source_type for entry in subset}):
            lines.extend([f"### {source_type}", ""])
            for entry in sorted(
                (item for item in subset if item.source_type == source_type),
                key=lambda item: item.doc_id,
            ):
                line = (
                    f"- [{entry.title}]({entry.rel_link}) · `{entry.doc_id}` · "
                    f"{entry.updated_at} · {entry.status}"
                )
                if entry.summary:
                    line += f" · {entry.summary}"
                lines.append(line)
            lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(text)
    os.replace(temporary, path)


def refresh_index(vault_root: Path | str, scope: Scope | Visibility | str) -> Path:
    visibility = scope_visibility(scope)
    entries = collect_scope_entries(vault_root, visibility)
    path = Path(vault_root) / visibility.value / INDEX_NAME
    _atomic_write_text(path, render_index(entries, scope=visibility))
    return path


def append_log(vault_root: Path | str, scope: Scope | Visibility | str, line: str) -> Path:
    visibility = scope_visibility(scope)
    path = Path(vault_root) / visibility.value / LOG_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    prefix = ""
    if path.exists():
        data = path.read_bytes()
        if data and not data.endswith(b"\n"):
            prefix = "\n"
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(prefix + line.rstrip("\n") + "\n")
    return path


# ---------------------------------------------------------------------------
# 数据库状态检查与恢复
# ---------------------------------------------------------------------------


def _db_facts_for_source(conn: sqlite3.Connection, doc_id: str) -> dict[str, FactRecord]:
    rows = conn.execute(
        "SELECT * FROM facts WHERE source_doc_id = ? ORDER BY fact_id", (doc_id,)
    ).fetchall()
    return {row["fact_id"]: fact_from_row(row) for row in rows}


def _db_reviews_for_source(conn: sqlite3.Connection, doc_id: str) -> dict[str, ReviewItem]:
    rows = conn.execute(
        "SELECT r.* FROM review_queue r JOIN facts f ON f.fact_id = r.proposed_fact_id "
        "WHERE f.source_doc_id = ? ORDER BY r.review_id",
        (doc_id,),
    ).fetchall()
    return {row["review_id"]: ReviewItem.model_validate(dict(row)) for row in rows}


def _pages_row(conn: sqlite3.Connection, doc_id: str) -> sqlite3.Row | None:
    return conn.execute(
        "SELECT visibility, layer, file_hash FROM pages WHERE doc_id = ?", (doc_id,)
    ).fetchone()


def _matches_snapshot(conn: sqlite3.Connection, snapshot: wiki_store.WikiSnapshot) -> bool:
    page = _pages_row(conn, snapshot.wiki_doc_id)
    if page is None or page["layer"] != VaultLayer.WIKI.value:
        return False
    expected = {entry.fact.fact_id: entry.fact for entry in snapshot.facts}
    if _db_facts_for_source(conn, snapshot.raw_doc_id) != expected:
        return False
    expected_reviews = {item.review_id: item for item in snapshot.reviews}
    return _db_reviews_for_source(conn, snapshot.raw_doc_id) == expected_reviews


def _chunk_counts(conn: sqlite3.Connection, doc_id: str) -> tuple[int, int]:
    chunks = conn.execute(
        "SELECT count(*) AS n FROM chunks WHERE doc_id = ?", (doc_id,)
    ).fetchone()["n"]
    vectors = conn.execute(
        "SELECT count(*) AS n FROM chunk_vec_map WHERE doc_id = ?", (doc_id,)
    ).fetchone()["n"]
    return int(chunks), int(vectors)


def _artifacts_intact(
    conn: sqlite3.Connection,
    *,
    raw_doc: VaultDocument,
    wiki_doc: VaultDocument,
    snapshot: wiki_store.WikiSnapshot,
) -> bool:
    """指纹未变时判断产物是否完好：页面、事实、审核、分块与向量都要对得上。"""
    raw_page = _pages_row(conn, raw_doc.frontmatter.id)
    if raw_page is None or raw_page["file_hash"] != raw_doc.file_hash:
        return False
    wiki_page = _pages_row(conn, wiki_doc.frontmatter.id)
    if wiki_page is None or wiki_page["file_hash"] != wiki_doc.file_hash:
        return False
    if not _matches_snapshot(conn, snapshot):
        return False
    for doc_id in (raw_doc.frontmatter.id, wiki_doc.frontmatter.id):
        chunks, vectors = _chunk_counts(conn, doc_id)
        if chunks == 0 or chunks != vectors:
            return False
    return True


def _load_doc_by_id(conn: sqlite3.Connection, doc_id: str, vault_root: Path) -> VaultDocument | None:
    row = conn.execute("SELECT vault_path FROM pages WHERE doc_id = ?", (doc_id,)).fetchone()
    if row is None:
        return None
    path = vault_root / row["vault_path"]
    if not path.is_file():
        return None
    return db.load_vault_document(path, vault_root=vault_root)


def recover_scope(conn: sqlite3.Connection, *, vault_root: Path, visibility: Visibility) -> None:
    """库丢失但生成页仍在时：先补 pages，再从快照恢复事实与审核（零 LLM）。"""
    snapshots = wiki_store.load_scope_snapshots(vault_root=vault_root, scope=visibility)
    if not snapshots:
        return
    raw_by_id: dict[str, VaultDocument] = {}
    for candidate in sorted(
        (vault_root / visibility.value / "raw").glob("**/*.md"), key=lambda p: p.as_posix()
    ):
        loaded = db.load_vault_document(candidate, vault_root=vault_root)
        raw_by_id[loaded.frontmatter.id] = loaded
    for snapshot in snapshots:
        wiki_doc = _load_doc_by_id(conn, snapshot.wiki_doc_id, vault_root)
        if wiki_doc is None:
            wiki_path = vault_root / snapshot.vault_path
            if not wiki_path.is_file():
                raise IngestError("recover_missing_wiki")
            wiki_doc = db.load_vault_document(wiki_path, vault_root=vault_root)
            fts.sync_document(conn, wiki_doc)
        raw_doc = raw_by_id.get(snapshot.raw_doc_id)
        if raw_doc is None:
            raise IngestError("recover_missing_raw")
        if _pages_row(conn, raw_doc.frontmatter.id) is None:
            fts.sync_document(conn, raw_doc)
    wiki_store.restore_scope(conn, vault_root=vault_root, scope=visibility)


# ---------------------------------------------------------------------------
# 事实与审核构建
# ---------------------------------------------------------------------------


@dataclass
class ExtractionPlan:
    """一次抽取落库前的完整计划。"""

    facts: list[FactRecord] = field(default_factory=list)
    new_fact_ids: list[str] = field(default_factory=list)
    reviews: list[ReviewItem] = field(default_factory=list)
    identities: dict[str, tuple[str | None, ...]] = field(default_factory=dict)
    rejection_reasons: Counter[str] = field(default_factory=Counter)
    dropped_facts: list[str] = field(default_factory=list)
    queued_reviews: int = 0


def _current_pool(conn: sqlite3.Connection, visibility: Visibility) -> list[FactRecord]:
    rows = conn.execute(
        "SELECT * FROM facts WHERE visibility = ? AND status = ? ORDER BY fact_id",
        (visibility.value, FactStatus.CURRENT.value),
    ).fetchall()
    return [fact_from_row(row) for row in rows]


def _fact_row(fact: FactRecord, *, supersedes_id: str | None) -> tuple[Any, ...]:
    return (
        fact.fact_id,
        fact.topic,
        fact.subject,
        fact.predicate,
        fact.object,
        fact.statement,
        fact.visibility.value,
        fact.source_doc_id,
        fact.evidence_quote,
        fact.evidence_anchor,
        fact.valid_from,
        fact.valid_to,
        fact.status.value,
        supersedes_id,
        fact.confidence,
        fact.extracted_by,
        fact.created_at,
        fact.updated_at,
    )


def _review_row(item: ReviewItem) -> tuple[Any, ...]:
    return (
        item.review_id,
        item.visibility.value,
        item.topic,
        item.conflict_type.value,
        item.existing_fact_id,
        item.proposed_fact_id,
        item.reason,
        item.evidence_summary,
        item.status.value,
        item.resolution_note,
        item.created_at,
        item.resolved_at,
    )


def build_plan(
    conn: sqlite3.Connection,
    *,
    raw_doc: VaultDocument,
    payload: Any,
    prior: wiki_store.WikiSnapshot | None,
    model: str,
) -> ExtractionPlan:
    """核验证据、复用历史身份、按首次出现位置稳定判冲突。"""
    fm = raw_doc.frontmatter
    visibility = fm.visibility
    plan = ExtractionPlan()
    prior_facts = {entry.fact.fact_id: entry.fact for entry in prior.facts} if prior else {}
    prior_reviews = {item.review_id: item for item in prior.reviews} if prior else {}
    if prior is not None:
        for entry in prior.facts:
            plan.identities[entry.fact.fact_id] = entry.identity

    verified: list[tuple[int, str, Any, str]] = []
    seen_ids: set[str] = set()
    for item in payload.facts:
        check = conflicts.verify_evidence(raw_doc.body, item)
        if not check.ok:
            plan.rejection_reasons[check.reason or "unknown"] += 1
            continue
        fact_id = conflicts.make_fact_id(fm.id, item)
        if fact_id in seen_ids:
            continue
        seen_ids.add(fact_id)
        verified.append((raw_doc.body.find(item.evidence_quote), fact_id, item, check.anchor or ""))
    verified.sort(key=lambda entry: (entry[0], entry[1]))

    now = _now()
    for _, fact_id, item, anchor in verified:
        existing = prior_facts.get(fact_id)
        if existing is not None:
            plan.facts.append(existing)
            continue
        plan.facts.append(
            FactRecord(
                fact_id=fact_id,
                topic=item.topic,
                subject=item.subject,
                predicate=item.predicate,
                object=item.object,
                statement=item.statement,
                visibility=visibility,
                source_doc_id=fm.id,
                evidence_quote=item.evidence_quote,
                evidence_anchor=anchor,
                valid_from=item.valid_from,
                valid_to=item.valid_to,
                status=FactStatus.CURRENT,
                supersedes_id=None,
                confidence=item.confidence,
                extracted_by=model,
                created_at=now,
                updated_at=now,
            )
        )
        plan.new_fact_ids.append(fact_id)

    for fact in plan.facts:
        if fact.fact_id in prior_facts:
            check = conflicts.verify_evidence(raw_doc.body, fact)
            if not check.ok:
                # 来源漂移：原摘录已无法在新正文定位，停止本篇更新。
                raise IngestError("source_drift")

    # 重抽时未再提及的历史事实：仍能定位就原样保留（只修锚点），定位不到即报告来源漂移。
    verified_ids = {fact_id for _, fact_id, _, _ in verified}
    for fact_id in sorted(prior_facts):
        if fact_id in verified_ids:
            continue
        old_fact = prior_facts[fact_id]
        check = conflicts.verify_evidence(raw_doc.body, old_fact)
        if not check.ok:
            raise IngestError("source_drift")
        if check.anchor != old_fact.evidence_anchor:
            old_fact = old_fact.model_copy(update={"evidence_anchor": check.anchor})
        plan.facts.append(old_fact)
        plan.dropped_facts.append(fact_id)

    pool = _current_pool(conn, visibility)
    by_key: dict[tuple[str, str, str], list[FactRecord]] = {}
    for fact in pool:
        key = (
            conflicts.normalize_compare_text(fact.topic),
            conflicts.normalize_compare_text(fact.subject),
            conflicts.normalize_compare_text(fact.predicate),
        )
        by_key.setdefault(key, []).append(fact)

    new_facts = [fact for fact in plan.facts if fact.fact_id in plan.new_fact_ids]
    for fact in new_facts:
        key = (
            conflicts.normalize_compare_text(fact.topic),
            conflicts.normalize_compare_text(fact.subject),
            conflicts.normalize_compare_text(fact.predicate),
        )
        pairs: list[tuple[FactRecord, ConflictType]] = []
        for old in by_key.get(key, []):
            if old.fact_id == fact.fact_id:
                continue
            conflict = conflicts.classify_pair(old, fact)
            if conflict is None:
                continue
            pairs.append((old, conflict))
        pairs.sort(key=lambda pair: pair[0].fact_id)
        if not pairs:
            # 只有成为 current 的新事实才参与后续比较池。
            by_key.setdefault(key, []).append(fact)
            continue
        pointer = pairs[0][0].fact_id
        fact.status = FactStatus.NEEDS_REVIEW
        fact.supersedes_id = pointer
        for old, conflict_type in pairs:
            review_id = conflicts.make_review_id(fact.fact_id, old.fact_id)
            existing_review = prior_reviews.get(review_id)
            if existing_review is not None:
                plan.reviews.append(existing_review)
                continue
            plan.reviews.append(
                ReviewItem(
                    review_id=review_id,
                    visibility=visibility,
                    topic=fact.topic,
                    conflict_type=conflict_type,
                    existing_fact_id=old.fact_id,
                    proposed_fact_id=fact.fact_id,
                    reason=conflict_type.value,
                    evidence_summary="",
                    status=ReviewStatus.PENDING,
                    resolution_note="",
                    created_at=now,
                    resolved_at=None,
                )
            )
            plan.queued_reviews += 1

    merged = {item.review_id: item for item in plan.reviews}
    for item in prior_reviews.values():
        merged.setdefault(item.review_id, item)
    plan.reviews = [merged[key] for key in sorted(merged)]

    plan.dropped_facts.sort()
    return plan


def write_facts_and_reviews(
    conn: sqlite3.Connection, plan: ExtractionPlan, *, visibility: Visibility
) -> None:
    """成组写入事实与审核：先全部事实（暂空指针），再回填指针，最后审核项。"""
    with conn:
        for fact in plan.facts:
            conn.execute(_FACT_UPSERT, _fact_row(fact, supersedes_id=None))
        for fact in plan.facts:
            conn.execute(
                "UPDATE facts SET supersedes_id = ?, status = ? WHERE fact_id = ?",
                (fact.supersedes_id, fact.status.value, fact.fact_id),
            )
        for item in plan.reviews:
            conn.execute(_REVIEW_UPSERT, _review_row(item))


# ---------------------------------------------------------------------------
# 派生同步
# ---------------------------------------------------------------------------


def _unresolved_sources(conn: sqlite3.Connection, visibility: Visibility) -> list[str]:
    rows = conn.execute(
        "SELECT DISTINCT src_doc_id FROM links WHERE visibility = ? AND is_resolved = 0 "
        "ORDER BY src_doc_id",
        (visibility.value,),
    ).fetchall()
    return [row["src_doc_id"] for row in rows]


def sync_derived(
    conn: sqlite3.Connection,
    *,
    vault_root: Path,
    visibility: Visibility,
    raw_doc: VaultDocument,
    wiki_doc: VaultDocument,
    embedder: Any,
) -> None:
    """派生同步：raw 与生成页的分块/向量/FTS，再按定域索引重建出链与受影响旧引用。"""
    embedder_ops.sync_document(conn, raw_doc, embedder)
    embedder_ops.sync_document(conn, wiki_doc, embedder)
    targets = graph.build_target_index_from_db(conn, visibility=visibility)
    # raw 自身的双链与实体也要入库，否则迟到目标与死链检查会漏记。
    graph.sync_document(conn, raw_doc, targets=targets)
    graph.sync_document(conn, wiki_doc, targets=targets)
    for src_id in _unresolved_sources(conn, visibility):
        if src_id == wiki_doc.frontmatter.id:
            continue
        source_doc = _load_doc_by_id(conn, src_id, vault_root)
        if source_doc is None or source_doc.frontmatter.visibility != visibility:
            continue
        graph.sync_document(conn, source_doc, targets=targets)


# ---------------------------------------------------------------------------
# 结果与日志记录
# ---------------------------------------------------------------------------


def _record_ingest_log(
    conn: sqlite3.Connection,
    *,
    doc_id: str,
    visibility: Visibility,
    action: str,
    status: str,
    source_hash: str | None,
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
    latency_ms: int,
    detail: str,
) -> None:
    mapping = {
        "ingest": ("ingest", "ok"),
        "update": ("update", "ok"),
        "skip": ("skip", "skipped"),
        "error": ("error", "failed"),
    }
    db_action, db_status = mapping[action]
    conn.execute(
        "INSERT INTO ingest_log (run_id, doc_id, visibility, action, source_hash, model, "
        "prompt_tokens, completion_tokens, latency_ms, status, detail, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            f"run_{uuid.uuid4().hex}",
            doc_id,
            visibility.value,
            db_action,
            source_hash,
            model,
            max(0, prompt_tokens),
            max(0, completion_tokens),
            max(0, latency_ms),
            db_status,
            detail,
            _now(),
        ),
    )


def _log_line(
    *,
    action: str,
    status: str,
    doc_id: str,
    facts: int,
    reviews: int,
    tokens: str,
    detail: str,
) -> str:
    return (
        f"- `{_log_time()}` | `{action}` | `{status}` | `doc_id={doc_id}` | `facts={facts}` | "
        f"`reviews={reviews}` | `tokens={tokens}` | `detail={detail}`"
    )


def _error_result(doc_id: str, visibility: Visibility, code: str) -> IngestResult:
    return IngestResult(
        doc_id=doc_id or "unknown", visibility=visibility, action="error", error=code
    )


def _log_failure(
    conn: sqlite3.Connection,
    root: Path,
    visibility: Visibility,
    doc_id: str,
    code: str,
) -> None:
    """失败也要追加 log.md 与 ingest_log；日志自身失败不得掩盖原始错误。"""
    try:
        append_log(
            root,
            visibility,
            _log_line(
                action="error",
                status="failed",
                doc_id=doc_id,
                facts=0,
                reviews=0,
                tokens="0",
                detail=code,
            ),
        )
        with conn:
            _record_ingest_log(
                conn,
                doc_id=doc_id,
                visibility=visibility,
                action="error",
                status="failed",
                source_hash=None,
                model="",
                prompt_tokens=0,
                completion_tokens=0,
                latency_ms=0,
                detail=code,
            )
    except Exception:  # noqa: BLE001 - 日志失败不得掩盖原始错误
        pass


def _error_code(exc: BaseException) -> str:
    if isinstance(exc, IngestError):
        return exc.code
    if isinstance(exc, (LLMRequestError, LLMResponseError)):
        return f"{type(exc).__name__}:{exc.reason}"
    if isinstance(exc, wiki_store.SnapshotValidationError):
        return "snapshot_invalid"
    if isinstance(exc, wiki_store.WikiConflictError):
        return "wiki_conflict"
    if isinstance(exc, wiki_store.RestoreError):
        return "restore_failed"
    if isinstance(exc, wiki_store.WikiWriteError):
        return "wiki_write_failed"
    if isinstance(exc, EmbeddingError):
        return "embedding_failed"
    if isinstance(exc, LLMError):
        return type(exc).__name__
    return type(exc).__name__


def _safe_doc_id(rel_path: str | Path) -> str:
    stem = Path(str(rel_path).replace("\\", "/")).stem.strip()
    return stem or "unknown"


# ---------------------------------------------------------------------------
# 单篇编译
# ---------------------------------------------------------------------------


def _ingest_loaded(
    conn: sqlite3.Connection,
    doc: VaultDocument,
    *,
    rel: str,
    vault_root: Path,
    client: Any,
    embedder: Any,
    visibility: Visibility,
) -> IngestResult:
    fm = doc.frontmatter
    if fm.layer != VaultLayer.RAW:
        raise IngestError("not_raw_layer")
    if fm.visibility != visibility:
        raise IngestError("visibility_mismatch")
    if compute_source_hash(doc.body) != fm.source_hash:
        raise IngestError("source_hash_mismatch")

    # 目录完整性预检：不完整则阻断正式写入。
    collect_scope_entries(vault_root, visibility)

    # 先确保 raw 页面存在（事实外键依赖 pages），向量放到派生阶段。
    fts.sync_document(conn, doc)

    prior = wiki_store.load_snapshot_for_raw(fm.id, vault_root=vault_root, scope=visibility)
    if prior is None:
        if _db_facts_for_source(conn, fm.id) or _db_reviews_for_source(conn, fm.id):
            # 生成页是真源；库里有事实却没有快照属于不一致，不能靠重新抽取覆盖。
            raise IngestError("snapshot_missing")
    elif not _matches_snapshot(conn, prior):
        recover_scope(conn, vault_root=vault_root, visibility=visibility)
        prior = wiki_store.load_snapshot_for_raw(fm.id, vault_root=vault_root, scope=visibility)
        if prior is None or not _matches_snapshot(conn, prior):
            raise IngestError("recover_failed")

    fingerprint = compute_document_fingerprint(client, title=fm.title, body=doc.body)
    model = _client_model(client)

    wiki_rel = wiki_store.wiki_rel_path(fm.id, visibility)
    wiki_path = vault_root / wiki_rel
    wiki_doc = (
        db.load_vault_document(wiki_path, vault_root=vault_root) if wiki_path.is_file() else None
    )

    if prior is not None and prior.fingerprint == fingerprint and wiki_doc is not None:
        if _artifacts_intact(
            conn, raw_doc=doc, wiki_doc=wiki_doc, snapshot=prior
        ):
            refresh_index(vault_root, visibility)
            append_log(
                vault_root,
                visibility,
                _log_line(
                    action="skip",
                    status="ok",
                    doc_id=fm.id,
                    facts=0,
                    reviews=0,
                    tokens="0",
                    detail="fingerprint_unchanged",
                ),
            )
            with conn:
                _record_ingest_log(
                    conn,
                    doc_id=fm.id,
                    visibility=visibility,
                    action="skip",
                    status="skipped",
                    source_hash=fm.source_hash,
                    model=model,
                    prompt_tokens=0,
                    completion_tokens=0,
                    latency_ms=0,
                    detail="fingerprint_unchanged",
                )
            return IngestResult(
                doc_id=fm.id,
                visibility=visibility,
                action="skip",
                wiki_path=wiki_rel,
            )

        # 指纹未变但派生索引漂移：只重同步，不重新抽取。
        sync_derived(
            conn,
            vault_root=vault_root,
            visibility=visibility,
            raw_doc=doc,
            wiki_doc=wiki_doc,
            embedder=embedder,
        )
        refresh_index(vault_root, visibility)
        append_log(
            vault_root,
            visibility,
            _log_line(
                action="resync",
                status="ok",
                doc_id=fm.id,
                facts=0,
                reviews=0,
                tokens="0",
                detail="derived_resync",
            ),
        )
        with conn:
            _record_ingest_log(
                conn,
                doc_id=fm.id,
                visibility=visibility,
                action="update",
                status="ok",
                source_hash=fm.source_hash,
                model=model,
                prompt_tokens=0,
                completion_tokens=0,
                latency_ms=0,
                detail="derived_resync",
            )
        return IngestResult(
            doc_id=fm.id,
            visibility=visibility,
            action="update",
            wiki_path=wiki_rel,
        )

    response = client.extract(title=fm.title, body=doc.body, visibility=visibility)
    plan = build_plan(conn, raw_doc=doc, payload=response.payload, prior=prior, model=model)

    # 用原文解析结果核对模型目标并保序去重；同域唯一目标写成 doc_id，其余保留原目标。
    parsed_targets = {link.raw_target for link in graph.parse_wikilinks(doc.body)}
    checked_links: list[str] = []
    for target in response.payload.wikilinks:
        if target in parsed_targets and target not in checked_links:
            checked_links.append(target)
    target_index = graph.build_target_index_from_db(conn, visibility=visibility)
    links = [
        target_index.resolve(target, visibility.value) or target for target in checked_links
    ]

    snapshot = wiki_store.build_snapshot(
        doc,
        summary=response.payload.summary,
        entities=response.payload.entities,
        links=links,
        facts=plan.facts,
        reviews=plan.reviews,
        fingerprint=fingerprint,
        identities=plan.identities,
    )
    # 真源先落盘：文件写入失败时数据库尚未改动。
    wiki_store.write_snapshot(snapshot, vault_root=vault_root)

    write_facts_and_reviews(conn, plan, visibility=visibility)

    wiki_doc = db.load_vault_document(wiki_path, vault_root=vault_root)
    sync_derived(
        conn,
        vault_root=vault_root,
        visibility=visibility,
        raw_doc=doc,
        wiki_doc=wiki_doc,
        embedder=embedder,
    )
    refresh_index(vault_root, visibility)

    rejected = sum(plan.rejection_reasons.values())
    detail_parts = [f"new_facts={len(plan.new_fact_ids)}"]
    if rejected:
        detail_parts.append(
            "rejected=" + ",".join(f"{reason}:{count}" for reason, count in sorted(plan.rejection_reasons.items()))
        )
    if plan.dropped_facts:
        detail_parts.append(f"unmentioned={len(plan.dropped_facts)}")
    detail = ";".join(detail_parts)

    prompt_tokens = response.prompt_tokens or 0
    completion_tokens = response.completion_tokens or 0
    token_text = (
        f"{prompt_tokens}+{completion_tokens}"
        if response.prompt_tokens is not None
        else "unknown"
    )
    action = "ingest" if prior is None else "update"
    append_log(
        vault_root,
        visibility,
        _log_line(
            action=action,
            status="ok",
            doc_id=fm.id,
            facts=len(plan.new_fact_ids),
            reviews=plan.queued_reviews,
            tokens=token_text,
            detail=detail,
        ),
    )
    with conn:
        _record_ingest_log(
            conn,
            doc_id=fm.id,
            visibility=visibility,
            action=action,
            status="ok",
            source_hash=fm.source_hash,
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            latency_ms=response.latency_ms,
            detail=detail,
        )

    return IngestResult(
        doc_id=fm.id,
        visibility=visibility,
        action=action,
        wiki_path=wiki_rel,
        facts_extracted=len(plan.new_fact_ids),
        reviews_queued=plan.queued_reviews,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        latency_ms=response.latency_ms,
    )


def ingest_document(
    conn: sqlite3.Connection,
    path: str | Path,
    *,
    vault_root: Path | str,
    client: Any,
    embedder: Any,
    scope: Scope = Scope.PUBLIC,
) -> IngestResult:
    """编译单篇 raw 文档，返回 `ingest` / `update` / `skip` / `error`。"""
    root = Path(vault_root)
    doc_id = _safe_doc_id(path)
    try:
        visibility = scope_visibility(scope)
    except IngestError as exc:
        return _error_result(doc_id, Visibility.PUBLIC, exc.code)
    try:
        resolved, rel = resolve_raw_path(root, visibility, path)
        doc = db.load_vault_document(resolved, vault_root=root)
        doc_id = doc.frontmatter.id
        return _ingest_loaded(
            conn,
            doc,
            rel=rel,
            vault_root=root,
            client=client,
            embedder=embedder,
            visibility=visibility,
        )
    except Exception as exc:  # noqa: BLE001 - 统一转稳定错误码，绝不回显正文
        code = _error_code(exc)
        _log_failure(conn, root, visibility, doc_id, code)
        return _error_result(doc_id, visibility, code)


def ingest_batch(
    conn: sqlite3.Connection,
    paths: Sequence[str | Path],
    *,
    vault_root: Path | str,
    client: Any,
    embedder: Any,
    scope: Scope = Scope.PUBLIC,
) -> list[IngestResult]:
    """按去重后的稳定顺序串行编译；每篇独立结果，先预检重复 ID。"""
    visibility = scope_visibility(scope)
    root = Path(vault_root)
    ordered: list[tuple[str | None, Path | None, str]] = []
    seen: set[str] = set()
    for raw in paths:
        try:
            resolved, rel = resolve_raw_path(root, visibility, raw)
        except IngestError:
            ordered.append((None, None, str(raw)))
            continue
        if rel in seen:
            continue
        seen.add(rel)
        ordered.append((rel, resolved, str(raw)))

    counts: dict[str, int] = {}
    loaded: dict[str, VaultDocument] = {}
    for rel, resolved, _ in ordered:
        if rel is None or resolved is None:
            continue
        try:
            doc = db.load_vault_document(resolved, vault_root=root)
        except ValueError:
            continue
        loaded[rel] = doc
        counts[doc.frontmatter.id] = counts.get(doc.frontmatter.id, 0) + 1
    duplicated = {doc_id for doc_id, total in counts.items() if total > 1}

    results: list[IngestResult] = []
    for rel, resolved, raw_input in ordered:
        if rel is None or resolved is None:
            results.append(_error_result(_safe_doc_id(raw_input), visibility, "invalid_path"))
            continue
        doc = loaded.get(rel)
        if doc is not None and doc.frontmatter.id in duplicated:
            results.append(_error_result(doc.frontmatter.id, visibility, "duplicate_doc_id"))
            continue
        if doc is None:
            results.append(
                ingest_document(
                    conn,
                    rel,
                    vault_root=root,
                    client=client,
                    embedder=embedder,
                    scope=scope,
                )
            )
            continue
        try:
            results.append(
                _ingest_loaded(
                    conn,
                    doc,
                    rel=rel,
                    vault_root=root,
                    client=client,
                    embedder=embedder,
                    visibility=visibility,
                )
            )
        except Exception as exc:  # noqa: BLE001 - 单篇失败不影响其他篇
            code = _error_code(exc)
            _log_failure(conn, root, visibility, doc.frontmatter.id, code)
            results.append(_error_result(doc.frontmatter.id, visibility, code))
    return results


# ---------------------------------------------------------------------------
# 命令行
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PreflightEntry:
    rel: str
    doc_id: str | None
    source_type: str | None
    source_hash: str | None
    error: str | None


def preflight(
    paths: Sequence[str | Path],
    *,
    vault_root: Path | str,
    scope: Scope | Visibility | str,
    source_type: SourceType | None = None,
) -> list[PreflightEntry]:
    """dry-run：只核对范围、计数与哈希，不建库、不写文件、不请求模型。"""
    visibility = scope_visibility(scope)
    root = Path(vault_root)
    entries: list[PreflightEntry] = []
    seen: set[str] = set()
    for raw in paths:
        try:
            resolved, rel = resolve_raw_path(root, visibility, raw)
        except IngestError as exc:
            entries.append(PreflightEntry(str(raw), None, None, None, exc.code))
            continue
        if rel in seen:
            continue
        seen.add(rel)
        try:
            doc = db.load_vault_document(resolved, vault_root=root)
        except ValueError:
            entries.append(PreflightEntry(rel, None, None, None, "invalid_document"))
            continue
        fm = doc.frontmatter
        error: str | None = None
        if fm.layer != VaultLayer.RAW or fm.visibility != visibility:
            error = "visibility_mismatch"
        elif compute_source_hash(doc.body) != fm.source_hash:
            error = "source_hash_mismatch"
        elif source_type is not None and fm.source_type != source_type:
            error = "source_type_mismatch"
        entries.append(
            PreflightEntry(rel, fm.id, fm.source_type.value, fm.source_hash, error)
        )
    return entries


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m second_brain.core.ingest",
        description="Second Brain M3 编译主流程（单篇/批量/增量，默认 public）",
    )
    parser.add_argument("--scope", choices=("public", "private"), default="public")
    parser.add_argument(
        "--path",
        action="append",
        default=[],
        help="相对该 scope 的 raw 根路径，可重复",
    )
    parser.add_argument("--all-raw", action="store_true", help="编译该范围 raw 根下全部文档")
    parser.add_argument(
        "--source-type",
        choices=tuple(item.value for item in SourceType),
        default=None,
        help="只处理指定来源类型",
    )
    parser.add_argument("--dry-run", action="store_true", help="只核对范围、计数与哈希")
    return parser


def _build_client() -> Any:
    return LLMClient()


def _build_embedder(config: dict[str, Any]) -> Any:
    model, dimension, batch_size = _config_embedding(config)
    return create_embedder(
        model, dimension=dimension, batch_size=batch_size, local_files_only=True
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        scope = Scope(args.scope)
    except ValueError:
        print("FAIL: invalid scope")
        return 2
    if bool(args.path) == bool(args.all_raw):
        print("FAIL: 需要且只能指定 --path 或 --all-raw 之一")
        return 2

    config = load_runtime_config()
    vault_root, db_path = _config_paths(config)
    visibility = scope_visibility(scope)
    source_type = SourceType(args.source_type) if args.source_type else None
    paths: list[str] = list(args.path) or list_raw_paths(vault_root, scope, source_type=source_type)

    if args.dry_run:
        entries = preflight(paths, vault_root=vault_root, scope=scope, source_type=source_type)
        failures = [entry for entry in entries if entry.error]
        print(f"dry_run scope={visibility.value} total={len(entries)} errors={len(failures)}")
        for entry in entries:
            short = entry.source_hash[:15] if entry.source_hash else "-"
            print(f"{entry.rel} doc_id={entry.doc_id or '-'} hash={short} error={entry.error or '-'}")
        return 0 if not failures else 1

    if not paths:
        print(f"FAIL: scope={visibility.value} 没有可编译文档")
        return 1

    try:
        client = _build_client()
        embedder = _build_embedder(config)
    except Exception as exc:  # noqa: BLE001 - 缺配置立即停，不自动降级
        print(f"FAIL: {_error_code(exc)}")
        return 1

    try:
        conn = db.init_db(db_path, dimension=embedder.dimension)
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: {_error_code(exc)}")
        return 1

    try:
        results = ingest_batch(
            conn, paths, vault_root=vault_root, client=client, embedder=embedder, scope=scope
        )
    finally:
        conn.close()

    counts = Counter(result.action for result in results)
    print(
        f"scope={visibility.value} total={len(results)} ingest={counts['ingest']} "
        f"update={counts['update']} skip={counts['skip']} error={counts['error']}"
    )
    for result in results:
        if result.action == "error":
            print(f"error doc_id={result.doc_id} code={result.error}")
    return 0 if counts["error"] == 0 else 1


if __name__ == "__main__":  # pragma: no cover - 命令行入口
    raise SystemExit(main())
