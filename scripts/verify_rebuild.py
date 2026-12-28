"""M2.5 删库重建与幂等验收脚本。

流程：
1. 读取 Vault，全量建立派生索引（pages/chunks/FTS/向量/图关系）；
2. 导出确定性摘要（每表行数 + 关键哈希 + visibility 分布）；
3. 删除数据库后重建，逐表断言摘要完全一致；
4. 不删库再跑一次增量索引，断言 `skipped == total` 且摘要不变。

用法：
  uv run python scripts/verify_rebuild.py
  uv run python scripts/verify_rebuild.py --vault vault --db data/verify-only.db
  uv run python scripts/verify_rebuild.py --embedder real   # 需本地模型缓存

默认使用临时数据库；显式传入 --db 会删除并重建指定文件。
默认使用确定性 fake embedder，离线即可完成验收；真实模型 smoke 由人工单独执行。
输出只包含行数、哈希前缀与计数，不打印私有正文、绝对路径或完整向量。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import struct
import sys
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from second_brain.index import db, graph  # noqa: E402
from second_brain.index import embedder as embedder_module  # noqa: E402
from second_brain.models import VaultDocument  # noqa: E402

DEFAULT_VAULT = REPO_ROOT / "vault"
DEFAULT_BATCH_SIZE = embedder_module.DEFAULT_BATCH_SIZE

# 摘要覆盖的全部派生表，顺序固定，保证输出稳定。
DIGEST_TABLES = (
    "pages",
    "chunks",
    "pages_fts",
    "chunks_fts",
    "chunk_vec_map",
    "vec_chunks",
    "links",
    "entities",
    "page_entities",
)
# 带 visibility 列、需要统计可见性分布的表。
VISIBILITY_TABLES = frozenset(
    {"pages", "chunks", "pages_fts", "chunks_fts", "chunk_vec_map", "links", "entities"}
)


# ---------------------------------------------------------------------------
# 摘要计算
# ---------------------------------------------------------------------------


def _sha256_text(payload: str) -> str:
    return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _digest_records(records: Iterable[Any]) -> str:
    """对固定顺序的记录列表做规范化 JSON 序列化后取 sha256。"""
    payload = json.dumps(list(records), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return _sha256_text(payload)


def _hash_fields(*values: str) -> str:
    return _sha256_text("\x1f".join(values))


def _hash_vector(blob: bytes) -> str:
    """向量内容摘要：按 6 位小数归一，避免不同设备浮点噪声导致假不一致。"""
    count = len(blob) // 4
    values = struct.unpack(f"<{count}f", blob)
    return _sha256_text(",".join(f"{value:.6f}" for value in values))


def _page_records(conn: sqlite3.Connection) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT doc_id, source_hash, file_hash, visibility FROM pages ORDER BY doc_id"
    ).fetchall()
    return [(row["doc_id"], row["source_hash"], row["file_hash"], row["visibility"]) for row in rows]


def _chunk_records(conn: sqlite3.Connection) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT chunk_id, doc_id, content_hash, char_start, char_end "
        "FROM chunks ORDER BY chunk_id"
    ).fetchall()
    return [
        (row["chunk_id"], row["doc_id"], row["content_hash"], row["char_start"], row["char_end"])
        for row in rows
    ]


def _pages_fts_records(conn: sqlite3.Connection) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT doc_id, visibility, layer, title_seg, summary_seg, tags_seg, body_seg "
        "FROM pages_fts ORDER BY doc_id"
    ).fetchall()
    return [
        (
            row["doc_id"],
            row["visibility"],
            row["layer"],
            _hash_fields(row["title_seg"], row["summary_seg"], row["tags_seg"], row["body_seg"]),
        )
        for row in rows
    ]


def _chunks_fts_records(conn: sqlite3.Connection) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT chunk_id, doc_id, visibility, layer, heading_path_seg, content_seg "
        "FROM chunks_fts ORDER BY chunk_id"
    ).fetchall()
    return [
        (
            row["chunk_id"],
            row["doc_id"],
            row["visibility"],
            row["layer"],
            _hash_fields(row["heading_path_seg"], row["content_seg"]),
        )
        for row in rows
    ]


def _chunk_vec_map_records(conn: sqlite3.Connection) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT chunk_id, doc_id, visibility, model_name FROM chunk_vec_map ORDER BY chunk_id"
    ).fetchall()
    return [
        (row["chunk_id"], row["doc_id"], row["visibility"], row["model_name"]) for row in rows
    ]


def _vec_chunks_records(conn: sqlite3.Connection) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT m.chunk_id AS chunk_id, v.embedding AS embedding "
        "FROM vec_chunks v JOIN chunk_vec_map m ON m.vec_rowid = v.rowid "
        "ORDER BY m.chunk_id"
    ).fetchall()
    return [(row["chunk_id"], _hash_vector(bytes(row["embedding"]))) for row in rows]


def _link_records(conn: sqlite3.Connection) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT src_doc_id, dst_doc_id, raw_target, link_type, visibility, is_resolved "
        "FROM links "
        "ORDER BY src_doc_id, link_type, raw_target, COALESCE(dst_doc_id, ''), "
        "visibility, is_resolved"
    ).fetchall()
    return [
        (
            row["src_doc_id"],
            row["dst_doc_id"],
            row["raw_target"],
            row["link_type"],
            row["visibility"],
            row["is_resolved"],
        )
        for row in rows
    ]


def _entity_records(conn: sqlite3.Connection) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT entity_id, normalized_name, entity_type, visibility "
        "FROM entities ORDER BY entity_id"
    ).fetchall()
    return [
        (row["entity_id"], row["normalized_name"], row["entity_type"], row["visibility"])
        for row in rows
    ]


def _page_entity_records(conn: sqlite3.Connection) -> list[tuple[Any, ...]]:
    rows = conn.execute(
        "SELECT doc_id, entity_id, mention_count FROM page_entities ORDER BY doc_id, entity_id"
    ).fetchall()
    return [(row["doc_id"], row["entity_id"], row["mention_count"]) for row in rows]


def _visibility_distribution(conn: sqlite3.Connection, table: str) -> dict[str, int]:
    counts = {"public": 0, "private": 0}
    rows = conn.execute(f"SELECT visibility, count(*) AS n FROM {table} GROUP BY visibility")
    for row in rows:
        counts[str(row["visibility"])] = int(row["n"])
    return counts


def collect_digest(conn: sqlite3.Connection) -> dict[str, dict[str, Any]]:
    """导出确定性摘要：固定表顺序、固定行顺序，只保留稳定业务字段。"""
    records: dict[str, list[tuple[Any, ...]]] = {
        "pages": _page_records(conn),
        "chunks": _chunk_records(conn),
        "pages_fts": _pages_fts_records(conn),
        "chunks_fts": _chunks_fts_records(conn),
        "chunk_vec_map": _chunk_vec_map_records(conn),
        "vec_chunks": _vec_chunks_records(conn),
        "links": _link_records(conn),
        "entities": _entity_records(conn),
        "page_entities": _page_entity_records(conn),
    }
    digest: dict[str, dict[str, Any]] = {}
    for table in DIGEST_TABLES:
        digest[table] = {
            "rows": len(records[table]),
            "sha256": _digest_records(records[table]),
            "visibility": (
                _visibility_distribution(conn, table) if table in VISIBILITY_TABLES else {}
            ),
        }
    return digest


def compare_digests(
    expected: dict[str, dict[str, Any]], actual: dict[str, dict[str, Any]]
) -> list[str]:
    """逐表比对摘要，返回具体不一致的表与字段。"""
    issues: list[str] = []
    for table in DIGEST_TABLES:
        left = expected.get(table)
        right = actual.get(table)
        if left is None or right is None:
            issues.append(f"{table}: 摘要缺失")
            continue
        if left["rows"] != right["rows"]:
            issues.append(f"{table}.rows: {left['rows']} != {right['rows']}")
        if left["sha256"] != right["sha256"]:
            issues.append(f"{table}.sha256: 不一致")
        for scope in ("public", "private"):
            left_count = left["visibility"].get(scope, 0)
            right_count = right["visibility"].get(scope, 0)
            if left_count != right_count:
                issues.append(f"{table}.visibility.{scope}: {left_count} != {right_count}")
    return issues


# ---------------------------------------------------------------------------
# 可见性一致性
# ---------------------------------------------------------------------------

_INTEGRITY_CHECKS: Sequence[tuple[str, str]] = (
    (
        "chunks.visibility 与 pages 不一致",
        "SELECT count(*) AS n FROM chunks c JOIN pages p ON p.doc_id = c.doc_id "
        "WHERE c.visibility != p.visibility",
    ),
    (
        "chunk_vec_map.visibility 与 pages 不一致",
        "SELECT count(*) AS n FROM chunk_vec_map m JOIN pages p ON p.doc_id = m.doc_id "
        "WHERE m.visibility != p.visibility",
    ),
    (
        "links.visibility 与源页面不一致",
        "SELECT count(*) AS n FROM links l JOIN pages p ON p.doc_id = l.src_doc_id "
        "WHERE l.visibility != p.visibility",
    ),
    (
        "public 页面链接到 private 页面",
        "SELECT count(*) AS n FROM links l JOIN pages s ON s.doc_id = l.src_doc_id "
        "JOIN pages d ON d.doc_id = l.dst_doc_id "
        "WHERE s.visibility = 'public' AND d.visibility = 'private'",
    ),
    (
        "page_entities 实体可见性与页面不一致",
        "SELECT count(*) AS n FROM page_entities pe "
        "JOIN entities e ON e.entity_id = pe.entity_id "
        "JOIN pages p ON p.doc_id = pe.doc_id WHERE e.visibility != p.visibility",
    ),
    (
        "vec_chunks 存在孤儿向量",
        "SELECT count(*) AS n FROM vec_chunks v "
        "WHERE NOT EXISTS (SELECT 1 FROM chunk_vec_map m WHERE m.vec_rowid = v.rowid)",
    ),
)


def scope_integrity_issues(conn: sqlite3.Connection) -> list[str]:
    """检查跨表 visibility 一致性与孤儿向量；只返回问题描述与计数。"""
    issues: list[str] = []
    for label, sql in _INTEGRITY_CHECKS:
        count = int(conn.execute(sql).fetchone()["n"])
        if count:
            issues.append(f"{label}: {count}")
    return issues


# ---------------------------------------------------------------------------
# 索引构建
# ---------------------------------------------------------------------------


def build_full_index(
    conn: sqlite3.Connection,
    vault_root: Path | str,
    embedder: embedder_module.Embedder,
    *,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> dict[str, int]:
    """全量建立 pages/chunks/FTS/向量与图关系，返回各动作计数。"""
    counts = dict(embedder_module.sync_vault(conn, vault_root, embedder, batch_size=batch_size))
    relations = graph.sync_vault(conn, vault_root)
    counts["links"] = relations["links"]
    counts["entities"] = relations["entities"]
    counts["page_entities"] = relations["page_entities"]
    counts["orphan_entities"] = relations["orphan_entities"]
    counts["documents"] = counts["insert"] + counts["update"] + counts["skip"]
    return counts


def _remove_database(db_path: Path) -> None:
    for suffix in ("", "-wal", "-shm", "-journal"):
        target = Path(f"{db_path}{suffix}")
        if target.exists():
            target.unlink()


def _build_once(
    db_path: Path,
    vault_root: Path,
    embedder: embedder_module.Embedder,
    *,
    batch_size: int,
) -> dict[str, int]:
    conn = db.init_db(db_path, dimension=embedder.dimension)
    try:
        return build_full_index(conn, vault_root, embedder, batch_size=batch_size)
    finally:
        conn.close()


def _digest_once(db_path: Path) -> dict[str, dict[str, Any]]:
    conn = db.connect(db_path)
    try:
        return collect_digest(conn)
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# 验收流程
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class VerificationReport:
    digest: dict[str, dict[str, Any]]
    documents: dict[str, int]
    counts: dict[str, int]
    rebuild_issues: list[str]
    incremental_issues: list[str]
    integrity_issues: list[str]

    @property
    def ok(self) -> bool:
        return not (self.rebuild_issues or self.incremental_issues or self.integrity_issues)

    def all_issues(self) -> list[str]:
        return [*self.rebuild_issues, *self.incremental_issues, *self.integrity_issues]


def _vault_counts(documents: Sequence[VaultDocument]) -> dict[str, int]:
    return {
        "total": len(documents),
        "public": sum(1 for doc in documents if doc.frontmatter.visibility.value == "public"),
        "private": sum(1 for doc in documents if doc.frontmatter.visibility.value == "private"),
    }


def run_verification(
    vault_root: Path | str,
    db_path: Path | str,
    embedder: embedder_module.Embedder,
    *,
    batch_size: int = DEFAULT_BATCH_SIZE,
) -> VerificationReport:
    """执行「全量建库 → 删库重建 → 增量重跑」并返回验收报告。"""
    vault = Path(vault_root)
    target_db = Path(db_path)
    documents = _vault_counts(db.load_vault_documents(vault))

    _remove_database(target_db)
    _build_once(target_db, vault, embedder, batch_size=batch_size)
    first_digest = _digest_once(target_db)

    _remove_database(target_db)
    _build_once(target_db, vault, embedder, batch_size=batch_size)
    rebuild_digest = _digest_once(target_db)
    rebuild_issues = compare_digests(first_digest, rebuild_digest)

    conn = db.connect(target_db)
    try:
        counts = build_full_index(conn, vault, embedder, batch_size=batch_size)
        incremental_digest = collect_digest(conn)
        integrity_issues = scope_integrity_issues(conn)
        page_counts = _visibility_distribution(conn, "pages")
    finally:
        conn.close()

    incremental_issues = compare_digests(rebuild_digest, incremental_digest)
    if documents["total"] == 0:
        incremental_issues.append("vault: 没有可索引的 Markdown 文档")
    if counts["skip"] != counts["documents"]:
        incremental_issues.append(
            f"incremental.skip: skipped={counts['skip']} total={counts['documents']}"
        )
    expected_pages = {"public": documents["public"], "private": documents["private"]}
    if page_counts != expected_pages:
        incremental_issues.append(
            f"pages.visibility: {page_counts} != 期望 {expected_pages}"
        )

    return VerificationReport(
        digest=incremental_digest,
        documents=documents,
        counts=counts,
        rebuild_issues=rebuild_issues,
        incremental_issues=incremental_issues,
        integrity_issues=integrity_issues,
    )


# ---------------------------------------------------------------------------
# 输出
# ---------------------------------------------------------------------------


def _short_hash(value: str) -> str:
    return "sha256:" + value.removeprefix("sha256:")[:16]


def render_report(
    report: VerificationReport, embedder: embedder_module.Embedder
) -> str:
    mode = "fake" if isinstance(embedder, embedder_module.FakeEmbedder) else "real"
    lines = [
        f"verify_rebuild: mode={mode} model={embedder.model_name} dim={embedder.dimension}",
        f"vault_docs: total={report.documents['total']} public={report.documents['public']} "
        f"private={report.documents['private']}",
        "table                   rows  public  private  sha256",
    ]
    for table in DIGEST_TABLES:
        entry = report.digest[table]
        visibility = entry["visibility"]
        public = str(visibility["public"]) if visibility else "-"
        private = str(visibility["private"]) if visibility else "-"
        lines.append(
            f"{table:<23}{entry['rows']:>6}{public:>8}{private:>9}  "
            f"{_short_hash(entry['sha256'])}"
        )
    lines.append(f"rebuild_consistency: {'MATCH' if not report.rebuild_issues else 'MISMATCH'}")
    lines.append(f"incremental_skip: {report.counts['skip']}/{report.counts['documents']}")
    lines.append(
        f"incremental_consistency: {'MATCH' if not report.incremental_issues else 'MISMATCH'}"
    )
    lines.append(f"scope_integrity: {'OK' if not report.integrity_issues else 'FAILED'}")
    for issue in report.all_issues():
        lines.append(f"issue: {issue}")
    lines.append("PASS" if report.ok else "FAIL")
    return "\n".join(lines)


def _sanitize(message: str, vault_root: Path, db_path: Path) -> str:
    for path, placeholder in ((vault_root, "<vault>"), (db_path, "<db>"), (REPO_ROOT, "<repo>")):
        message = message.replace(str(path), placeholder)
    return message


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Second Brain M2.5 删库重建与幂等验收")
    parser.add_argument("--vault", type=Path, default=DEFAULT_VAULT, help="Vault 根目录")
    parser.add_argument("--db", type=Path, help="删除并重建指定库；省略时使用临时库")
    parser.add_argument(
        "--embedder",
        choices=("fake", "real"),
        default="fake",
        help="fake=确定性离线向量（默认）；real=本地真实模型",
    )
    parser.add_argument(
        "--model", default=embedder_module.DEFAULT_MODEL_NAME, help="embedding 模型名"
    )
    parser.add_argument(
        "--batch-size", type=int, default=DEFAULT_BATCH_SIZE, help="向量批量编码大小"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    vault_root = args.vault.resolve()
    from tempfile import TemporaryDirectory

    if not vault_root.is_dir():
        print(f"FAIL: vault 目录不存在: {vault_root.name}")
        return 1
    if args.db is None:
        with TemporaryDirectory(prefix="verify-rebuild-") as directory:
            return _verify(args, vault_root, Path(directory) / "verify.db")
    return _verify(args, vault_root, args.db.resolve())


def _verify(args: argparse.Namespace, vault_root: Path, db_path: Path) -> int:
    try:
        embedder = embedder_module.create_embedder(args.model, fake=args.embedder == "fake")
        report = run_verification(vault_root, db_path, embedder, batch_size=args.batch_size)
    except Exception as exc:  # 环境或数据错误必须以非零退出码暴露
        print(f"FAIL: {type(exc).__name__}: {_sanitize(str(exc), vault_root, db_path)}")
        return 1
    print(render_report(report, embedder))
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
