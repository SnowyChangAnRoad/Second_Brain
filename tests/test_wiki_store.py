"""M3.3-C Wiki 快照、写入回滚与零 LLM 恢复离线单测。"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from second_brain.core import wiki_store
from second_brain.core.conflicts import identity_payload, make_fact_id, make_review_id
from second_brain.core.temporal import fact_from_row
from second_brain.core.wiki_store import (
    FactSnapshot,
    RestoreError,
    SnapshotValidationError,
    WikiConflictError,
    WikiWriteError,
    build_snapshot,
    compute_fingerprint,
    load_scope_snapshots,
    load_snapshot,
    load_snapshot_for_raw,
    restore_scope,
    wiki_doc_id,
    wiki_rel_path,
    write_snapshot,
    write_snapshots,
)
from second_brain.index import db
from second_brain.index.db import init_db
from second_brain.llm.client import ExtractedFact
from second_brain.models import (
    ConflictType,
    FactRecord,
    FactStatus,
    ReviewItem,
    ReviewStatus,
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_bytes_hash,
    compute_source_hash,
    parse_vault_markdown,
    render_vault_markdown,
)

REL_A = "public/raw/firefly/ff_alpha.md"
REL_B = "public/raw/firefly/ff_beta.md"
BODY_A = "参见[[星桥|项目页]]。\n自2026-04-01起，星桥生产环境的默认端口由8080改为9000。"
BODY_B = "星桥生产环境的默认端口为8080。"
QUOTE = "自2026-04-01起，星桥生产环境的默认端口由8080改为9000。"
TOPIC = "星桥网络"
SUBJECT = "星桥生产环境"
PREDICATE = "默认端口"
TIMESTAMP = "2026-12-28T00:00:00+00:00"
FP = "sha256:" + "a" * 64


def _write_raw(
    vault: Path,
    rel: str,
    *,
    doc_id: str,
    body: str,
    title: str = "星桥网络",
    visibility: Visibility = Visibility.PUBLIC,
    source_type: SourceType = SourceType.FIREFLY,
) -> Path:
    fm = VaultFrontmatter(
        id=doc_id,
        title=title,
        source_type=source_type,
        source_path=f"posts/{doc_id}.md",
        source_hash=compute_source_hash(body),
        visibility=visibility,
        updated_at="2026-12-01",
        layer=VaultLayer.RAW,
    )
    path = vault / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_vault_markdown(fm, body), encoding="utf-8", newline="\n")
    return path


def _fact(
    raw_doc_id: str,
    *,
    obj: str = "9000",
    valid_from: str | None = "2026-04-01",
    valid_to: str | None = None,
    quote: str = QUOTE,
    status: FactStatus = FactStatus.CURRENT,
    supersedes_id: str | None = None,
    anchor: str = "L2-L2",
) -> FactRecord:
    item = ExtractedFact(
        topic=TOPIC,
        subject=SUBJECT,
        predicate=PREDICATE,
        object=obj,
        statement=f"{SUBJECT}的{PREDICATE}为{obj}。",
        valid_from=valid_from,
        valid_to=valid_to,
        evidence_quote=quote,
        confidence=0.9,
    )
    return FactRecord(
        fact_id=make_fact_id(raw_doc_id, item),
        topic=item.topic,
        subject=item.subject,
        predicate=item.predicate,
        object=item.object,
        statement=item.statement,
        visibility=Visibility.PUBLIC,
        source_doc_id=raw_doc_id,
        evidence_quote=quote,
        evidence_anchor=anchor,
        valid_from=valid_from,
        valid_to=valid_to,
        status=status,
        supersedes_id=supersedes_id,
        confidence=item.confidence,
        extracted_by="mock",
        created_at=TIMESTAMP,
        updated_at=TIMESTAMP,
    )


def _review(
    proposed: FactRecord,
    existing: FactRecord,
    *,
    status: ReviewStatus = ReviewStatus.PENDING,
    note: str = "",
    resolved_at: str | None = None,
) -> ReviewItem:
    return ReviewItem(
        review_id=make_review_id(proposed.fact_id, existing.fact_id),
        visibility=proposed.visibility,
        topic=proposed.topic,
        conflict_type=ConflictType.SUPERSEDES_CANDIDATE,
        existing_fact_id=existing.fact_id,
        proposed_fact_id=proposed.fact_id,
        reason="explicit_change",
        evidence_summary="",
        status=status,
        resolution_note=note,
        created_at=TIMESTAMP,
        resolved_at=resolved_at,
    )


def _snapshot(
    vault: Path,
    rel: str,
    *,
    facts: list[FactRecord],
    reviews: list[ReviewItem] | None = None,
    links: tuple[str, ...] = (),
    summary: str = "星桥生产环境端口变更。",
    entities: tuple[str, ...] = ("星桥",),
    fingerprint: str = FP,
    identities: dict[str, tuple] | None = None,
):
    raw = db.load_vault_document(vault / rel, vault_root=vault)
    return build_snapshot(
        raw,
        summary=summary,
        entities=entities,
        links=links,
        facts=facts,
        reviews=reviews or [],
        fingerprint=fingerprint,
        identities=identities,
    )


@pytest.fixture()
def vault(tmp_path: Path) -> Path:
    root = tmp_path / "vault"
    _write_raw(root, REL_A, doc_id="ff_alpha", body=BODY_A)
    _write_raw(root, REL_B, doc_id="ff_beta", body=BODY_B, title="星桥网络旧版")
    return root


@pytest.fixture()
def conn(tmp_path: Path):
    connection = init_db(tmp_path / "brain.db")
    try:
        yield connection
    finally:
        connection.close()


# ---------------------------------------------------------------------------
# 路径与标识
# ---------------------------------------------------------------------------


def test_ids_and_paths_are_stable_and_windows_safe() -> None:
    first = wiki_doc_id("ff_alpha", "public")
    second = wiki_doc_id("ff_alpha", Visibility.PUBLIC)
    assert first == second == "wiki_public_ff_alpha"
    assert wiki_rel_path("ff_alpha", "public") == "public/wiki/wiki_public_ff_alpha.md"
    assert wiki_rel_path("plan_2026", "private").startswith("private/wiki/wiki_private_")
    for ch in '<>:"/\\|?*':
        assert ch not in first

    long_id = "ff_" + "x" * 200
    assert len(wiki_doc_id(long_id, "public").split("/")[-1]) <= 120


def test_scope_all_is_rejected() -> None:
    with pytest.raises(SnapshotValidationError):
        wiki_rel_path("ff_alpha", "all")


def test_fingerprint_is_stable_and_input_sensitive() -> None:
    base = dict(title="标题", body="正文", model="m", system_prompt="sys", parameters={"t": 0.1})
    first = compute_fingerprint(**base)
    assert first == compute_fingerprint(**base)
    assert compute_fingerprint(**{**base, "body": "正文改"}) != first
    assert compute_fingerprint(**{**base, "model": "m2"}) != first
    assert compute_fingerprint(**{**base, "parameters": {"t": 0.2}}) != first


# ---------------------------------------------------------------------------
# 写入
# ---------------------------------------------------------------------------


def test_write_snapshot_round_trip(vault: Path) -> None:
    fact = _fact("ff_alpha")
    snapshot = _snapshot(vault, REL_A, facts=[fact], links=("ff_beta",))
    path = write_snapshot(snapshot, vault_root=vault)

    assert path == vault / "public/wiki/wiki_public_ff_alpha.md"
    data = path.read_bytes()
    doc = parse_vault_markdown(data.decode("utf-8"), vault_path=doc_rel(path), file_bytes=data)
    fm = doc.frontmatter
    assert fm.id == "wiki_public_ff_alpha"
    assert fm.source_type == SourceType.WIKI
    assert fm.layer == VaultLayer.WIKI
    assert fm.visibility == Visibility.PUBLIC
    assert fm.status.value == "active"
    assert fm.source_hash == compute_source_hash(doc.body)
    assert doc.file_hash == compute_bytes_hash(data)
    assert fm.extra["m3"]["version"] == 1
    assert fm.extra["m3"]["raw_doc_id"] == "ff_alpha"
    assert fm.extra["m3"]["fingerprint"] == FP
    assert fm.extra["m3"]["facts"][0]["identity"][0] == "ff_alpha"
    assert len(fm.extra["m3"]["facts"][0]["identity"]) == 9
    assert fm.entities == ["星桥"]
    assert "[[ff_beta]]" in doc.body
    assert "`ff_alpha`" in doc.body

    loaded = load_snapshot(vault_root=vault, wiki_path=path, scope="public")
    assert loaded.facts[0].fact == fact
    assert loaded == snapshot or (
        loaded.facts == snapshot.facts and loaded.reviews == snapshot.reviews
    )

    before = data
    write_snapshot(snapshot, vault_root=vault)
    assert path.read_bytes() == before


def doc_rel(path: Path) -> str:
    return path.as_posix().split("/vault/", 1)[1]


def test_pending_review_marks_page_needs_review(vault: Path) -> None:
    old = _fact("ff_beta", obj="8080", valid_from="2026-01-01", quote=BODY_B)
    new = _fact("ff_alpha")
    item = _review(new, old)
    snapshot = _snapshot(vault, REL_A, facts=[new], reviews=[item])

    path = write_snapshot(snapshot, vault_root=vault)
    doc = db.load_vault_document(path, vault_root=vault)
    assert doc.frontmatter.status.value == "needs_review"
    assert "### 待审候选" in doc.body
    assert item.review_id in doc.body
    assert "待审" in doc.body


def test_non_m3_page_is_never_overwritten(vault: Path) -> None:
    target = vault / wiki_rel_path("ff_alpha", "public")
    target.parent.mkdir(parents=True, exist_ok=True)
    manual = VaultFrontmatter(
        id="manual_other",
        title="手工页",
        source_type=SourceType.MANUAL,
        source_path="manual/other.md",
        source_hash=compute_source_hash("手工正文"),
        visibility=Visibility.PUBLIC,
        updated_at="2026-12-01",
        layer=VaultLayer.WIKI,
    )
    original = render_vault_markdown(manual, "手工正文")
    target.write_text(original, encoding="utf-8", newline="\n")

    with pytest.raises(WikiConflictError):
        write_snapshot(_snapshot(vault, REL_A, facts=[]), vault_root=vault)
    assert target.read_text(encoding="utf-8") == original


def test_other_extra_fields_are_preserved(vault: Path) -> None:
    path = write_snapshot(_snapshot(vault, REL_A, facts=[]), vault_root=vault)
    doc = db.load_vault_document(path, vault_root=vault)
    extra = dict(doc.frontmatter.extra)
    extra["custom"] = {"owner": "本人"}
    patched = doc.frontmatter.model_copy(update={"extra": extra})
    path.write_text(render_vault_markdown(patched, doc.body), encoding="utf-8", newline="\n")

    write_snapshot(_snapshot(vault, REL_A, facts=[_fact("ff_alpha")]), vault_root=vault)
    updated = db.load_vault_document(path, vault_root=vault)
    assert updated.frontmatter.extra["custom"] == {"owner": "本人"}
    assert updated.frontmatter.extra["m3"]["version"] == 1


def test_manual_edit_updates_snapshot_but_keeps_fact_id(vault: Path) -> None:
    original = _fact("ff_alpha")
    snapshot = _snapshot(vault, REL_A, facts=[original])
    write_snapshot(snapshot, vault_root=vault)

    edited_fact = original.model_copy(update={"valid_to": "2026-06-01"})
    edited = wiki_store.WikiSnapshot(
        raw_doc_id=snapshot.raw_doc_id,
        wiki_doc_id=snapshot.wiki_doc_id,
        visibility=snapshot.visibility,
        vault_path=snapshot.vault_path,
        title=snapshot.title,
        fingerprint=snapshot.fingerprint,
        body=snapshot.body,
        summary=snapshot.summary,
        entities=snapshot.entities,
        facts=(FactSnapshot(snapshot.facts[0].identity, edited_fact),),
        reviews=(),
    )
    path = write_snapshot(edited, vault_root=vault)
    loaded = load_snapshot(vault_root=vault, wiki_path=path, scope="public")

    assert loaded.facts[0].fact.fact_id == original.fact_id
    assert loaded.facts[0].fact.valid_to == "2026-06-01"
    assert loaded.facts[0].identity[7] is None


def test_snapshot_with_bad_review_reference_is_rejected(vault: Path) -> None:
    new = _fact("ff_alpha")
    other = _fact("ff_beta", obj="7000", quote=BODY_B, valid_from=None)
    stray = _review(new, other).model_copy(update={"proposed_fact_id": "fact_" + "0" * 64})
    snapshot = _snapshot(vault, REL_A, facts=[new], reviews=[stray])
    with pytest.raises(SnapshotValidationError):
        write_snapshot(snapshot, vault_root=vault)


def test_unknown_version_is_rejected(vault: Path) -> None:
    path = write_snapshot(_snapshot(vault, REL_A, facts=[]), vault_root=vault)
    doc = db.load_vault_document(path, vault_root=vault)
    extra = dict(doc.frontmatter.extra)
    m3 = dict(extra["m3"])
    m3["version"] = 99
    extra["m3"] = m3
    patched = doc.frontmatter.model_copy(update={"extra": extra})
    path.write_text(render_vault_markdown(patched, doc.body), encoding="utf-8", newline="\n")

    with pytest.raises(SnapshotValidationError):
        load_snapshot(vault_root=vault, wiki_path=path, scope="public")


def test_write_snapshots_rolls_back_replaced_pages(
    vault: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first = _snapshot(vault, REL_A, facts=[_fact("ff_alpha")], summary="第一版")
    path_a = write_snapshot(first, vault_root=vault)
    original_bytes = path_a.read_bytes()
    updated_a = _snapshot(vault, REL_A, facts=[_fact("ff_alpha")], summary="第二版")
    new_b = _snapshot(vault, REL_B, facts=[_fact("ff_beta", quote=BODY_B, valid_from=None)])

    real_write = wiki_store._atomic_write_bytes
    calls: list[Path] = []

    def flaky(path: Path, data: bytes) -> bytes | None:
        calls.append(path)
        if len(calls) == 2:
            raise OSError("disk full")
        return real_write(path, data)

    monkeypatch.setattr(wiki_store, "_atomic_write_bytes", flaky)
    with pytest.raises(WikiWriteError, match="已还原"):
        write_snapshots([updated_a, new_b], vault_root=vault)

    assert path_a.read_bytes() == original_bytes
    assert not (vault / wiki_rel_path("ff_beta", "public")).exists()


# ---------------------------------------------------------------------------
# 恢复
# ---------------------------------------------------------------------------


def _prepare_db(tmp_path: Path, vault: Path, name: str = "brain.db"):
    connection = init_db(tmp_path / name)
    db.index_vault(connection, vault)
    return connection


def _db_facts(conn) -> dict[str, FactRecord]:
    return {
        row["fact_id"]: fact_from_row(row)
        for row in conn.execute("SELECT * FROM facts ORDER BY fact_id")
    }


def _db_reviews(conn) -> dict[str, ReviewItem]:
    return {
        row["review_id"]: ReviewItem.model_validate(dict(row))
        for row in conn.execute("SELECT * FROM review_queue ORDER BY review_id")
    }


def test_cross_page_restore_into_new_database(
    tmp_path: Path, vault: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    old = _fact("ff_beta", obj="8080", valid_from="2026-01-01", quote=BODY_B)
    new = _fact("ff_alpha")
    item = _review(new, old, status=ReviewStatus.ACCEPTED_SUPERSEDE, note="本人核实", resolved_at=TIMESTAMP)
    old_closed = old.model_copy(
        update={
            "status": FactStatus.SUPERSEDED,
            "valid_to": "2026-04-01",
        }
    )
    new_current = new.model_copy(update={"status": FactStatus.CURRENT})
    old_identity = tuple(identity_payload("ff_beta", old))

    # 反序写入：先新事实所属页，再旧事实所属页。
    write_snapshots(
        [
            _snapshot(vault, REL_A, facts=[new_current], reviews=[item]),
            _snapshot(
                vault,
                REL_B,
                facts=[old_closed],
                reviews=[],
                identities={old.fact_id: old_identity},
            ),
        ],
        vault_root=vault,
    )
    snapshots = load_scope_snapshots(vault_root=vault, scope="public")
    assert [snap.raw_doc_id for snap in snapshots] == ["ff_alpha", "ff_beta"]

    monkeypatch.setattr(
        "second_brain.llm.client.LLMClient.extract",
        lambda *args, **kwargs: pytest.fail("恢复阶段不得调用 LLM"),
    )
    conn = _prepare_db(tmp_path, vault, "restored.db")
    try:
        report = restore_scope(conn, vault_root=vault, scope="public")

        assert (report.scope, report.snapshots, report.facts, report.reviews) == (
            "public",
            2,
            2,
            1,
        )
        assert report.unexplained_facts == ()
        facts = _db_facts(conn)
        assert facts[new.fact_id] == new_current
        assert facts[old.fact_id] == old_closed
        reviews = _db_reviews(conn)
        assert reviews[item.review_id].status == ReviewStatus.ACCEPTED_SUPERSEDE
        assert reviews[item.review_id].resolution_note == "本人核实"

        before = (
            conn.execute("SELECT count(*) FROM facts").fetchone()[0],
            conn.execute("SELECT count(*) FROM review_queue").fetchone()[0],
        )
        restore_scope(conn, vault_root=vault, scope="public")
        after = (
            conn.execute("SELECT count(*) FROM facts").fetchone()[0],
            conn.execute("SELECT count(*) FROM review_queue").fetchone()[0],
        )
        assert after == before
        assert _db_facts(conn) == facts
    finally:
        conn.close()


def test_restore_requires_raw_and_wiki_pages(tmp_path: Path, vault: Path) -> None:
    write_snapshot(_snapshot(vault, REL_A, facts=[_fact("ff_alpha")]), vault_root=vault)
    conn = init_db(tmp_path / "empty.db")
    try:
        with pytest.raises(RestoreError):
            restore_scope(conn, vault_root=vault, scope="public")
        assert conn.execute("SELECT count(*) FROM facts").fetchone()[0] == 0
    finally:
        conn.close()


def test_restore_rejects_missing_predecessor(tmp_path: Path, vault: Path) -> None:
    fact = _fact("ff_alpha").model_copy(
        update={"status": FactStatus.CURRENT, "supersedes_id": "fact_" + "f" * 64}
    )
    write_snapshot(_snapshot(vault, REL_A, facts=[fact]), vault_root=vault)
    conn = _prepare_db(tmp_path, vault)
    try:
        with pytest.raises(RestoreError, match="前驱"):
            restore_scope(conn, vault_root=vault, scope="public")
        assert conn.execute("SELECT count(*) FROM facts").fetchone()[0] == 0
    finally:
        conn.close()


def test_restore_rejects_cycle(tmp_path: Path, vault: Path) -> None:
    base_new = _fact("ff_alpha")
    base_old = _fact("ff_beta", obj="8080", valid_from="2026-01-01", quote=BODY_B)
    new = base_new.model_copy(update={"supersedes_id": base_old.fact_id})
    old = base_old.model_copy(
        update={"status": FactStatus.SUPERSEDED, "supersedes_id": base_new.fact_id}
    )
    write_snapshots(
        [
            _snapshot(vault, REL_A, facts=[new]),
            _snapshot(vault, REL_B, facts=[old]),
        ],
        vault_root=vault,
    )
    conn = _prepare_db(tmp_path, vault)
    try:
        with pytest.raises(RestoreError, match="成环"):
            restore_scope(conn, vault_root=vault, scope="public")
        assert conn.execute("SELECT count(*) FROM facts").fetchone()[0] == 0
    finally:
        conn.close()


def test_database_failure_rolls_back_all_facts(tmp_path: Path, vault: Path) -> None:
    old = _fact("ff_beta", obj="8080", valid_from="2026-01-01", quote=BODY_B)
    new = _fact("ff_alpha")
    write_snapshots(
        [
            _snapshot(vault, REL_A, facts=[new], reviews=[_review(new, old)]),
            _snapshot(vault, REL_B, facts=[old]),
        ],
        vault_root=vault,
    )
    conn = _prepare_db(tmp_path, vault)
    try:
        conn.execute(
            "CREATE TRIGGER block_review BEFORE INSERT ON review_queue "
            "BEGIN SELECT RAISE(ABORT, 'injected failure'); END"
        )
        conn.commit()
        with pytest.raises(sqlite3.IntegrityError):
            restore_scope(conn, vault_root=vault, scope="public")
        assert conn.execute("SELECT count(*) FROM facts").fetchone()[0] == 0
        assert conn.execute("SELECT count(*) FROM review_queue").fetchone()[0] == 0
    finally:
        conn.close()


def test_unexplained_records_are_reported_not_deleted(tmp_path: Path, vault: Path) -> None:
    fact = _fact("ff_alpha")
    write_snapshot(_snapshot(vault, REL_A, facts=[fact]), vault_root=vault)
    conn = _prepare_db(tmp_path, vault)
    try:
        restore_scope(conn, vault_root=vault, scope="public")
        extra = _fact("ff_beta", obj="7000", valid_from=None, quote=BODY_B)
        row = fact_from_row(
            {
                "fact_id": extra.fact_id,
                "topic": extra.topic,
                "subject": extra.subject,
                "predicate": extra.predicate,
                "object": extra.object,
                "statement": extra.statement,
                "visibility": extra.visibility.value,
                "source_doc_id": extra.source_doc_id,
                "evidence_quote": extra.evidence_quote,
                "evidence_anchor": "",
                "valid_from": None,
                "valid_to": None,
                "status": "current",
                "supersedes_id": None,
                "confidence": 0.9,
                "extracted_by": "mock",
                "created_at": TIMESTAMP,
                "updated_at": TIMESTAMP,
            }
        )
        from second_brain.core.wiki_store import _fact_row

        conn.execute(wiki_store._FACT_UPSERT, _fact_row(row, supersedes_id=None))
        conn.commit()

        report = restore_scope(conn, vault_root=vault, scope="public")
        assert report.unexplained_facts == (extra.fact_id,)
        assert conn.execute(
            "SELECT count(*) FROM facts WHERE fact_id = ?", (extra.fact_id,)
        ).fetchone()[0] == 1
    finally:
        conn.close()


def test_snapshot_for_raw_helper(vault: Path) -> None:
    assert load_snapshot_for_raw("ff_alpha", vault_root=vault, scope="public") is None
    write_snapshot(_snapshot(vault, REL_A, facts=[]), vault_root=vault)
    loaded = load_snapshot_for_raw("ff_alpha", vault_root=vault, scope="public")
    assert loaded is not None and loaded.raw_doc_id == "ff_alpha"


def test_snapshot_for_raw_accepts_relative_vault_root(vault: Path, monkeypatch) -> None:
    write_snapshot(_snapshot(vault, REL_A, facts=[]), vault_root=vault)
    monkeypatch.chdir(vault.parent)
    loaded = load_snapshot_for_raw("ff_alpha", vault_root=Path(vault.name), scope="public")
    assert loaded is not None and loaded.raw_doc_id == "ff_alpha"


def test_private_scope_isolation(vault: Path) -> None:
    private_rel = "private/raw/plan/plan_demo.md"
    _write_raw(
        vault,
        private_rel,
        doc_id="plan_demo",
        body="私有正文。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
        title="私有计划",
    )
    private_fact = _fact("plan_demo", quote="私有正文。", valid_from=None).model_copy(
        update={"visibility": Visibility.PRIVATE, "source_doc_id": "plan_demo"}
    )
    snapshot = _snapshot(vault, private_rel, facts=[private_fact])
    path = write_snapshot(snapshot, vault_root=vault)
    assert path.as_posix().endswith("private/wiki/wiki_private_plan_demo.md")

    assert load_scope_snapshots(vault_root=vault, scope="public") == []
    private_snapshots = load_scope_snapshots(vault_root=vault, scope="private")
    assert [item.raw_doc_id for item in private_snapshots] == ["plan_demo"]
