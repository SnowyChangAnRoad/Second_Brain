"""敏感信息扫描与禁止入库路径护栏（M0.4）。"""

from __future__ import annotations

import os
import posixpath
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

FORBIDDEN_TRACKED_PREFIXES = ("vault/private/", "eval/private/", "data/", "reports/private/")
FORBIDDEN_TRACKED_BASENAMES = (".env", "config.local.toml")
FORBIDDEN_TRACKED_EXTENSIONS = (".db", ".db-wal", ".db-shm", ".db-journal", ".sqlite", ".sqlite3")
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

_SK_KEY_RE = re.compile(r"(?<![A-Za-z0-9_-])sk-(?:proj-)?[A-Za-z0-9_-]{16,}")
_SECRET_ASSIGN_RE = re.compile(
    r"(?i)\b[A-Za-z0-9_]*(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token"
    r"|password|passwd)[\"']?\s*[:=]\s*(?:\"([^\"]*)\"|'([^']*)'|[\"']?([^\s\"'#,;]+))"
)
_PHONE_RE = re.compile(r"(?<![0-9A-Za-z])1[3-9]\d{9}(?![0-9A-Za-z])")
_EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@((?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,})"
    r"(?![A-Za-z0-9-])"
)
_EMAIL_PLACEHOLDER_DOMAINS = frozenset({"example.com", "example.org", "example.net"})
_EMAIL_PLACEHOLDER_TLDS = (".example", ".test", ".invalid", ".localhost")
_MASK = re.compile(r"(?i)(?:x{3,}|\*{3,}|\.{3,}|…|placeholder0*)")
_EXAMPLE = re.compile(
    r"(?i)(?:your[-_](?:api[-_])?(?:key|token|password)(?:[-_]here)?|changeme|replace_me)"
)
_REFERENCE = re.compile(
    r"\$\{[A-Za-z_][A-Za-z_0-9]*\}|\$[A-Z_][A-Z_0-9]*|%[A-Z_][A-Z_0-9]*%"
    r"|(?:self|settings|config)\.(?:[a-z]+_)*(?:api_key|token|password)"
)
# Python 源码里未加引号的值只能是标识符、属性链或类型名，才是标注/引用而非字面密钥。
_PY_REFERENCE_RE = re.compile(r"[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*")


@dataclass(frozen=True)
class PrivacyHit:
    """单条隐私扫描命中，仅记录位置与规则名，不保存敏感值。"""

    path: str
    line: int
    rule: str

    def format(self) -> str:
        return f"{self.path}:{self.line}:{self.rule}"


def normalize_rel_path(path: str | Path) -> str:
    return posixpath.normpath(str(path).replace("\\", "/"))


def check_forbidden_path(rel_path: str) -> str | None:
    normalized = "/".join(
        part.rstrip(" .").split(":", 1)[0]
        for part in normalize_rel_path(rel_path).casefold().split("/")
    )
    basename = normalized.rsplit("/", 1)[-1]
    if (
        (normalized + "/").startswith(FORBIDDEN_TRACKED_PREFIXES)
        or basename in FORBIDDEN_TRACKED_BASENAMES
        or basename.endswith(FORBIDDEN_TRACKED_EXTENSIONS)
    ):
        return "forbidden_path"
    return None


def _is_placeholder(value: str) -> bool:
    v = value.strip()
    if not v or _REFERENCE.fullmatch(v):
        return True
    if v.startswith("sk-"):
        return bool(_MASK.fullmatch(v[3:]))
    if v.startswith("<") and v.endswith(">"):
        v = v[1:-1]
    return bool(_MASK.fullmatch(v) or _EXAMPLE.fullmatch(v))


def _is_python_reference(value: str) -> bool:
    """无引号值是否为 Python 标识符/属性链（含 None 等类型名），用于放行标注与引用。"""
    return bool(_PY_REFERENCE_RE.fullmatch(value.rstrip(",)]}")))


def scan_text(text: str, *, path: str = "<text>") -> list[PrivacyHit]:
    """同一行的同类命中只记录一次；仅 `.py` 放行无引号的标识符/属性链值。"""
    is_python = path.lower().endswith(".py")
    hits: list[PrivacyHit] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        rules = set()
        for match in _SK_KEY_RE.finditer(line):
            if not _is_placeholder(match.group()):
                rules.add("openai_sk_key")
        for match in _SECRET_ASSIGN_RE.finditer(line):
            if (
                is_python
                and match.group(3) is not None
                and _is_python_reference(match.group(3))
            ):
                continue
            value = next(v for v in match.groups() if v is not None)
            if match.start() and line[match.start() - 1] == "`" and match.group(3):
                value = value.removesuffix("`")
            if not _is_placeholder(value):
                rules.add("generic_secret_assignment")
        if _PHONE_RE.search(line):
            rules.add("cn_mobile_phone")
        for match in _EMAIL_RE.finditer(line):
            domain = match.group(1).casefold()
            if domain not in _EMAIL_PLACEHOLDER_DOMAINS and not domain.endswith(
                _EMAIL_PLACEHOLDER_TLDS
            ):
                rules.add("email")
        hits.extend(PrivacyHit(path, line_no, rule) for rule in sorted(rules))
    return hits


def _display_path(path: Path, repo_root: Path | None) -> str:
    root = (repo_root or Path.cwd()).absolute()
    absolute = Path(os.path.abspath(path))
    if absolute.is_relative_to(root):
        return normalize_rel_path(absolute.relative_to(root))
    return normalize_rel_path(path)


def scan_file(path: Path, *, repo_root: Path | None = None) -> list[PrivacyHit]:
    display = _display_path(path, repo_root)
    if check_forbidden_path(display):
        return [PrivacyHit(display, 0, "forbidden_path")]
    try:
        target = path.resolve(strict=True)
        if check_forbidden_path(_display_path(target, repo_root)) or target != Path(
            os.path.abspath(path)
        ):
            return [PrivacyHit(display, 0, "forbidden_path")]
        if not target.is_file():
            return [PrivacyHit(display, 0, "read_error")]
        data = target.read_bytes()
    except (OSError, RuntimeError):
        return [PrivacyHit(display, 0, "read_error")]
    if b"\x00" in data[:8192]:
        return []
    return scan_text(data.decode("utf-8", errors="replace"), path=display)


def scan_paths(paths: list[Path], *, repo_root: Path | None = None) -> list[PrivacyHit]:
    """枚举目录但不跟随链接；目录读取失败也必须报告。"""
    hits: list[PrivacyHit] = []
    seen: set[Path] = set()

    def visit(path: Path) -> None:
        key = path.absolute()
        if key in seen:
            return
        seen.add(key)
        try:
            if path.is_symlink() or path.is_junction():
                hits.append(PrivacyHit(_display_path(path, repo_root), 0, "forbidden_path"))
            elif path.is_dir():
                for entry in sorted(path.iterdir()):
                    if entry.name not in _SKIP_DIRS or not entry.is_dir():
                        visit(entry)
            else:
                hits.extend(scan_file(path, repo_root=repo_root))
        except OSError:
            hits.append(PrivacyHit(_display_path(path, repo_root), 0, "read_error"))

    for path in paths:
        visit(path)
    return list(dict.fromkeys(hits))


def scan_tracked_files(repo_root: Path | None = None) -> list[PrivacyHit]:
    """仅检查 Git 列出的文件，不能将缺失项跳过或将子模块展开。"""
    root = (repo_root or Path.cwd()).resolve()
    out = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        capture_output=True,
        check=True,
    )
    paths = dict.fromkeys(
        root / rel for rel in out.stdout.decode("utf-8", errors="replace").split("\0") if rel
    )
    return [hit for path in paths for hit in scan_file(path, repo_root=root)]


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
