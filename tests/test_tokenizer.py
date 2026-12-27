"""M2.2 jieba 预分词与 FTS5 查询构造离线单测。"""

from __future__ import annotations

from second_brain.index.tokenizer import build_match_query, tokenize


def test_chinese_text_is_segmented_into_tokens() -> None:
    segment = tokenize("混合检索结合全文检索")
    tokens = segment.split()

    assert len(tokens) >= 2
    assert " " in segment
    assert "混合" in tokens
    assert "检索" in tokens


def test_english_and_numbers_are_preserved() -> None:
    tokens = tokenize("RAG 系统使用 PyTorch 2.0").split()

    assert "RAG" in tokens
    assert "PyTorch" in tokens
    assert any(token.startswith("2") for token in tokens)


def test_empty_and_whitespace_input_produce_empty_string() -> None:
    assert tokenize("") == ""
    assert tokenize("   \n\t ") == ""


def test_tokenize_is_deterministic() -> None:
    text = "中文与 English 混合 123"
    assert tokenize(text) == tokenize(text)


def test_tokens_never_contain_quotes() -> None:
    tokens = tokenize('引号 "测试" 文本').split()
    assert tokens
    assert all('"' not in token for token in tokens)


def test_build_match_query_uses_or_of_quoted_tokens() -> None:
    query = build_match_query("混合检索")

    assert query.startswith('"')
    assert " OR " in query
    assert build_match_query("混合检索") == (
        " OR ".join(f'"{token}"' for token in tokenize("混合检索").split())
    )


def test_build_match_query_empty_for_blank_or_punctuation() -> None:
    assert build_match_query("") == ""
    assert build_match_query("   ") == ""
    assert build_match_query("，。！？") == ""
