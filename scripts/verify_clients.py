"""Report Codex's native trust state and evidence from non-replay hook events."""

import json
import shutil
import subprocess
import sys
import threading
from collections import deque
from datetime import datetime
from pathlib import Path


def is_brilliant_hook(hook):
    """Match the synchronous user command installed by scripts/connect.py."""
    command = (hook.get("command") or "").split()
    return (
        hook.get("source") == "user"
        and hook.get("eventName") == "userPromptSubmit"
        and hook.get("async") is False
        and len(command) == 5
        and command[1:] == ["-I", "-m", "brilliant.hook", "codex"]
        and command[0].lower().replace("\\", "/").endswith("/bridge/scripts/python.exe")
    )


def codex_status(roots):
    cmd = shutil.which("codex.cmd") or shutil.which("codex")
    if not cmd:
        raise ValueError("Falta Codex CLI")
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
                raise RuntimeError("Codex no respondió")

            request(
                "initialize",
                {
                    "clientInfo": {"name": "brilliant_check", "version": "0.4.0"},
                    "capabilities": {"experimentalApi": True},
                },
                1,
            )
            p.stdin.write('{"method":"initialized"}\n')
            data = request("hooks/list", {"cwds": roots}, 2)
            for entry in data["data"]:
                matches = [
                    {"trust": h["trustStatus"], "enabled": h["enabled"]}
                    for h in entry["hooks"]
                    if is_brilliant_hook(h)
                ]
                print(
                    "Codex",
                    entry["cwd"],
                    matches or "sin hook",
                    "errores",
                    len(entry["errors"]),
                )
        finally:
            p.stdin.close()
            timer.cancel()


if __name__ == "__main__":
    try:
        codex_status([str(Path(p).resolve()) for p in sys.argv[1:] or ["."]])
    except Exception as error:
        print("Diagnóstico de Codex no disponible", type(error).__name__)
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
    for name in ("codex", "antigravity"):
        event = events.get(name)
        if event is None:
            print(name, "sin evento de cliente registrado desde la actualización")
            continue
        print(
            name,
            datetime.fromtimestamp(event["at"]).isoformat(timespec="seconds"),
            {
                k: event.get(k)
                for k in (
                    "state",
                    "semantic",
                    "skill",
                    "roles",
                    "references",
                    "project_error",
                )
            },
        )
