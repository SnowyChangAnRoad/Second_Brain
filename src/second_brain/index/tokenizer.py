"""jieba 中文预分词：写入侧与查询侧共用同一分词函数。"""

from __future__ import annotations

import jieba


def _usable_token(token: str) -> bool:
    """仅保留可被 FTS5 安全引用的实词 token。"""
    return '"' not in token and any(ch.isalnum() for ch in token)


def tokenize(text: str) -> str:
    """按 jieba 搜索引擎模式返回空格分隔的预分词文本；空输入返回空串。"""
    if not text:
        return ""
    tokens = (tok.strip() for tok in jieba.cut_for_search(text))
    return " ".join(tok for tok in tokens if _usable_token(tok))


def build_match_query(text: str) -> str:
    """将查询文本转换为 FTS5 MATCH 表达式（token 间 OR，提高中文召回）。"""
    tokens = tokenize(text).split()
    return " OR ".join(f'"{tok}"' for tok in tokens)
