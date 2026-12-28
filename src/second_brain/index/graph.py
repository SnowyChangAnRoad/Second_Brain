"""M2.4 知识图谱索引：双链、supersedes、标签与实体写入及邻居查询。

设计要点：
- 只读解析已入库的 Vault 文档正文与 frontmatter，不修改 Markdown 真源。
- 目标解析优先精确匹配同 `visibility` 的 `doc_id`，其次标题与 `aliases`；
  解析失败保留 `dst_doc_id=NULL` 与 `is_resolved=0` 的死链，不静默丢弃。
- 跨 `visibility` 引用不解析，避免 public 文档通过双链指向 private 页面。
- `entities` 复用同 `visibility + normalized_name + entity_type` 的既有实体，
  实体 ID 由该三元组哈希得到，重跑稳定、不使用随机 UUID。
- `get_neighbors()` 只支持深度 1～2，默认 scope 为 public，逐跳校验 visibility。
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import unicodedata
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from second_brain.index import db
from second_brain.models import EntityType, Scope, VaultDocument, Visibility

DEFAULT_ENTITY_TYPE = EntityType.CONCEPT
MIN_DEPTH = 1
MAX_DEPTH = 2
CONTEXT_MAX_CHARS = 200
ENTITY_ID_PREFIX = "ent_"

_WIKILINK_RE = re.compile(r"\[\[([^\[\]\n]+?)\]\]")
_WHITESPACE_RE = re.compile(r"\s+")

_LINK_INSERT = """
INSERT INTO links (
    src_doc_id, dst_doc_id, raw_target, link_type, visibility, context, is_resolved
) VALUES (?, ?, ?, ?, ?, ?, ?)
"""


# ---------------------------------------------------------------------------
# 基础解析
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Wikilink:
    """正文中解析出的一个 `[[...]]` 双链。"""

    raw_target: str
    display: str
    context: str


def normalize_entity_name(name: str) -> str:
    """归一化实体名/解析目标：NFKC + 去首尾空白 + 折叠空白 + casefold。"""
    normalized = unicodedata.normalize("NFKC", name).strip().casefold()
    return _WHITESPACE_RE.sub(" ", normalized)


def parse_wikilinks(body: str) -> list[Wikilink]:
    """按出现顺序解析 `[[target]]` 与 `[[target|显示文本]]`，`raw_target` 保留真实目标。"""
    links: list[Wikilink] = []
    for match in _WIKILINK_RE.finditer(body):
        target, _, display = match.group(1).partition("|")
        raw_target = target.strip()
        if not raw_target:
            continue
        line_start = body.rfind("\n", 0, match.start()) + 1
        line_end = body.find("\n", match.end())
        if line_end < 0:
            line_end = len(body)
        context = body[line_start:line_end].strip()[:CONTEXT_MAX_CHARS]
        links.append(
            Wikilink(raw_target=raw_target, display=display.strip() or raw_target, context=context)
        )
    return links


def extract_tags(doc: VaultDocument) -> list[str]:
    """返回 frontmatter `tags` 的保序去重结果；不从正文推断额外标签。"""
    seen: set[str] = set()
    tags: list[str] = []
    for tag in doc.frontmatter.tags:
        value = tag.strip()
        if value and value not in seen:
            seen.add(value)
            tags.append(value)
    return tags


# ---------------------------------------------------------------------------
# 双链目标解析
# ---------------------------------------------------------------------------


class TargetIndex:
    """同 `visibility` 内的目标解析索引：`doc_id` 优先，其次标题与别名。

    标题与别名必须唯一命中才解析；多个不同 `doc_id` 竞争同一名称时返回 None，
    保留未解析原目标供 lint 检查，绝不按最小 ID 猜测。
    """

    def __init__(self, entries: Iterable[tuple[str, str, Sequence[str], str]]) -> None:
        self._by_doc_id: dict[tuple[str, str], str] = {}
        self._by_name: dict[tuple[str, str], set[str]] = {}
        for doc_id, title, aliases, visibility in entries:
            self._by_doc_id[(visibility, normalize_entity_name(doc_id))] = doc_id
            for name in (title, *aliases):
                key = normalize_entity_name(name)
                if key:
                    self._by_name.setdefault((visibility, key), set()).add(doc_id)

    def resolve(self, raw_target: str, visibility: str) -> str | None:
        """返回同 visibility 的唯一目标 `doc_id`；零个或多个候选都返回 None。"""
        key = normalize_entity_name(raw_target)
        if not key:
            return None
        exact = self._by_doc_id.get((visibility, key))
        if exact is not None:
            return exact
        candidates = self._by_name.get((visibility, key))
        if not candidates or len(candidates) != 1:
            return None
        return next(iter(candidates))

    def is_ambiguous(self, raw_target: str, visibility: str) -> bool:
        """目标只命中标题/别名且存在多个不同 `doc_id` 时视为歧义。"""
        key = normalize_entity_name(raw_target)
        if not key or self._by_doc_id.get((visibility, key)) is not None:
            return False
        candidates = self._by_name.get((visibility, key))
        return bool(candidates) and len(candidates) > 1


def build_target_index_from_documents(docs: Iterable[VaultDocument]) -> TargetIndex:
    """用整批 Vault 文档建立解析索引，结果与入库顺序无关（重建幂等）。"""
    return TargetIndex(
        (
            doc.frontmatter.id,
            doc.frontmatter.title,
            doc.frontmatter.aliases,
            doc.frontmatter.visibility.value,
        )
        for doc in docs
    )


def build_target_index_from_db(
    conn: sqlite3.Connection,
    *,
    visibility: Visibility | str | None = None,
) -> TargetIndex:
    """用已入库 `pages` 建立解析索引，供单文档同步时使用。

    显式传入 `visibility` 时 SQL 直接 `WHERE` 限定该范围，绝不先全库读取再过滤。
    """
    if visibility is None:
        rows = conn.execute(
            "SELECT doc_id, title, visibility, frontmatter_json FROM pages"
        ).fetchall()
    else:
        try:
            scope = Visibility(str(visibility)).value
        except ValueError:
            raise ValueError("visibility 只接受 public 或 private") from None
        rows = conn.execute(
            "SELECT doc_id, title, visibility, frontmatter_json FROM pages "
            "WHERE visibility = ? ORDER BY doc_id",
            (scope,),
        ).fetchall()
    return TargetIndex(
        (row["doc_id"], row["title"], _stored_aliases(row["frontmatter_json"]), row["visibility"])
        for row in rows
    )


def _stored_aliases(frontmatter_json: str) -> list[str]:
    try:
        payload = json.loads(frontmatter_json)
    except json.JSONDecodeError:
        return []
    aliases = payload.get("aliases") if isinstance(payload, dict) else None
    return [str(alias) for alias in aliases] if isinstance(aliases, list) else []


# ---------------------------------------------------------------------------
# 实体
# ---------------------------------------------------------------------------


def make_entity_id(normalized_name: str, entity_type: EntityType, visibility: str) -> str:
    """由 `visibility + entity_type + normalized_name` 生成稳定实体 ID。"""
    key = f"{visibility}\x00{entity_type.value}\x00{normalized_name}"
    return ENTITY_ID_PREFIX + hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def _entity_rows(doc: VaultDocument) -> list[tuple[str, str, str]]:
    """显式实体与标签共用概念实体，归一化后优先保留显式名称。"""
    visibility = doc.frontmatter.visibility.value
    rows: dict[str, tuple[str, str, str]] = {}
    for name in (*doc.frontmatter.entities, *doc.frontmatter.tags):
        display = name.strip()
        normalized = normalize_entity_name(display)
        if not normalized:
            continue
        entity_id = make_entity_id(normalized, DEFAULT_ENTITY_TYPE, visibility)
        rows.setdefault(entity_id, (entity_id, display, normalized))
    return list(rows.values())


def _ensure_entity(
    conn: sqlite3.Connection,
    entity_id: str,
    name: str,
    normalized_name: str,
    visibility: str,
    updated_at: str,
) -> str:
    """复用同 `normalized_name + entity_type + visibility` 的实体，返回其真实 ID。"""
    row = conn.execute(
        "SELECT entity_id FROM entities "
        "WHERE normalized_name = ? AND entity_type = ? AND visibility = ?",
        (normalized_name, DEFAULT_ENTITY_TYPE.value, visibility),
    ).fetchone()
    if row is not None:
        conn.execute(
            "UPDATE entities SET name = ?, updated_at = ? WHERE entity_id = ?",
            (name, updated_at, row["entity_id"]),
        )
        return str(row["entity_id"])
    conn.execute(
        "INSERT INTO entities (entity_id, name, normalized_name, entity_type, visibility, "
        "description, page_doc_id, created_at, updated_at) "
        "VALUES (?, ?, ?, ?, ?, '', NULL, ?, ?)",
        (
            entity_id,
            name,
            normalized_name,
            DEFAULT_ENTITY_TYPE.value,
            visibility,
            updated_at,
            updated_at,
        ),
    )
    return entity_id


def sweep_orphan_entities(conn: sqlite3.Connection) -> int:
    """删除不再被任何 `page_entities` 引用的孤儿实体，返回清理条数。"""
    rows = conn.execute(
        "SELECT e.entity_id FROM entities e "
        "WHERE NOT EXISTS (SELECT 1 FROM page_entities pe WHERE pe.entity_id = e.entity_id) "
        "ORDER BY e.entity_id"
    ).fetchall()
    if not rows:
        return 0
    ids = [row["entity_id"] for row in rows]
    with conn:
        conn.executemany("DELETE FROM entities WHERE entity_id = ?", [(item,) for item in ids])
    return len(ids)


# ---------------------------------------------------------------------------
# 写入
# ---------------------------------------------------------------------------


def sync_document(
    conn: sqlite3.Connection,
    doc: VaultDocument,
    *,
    targets: TargetIndex | None = None,
) -> dict[str, int]:
    """按当前目标集合校正关系，返回同步后的关系数量。"""
    fm = doc.frontmatter
    visibility = fm.visibility.value
    page = conn.execute(
        "SELECT tags_json, supersedes_id FROM pages WHERE doc_id = ?", (fm.id,)
    ).fetchone()
    if page is None:
        raise ValueError(f"页面 '{fm.id}' 尚未写入 pages，请先索引该文档")

    index = targets if targets is not None else build_target_index_from_db(conn)

    def _link_row(
        raw_target: str, link_type: str, context: str
    ) -> tuple[str, str | None, str, str, str, str, int]:
        dst = index.resolve(raw_target, visibility)
        # supersedes 只接受原始文档 ID，不能用同名标题或别名替代。
        if link_type == "supersedes" and dst != raw_target:
            dst = None
        return (fm.id, dst, raw_target, link_type, visibility, context, int(dst is not None))

    links = [_link_row(link.raw_target, "wikilink", link.context) for link in parse_wikilinks(doc.body)]
    supersedes = [_link_row(target, "supersedes", "") for target in fm.supersedes]
    links.extend(supersedes)
    supersedes_id = supersedes[0][1] if len(supersedes) == 1 else None
    stored_links = conn.execute(
        "SELECT src_doc_id, dst_doc_id, raw_target, link_type, visibility, context, is_resolved "
        "FROM links WHERE src_doc_id = ? ORDER BY link_id", (fm.id,),
    )
    links_changed = [tuple(row) for row in stored_links] != links
    entities = _entity_rows(doc)
    existing = {
        row[0]: row[1] for row in conn.execute(
            "SELECT entity_id, mention_count FROM page_entities WHERE doc_id = ?", (fm.id,)
        )
    }
    tags_json = json.dumps(extract_tags(doc), ensure_ascii=False)
    with conn:
        if tuple(page) != (tags_json, supersedes_id):
            conn.execute(
                "UPDATE pages SET tags_json = ?, supersedes_id = ? WHERE doc_id = ?",
                (tags_json, supersedes_id, fm.id),
            )
        if links_changed:
            conn.execute("DELETE FROM links WHERE src_doc_id = ?", (fm.id,))
            conn.executemany(_LINK_INSERT, links)
        for entity_id, name, normalized in entities:
            if entity_id not in existing:
                entity_id = _ensure_entity(conn, entity_id, name, normalized, visibility, fm.updated_at)
            if existing.pop(entity_id, None) != 1:
                conn.execute(
                    "INSERT OR REPLACE INTO page_entities (doc_id, entity_id, mention_count) "
                    "VALUES (?, ?, 1)", (fm.id, entity_id),
                )
        if existing:
            conn.executemany(
                "DELETE FROM page_entities WHERE doc_id = ? AND entity_id = ?",
                [(fm.id, entity_id) for entity_id in existing],
            )
    return {"links": len(links), "entities": len(entities), "page_entities": len(entities)}


def sync_vault(conn: sqlite3.Connection, vault_root: Path | str) -> dict[str, int]:
    """同步整库的关系层；`pages` 必须已入库，结束后清扫孤儿实体。"""
    docs = db.load_vault_documents(vault_root)
    targets = build_target_index_from_documents(docs)
    totals = {
        "documents": 0,
        "links": 0,
        "entities": 0,
        "page_entities": 0,
        "orphan_entities": 0,
    }
    for doc in docs:
        counts = sync_document(conn, doc, targets=targets)
        totals["documents"] += 1
        for key in ("links", "entities", "page_entities"):
            totals[key] += counts[key]
    totals["orphan_entities"] = sweep_orphan_entities(conn)
    return totals


# ---------------------------------------------------------------------------
# 读取
# ---------------------------------------------------------------------------

_FORWARD_SQL = (
    "SELECT l.dst_doc_id AS other FROM links l "
    "JOIN pages p ON p.doc_id = l.dst_doc_id "
    "WHERE l.src_doc_id = ? AND l.is_resolved = 1 AND l.dst_doc_id IS NOT NULL"
)
_BACKWARD_SQL = (
    "SELECT l.src_doc_id AS other FROM links l "
    "JOIN pages p ON p.doc_id = l.src_doc_id "
    "WHERE l.dst_doc_id = ? AND l.is_resolved = 1"
)


def _one_hop(conn: sqlite3.Connection, doc_id: str, scope: Scope) -> list[str]:
    """返回一跳邻居（双向），逐跳过滤 `links.visibility` 与目标页 `pages.visibility`。"""
    forward, backward = _FORWARD_SQL, _BACKWARD_SQL
    params: list[Any] = [doc_id]
    if scope != Scope.ALL:
        forward += " AND l.visibility = ? AND p.visibility = ?"
        backward += " AND l.visibility = ? AND p.visibility = ?"
        params = [doc_id, scope.value, scope.value]
    neighbors: set[str] = set()
    for sql in (forward, backward):
        neighbors.update(row["other"] for row in conn.execute(sql, params))
    neighbors.discard(doc_id)
    return sorted(neighbors)


def get_neighbors(
    conn: sqlite3.Connection,
    doc_id: str,
    *,
    depth: int = 1,
    scope: Scope = Scope.PUBLIC,
) -> list[dict[str, Any]]:
    """按双向链接扩展 1～2 跳邻居；结果按 `(depth, doc_id)` 稳定排序。

    `scope` 默认 public：起点页、每一跳的 `links.visibility` 与到达页
    `pages.visibility` 都必须与 scope 一致，禁止从 public 跳入 private。
    """
    if depth < MIN_DEPTH or depth > MAX_DEPTH:
        raise ValueError(f"depth 只支持 {MIN_DEPTH} 或 {MAX_DEPTH}，收到 {depth}")

    origin = conn.execute(
        "SELECT visibility FROM pages WHERE doc_id = ?", (doc_id,)
    ).fetchone()
    if origin is None:
        return []
    if scope != Scope.ALL and origin["visibility"] != scope.value:
        return []

    paths: dict[str, tuple[str, ...]] = {doc_id: (doc_id,)}
    frontier = [doc_id]
    for _ in range(depth):
        next_frontier: list[str] = []
        for current in frontier:
            for other in _one_hop(conn, current, scope):
                if other in paths:
                    continue
                paths[other] = (*paths[current], other)
                next_frontier.append(other)
        frontier = next_frontier
        if not frontier:
            break

    reached = sorted(
        ((len(path) - 1, path) for node, path in paths.items() if node != doc_id),
        key=lambda item: (item[0], item[1][-1]),
    )
    if not reached:
        return []

    ids = sorted({path[-1] for _, path in reached})
    placeholders = ",".join("?" for _ in ids)
    params: list[Any] = list(ids)
    clause = ""
    if scope != Scope.ALL:
        clause = " AND visibility = ?"
        params.append(scope.value)
    rows = conn.execute(
        "SELECT doc_id, title, visibility, layer, vault_path FROM pages "
        f"WHERE doc_id IN ({placeholders}){clause}",
        params,
    ).fetchall()
    pages = {row["doc_id"]: row for row in rows}

    results: list[dict[str, Any]] = []
    for level, path in reached:
        row = pages.get(path[-1])
        if row is None:
            continue
        results.append(
            {
                "doc_id": row["doc_id"],
                "title": row["title"],
                "visibility": row["visibility"],
                "layer": row["layer"],
                "vault_path": row["vault_path"],
                "depth": level,
                "via_doc_id": path[-2],
                "path": list(path),
            }
        )
    return results


def list_entities(
    conn: sqlite3.Connection,
    doc_id: str,
    *,
    scope: Scope = Scope.PUBLIC,
) -> list[dict[str, Any]]:
    """读取文档实体；SQL 层同时校验实体与页面 `visibility`。"""
    params: list[Any] = [doc_id]
    clause = ""
    if scope != Scope.ALL:
        clause = " AND e.visibility = ? AND p.visibility = ?"
        params.extend([scope.value, scope.value])
    rows = conn.execute(
        "SELECT e.entity_id, e.name, e.normalized_name, e.entity_type, e.visibility, "
        "pe.mention_count "
        "FROM page_entities pe "
        "JOIN entities e ON e.entity_id = pe.entity_id "
        "JOIN pages p ON p.doc_id = pe.doc_id "
        f"WHERE pe.doc_id = ?{clause} "
        "ORDER BY e.entity_id",
        params,
    ).fetchall()
    return [dict(row) for row in rows]
