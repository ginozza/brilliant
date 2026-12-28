"""Exercise project handoffs without installed clients, live chats or real user data."""

import subprocess
import sys
from itertools import permutations
from pathlib import Path

import pytest

from brilliant import continuity

CLIENTS = ("codex", "claude", "antigravity")
GOAL = "Fix rounding for the Zephyr checkout totals."
PROGRESS = "Updated invoices.py. Still missing an empty cart test."


def session(client, name):
    return {"conversationId" if client == "antigravity" else "session_id": name}


def project(path):
    path.mkdir(parents=True)
    (path / ".brilliant-root").touch()
    return path


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.delenv("BRILLIANT_MEMORY", raising=False)
    monkeypatch.setattr(continuity, "BASE", tmp_path / "data")
    return project(tmp_path / "one" / "shop")


@pytest.mark.parametrize(("source", "target"), list(permutations(CLIENTS, 2)))
def test_cross_client_resume_without_source_id(root, source, target):
    original = session(source, "original-session")
    assert not continuity.begin(root, source, original, GOAL)
    continuity.complete(root, source, original, PROGRESS)
    result = continuity.begin(
        root, target, session(target, "fresh-session"), "Continue"
    )
    assert "Zephyr" in result
    assert "invoices.py" in result
    assert "original-session" not in result


def test_quota_exhausted_twice_preserves_original_goal(root):
    # Neither of the first two clients gets as far as a completion event.
    continuity.begin(root, "claude", session("claude", "a"), GOAL)
    first = continuity.begin(root, "codex", session("codex", "b"), "Continue")
    second = continuity.begin(
        root, "antigravity", session("antigravity", "c"), "Continúa"
    )
    assert "Zephyr" in first and "Zephyr" in second


def test_handoff_survives_exit_of_the_original_client(root):
    script = """
from pathlib import Path
import sys
from brilliant import continuity

continuity.BASE = Path(sys.argv[1])
root = Path(sys.argv[2])
data = {"session_id": "original"}
continuity.begin(root, "codex", data, sys.argv[3])
continuity.complete(root, "codex", data, sys.argv[4])
"""
    subprocess.run(
        [sys.executable, "-c", script, str(continuity.BASE), str(root), GOAL, PROGRESS],
        cwd=Path(__file__).resolve().parents[1],
        check=True,
        timeout=30,
    )
    result = continuity.begin(root, "claude", session("claude", "new"), "Continue")
    assert "Zephyr" in result and "invoices.py" in result


def test_same_name_and_session_cannot_cross_project_boundaries(root, tmp_path):
    other = project(tmp_path / "two" / "shop")
    data = session("codex", "shared")
    continuity.begin(root, "codex", data, GOAL)
    assert not continuity.begin(other, "codex", data, "Continue")
    continuity.begin(other, "codex", data, "Translate the Orion user guide.")
    for path, expected, forbidden in [
        (root, "Zephyr", "Orion"),
        (other, "Orion", "Zephyr"),
    ]:
        result = continuity.begin(path, "claude", session("claude", "new"), "Continúa")
        assert expected in result and forbidden not in result


def test_unrelated_prompt_and_late_completion(root):
    old = session("codex", "old")
    continuity.begin(root, "codex", old, GOAL)
    result = continuity.begin(
        root, "codex", session("codex", "new"), "Translate the Orion onboarding guide."
    )
    assert "Zephyr" not in result
    continuity.complete(root, "codex", old, PROGRESS)
    continuity.complete(root, "codex", session("codex", "unknown"), "Unmatched reply")
    latest = continuity.begin(root, "claude", session("claude", "fresh"), "Continue")
    assert "Orion" in latest
    assert "invoices.py" not in latest and "Unmatched reply" not in latest


def test_secrets_are_neither_stored_nor_injected(root):
    data = session("claude", "private")
    key, password = "SentinelApiValue9412", "SentinelPassword8137"
    continuity.begin(root, "claude", data, f"{GOAL}\napi_key={key}")
    # A rejected prompt would leave no pending turn to test reply filtering.
    continuity.begin(root, "claude", data, GOAL)
    continuity.complete(root, "claude", data, f"{PROGRESS}\npassword={password}")
    result = continuity.begin(root, "codex", session("codex", "new"), "Continue")
    for secret in (key, password):
        assert secret not in result
        for path in continuity.BASE.rglob("*"):
            if path.is_file():
                assert secret.encode() not in path.read_bytes()


def test_children_cannot_displace_the_parent_handoff(root):
    parent = session("codex", "parent")
    continuity.begin(root, "codex", parent, GOAL)
    child = dict(parent, agent_id="child")
    assert not continuity.begin(root, "codex", child, "Continue")
    assert not continuity.complete(root, "codex", child, "Subtask finished.")
    assert continuity.complete(root, "codex", parent, PROGRESS)
    assert continuity.command(root, "status")["retained"] == 1


def test_retention_caps_and_expiration(root, monkeypatch):
    monkeypatch.setattr(continuity, "LIMIT", 2)
    for name in ("First", "Second", "Third"):
        continuity.command(root, "save", f"{name} note")
    assert continuity.command(root, "status")["retained"] == 2
    assert continuity.command(root, "latest")["goal"] == "Third note"
    monkeypatch.setattr(continuity, "TTL", -1)
    assert not continuity.command(root, "latest")


def test_topic_resumes_older_work_even_without_embeddings(root, monkeypatch):
    from brilliant import semantic

    def unavailable(_texts):
        raise OSError("No model installed")

    monkeypatch.setattr(semantic, "encode", unavailable)
    data = session("claude", "checkout")
    continuity.begin(root, "claude", data, GOAL)
    continuity.complete(root, "claude", data, PROGRESS)
    continuity.begin(root, "codex", session("codex", "docs"), "Translate Orion docs.")
    assert continuity.command(root, "search", "invoices")[0]["goal"] == GOAL
    new = session("antigravity", "new")
    assert not continuity.begin(root, "antigravity", new, "Continue Quasar")
    result = continuity.begin(root, "antigravity", new, "Continúa con Zephyr")
    assert "Zephyr" in result and "invoices.py" in result and "Orion" not in result


def test_latest_reply_replaces_progress_but_keeps_the_original_goal(root):
    first = session("codex", "initial")
    second = session("claude", "followup")
    continuity.begin(root, "codex", first, GOAL)
    assert continuity.complete(root, "codex", first, PROGRESS)
    assert continuity.begin(root, "claude", second, "Continúa")
    assert continuity.complete(root, "claude", second, "Added test_cart.py.")
    assert not continuity.complete(root, "claude", second, "Duplicate reply")
    result = continuity.begin(
        root, "antigravity", session("antigravity", "c"), "Resume"
    )
    assert "Zephyr" in result and "test_cart.py" in result
    assert "Still missing" not in result and "Duplicate reply" not in result
    counts = continuity.command(root, "status")
    assert counts["retained"] == 3
    assert sum(row["resumes"] for row in counts["by_client"]) == 2
    assert sum(row["replies"] for row in counts["by_client"]) == 2
    assert "Zephyr" not in str(counts)


@pytest.mark.parametrize(
    "disable", ["environment", ".brilliant-off", ".brilliant-memory-off"]
)
def test_disabled_store_blocks_reads_and_writes_but_can_be_cleared(
    root, monkeypatch, disable
):
    data = session("codex", "initial")
    continuity.begin(root, "codex", data, GOAL)
    if disable == "environment":
        monkeypatch.setenv("BRILLIANT_MEMORY", "off")
    else:
        (root / disable).touch()
    assert not continuity.complete(root, "codex", data, PROGRESS)
    assert not continuity.begin(root, "claude", session("claude", "new"), "Continue")
    assert continuity.command(root, "latest") == {"enabled": False}
    assert continuity.command(root, "clear") == {"cleared": 1}
    if disable == "environment":
        monkeypatch.delenv("BRILLIANT_MEMORY")
    else:
        (root / disable).unlink()
    assert not continuity.command(root, "latest")


def test_incremental_actions_and_git_status_survive_abrupt_stop(root):
    subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True)
    (root / "app.py").write_text("x = 1\n", encoding="utf8")
    data = session("claude", "abrupt")
    continuity.begin(root, "claude", data, GOAL)
    assert continuity.record_action(root, "claude", data, "Edit app.py")
    assert continuity.record_action(root, "claude", data, "Bash pytest -q (exit 1)")
    assert not continuity.record_action(
        root, "claude", data, "Bash curl -H 'Authorization: Bearer secret123456789'"
    )
    resumed = continuity.begin(root, "codex", session("codex", "next"), "Continue")
    assert "Zephyr" in resumed
    assert "Edit app.py | Bash pytest -q (exit 1)" in resumed
    assert "secret123456789" not in resumed
    assert '"interrupted": true' in resumed
    assert "app.py" in resumed


def test_natural_language_client_handoff_without_keyword(root):
    claude_s = session("claude", "c1")
    continuity.begin(root, "claude", claude_s, GOAL)
    continuity.record_action(root, "claude", claude_s, "Edit totals.py")
    continuity.complete(root, "claude", claude_s, PROGRESS)
    # A newer unrelated turn in codex should not shadow a direct request for claude's work.
    codex_s = session("codex", "x1")
    continuity.begin(root, "codex", codex_s, "Update README badges.")
    continuity.complete(root, "codex", codex_s, "Updated badges.")
    # Normal question mentioning claude must not trigger handoff.
    assert not continuity.begin(
        root, "antigravity", session("antigravity", "q1"), "How does claude hook work?"
    )
    # Natural-language request for claude's latest project work must recover claude's turn.
    resumed = continuity.begin(
        root,
        "antigravity",
        session("antigravity", "a2"),
        "trabaja en lo ultimo que estaba haciendo claude para este proyecto",
    )
    assert "Zephyr" in resumed and "Edit totals.py" in resumed and "README" not in resumed


def test_migrates_legacy_turns_table_without_actions(root):
    db_file = continuity.BASE / "legacy.sqlite"
    with continuity.store(root) as db:
        db.execute("DROP TABLE turns")
        db.execute(
            "CREATE TABLE turns(id INTEGER PRIMARY KEY, created REAL, client TEXT, sid TEXT, goal TEXT, progress TEXT, completed INTEGER, resumed INTEGER, vector BLOB)"
        )
    data = session("codex", "m1")
    continuity.begin(root, "codex", data, GOAL)
    assert continuity.record_action(root, "codex", data, "Edit legacy.py")
    latest = continuity.command(root, "latest")
    assert latest["actions"] == "Edit legacy.py"
    assert not db_file.exists()
    resumed = continuity.begin(root, "claude", session("claude", "new"), "Continue")
    assert "Edit legacy.py" in resumed


def test_acknowledgement_does_not_replace_goal(root):
    data = session("codex", "same")
    continuity.begin(root, "codex", data, GOAL)
    continuity.complete(root, "codex", data, PROGRESS)
    continuity.begin(root, "codex", data, "¡Muchas gracias!")
    resumed = continuity.begin(
        root, "antigravity", session("antigravity", "new"), "Sigue con lo de Codex"
    )
    assert GOAL in resumed and PROGRESS in resumed
