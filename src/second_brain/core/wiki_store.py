"""M3.3-C Wiki 真源持久化与零 LLM 恢复。

契约来源：docs/contracts/vault_and_schema.md（V 第一、二、三节）、
docs/contracts/prompt_specs.md（P 身份与裁决）、docs/contracts/schema.sql（D 外键）、
src/second_brain/models.py（M 的 VaultFrontmatter / 渲染 / 解析）。

设计要点：
- 一篇 raw 对应一篇生成 Wiki；ID 与路径只由可见范围和 raw doc_id 决定，重跑稳定。
- 事实与审核快照存放在 `VaultFrontmatter.extra["m3"]`，不新增数据库列。
- 文件先写同目录临时文件再替换，保留非 M3 的其他 `extra` 字段。
- `restore_scope` 只写事实与审核，不重新抽取、不重判、不伪造历史运行日志。
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import tempfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from second_brain.core.conflicts import identity_digest, identity_payload
from second_brain.core.temporal import FORMAL_STATUSES, assert_no_cycle
from second_brain.index import db
from second_brain.models import (
    DocumentStatus,
    FactRecord,
    FactStatus,
    ReviewItem,
    ReviewStatus,
    SourceType,
    VaultDocument,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    make_safe_id,
    parse_vault_markdown,
    render_vault_markdown,
)

SNAPSHOT_VERSION = 1
EXTRA_KEY = "m3"
WIKI_DIR = "wiki"
TITLE_SUFFIX = "（编译）"


class WikiStoreError(Exception):
    """快照读写与恢复错误基类；消息只含 ID、路径与原因码。"""


class WikiConflictError(WikiStoreError):
    """目标文件已存在但不是本工具为本来源生成的页面。"""


class SnapshotValidationError(WikiStoreError):
    """快照版本、身份、ID 或引用不合法。"""


class RestoreError(WikiStoreError):
    """恢复前置条件不满足或事务被拒绝。"""


class WikiWriteError(WikiStoreError):
    """多页写入失败；消息说明是否已成功回滚。"""


# ---------------------------------------------------------------------------
# 快照结构
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class FactSnapshot:
    """一条事实的不可变原始身份与完整记录快照。"""

    identity: tuple[str | None, ...]
    fact: FactRecord

    def to_payload(self) -> dict[str, Any]:
        return {"identity": list(self.identity), "fact": self.fact.model_dump(mode="json")}


@dataclass(frozen=True, slots=True)
class WikiSnapshot:
    """一篇生成 Wiki 的全部真源内容。"""

    raw_doc_id: str
    wiki_doc_id: str
    visibility: Visibility
    vault_path: str
    title: str
    fingerprint: str
    body: str
    summary: str
    entities: tuple[str, ...]
    facts: tuple[FactSnapshot, ...]
    reviews: tuple[ReviewItem, ...]

    @property
    def status(self) -> DocumentStatus:
        return document_status(self.reviews)

    def m3_payload(self) -> dict[str, Any]:
        """序列化为 frontmatter `extra["m3"]` 的 JSON 兼容结构。"""
        return {
            "version": SNAPSHOT_VERSION,
            "raw_doc_id": self.raw_doc_id,
            "fingerprint": self.fingerprint,
            "facts": [entry.to_payload() for entry in self.facts],
            "reviews": [item.model_dump(mode="json") for item in self.reviews],
        }


def scope_visibility(scope: str | Visibility) -> Visibility:
    """快照只允许 public / private，拒绝 all。"""
    if isinstance(scope, Visibility):
        return scope
    try:
        return Visibility(str(scope))
    except ValueError:
        raise SnapshotValidationError("scope 只接受 public 或 private") from None


def wiki_doc_id(raw_doc_id: str, scope: str | Visibility) -> str:
    """按 V 生成 Windows 安全的稳定 Wiki ID。"""
    visibility = scope_visibility(scope)
    if not isinstance(raw_doc_id, str) or not raw_doc_id.strip():
        raise SnapshotValidationError("raw_doc_id 必须是非空字符串")
    return make_safe_id(f"wiki_{visibility.value}", raw_doc_id.strip())


def wiki_rel_path(raw_doc_id: str, scope: str | Visibility) -> str:
    """相对 `vault/` 的生成页路径。"""
    visibility = scope_visibility(scope)
    return f"{visibility.value}/{WIKI_DIR}/{wiki_doc_id(raw_doc_id, visibility)}.md"


def wiki_title(raw_title: str) -> str:
    """生成页标题加后缀，避免与原 raw 页标题争抢同名双链。"""
    return f"{raw_title.strip()}{TITLE_SUFFIX}"


def document_status(reviews: Iterable[ReviewItem]) -> DocumentStatus:
    """存在待审候选时生成页标 `needs_review`，否则 `active`。"""
    if any(item.status == ReviewStatus.PENDING for item in reviews):
        return DocumentStatus.NEEDS_REVIEW
    return DocumentStatus.ACTIVE


def compute_fingerprint(
    *,
    title: str,
    body: str,
    model: str,
    system_prompt: str,
    parameters: Mapping[str, Any],
) -> str:
    """由标题、正文哈希、system 文本摘要、模型名与影响输出的参数组成稳定摘要。"""
    payload = [
        title.strip(),
        compute_source_hash(body),
        "sha256:" + hashlib.sha256(system_prompt.encode("utf-8")).hexdigest(),
        model.strip(),
        json.dumps(dict(parameters), ensure_ascii=False, sort_keys=True, separators=(",", ":")),
    ]
    digest = hashlib.sha256(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return f"sha256:{digest}"


# ---------------------------------------------------------------------------
# 正文渲染
# ---------------------------------------------------------------------------


_FACT_MARKERS = {
    FactStatus.CURRENT: "现行",
    FactStatus.NEEDS_REVIEW: "待审候选",
    FactStatus.SUPERSEDED: "已被替代",
    FactStatus.RETRACTED: "已驳回",
    FactStatus.DISPUTED: "存在争议",
}


def render_wiki_body(
    *,
    raw_doc_id: str,
    raw_vault_path: str,
    summary: str,
    facts: Sequence[FactRecord],
    reviews: Sequence[ReviewItem],
    links: Sequence[str],
) -> str:
    """渲染摘要、可读主张与来源、核实过的双链，并显式标注待审候选。"""
    lines: list[str] = ["## 摘要", "", summary.strip() or "（原文未给出摘要）", "", "## 主张", ""]
    if not facts:
        lines.append("（本篇未抽取到原子事实）")
    for fact in facts:
        anchor = f"，`{fact.evidence_anchor}`" if fact.evidence_anchor else ""
        lines.append(
            f"- {fact.statement}（`{fact.fact_id}`{anchor}，{_FACT_MARKERS[fact.status]}）"
        )
    pending = [item for item in reviews if item.status == ReviewStatus.PENDING]
    if pending:
        lines.extend(["", "### 待审候选", ""])
        for item in pending:
            lines.append(
                f"- 待审：`{item.proposed_fact_id}` 与 `{item.existing_fact_id}`"
                f"（{item.conflict_type.value}，`{item.review_id}`）"
            )
    lines.extend(["", "## 相关", ""])
    if links:
        lines.extend(f"- [[{target}]]" for target in links)
    else:
        lines.append("（暂无已核实的双链）")
    lines.extend(["", "## 来源", "", f"- 原始文档：`{raw_doc_id}`（`{raw_vault_path}`）"])
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 构建与写入
# ---------------------------------------------------------------------------


def _identity_tuple(fact: FactRecord) -> tuple[str | None, ...]:
    return tuple(identity_payload(fact.source_doc_id, fact))


def build_snapshot(
    raw_doc: VaultDocument,
    *,
    summary: str,
    entities: Sequence[str],
    links: Sequence[str],
    facts: Sequence[FactRecord],
    reviews: Sequence[ReviewItem],
    fingerprint: str,
    identities: Mapping[str, Sequence[str | None]] | None = None,
) -> WikiSnapshot:
    """用已核验事实与审核项构建快照；不读数据库、不调模型。

    `identities` 用于已有人工修改的事实：原始身份数组不可变，只更新事实快照。
    """
    fm = raw_doc.frontmatter
    if fm.layer != VaultLayer.RAW:
        raise SnapshotValidationError("只有 raw 文档可以生成 Wiki 快照")
    if fm.source_type == SourceType.WIKI:
        raise SnapshotValidationError("raw 文档来源不能是 wiki")
    visibility = fm.visibility
    for fact in facts:
        if fact.visibility != visibility:
            raise SnapshotValidationError(f"事实 {fact.fact_id} 的可见性与来源不一致")
        if fact.source_doc_id != fm.id:
            raise SnapshotValidationError(f"事实 {fact.fact_id} 的来源不是 {fm.id}")
    for item in reviews:
        if item.visibility != visibility:
            raise SnapshotValidationError(f"审核项 {item.review_id} 的可见性与来源不一致")

    body = render_wiki_body(
        raw_doc_id=fm.id,
        raw_vault_path=raw_doc.vault_path,
        summary=summary,
        facts=facts,
        reviews=reviews,
        links=links,
    )
    entries: list[FactSnapshot] = []
    for fact in facts:
        stored = (identities or {}).get(fact.fact_id)
        identity = tuple(stored) if stored is not None else _identity_tuple(fact)
        if len(identity) != 9 or identity[0] != fm.id:
            raise SnapshotValidationError(f"事实 {fact.fact_id} 的原始身份不合法")
        if fact.fact_id != f"fact_{identity_digest(identity)}":
            raise SnapshotValidationError(f"事实 {fact.fact_id} 的 ID 与原始身份不一致")
        entries.append(FactSnapshot(identity, fact))
    return WikiSnapshot(
        raw_doc_id=fm.id,
        wiki_doc_id=wiki_doc_id(fm.id, visibility),
        visibility=visibility,
        vault_path=wiki_rel_path(fm.id, visibility),
        title=wiki_title(fm.title),
        fingerprint=fingerprint,
        body=body,
        summary=summary.strip(),
        entities=tuple(dict.fromkeys(entity.strip() for entity in entities if entity.strip())),
        facts=tuple(entries),
        reviews=tuple(reviews),
    )


def _frontmatter_for(
    snapshot: WikiSnapshot,
    *,
    raw_doc: VaultDocument,
    preserved_extra: Mapping[str, Any],
) -> VaultFrontmatter:
    extra = {key: value for key, value in preserved_extra.items() if key != EXTRA_KEY}
    extra[EXTRA_KEY] = snapshot.m3_payload()
    raw_fm = raw_doc.frontmatter
    return VaultFrontmatter(
        id=snapshot.wiki_doc_id,
        title=snapshot.title,
        source_type=SourceType.WIKI,
        source_path=raw_fm.source_path,
        source_hash=compute_source_hash(snapshot.body),
        visibility=snapshot.visibility,
        updated_at=raw_fm.updated_at,
        tags=list(raw_fm.tags),
        status=snapshot.status,
        supersedes=[],
        layer=VaultLayer.WIKI,
        summary=snapshot.summary,
        entities=list(snapshot.entities),
        extra=extra,
    )


def find_raw_document(vault_root: Path | str, snapshot: WikiSnapshot) -> VaultDocument:
    """在同范围 raw 目录中按稳定 ID 定位来源文档。"""
    root = Path(vault_root)
    base = root / snapshot.visibility.value / "raw"
    if not base.is_dir():
        raise SnapshotValidationError(f"找不到来源文档 {snapshot.raw_doc_id}")
    for candidate in sorted(base.glob("**/*.md")):
        try:
            doc = db.load_vault_document(candidate, vault_root=root)
        except ValueError:
            continue
        if doc.frontmatter.id == snapshot.raw_doc_id:
            return doc
    raise SnapshotValidationError(f"找不到来源文档 {snapshot.raw_doc_id}")


def _prepare_document(
    snapshot: WikiSnapshot, *, vault_root: Path | str
) -> tuple[str, Path]:
    root = Path(vault_root)
    raw_doc = find_raw_document(root, snapshot)
    path = root / snapshot.vault_path
    preserved: dict[str, Any] = {}
    if path.exists():
        data = path.read_bytes()
        try:
            existing = parse_vault_markdown(
                data.decode("utf-8"),
                vault_path=snapshot.vault_path,
                file_bytes=data,
            )
        except ValueError as exc:
            raise WikiConflictError(
                f"目标页不是可解析的 Vault 文档，拒绝覆盖：{snapshot.vault_path}（{exc}）"
            ) from None
        if existing.frontmatter.source_type != SourceType.WIKI:
            raise WikiConflictError(
                "目标页不是本工具生成的 Wiki"
                f"（source_type={existing.frontmatter.source_type.value}）"
            )
        stored = existing.frontmatter.extra.get(EXTRA_KEY)
        if not isinstance(stored, dict) or stored.get("raw_doc_id") != snapshot.raw_doc_id:
            raise WikiConflictError(f"目标页来源不符，拒绝覆盖：{snapshot.vault_path}")
        preserved = dict(existing.frontmatter.extra)
    frontmatter = _frontmatter_for(snapshot, raw_doc=raw_doc, preserved_extra=preserved)
    text = render_vault_markdown(frontmatter, snapshot.body)
    # 写入前用 M 重新解析验证，保证落盘内容自身可还原为同一份快照。
    rendered = parse_vault_markdown(text, vault_path=snapshot.vault_path)
    if rendered.frontmatter.source_hash != compute_source_hash(rendered.body):
        raise SnapshotValidationError("生成的 Wiki 正文哈希与 frontmatter 不一致")
    snapshot_from_document(rendered, scope=snapshot.visibility)
    return text, path


def _atomic_write_bytes(path: Path, data: bytes) -> bytes | None:
    """写入同目录临时文件再替换；返回替换前的旧字节（不存在时为 None）。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    previous = path.read_bytes() if path.exists() else None
    handle, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".m3-", suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
        os.replace(tmp_name, path)
    except Exception:
        Path(tmp_name).unlink(missing_ok=True)
        raise
    return previous


def write_snapshot(snapshot: WikiSnapshot, *, vault_root: Path | str) -> Path:
    """写入单篇生成 Wiki，返回落盘路径。"""
    text, path = _prepare_document(snapshot, vault_root=vault_root)
    _atomic_write_bytes(path, text.encode("utf-8"))
    return path


def write_snapshots(snapshots: Sequence[WikiSnapshot], *, vault_root: Path | str) -> list[Path]:
    """多页写入：先全部校验，再逐页替换；失败时尽力还原已替换页。"""
    if not snapshots:
        return []
    prepared = [_prepare_document(item, vault_root=vault_root) for item in snapshots]
    backups: list[tuple[Path, bytes | None]] = []
    try:
        for text, path in prepared:
            backups.append((path, _atomic_write_bytes(path, text.encode("utf-8"))))
    except Exception as exc:
        rollback_issues: list[str] = []
        for path, previous in reversed(backups):
            try:
                if previous is None:
                    path.unlink(missing_ok=True)
                else:
                    _atomic_write_bytes(path, previous)
            except Exception as rollback_exc:  # 回滚失败必须明确阻断，不能假设成功
                rollback_issues.append(f"{path.name}: {type(rollback_exc).__name__}")
        if rollback_issues:
            raise WikiWriteError(
                "多页写入失败且回滚不完整，已阻断后续写入，请人工核对："
                + "; ".join(rollback_issues)
            ) from exc
        raise WikiWriteError(f"多页写入失败，已还原已替换页：{type(exc).__name__}") from exc
    return [path for _, path in prepared]


# ---------------------------------------------------------------------------
# 读取与校验
# ---------------------------------------------------------------------------


def _load_facts(
    payload: Any, *, raw_doc_id: str, visibility: Visibility
) -> tuple[FactSnapshot, ...]:
    if not isinstance(payload, list):
        raise SnapshotValidationError("facts 快照必须是数组")
    result: list[FactSnapshot] = []
    seen: set[str] = set()
    for entry in payload:
        if not isinstance(entry, dict) or set(entry) != {"identity", "fact"}:
            raise SnapshotValidationError("事实快照结构不合法")
        identity = entry["identity"]
        if not isinstance(identity, list) or len(identity) != 9:
            raise SnapshotValidationError("事实身份数组必须是固定九项")
        try:
            fact = FactRecord.model_validate(entry["fact"])
        except ValueError as exc:
            raise SnapshotValidationError(f"事实快照无法解析：{exc}") from None
        if fact.fact_id in seen:
            raise SnapshotValidationError(f"事实 {fact.fact_id} 在快照中重复")
        seen.add(fact.fact_id)
        if fact.source_doc_id != raw_doc_id or identity[0] != raw_doc_id:
            raise SnapshotValidationError(f"事实 {fact.fact_id} 的来源与快照不一致")
        if fact.visibility != visibility:
            raise SnapshotValidationError(f"事实 {fact.fact_id} 的可见性与快照不一致")
        # 原始身份数组不可变：人工只更新事实快照，因此 ID 仍由最初的九项身份决定。
        if not all(item is None or isinstance(item, str) for item in identity):
            raise SnapshotValidationError(f"事实 {fact.fact_id} 的身份数组含非法类型")
        if fact.fact_id != f"fact_{identity_digest(identity)}":
            raise SnapshotValidationError(f"事实 {fact.fact_id} 的 ID 与身份摘要不一致")
        result.append(FactSnapshot(tuple(identity), fact))
    return tuple(result)


def _load_reviews(payload: Any, *, visibility: Visibility) -> tuple[ReviewItem, ...]:
    if not isinstance(payload, list):
        raise SnapshotValidationError("reviews 快照必须是数组")
    result: list[ReviewItem] = []
    seen: set[str] = set()
    for entry in payload:
        if not isinstance(entry, dict):
            raise SnapshotValidationError("审核项快照结构不合法")
        try:
            item = ReviewItem.model_validate(entry)
        except ValueError as exc:
            raise SnapshotValidationError(f"审核项快照无法解析：{exc}") from None
        if item.review_id in seen:
            raise SnapshotValidationError(f"审核项 {item.review_id} 在快照中重复")
        seen.add(item.review_id)
        if item.visibility != visibility:
            raise SnapshotValidationError(f"审核项 {item.review_id} 的可见性与快照不一致")
        result.append(item)
    return tuple(result)


def snapshot_from_document(doc: VaultDocument, *, scope: str | Visibility) -> WikiSnapshot:
    """把已解析的生成页还原为快照，并校验版本、来源、范围、身份、ID 与引用。"""
    visibility = scope_visibility(scope)
    fm = doc.frontmatter
    if fm.visibility != visibility:
        raise SnapshotValidationError("快照所在范围与 frontmatter 可见性不符")
    if fm.source_type != SourceType.WIKI or fm.layer != VaultLayer.WIKI:
        raise SnapshotValidationError("快照页必须是 layer=wiki、source_type=wiki")
    stored = fm.extra.get(EXTRA_KEY)
    if not isinstance(stored, dict):
        raise SnapshotValidationError(f"缺少 {EXTRA_KEY} 快照块")
    version = stored.get("version")
    if not isinstance(version, int) or isinstance(version, bool) or version != SNAPSHOT_VERSION:
        raise SnapshotValidationError(f"未知快照版本：{version!r}")
    raw_doc_id = stored.get("raw_doc_id")
    if not isinstance(raw_doc_id, str) or not raw_doc_id:
        raise SnapshotValidationError("快照缺少来源 raw_doc_id")
    if fm.id != wiki_doc_id(raw_doc_id, visibility):
        raise SnapshotValidationError(f"快照 ID 与来源不符：{fm.id}")
    fingerprint = stored.get("fingerprint")
    if not isinstance(fingerprint, str) or not fingerprint.startswith("sha256:"):
        raise SnapshotValidationError("快照缺少稳定指纹")

    facts = _load_facts(stored.get("facts"), raw_doc_id=raw_doc_id, visibility=visibility)
    reviews = _load_reviews(stored.get("reviews"), visibility=visibility)
    fact_ids = {entry.fact.fact_id for entry in facts}
    for item in reviews:
        if item.proposed_fact_id is None or item.proposed_fact_id not in fact_ids:
            raise SnapshotValidationError(f"审核项 {item.review_id} 的新事实不在本页快照中")
        if item.existing_fact_id is None:
            raise SnapshotValidationError(f"审核项 {item.review_id} 缺少旧事实引用")
    return WikiSnapshot(
        raw_doc_id=raw_doc_id,
        wiki_doc_id=fm.id,
        visibility=visibility,
        vault_path=doc.vault_path,
        title=fm.title,
        fingerprint=fingerprint,
        body=doc.body,
        summary=fm.summary,
        entities=tuple(fm.entities),
        facts=facts,
        reviews=reviews,
    )


def load_snapshot(
    *,
    vault_root: Path | str,
    wiki_path: str | Path,
    scope: str | Visibility,
) -> WikiSnapshot:
    """读取并校验单篇生成 Wiki 快照。"""
    root = Path(vault_root)
    path = Path(wiki_path)
    if not path.is_absolute():
        path = root / path
    if not path.is_file():
        raise SnapshotValidationError(f"快照文件不存在：{path.name}")
    doc = db.load_vault_document(path, vault_root=root)
    return snapshot_from_document(doc, scope=scope)


def load_snapshot_for_raw(
    raw_doc_id: str, *, vault_root: Path | str, scope: str | Visibility
) -> WikiSnapshot | None:
    """按稳定路径查找某来源的既有生成页快照；不存在返回 None。"""
    root = Path(vault_root)
    path = root / wiki_rel_path(raw_doc_id, scope)
    if not path.is_file():
        return None
    return load_snapshot(vault_root=root, wiki_path=path, scope=scope)


def load_scope_snapshots(*, vault_root: Path | str, scope: str | Visibility) -> list[WikiSnapshot]:
    """按稳定顺序读取某范围内全部生成 Wiki 快照；非本工具页面直接报错。"""
    root = Path(vault_root)
    visibility = scope_visibility(scope)
    base = root / visibility.value / WIKI_DIR
    if not base.is_dir():
        return []
    snapshots: list[WikiSnapshot] = []
    for path in sorted(base.glob("**/*.md"), key=lambda p: p.as_posix()):
        doc = db.load_vault_document(path, vault_root=root)
        snapshots.append(snapshot_from_document(doc, scope=visibility))
    return snapshots


# ---------------------------------------------------------------------------
# 恢复
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class RestoreReport:
    """恢复结果摘要；不包含私有正文，也不删除任何记录。"""

    scope: str
    snapshots: int
    facts: int
    reviews: int
    unexplained_facts: tuple[str, ...] = ()
    unexplained_reviews: tuple[str, ...] = ()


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


def _collect_snapshot_records(
    snapshots: Sequence[WikiSnapshot],
) -> tuple[dict[str, FactRecord], dict[str, ReviewItem]]:
    facts: dict[str, FactRecord] = {}
    reviews: dict[str, ReviewItem] = {}
    for snapshot in snapshots:
        for entry in snapshot.facts:
            fact = entry.fact
            existing = facts.get(fact.fact_id)
            if existing is not None and existing.model_dump() != fact.model_dump():
                raise RestoreError(f"同一事实 {fact.fact_id} 在多份快照中内容矛盾")
            facts[fact.fact_id] = fact
        for item in snapshot.reviews:
            existing = reviews.get(item.review_id)
            if existing is not None and existing.model_dump() != item.model_dump():
                raise RestoreError(f"同一审核项 {item.review_id} 在多份快照中内容矛盾")
            reviews[item.review_id] = item
    return facts, reviews


def _assert_restore_acyclic(
    conn: sqlite3.Connection,
    facts: Mapping[str, FactRecord],
    *,
    visibility: Visibility,
) -> None:
    """合并现有正式链与快照指针，检测环、缺前驱与跨范围引用。"""
    scope = visibility.value
    edges: dict[str, str | None] = {}
    for row in conn.execute(
        "SELECT fact_id, supersedes_id, status, visibility FROM facts WHERE visibility = ?",
        (scope,),
    ):
        if FactStatus(row["status"]) in FORMAL_STATUSES:
            edges[row["fact_id"]] = row["supersedes_id"]
    for fact in facts.values():
        if fact.status in FORMAL_STATUSES:
            edges[fact.fact_id] = fact.supersedes_id

    for start, predecessor in edges.items():
        seen = {start}
        current = predecessor
        while current is not None:
            if current in seen:
                raise RestoreError(f"正式替代链成环：起点 {start}")
            seen.add(current)
            candidate = facts.get(current)
            if candidate is not None:
                if candidate.visibility != visibility:
                    break
                current = candidate.supersedes_id
                continue
            row = conn.execute(
                "SELECT visibility, supersedes_id, status FROM facts WHERE fact_id = ?",
                (current,),
            ).fetchone()
            if row is None:
                raise RestoreError(f"正式替代链缺少前驱：{current}")
            if row["visibility"] != scope:
                break
            if FactStatus(row["status"]) not in FORMAL_STATUSES:
                break
            current = row["supersedes_id"]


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


def restore_scope(
    conn: sqlite3.Connection,
    *,
    vault_root: Path | str,
    scope: str | Visibility,
) -> RestoreReport:
    """从同范围快照恢复事实与审核；零 LLM、先指针后链、最后审核。"""
    visibility = scope_visibility(scope)
    snapshots = load_scope_snapshots(vault_root=vault_root, scope=visibility)
    facts, reviews = _collect_snapshot_records(snapshots)

    for fact in facts.values():
        page = conn.execute(
            "SELECT visibility, layer FROM pages WHERE doc_id = ?", (fact.source_doc_id,)
        ).fetchone()
        if page is None:
            raise RestoreError(f"来源文档 {fact.source_doc_id} 尚未进入 pages，拒绝恢复")
        if page["visibility"] != visibility.value or page["layer"] != VaultLayer.RAW.value:
            raise RestoreError(f"来源文档 {fact.source_doc_id} 的范围或层级不符")
    for snapshot in snapshots:
        page = conn.execute(
            "SELECT visibility, layer FROM pages WHERE doc_id = ?", (snapshot.wiki_doc_id,)
        ).fetchone()
        if page is None:
            raise RestoreError(f"生成页 {snapshot.wiki_doc_id} 尚未进入 pages，拒绝恢复")
        if page["visibility"] != visibility.value:
            raise RestoreError(f"生成页 {snapshot.wiki_doc_id} 的可见性不符")

    for fact in facts.values():
        if fact.supersedes_id is None:
            continue
        if fact.supersedes_id in facts:
            continue
        row = conn.execute(
            "SELECT visibility FROM facts WHERE fact_id = ?", (fact.supersedes_id,)
        ).fetchone()
        if row is None:
            raise RestoreError(f"事实 {fact.fact_id} 的前驱 {fact.supersedes_id} 不存在")
        if row["visibility"] != visibility.value:
            raise RestoreError(f"事实 {fact.fact_id} 的前驱跨范围，拒绝恢复")

    _assert_restore_acyclic(conn, facts, visibility=visibility)

    # 非空库中无法由快照解释的记录只报告，不静默删除。
    known_facts = set(facts)
    known_reviews = set(reviews)
    unexplained_facts = tuple(
        row["fact_id"]
        for row in conn.execute(
            "SELECT fact_id FROM facts WHERE visibility = ? ORDER BY fact_id",
            (visibility.value,),
        )
        if row["fact_id"] not in known_facts
    )
    unexplained_reviews = tuple(
        row["review_id"]
        for row in conn.execute(
            "SELECT review_id FROM review_queue WHERE visibility = ? ORDER BY review_id",
            (visibility.value,),
        )
        if row["review_id"] not in known_reviews
    )

    with conn:
        for fact in facts.values():
            conn.execute(_FACT_UPSERT, _fact_row(fact, supersedes_id=None))
        for fact in facts.values():
            conn.execute(
                "UPDATE facts SET supersedes_id = ?, status = ? WHERE fact_id = ?",
                (fact.supersedes_id, fact.status.value, fact.fact_id),
            )
            if fact.supersedes_id is not None and fact.status in FORMAL_STATUSES:
                assert_no_cycle(
                    conn,
                    proposed_fact_id=fact.fact_id,
                    existing_fact_id=fact.supersedes_id,
                    visibility=visibility,
                )
        for item in reviews.values():
            conn.execute(_REVIEW_UPSERT, _review_row(item))

    return RestoreReport(
        scope=visibility.value,
        snapshots=len(snapshots),
        facts=len(facts),
        reviews=len(reviews),
        unexplained_facts=unexplained_facts,
        unexplained_reviews=unexplained_reviews,
    )


__all__ = [
    "EXTRA_KEY",
    "SNAPSHOT_VERSION",
    "FactSnapshot",
    "RestoreError",
    "RestoreReport",
    "SnapshotValidationError",
    "WikiConflictError",
    "WikiSnapshot",
    "WikiStoreError",
    "WikiWriteError",
    "build_snapshot",
    "compute_fingerprint",
    "document_status",
    "find_raw_document",
    "load_scope_snapshots",
    "load_snapshot",
    "load_snapshot_for_raw",
    "render_wiki_body",
    "restore_scope",
    "scope_visibility",
    "snapshot_from_document",
    "wiki_doc_id",
    "wiki_rel_path",
    "wiki_title",
    "write_snapshot",
    "write_snapshots",
]
