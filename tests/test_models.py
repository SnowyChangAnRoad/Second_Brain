import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
import sqlite_vec

from second_brain.models import (
    SourceAnchor,
    SourceDocument,
    VaultFrontmatter,
    compute_source_hash,
    parse_vault_markdown,
)


@pytest.fixture
def document():
    body = "\n    print(1)\r\n正文  \r\n"
    return SourceDocument(
        id="plan_sample",
        title="样例",
        content=body,
        source_type="plan",
        source_path="folder/sample.md",
        visibility="private",
        updated_at="2026-12-27",
        source_hash=compute_source_hash(body),
        supersedes=["old_a", "old_b"],
    )


def test_body_roundtrip(document):
    text = document.to_vault_markdown().replace("\n", "\r\n")
    page = parse_vault_markdown(text, vault_path="private/raw/plan/sample.md")
    assert page.body == "\n    print(1)\n正文"
    assert compute_source_hash(page.body) == page.frontmatter.source_hash
    assert compute_source_hash("    code") != compute_source_hash("code")
    assert page.frontmatter.supersedes == ["old_a", "old_b"]


@pytest.mark.parametrize(
    "path",
    [
        "public/raw/plan/a.md",
        "private/raw/firefly/a.md",
        "private/wiki/plan/a.md",
        "private/raw/plan/../a.md",
    ],
)
def test_directory_mismatch(document, path):
    with pytest.raises(ValueError):
        parse_vault_markdown(document.to_vault_markdown(), vault_path=path)


@pytest.mark.parametrize(
    "source,visibility", [("firefly", "private"), ("plan", "public"), ("trilium", "public")]
)
def test_visibility(document, source, visibility):
    for obj in (document, document.to_frontmatter()):
        with pytest.raises(ValueError, match="visibility"):
            type(obj).model_validate(
                dict(obj.model_dump(), source_type=source, visibility=visibility)
            )


@pytest.mark.parametrize("path", ["C:/sample.md", "/sample.md", "../sample.md", r"..\sample.md"])
def test_relative_source(document, path):
    with pytest.raises(ValueError):
        VaultFrontmatter.model_validate(
            dict(document.to_frontmatter().model_dump(), source_path=path)
        )


def test_note_anchor():
    SourceAnchor(source_type="trilium", source_path="trilium://note1")


def test_schema_in_memory():
    ddl = (Path(__file__).parents[1] / "docs/contracts/schema.sql").read_text(encoding="utf-8")
    with closing(sqlite3.connect(":memory:")) as db:
        db.enable_load_extension(True)
        sqlite_vec.load(db)
        db.enable_load_extension(False)
        db.executescript(ddl)
        db.executescript(ddl)
        names = {row[0] for row in db.execute("SELECT name FROM sqlite_master")}
        assert {"pages_fts", "chunks_fts", "vec_chunks", "links"} <= names
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []
