"""Collect a parent Stop event without reading transcripts or delaying a stop."""

import json
import sys
import time
from pathlib import Path

from .hook import project_root

CLIENTS = {"codex", "claude", "antigravity"}


def handle(client, data):
    """Submit only a genuine assistant reply with a project and session identity."""
    if client not in CLIENTS or not isinstance(data, dict):
        return "skipped"
    if data.get("brilliantTest") or data.get("agent_id") or data.get("isSubagent"):
        return "skipped"
    if client == "antigravity":
        session = data.get("conversationId")
        if (
            data.get("hookEventName") != "Stop"
            or data.get("rootConversationId", session) != session
            or data.get("fullyIdle") is False
            or data.get("terminationReason") in {"ERROR", "USER_CANCELED"}
        ):
            return "skipped"
        # Native Stop currently exposes lastUserInput but no assistant text.
        # Never interpret that input, tool output or a transcript path as a reply.
        message = data.get("lastAssistantMessage")
    else:
        session = data.get("session_id")
        if data.get("hook_event_name") != "Stop":
            return "skipped"
        message = data.get("last_assistant_message")
    if not isinstance(session, str) or not session.strip():
        return "skipped"
    if not isinstance(message, str) or not message.strip():
        return "empty"
    root = project_root(data)
    if not root:
        return "skipped"
    from .continuity import complete

    return "saved" if complete(root, client, data, message) else "skipped"


def main():
    start = time.monotonic()
    client = sys.argv[1] if len(sys.argv) > 1 else ""
    test = False
    try:
        data = json.loads(sys.stdin.buffer.read(4_000_000))
        test = isinstance(data, dict) and bool(data.get("brilliantTest"))
        state = handle(client, data)
    except Exception:
        state = "error"
    # Never ask a client to continue or block its response on storage errors.
    print("{}")
    event = {
        "at": time.time(),
        "client": client if client in CLIENTS else "unknown",
        "state": state,
        "ms": round((time.monotonic() - start) * 1000),
        "test": test,
    }
    try:
        with (Path.home() / ".brilliant" / "completion-events.jsonl").open(
            "a", encoding="utf8"
        ) as log:
            log.write(json.dumps(event) + "\n")
    except OSError:
        pass


if __name__ == "__main__":
    main()
