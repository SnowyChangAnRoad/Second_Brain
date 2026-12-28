"""M2.5 删库重建与幂等验收脚本离线单测（临时 Vault + 确定性 fake embedder）。"""

from __future__ import annotations

import copy
import importlib.util
import sys
from pathlib import Path

import pytest

from second_brain.index import db as index_db
from second_brain.index.embedder import FakeEmbedder
from second_brain.models import (
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    render_vault_markdown,
)

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "verify_rebuild.py"


def _load_script():
    spec = importlib.util.spec_from_file_location("verify_rebuild", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


verify = _load_script()

PUBLIC_A = "public/raw/firefly/ff_alpha.md"
PUBLIC_B = "public/raw/firefly/ff_beta.md"
PRIVATE_REL = "private/raw/plan/plan_delta.md"

BODY_A = "# 甲文档\n\n甲段落包含 [[乙文档]] 双链。"
BODY_B = "# 乙文档\n\n乙段落原文内容。"
BODY_B_CHANGED = "# 乙文档\n\n乙段落改写后的内容。"
BODY_PRIVATE = "# 私有计划\n\n私有段落原文内容。"


def _write_doc(
    vault: Path,
    rel: str,
    *,
    doc_id: str,
    body: str,
    title: str,
    visibility: Visibility = Visibility.PUBLIC,
    source_type: SourceType = SourceType.FIREFLY,
    **fields,
) -> Path:
    fm = VaultFrontmatter(
        id=doc_id,
        title=title,
        source_type=source_type,
        source_path=f"sample/{doc_id}.md",
        source_hash=compute_source_hash(body),
        visibility=visibility,
        updated_at="2026-12-01",
        layer=VaultLayer.RAW,
        **fields,
    )
    path = vault / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_vault_markdown(fm, body), encoding="utf-8", newline="\n")
    return path


def _make_vault(tmp_path: Path) -> Path:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_A, doc_id="ff_alpha", body=BODY_A, title="甲文档")
    _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body=BODY_B, title="乙文档")
    _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_delta",
        body=BODY_PRIVATE,
        title="私有计划",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    return vault


@pytest.fixture()
def vault(tmp_path: Path) -> Path:
    return _make_vault(tmp_path)


def _empty_digest() -> dict[str, dict]:
    return {
        table: {"rows": 0, "sha256": "sha256:0", "visibility": {"public": 0, "private": 0}}
        for table in verify.DIGEST_TABLES
    }


# ---------------------------------------------------------------------------
# 验收流程
# ---------------------------------------------------------------------------


def test_verification_passes_and_rebuild_is_identical(vault: Path, tmp_path: Path) -> None:
    report = verify.run_verification(vault, tmp_path / "brain.db", FakeEmbedder())

    assert report.ok, report.all_issues()
    assert report.rebuild_issues == []
    assert report.incremental_issues == []
    assert report.integrity_issues == []
    assert report.documents == {"total": 3, "public": 2, "private": 1}
    assert report.digest["pages"]["rows"] == 3
    assert report.digest["pages"]["visibility"] == {"public": 2, "private": 1}
    assert report.digest["chunks"]["visibility"] == {"public": 2, "private": 1}
    assert report.digest["links"]["rows"] == 1
    assert report.digest["links"]["visibility"] == {"public": 1, "private": 0}
    assert (tmp_path / "brain.db").exists()


def test_second_run_skips_every_document(vault: Path, tmp_path: Path) -> None:
    db_path = tmp_path / "brain.db"
    verify.run_verification(vault, db_path, FakeEmbedder())

    conn = index_db.connect(db_path)
    try:
        counts = verify.build_full_index(conn, vault, FakeEmbedder())
    finally:
        conn.close()

    assert counts["skip"] == 3
    assert counts["documents"] == 3
    assert counts["insert"] == 0
    assert counts["update"] == 0
    assert counts["embedded"] == 0


def test_modifying_one_document_changes_only_related_tables(
    vault: Path, tmp_path: Path
) -> None:
    db_path = tmp_path / "brain.db"
    verify.run_verification(vault, db_path, FakeEmbedder())

    conn = index_db.connect(db_path)
    try:
        before = verify.collect_digest(conn)
        alpha_chunks = [
            row["chunk_id"]
            for row in conn.execute(
                "SELECT chunk_id FROM chunks WHERE doc_id = 'ff_alpha' ORDER BY chunk_index"
            ).fetchall()
        ]
        _write_doc(vault, PUBLIC_B, doc_id="ff_beta", body=BODY_B_CHANGED, title="乙文档")
        counts = verify.build_full_index(conn, vault, FakeEmbedder())
        after = verify.collect_digest(conn)
        alpha_chunks_after = [
            row["chunk_id"]
            for row in conn.execute(
                "SELECT chunk_id FROM chunks WHERE doc_id = 'ff_alpha' ORDER BY chunk_index"
            ).fetchall()
        ]
    finally:
        conn.close()

    assert counts["update"] == 1
    assert counts["skip"] == 2
    assert counts["embedded"] == 1
    assert alpha_chunks == alpha_chunks_after == ["ff_alpha#c0000"]
    changed = {table for table in verify.DIGEST_TABLES if before[table] != after[table]}
    assert changed == {"pages", "chunks", "pages_fts", "chunks_fts", "vec_chunks"}
    assert before["links"] == after["links"]
    assert before["page_entities"] == after["page_entities"]


def test_deleted_document_and_graph_match_clean_build(vault: Path, tmp_path: Path) -> None:
    _write_doc(
        vault, PUBLIC_B, doc_id="ff_beta", title="乙文档",
        body=BODY_B + " [[甲文档]]", tags=["乙独有标签"],
    )
    model = FakeEmbedder()
    conn = index_db.init_db(tmp_path / "incremental.db")
    try:
        verify.build_full_index(conn, vault, model)
        assert conn.execute("SELECT count(*) FROM links WHERE is_resolved = 1").fetchone()[0] == 2
        assert conn.execute("SELECT count(*) FROM entities").fetchone()[0] > 0
        (vault / PUBLIC_B).unlink()
        counts = verify.build_full_index(conn, vault, model)
        assert counts["skip"] == 2 and counts["embedded"] == 0
        assert not verify.scope_integrity_issues(conn)
        links = conn.execute("SELECT src_doc_id, dst_doc_id, is_resolved FROM links")
        assert [tuple(row) for row in links] == [("ff_alpha", None, 0)]
        incremental = verify.collect_digest(conn)
    finally:
        conn.close()
    fresh = index_db.init_db(tmp_path / "fresh.db")
    try:
        verify.build_full_index(fresh, vault, model)
        assert incremental == verify.collect_digest(fresh)
    finally:
        fresh.close()


def test_cli_without_db_uses_temporary_directory(vault: Path, monkeypatch) -> None:
    assert verify.build_parser().parse_args([]).db is None
    targets = []
    original = verify.run_verification

    def capture(root, target, model, **kwargs):
        assert target.parent.is_dir() and target.parent.name.startswith("verify-rebuild-")
        targets.append(target)
        return original(root, target, model, **kwargs)

    monkeypatch.setattr(verify, "run_verification", capture)
    assert verify.main(["--vault", str(vault)]) == 0
    assert len(targets) == 1 and not targets[0].parent.exists()


def test_public_document_must_not_link_into_private(vault: Path, tmp_path: Path) -> None:
    db_path = tmp_path / "brain.db"
    verify.run_verification(vault, db_path, FakeEmbedder())

    conn = index_db.connect(db_path)
    try:
        conn.execute(
            "INSERT INTO links "
            "(src_doc_id, dst_doc_id, raw_target, link_type, visibility, context, is_resolved) "
            "VALUES (?, ?, ?, 'wikilink', 'public', '', 1)",
            ("ff_alpha", "plan_delta", "私有计划"),
        )
        conn.commit()
        issues = verify.scope_integrity_issues(conn)
    finally:
        conn.close()

    assert any("public 页面链接到 private 页面" in issue for issue in issues)


def test_compare_digests_reports_table_and_field() -> None:
    baseline = _empty_digest()
    assert verify.compare_digests(baseline, copy.deepcopy(baseline)) == []

    tampered = copy.deepcopy(baseline)
    tampered["chunks"]["rows"] = 2
    tampered["chunks"]["sha256"] = "sha256:b"
    tampered["pages"]["visibility"]["public"] = 5
    issues = verify.compare_digests(baseline, tampered)

    assert "chunks.rows: 0 != 2" in issues
    assert "chunks.sha256: 不一致" in issues
    assert "pages.visibility.public: 0 != 5" in issues
    assert not any(issue.startswith("links.") for issue in issues)


# ---------------------------------------------------------------------------
# CLI 行为
# ---------------------------------------------------------------------------


def test_main_prints_pass_without_private_content_or_paths(
    vault: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = verify.main(["--vault", str(vault), "--db", str(tmp_path / "brain.db")])
    out = capsys.readouterr().out

    assert code == 0
    assert out.strip().splitlines()[-1] == "PASS"
    assert "rebuild_consistency: MATCH" in out
    assert "incremental_skip: 3/3" in out
    assert str(tmp_path) not in out
    assert "乙段落原文内容" not in out
    assert "私有段落原文内容" not in out


def test_main_returns_nonzero_on_digest_mismatch(
    vault: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real_collect = verify.collect_digest
    calls = {"count": 0}

    def tampered(conn):
        digest = copy.deepcopy(real_collect(conn))
        calls["count"] += 1
        if calls["count"] == 2:
            digest["chunks"]["rows"] += 1
        return digest

    monkeypatch.setattr(verify, "collect_digest", tampered)
    code = verify.main(["--vault", str(vault), "--db", str(tmp_path / "brain.db")])
    out = capsys.readouterr().out

    assert code == 1
    assert out.strip().splitlines()[-1] == "FAIL"
    assert "rebuild_consistency: MISMATCH" in out
    assert "chunks.rows" in out
