"""M2.1 标题感知分块离线单测（合成正文，无真实笔记）。"""

from __future__ import annotations

import pytest

from second_brain.index.chunker import chunk_markdown, estimate_tokens
from second_brain.models import VaultLayer, Visibility, compute_source_hash

DOC_ID = "ff_chunk_sample"


def _chunk(body: str, *, max_chars: int = 1200):
    return chunk_markdown(
        body,
        doc_id=DOC_ID,
        visibility=Visibility.PUBLIC,
        layer=VaultLayer.RAW,
        max_chars=max_chars,
    )


def test_heading_path_and_chunk_order() -> None:
    body = "# 一级\n\n第一段。\n\n第二段。\n\n## 二级\n\n第三段。"
    chunks = _chunk(body)

    assert [c.chunk_index for c in chunks] == [0, 1]
    assert [c.heading_path for c in chunks] == ["一级", "一级 > 二级"]
    assert chunks[0].content == "第一段。\n\n第二段。"
    assert chunks[1].content == "第三段。"
    assert "# 一级" not in chunks[0].content
    assert all(c.doc_id == DOC_ID for c in chunks)
    assert all(c.visibility is Visibility.PUBLIC for c in chunks)
    assert all(c.layer is VaultLayer.RAW for c in chunks)


def test_char_offsets_are_character_positions() -> None:
    body = "前言段落。\n\n# 中文标题\n\n中文正文偏移检查。"
    for chunk in _chunk(body):
        assert chunk.content == body[chunk.char_start : chunk.char_end]
        # 若误用字节偏移，前缀中文会多占 2 字节，偏移必然大于字符偏移。
        prefix = body[: chunk.char_start]
        if any(not ch.isascii() for ch in prefix):
            assert len(prefix.encode("utf-8")) > chunk.char_start


def test_empty_paragraphs_are_ignored() -> None:
    body = "第一段。\n\n\n\n第二段。\n   \n"
    chunks = _chunk(body)

    assert len(chunks) == 1
    assert chunks[0].content == "第一段。\n\n\n\n第二段。"
    assert all(c.content.strip() for c in chunks)


def test_preamble_before_first_heading_has_empty_heading_path() -> None:
    chunks = _chunk("前言。\n\n# 标题\n\n正文。")
    assert chunks[0].heading_path == ""
    assert chunks[1].heading_path == "标题"


def test_chunk_id_and_hash_are_stable_across_runs() -> None:
    body = "# 标题\n\n稳定分块正文。"
    first = _chunk(body)
    second = _chunk(body)

    assert [c.chunk_id for c in first] == [f"{DOC_ID}#c0000"]
    assert first == second
    assert all(c.content_hash == compute_source_hash(c.content) for c in first)


def test_heading_inside_code_fence_is_not_a_heading() -> None:
    body = "```\n# 不是标题\n```\n\n正文。"
    chunks = _chunk(body)

    assert len(chunks) == 1
    assert chunks[0].heading_path == ""
    assert "# 不是标题" in chunks[0].content


def test_max_chars_splits_aggregation() -> None:
    body = "第一段文字。\n\n第二段文字。"
    chunks = _chunk(body, max_chars=8)

    assert [c.chunk_index for c in chunks] == [0, 1]
    assert [c.content for c in chunks] == ["第一段文字。", "第二段文字。"]


def test_token_estimate_matches_content() -> None:
    chunks = _chunk("# 标题\n\n中文正文 with English words。")
    assert chunks[0].token_estimate == estimate_tokens(chunks[0].content)
    assert chunks[0].token_estimate > 0
    assert estimate_tokens("hello world") == 2


def test_empty_or_blank_body_produces_no_chunks() -> None:
    assert _chunk("") == []
    assert _chunk("\n\n   \n") == []


def test_invalid_max_chars_rejected() -> None:
    with pytest.raises(ValueError):
        _chunk("正文。", max_chars=0)
