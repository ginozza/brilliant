"""Command routing and audit boundary."""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
import uuid
from pathlib import Path

from filelock import FileLock

from . import __version__, recovery, skills, work
from .core import (
    approval,
    catalog,
    check,
    empty,
    ident,
    linked,
    now,
    provision,
    read,
    resolve,
    safe_note,
    save,
    validate,
)


def parser():
    root = argparse.ArgumentParser(
        prog="brilliant",
        description="Brilliant · Local profiles, projects, and specialists",
        allow_abbrev=False,
    )
    root.add_argument("--version", action="version", version=__version__)
    root.add_argument(
        "--home",
        type=Path,
        default=Path(os.getenv("BRILLIANT_HOME", str(Path.home() / ".brilliant"))),
    )
    root.add_argument(
        "--approve", action="store_true", help="Authorize the requested operation"
    )
    root.add_argument("--json", action="store_true", help="Emit compact JSON")
    sub = root.add_subparsers(dest="group", required=True)
    recall = sub.add_parser(
        "recall", help="Retrieve Brilliant context for a task"
    )
    recall.add_argument("query")
    focus = sub.add_parser(
        "focus", help="Compact map of relevant files and symbols"
    )
    focus.add_argument("query")
    focus.add_argument("--root", default=Path.cwd(), type=Path)
    stats = sub.add_parser("tokens", help="Context estimates and observed usage")
    stats.add_argument("action", choices=["report","today","clear"],nargs="?",default="report")
    stats.add_argument("--days",type=int,default=30)
    stats.add_argument("--client",choices=["codex","claude","antigravity","copilot"])
    select = stats.add_mutually_exclusive_group()
    select.add_argument("--root",type=Path,default=Path.cwd())
    select.add_argument("--all-projects",action="store_true")
    handoff = sub.add_parser("continuity", help="Resume work across clients in this project")
    handoff.add_argument("action", choices=["status", "latest", "search", "save", "clear"])
    handoff.add_argument("query", nargs="?")
    handoff.add_argument("--root", type=Path, default=Path.cwd())
    index = sub.add_parser("index", help="Vector index for the current project")
    index.add_argument("action", choices=["sync", "search", "watch", "status"])
    index.add_argument("query", nargs="?")
    index.add_argument("--root", type=Path, default=Path.cwd())

    def group(name, desc):
        return sub.add_parser(name, help=desc).add_subparsers(
            dest="action", required=True
        )

    def command(parent, action, *args):
        p = parent.add_parser(action)
        for arg in args:
            p.add_argument(arg)
        return p

    for op, label in {
        "init": "Initialize workspace",
        "install": "Add a selection of profiles",
    }.items():
        p = sub.add_parser(op, help=label)
        p.add_argument(
            "--level",
            choices=["minimal", "standard", "full", "custom"],
            default="standard",
        )
        p.add_argument("--profiles", nargs="+")
    for op, desc in {
        "status": "Current status",
        "doctor": "Validate installation and tools",
        "diagnostics": "System diagnostics",
        "logs": "Recent events",
        "update": "Update installed profiles",
        "repair": "Restore built-in skills",
        "uninstall": "Remove data while keeping the previous directory",
    }.items():
        sub.add_parser(op, help=desc)
    for op in ("export", "import"):
        command(sub, op, "file")
    b = group("backup", "Create and restore encrypted backups")
    for op in ("create", "restore"):
        command(b, op, "file")
    c = group("config", "Workspace preferences")
    command(c, "show")
    command(c, "validate")
    command(c, "set", "key", "value")
    models = group("models", "Optional local model Qwen2.5 0.5B")
    for action in ("status", "fetch"):
        command(models, action)
    p = group("profiles", "Manage workspaces")
    command(p, "list")
    for op in ("install", "enable", "disable", "remove", "inspect"):
        command(p, op, "name")
    command(p, "register", "name", "manifest")
    ag = group("agents", "Specialists and delegation")
    command(ag, "list")
    command(ag, "inspect", "name")
    command(ag, "register", "name", "manifest")
    command(ag, "remove", "name")
    sk = group("skills", "Inspect and install skills")
    for op in ("list", "validate"):
        command(sk, op).set_defaults(value=None)
    for op in ("search", "install", "remove", "update", "scan", "create"):
        p = command(sk, op, "value")
        if op in ("install", "update"):
            p.add_argument("--sha256")
        if op == "create":
            p.add_argument("--description", required=True)
            p.add_argument("--body", required=True)
    projects = group("projects", "Workspaces and templates")
    command(projects, "list")
    command(projects, "inspect", "name")
    command(projects, "status", "name").add_argument(
        "status", choices=["active", "paused", "archived"]
    )
    p = command(projects, "create", "name")
    p.add_argument("--type", choices=list(work.TEMPLATES), default="software")
    p.add_argument("--description", required=True)
    p.add_argument("--instructions")
    p.add_argument("--profiles", nargs="+")
    m = group("memory", "Explicit notes with source and version")
    for op in ("list", "search", "add", "edit", "delete"):
        p = command(m, op)
        p.set_defaults(query="", id=None)
        p.add_argument("--scope", default="global")
        if op == "search":
            p.add_argument("query")
        if op in ("edit", "delete"):
            p.add_argument("id")
        if op == "edit":
            p.add_argument("--version", type=int, required=True)
        if op in ("add", "edit"):
            p.add_argument("text")
            p.add_argument("--source", required=True)
    w = group("workflows", "Guides, Ollama execution, and history")
    command(w, "list")
    command(w, "history")
    command(w, "map").add_argument("directory", type=Path)
    for target, op in [(w, "run"), (ag, "ask")]:
        p = command(target, op, "name")
        p.add_argument("--project", required=True)
        p.add_argument("--brief", required=True)
        p.add_argument("--skill", action="append", default=[])
        p.add_argument("--repo", type=Path)
        p.add_argument(
            "--source",
            type=int,
            action="append",
            default=[],
            help="Source ID from the project notebook",
        )
        p.add_argument(
            "--infer", action="store_true", help="Use the local model with --approve"
        )
    from . import domains, ecosystem, studio

    for module in (domains, ecosystem, studio):
        module.register(sub)
    return root


def dispatch(a):
    home = a.home
    group = a.group
    op = getattr(a, "action", None)
    if group == "import" or group == "backup" and op == "restore":
        return recovery.restore(a)
    if group == "uninstall":
        approval(a)
        return {"previous": str(recovery.retire(home))}
    if group in ("init", "install") and not (home / "state.json").exists():
        check(not any(home.iterdir()), "Select an empty directory for Brilliant")
        save(home, empty())
    if group == "tokens":
        from . import tokens
        root = None
        if not a.all_projects:
            try:
                from .project_index import root_for
            except ImportError as exc:
                raise ValueError("Install the bridge extra for per-project reports") from exc
            root = root_for(a.root.absolute())
            check(root,"Select an enabled project root")
        if op == "clear":
            approval(a)
            check(root and not a.client and a.days==30,"Clear supports one entire project only")
            return tokens.clear(root)
        return tokens.report(root,a.client,1 if op=="today" else a.days)
    if group == "continuity":
        from . import continuity
        try:
            from .project_index import root_for
        except ImportError as exc:
            raise ValueError("Install the bridge extra for project continuity") from exc
        if op == "clear":
            approval(a)
        root = root_for(a.root.absolute())
        check(root, "Select an enabled project root")
        return continuity.command(root, op, a.query)
    if group == "index":
        from .project_index import activate, folder, refresh, root_for, search

        root = root_for(a.root.absolute())
        check(root, "Requires a project with a manifest, .git, or .brilliant-root")
        if a.action == "search":
            check(a.query, "Provide a search query")
            return search(root, a.query)
        if a.action == "watch":
            activate(root)
        if a.action == "sync":
            return refresh(root)
        status = folder(root) / "status.json"
        return {
            "root": str(root),
            "last_sync": json.loads(status.read_text("utf8"))
            if status.exists()
            else None,
        }
    if group == "focus":
        from .retrieval import focus

        output = focus(a.root, a.query)
        try:
            from .project_index import activate, root_for, search

            root = root_for(a.root.absolute())
            if root:
                activate(root)
                matches = search(root, a.query, sync=False, excerpt=False)
                output += "\nE5: " + json.dumps(matches, ensure_ascii=False)
        except Exception:
            pass
        return output
    s = read(home)
    if hasattr(a, "handler"):
        return a.handler(a)
    if group == "recall":
        from .retrieval import recall

        return recall(home, a.query)
    if group == "skills":
        return skills.run(a)
    if group == "models":
        from .models import manage

        return manage(a)
    if group in ("export", "backup"):
        approval(a)
        return recovery.create(home, Path(a.file))
    if group == "logs":
        path = home / "events.jsonl"
        return (
            [json.loads(line) for line in path.read_text("utf8").splitlines()[-50:]]
            if path.exists()
            else []
        )
    ps, agents, flows = catalog(s)
    if group in ("install", "init"):
        names = (
            a.profiles
            or {
                "minimal": [],
                "standard": ["engineering", "research-lab", "productivity"],
                "full": list(ps),
                "custom": None,
            }[a.level]
        )
        check(names is not None, "Pass --profiles for custom installation")
        active = resolve(ps, s["active"] + names)
        provision(home, s, ps, names)
        s["active"] = active
        result = dict(home=str(home), active=active)
    elif group in ("update", "repair"):
        provision(home, s, ps, s["installed"], True)
        s["version"] = __version__
        result = validate(home, s)
    elif group in ("doctor", "diagnostics", "status"):
        info = dict(
            version=__version__,
            home=str(home),
            active=s["active"],
            installed=s["installed"],
            projects=list(s["projects"]),
            skills=list(s["skills"]),
            model=os.getenv("BRILLIANT_MODEL") or s["config"]["model"] or None,
        )
        if group != "status":
            from .ecosystem import health

            info.update(
                **(validate(home, s) | {"skills": list(s["skills"])}),
                platform=platform.platform(),
                python=platform.python_version(),
                tools=health(home),
                failed_runs=[r["id"] for r in s["runs"] if r["status"] != "ok"],
            )
        return info
    elif group == "config":
        if op == "validate":
            return validate(home, s)
        if op == "show":
            return s["config"]
        check(a.key in s["config"], "Unknown preference")
        s["config"][a.key] = (
            int(a.value) if a.key == "context_limit" else safe_note(a.value)
        )
        result = s["config"]
    elif group == "profiles":
        if op == "list":
            return {
                k: dict(
                    description=p["description"],
                    installed=k in s["installed"],
                    active=k in s["active"],
                )
                for k, p in ps.items()
            }
        name = ident(a.name)
        if op == "inspect":
            return ps[name]
        if op == "register":
            check(name not in ps, "Profile already exists")
            s["profiles"][name] = json.loads(Path(a.manifest).read_text("utf-8-sig"))
            resolve(catalog(s)[0], [name])
        elif op == "install":
            provision(home, s, ps, [name])
        elif op == "enable":
            check(name in s["installed"], "Install the profile first")
            s["active"] = resolve(ps, s["active"] + [name])
        elif op == "disable":
            s["active"].remove(name)
        elif op == "remove":
            approval(a)
            s["installed"].remove(name)
            if name in s["active"]:
                s["active"].remove(name)
            s["skills"].pop(name)
            validate(home, s)
            path = home / "retired" / uuid.uuid4().hex
            path.parent.mkdir(exist_ok=True)
            (home / "skills" / name).rename(path)
        result = dict(profile=name, installed=s["installed"], active=s["active"])
    elif group == "agents" and op != "ask":
        if op == "list":
            return {
                k: v["profile"]
                for k, v in agents.items()
                if v["profile"] in s["installed"]
            }
        name = ident(a.name)
        if op == "inspect":
            return agents[name]
        if op == "register":
            data = json.loads(Path(a.manifest).read_text("utf-8-sig"))
            base = next(iter(ps[data["profile"]]["agents"].values())).copy()
            base.update(
                role=safe_note(data["role"]),
                objective=safe_note(data["objective"]),
                model=data.get("model", "inherit"),
            )
            check(name not in agents, "Agent already exists")
            s["agents"][name] = base
        else:
            approval(a)
            s["agents"].pop(name)
        result = {"agent": name, "action": op}
    elif group == "projects":
        result = work.project(a, s, ps)
    elif group == "memory":
        result = work.memory(a, s)
    else:
        return work.execute(a, s, ps, agents, flows)
    validate(home, s)
    save(home, s)
    return result


def invoke(a):
    # The index uses its own per-root writer lock and never mutates global state.
    if a.group in {"index", "focus", "continuity", "tokens"}:
        return dispatch(a)
    home = a.home.expanduser().absolute()
    check(not home.is_symlink(), "Redirected directory")
    home = home.resolve()
    check(
        home.parent != home
        and home != Path.home()
        and not Path.cwd().resolve().is_relative_to(home),
        "Use a dedicated directory",
    )
    a.home = home
    home.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(home) + ".lock", timeout=10):
        home.mkdir(mode=0o700, exist_ok=True)
        check(not linked(home), "Redirected directory")
        for item in home.iterdir():
            check(not linked(item), "Symlink inside private directory")
        t = time.monotonic()
        event = dict(
            at=now(),
            command=a.group,
            operation=getattr(
                a, "operation", getattr(a, "studio_action", getattr(a, "action", None))
            ),
            approved=a.approve,
        )
        try:
            value = dispatch(a)
            event["status"] = "ok"
            return value
        except Exception as exc:
            event.update(status="error", error=type(exc).__name__)
            raise
        finally:
            if (home / "state.json").is_file():
                event["ms"] = round((time.monotonic() - t) * 1000, 2)
                with (home / "events.jsonl").open("a", encoding="utf8") as stream:
                    stream.write(json.dumps(event) + "\n")


def display(a, value):
    if a.json:
        return json.dumps(value, ensure_ascii=False, default=str)
    if a.group in {"recall", "focus"}:
        return value
    if a.group in ("status", "doctor", "diagnostics"):
        lines = [
            f"Brilliant  {value['version']}   ·   {value['home']}",
            "Active profiles     " + (", ".join(value["active"]) or "none"),
            "Projects            " + (", ".join(value["projects"]) or "none"),
            "Model               " + (value["model"] or "not configured"),
        ]
        if "tools" in value:
            lines.append(
                f"Valid environment   {value['profiles']} available profiles, {value['agents']} specialists, {value['flows']} workflows"
            )
            for present, label in [
                (True, "Detected"),
                (False, "Optional missing"),
            ]:
                lines.append(
                    f"{label:<20}"
                    + (
                        ", ".join(
                            t["name"]
                            for t in value["tools"]
                            if bool(t["path"]) == present
                        )
                        or "none"
                    )
                )
            if value["failed_runs"]:
                lines.append("Check runs          " + ", ".join(value["failed_runs"]))
        return "\n".join(lines)
    if getattr(a, "action", None) == "list" and a.group in {
        "profiles",
        "agents",
        "skills",
        "projects",
        "workflows",
    }:
        rows = []
        for key, item in value.items():
            if a.group == "profiles":
                status = (
                    "active"
                    if item["active"]
                    else "installed"
                    if item["installed"]
                    else "available"
                )
                item = f"{status:<12} {item['description']}"
            elif a.group == "skills":
                item = item["description"]
            elif a.group == "workflows":
                item = f"{item['profile']:<18} {item['objective']}"
            rows.append(f"{key:<26} {item}")
        return "\n".join(rows) or "No records"
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def main(argv=None):
    a = parser().parse_args(argv)
    try:
        value = invoke(a)
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        print(
            json.dumps({"error": error}) if a.json else "Brilliant · " + error,
            file=sys.stdout if a.json else sys.stderr,
        )
        return 1
    output = display(a, value)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(
        "".join(
            c
            for c in output
            if c in "\n\t" or (ord(c) >= 32 and not 127 <= ord(c) <= 159)
        )
    )
    return 0
