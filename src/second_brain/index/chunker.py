"""Markdown 标题感知分块：保留标题路径、字符偏移与稳定 chunk_id。"""

from __future__ import annotations

import re
from collections.abc import Iterator
from typing import Literal

from second_brain.models import (
    ChunkRecord,
    VaultLayer,
    Visibility,
    compute_source_hash,
)

DEFAULT_MAX_CHARS = 1200

_HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
_WORD_RE = re.compile(r"[A-Za-z0-9_]+")

_HeadingEvent = tuple[Literal["heading"], int, str]
_ParaEvent = tuple[Literal["para"], int, int]


def estimate_tokens(text: str) -> int:
    """粗略估算 token 数：非 ASCII 非空白字符各算 1，拉丁字母/数字按词计。"""
    non_ascii = sum(1 for ch in text if not ch.isascii() and not ch.isspace())
    return non_ascii + len(_WORD_RE.findall(text))


def _iter_lines(body: str) -> Iterator[tuple[str, int]]:
    """按行遍历并返回每行在 `body` 中的字符起始偏移。"""
    offset = 0
    for line in body.split("\n"):
        yield line, offset
        offset += len(line) + 1


def _content_span(line: str, line_offset: int) -> tuple[int, int]:
    """返回行内首个非空白字符到末尾非空白字符的字符区间（半开）。"""
    start = line_offset + len(line) - len(line.lstrip())
    end = line_offset + len(line.rstrip())
    return start, end


def _iter_events(body: str) -> Iterator[_HeadingEvent | _ParaEvent]:
    """产出标题事件与段落事件，忽略空段落，代码围栏内的 `#` 不视为标题。"""
    fence: str | None = None
    para_start: int | None = None
    para_end = 0
    for line, line_offset in _iter_lines(body):
        stripped = line.strip()
        fence_line = stripped.startswith(("```", "~~~"))
        in_fence = fence is not None
        if fence_line:
            fence = None if in_fence else stripped[:3]

        if not in_fence and not fence_line:
            if not stripped:
                if para_start is not None:
                    yield ("para", para_start, para_end)
                    para_start = None
                continue
            heading = _HEADING_RE.match(line.lstrip())
            if heading:
                if para_start is not None:
                    yield ("para", para_start, para_end)
                    para_start = None
                yield ("heading", len(heading.group(1)), heading.group(2).strip())
                continue

        if not stripped:
            continue
        start, end = _content_span(line, line_offset)
        if para_start is None:
            para_start = start
        para_end = end

    if para_start is not None:
        yield ("para", para_start, para_end)


def chunk_markdown(
    body: str,
    *,
    doc_id: str,
    visibility: Visibility,
    layer: VaultLayer,
    max_chars: int = DEFAULT_MAX_CHARS,
) -> list[ChunkRecord]:
    """按标题层级聚合段落生成分块。

    `char_start`/`char_end` 为规范化正文的字符偏移（半开区间），
    满足 `content == body[char_start:char_end]`；`chunk_id` 仅由
    `doc_id` 与递增的 `chunk_index` 决定，重跑不会漂移。
    """
    if max_chars <= 0:
        raise ValueError("max_chars must be positive")

    chunks: list[ChunkRecord] = []
    headings: list[tuple[int, str]] = []
    buffer: list[tuple[int, int]] = []

    def _current_path() -> str:
        return " > ".join(text for _, text in headings)

    def _flush() -> None:
        if not buffer:
            return
        start, end = buffer[0][0], buffer[-1][1]
        content = body[start:end]
        index = len(chunks)
        chunks.append(
            ChunkRecord(
                chunk_id=f"{doc_id}#c{index:04d}",
                doc_id=doc_id,
                visibility=visibility,
                layer=layer,
                chunk_index=index,
                heading_path=_current_path(),
                content=content,
                content_hash=compute_source_hash(content),
                char_start=start,
                char_end=end,
                token_estimate=estimate_tokens(content),
            )
        )
        buffer.clear()

    for event in _iter_events(body):
        if event[0] == "heading":
            _flush()
            level, text = event[1], event[2]
            while headings and headings[-1][0] >= level:
                headings.pop()
            headings.append((level, text))
        else:
            start, end = event[1], event[2]
            if buffer and end - buffer[0][0] > max_chars:
                _flush()
            buffer.append((start, end))
    _flush()
    return chunks
