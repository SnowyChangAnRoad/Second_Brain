"""M3.2-A 抽取客户端离线单测：固定消息、严格 JSON、重试、隔离与脱敏。"""

from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
from openai import APITimeoutError

from second_brain.llm.client import (
    ANSWER_SYSTEM_PROMPT,
    SYSTEM_PROMPT,
    LLMClient,
    LLMConfigError,
    LLMPrivateEndpointError,
    LLMRequestError,
    LLMResponseError,
)
from second_brain.models import Visibility

CONTRACT_PATH = Path(__file__).resolve().parents[1] / "docs" / "contracts" / "prompt_specs.md"
RETRIEVAL_CONTRACT_PATH = (
    Path(__file__).resolve().parents[1] / "docs" / "contracts" / "retrieval_and_query_spec.md"
)
BODY = "参见[[星桥|项目页]]。\n自2026-04-01起，星桥生产环境的默认端口由8080改为9000。"


def _fact(**overrides):
    item = {
        "topic": "星桥网络",
        "subject": "星桥生产环境",
        "predicate": "默认端口",
        "object": "9000",
        "statement": "星桥生产环境自2026-04-01起默认端口为9000。",
        "valid_from": "2026-04-01",
        "valid_to": None,
        "evidence_quote": "自2026-04-01起，星桥生产环境的默认端口由8080改为9000。",
        "confidence": 0.99,
    }
    item.update(overrides)
    return item


def _payload(**overrides):
    data = {
        "summary": "星桥生产环境自2026-04-01起将默认端口改为9000。",
        "entities": ["星桥"],
        "wikilinks": ["星桥"],
        "facts": [_fact()],
    }
    data.update(overrides)
    return data


def _dumps(data):
    return json.dumps(data, ensure_ascii=False)


def _response(content, *, prompt_tokens=11, completion_tokens=7):
    usage = None
    if prompt_tokens is not None or completion_tokens is not None:
        usage = SimpleNamespace(
            prompt_tokens=prompt_tokens, completion_tokens=completion_tokens
        )
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))], usage=usage
    )


class _FakeClient:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = []

    @property
    def chat(self):
        return self

    @property
    def completions(self):
        return self

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if not self.outcomes:
            raise AssertionError("fake client 没有剩余响应")
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome


class _StatusError(Exception):
    def __init__(self, status_code):
        self.status_code = status_code
        super().__init__("fake api error")


class _LeakyError(Exception):
    status_code = 401


def _timeout_error():
    return APITimeoutError(
        request=httpx.Request("POST", "https://api.example.test/v1/chat/completions")
    )


def _client(outcomes, **kwargs):
    fake = _FakeClient(outcomes)
    waits: list[float] = []
    kwargs.setdefault("client", fake)
    kwargs.setdefault("base_url", "https://api.example.test/v1")
    kwargs.setdefault("wait_func", waits.append)
    return LLMClient(**kwargs), fake, waits


@pytest.fixture(autouse=True)
def _clean_llm_env(monkeypatch):
    for name in (
        "SB_LLM_API_KEY",
        "SB_LLM_BASE_URL",
        "SB_LLM_MODEL",
        "SB_LLM_TIMEOUT_SECONDS",
        "SB_LLM_MAX_RETRIES",
        "SB_LLM_MAX_TOKENS",
        "SB_LLM_EXTRA_BODY",
        "SB_LLM_PRIVATE_ENDPOINTS",
    ):
        monkeypatch.delenv(name, raising=False)


def test_max_tokens_env_overrides_default(monkeypatch):
    monkeypatch.setenv("SB_LLM_MAX_TOKENS", "8192")
    client, fake, _ = _client([_response(_dumps(_payload()))])
    client.extract(title="星桥网络", body=BODY, visibility=Visibility.PUBLIC)
    assert fake.calls[0]["max_tokens"] == 8192


def test_explicit_max_tokens_wins_over_env(monkeypatch):
    monkeypatch.setenv("SB_LLM_MAX_TOKENS", "8192")
    client, fake, _ = _client([_response(_dumps(_payload()))], max_tokens=512)
    client.extract(title="星桥网络", body=BODY, visibility=Visibility.PUBLIC)
    assert fake.calls[0]["max_tokens"] == 512


def test_max_tokens_env_must_be_number(monkeypatch):
    monkeypatch.setenv("SB_LLM_MAX_TOKENS", "很多")
    with pytest.raises(LLMConfigError):
        _client([_response(_dumps(_payload()))])


def test_extra_body_env_is_passed_through(monkeypatch):
    monkeypatch.setenv("SB_LLM_EXTRA_BODY", '{"thinking": {"type": "disabled"}}')
    client, fake, _ = _client([_response(_dumps(_payload()))])
    client.extract(title="星桥网络", body=BODY, visibility=Visibility.PUBLIC)
    assert fake.calls[0]["extra_body"] == {"thinking": {"type": "disabled"}}


def test_extra_body_absent_is_none():
    client, fake, _ = _client([_response(_dumps(_payload()))])
    client.extract(title="星桥网络", body=BODY, visibility=Visibility.PUBLIC)
    assert fake.calls[0]["extra_body"] is None


def test_extra_body_env_must_be_json_object(monkeypatch):
    for raw in ('["thinking"]', "disabled", "not-json"):
        monkeypatch.setenv("SB_LLM_EXTRA_BODY", raw)
        with pytest.raises(LLMConfigError):
            _client([_response(_dumps(_payload()))])


def test_system_prompt_matches_contract_block():
    text = CONTRACT_PATH.read_text(encoding="utf-8")
    match = re.search(r"## 2\. System Prompt[^\n]*\n\s*```text\n(.*?)\n```", text, re.DOTALL)
    assert match is not None
    assert match.group(1) == SYSTEM_PROMPT


def test_user_message_is_strict_json_with_normalized_body():
    client, fake, _ = _client([_response(_dumps(_payload()))])
    raw_body = "\ufeff\n\n  缩进正文  \r\n第二行\r\n"
    client.extract(title="星桥网络", body=raw_body, visibility=Visibility.PUBLIC)

    messages = fake.calls[0]["messages"]
    assert [item["role"] for item in messages] == ["system", "user"]
    assert messages[0]["content"] == SYSTEM_PROMPT

    user = json.loads(messages[1]["content"])
    assert list(user) == ["title", "body"]
    assert user["title"] == "星桥网络"
    assert user["body"] == "\n\n  缩进正文  \n第二行"


def test_single_logical_request_and_payload_parsing():
    client, fake, _ = _client(
        [_response(_dumps(_payload()))], timeout_seconds=3, temperature=0.2, max_tokens=128
    )
    result = client.extract(title="星桥网络", body=BODY, visibility=Visibility.PUBLIC)

    assert len(fake.calls) == 1
    call = fake.calls[0]
    assert call["model"] == "deepseek-chat"
    assert call["temperature"] == 0.2
    assert call["max_tokens"] == 128
    assert call["timeout"] == 3.0

    assert result.payload.summary == "星桥生产环境自2026-04-01起将默认端口改为9000。"
    assert result.payload.entities == ("星桥",)
    assert result.payload.wikilinks == ("星桥",)
    fact = result.payload.facts[0]
    assert fact.topic == "星桥网络"
    assert fact.object == "9000"
    assert fact.valid_from == "2026-04-01"
    assert fact.valid_to is None
    assert fact.confidence == 0.99


def test_usage_and_latency_come_from_real_response():
    client, _, _ = _client([_response(_dumps(_payload()))])
    result = client.extract(title="星桥网络", body=BODY, visibility=Visibility.PUBLIC)
    assert (result.prompt_tokens, result.completion_tokens) == (11, 7)
    assert isinstance(result.latency_ms, int)
    assert result.latency_ms >= 0


def test_missing_usage_is_marked_unknown():
    client, _, _ = _client(
        [
            _response(_dumps(_payload()), prompt_tokens=None, completion_tokens=None),
            _response(_dumps(_payload()), prompt_tokens=5, completion_tokens=None),
        ]
    )
    missing = client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert missing.prompt_tokens is None
    assert missing.completion_tokens is None

    partial = client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert partial.prompt_tokens == 5
    assert partial.completion_tokens is None


def test_timeout_then_success():
    client, fake, waits = _client(
        [_timeout_error(), _response(_dumps(_payload()))], max_retries=1
    )
    result = client.extract(title="星桥网络", body=BODY, visibility=Visibility.PUBLIC)

    assert len(fake.calls) == 2
    assert len(waits) == 1
    assert 0 < waits[0] <= 8
    assert result.payload.facts[0].object == "9000"


def test_retries_exhausted_reports_attempts():
    client, fake, waits = _client([_StatusError(503)] * 3, max_retries=2)
    with pytest.raises(LLMRequestError) as info:
        client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)

    assert info.value.reason == "server_error"
    assert info.value.attempts == 3
    assert len(fake.calls) == 3
    assert len(waits) == 2


def test_rate_limit_is_retryable():
    client, fake, _ = _client(
        [_StatusError(429), _response(_dumps(_payload()))], max_retries=1
    )
    result = client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert len(fake.calls) == 2
    assert result.payload.facts[0].predicate == "默认端口"


@pytest.mark.parametrize(("status", "reason"), [(401, "auth"), (403, "permission")])
def test_auth_errors_are_not_retried(status, reason):
    client, fake, waits = _client([_StatusError(status)], max_retries=3)
    with pytest.raises(LLMRequestError) as info:
        client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert info.value.reason == reason
    assert len(fake.calls) == 1
    assert waits == []


def test_structure_error_is_not_retried():
    client, fake, _ = _client(
        [_response("not json"), _response(_dumps(_payload()))], max_retries=3
    )
    with pytest.raises(LLMResponseError) as info:
        client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert info.value.reason == "invalid_json"
    assert len(fake.calls) == 1


def test_zero_retries_still_reports_first_failure():
    client, fake, waits = _client([_timeout_error()], max_retries=0)
    with pytest.raises(LLMRequestError) as info:
        client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert info.value.reason == "timeout"
    assert info.value.attempts == 1
    assert len(fake.calls) == 1
    assert waits == []


def test_backoff_is_bounded_and_growing():
    client, fake, waits = _client([_StatusError(503)] * 6, max_retries=5)
    with pytest.raises(LLMRequestError):
        client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert len(fake.calls) == 6
    assert waits == [0.5, 1.0, 2.0, 4.0, 8.0]


def _fact_without(key):
    item = _fact()
    item.pop(key)
    return _payload(facts=[item])


def _duplicate_top_key():
    return '{"summary":"a","summary":"b","entities":[],"wikilinks":[],"facts":[]}'


def _duplicate_nested_key():
    fact = (
        '{"topic":"a","topic":"b","subject":"s","predicate":"p","object":"o",'
        '"statement":"st","valid_from":null,"valid_to":null,"evidence_quote":"q",'
        '"confidence":1.0}'
    )
    return '{"summary":"","entities":[],"wikilinks":[],"facts":[' + fact + "]}"


INVALID_RESPONSES = [
    pytest.param("", "empty_response", id="empty"),
    pytest.param("   ", "empty_response", id="whitespace-only"),
    pytest.param("not json", "invalid_json", id="not-json"),
    pytest.param(_dumps(_payload())[:-3], "invalid_json", id="truncated"),
    pytest.param(_dumps(_payload()) + "{}", "trailing_data", id="multiple-objects"),
    pytest.param("```json\n" + _dumps(_payload()) + "\n```", "code_fence", id="code-fence"),
    pytest.param("[]", "invalid_type", id="top-level-list"),
    pytest.param(_duplicate_top_key(), "duplicate_key", id="duplicate-top-key"),
    pytest.param(_duplicate_nested_key(), "duplicate_key", id="duplicate-nested-key"),
    pytest.param(
        _dumps(_payload(facts=[_fact(confidence=float("nan"))])),
        "non_finite_number",
        id="nan",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(confidence=float("inf"))])),
        "non_finite_number",
        id="infinity",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(confidence=0.99)])).replace("0.99", "1e999"),
        "non_finite_number",
        id="overflow",
    ),
    pytest.param(_dumps(_payload(extra=1)), "unknown_key", id="unknown-top-key"),
    pytest.param(_dumps(_payload(facts=[_fact(extra=1)])), "unknown_key", id="unknown-fact-key"),
    pytest.param(
        _dumps({key: value for key, value in _payload().items() if key != "summary"}),
        "missing_key",
        id="missing-top-key",
    ),
    pytest.param(_dumps(_fact_without("statement")), "missing_key", id="missing-fact-key"),
    pytest.param(_dumps(_payload(summary=1)), "invalid_type", id="summary-number"),
    pytest.param(_dumps(_payload(entities="星桥")), "invalid_type", id="entities-string"),
    pytest.param(_dumps(_payload(entities=[""])), "invalid_value", id="entities-empty-string"),
    pytest.param(_dumps(_payload(entities=[1])), "invalid_type", id="entities-number"),
    pytest.param(_dumps(_payload(wikilinks=[None])), "invalid_type", id="wikilinks-null"),
    pytest.param(_dumps(_payload(facts={})), "invalid_type", id="facts-mapping"),
    pytest.param(_dumps(_payload(facts=[1])), "invalid_type", id="fact-not-object"),
    pytest.param(_dumps(_payload(facts=[_fact(topic=1)])), "invalid_type", id="fact-topic-number"),
    pytest.param(_dumps(_payload(facts=[_fact(subject="")])), "invalid_value", id="fact-empty"),
    pytest.param(
        _dumps(_payload(facts=[_fact(confidence=True)])),
        "invalid_type",
        id="confidence-bool",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(confidence="0.5")])),
        "invalid_type",
        id="confidence-string",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(confidence=1.2)])),
        "invalid_value",
        id="confidence-too-high",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(confidence=-0.1)])),
        "invalid_value",
        id="confidence-negative",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(valid_from="2026-02-30")])),
        "invalid_date",
        id="impossible-date",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(valid_from="2026/04/01")])),
        "invalid_date",
        id="slash-date",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(valid_from="2026-4-1")])),
        "invalid_date",
        id="unpadded-date",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(valid_from=20260401)])),
        "invalid_type",
        id="date-not-string",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(valid_from="2026-04-01", valid_to="2026-04-01")])),
        "invalid_interval",
        id="equal-dates",
    ),
    pytest.param(
        _dumps(_payload(facts=[_fact(valid_from="2026-04-02", valid_to="2026-04-01")])),
        "invalid_interval",
        id="reversed-dates",
    ),
]


@pytest.mark.parametrize(("content", "reason"), INVALID_RESPONSES)
def test_invalid_responses_are_rejected(content, reason):
    client, fake, _ = _client([_response(content)])
    with pytest.raises(LLMResponseError) as info:
        client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert info.value.reason == reason
    assert len(fake.calls) == 1


def test_empty_facts_is_success():
    client, _, _ = _client(
        [
            _response(
                _dumps(
                    _payload(
                        summary="", entities=[], wikilinks=[], facts=[]
                    )
                )
            )
        ]
    )
    result = client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert result.payload.summary == ""
    assert result.payload.facts == ()


def test_truncated_finish_reason_is_rejected():
    response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=_dumps(_payload())),
                finish_reason="length",
            )
        ],
        usage=None,
    )
    client, fake, _ = _client([response])
    with pytest.raises(LLMResponseError) as info:
        client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert info.value.reason == "truncated_response"
    assert len(fake.calls) == 1


def test_other_finish_reason_still_parses():
    response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content=_dumps(_payload())),
                finish_reason="stop",
            )
        ],
        usage=None,
    )
    client, _, _ = _client([response])
    result = client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert result.payload.facts[0].object == "9000"


@pytest.mark.parametrize(
    "kwargs",
    [
        {"temperature": float("nan")},
        {"temperature": float("inf")},
        {"temperature": True},
        {"timeout_seconds": float("nan")},
        {"timeout_seconds": float("inf")},
        {"timeout_seconds": True},
        {"max_tokens": True},
        {"max_retries": False},
    ],
)
def test_non_finite_or_bool_config_is_rejected(kwargs):
    with pytest.raises(LLMConfigError):
        _client([_response(_dumps(_payload()))], **kwargs)


def test_private_without_authorization_sends_zero_request():
    client, fake, _ = _client([_response(_dumps(_payload()))])
    with pytest.raises(LLMPrivateEndpointError):
        client.extract(title="私有标题", body=BODY, visibility=Visibility.PRIVATE)
    assert fake.calls == []


def test_private_authorized_exact_endpoint_is_allowed():
    client, fake, _ = _client(
        [_response(_dumps(_payload()))],
        base_url="https://private.example/v1",
        authorized_private_endpoints=["https://private.example/v1/"],
    )
    result = client.extract(title="私有标题", body=BODY, visibility=Visibility.PRIVATE)
    assert len(fake.calls) == 1
    assert result.payload.facts[0].object == "9000"


def test_private_other_endpoint_is_rejected():
    client, fake, _ = _client(
        [_response(_dumps(_payload()))],
        base_url="https://private.example/v1",
        authorized_private_endpoints=["https://private.example/v2"],
    )
    with pytest.raises(LLMPrivateEndpointError):
        client.extract(title="私有标题", body=BODY, visibility=Visibility.PRIVATE)
    assert fake.calls == []


def test_private_endpoints_env_authorizes_matching_endpoint(monkeypatch):
    monkeypatch.setenv("SB_LLM_PRIVATE_ENDPOINTS", "https://private.example/v1")
    client, fake, _ = _client(
        [_response(_dumps(_payload()))], base_url="https://private.example/v1/"
    )
    result = client.extract(title="私有标题", body=BODY, visibility=Visibility.PRIVATE)
    assert len(fake.calls) == 1
    assert result.payload.facts[0].object == "9000"


def test_private_endpoints_env_accepts_comma_separated_list(monkeypatch):
    monkeypatch.setenv(
        "SB_LLM_PRIVATE_ENDPOINTS",
        " https://other.example/v1 , https://private.example/v1 , ",
    )
    client, fake, _ = _client(
        [_response(_dumps(_payload()))], base_url="https://private.example/v1"
    )
    client.extract(title="私有标题", body=BODY, visibility=Visibility.PRIVATE)
    assert len(fake.calls) == 1


def test_private_endpoints_env_mismatch_sends_zero_request(monkeypatch):
    monkeypatch.setenv("SB_LLM_PRIVATE_ENDPOINTS", "https://other.example/v1")
    client, fake, _ = _client(
        [_response(_dumps(_payload()))], base_url="https://private.example/v1"
    )
    with pytest.raises(LLMPrivateEndpointError):
        client.extract(title="私有标题", body=BODY, visibility=Visibility.PRIVATE)
    assert fake.calls == []


def test_private_endpoints_env_rejects_invalid_url(monkeypatch):
    for raw in ("ftp://private.example/v1", "private.example/v1", "https://"):
        monkeypatch.setenv("SB_LLM_PRIVATE_ENDPOINTS", raw)
        with pytest.raises(LLMConfigError):
            _client([_response(_dumps(_payload()))])


def test_blank_private_endpoints_env_authorizes_nothing(monkeypatch):
    monkeypatch.setenv("SB_LLM_PRIVATE_ENDPOINTS", "   ")
    client, fake, _ = _client(
        [_response(_dumps(_payload()))], base_url="https://private.example/v1"
    )
    with pytest.raises(LLMPrivateEndpointError):
        client.extract(title="私有标题", body=BODY, visibility=Visibility.PRIVATE)
    assert fake.calls == []


def test_explicit_empty_private_endpoints_overrides_env(monkeypatch):
    monkeypatch.setenv("SB_LLM_PRIVATE_ENDPOINTS", "https://private.example/v1")
    client, fake, _ = _client(
        [_response(_dumps(_payload()))],
        base_url="https://private.example/v1",
        authorized_private_endpoints=(),
    )
    with pytest.raises(LLMPrivateEndpointError):
        client.extract(title="私有标题", body=BODY, visibility=Visibility.PRIVATE)
    assert fake.calls == []


def test_all_visibility_is_rejected_before_request():
    client, fake, _ = _client([_response(_dumps(_payload()))])
    with pytest.raises(LLMConfigError):
        client.extract(title="t", body=BODY, visibility="all")
    assert fake.calls == []


def test_error_outputs_do_not_leak_sentinels():
    secret = "sk-" + "SENTINEL-0123456789"
    private_title = "私有标题SENTINEL"

    client, _, _ = _client([_LeakyError(f"{secret} {private_title}")])
    with pytest.raises(LLMRequestError) as request_info:
        client.extract(title=private_title, body=BODY, visibility=Visibility.PUBLIC)
    assert secret not in str(request_info.value)
    assert private_title not in str(request_info.value)

    leaky_content = _dumps(_payload(summary=secret)) + " trailing"
    client, _, _ = _client([_response(leaky_content)])
    with pytest.raises(LLMResponseError) as response_info:
        client.extract(title=private_title, body=BODY, visibility=Visibility.PUBLIC)
    assert secret not in str(response_info.value)
    assert private_title not in str(response_info.value)


def test_missing_api_key_raises_config_error():
    with pytest.raises(LLMConfigError):
        LLMClient()


def test_invalid_env_number_raises_config_error(monkeypatch):
    monkeypatch.setenv("SB_LLM_API_KEY", "sk-test")
    monkeypatch.setenv("SB_LLM_MAX_RETRIES", "many")
    with pytest.raises(LLMConfigError):
        LLMClient()


def test_env_values_are_used(monkeypatch):
    monkeypatch.setenv("SB_LLM_MODEL", "env-model")
    monkeypatch.setenv("SB_LLM_TIMEOUT_SECONDS", "7")
    client, fake, _ = _client([_response(_dumps(_payload()))])
    client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert fake.calls[0]["model"] == "env-model"
    assert fake.calls[0]["timeout"] == 7.0


def test_explicit_values_override_env(monkeypatch):
    monkeypatch.setenv("SB_LLM_MODEL", "env-model")
    monkeypatch.setenv("SB_LLM_MAX_RETRIES", "5")
    client, fake, waits = _client(
        [_StatusError(503)], model="explicit-model", max_retries=0
    )
    with pytest.raises(LLMRequestError):
        client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert fake.calls[0]["model"] == "explicit-model"
    assert len(fake.calls) == 1
    assert waits == []


def test_env_max_retries_controls_attempts(monkeypatch):
    monkeypatch.setenv("SB_LLM_MAX_RETRIES", "1")
    client, fake, waits = _client([_timeout_error(), _response(_dumps(_payload()))])
    client.extract(title="t", body=BODY, visibility=Visibility.PUBLIC)
    assert len(fake.calls) == 2
    assert len(waits) == 1


# ---------------------------------------------------------------------------
# answer() 问答客户端测试（M4.2）
# ---------------------------------------------------------------------------


def _answer_payload(**overrides):
    data = {
        "answer": "星桥生产环境默认端口为 9000。",
        "refused": False,
        "refusal_reason": None,
        "citations": [{"evidence_id": "E1", "quote": "默认端口由8080改为9000"}],
    }
    data.update(overrides)
    return data


def test_answer_system_prompt_matches_contract_block():
    text = RETRIEVAL_CONTRACT_PATH.read_text(encoding="utf-8")
    match = re.search(
        r"#### 问答 System Prompt[^\n]*\n\s*```text\n(.*?)\n```", text, re.DOTALL
    )
    assert match is not None
    assert match.group(1) == ANSWER_SYSTEM_PROMPT


def test_answer_user_message_and_payload_parsing():
    client, fake, _ = _client([_response(_dumps(_answer_payload()))])
    ctx = {
        "as_of": None,
        "facts": [{"evidence_id": "F1", "statement": "端口为 9000"}],
        "evidences": [{"evidence_id": "E1", "content": "默认端口由8080改为9000"}],
    }
    result = client.answer(
        question="星桥默认端口是多少？", context=ctx, visibility=Visibility.PUBLIC
    )

    assert len(fake.calls) == 1
    messages = fake.calls[0]["messages"]
    assert [item["role"] for item in messages] == ["system", "user"]
    assert messages[0]["content"] == ANSWER_SYSTEM_PROMPT

    user = json.loads(messages[1]["content"])
    assert list(user) == ["question", "as_of", "facts", "evidences"]
    assert user["question"] == "星桥默认端口是多少？"
    assert user["facts"] == ctx["facts"]
    assert user["evidences"] == ctx["evidences"]

    assert result.payload.answer == "星桥生产环境默认端口为 9000。"
    assert result.payload.refused is False
    assert result.payload.refusal_reason is None
    assert len(result.payload.citations) == 1
    assert result.payload.citations[0].evidence_id == "E1"
    assert (result.prompt_tokens, result.completion_tokens) == (11, 7)


def test_answer_private_endpoint_gate_blocks_unauthorized():
    client, fake, _ = _client([_response(_dumps(_answer_payload()))])
    with pytest.raises(LLMPrivateEndpointError):
        client.answer(
            question="私有问题",
            context={"as_of": None, "facts": [], "evidences": []},
            visibility=Visibility.PRIVATE,
        )
    assert fake.calls == []


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        (_dumps(_answer_payload(extra=1)), "unknown_key"),
        (_dumps({k: v for k, v in _answer_payload().items() if k != "refused"}), "missing_key"),
        (_dumps(_answer_payload(refused="yes")), "invalid_type"),
        (_dumps(_answer_payload(answer="")), "invalid_value"),
        (_dumps(_answer_payload(citations="E1")), "invalid_type"),
        (_dumps(_answer_payload(citations=[{"evidence_id": "", "quote": "x"}])), "invalid_value"),
        (
            _dumps(_answer_payload(citations=[{"evidence_id": "E1", "quote": 123}])),
            "invalid_type",
        ),
    ],
)
def test_answer_invalid_responses_are_rejected(content, reason):
    client, fake, _ = _client([_response(content)])
    with pytest.raises(LLMResponseError) as info:
        client.answer(
            question="问题",
            context={"as_of": None, "facts": [], "evidences": []},
            visibility=Visibility.PUBLIC,
        )
    assert info.value.reason == reason
    assert len(fake.calls) == 1
