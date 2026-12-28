"""M2.3 本地 embedding 与 sqlite-vec 离线单测（临时目录 + 脱敏合成文档 + 确定性 fake）。"""

from __future__ import annotations

import math
import struct
from pathlib import Path

import pytest

from second_brain.index.db import init_db, load_vault_documents
from second_brain.index.embedder import (
    DEFAULT_DIMENSION,
    EmbeddingError,
    FakeEmbedder,
    SentenceTransformerEmbedder,
    create_embedder,
    ensure_model_meta,
    search_chunks_by_vector,
    sync_document,
    sync_document_vectors,
    sync_vault,
    validate_vectors,
)
from second_brain.models import (
    Scope,
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    render_vault_markdown,
)

PUBLIC_REL = "public/raw/firefly/ff_vec.md"
PRIVATE_REL = "private/raw/plan/plan_vec.md"
BODY = "# 一级标题\n\n第一段正文。\n\n## 二级标题\n\n第二段正文。"
TWO_CHUNK_BODY = "# 甲\n\n甲段内容。\n\n# 乙\n\n乙段内容。"


def _write_doc(
    vault: Path,
    rel: str,
    *,
    doc_id: str,
    body: str = BODY,
    visibility: Visibility = Visibility.PUBLIC,
    source_type: SourceType = SourceType.FIREFLY,
    title: str = "合成文档",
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


def _doc(vault: Path, rel: str):
    return next(d for d in load_vault_documents(vault) if d.vault_path == rel)


def _stored_vector(conn, chunk_id: str) -> list[float]:
    row = conn.execute(
        "SELECT vec_rowid FROM chunk_vec_map WHERE chunk_id = ?", (chunk_id,)
    ).fetchone()
    assert row is not None
    blob = conn.execute(
        "SELECT embedding FROM vec_chunks WHERE rowid = ?", (row["vec_rowid"],)
    ).fetchone()["embedding"]
    return list(struct.unpack(f"<{DEFAULT_DIMENSION}f", blob))


def _map_rows(conn) -> list[dict]:
    return [
        dict(row)
        for row in conn.execute(
            "SELECT vec_rowid, chunk_id, doc_id, visibility, model_name "
            "FROM chunk_vec_map ORDER BY chunk_id"
        ).fetchall()
    ]


@pytest.fixture()
def conn(tmp_path: Path):
    connection = init_db(tmp_path / "brain.db")
    try:
        yield connection
    finally:
        connection.close()


# ---------------------------------------------------------------------------
# embedder 本身
# ---------------------------------------------------------------------------


def test_fake_embedder_is_deterministic_and_finite() -> None:
    embedder = FakeEmbedder()
    first = embedder.embed_texts(["混合中英文 hybrid 2026", "另一段文本"])
    second = embedder.embed_texts(["混合中英文 hybrid 2026", "另一段文本"])

    assert first == second
    assert [len(v) for v in first] == [DEFAULT_DIMENSION, DEFAULT_DIMENSION]
    assert first[0] != first[1]
    assert all(math.isfinite(x) for v in first for x in v)
    assert embedder.model_name == "fake/BAAI/bge-small-zh-v1.5"
    assert embedder.dimension == DEFAULT_DIMENSION


@pytest.mark.parametrize("fake_first", [True, False])
def test_same_name_switch_rejected_before_reuse_or_query(
    tmp_path: Path, conn, monkeypatch, fake_first: bool
) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    doc = _doc(vault, PUBLIC_REL)
    real = create_embedder()
    fake = FakeEmbedder(real.model_name)
    monkeypatch.setattr(real, "embed_texts", lambda texts: [[0.1] * 512 for _ in texts])
    first, other = (fake, real) if fake_first else (real, fake)
    sync_document(conn, doc, first)
    before = _map_rows(conn)
    with pytest.raises(EmbeddingError, match="拒绝混用"):
        sync_document(conn, doc, other)
    with pytest.raises(EmbeddingError, match="拒绝混用"):
        search_chunks_by_vector(conn, other, "查询")
    assert _map_rows(conn) == before
    assert sync_document_vectors(conn, "ff_vec", first)["skipped"] == 2


def test_ambiguous_legacy_vectors_are_not_relabelled(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    sync_document(conn, _doc(vault, PUBLIC_REL), FakeEmbedder())
    real = create_embedder()
    with conn:
        conn.execute("DELETE FROM meta WHERE key = 'embedding_kind'")
        conn.execute("UPDATE meta SET value = ? WHERE key = 'embedding_model'", (real.model_name,))
        conn.execute("UPDATE chunk_vec_map SET model_name = ?", (real.model_name,))
    before = conn.total_changes
    for model in (real, FakeEmbedder()):
        with pytest.raises(EmbeddingError, match="身份不明确"):
            sync_document_vectors(conn, "ff_vec", model)
        with pytest.raises(EmbeddingError, match="身份不明确"):
            search_chunks_by_vector(conn, model, "查询")
    assert conn.total_changes == before


def test_public_knn_excludes_closer_private_and_other_model(tmp_path: Path, conn) -> None:
    class ControlledEmbedder(FakeEmbedder):
        def embed_texts(self, texts):
            return [[1.0 if "远处" in text else 0.0] * self.dimension for text in texts]

    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec", body="# 甲\n\n远处\n\n# 乙\n\n近处")
    _write_doc(
        vault, PRIVATE_REL, doc_id="plan_vec", visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN, body="\n\n".join(f"# 标题{i}\n\n近处" for i in range(64)),
    )
    model = ControlledEmbedder()
    for doc in load_vault_documents(vault):
        sync_document(conn, doc, model)
    assert len(_map_rows(conn)) == 66
    conn.execute("UPDATE chunk_vec_map SET model_name = 'other' WHERE chunk_id = 'ff_vec#c0001'")
    hits = search_chunks_by_vector(conn, model, "近处", limit=1, oversample=1)
    assert [hit["chunk_id"] for hit in hits] == ["ff_vec#c0000"]


def test_missing_root_does_not_prune(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    model = FakeEmbedder()
    sync_document(conn, _doc(vault, PUBLIC_REL), model)
    before = _map_rows(conn)
    with pytest.raises(FileNotFoundError):
        sync_vault(conn, tmp_path / "missing", model)
    assert _map_rows(conn) == before


def test_create_embedder_separates_real_and_fake() -> None:
    real = create_embedder()
    assert isinstance(real, SentenceTransformerEmbedder)
    assert not isinstance(real, FakeEmbedder)
    assert real.model_name == "BAAI/bge-small-zh-v1.5"
    assert real.dimension == 512
    assert real.device in {"cpu", "cuda"}

    fake = create_embedder(fake=True)
    assert isinstance(fake, FakeEmbedder)
    assert fake.dimension == 512

    m3 = create_embedder("BAAI/bge-m3", fake=True)
    assert m3.dimension == 1024


def test_validate_vectors_rejects_wrong_dimension_and_non_finite() -> None:
    embedder = FakeEmbedder(dimension=8)
    with pytest.raises(EmbeddingError, match="维度"):
        validate_vectors(embedder, [[0.1] * 4])
    with pytest.raises(EmbeddingError, match="非有限"):
        validate_vectors(embedder, [[0.1] * 7 + [math.inf]])
    with pytest.raises(EmbeddingError, match="数量"):
        validate_vectors(embedder, [[0.1] * 8], expected_count=2)


def test_vec_table_dimension_mismatch_is_rejected(tmp_path: Path) -> None:
    connection = init_db(tmp_path / "dim.db", dimension=256)
    try:
        with pytest.raises(EmbeddingError, match="vec_chunks 维度"):
            ensure_model_meta(connection, FakeEmbedder())
    finally:
        connection.close()


# ---------------------------------------------------------------------------
# 首次写入、skip、复用与替换
# ---------------------------------------------------------------------------


def test_first_sync_writes_map_and_vectors(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    embedder = FakeEmbedder()

    counts = sync_document(conn, _doc(vault, PUBLIC_REL), embedder)

    assert counts["insert"] == 1
    assert counts["embedded"] == 2
    assert counts["skipped"] == 0
    rows = _map_rows(conn)
    assert [r["chunk_id"] for r in rows] == ["ff_vec#c0000", "ff_vec#c0001"]
    assert all(r["doc_id"] == "ff_vec" for r in rows)
    assert all(r["visibility"] == "public" for r in rows)
    assert all(r["model_name"] == embedder.model_name for r in rows)
    assert conn.execute("SELECT count(*) FROM vec_chunks").fetchone()[0] == 2
    assert all(
        row["embedded_at"] is not None
        for row in conn.execute("SELECT embedded_at FROM chunks").fetchall()
    )
    chunk = conn.execute(
        "SELECT content FROM chunks WHERE chunk_id = ?", ("ff_vec#c0000",)
    ).fetchone()
    expected = embedder.embed_texts([chunk["content"]])[0]
    assert _stored_vector(conn, "ff_vec#c0000") == pytest.approx(expected, abs=1e-6)
    meta = dict(conn.execute("SELECT key, value FROM meta").fetchall())
    assert meta["embedding_model"] == embedder.model_name
    assert meta["embedding_dim"] == str(embedder.dimension)


def test_second_sync_skips_all_vectors(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    embedder = FakeEmbedder()
    sync_document(conn, _doc(vault, PUBLIC_REL), embedder)
    before = _map_rows(conn)

    counts = sync_document(conn, _doc(vault, PUBLIC_REL), embedder)

    assert counts["skip"] == 1
    assert counts["embedded"] == 0
    assert counts["reused"] == 0
    assert counts["skipped"] == 2
    assert _map_rows(conn) == before
    assert conn.execute("SELECT count(*) FROM vec_chunks").fetchone()[0] == 2


def test_metadata_only_change_does_not_reembed(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec", title="旧标题")
    embedder = FakeEmbedder()
    sync_document(conn, _doc(vault, PUBLIC_REL), embedder)
    before = _map_rows(conn)

    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec", title="新标题")
    counts = sync_document(conn, _doc(vault, PUBLIC_REL), embedder)

    assert counts["update"] == 1
    assert counts["embedded"] == 0
    assert counts["skipped"] == 2
    assert counts["reused"] == 0
    assert _map_rows(conn) == before
    assert conn.execute("SELECT count(*) FROM vec_chunks").fetchone()[0] == 2
    assert conn.execute("SELECT title FROM pages WHERE doc_id = 'ff_vec'").fetchone()[0] == "新标题"


def test_content_change_replaces_only_affected_vector(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    embedder = FakeEmbedder()
    sync_document(conn, _doc(vault, PUBLIC_REL), embedder)
    old_vector = _stored_vector(conn, "ff_vec#c0000")

    new_body = "# 一级标题\n\n第一段正文。\n\n## 二级标题\n\n改写的第二段。"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec", body=new_body)
    counts = sync_document(conn, _doc(vault, PUBLIC_REL), embedder)

    assert counts["embedded"] == 1
    assert counts["reused"] == 1
    assert counts["removed"] == 1
    assert conn.execute("SELECT count(*) FROM vec_chunks").fetchone()[0] == 2
    assert conn.execute("SELECT count(*) FROM chunk_vec_map").fetchone()[0] == 2
    assert _stored_vector(conn, "ff_vec#c0000") == pytest.approx(old_vector, abs=1e-6)
    new_content = conn.execute(
        "SELECT content FROM chunks WHERE chunk_id = ?", ("ff_vec#c0001",)
    ).fetchone()["content"]
    expected = embedder.embed_texts([new_content])[0]
    assert _stored_vector(conn, "ff_vec#c0001") == pytest.approx(expected, abs=1e-6)


def test_deleted_chunk_leaves_no_orphan_mapping_or_vector(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec", body=TWO_CHUNK_BODY)
    embedder = FakeEmbedder()
    sync_document(conn, _doc(vault, PUBLIC_REL), embedder)
    assert conn.execute("SELECT count(*) FROM vec_chunks").fetchone()[0] == 2

    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec", body="# 甲\n\n甲段内容。")
    sync_document(conn, _doc(vault, PUBLIC_REL), embedder)

    assert conn.execute("SELECT count(*) FROM chunks").fetchone()[0] == 1
    assert [r["chunk_id"] for r in _map_rows(conn)] == ["ff_vec#c0000"]
    assert conn.execute("SELECT count(*) FROM vec_chunks").fetchone()[0] == 1


def test_batch_encoding_keeps_input_order(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    body = "# 一\n\n甲。\n\n# 二\n\n乙。\n\n# 三\n\n丙。"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec", body=body)

    class RecordingEmbedder(FakeEmbedder):
        def __init__(self) -> None:
            super().__init__()
            self.batch_sizes: list[int] = []

        def embed_texts(self, texts):
            self.batch_sizes.append(len(texts))
            return super().embed_texts(texts)

    embedder = RecordingEmbedder()
    sync_document(conn, _doc(vault, PUBLIC_REL), embedder, batch_size=2)

    assert embedder.batch_sizes == [2, 1]
    chunk_ids = [r["chunk_id"] for r in _map_rows(conn)]
    assert chunk_ids == ["ff_vec#c0000", "ff_vec#c0001", "ff_vec#c0002"]
    for chunk_id in chunk_ids:
        content = conn.execute(
            "SELECT content FROM chunks WHERE chunk_id = ?", (chunk_id,)
        ).fetchone()["content"]
        assert _stored_vector(conn, chunk_id) == pytest.approx(
            embedder.embed_texts([content])[0], abs=1e-6
        )


def test_wrong_vector_length_aborts_without_writing(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")

    class BadEmbedder(FakeEmbedder):
        def embed_texts(self, texts):
            return [[0.1] * 8 for _ in texts]

    with pytest.raises(EmbeddingError, match="维度"):
        sync_document(conn, _doc(vault, PUBLIC_REL), BadEmbedder())

    assert conn.execute("SELECT count(*) FROM chunk_vec_map").fetchone()[0] == 0
    assert conn.execute("SELECT count(*) FROM vec_chunks").fetchone()[0] == 0


# ---------------------------------------------------------------------------
# 模型一致性与 scope 隔离
# ---------------------------------------------------------------------------


def test_model_switch_is_rejected(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    sync_document(conn, _doc(vault, PUBLIC_REL), FakeEmbedder("fake/model-a"))
    before = _map_rows(conn)

    with pytest.raises(EmbeddingError, match="拒绝混用"):
        sync_document(conn, _doc(vault, PUBLIC_REL), FakeEmbedder("fake/model-b"))

    assert _map_rows(conn) == before


def test_vectors_only_sync_requires_existing_chunks(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    embedder = FakeEmbedder()

    assert sync_document_vectors(conn, "ff_vec", embedder)["embedded"] == 0
    sync_document(conn, _doc(vault, PUBLIC_REL), embedder)
    counts = sync_document_vectors(conn, "ff_vec", embedder)
    assert counts["skipped"] == 2
    assert counts["embedded"] == 0


def test_vector_search_scope_isolation(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_vec",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    embedder = FakeEmbedder()
    sync_vault(conn, vault, embedder)

    public_hits = search_chunks_by_vector(conn, embedder, "第一段正文", scope=Scope.PUBLIC)
    assert public_hits
    assert {hit["visibility"] for hit in public_hits} == {"public"}
    assert {hit["doc_id"] for hit in public_hits} == {"ff_vec"}
    assert [hit["rank"] for hit in public_hits] == list(range(1, len(public_hits) + 1))

    private_hits = search_chunks_by_vector(conn, embedder, "第一段正文", scope=Scope.PRIVATE)
    assert private_hits and {hit["doc_id"] for hit in private_hits} == {"plan_vec"}

    all_hits = search_chunks_by_vector(conn, embedder, "第一段正文", scope=Scope.ALL)
    assert {hit["doc_id"] for hit in all_hits} == {"ff_vec", "plan_vec"}
    assert all_hits == sorted(all_hits, key=lambda hit: (hit["distance"], hit["chunk_id"]))


def test_vector_search_edge_cases(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    embedder = FakeEmbedder()
    sync_vault(conn, vault, embedder)

    assert search_chunks_by_vector(conn, embedder, "  ") == []
    assert search_chunks_by_vector(conn, embedder, "第一段正文", limit=0) == []
    assert search_chunks_by_vector(conn, embedder, "第一段正文", limit=1) == search_chunks_by_vector(
        conn, embedder, "第一段正文"
    )[:1]


def test_sync_vault_is_idempotent_and_sweeps_orphans(tmp_path: Path, conn) -> None:
    vault = tmp_path / "vault"
    _write_doc(vault, PUBLIC_REL, doc_id="ff_vec")
    _write_doc(
        vault,
        PRIVATE_REL,
        doc_id="plan_vec",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    embedder = FakeEmbedder()

    first = sync_vault(conn, vault, embedder)
    assert first["insert"] == 2
    assert first["embedded"] == 4
    assert first["orphan_vectors"] == 0

    second = sync_vault(conn, vault, embedder)
    assert second["skip"] == 2
    assert second["embedded"] == 0
    assert second["skipped_vectors"] == 4
    assert second["orphan_vectors"] == 0
    assert conn.execute("SELECT count(*) FROM vec_chunks").fetchone()[0] == 4
    counts = dict(
        conn.execute("SELECT visibility, count(*) FROM chunk_vec_map GROUP BY visibility").fetchall()
    )
    assert counts == {"public": 2, "private": 2}
