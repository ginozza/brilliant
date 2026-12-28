"""Inspect before trust. Never import code from skill bundles."""

import json
import re
import shutil
import tempfile
import urllib.request
import uuid
from pathlib import Path

import yaml
from packaging.specifiers import SpecifierSet
from packaging.version import Version

from .core import (
    approval,
    atomic,
    catalog,
    check,
    digest,
    ident,
    read,
    save,
    validate,
    verify,
)
from .ui_skills import REGISTRY as UI_SKILLS

REGISTRY = {
    **UI_SKILLS,
    "obsidian-markdown": {
        "description": "Obsidian Markdown, properties, and internal links",
        "source": "github:kepano/obsidian-skills@43d0e1faa2c671b07264cfd5e2406d6f5745eba5/plugins/obsidian/skills/obsidian-markdown",
        "sha256": "49caa7284c162438c02fd79d4015944df29d847623539ed95c79cbb35bc355e9",
        "license": "MIT (repository root)",
    }
}


def inspect(folder: Path):
    checksum = digest(folder)
    doc = (folder / "SKILL.md").read_text("utf-8-sig")
    match = re.fullmatch(r"---\n(.{1,16000}?)\n---\n(.+)", doc, re.S)
    check(
        match and match[2].strip(),
        "SKILL.md must include YAML frontmatter and instructions",
    )
    data = yaml.safe_load(match[1])
    name = ident(data["name"])
    check(
        isinstance(data["description"], str)
        and 0 < len(data["description"].strip()) <= 1024,
        "Invalid description",
    )
    meta = data.get("metadata", {})
    version = str(meta.get("version", "0.0.0"))
    Version(version)
    deps = json.loads(meta.get("requires", "{}"))
    for dep, spec in deps.items():
        ident(dep)
        SpecifierSet(spec)
    warnings = []
    for f in folder.rglob("*"):
        if f.is_dir():
            continue
        check(
            f.name.lower() not in {".env", ".git", "id_rsa"}
            and f.suffix not in {".pem", ".key"},
            "Private file",
        )
        if f.suffix.lower() not in {
            ".md",
            ".txt",
            ".json",
            ".png",
            ".jpg",
            ".yaml",
            ".csv",
        } or re.search(
            rb"(?i)ignore previous|curl |powershell|subprocess|os\.system|eval\(|BEGIN .*PRIVATE KEY",
            f.read_bytes(),
        ):
            warnings.append(f.relative_to(folder).as_posix())
    return dict(
        name=name,
        description=data["description"],
        version=version,
        license=data.get("license", "unknown"),
        compatibility=data.get("compatibility", "unspecified"),
        sha256=checksum,
        dependencies=deps,
        review=warnings,
    )


def download(url, limit):
    with urllib.request.urlopen(url, timeout=25) as r:
        data = r.read(limit + 1)
        check(len(data) <= limit, "Resource too large")
        return data


def fetch(source, temp):
    if not source.startswith("github:"):
        path = Path(source).resolve()
        digest(path)
        check(
            not temp.is_relative_to(path),
            "Skill contains the installation directory",
        )
        shutil.copytree(path, temp, symlinks=True)
        return str(path)
    m = re.fullmatch(r"github:([\w.-]+/[\w.-]+)@([0-9a-f]{40})/([\w./-]+)", source)
    check(m, "Use github:owner/repo@FULL_SHA/path")
    repo, ref, folder = m.groups()
    tree = json.loads(
        download(
            f"https://api.github.com/repos/{repo}/git/trees/{ref}?recursive=1", 8000000
        )
    )
    check(not tree["truncated"], "Incomplete tree")
    total = count = 0
    for obj in tree["tree"]:
        path = obj["path"]
        if not path.startswith(folder + "/") or obj["type"] == "tree":
            continue
        rel = path[len(folder) + 1 :]
        check(
            obj["mode"] in ["100644", "100755"]
            and all(
                re.fullmatch(r"[\w.-]+", x)
                and not x.endswith(".")
                and not x.startswith(".")
                for x in rel.split("/")
            ),
            "Unsupported path",
        )
        count += 1
        total += obj["size"]
        check(total <= 32000000 and count <= 200, "Package too large")
        target = temp / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as f:
            f.write(
                download(
                    f"https://raw.githubusercontent.com/{repo}/{ref}/{path}",
                    obj["size"],
                )
            )
    return source


def run(a):
    s = read(a.home)
    entries = s["skills"]
    if a.action in ("list", "search"):
        items = (
            REGISTRY
            | {
                k: dict(description=p["description"], source="available")
                for k, p in catalog(s)[0].items()
            }
            | entries
        )
        return {
            k: v
            for k, v in items.items()
            if (a.value or "").lower() in (k + " " + v["description"]).lower()
        }
    if a.action == "validate":
        validate(a.home, s)
        return {k: inspect(a.home / "skills" / k) for k in entries}
    if a.action == "create":
        directory = Path(a.value)
        name = ident(directory.name)
        directory.mkdir(parents=True)
        atomic(
            directory / "SKILL.md",
            f"---\nname: {name}\ndescription: {json.dumps(a.description, ensure_ascii=False)}\nmetadata:\n  version: '1.0.0'\n---\n\n{a.body}\n",
        )
        return inspect(directory)
    if a.action == "remove":
        approval(a)
        name = ident(a.value)
        check(
            name not in s["installed"],
            "Manage built-in skills via profiles remove",
        )
        entries.pop(name)
        validate(a.home, s)
        archive = a.home / "retired" / uuid.uuid4().hex
        archive.parent.mkdir(exist_ok=True)
        (a.home / "skills" / name).rename(archive)
        save(a.home, s)
        return {"archived": str(archive)}
    if a.action == "install" and a.value in catalog(s)[0]:
        from .core import provision

        provision(a.home, s, catalog(s)[0], [a.value])
        validate(a.home, s)
        save(a.home, s)
        return entries[a.value]
    with tempfile.TemporaryDirectory(dir=a.home) as tmp:
        folder = Path(tmp) / "bundle"
        pin = REGISTRY.get(a.value)
        source = fetch(pin["source"] if pin else a.value, folder)
        item = inspect(folder)
        # Keep a reproducible upstream source for a locally staged, verified package.
        staged = UI_SKILLS.get(item["name"])
        if not pin and staged and staged["sha256"] == item["sha256"]:
            source = staged["source"]
            item["license"] = staged["license"]
        if pin:
            check(
                item["sha256"] == pin["sha256"] and item["name"] == a.value,
                "Package does not match registry",
            )
            item["license"] = pin["license"]
        if a.action == "scan":
            return item
        approval(a)
        check(
            (pin and not a.sha256) or a.sha256 == item["sha256"],
            "Review skills scan and provide --sha256",
        )
        name = item.pop("name")
        check(name not in catalog(s)[0], "Reserved name")
        check(name not in item["dependencies"], "Self-dependency")
        target = a.home / "skills" / name
        if a.action == "update":
            previous = verify(a.home, name)
            check(
                Version(previous["version"]) <= Version(item["version"]),
                "Older version",
            )
        else:
            check(not target.exists() and name not in entries, "Already exists")
        entries[name] = dict(item, source=source)
        visiting = set()

        def visit(k):
            check(k not in visiting, "Circular dependency")
            visiting.add(k)
            for dep, spec in entries[k]["dependencies"].items():
                check(
                    dep in entries
                    and Version(entries[dep]["version"]) in SpecifierSet(spec),
                    f"Install {dep}{spec} first",
                )
                visit(dep)
            visiting.remove(k)

        visit(name)
        target.parent.mkdir(exist_ok=True)
        old = Path(tmp) / "old"
        if target.exists():
            target.rename(old)
        try:
            folder.rename(target)
            validate(a.home, s)
            save(a.home, s)
        except Exception:
            if target.exists():
                target.rename(folder)
            if old.exists():
                old.rename(target)
            raise
        return entries[name]
