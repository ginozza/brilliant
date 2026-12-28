"""Offline paired comparisons with synthetic file references and a handoff."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from brilliant import continuity, hook, project_index, tokens


def run():
    prompts = [
        "Review the invoice calculation without tools",
        "Revisa todo el repositorio y verifica pruebas de redondeo",
        "Continue",
    ]
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        (root / ".brilliant-root").touch()
        refs = [
            {"path": path, "location": "L1-20", "score": 0.891}
            for path in ("invoice.py", "test_invoice.py", "billing.md")
        ]
        with (
            patch.object(tokens, "BASE", root / "stats"),
            patch.object(continuity, "BASE", root / "memory"),
            patch.object(project_index, "folder", return_value=root),
            patch.object(project_index, "refresh"),
            patch.object(project_index, "activate"),
            patch.object(project_index, "search", return_value=refs),
            patch.dict(
                os.environ,
                BRILLIANT_TOKEN_STATS="on",
                BRILLIANT_OPTIMIZE="on",
                BRILLIANT_TOKEN_BUDGET="400",
                BRILLIANT_MEMORY="on",
            ),
        ):
            for client in tokens.CLIENTS:
                for i, prompt in enumerate(prompts):
                    if i == 2:
                        continuity.command(
                            root,
                            "save",
                            "Review invoice rounding and verify negative totals",
                        )
                    data = {"cwd": str(root), "prompt": prompt, "lastUserInput": prompt}
                    metrics = {}
                    with patch.object(tokens, "optimize", wraps=tokens.optimize) as optimizer:
                        result = json.dumps(hook.handle(client, data, metrics))
                    original = optimizer.call_args.args[0]
                    skill = next(
                        line.split(" · ")[0]
                        for line in original.splitlines()
                        if line.startswith("Skill ")
                    )
                    assert "invoice.py" in result and json.dumps(skill)[1:-1] in result, (
                        result
                    )
                    assert metrics["context_after"] <= min(
                        400, metrics["context_before"]
                    )
                    if i == 1:
                        assert "[Brilliant:delegate]" in result
                    if i == 2:
                        assert (
                            "[Brilliant:resume]" in result
                            and "negative totals" in result
                        )
            return tokens.report(root)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
