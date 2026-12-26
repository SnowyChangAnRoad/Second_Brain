"""敏感信息扫描与禁止入库路径护栏（M0.4）。"""

from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

# 禁止出现在 Git 追踪文件中的路径前缀（相对仓库根，POSIX 风格）。
FORBIDDEN_TRACKED_PREFIXES: tuple[str, ...] = (
    "vault/private/",
    "eval/private/",
    "data/",
    "reports/private/",
)
# 禁止追踪的精确文件名（任意目录层级）。
FORBIDDEN_TRACKED_BASENAMES: tuple[str, ...] = (
    ".env",
    "config.local.toml",
)
# 禁止追踪的数据库类扩展名。
FORBIDDEN_TRACKED_EXTENSIONS: tuple[str, ...] = (
    ".db",
    ".db-wal",
    ".db-shm",
    ".db-journal",
    ".sqlite",
    ".sqlite3",
)

_SKIP_DIRS = frozenset(
    {
        ".git",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        ".mypy_cache",
        "node_modules",
        "dist",
        "build",
    }
)

# 内容扫描规则（规则名 -> 正则）。
_SK_KEY_RE = re.compile(r"(?<![A-Za-z0-9_-])sk-(?:proj-)?[A-Za-z0-9_-]{16,}")
_SECRET_ASSIGN_RE = re.compile(
    r"(?i)\b[A-Za-z0-9_]*(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token"
    r"|password|passwd)\s*[:=]\s*[\"']?([^\s\"'#,;]+)"
)
_PHONE_RE = re.compile(r"(?<![0-9A-Za-z])1[3-9]\d{9}(?![0-9A-Za-z])")
_EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+)"
)

_PLACEHOLDER_KEYWORDS = (
    "your",
    "example",
    "placeholder",
    "changeme",
    "dummy",
    "fake",
    "sample",
    "xxx",
    "todo",
)
_EMAIL_PLACEHOLDER_LOCALS = frozenset(
    {"user", "username", "email", "name", "test", "demo", "sample", "foo", "bar"}
)
_EMAIL_PLACEHOLDER_DOMAINS = frozenset(
    {"example.com", "example.org", "example.net", "test.com", "localhost.localdomain"}
)
_EMAIL_PLACEHOLDER_TLDS = (".example", ".test", ".invalid", ".localhost")


@dataclass(frozen=True)
class PrivacyHit:
    """单条隐私扫描命中，仅记录位置与规则名，不保存敏感值。"""

    path: str
    line: int
    rule: str

    def format(self) -> str:
        return f"{self.path}:{self.line}:{self.rule}"


def normalize_rel_path(path: str | Path) -> str:
    text = path.as_posix() if isinstance(path, Path) else str(path).replace("\\", "/")
    while text.startswith("./"):
        text = text[2:]
    return text


def check_forbidden_path(rel_path: str) -> str | None:
    """若路径命中禁止追踪规则，返回规则名 `forbidden_path`，否则返回 None。"""
    normalized = normalize_rel_path(rel_path)
    for prefix in FORBIDDEN_TRACKED_PREFIXES:
        if normalized.startswith(prefix) or normalized + "/" == prefix:
            return "forbidden_path"
    basename = normalized.rsplit("/", 1)[-1]
    if basename in FORBIDDEN_TRACKED_BASENAMES:
        return "forbidden_path"
    lower = basename.lower()
    for ext in FORBIDDEN_TRACKED_EXTENSIONS:
        if lower.endswith(ext):
            return "forbidden_path"
    return None


def _is_placeholder(value: str) -> bool:
    """判断取值是否为占位符/示例/代码引用，避免误报。"""
    v = value.strip().strip("\"'`").strip()
    if not v:
        return True
    lower = v.lower()
    if any(keyword in lower for keyword in _PLACEHOLDER_KEYWORDS):
        return True
    if v in {"...", "…"}:
        return True
    if set(v) <= set(".*xX-_<>…[]"):
        return True
    if v.startswith(("$", "<", "{", "%")):
        return True
    if any(ch in v for ch in "()[]{}"):
        return True
    # 形如 self.api_key / settings.llm_api_key 的代码引用
    return bool(re.fullmatch(r"[a-z_][a-z0-9_.]*", v) and not any(ch.isdigit() for ch in v))


def _is_placeholder_email(local: str, domain: str) -> bool:
    lower_domain = domain.lower()
    lower_local = local.lower()
    if lower_domain in _EMAIL_PLACEHOLDER_DOMAINS:
        return True
    if lower_domain.endswith(_EMAIL_PLACEHOLDER_TLDS):
        return True
    if lower_local in _EMAIL_PLACEHOLDER_LOCALS:
        return True
    return any(keyword in lower_local for keyword in _PLACEHOLDER_KEYWORDS)


def scan_text(text: str, *, path: str = "<text>") -> list[PrivacyHit]:
    """扫描文本内容，返回去重后的命中列表（按行号、规则名排序）。"""
    hits: list[PrivacyHit] = []
    seen: set[tuple[int, str]] = set()

    def _add(line_no: int, rule: str) -> None:
        key = (line_no, rule)
        if key not in seen:
            seen.add(key)
            hits.append(PrivacyHit(path=path, line=line_no, rule=rule))

    for line_no, line in enumerate(text.splitlines(), start=1):
        for match in _SK_KEY_RE.finditer(line):
            token = match.group(0)
            if not _is_placeholder(token[3:]):
                _add(line_no, "openai_sk_key")
        for match in _SECRET_ASSIGN_RE.finditer(line):
            if not _is_placeholder(match.group(1)):
                _add(line_no, "generic_secret_assignment")
        for _match in _PHONE_RE.finditer(line):
            _add(line_no, "cn_mobile_phone")
        for match in _EMAIL_RE.finditer(line):
            if not _is_placeholder_email(match.group(1), match.group(2)):
                _add(line_no, "email")
    return sorted(hits, key=lambda h: (h.line, h.rule))


def _display_path(path: Path, repo_root: Path | None) -> str:
    resolved = path.resolve()
    if repo_root is not None:
        try:
            return normalize_rel_path(resolved.relative_to(repo_root.resolve()))
        except ValueError:
            pass
    return normalize_rel_path(path)


def scan_file(path: Path, *, repo_root: Path | None = None) -> list[PrivacyHit]:
    """扫描单个文件：先校验禁止路径，再扫描文本内容（跳过二进制）。"""
    display = _display_path(path, repo_root)
    hits: list[PrivacyHit] = []
    if check_forbidden_path(display):
        hits.append(PrivacyHit(path=display, line=0, rule="forbidden_path"))
    try:
        data = path.read_bytes()
    except OSError:
        return hits
    if b"\x00" in data[:8192]:
        return hits
    hits.extend(scan_text(data.decode("utf-8", errors="replace"), path=display))
    return hits


def scan_paths(paths: list[Path], *, repo_root: Path | None = None) -> list[PrivacyHit]:
    """递归扫描给定路径集合（目录自动剪枝常见缓存目录）。"""
    hits: list[PrivacyHit] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            for dirpath, dirnames, filenames in os.walk(p):
                dirnames[:] = sorted(d for d in dirnames if d not in _SKIP_DIRS)
                for name in sorted(filenames):
                    hits.extend(scan_file(Path(dirpath) / name, repo_root=repo_root))
        elif p.is_file():
            hits.extend(scan_file(p, repo_root=repo_root))
    return hits


def scan_tracked_files(repo_root: Path | None = None) -> list[PrivacyHit]:
    """通过 `git ls-files` 扫描仓库全部受追踪文件。"""
    root = (repo_root or Path.cwd()).resolve()
    out = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        capture_output=True,
        check=True,
    )
    hits: list[PrivacyHit] = []
    for rel in out.stdout.decode("utf-8", errors="replace").split("\0"):
        if not rel:
            continue
        rel_norm = normalize_rel_path(rel)
        if check_forbidden_path(rel_norm):
            hits.append(PrivacyHit(path=rel_norm, line=0, rule="forbidden_path"))
        target = root / rel_norm
        if target.is_file():
            hits.extend(scan_file(target, repo_root=root))
    return hits


__all__ = [
    "FORBIDDEN_TRACKED_PREFIXES",
    "FORBIDDEN_TRACKED_BASENAMES",
    "FORBIDDEN_TRACKED_EXTENSIONS",
    "PrivacyHit",
    "normalize_rel_path",
    "check_forbidden_path",
    "scan_text",
    "scan_file",
    "scan_paths",
    "scan_tracked_files",
]
