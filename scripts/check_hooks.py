"""Replay synthetic payloads through the actual installed commands in two directories."""

import json
import subprocess
import tempfile
from pathlib import Path

home = Path.home()
for client, path in [
    ("codex", ".codex/hooks.json"),
    ("claude", ".claude/settings.json"),
    ("antigravity", ".gemini/config/hooks.json"),
]:
    cfg = json.loads((home / path).read_text("utf8"))
    ag = client == "antigravity"
    hooks = (
        cfg["brilliant"]["PreInvocation"]
        if ag
        else [h for group in cfg["hooks"]["UserPromptSubmit"] for h in group["hooks"]]
    )
    command = next(h["command"] for h in hooks if "brilliant.hook" in h["command"])
    for text, want in [
        ("mi aplicación se cae al iniciarla", "engineering"),
        ("no me alcanza la plata para llegar a fin de mes", "personal-finance"),
    ]:
        with tempfile.TemporaryDirectory() as cwd:
            root = Path(cwd)
            (root / ".brilliant-root").touch()
            doc = want + ".md"
            (root / doc).write_text(text, encoding="utf8")
            data = {
                "brilliantTest": True,
                "cwd": cwd,
                "lastUserInput" if ag else "prompt": text,
            }
            if ag:
                data["workspacePaths"] = [data.pop("cwd")]
                data["invocationNum"] = 0
            p = subprocess.run(
                command.split(),
                cwd=cwd,
                input=json.dumps(data),
                encoding="utf8",
                capture_output=True,
                timeout=20,
                check=True,
            )
            response = json.loads(p.stdout)
            msg = (
                response["injectSteps"][0]["systemMessage"]["systemMessage"]
                if ag
                else response["hookSpecificOutput"]["additionalContext"]
            )
            assert "E5 + BM25" in msg and "Skill " + want in msg and text not in msg
            assert (
                doc in msg
                and (
                    "repository-explorer"
                    if want == "engineering"
                    else "personal-finance-assistant"
                )
                in msg
            )
            (root / ".brilliant-off").touch()
            print(client, want, "OK")
