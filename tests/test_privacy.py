"""M0.4 隐私护栏离线单测：正例命中 + 占位符/安全路径放行。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from second_brain.privacy import (
    PrivacyHit,
    check_forbidden_path,
    scan_file,
    scan_paths,
    scan_text,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
FAKE_SK_KEY = "sk" + "-" + "A1b2C3d4E5f6G7h8I9j0K1l2"
FAKE_PHONE = "138" + "12345678"
FAKE_EMAIL = "zhangsan" + "@" + "qq.com"


# ---------------------------------------------------------------------------
# 内容规则正例
# ---------------------------------------------------------------------------


def test_sk_key_hit() -> None:
    hits = scan_text("k = " + FAKE_SK_KEY, path="leak.txt")
    assert [(h.line, h.rule) for h in hits] == [(1, "openai_sk_key")]


def test_generic_secret_assignment_hit() -> None:
    line = "API_" + "KEY=AbCdEf1234567890abcd"
    hits = scan_text(line, path=".env")
    assert [(h.line, h.rule) for h in hits] == [(1, "generic_secret_assignment")]


def test_cn_mobile_phone_hit() -> None:
    hits = scan_text("联系方式：" + FAKE_PHONE, path="note.md")
    assert [(h.line, h.rule) for h in hits] == [(1, "cn_mobile_phone")]


def test_email_hit() -> None:
    hits = scan_text("mail " + FAKE_EMAIL, path="note.md")
    assert [(h.line, h.rule) for h in hits] == [(1, "email")]


def test_email_domain_requires_alphabetic_tld() -> None:
    hits = scan_text("mail qa" + "@" + "corp-2026.com", path="note.md")
    assert [(h.line, h.rule) for h in hits] == [(1, "email")]


def test_package_versions_not_flagged_as_email() -> None:
    for line in (
        "corepack prepare pnpm@11.22.0 --activate",
        "npm install -g pnpm@11.22.0",
        "版本 pkg@1.2.3 与 tool@2026.12.26",
    ):
        assert scan_text(line, path="tutorial.md") == []


# ---------------------------------------------------------------------------
# 占位符 / 示例文本负例
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "line",
    [
        "SB_LLM_API_KEY=your-api-key-here",
        "SB_LLM_JUDGE_API_KEY=",
        "API_" + "KEY=...",
        "API_" + "KEY=<your-key>",
        "API_" + "KEY=xxxxxxxxxxxxxxxx",
        "API_" + "KEY=${SB_LLM_API_KEY}",
        "API_" + "KEY=settings.llm_api_key",
        "k = sk-" + "x" * 24,
        "contact: user" + "@" + "example.com",
        "contact: alice" + "@" + "service.test",
        "token: " + "sk-" + "placeholder000000000000",
    ],
)
def test_placeholder_values_not_flagged(line: str) -> None:
    assert scan_text(line, path="example.env") == []


def test_ordinary_numbers_not_flagged_as_phone() -> None:
    text = "版本 1.2.3，共 1234567890123 字节，sha256:0123456789abcdef"
    assert scan_text(text, path="doc.md") == []


# ---------------------------------------------------------------------------
# 禁止追踪路径
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "rel_path",
    [
        "vault/private/raw/plan/a.md",
        "eval/private/questions.jsonl",
        "data/brain.db",
        "data/snapshots/trilium_backup.db",
        "reports/private/eval.md",
        ".env",
        "sub/.env",
        "config.local.toml",
        "backup.sqlite",
        "brain.db-wal",
    ],
)
def test_forbidden_paths_detected(rel_path: str) -> None:
    assert check_forbidden_path(rel_path) == "forbidden_path"


@pytest.mark.parametrize(
    "rel_path",
    [
        "vault/public/raw/firefly/hello.md",
        "src/second_brain/privacy.py",
        "docs/contracts/vault_and_schema.md",
        ".env.example",
        "config.example.toml",
        "tests/test_privacy.py",
    ],
)
def test_safe_paths_allowed(rel_path: str) -> None:
    assert check_forbidden_path(rel_path) is None


def test_scan_file_forbidden_path(tmp_path: Path) -> None:
    target = tmp_path / "vault" / "private" / "raw" / "a.md"
    target.parent.mkdir(parents=True)
    target.write_text("hello", encoding="utf-8")
    hits = scan_file(target, repo_root=tmp_path)
    assert PrivacyHit(path="vault/private/raw/a.md", line=0, rule="forbidden_path") in hits


def test_scan_file_line_and_no_value_leak(tmp_path: Path) -> None:
    target = tmp_path / "leak.txt"
    target.write_text("line1\n" + "key: " + FAKE_SK_KEY + "\n", encoding="utf-8")
    hits = scan_file(target, repo_root=tmp_path)
    assert [(h.line, h.rule) for h in hits] == [(2, "openai_sk_key")]
    assert all(FAKE_SK_KEY not in hit.format() for hit in hits)


def test_scan_paths_recurses_and_reports_forbidden(tmp_path: Path) -> None:
    safe = tmp_path / "vault" / "public" / "ok.md"
    safe.parent.mkdir(parents=True)
    safe.write_text("clean content", encoding="utf-8")
    secret = tmp_path / "vault" / "private" / "bad.md"
    secret.parent.mkdir(parents=True)
    secret.write_text("k = " + FAKE_SK_KEY, encoding="utf-8")
    hits = scan_paths([tmp_path / "vault"], repo_root=tmp_path)
    assert hits == [PrivacyHit("vault/private/bad.md", 0, "forbidden_path")]


@pytest.mark.parametrize(
    "value", ["lowercasesecret", "dummyZ5example", "abc[123]", "$abcd!", "{value}xyz"]
)
def test_secret_not_placeholder(value: str) -> None:
    assert scan_text("API_" + "KEY=" + value) == [
        PrivacyHit("<text>", 1, "generic_secret_assignment")
    ]
    assert scan_text("sk-" + "example" + "abcdefghijklmno")[0].rule == "openai_sk_key"


# ---------------------------------------------------------------------------
# Python 源码：只放行无引号的标注/引用，带引号字面量与非 .py 文件不变
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "line",
    [
        "    api_" + "key: " + "str | None = None,",
        "            " + "api_" + "key=key,",
        "        self._api_" + "key = " + "self._api_key",
        "        api_" + "key: " + "Any",
    ],
)
def test_python_annotation_and_reference_allowed(line: str) -> None:
    assert scan_text(line, path="src/second_brain/llm/client.py") == []


def test_python_quoted_secret_still_flagged() -> None:
    quoted = 'api_' + 'key = "real_' + 'secret_123456"'
    assert scan_text(quoted, path="module.py") == [
        PrivacyHit("module.py", 1, "generic_secret_assignment")
    ]


def test_non_python_identifier_value_still_flagged() -> None:
    assert scan_text("API_" + "KEY=key", path=".env") == [
        PrivacyHit(".env", 1, "generic_secret_assignment")
    ]
    assert scan_text("API_" + "KEY=key") == [
        PrivacyHit("<text>", 1, "generic_secret_assignment")
    ]


@pytest.mark.parametrize("local", ["user", "sample", "dummy123", "test"])
def test_email_exemption_requires_reserved_domain(local: str) -> None:
    assert scan_text(local + "@" + "test.com")[0].rule == "email"


@pytest.mark.parametrize(
    "path", [r"VaULt\PRIVATE\a.md", "DATA/a.txt", "x/.ENV", "CONFIG.LOCAL.TOML"]
)
def test_windows_paths(path: str) -> None:
    assert check_forbidden_path(path) == "forbidden_path"


def test_tracked_errors_and_no_forbidden_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from second_brain.privacy import scan_tracked_files

    for name in [".ENV", "blocked.md"]:
        (tmp_path / name).write_bytes(b"synthetic")

    def deny(path: Path) -> bytes:
        assert path.name == "blocked.md"
        raise PermissionError(FAKE_SK_KEY)

    monkeypatch.setattr(Path, "read_bytes", deny)
    listing = b".ENV\0.ENV\0blocked.md\0missing.md\0"
    monkeypatch.setattr(
        subprocess, "run", lambda *a, **kw: subprocess.CompletedProcess([], 0, listing)
    )
    assert scan_tracked_files(tmp_path) == [
        PrivacyHit(".ENV", 0, "forbidden_path"),
        PrivacyHit("blocked.md", 0, "read_error"),
        PrivacyHit("missing.md", 0, "read_error"),
    ]
    assert scan_paths([tmp_path / ".ENV"] * 2, repo_root=tmp_path) == [
        PrivacyHit(".ENV", 0, "forbidden_path")
    ]


def test_cli_missing_deduplicated(tmp_path: Path) -> None:
    missing = str(tmp_path / "missing.md")
    proc = _run_cli("--paths", missing, missing)
    assert proc.returncode == 1
    assert "missing.md:0:read_error" in proc.stdout and "hits=1" in proc.stdout


# ---------------------------------------------------------------------------
# CLI 行为
# ---------------------------------------------------------------------------


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "privacy_scan.py"), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=REPO_ROOT,
        check=False,
    )


def test_cli_clean_paths_exit_zero(tmp_path: Path) -> None:
    clean = tmp_path / "ok.md"
    clean.write_text("nothing sensitive here", encoding="utf-8")
    proc = _run_cli("--paths", str(clean))
    assert proc.returncode == 0
    assert "hits=0" in proc.stdout


def test_cli_hit_exit_nonzero_without_value(tmp_path: Path) -> None:
    leaky = tmp_path / "leak.txt"
    leaky.write_text("line1\n" + "key: " + FAKE_SK_KEY + "\n", encoding="utf-8")
    proc = _run_cli("--paths", str(leaky))
    assert proc.returncode == 1
    assert "leak.txt:2:openai_sk_key" in proc.stdout
    assert "hits=1" in proc.stdout
    assert FAKE_SK_KEY not in proc.stdout
