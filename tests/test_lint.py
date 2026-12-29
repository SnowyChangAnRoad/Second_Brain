"""M3.4-B 零 LLM 体检离线单测：健康基线、四类故障、跨域隔离与只读性。"""

from __future__ import annotations

from pathlib import Path

import pytest

from second_brain.core.ingest import ingest_document
from second_brain.core.lint import LintRunError, lint_vault, main
from second_brain.index import db
from second_brain.index.db import init_db
from second_brain.index.embedder import FakeEmbedder
from second_brain.llm.client import (
    ExtractedFact,
    ExtractionPayload,
    ExtractionResponse,
)
from second_brain.models import (
    DocumentStatus,
    LintRule,
    LintSeverity,
    Scope,
    SourceType,
    VaultFrontmatter,
    VaultLayer,
    Visibility,
    compute_source_hash,
    parse_vault_markdown,
    render_vault_markdown,
)

BODY_ALPHA = "参见 [[ff_beta]]。\n互链说明。"
BODY_BETA = "参见 [[ff_alpha]]。\n目标页说明。"
BODY_DELTA = "参见 [[ff_alpha]] 与 [[不存在的目标]]。"
BODY_EPSILON = "没有任何链接的孤立页。"


class MockClient:
    model_name = "mock-model"
    temperature = 0.1
    max_tokens = 512

    def __init__(self, responses: dict[str, dict]) -> None:
        self.responses = responses
        self.calls: list[str] = []

    def extract(self, *, title: str, body: str, visibility: Visibility) -> ExtractionResponse:
        self.calls.append(title)
        data = self.responses.get(title, {"summary": "", "entities": [], "wikilinks": [], "facts": []})
        payload = ExtractionPayload(
            summary=data.get("summary", ""),
            entities=tuple(data.get("entities", ())),
            wikilinks=tuple(data.get("wikilinks", ())),
            facts=tuple(ExtractedFact(**item) for item in data.get("facts", ())),
        )
        return ExtractionResponse(payload=payload, prompt_tokens=1, completion_tokens=1, latency_ms=1)


def _write_raw(
    vault: Path,
    rel: str,
    *,
    doc_id: str,
    title: str,
    body: str,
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


@pytest.fixture()
def ws(tmp_path: Path) -> dict:
    vault = tmp_path / "vault"
    _write_raw(vault, "public/raw/firefly/ff_alpha.md", doc_id="ff_alpha", title="甲页", body=BODY_ALPHA)
    _write_raw(vault, "public/raw/firefly/ff_beta.md", doc_id="ff_beta", title="乙页", body=BODY_BETA)
    client = MockClient(
        {
            "甲页": {"summary": "甲页摘要。", "entities": ["甲"], "wikilinks": ["ff_beta"], "facts": []},
            "乙页": {"summary": "乙页摘要。", "entities": ["乙"], "wikilinks": ["ff_alpha"], "facts": []},
            "丁页": {
                "summary": "丁页摘要。",
                "entities": [],
                "wikilinks": ["ff_alpha", "不存在的目标"],
                "facts": [],
            },
            "戊页": {"summary": "孤立页。", "entities": [], "wikilinks": [], "facts": []},
        }
    )
    conn = init_db(tmp_path / "brain.db")
    embedder = FakeEmbedder()
    for rel in ("firefly/ff_alpha.md", "firefly/ff_beta.md"):
        ingest_document(
            conn, rel, vault_root=vault, client=client, embedder=embedder, scope=Scope.PUBLIC
        )
    try:
        yield {
            "vault": vault,
            "conn": conn,
            "client": client,
            "embedder": embedder,
            "tmp": tmp_path,
        }
    finally:
        conn.close()


def _ingest(ws, rel: str):
    return ingest_document(
        ws["conn"],
        rel,
        vault_root=ws["vault"],
        client=ws["client"],
        embedder=ws["embedder"],
        scope=Scope.PUBLIC,
    )


def _lint(ws, *, paths=None):
    return lint_vault(ws["conn"], vault_root=ws["vault"], scope=Scope.PUBLIC, paths=paths)


def _by_rule(report, rule: LintRule) -> list:
    return [issue for issue in report.issues if issue.rule == rule]


def _state(ws) -> tuple[dict, dict]:
    counts = {
        table: ws["conn"].execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        for table in ("pages", "chunks", "links", "facts", "review_queue", "ingest_log")
    }
    files = {
        path.relative_to(ws["vault"]).as_posix(): path.read_bytes()
        for path in sorted(ws["vault"].rglob("*.md"))
    }
    return counts, files


# ---------------------------------------------------------------------------
# 健康基线与只读性
# ---------------------------------------------------------------------------


def test_healthy_baseline_has_no_issues(ws) -> None:
    report = _lint(ws)
    assert report.scope == Scope.PUBLIC
    assert report.checked_pages == 4
    assert report.issues == []
    assert report.ok is True


def test_lint_is_read_only_and_never_calls_llm(ws, monkeypatch: pytest.MonkeyPatch) -> None:
    before = _state(ws)
    monkeypatch.setattr(
        "second_brain.llm.client.LLMClient.extract",
        lambda *args, **kwargs: pytest.fail("lint 不得调用 LLM"),
    )
    _lint(ws)
    assert _state(ws) == before


# ---------------------------------------------------------------------------
# 四类故障
# ---------------------------------------------------------------------------


def test_dead_link_is_detected_on_generated_wiki(ws) -> None:
    _write_raw(
        ws["vault"], "public/raw/firefly/ff_delta.md", doc_id="ff_delta", title="丁页", body=BODY_DELTA
    )
    _ingest(ws, "firefly/ff_delta.md")

    report = _lint(ws)
    dead = _by_rule(report, LintRule.DEAD_LINK)
    # raw 自身出链也已入库，同一死链在 raw 与生成页各报一次。
    assert [issue.doc_id for issue in dead] == ["ff_delta", "wiki_public_ff_delta"]
    assert all(issue.severity == LintSeverity.ERROR for issue in dead)
    assert all(issue.detail["raw_target"] == "不存在的目标" for issue in dead)
    assert report.ok is False
    assert all("不存在的目标" not in issue.message for issue in dead)


def test_orphan_page_is_warning(ws) -> None:
    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_epsilon.md",
        doc_id="ff_epsilon",
        title="戊页",
        body=BODY_EPSILON,
    )
    _ingest(ws, "firefly/ff_epsilon.md")

    report = _lint(ws)
    orphans = _by_rule(report, LintRule.ORPHAN_PAGE)
    assert [issue.doc_id for issue in orphans] == ["wiki_public_ff_epsilon"]
    assert orphans[0].severity == LintSeverity.WARNING
    assert report.ok is True


def test_index_entry_drift_is_detected(ws) -> None:
    index_path = ws["vault"] / "public/index.md"
    lines = index_path.read_text(encoding="utf-8").splitlines(keepends=True)
    index_path.write_text("".join(lines[:-1]), encoding="utf-8", newline="\n")

    report = _lint(ws)
    drift = _by_rule(report, LintRule.INDEX_DRIFT)
    assert any(issue.detail["reason"] == "missing_index_entry" for issue in drift)
    assert report.ok is False


def test_yaml_only_drift_is_detected(ws) -> None:
    wiki_path = ws["vault"] / "public/wiki/wiki_public_ff_alpha.md"
    data = wiki_path.read_bytes()
    doc = parse_vault_markdown(data.decode("utf-8"), vault_path="public/wiki/wiki_public_ff_alpha.md")
    patched = doc.frontmatter.model_copy(update={"status": DocumentStatus.NEEDS_REVIEW})
    wiki_path.write_text(render_vault_markdown(patched, doc.body), encoding="utf-8", newline="\n")

    report = _lint(ws)
    drift = _by_rule(report, LintRule.INDEX_DRIFT)
    reasons = {issue.detail.get("reason") for issue in drift}
    assert "metadata_mismatch" in reasons
    assert any(
        "status" in issue.detail.get("fields", []) for issue in drift
    )
    assert report.ok is False


def test_missing_page_and_missing_file_are_detected(ws) -> None:
    with ws["conn"]:
        ws["conn"].execute("DELETE FROM pages WHERE doc_id = 'wiki_public_ff_beta'")
    report = _lint(ws)
    drift = _by_rule(report, LintRule.INDEX_DRIFT)
    assert any(issue.detail["reason"] == "missing_page" for issue in drift)

    (ws["vault"] / "public/wiki/wiki_public_ff_alpha.md").unlink()
    report = _lint(ws)
    drift = _by_rule(report, LintRule.INDEX_DRIFT)
    assert any(issue.detail["reason"] == "missing_file" for issue in drift)


def test_temporal_conflict_is_warning_and_coexist_suppresses_it(ws) -> None:
    with ws["conn"]:
        ws["conn"].execute(
            "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, visibility, "
            "source_doc_id, evidence_quote, created_at, updated_at) VALUES "
            "('fact_p1', '星桥网络', '星桥生产环境', '默认端口', '8080', '端口8080', 'public', "
            "'ff_alpha', '摘录甲', '2026-12-01', '2026-12-01'), "
            "('fact_p2', '星桥网络', '星桥生产环境', '默认端口', '9000', '端口9000', 'public', "
            "'ff_beta', '摘录乙', '2026-12-01', '2026-12-01')"
        )

    report = _lint(ws)
    conflicts_found = _by_rule(report, LintRule.TEMPORAL_CONFLICT)
    assert len(conflicts_found) == 1
    assert conflicts_found[0].severity == LintSeverity.WARNING
    assert conflicts_found[0].detail["fact_ids"] == ["fact_p1", "fact_p2"]
    assert report.ok is True

    with ws["conn"]:
        ws["conn"].execute(
            "INSERT INTO review_queue (review_id, visibility, topic, conflict_type, "
            "existing_fact_id, proposed_fact_id, reason, status, created_at) VALUES "
            "('review_coexist', 'public', '星桥网络', 'contradiction', 'fact_p1', 'fact_p2', "
            "'manual', 'coexist', '2026-12-01')"
        )
    assert _by_rule(_lint(ws), LintRule.TEMPORAL_CONFLICT) == []


def test_temporal_conflict_ignores_same_value_and_other_subject(ws) -> None:
    with ws["conn"]:
        ws["conn"].execute(
            "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, visibility, "
            "source_doc_id, evidence_quote, created_at, updated_at) VALUES "
            "('fact_s1', '星桥网络', '星桥生产环境', '默认端口', '8080', '甲', 'public', "
            "'ff_alpha', '甲', '2026-12-01', '2026-12-01'), "
            "('fact_s2', '星桥网络', '星桥生产环境', '默认端口', '8080', '乙', 'public', "
            "'ff_beta', '乙', '2026-12-01', '2026-12-01'), "
            "('fact_s3', '星桥网络', '星桥测试环境', '默认端口', '9000', '丙', 'public', "
            "'ff_beta', '丙', '2026-12-01', '2026-12-01')"
        )
    assert _by_rule(_lint(ws), LintRule.TEMPORAL_CONFLICT) == []


def test_private_scope_does_not_leak_into_public_lint(ws) -> None:
    _write_raw(
        ws["vault"],
        "private/raw/plan/plan_x.md",
        doc_id="plan_x",
        title="甲页",
        body="私有正文，链接 [[ff_alpha]]。",
        visibility=Visibility.PRIVATE,
        source_type=SourceType.PLAN,
    )
    with ws["conn"]:
        db.index_vault(ws["conn"], ws["vault"])
        ws["conn"].execute(
            "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, visibility, "
            "source_doc_id, evidence_quote, created_at, updated_at) VALUES "
            "('fact_private', '星桥网络', '星桥生产环境', '默认端口', '7000', '私有', 'private', "
            "'plan_x', '私有', '2026-12-01', '2026-12-01')"
        )
    report = _lint(ws)
    assert all(issue.doc_id != "plan_x" for issue in report.issues)
    assert all("plan_x" not in (issue.detail.get("topic") or "") for issue in report.issues)


def test_private_coexist_does_not_suppress_public_conflict(ws) -> None:
    with ws["conn"]:
        ws["conn"].execute(
            "INSERT INTO facts (fact_id, topic, subject, predicate, object, statement, visibility, "
            "source_doc_id, evidence_quote, created_at, updated_at) VALUES "
            "('fact_p1', '星桥网络', '星桥生产环境', '默认端口', '8080', '端口8080', 'public', "
            "'ff_alpha', '摘录甲', '2026-12-01', '2026-12-01'), "
            "('fact_p2', '星桥网络', '星桥生产环境', '默认端口', '9000', '端口9000', 'public', "
            "'ff_beta', '摘录乙', '2026-12-01', '2026-12-01')"
        )
        # 私有范围的并存裁决不得屏蔽公开范围的时序冲突。
        ws["conn"].execute(
            "INSERT INTO review_queue (review_id, visibility, topic, conflict_type, "
            "existing_fact_id, proposed_fact_id, reason, status, created_at) VALUES "
            "('review_private_coexist', 'private', '星桥网络', 'contradiction', 'fact_p1', "
            "'fact_p2', 'manual', 'coexist', '2026-12-01')"
        )

    conflicts_found = _by_rule(_lint(ws), LintRule.TEMPORAL_CONFLICT)
    assert [issue.detail["fact_ids"] for issue in conflicts_found] == [["fact_p1", "fact_p2"]]


def test_limited_path_checks_only_selected_source(ws) -> None:
    _write_raw(
        ws["vault"], "public/raw/firefly/ff_delta.md", doc_id="ff_delta", title="丁页", body=BODY_DELTA
    )
    _ingest(ws, "firefly/ff_delta.md")
    _write_raw(
        ws["vault"],
        "public/raw/firefly/ff_epsilon.md",
        doc_id="ff_epsilon",
        title="戊页",
        body=BODY_EPSILON,
    )
    _ingest(ws, "firefly/ff_epsilon.md")

    limited = _lint(ws, paths=["firefly/ff_delta.md"])
    assert {issue.doc_id for issue in limited.issues} == {"ff_delta", "wiki_public_ff_delta"}
    assert {issue.rule for issue in limited.issues} == {LintRule.DEAD_LINK}
    assert limited.checked_pages == 2


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _cli_config(ws, tmp_path: Path) -> Path:
    config_path = tmp_path / "config.toml"
    config_path.write_text(
        "[paths]\n"
        f'vault_dir = "{ws["vault"].as_posix()}"\n'
        f'db_path = "{(ws["tmp"] / "brain.db").as_posix()}"\n',
        encoding="utf-8",
    )
    return config_path


def test_cli_exit_codes(ws, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    config_path = _cli_config(ws, tmp_path)
    monkeypatch.setenv("SB_CONFIG_PATH", str(config_path))
    assert main(["--scope", "public"]) == 0

    index_path = ws["vault"] / "public/index.md"
    lines = index_path.read_text(encoding="utf-8").splitlines(keepends=True)
    index_path.write_text("".join(lines[:-1]), encoding="utf-8", newline="\n")
    assert main(["--scope", "public"]) == 1
    assert main(["--scope", "public", "--path", "firefly/ff_alpha.md"]) == 0

    missing_db_config = tmp_path / "missing_db.toml"
    missing_db_config.write_text(
        "[paths]\n"
        f'vault_dir = "{ws["vault"].as_posix()}"\n'
        f'db_path = "{(tmp_path / "absent.db").as_posix()}"\n',
        encoding="utf-8",
    )
    monkeypatch.setenv("SB_CONFIG_PATH", str(missing_db_config))
    assert main(["--scope", "public"]) == 2


def test_scope_all_is_rejected(ws) -> None:
    with pytest.raises(LintRunError):
        lint_vault(ws["conn"], vault_root=ws["vault"], scope=Scope.ALL)
