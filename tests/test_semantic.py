import pytest

from brilliant import semantic
from brilliant.core import catalog, empty, provision, save
from brilliant.retrieval import passages, recall


def test_unavailable_model(tmp_path, monkeypatch):
    monkeypatch.setattr(semantic, "ROOT", tmp_path)
    state = empty()
    provision(tmp_path, state, catalog(state)[0], ["engineering"])
    save(tmp_path, state)
    assert "code-reviewer" in recall(tmp_path, "review regressions")
    assert "code-reviewer" in recall(tmp_path, "revisar regresiones")


def test_vectors(tmp_path):
    pytest.importorskip("onnxruntime")
    if not semantic.index_path(passages()).exists():
        pytest.skip("Requires local E5 setup")
    state = empty()
    profiles = catalog(state)[0]
    provision(tmp_path, state, profiles, list(profiles))
    save(tmp_path, state)
    # Keep Spanish paraphrases to exercise cross-language retrieval.
    for q, k in [
        ("my app crashes on startup", "debug"),
        ("my paycheck is too small for my bills", "budget"),
        ("cómo organizar mis pagos mensuales", "budget"),
        ("mi aplicación se cae al iniciarla", "debug"),
        ("no me alcanza la plata para llegar a fin de mes", "budget"),
    ]:
        answer = recall(tmp_path, q)
        assert "E5 + BM25" in answer and k in answer
    from brilliant.hook import handle

    assert not handle("antigravity", {"invocationNum": 1, "lastUserInput": "tests"})


def test_copilot_prompt_transformed_hook(tmp_path, monkeypatch):
    from brilliant import hook

    root = tmp_path / "project"
    root.mkdir()
    (root / ".brilliant-root").touch()
    monkeypatch.setattr(
        hook,
        "recall",
        lambda _home, _query: "engineering · review\ncode-reviewer → Review code.\nSkill engineering",
    )
    result = hook.handle(
        "copilot",
        {
            "brilliantTest": True,
            "sessionId": "copilot-session",
            "cwd": str(root),
            "prompt": "Review the authentication module",
            "transformedPrompt": "Original Copilot prompt",
        },
    )
    assert "[Brilliant:auto]" in result["modifiedTransformedPrompt"]
    assert result["modifiedTransformedPrompt"].endswith("Original Copilot prompt")


def test_copilot_agent_host_session_start(tmp_path, monkeypatch):
    from brilliant import hook

    root = tmp_path / "project"
    root.mkdir()
    (root / ".brilliant-root").touch()
    monkeypatch.setattr(hook, "recall", lambda *_: "Skill engineering")
    result = hook.handle(
        "copilot",
        {
            "brilliantTest": True,
            "hook_event_name": "SessionStart",
            "session_id": "copilot-session",
            "cwd": str(root),
        },
    )
    assert "[Brilliant:auto]" in result["additionalContext"]


def test_copilot_brilliant_slash_alias(tmp_path, monkeypatch):
    from brilliant import hook

    root = tmp_path / "project"
    root.mkdir()
    (root / ".brilliant-root").touch()
    monkeypatch.setattr(hook, "recall", lambda *_: "")
    result = hook.handle(
        "copilot",
        {
            "brilliantTest": True,
            "sessionId": "copilot-session",
            "cwd": str(root),
            "prompt": "/brilliant review authentication",
        },
    )
    assert "[Brilliant:slash]" in result["modifiedTransformedPrompt"]
    assert "Task: review authentication" in result["modifiedTransformedPrompt"]


def test_workspace_selection(tmp_path):
    pytest.importorskip("pathspec")
    from brilliant.hook import project_root

    a, b = tmp_path / "one", tmp_path / "two"
    for folder in (a, b):
        folder.mkdir()
        (folder / ".brilliant-root").touch()
    assert project_root({"workspacePaths": [str(a)]}) == a.resolve()
    assert project_root({"workspacePaths": [str(a), str(b)]}) is None
    assert project_root({"cwd": str(a), "workspacePaths": [str(b)]}) is None
    assert (
        project_root({"cwd": str(b), "workspacePaths": [str(a), str(b)]}) == b.resolve()
    )
