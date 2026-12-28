import json
import runpy
import tomllib
from pathlib import Path

import pytest
import yaml

from brilliant import hook
from brilliant.delegation import TOOLS, plan

CTX = """engineering · review · Review.
code-reviewer → Check contracts.
qa-engineer → Check tests.
Skill engineering · Review"""
QUERY = "Review the whole repository and verify tests"


@pytest.fixture(autouse=True)
def enabled(monkeypatch):
    monkeypatch.setenv("BRILLIANT_TOKEN_STATS", "off")
    monkeypatch.delenv("BRILLIANT_DELEGATION", raising=False)


@pytest.mark.parametrize("client", TOOLS)
def test_native_request(client, monkeypatch, tmp_path):
    pytest.importorskip("pathspec")
    from brilliant import project_index as ix

    monkeypatch.setenv("BRILLIANT_MEMORY", "off")
    (tmp_path / ".brilliant-root").touch()
    monkeypatch.setattr(hook, "recall", lambda *_: CTX)
    monkeypatch.setattr(ix, "refresh", lambda *a, **k: None)
    monkeypatch.setattr(ix, "activate", lambda *_: None)
    monkeypatch.setattr(ix, "search", lambda *a, **k: [])
    data = {"prompt": QUERY, "lastUserInput": QUERY, "cwd": str(tmp_path)}
    metrics = {}
    result = json.dumps(hook.handle(client, data, metrics))
    assert TOOLS[client] in result and "brilliant-specialist" in result
    assert "code-reviewer, qa-engineer" in result
    assert metrics["delegation_requested"] == 2
    if client == "copilot":
        assert QUERY in result
    else:
        assert QUERY not in result and QUERY not in str(metrics)
    (tmp_path / ".brilliant-off").touch()
    assert "[Brilliant:delegate]" not in json.dumps(hook.handle(client, data))
    if client == "antigravity":
        assert hook.handle(client, dict(data, invocationNum=1)) == {}


@pytest.mark.parametrize(
    "prompt",
    [
        "Fix one typo in tests",
        "Explain this file",
        "What are subagents?",
        QUERY + " but don’t delegate",
        "Review a function",
        QUERY + " without subagents",
        "Revisa todo el repositorio sin delegar",
        "[Brilliant:child] " + QUERY,
        "No uses subagentes. " + QUERY,
    ],
)
def test_skip(prompt):
    assert not plan("codex", {}, prompt, CTX)


def test_limits(monkeypatch):
    assert plan("claude", {}, "Implement and test checkout", CTX) == ["code-reviewer"]
    assert len(plan("codex", {}, "Revisa el repositorio y verifica pruebas", CTX)) == 2
    assert not plan("claude", {"agent_id": "child"}, QUERY, CTX)
    assert not plan("codex", {}, QUERY, "No matches")
    monkeypatch.setenv("BRILLIANT_DELEGATION", "off")
    assert not plan("codex", {}, QUERY, CTX)


def test_agent_files():
    config = runpy.run_path(str(Path(__file__).parents[1] / "scripts/connect.py"))
    for client in TOOLS:
        key = client + "_agent"
        make = config["changes"]
        raw = make(key, None)
        assert make(key, raw) == raw
        with pytest.raises(RuntimeError):
            make(key, b"custom")
        doc = raw.decode()
        agent = (
            tomllib.loads(doc)
            if client == "codex"
            else yaml.safe_load(doc.split("---")[1])
        )
        assert agent["name"] == "brilliant-specialist"
        assert "Never delegate" in doc


def test_copilot_mcp_and_rules():
    config = runpy.run_path(str(Path(__file__).parents[1] / "scripts/connect.py"))
    make = config["changes"]
    raw = make("copilot_mcp", None)
    doc = json.loads(raw)
    assert doc["mcpServers"]["brilliant"] == config["SPEC"]
    assert make("copilot_mcp", raw) == raw
    with pytest.raises(RuntimeError):
        make(
            "copilot_mcp",
            json.dumps(
                {"mcpServers": {"brilliant": {"command": "another-server"}}}
            ).encode(),
        )
    rules = make("copilot_rules", None)
    assert b"<!-- Brilliant:start -->" in rules
    skill = make("copilot_skill", None)
    assert b"name: brilliant" in skill
    assert make("copilot_skill", skill) == skill
