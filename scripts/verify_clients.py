"""Report Codex's native trust state and evidence from non-replay hook events."""

import json
import shutil
import subprocess
import sys
import threading
from collections import deque
from datetime import datetime
from pathlib import Path


def is_brilliant_hook(hook, event="userPromptSubmit"):
    """Match the synchronous user command installed by scripts/connect.py."""
    command = (hook.get("command") or "").split()
    expected = (
        [
            "-I",
            "-m",
            "brilliant.completion",
            "codex",
            "--event",
            "tool" if event == "postToolUse" else "usage",
        ]
        if event in {"postToolUse", "postModelRequest"}
        else [
            "-I",
            "-m",
            "brilliant.completion" if event == "stop" else "brilliant.hook",
            "codex",
        ]
    )
    return (
        hook.get("source") == "user"
        and hook.get("eventName") == event
        and hook.get("async") is False
        and len(command) == len(expected) + 1
        and command[1:] == expected
        and command[0].lower().replace("\\", "/").endswith("/bridge/scripts/python.exe")
    )


def codex_status(roots):
    cmd = shutil.which("codex.cmd") or shutil.which("codex")
    if not cmd:
        raise ValueError("Codex CLI missing")
    with subprocess.Popen(
        [cmd, "app-server", "--stdio"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf8",
    ) as p:
        timer = threading.Timer(25, p.kill)
        timer.start()
        try:

            def request(method, params, i):
                p.stdin.write(
                    json.dumps(dict(method=method, params=params, id=i)) + "\n"
                )
                p.stdin.flush()
                for line in p.stdout:
                    msg = json.loads(line)
                    if msg.get("id") == i:
                        return msg["result"]
                raise RuntimeError("Codex did not respond")

            request(
                "initialize",
                {
                    "clientInfo": {"name": "brilliant_check", "version": "0.6.0"},
                    "capabilities": {"experimentalApi": True},
                },
                1,
            )
            p.stdin.write('{"method":"initialized"}\n')
            data = request("hooks/list", {"cwds": roots}, 2)
            for entry in data["data"]:
                matches = [
                    {
                        "event": h["eventName"],
                        "trust": h["trustStatus"],
                        "enabled": h["enabled"],
                    }
                    for h in entry["hooks"]
                    if is_brilliant_hook(h)
                    or is_brilliant_hook(h, "stop")
                    or is_brilliant_hook(h, "postToolUse")
                    or is_brilliant_hook(h, "postModelRequest")
                ]
                print(
                    "Codex",
                    entry["cwd"],
                    matches or "no hook",
                    "errors",
                    len(entry["errors"]),
                )
        finally:
            p.stdin.close()
            timer.cancel()


if __name__ == "__main__":
    try:
        codex_status([str(Path(p).resolve()) for p in sys.argv[1:] or ["."]])
    except Exception as error:
        print("Codex diagnostics unavailable", type(error).__name__)
    log = Path.home() / ".brilliant" / "hook-events.jsonl"
    events = {}
    if log.exists():
        with log.open(encoding="utf8") as stream:
            for row in deque(stream, maxlen=5000):
                try:
                    event = json.loads(row)
                except ValueError:
                    continue
                if event.get("test") is False:
                    events[event["client"]] = event
    for name in ("codex", "claude", "antigravity"):
        event = events.get(name)
        if event is None:
            print(name, "no recorded client event since update")
            continue
        print(
            name,
            datetime.fromtimestamp(event["at"]).isoformat(timespec="seconds"),
            {
                k: event.get(k)
                for k in (
                    "state",
                    "semantic",
                    "context_before",
                    "context_after",
                    "token_error",
                    "skill",
                    "roles",
                    "references",
                    "delegation_requested",
                    "project_error",
                    "resumed",
                    "memory_ms",
                    "memory_chars",
                    "memory_source",
                    "prior_reply",
                    "memory_error",
                    "catalog_error",
                )
            },
        )
    stops = log.with_name("completion-events.jsonl")
    latest = {}
    if stops.exists():
        with stops.open(encoding="utf8") as stream:
            for row in deque(stream, maxlen=5000):
                try:
                    event = json.loads(row)
                    if event.get("test") is False:
                        latest[event["client"]] = event
                except (ValueError, KeyError, AttributeError):
                    continue
    for name, event in latest.items():
        print(
            name,
            "Stop",
            datetime.fromtimestamp(event["at"]).isoformat(timespec="seconds"),
            event["state"],
        )
