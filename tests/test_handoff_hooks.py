"""Check the delivery boundary as well as the storage API."""

import json

import pytest

from brilliant import completion, continuity, hook


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.setenv("BRILLIANT_TOKEN_STATS", "off")
    pytest.importorskip("pathspec")
    from brilliant import project_index as ix

    monkeypatch.delenv("BRILLIANT_MEMORY", raising=False)
    monkeypatch.setattr(continuity, "BASE", tmp_path / "store")
    monkeypatch.setattr(ix, "CACHE", tmp_path / "idx")
    monkeypatch.setattr(ix, "activate", lambda *_: None)
    monkeypatch.setattr(ix, "refresh", lambda *a, **k: None)
    monkeypatch.setattr(ix, "search", lambda *a, **k: [])
    monkeypatch.setattr(hook, "recall", lambda *_: "")
    (tmp_path / ".brilliant-root").touch()
    return str(tmp_path)


def test_resume_even_if_search_is_down(workspace, monkeypatch):
    source = {"session_id": "a", "cwd": workspace, "prompt": "Review nebula prices"}
    hook.handle("claude", source)
    assert (
        completion.handle(
            "claude",
            dict(
                source,
                hook_event_name="Stop",
                last_assistant_message="Check refund.py next",
            ),
        )
        == "saved"
    )
    metrics = {}
    result = hook.handle(
        "antigravity",
        {
            "conversationId": "b",
            "workspacePaths": [workspace],
            "lastUserInput": "Se me acabó la cuota de Claude. Continúa donde nos quedamos.",
        },
        metrics,
    )
    context = result["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "nebula" in context and "refund.py" in context
    assert metrics["resumed"] and metrics["memory_chars"] < 1300
    assert "nebula" not in json.dumps(metrics)
    assert not hook.handle(
        "codex",
        {
            "session_id": "x",
            "cwd": workspace,
            "prompt": "Continue",
            "brilliantTest": True,
        },
    )


def test_unfinished_turn_uses_goal_for_project_search(workspace, monkeypatch):
    from brilliant import project_index as ix

    hook.handle(
        "antigravity",
        {
            "conversationId": "c",
            "workspacePaths": [workspace],
            "lastUserInput": "Investigate solar.py",
        },
    )
    queries = []
    monkeypatch.setattr(
        ix, "search", lambda root, query, **kwargs: queries.append(query) or []
    )
    result = hook.handle(
        "codex", {"cwd": workspace, "session_id": "d", "prompt": "Continúa"}
    )
    assert queries == ["Investigate solar.py"]
    assert "solar.py" in result["hookSpecificOutput"]["additionalContext"]


def test_turn_correlation(workspace):
    from pathlib import Path

    root = Path(workspace)
    a = {"session_id": "same", "turn_id": "first"}
    b = dict(a, turn_id="second")
    continuity.begin(root, "codex", a, "Alpha")
    continuity.begin(root, "codex", b, "Beta")
    continuity.complete(root, "codex", a, "First progress")
    assert "First progress" not in str(continuity.command(root, "latest"))
    assert continuity.complete(root, "codex", b, "Second progress")
