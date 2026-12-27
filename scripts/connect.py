"""Opt-in, reversible Windows user settings for Brilliant. Never touches repositories."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
APP = Path(os.environ.get("LOCALAPPDATA", HOME / ".local")) / "Brilliant"
PY = APP / "bridge" / "Scripts" / "python.exe"
CLI = PY.with_name("brilliant.exe")
TARGETS = {
    "codex": HOME / ".codex" / "config.toml",
    "claude": HOME / ".claude.json",
    "antigravity": HOME / ".gemini" / "config" / "mcp_config.json",
    "codex_hook": HOME / ".codex" / "hooks.json",
    "claude_hook": HOME / ".claude" / "settings.json",
    "antigravity_hook": HOME / ".gemini" / "config" / "hooks.json",
    "codex_rules": HOME / ".codex" / "AGENTS.md",
    "claude_rules": HOME / ".claude" / "rules" / "brilliant.md",
    "antigravity_rules": HOME / ".gemini" / "config" / "rules" / "brilliant.md",
}
SPEC = {"command": str(PY), "args": ["-I", "-m", "brilliant.bridge"]}
RULE = f"""<!-- Brilliant:start -->
## Brilliant
Al comenzar cada tarea de proyecto, consulta una vez la herramienta MCP brilliant_context con pocas palabras clave sin datos privados. Reutiliza el resultado mientras el objetivo no cambie. Aplica los criterios de los especialistas y pasos pertinentes, sin simular delegación. Pide brilliant_skill solo si falta detalle. Para localizar código usa primero en PowerShell `& '{CLI}' focus 'símbolos relevantes'` desde la raíz y lee solo los rangos necesarios. Si falta MCP usa el mismo ejecutable con recall en vez de focus. Respeta permisos y reglas del proyecto. No amplíes el acceso ni transmitas secretos.
<!-- Brilliant:end -->"""
CONFIG = (
    "\n[mcp_servers.brilliant]\ncommand = "
    + json.dumps(str(PY))
    + "\nargs = "
    + json.dumps(SPEC["args"])
    + "\nstartup_timeout_sec = 45\n"
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def read(p):
    require(not p.is_symlink(), f"Ruta redirigida: {p}")
    return p.read_bytes() if p.exists() else None


def write(p, data, before):
    p.parent.mkdir(parents=True, exist_ok=True)
    if data is None:
        require(read(p) == before, f"Cambio concurrente en {p}")
        p.unlink(missing_ok=True)
        return
    with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(data)
    try:
        require(read(p) == before, f"Cambio concurrente en {p}")
        tmp.replace(p)
    finally:
        tmp.unlink(missing_ok=True)


def parse(raw):
    return json.loads((raw or b"{}").decode("utf-8-sig"))


def server(name, data):
    if name == "codex":
        return (
            tomllib.loads((data or b"").decode("utf-8-sig"))
            .get("mcp_servers", {})
            .get("brilliant")
        )
    return parse(data).get("mcpServers", {}).get("brilliant")


def matches(spec):
    return spec and all(spec.get(k) == v for k, v in SPEC.items())


OLD_RULE = RULE
RULE = RULE.replace(
    "Al comenzar cada tarea de proyecto, consulta",
    "Si recibes [Brilliant:auto], aplica su procedimiento y criterios sin duplicar la búsqueda. En otro caso, al comenzar cada tarea de proyecto, consulta",
)


def hook_change(key, data):
    import ctypes

    buf = ctypes.create_unicode_buffer(32768)
    require(
        ctypes.windll.kernel32.GetShortPathNameW(str(PY), buf, len(buf)),
        "No se pudo resolver el ejecutable",
    )
    exe = Path(buf.value).as_posix()
    require(" " not in exe, "Se necesita una ruta corta de Windows")
    client = key.split("_")[0]
    command = f"{exe} -I -m brilliant.hook {client}"
    entry = {"type": "command", "command": command}
    doc = parse(data)
    if client == "antigravity":
        desired = {"PreInvocation": [entry]}
        if "brilliant" in doc:
            require(doc["brilliant"] == desired, "Hook ajeno")
            return data
        doc["brilliant"] = desired
    else:
        handlers = doc.setdefault("hooks", {}).setdefault("UserPromptSubmit", [])
        for group in handlers:
            for h in group.get("hooks", []):
                if "brilliant.hook" in h.get("command", ""):
                    require(h["command"] == command, "Hook distinto")
                    return data
        handlers.append({"hooks": [entry]})
    return (json.dumps(doc, indent=2, ensure_ascii=False) + chr(10)).encode()


def status():
    for key, path in TARGETS.items():
        data = read(path)
        if key.endswith("_hook"):
            print(key, "OK" if hook_change(key, data) == data else "absent")
            continue
        ok = (
            RULE.encode() in (data or b"")
            if key.endswith("_rules")
            else matches(server(key, data))
        )
        print(key, "OK" if ok else "absent or changed")


def changes(key, data):
    if key.endswith("_hook"):
        return hook_change(key, data)
    before = data or b""
    if key.endswith("_rules") and OLD_RULE.encode() in before:
        return before.replace(OLD_RULE.encode(), RULE.encode())
    if key.endswith("_rules"):
        if RULE.encode() in before:
            return data
        require(
            b"Brilliant:start" not in before
            and (key == "codex_rules" or not before.strip()),
            f"Reglas existentes: {key}",
        )
        prefix = "---\ntrigger: always_on\n---\n" if key == "antigravity_rules" else ""
        return (
            before
            + ("\n\n" if before else "").encode()
            + (prefix + RULE + "\n").encode()
        )
    prior = server(key, data)
    if prior is not None:
        require(matches(prior), f"Ya hay otro servidor brilliant en {key}")
        return data
    if key == "codex":
        after = before + CONFIG.encode()
        require(matches(server(key, after)), "TOML inválido")
        return after
    obj = parse(data)
    obj.setdefault("mcpServers", {})["brilliant"] = SPEC
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()


def claude(add):
    cmd = shutil.which("claude.cmd")
    require(
        cmd and Path(cmd).resolve().parent != Path.cwd().resolve(), "Falta Claude Code"
    )
    params = (
        [
            "add",
            "--scope",
            "user",
            "--transport",
            "stdio",
            "brilliant",
            "--",
            str(PY),
            *SPEC["args"],
        ]
        if add
        else ["remove", "--scope", "user", "brilliant"]
    )
    subprocess.run([cmd, "mcp", *params], cwd=APP, check=True, timeout=60)


def revert(folder):
    manifest = json.loads((folder / "manifest.json").read_text("utf8"))
    for key in reversed(manifest):
        path = TARGETS[key]
        current = read(path)
        backup = folder / (key + ".before")
        old = read(backup)
        if current == old:
            continue
        if key.endswith(("_rules", "_hook")):
            require(
                current == read(folder / (key + ".after")),
                f"Regla editada, revisa antes de retirar: {path}",
            )
            write(path, old, current)
        elif server(key, current) is None:
            continue
        elif current == read(folder / (key + ".after")) and key != "claude":
            write(path, old, current)
        else:
            require(matches(server(key, current)), f"Servidor modificado en {key}")
            if key == "claude":
                claude(False)
            elif key == "codex":
                require(CONFIG.encode() in current, "Revisa los cambios en config.toml")
                write(path, current.replace(CONFIG.encode(), b"", 1), current)
            else:
                obj = parse(current)
                del obj["mcpServers"]["brilliant"]
                write(path, (json.dumps(obj, indent=2) + "\n").encode(), current)
    print("Restaurado", folder.name)


def install():
    require(PY.is_file() and CLI.is_file(), "Instala primero el entorno bridge")
    original = {k: read(p) for k, p in TARGETS.items()}
    after = {k: changes(k, v) for k, v in original.items()}
    pending = [k for k in TARGETS if after[k] != original[k]]
    if not pending:
        return status()
    folder = APP / "backups" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    folder.mkdir(parents=True, mode=0o700)
    for k in pending:
        if original[k] is not None:
            (folder / (k + ".before")).write_bytes(original[k])
        if k != "claude":
            (folder / (k + ".after")).write_bytes(after[k])
    (folder / "manifest.json").write_text(json.dumps(pending), encoding="utf8")
    print("Respaldo privado", folder)
    done = []
    try:
        for key in pending:
            if key == "claude":
                claude(True)
                done.append(key)
                require(
                    matches(server(key, read(TARGETS[key]))),
                    "Claude no registró el transporte previsto",
                )
            else:
                write(TARGETS[key], after[key], original[key])
                done.append(key)
    except Exception:
        (folder / "manifest.json").write_text(json.dumps(done), encoding="utf8")
        revert(folder)
        raise
    status()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("operation", choices=["install", "status", "rollback"])
    p.add_argument("--approve", action="store_true")
    p.add_argument("--backup")
    args = p.parse_args()
    require(sys.platform == "win32", "Este instalador de usuario es para Windows.")
    if args.operation == "status":
        status()
    else:
        require(args.approve, "Falta --approve")
        if args.operation == "install":
            install()
        else:
            require(args.backup and args.backup.isalnum(), "Usa --backup ID")
            revert(APP / "backups" / args.backup)
