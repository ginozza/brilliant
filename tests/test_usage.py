"""Host usage is optional, numeric and narrower than whole-session billing."""

import sys
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from brilliant import completion
from brilliant.usage import extract


def request(**overrides):
    return {
        "session_id": "test-session",
        "hook_event_name": "PostModelRequest",
        "token_usage": {
            "input_tokens": 25,
            "cached_input_tokens": 18,
            "output_tokens": 5,
            "reasoning_output_tokens": 2,
            "total_tokens": 30,
            **overrides,
        },
    }


def test_codex_does_not_double_count_cache_or_reasoning():
    assert extract("codex", request()) == {
        "scope": "request",
        "input_tokens": 25,
        "cached_tokens": 18,
        "output_tokens": 5,
    }
    assert extract("codex", request() | {"token_usage": None}) is None
    assert extract("codex", request(cached_input_tokens=26)) is None
    assert extract("codex", request() | {"hook_event_name": "Stop"}) is None


@pytest.mark.parametrize("bad", [True, -1, 0.5, "35", None, 2**64, {}, []])
def test_invalid_values_are_skipped(bad):
    assert extract("codex", request(output_tokens=bad)) is None


def test_claude_only_accepts_completed_agent_final_request():
    response = {
        "status": "completed",
        "usage": {
            "input_tokens": 12,
            "cache_creation_input_tokens": 8,
            "cache_read_input_tokens": 50,
            "output_tokens": 3,
        },
    }
    event = {
        "hook_event_name": "PostToolUse",
        "tool_name": "Agent",
        "tool_response": response,
    }
    assert extract("claude", event) == {
        "scope": "subagent_last_request",
        "input_tokens": 70,
        "cached_tokens": 50,
        "output_tokens": 3,
    }
    assert extract("claude", event | {"tool_name": "Bash"}) is None
    response["status"] = "async_launched"
    assert extract("claude", event) is None


def test_antigravity_absence_is_not_zero():
    event = {"hookEventName": "PostInvocation", "invocationNum": 0}
    assert extract("antigravity", event) is None
    event["usageMetadata"] = {
        "promptTokenCount": 10,
        "cachedContentTokenCount": 5,
        "candidatesTokenCount": 2,
        "thoughtsTokenCount": 3,
    }
    assert extract("antigravity", event) == {
        "scope": "invocation",
        "input_tokens": 10,
        "cached_tokens": 5,
        "output_tokens": 5,
    }


def test_hook_routes_usage_only_with_session_and_project(monkeypatch, tmp_path):
    record = Mock()
    monkeypatch.setitem(
        sys.modules, "brilliant.tokens", SimpleNamespace(record_usage=record)
    )
    monkeypatch.setattr(completion, "project_root", lambda _: None)
    assert completion.handle("codex", request(), event="usage") == "skipped"
    monkeypatch.setattr(completion, "project_root", lambda _: tmp_path)
    for change in ({"session_id": ""}, {"brilliantTest": True}):
        assert (
            completion.handle("codex", request() | change, event="usage") == "skipped"
        )
    record.assert_not_called()
    event = request() | {"agent_id": "worker"}
    assert completion.handle("codex", event, event="usage") == "usage"
    record.assert_called_once_with(tmp_path, "codex", event, extract("codex", event))
    record.side_effect = OSError()
    assert completion.handle("codex", event, event="usage") == "error"
