"""Canonical Pydantic data contracts for Second Brain (v1.0).

Contract owner: [强] (architect).
Paired docs:
  - docs/contracts/vault_and_schema.md
  - docs/contracts/schema.sql

Weak model ([弱]) MUST NOT alter field names, enum values, visibility
semantics, or hash/frontmatter serialization rules without approval.
"""

from __future__ import annotations

import hashlib
import re
from enum import StrEnum
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SCHEMA_VERSION = "1.0"
_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
_DOC_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.DOTALL)


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class Visibility(StrEnum):
    """Hard data isolation boundary."""

    PUBLIC = "public"
    PRIVATE = "private"


class Scope(StrEnum):
    """Query/operation scope filter. Never default to ALL implicitly."""

    PUBLIC = "public"
    PRIVATE = "private"
    ALL = "all"


class SourceType(StrEnum):
    FIREFLY = "firefly"
    PLAN = "plan"
    TRILIUM = "trilium"
    WIKI = "wiki"
    MANUAL = "manual"


class VaultLayer(StrEnum):
    RAW = "raw"
    WIKI = "wiki"


class DocumentStatus(StrEnum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    SUPERSEDED = "superseded"
    DRAFT = "draft"
    NEEDS_REVIEW = "needs_review"


class FactStatus(StrEnum):
    CURRENT = "current"
    SUPERSEDED = "superseded"
    NEEDS_REVIEW = "needs_review"
    DISPUTED = "disputed"
    RETRACTED = "retracted"


class ConflictType(StrEnum):
    SUPERSEDES_CANDIDATE = "supersedes_candidate"
    CONTRADICTION = "contradiction"
    DUPLICATE_MERGE = "duplicate_merge"
    LOW_CONFIDENCE = "low_confidence"
    TEMPORAL_CYCLE = "temporal_cycle"


class ReviewStatus(StrEnum):
    PENDING = "pending"
    ACCEPTED_SUPERSEDE = "accepted_supersede"
    REJECTED_KEEP_OLD = "rejected_keep_old"
    COEXIST = "coexist"
    DISMISSED = "dismissed"


class EntityType(StrEnum):
    CONCEPT = "concept"
    TOOL = "tool"
    PROJECT = "project"
    PERSON = "person"
    TOPIC = "topic"
    DECISION = "decision"
    OTHER = "other"


class LinkType(StrEnum):
    WIKILINK = "wikilink"
    MARKDOWN = "markdown"
    SOURCE_REF = "source_ref"
    SUPERSEDES = "supersedes"
    RELATED = "related"


class RetrieveMode(StrEnum):
    FTS = "fts"
    VEC = "vec"
    HYBRID = "hybrid"
    HYBRID_RERANK = "hybrid_rerank"


class LintRule(StrEnum):
    DEAD_LINK = "dead_link"
    ORPHAN_PAGE = "orphan_page"
    INDEX_DRIFT = "index_drift"
    TEMPORAL_CONFLICT = "temporal_conflict"


class LintSeverity(StrEnum):
    ERROR = "error"
    WARNING = "warning"


# ---------------------------------------------------------------------------
# Pure Contract Helpers (zero IO)
# ---------------------------------------------------------------------------


def normalize_text(text: str) -> str:
    """Normalize line endings to LF and strip BOM / trailing whitespace."""
    cleaned = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    return cleaned.rstrip()


def compute_source_hash(text: str) -> str:
    """Return canonical `sha256:<64-lower-hex>` hash of normalized text."""
    digest = hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def compute_bytes_hash(data: bytes) -> str:
    """Return canonical `sha256:<64-lower-hex>` hash of raw file bytes."""
    digest = hashlib.sha256(data).hexdigest()
    return f"sha256:{digest}"


def make_safe_id(prefix: str, raw_key: str, *, always_hash: bool = False) -> str:
    """Build a deterministic lowercase ASCII document ID (`[a-z0-9_-]`)."""
    p = re.sub(r"[^a-z0-9_-]+", "_", prefix.lower()).strip("_-")
    slug = re.sub(r"[^a-z0-9_-]+", "_", raw_key.lower()).strip("_-")
    short_hash = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:8]

    has_non_ascii = any(ord(ch) > 127 for ch in raw_key)
    if not slug:
        body = short_hash
    elif always_hash or has_non_ascii:
        body = f"{slug[:64]}_{short_hash}"
    else:
        body = slug[:80]

    candidate = f"{p}_{body}" if p else body
    return candidate.strip("_-") or f"doc_{short_hash}"


def _dedupe_str_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        items = [value]
    elif isinstance(value, (list, tuple, set)):
        items = [str(item) for item in value]
    else:
        raise ValueError(f"Expected string or list of strings, got {type(value).__name__}")

    result: list[str] = []
    seen: set[str] = set()
    for item in items:
        s = item.strip()
        if s and s not in seen:
            seen.add(s)
            result.append(s)
    return result


# ---------------------------------------------------------------------------
# Vault & Adapter Contracts
# ---------------------------------------------------------------------------


class _SourceLocation(BaseModel):
    source_type: SourceType
    source_path: str = Field(..., min_length=1)

    @model_validator(mode="after")
    def _validate_location(self):
        path = self.source_path
        if self.source_type == SourceType.TRILIUM and re.fullmatch(r"trilium://[\w-]+", path):
            return self
        if (
            not path.strip()
            or ":" in path
            or "\\" in path
            or any(part in ("", ".", "..") for part in path.split("/"))
        ):
            raise ValueError("source_path 必须是相对路径或 Trilium 笔记锚点")
        return self


class _VisibleSource(_SourceLocation):
    visibility: Visibility

    @model_validator(mode="after")
    def _enforce_source_visibility(self):
        expected = {
            SourceType.FIREFLY: Visibility.PUBLIC,
            SourceType.PLAN: Visibility.PRIVATE,
            SourceType.TRILIUM: Visibility.PRIVATE,
        }.get(self.source_type)
        if expected and self.visibility != expected:
            raise ValueError(f"{self.source_type} 必须使用 visibility='{expected}'")
        return self


class SourceAnchor(_SourceLocation):
    """Provenance metadata anchoring a vault page or fact back to its origin."""

    model_config = ConfigDict(extra="forbid")

    note_id: str | None = None
    date_created: str | None = None
    date_modified: str | None = None
    revision_count: int | None = Field(default=None, ge=0)
    revision_summary: str | None = None
    heading_path: str | None = None
    char_start: int | None = Field(default=None, ge=0)
    char_end: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _check_char_span(self) -> SourceAnchor:
        if (
            self.char_start is not None
            and self.char_end is not None
            and self.char_end < self.char_start
        ):
            raise ValueError("char_end must be >= char_start")
        return self


class VaultFrontmatter(_VisibleSource):
    """Canonical YAML frontmatter for every Markdown file under `vault/`."""

    model_config = ConfigDict(extra="forbid")

    # --- Locked 10 core fields ---
    id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    source_hash: str
    updated_at: str = Field(..., min_length=1)
    tags: list[str] = Field(default_factory=list)
    status: DocumentStatus = DocumentStatus.ACTIVE
    supersedes: list[str] = Field(default_factory=list)

    # --- Optional standard extensions ---
    layer: VaultLayer = VaultLayer.RAW
    created_at: str | None = None
    published_at: str | None = None
    description: str = ""
    summary: str = ""
    aliases: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)
    source_anchor: SourceAnchor | None = None
    extra: dict[str, Any] = Field(default_factory=dict)

    @field_validator("id")
    @classmethod
    def _validate_id(cls, value: str) -> str:
        v = value.strip()
        if not _DOC_ID_RE.match(v):
            raise ValueError(f"Invalid doc id '{v}': must match {_DOC_ID_RE.pattern}")
        return v

    @field_validator("title", "source_path", "updated_at")
    @classmethod
    def _strip_required(cls, value: str) -> str:
        v = value.strip()
        if not v:
            raise ValueError("Field must not be empty")
        return v

    @field_validator("source_hash")
    @classmethod
    def _validate_source_hash(cls, value: str) -> str:
        v = value.strip().lower()
        if not _SHA256_RE.match(v):
            raise ValueError(f"Invalid source_hash '{value}': expected 'sha256:<64-lower-hex>'")
        return v

    @field_validator("tags", "supersedes", "aliases", "entities", mode="before")
    @classmethod
    def _normalize_str_lists(cls, value: Any) -> list[str]:
        return _dedupe_str_list(value)

    def to_frontmatter_dict(self) -> dict[str, Any]:
        """Serialize to a clean ordered dict suitable for YAML dumping."""
        data: dict[str, Any] = {
            "id": self.id,
            "title": self.title,
            "source_type": self.source_type.value,
            "source_path": self.source_path,
            "source_hash": self.source_hash,
            "visibility": self.visibility.value,
            "updated_at": self.updated_at,
            "tags": list(self.tags),
            "status": self.status.value,
            "supersedes": list(self.supersedes),
            "layer": self.layer.value,
        }
        if self.created_at is not None:
            data["created_at"] = self.created_at
        if self.published_at is not None:
            data["published_at"] = self.published_at
        if self.description:
            data["description"] = self.description
        if self.summary:
            data["summary"] = self.summary
        if self.aliases:
            data["aliases"] = list(self.aliases)
        if self.entities:
            data["entities"] = list(self.entities)
        if self.source_anchor is not None:
            data["source_anchor"] = self.source_anchor.model_dump(mode="json", exclude_none=True)
        if self.extra:
            data["extra"] = self.extra
        return data


class SourceDocument(_VisibleSource):
    """Unified intermediate document emitted by all read-only source adapters."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1)
    content: str
    source_hash: str
    updated_at: str = Field(..., min_length=1)
    tags: list[str] = Field(default_factory=list)
    status: DocumentStatus = DocumentStatus.ACTIVE
    supersedes: list[str] = Field(default_factory=list)

    created_at: str | None = None
    published_at: str | None = None
    description: str = ""
    aliases: list[str] = Field(default_factory=list)
    source_anchor: SourceAnchor | None = None
    suggested_rel_path: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)

    @field_validator("id")
    @classmethod
    def _validate_id(cls, value: str) -> str:
        v = value.strip()
        if not _DOC_ID_RE.match(v):
            raise ValueError(f"Invalid doc id '{v}': must match {_DOC_ID_RE.pattern}")
        return v

    @field_validator("source_hash")
    @classmethod
    def _validate_source_hash(cls, value: str) -> str:
        v = value.strip().lower()
        if not _SHA256_RE.match(v):
            raise ValueError(f"Invalid source_hash '{value}': expected 'sha256:<64-lower-hex>'")
        return v

    @field_validator("tags", "supersedes", "aliases", mode="before")
    @classmethod
    def _normalize_str_lists(cls, value: Any) -> list[str]:
        return _dedupe_str_list(value)

    def to_frontmatter(self, *, layer: VaultLayer = VaultLayer.RAW) -> VaultFrontmatter:
        """Convert to canonical VaultFrontmatter."""
        return VaultFrontmatter(
            id=self.id,
            title=self.title,
            source_type=self.source_type,
            source_path=self.source_path,
            source_hash=self.source_hash,
            visibility=self.visibility,
            updated_at=self.updated_at,
            tags=self.tags,
            status=self.status,
            supersedes=self.supersedes,
            layer=layer,
            created_at=self.created_at,
            published_at=self.published_at,
            description=self.description,
            aliases=self.aliases,
            source_anchor=self.source_anchor,
            extra=self.extra,
        )

    def to_vault_markdown(self, *, layer: VaultLayer = VaultLayer.RAW) -> str:
        """Render canonical UTF-8/LF Markdown with YAML frontmatter."""
        return render_vault_markdown(self.to_frontmatter(layer=layer), self.content)


class VaultDocument(BaseModel):
    """Parsed Markdown document read back from `vault/`."""

    model_config = ConfigDict(extra="forbid")

    frontmatter: VaultFrontmatter
    body: str
    vault_path: str = Field(..., min_length=1)
    file_hash: str

    @field_validator("file_hash")
    @classmethod
    def _validate_file_hash(cls, value: str) -> str:
        v = value.strip().lower()
        if not _SHA256_RE.match(v):
            raise ValueError(f"Invalid file_hash '{value}': expected 'sha256:<64-lower-hex>'")
        return v


def render_vault_markdown(frontmatter: VaultFrontmatter, body: str) -> str:
    """Serialize frontmatter + normalized body into canonical LF Markdown."""
    meta_yaml = yaml.safe_dump(
        frontmatter.to_frontmatter_dict(),
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    ).strip()
    clean_body = normalize_text(body)
    if clean_body:
        return f"---\n{meta_yaml}\n---\n\n{clean_body}\n"
    return f"---\n{meta_yaml}\n---\n"


def parse_vault_markdown(
    raw_text: str,
    *,
    vault_path: str,
    file_bytes: bytes | None = None,
) -> VaultDocument:
    """Parse canonical Vault Markdown back into a validated VaultDocument."""
    text = raw_text.lstrip("\ufeff")
    match = _FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError(f"Missing YAML frontmatter in '{vault_path}'")

    parsed = yaml.safe_load(match.group(1))
    if not isinstance(parsed, dict):
        raise ValueError(f"Frontmatter must be a YAML mapping in '{vault_path}'")

    fm = VaultFrontmatter.model_validate(parsed)
    # 只移除渲染器添加的一个分隔空行，保留正文自己的空行和缩进。
    body = normalize_text(text[match.end() :]).removeprefix("\n")
    vault_path = vault_path.replace("\\", "/")
    parts = vault_path.removeprefix("vault/").split("/")
    if (
        len(parts) < 3
        or parts[:2] != [fm.visibility, fm.layer]
        or any(part in ("", ".", "..") or ":" in part for part in parts)
    ):
        raise ValueError("Vault 路径与可见性或层级不符")
    if (
        fm.layer == VaultLayer.RAW
        and fm.source_type in (SourceType.FIREFLY, SourceType.PLAN, SourceType.TRILIUM)
        and (len(parts) < 4 or parts[2] != fm.source_type)
    ):
        raise ValueError("Vault 原始文档目录与来源不符")
    digest = (
        compute_bytes_hash(file_bytes)
        if file_bytes is not None
        else compute_bytes_hash(raw_text.encode("utf-8"))
    )
    return VaultDocument(
        frontmatter=fm,
        body=body,
        vault_path=vault_path,
        file_hash=digest,
    )


# ---------------------------------------------------------------------------
# Derived Index Records (mirrors docs/contracts/schema.sql)
# ---------------------------------------------------------------------------


class ChunkRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chunk_id: str
    doc_id: str
    visibility: Visibility
    layer: VaultLayer
    chunk_index: int = Field(..., ge=0)
    heading_path: str = ""
    content: str
    content_hash: str
    char_start: int = Field(..., ge=0)
    char_end: int = Field(..., ge=0)
    token_estimate: int = Field(default=0, ge=0)
    embedded_at: str | None = None


class EntityRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    entity_id: str
    name: str
    normalized_name: str
    entity_type: EntityType = EntityType.CONCEPT
    visibility: Visibility
    description: str = ""
    page_doc_id: str | None = None
    created_at: str
    updated_at: str


class LinkRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    src_doc_id: str
    dst_doc_id: str | None = None
    raw_target: str
    link_type: LinkType
    visibility: Visibility
    context: str = ""
    is_resolved: bool = False


class FactRecord(BaseModel):
    """Atomic temporal assertion extracted from a document (never silently overwritten)."""

    model_config = ConfigDict(extra="forbid")

    fact_id: str
    topic: str = Field(..., min_length=1)
    subject: str = Field(..., min_length=1)
    predicate: str = Field(..., min_length=1)
    object: str = Field(..., min_length=1)
    statement: str = Field(..., min_length=1)
    visibility: Visibility
    source_doc_id: str
    evidence_quote: str = Field(..., min_length=1)
    evidence_anchor: str = ""
    valid_from: str | None = None
    valid_to: str | None = None
    status: FactStatus = FactStatus.CURRENT
    supersedes_id: str | None = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    extracted_by: str = ""
    created_at: str
    updated_at: str


class ReviewItem(BaseModel):
    """Human-reviewable conflict candidate in `review_queue`."""

    model_config = ConfigDict(extra="forbid")

    review_id: str
    visibility: Visibility
    topic: str
    conflict_type: ConflictType
    existing_fact_id: str | None = None
    proposed_fact_id: str | None = None
    reason: str
    evidence_summary: str = ""
    status: ReviewStatus = ReviewStatus.PENDING
    resolution_note: str = ""
    created_at: str
    resolved_at: str | None = None


# ---------------------------------------------------------------------------
# Engine Input / Output Contracts (M3–M5)
# ---------------------------------------------------------------------------


class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    doc_id: str
    vault_path: str
    title: str
    visibility: Visibility
    chunk_id: str | None = None
    heading_path: str = ""
    quote: str = ""
    score: float = 0.0


class SupersededWarning(BaseModel):
    model_config = ConfigDict(extra="forbid")

    topic: str
    old_fact_id: str
    old_statement: str
    current_fact_id: str | None = None
    current_statement: str | None = None
    reason: str = ""


class RetrievalHit(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chunk_id: str
    doc_id: str
    vault_path: str
    title: str
    visibility: Visibility
    layer: VaultLayer
    heading_path: str = ""
    content: str
    score: float
    fts_score: float | None = None
    vec_score: float | None = None
    rrf_score: float | None = None
    rerank_score: float | None = None
    via_graph: bool = False


class QueryResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str
    scope: Scope
    mode: RetrieveMode
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    superseded_warnings: list[SupersededWarning] = Field(default_factory=list)
    refused: bool = False
    refusal_reason: str | None = None
    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)
    latency_ms: int = Field(default=0, ge=0)
    retrieved_count: int = Field(default=0, ge=0)
    expanded_count: int = Field(default=0, ge=0)


class IngestResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    doc_id: str
    visibility: Visibility
    action: Literal["ingest", "update", "skip", "error"]
    wiki_path: str | None = None
    facts_extracted: int = Field(default=0, ge=0)
    reviews_queued: int = Field(default=0, ge=0)
    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)
    latency_ms: int = Field(default=0, ge=0)
    error: str | None = None


class LintIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule: LintRule
    severity: LintSeverity = LintSeverity.WARNING
    doc_id: str | None = None
    vault_path: str | None = None
    message: str
    detail: dict[str, Any] = Field(default_factory=dict)


class LintReport(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scope: Scope
    checked_pages: int = Field(default=0, ge=0)
    issues: list[LintIssue] = Field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not any(issue.severity == LintSeverity.ERROR for issue in self.issues)


__all__ = [
    "SCHEMA_VERSION",
    "Visibility",
    "Scope",
    "SourceType",
    "VaultLayer",
    "DocumentStatus",
    "FactStatus",
    "ConflictType",
    "ReviewStatus",
    "EntityType",
    "LinkType",
    "RetrieveMode",
    "LintRule",
    "LintSeverity",
    "normalize_text",
    "compute_source_hash",
    "compute_bytes_hash",
    "make_safe_id",
    "SourceAnchor",
    "VaultFrontmatter",
    "SourceDocument",
    "VaultDocument",
    "render_vault_markdown",
    "parse_vault_markdown",
    "ChunkRecord",
    "EntityRecord",
    "LinkRecord",
    "FactRecord",
    "ReviewItem",
    "Citation",
    "SupersededWarning",
    "RetrievalHit",
    "QueryResult",
    "IngestResult",
    "LintIssue",
    "LintReport",
]
