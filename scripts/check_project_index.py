"""End-to-end verification of background changes without manual sync."""

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from brilliant.project_index import folder, search


def wait_until(fn):
    until = time.monotonic() + 65
    while time.monotonic() < until:
        if fn():
            return
        time.sleep(0.5)
    raise TimeoutError("No se observó el cambio")


def submit(root):
    payload = {
        "brilliantTest": True,
        "cwd": str(root),
        "prompt": "revisar código y regresiones del módulo de autenticación",
    }
    command = [sys.executable, "-I", "-m", "brilliant.hook", "claude"]
    return json.loads(
        subprocess.check_output(
            command, cwd=root, input=json.dumps(payload).encode(), timeout=30
        )
    )


def status(root):
    p = folder(root) / "status.json"
    return json.loads(p.read_text("utf8")) if p.exists() else {}


with tempfile.TemporaryDirectory() as tmp:
    roots = [Path(tmp) / s / "same" for s in ("A", "B")]
    for root in roots:
        root.mkdir(parents=True)
        (root / ".brilliant-root").touch()
        (root / "login.py").write_text("def authentication_login(): return True")
        (root / (root.parent.name + ".md")).write_text(
            "Modulo de autenticación de usuario y regresiones en login", encoding="utf8"
        )
        submit(root)
    for root in roots:
        wait_until(lambda: status(root).get("chunks") == 2)
        msg = submit(root)["hookSpecificOutput"]["additionalContext"]
        assert (
            root.parent.name + ".md" in msg
            and roots[1 - roots.index(root)].parent.name + ".md" not in msg
        )
    a, b = roots
    (a / "A.md").unlink()
    (a / "login.py").write_text("def update_shipping_address(): return 'shipping'")
    (a / "delivery.md").write_text("delivery address shipping location")
    wait_until(lambda: status(a).get("removed") == 1 and status(a).get("changed") == 2)
    results = search(a, "shipping delivery address", sync=False)
    assert {r["path"] for r in results} == {"login.py", "delivery.md"}
    assert status(b)["chunks"] == 2
    print(
        "OK: two separate projects, automatic insertion, modification, deletion and context injection."
    )
    for root in roots:
        (root / ".brilliant-off").touch()
