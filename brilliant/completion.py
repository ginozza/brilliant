"""Collect parent Stop, PostToolUse, and PostInvocation events without reading transcripts."""

import json
import sys
import time
from pathlib import Path

from .hook import project_root
from .usage import extract

CLIENTS = {"codex", "claude", "antigravity", "copilot"}


def _session_id(client, data):
    if client == "antigravity":
        session = data.get("conversationId")
        if data.get("rootConversationId", session) != session:
            return None
        return session
    return data.get("session_id") or data.get("sessionId")


def _tool_summary(root, data):
    name = (
        data.get("tool_name")
        or data.get("toolName")
        or data.get("tool")
        or ""
    )
    if not isinstance(name, str) or not name.strip():
        return ""
    name = name.strip()
    tool_input = data.get("tool_input") or data.get("toolInput") or data.get("input")
    target = ""
    if isinstance(tool_input, dict):
        raw_path = (
            tool_input.get("file_path")
            or tool_input.get("TargetFile")
            or tool_input.get("AbsolutePath")
            or tool_input.get("Path")
            or tool_input.get("path")
        )
        raw_cmd = tool_input.get("command") or tool_input.get("CommandLine")
        if isinstance(raw_path, str) and raw_path.strip():
            p = Path(raw_path.strip())
            try:
                target = p.resolve().relative_to(Path(root).resolve()).as_posix()
            except (OSError, ValueError):
                target = p.name
        elif isinstance(raw_cmd, str) and raw_cmd.strip():
            target = " ".join(raw_cmd.split())[:80]
    outcome = ""
    result = data.get("tool_response") or data.get("result")
    if isinstance(result, dict):
        if result.get("error"):
            outcome = " (err)"
        elif "exitCode" in result:
            outcome = f" (exit {result['exitCode']})"
        elif "exit_code" in result:
            outcome = f" (exit {result['exit_code']})"
    elif isinstance(result, str) and "Command exited with code " in result:
        code = result.split("Command exited with code ", 1)[1].split(".", 1)[0].strip()
        if code.isdigit():
            outcome = f" (exit {code})"
    parts = [name]
    if target:
        parts.append(target)
    return " ".join(parts) + outcome


def _invocation_text(data):
    for key in ("lastAssistantMessage", "response", "output", "text"):
        val = data.get(key)
        if isinstance(val, str) and val.strip():
            return val
        if isinstance(val, dict):
            for nested in ("text", "content", "message"):
                inner = val.get(nested)
                if isinstance(inner, str) and inner.strip():
                    return inner
    return ""


def handle(client, data, event=None):
    """Persist incremental tool/invocation progress or final Stop reply."""
    if client not in CLIENTS or not isinstance(data, dict):
        return "skipped"
    if data.get("brilliantTest"):
        return "skipped"
    session = _session_id(client, data)
    if not isinstance(session, str) or not session.strip():
        return "skipped"
    hook_name = data.get("hookEventName") or data.get("hook_event_name")
    if event == "usage" and hook_name != "PostModelRequest":
        return "skipped"
    usage = extract(client, data)
    if usage:
        try:
            from .tokens import record_usage

            project = project_root(data)
            if project:
                stored = record_usage(project, client, data, usage)
                if hook_name == "PostModelRequest":
                    return "usage" if stored else "skipped"
        except Exception:
            # Accounting failures must not interrupt completion or progress capture.
            if hook_name == "PostModelRequest":
                return "error"
    if data.get("agent_id") or data.get("isSubagent"):
        return "skipped"
    kind = event or (
        "tool"
        if hook_name == "PostToolUse"
        else "invocation"
        if hook_name == "PostInvocation"
        else "stop"
    )
    if kind == "tool":
        if hook_name and hook_name != "PostToolUse":
            return "skipped"
        root = project_root(data)
        if not root:
            return "skipped"
        summary = _tool_summary(root, data)
        if not summary:
            return "empty"
        from .continuity import record_action

        return "action" if record_action(root, client, data, summary) else "skipped"
    if kind == "invocation":
        if client != "antigravity" or (hook_name and hook_name != "PostInvocation"):
            return "skipped"
        message = _invocation_text(data)
        if not message:
            return "empty"
        root = project_root(data)
        if not root:
            return "skipped"
        from .continuity import record_progress

        return (
            "progress"
            if record_progress(root, client, data, message, done=False)
            else "skipped"
        )
    if client == "antigravity":
        if data.get("hookEventName") != "Stop" or data.get("fullyIdle") is False:
            return "skipped"
        if data.get("terminationReason") == "ERROR":
            return "interrupted"
        if data.get("terminationReason") == "USER_CANCELED":
            return "skipped"
        # Native Stop currently exposes lastUserInput but no assistant text.
        # Never interpret that input, tool output or a transcript path as a reply.
        message = data.get("lastAssistantMessage")
    else:
        if data.get("hook_event_name") != "Stop":
            return "skipped"
        message = data.get("last_assistant_message")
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
    event = None
    if len(sys.argv) > 3 and sys.argv[2] == "--event":
        event = sys.argv[3]
    test = False
    try:
        data = json.loads(sys.stdin.buffer.read(4_000_000))
        test = isinstance(data, dict) and bool(data.get("brilliantTest"))
        state = handle(client, data, event=event)
    except Exception:
        state = "error"
    # Never ask a client to continue or block its response on storage errors.
    print("{}")
    event_row = {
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
            log.write(json.dumps(event_row) + "\n")
    except OSError:
        pass


if __name__ == "__main__":
    main()
