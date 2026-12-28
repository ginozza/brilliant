"""Executable inventory and read-only authenticated health probes."""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from urllib.error import HTTPError, URLError

from brilliant.core import approval, ident

from .adapters import replace, safe

# Summary, kind, license, source, WinGet ID, brew, apt, uv pin.
TOOLS = {
    "git": (
        "Version control",
        "cli",
        "GPL-2.0",
        "git-scm.com",
        "Git.Git",
        "git",
        "git",
        "",
    ),
    "python": ("Python runtime", "runtime", "PSF", "python.org", "", "", "", ""),
    "node": (
        "JavaScript runtime",
        "runtime",
        "MIT",
        "nodejs.org",
        "OpenJS.NodeJS.LTS",
        "node",
        "nodejs",
        "",
    ),
    "rg": (
        "Text search",
        "cli",
        "MIT/Unlicense",
        "github.com/BurntSushi/ripgrep",
        "BurntSushi.ripgrep.MSVC",
        "ripgrep",
        "ripgrep",
        "",
    ),
    "docker": (
        "Container engine",
        "container",
        "Apache-2.0 engine, Desktop terms",
        "docs.docker.com/get-started/get-docker/",
        "",
        "",
        "",
        "",
    ),
    "jupyter": (
        "Research notebooks",
        "cli",
        "BSD-3-Clause",
        "jupyter.org",
        "",
        "",
        "",
        "",
    ),
    "n8n": (
        "Workflow service",
        "service",
        "Sustainable Use / Enterprise",
        "docs.n8n.io/hosting/installation/npm/",
        "",
        "",
        "",
        "",
    ),
    "ffmpeg": (
        "Transcode media",
        "cli",
        "LGPL or GPL by build",
        "ffmpeg.org",
        "Gyan.FFmpeg",
        "ffmpeg",
        "ffmpeg",
        "",
    ),
    "ffprobe": (
        "Verify media",
        "cli",
        "LGPL or GPL by build",
        "ffmpeg.org",
        "Gyan.FFmpeg",
        "ffmpeg",
        "ffmpeg",
        "",
    ),
    "blender": (
        "3D studio",
        "desktop",
        "GPL",
        "blender.org",
        "BlenderFoundation.Blender",
        "blender",
        "blender",
        "",
    ),
    "inkscape": (
        "Vector graphics",
        "desktop",
        "GPL",
        "inkscape.org",
        "Inkscape.Inkscape",
        "inkscape",
        "inkscape",
        "",
    ),
    "gimp": (
        "Raster editing",
        "desktop",
        "GPL",
        "gimp.org",
        "GIMP.GIMP",
        "gimp",
        "gimp",
        "",
    ),
    "quarto": (
        "Publish reports",
        "cli",
        "GPL-2.0",
        "quarto.org",
        "Posit.Quarto",
        "quarto",
        "",
        "",
    ),
    "ruff": (
        "Python lint",
        "cli",
        "MIT",
        "docs.astral.sh/ruff/",
        "",
        "",
        "",
        "ruff==0.17.8",
    ),
    "ollama": (
        "Local inference",
        "service",
        "MIT, model terms separate",
        "ollama.com",
        "Ollama.Ollama",
        "ollama",
        "",
        "",
    ),
    "uv": (
        "Python packages",
        "cli",
        "MIT or Apache-2.0",
        "docs.astral.sh/uv/",
        "astral-sh.uv",
        "uv",
        "",
        "",
    ),
}
# Never derive a credential destination from a project or migrated settings file.
ENDPOINTS = {
    "github": ("https://api.github.com/user", "GITHUB_TOKEN", "login"),
    "openai": ("https://api.openai.com/v1/models", "OPENAI_API_KEY", "data"),
    "ollama": ("http://127.0.0.1:11434/api/tags", "", "models"),
    "comfyui": ("http://127.0.0.1:8188/system_stats", "", "system"),
    "n8n": ("http://127.0.0.1:5678/api/v1/workflows?limit=1", "N8N_API_KEY", "data"),
}


def locate(name: str) -> str | None:
    # Exclude relative entries and implicit current-directory lookup.
    cwd = Path.cwd()
    for path in os.get_exec_path():
        if os.path.isabs(path) and Path(os.path.normpath(path)) != cwd:
            # Python 3.11 doesn't expand PATHEXT for absolute paths.
            suffixes = (".exe", ".com", ".cmd", ".bat") if os.name == "nt" else ("",)
            for suffix in suffixes:
                result = shutil.which(str(Path(path) / (name + suffix)))
                if result and Path(result).parent.resolve() != cwd.resolve():
                    return result
    if name == "python":
        return locate("python3")
    return None


def command(tool: str, action: str) -> list[str]:
    _, _, _, _, win, mac, deb, pin = TOOLS[tool]
    if pin:
        package = pin.split("==")[0]
        return (
            ["uv", "tool", "uninstall", package]
            if action == "remove"
            else ["uv", "tool", "install", pin]
            + (["--reinstall"] if action == "update" else [])
        )
    verb = {"install": "install", "update": "upgrade", "remove": "uninstall"}[action]
    if platform.system() == "Windows" and win:
        return ["winget", verb, "--exact", "--id", win, "--source", "winget"]
    if platform.system() == "Darwin" and mac:
        return ["brew", verb, mac]
    if platform.system() == "Linux" and deb and locate("apt-get"):
        return [
            "apt-get",
            "remove" if action == "remove" else "install",
            *(["--only-upgrade"] if action == "update" else []),
            deb,
        ]
    return []


def manifest(name: str) -> dict:
    desc, kind, license_, source, _, _, _, pin = TOOLS[name]
    ops = {op: command(name, op) for op in ("install", "update", "remove")}
    return dict(
        name=name,
        description=desc,
        category=kind,
        version=pin or "system channel",
        license=license_,
        source="https://" + source,
        platforms=["Windows", "macOS", "Linux/WSL"],
        dependencies=ops["install"][:1] or ["manual"],
        resources="CPU; GPU optional for rendering/inference"
        if name in {"blender", "ffmpeg", "ollama"}
        else "CPU",
        configuration="PATH",
        authentication="local detection only",
        security="high / host package",
        health="-version" if name.startswith("ff") else "--version",
        **ops,
    )


def local(home: Path | None) -> dict:
    if home:
        path = safe(home, "tools.json")
        if path.exists():
            return json.loads(path.read_text(encoding="utf8"))
    return {}


def health(home: Path | None = None) -> list[dict]:
    records = [{"name": name, "path": locate(name)} for name in TOOLS]
    for name, path in local(home).items():
        records.append({"name": name, "path": path if Path(path).is_file() else None})
    return records


def tools(a: argparse.Namespace) -> object:
    custom = local(a.home)
    if a.action in ("list", "doctor"):
        rows = health(a.home)
        if a.action == "doctor" and a.approve:
            with tempfile.TemporaryDirectory() as cwd:
                for row in rows:
                    name, path = row["name"], row["path"]
                    if (
                        not path
                        or name not in TOOLS
                        or Path(path).suffix.lower() in (".bat", ".cmd")
                    ):
                        continue
                    try:
                        r = subprocess.run(
                            [path, manifest(name)["health"]],
                            stdin=subprocess.DEVNULL,
                            check=False,
                            capture_output=True,
                            timeout=5,
                            cwd=cwd,
                        )
                        lines = (
                            (r.stdout or r.stderr).decode(errors="replace").splitlines()
                        )
                        row.update(
                            version=lines[0][:140]
                            if lines and not r.returncode
                            else None,
                            exit_code=r.returncode,
                        )
                    except (OSError, subprocess.TimeoutExpired) as exc:
                        row.update(error=type(exc).__name__)
        return rows
    name = ident(a.name)
    if a.action == "register" or name in custom:
        if name in TOOLS:
            raise ValueError("Reserved name")
        if a.action == "inspect":
            return {"name": name, "path": custom[name], "mode": "inventory only"}
        approval(a)
        if a.action == "register":
            path = a.path.resolve(strict=True)
            if not path.is_file() or name in custom:
                raise ValueError("Invalid path or name already in use")
            custom[name] = str(path)
        elif a.action == "remove":
            del custom[name]
        else:
            raise ValueError("Manual management for external records")
        replace(safe(a.home, "tools.json"), json.dumps(custom).encode())
        return custom
    if name not in TOOLS:
        raise ValueError(f"Unknown tool {name}")
    spec = manifest(name)
    if a.action == "inspect":
        return spec
    approval(a)
    argv = spec[a.action]
    if not argv or not (manager := locate(argv[0])):
        raise ValueError("Install the package manager or check " + spec["source"])
    with tempfile.TemporaryDirectory() as cwd:
        r = subprocess.run(
            [manager, *argv[1:]],
            cwd=cwd,
            check=False,
            capture_output=True,
            timeout=1200,
        )
    if r.returncode:
        raise ValueError(f"Exit code {r.returncode}. Check the package manager by running {' '.join(argv)}")
    return {"command": argv, "path": locate(name), "exit_code": r.returncode}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def probe(name: str) -> dict:
    url, env, field = ENDPOINTS[name]
    headers = {"Accept": "application/json", "User-Agent": "Brilliant"}
    if env:
        token = os.getenv(env)
        if not token:
            return {"connected": False, "error": f"Missing environment variable {env}"}
        if name == "n8n":
            headers["X-N8N-API-KEY"] = token
        else:
            headers["Authorization"] = "Bearer " + token
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    try:
        with opener.open(urllib.request.Request(url, headers=headers), timeout=6) as r:
            data = json.loads(r.read(2_000_000))
            if isinstance(data, dict) and field in data:
                return {"connected": True, "status": r.status}
            return {"connected": False, "error": "Unexpected response format"}
    except HTTPError as exc:
        return {"connected": False, "status": exc.code}
    except (URLError, OSError, ValueError, UnicodeError) as exc:
        return {"connected": False, "error": type(exc).__name__}


def integrations(a: argparse.Namespace) -> object:
    path = safe(a.home, "integrations.json")
    enabled = (
        set(json.loads(path.read_text(encoding="utf8"))) if path.exists() else set()
    )
    if a.action == "list":
        return {
            name: {
                "enabled": name in enabled,
                "endpoint": url,
                "credential": env or None,
                "ready": not env or bool(os.getenv(env)),
            }
            for name, (url, env, _) in ENDPOINTS.items()
        }
    approval(a)
    if a.action == "disconnect":
        enabled.discard(a.name)
        result = {"connected": False}
    else:
        result = probe(a.name)
        if a.action == "test" or not result["connected"]:
            return result
        enabled.add(a.name)
    replace(path, json.dumps(sorted(enabled)).encode())
    return result
