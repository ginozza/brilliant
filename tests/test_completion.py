import io
import json
import runpy
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from brilliant import completion

CONNECT = Path(__file__).parents[1] / "scripts" / "connect.py"


@pytest.mark.parametrize("client", ["claude", "codex"])
def test_only_parent_response_updates_the_matching_task(client, monkeypatch, tmp_path):
    save = Mock(return_value=True)
    monkeypatch.setitem(
        sys.modules, "brilliant.continuity", SimpleNamespace(complete=save)
    )
    monkeypatch.setattr(completion, "project_root", lambda _: tmp_path)
    data = {
        "session_id": "session-a",
        "hook_event_name": "Stop",
        "last_assistant_message": "Unit tests passed.",
        "transcript_path": "unused",
    }
    for change in (
        {"hook_event_name": "SubagentStop"},
        {"agent_id": "child"},
        {"session_id": ""},
        {"brilliantTest": True},
    ):
        assert completion.handle(client, data | change) == "skipped"
    assert completion.handle(client, data | {"last_assistant_message": None}) == "empty"
    save.assert_not_called()
    assert completion.handle(client, data) == "saved"
    save.assert_called_once_with(tmp_path, client, data, "Unit tests passed.")
    monkeypatch.setattr(completion, "project_root", lambda _: None)
    assert completion.handle(client, data) == "skipped"
    save.assert_called_once()


def test_antigravity_does_not_treat_input_as_output():
    data = {
        "conversationId": "session-a",
        "hookEventName": "Stop",
        "lastUserInput": "private prompt",
        "fullyIdle": True,
        "terminationReason": "NO_TOOL_CALL",
    }
    assert completion.handle("antigravity", data) == "empty"
    assert (
        completion.handle("antigravity", data | {"terminationReason": "ERROR"})
        == "interrupted"
    )
    for change in (
        {"rootConversationId": "parent"},
        {"terminationReason": "USER_CANCELED"},
        {"fullyIdle": False},
    ):
        assert completion.handle("antigravity", data | change) == "skipped"


def test_post_tool_use_and_post_invocation_capture(monkeypatch, tmp_path):
    actions = []
    progress = []
    monkeypatch.setitem(
        sys.modules,
        "brilliant.continuity",
        SimpleNamespace(
            record_action=lambda root, client, data, summary: actions.append(
                (client, summary)
            )
            or True,
            record_progress=lambda root, client, data, message, done=False: progress.append(
                (client, message, done)
            )
            or True,
        ),
    )
    monkeypatch.setattr(completion, "project_root", lambda _: tmp_path)
    assert (
        completion.handle(
            "claude",
            {
                "session_id": "s1",
                "hook_event_name": "PostToolUse",
                "tool_name": "Edit",
                "tool_input": {"file_path": str(tmp_path / "app.py")},
            },
            event="tool",
        )
        == "action"
    )
    assert (
        completion.handle(
            "antigravity",
            {
                "conversationId": "c1",
                "hookEventName": "PostInvocation",
                "response": {"text": "Updated app.py, running tests next."},
            },
            event="invocation",
        )
        == "progress"
    )
    assert actions == [("claude", "Edit app.py")]
    assert progress == [("antigravity", "Updated app.py, running tests next.", False)]


def test_failure_never_blocks_or_logs_content(monkeypatch, tmp_path, capsys):
    (tmp_path / ".brilliant").mkdir()
    monkeypatch.setattr(completion, "Path", SimpleNamespace(home=lambda: tmp_path))
    monkeypatch.setattr(sys, "argv", ["brilliant.completion", "codex"])
    monkeypatch.setattr(
        sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b'{"private":1}'))
    )
    monkeypatch.setattr(completion, "handle", Mock(side_effect=ValueError("private")))
    completion.main()
    assert json.loads(capsys.readouterr().out) == {}
    log = (tmp_path / ".brilliant" / "completion-events.jsonl").read_text("utf8")
    assert "private" not in log and json.loads(log)["state"] == "error"


def test_copilot_hook_merge():
    config = runpy.run_path(str(CONNECT))
    merge = config["merge_hooks"]
    exe = "C:/bridge/Scripts/python.exe"
    updated = merge("copilot", None, exe)
    assert merge("copilot", updated, exe) == updated
    result = json.loads(updated)
    assert result["version"] == 1
    assert result["hooks"]["SessionStart"][0]["command"].endswith(
        " -I -m brilliant.hook copilot"
    )
    assert result["hooks"]["userPromptTransformed"][0]["command"].endswith(
        " -I -m brilliant.hook copilot"
    )
    assert result["hooks"]["Stop"][0]["command"].endswith(
        " -I -m brilliant.completion copilot"
    )
    assert result["hooks"]["PostToolUse"][0]["command"].endswith(
        " -I -m brilliant.completion copilot --event tool"
    )


@pytest.mark.parametrize("client", ["claude", "codex", "antigravity"])
def test_upgrade_preserves_existing_prompt_and_foreign_stop(client):
    config = runpy.run_path(str(CONNECT))
    merge = config["merge_hooks"]
    exe = "C:/bridge/Scripts/python.exe"
    entry = {"type": "command", "command": f"{exe} -I -m brilliant.hook {client}"}
    foreign = {"hooks": [{"type": "command", "command": "foreign"}]}
    if client == "antigravity":
        doc = {
            "brilliant": {"PreInvocation": [entry]},
            "other": {"Stop": foreign["hooks"]},
        }
    else:
        doc = {"hooks": {"UserPromptSubmit": [{"hooks": [entry]}], "Stop": [foreign]}}
    updated = merge(client, json.dumps(doc).encode(), exe)
    assert merge(client, updated, exe) == updated
    result = json.loads(updated)
    if client == "antigravity":
        stop = result["brilliant"].pop("Stop")[0]
        tool = result["brilliant"].pop("PostToolUse")[0]
        inv = result["brilliant"].pop("PostInvocation")[0]
        assert tool["command"] == f"{exe} -I -m brilliant.completion {client} --event tool"
        assert inv["command"] == f"{exe} -I -m brilliant.completion antigravity --event invocation"
    else:
        stop = result["hooks"]["Stop"].pop()["hooks"][0]
        tool = result["hooks"].pop("PostToolUse")[0]["hooks"][0]
        assert tool["command"] == f"{exe} -I -m brilliant.completion {client} --event tool"
        if client == "codex":
            usage = result["hooks"].pop("PostModelRequest")[0]["hooks"][0]
            assert usage["command"] == f"{exe} -I -m brilliant.completion codex --event usage"
    assert stop["command"] == f"{exe} -I -m brilliant.completion {client}"
    assert result == doc
    with pytest.raises(RuntimeError):
        merge(
            client,
            updated.replace(
                b" -I -m brilliant.completion", b" -m brilliant.completion"
            ),
            exe,
        )


def test_managed_rule_upgrade_only_changes_exact_previous_block():
    config = runpy.run_path(str(CONNECT))
    previous = config["PREVIOUS_RULE"].encode()
    updated = config["changes"]("codex_rules", b"local\n" + previous + b"\nend")
    assert updated == b"local\n" + config["RULE"].encode() + b"\nend"
    pre_copilot = updated.replace(b"especially in Copilot, Antigravity", b"especially in Antigravity")
    assert pre_copilot != updated
    assert config["changes"]("codex_rules", pre_copilot) == updated
    assert b"continuity save" in updated
    assert config["changes"]("codex_rules", updated) == updated
    with pytest.raises(RuntimeError):
        config["changes"]("codex_rules", previous.replace(b"Brilliant hook", b"custom"))


def test_client_selection_excludes_other_clients():
    config = runpy.run_path(str(CONNECT))
    keys = config["selected_keys"](["copilot"])
    assert set(keys) == {
        "copilot_rules",
        "copilot_mcp",
        "copilot_hook",
        "copilot_agent",
        "copilot_skill",
    }
