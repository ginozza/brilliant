import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from brilliant.cli import invoke, parser
from brilliant.core import catalog, empty, read, resolve, validate


@pytest.fixture
def app(tmp_path):
    cli = parser()

    def run(*args, home=tmp_path / "private"):
        return invoke(cli.parse_args(["--home", str(home), *map(str, args)]))

    run("init")
    return run


def test_cli(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "brilliant",
            "--home",
            str(tmp_path / "root"),
            "--json",
            "init",
            "--level",
            "minimal",
        ],
        capture_output=True,
        check=True,
    )
    assert json.loads(result.stdout)["active"] == []


def test_profiles(app, tmp_path):
    assert app("init") == app("init")
    app("install", "--level", "full")
    assert len(app("agents", "list")) == 40
    assert len(app("workflows", "list")) == 45
    assert len(app("skills", "validate")) == 10
    app("profiles", "disable", "engineering")
    app("profiles", "enable", "engineering")
    with pytest.raises(ValueError):
        app("profiles", "remove", "engineering")
    app("--approve", "profiles", "remove", "engineering")
    assert not app("profiles", "list")["engineering"]["active"]
    app("profiles", "install", "engineering")
    assert app("update")["valid"]
    home = tmp_path / "private"
    shutil.rmtree(home / "skills" / "engineering")
    assert app("repair")["valid"]
    assert app("doctor")["profiles"] == 10


def test_manifests(app, tmp_path):
    data = dict(
        description="Estadística",
        tools=[],
        steps=["Contrasta"],
        agents=["Statistician|Compute uncertainty"],
        flows=["estimate|0|Estimate uncertainty"],
        capabilities=["statistics"],
        dependencies={"engineering": ">=1"},
    )
    p = tmp_path / "profile.json"
    p.write_text(json.dumps(data))
    app("profiles", "register", "stats", p)
    app("profiles", "install", "stats")
    app("profiles", "enable", "stats")
    with pytest.raises(ValueError):
        app("profiles", "disable", "engineering")
    p.write_text(json.dumps(dict(role="Tutor", objective="Explain", profile="stats")))
    app("agents", "register", "tutor", p)
    assert app("agents", "inspect", "tutor")["permissions"] == ["read-context"]
    app("--approve", "agents", "remove", "tutor")
    assert "tutor" not in app("agents", "list")


def test_invalid_dependency():
    ps = catalog(empty())[0]
    for deps in [{"engineering": ""}, {"unknown": ""}, {"productivity": ">9"}]:
        ps["engineering"]["dependencies"] = deps
        with pytest.raises(ValueError):
            resolve(ps, ["engineering"])


def test_every_profile_runs(app):
    app("install", "--level", "full")
    for profile in app("profiles", "list"):
        app(
            "projects",
            "create",
            profile,
            "--description",
            "Prueba aislada",
            "--profiles",
            profile,
        )
    for name, flow in app("workflows", "list").items():
        args = [
            "workflows",
            "run",
            name,
            "--project",
            flow["profile"],
            "--brief",
            "Verificar procedimiento",
        ]
        if flow["profile"] == "personal-finance":
            with pytest.raises(ValueError):
                app(*args)
        result = app("--approve", *args)
        assert flow["objective"] in Path(result["path"]).read_text("utf8")
        assert [row["agent"] for row in result["run"]["steps"]] == flow["agents"]


def test_partial_context(app):
    app("projects", "create", "short", "--description", "Prueba")
    app("config", "set", "context_limit", "1000")
    result = app(
        "workflows", "run", "review", "--project", "short", "--brief", "Revisión"
    )
    assert result["run"]["status"] == "partial"
    assert result["run"]["context_chars"] == 1000


def test_model_cache(app, tmp_path, monkeypatch):
    from brilliant.models import URL

    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path / "user"))
    assert not app("models", "status")["available"]
    with pytest.raises(ValueError):
        app("models", "fetch")
    file = Path.home() / ".cache" / "brilliant" / URL.split("/")[-1]
    file.parent.mkdir(parents=True)
    file.write_bytes(b"invalid")
    with pytest.raises(ValueError):
        app("models", "status")


def test_public_cli_json(tmp_path):
    for operation in ("init", "doctor"):
        out = subprocess.check_output(
            [
                sys.executable,
                "-m",
                "brilliant",
                "--home",
                str(tmp_path / "root"),
                "--json",
                operation,
            ]
        )
    assert "engineering" in json.loads(out)["skills"]


def test_research_context(app):
    app("projects", "create", "lab", "--type", "research", "--description", "Estudio")
    for title in ["Fuente A", "Fuente B"]:
        app("research", "--space", "lab", "cite", title, title, "Resumen de prueba")
    app("research", "--space", "lab", "link", "1", "2", "contrasta")
    app("research", "cite", "origen", "ajena", "Otra fuente")
    result = app(
        "workflows",
        "run",
        "literature",
        "--project",
        "lab",
        "--brief",
        "Síntesis",
        "--source",
        "1",
    )
    report = Path(result["path"]).read_text("utf8")
    assert (
        "[1] contrasta [2]" in report and "Fuente A" in report and "ajena" not in report
    )


def test_interrupted_install(app, tmp_path):
    home = tmp_path / "private"
    state = read(home)
    from brilliant.core import provision

    provision(home, state, catalog(state)[0], ["automation"])
    app("profiles", "install", "automation")
    assert app("config", "validate")["valid"]


def test_isolation(app, tmp_path):
    for key in ["alpha", "beta"]:
        app("projects", "create", key, "--description", "Software")
        app(
            "memory",
            "add",
            key + " evidencia",
            "--scope",
            "project:" + key,
            "--source",
            "spec",
        )
    args = ["workflows", "run", "review", "--project", "alpha", "--brief", "evidencia"]
    result = app(*args)
    doc = Path(result["path"]).read_text("utf8")
    assert "alpha evidencia" in doc and "beta evidencia" not in doc
    assert result["run"]["mode"] == "guide"
    with pytest.raises(ValueError):
        app(*args, "--infer")
    with pytest.raises(ValueError):
        app("--approve", *args, "--infer")
    assert app("workflows", "history")[-1]["status"] == "error"
    with pytest.raises(ValueError):
        app("--approve", "profiles", "remove", "engineering")
    with pytest.raises(ValueError):
        app("memory", "add", "password=abc", "--source", "spec")
    assert "abc" not in (tmp_path / "private" / "events.jsonl").read_text()


def test_memory_conflict(app):
    key = app("memory", "add", "dato", "--source", "manual")["id"]
    edit = ["memory", "edit", key, "revisión", "--source", "reunión", "--version", "1"]
    assert app(*edit)["version"] == 2
    with pytest.raises(ValueError):
        app(*edit)
    with pytest.raises(ValueError):
        app("memory", "delete", key)
    app("--approve", "memory", "delete", key)
    assert app("memory", "list") == []


def test_skills(app, tmp_path):
    folder = tmp_path / "local-example"
    app(
        "skills",
        "create",
        folder,
        "--description",
        "Sample",
        "--body",
        "Check evidence.",
    )
    (folder / "script.py").write_text("raise RuntimeError")
    info = app("skills", "scan", folder)
    assert info["review"] == ["script.py"]
    with pytest.raises(ValueError):
        app("--approve", "skills", "install", folder, "--sha256", "bad")
    app("--approve", "skills", "install", folder, "--sha256", info["sha256"])
    app("--approve", "skills", "update", folder, "--sha256", info["sha256"])
    (tmp_path / "private" / "skills" / "local-example" / "script.py").write_text(
        "changed"
    )
    with pytest.raises(ValueError):
        app("skills", "validate")
    app("--approve", "skills", "remove", "local-example")


def test_migration(app, tmp_path, monkeypatch):
    monkeypatch.setenv("BRILLIANT_PASSPHRASE", "testing-backup-123")
    app("memory", "add", "private note", "--source", "self")
    file = tmp_path / "backup.brl"
    with pytest.raises(ValueError):
        app("backup", "create", file)
    app("--approve", "export", file)
    assert b"private note" not in file.read_bytes()
    fresh = tmp_path / "new"
    app("--approve", "import", file, home=fresh)
    assert app("memory", "list", home=fresh)[0]["text"] == "private note"
    old = app("--approve", "uninstall", home=fresh)["previous"]
    assert validate(Path(old), read(Path(old)))["valid"]
    data = bytearray(file.read_bytes())
    data[-1] ^= 1
    file.write_bytes(data)
    with pytest.raises(ValueError):
        app("--approve", "backup", "restore", file)
    assert app("config", "validate")["valid"]


def test_corrupt(app, tmp_path):
    home = tmp_path / "private"
    (home / "state.json").write_text("{")
    with pytest.raises(ValueError):
        app("init")
    assert (home / "state.json").read_text() == "{"


def test_skills_dependencies(app, tmp_path):
    folder = tmp_path / "complex"
    folder.mkdir()
    (folder / "SKILL.md").write_text("""---
name: complex
description: validate
metadata:
  requires: '{"engineering": ">9"}'
---
Example""")
    checksum = app("skills", "scan", folder)["sha256"]
    with pytest.raises(ValueError):
        app("--approve", "skills", "install", folder, "--sha256", checksum)
    assert app("skills", "search", "complex") == {}
