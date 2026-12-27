import argparse
import json
import tomllib

import pytest

from brilliant.core import catalog, empty, provision, save
from brilliant.ecosystem import providers, register
from brilliant.ecosystem.adapters import safe
from brilliant.ecosystem.registry import TOOLS, manifest, probe


@pytest.fixture
def cli(tmp_path):
    home = tmp_path / "home"
    state = empty()
    provision(home, state, catalog(state)[0], ["engineering"])
    save(home, state)
    parser = argparse.ArgumentParser()
    parser.add_argument("--approve", action="store_true")
    register(parser.add_subparsers())

    def invoke(*args):
        a = parser.parse_args([str(x) for x in args])
        a.home = home
        return a.handler(a)

    return invoke


@pytest.mark.parametrize("provider", providers)
def test_export_lifecycle(cli, provider, tmp_path):
    entry = providers[provider]
    target = tmp_path / "project"
    target.mkdir()
    flags = ["--mcp"] if entry.mcp else []
    if provider == "claude":
        flags.append("--hook")
    params = [provider, target, "--skill", "engineering", *flags]
    plan = cli("adapters", "plan", *params)
    assert plan["changes"] and not list(target.iterdir())
    with pytest.raises(PermissionError):
        cli("adapters", "sync", *params)
    cli("--approve", "adapters", "sync", *params)
    assert not cli("--approve", "adapters", "sync", *params)["changes"]
    assert cli("adapters", "validate", *params)["valid"]
    assert (target / entry.skills / "engineering" / "SKILL.md").is_file()
    if entry.mcp:
        text = (target / entry.mcp).read_text()
        assert tomllib.loads(text) if provider == "codex" else json.loads(text)
    cli("--approve", "adapters", "sync", provider, target)
    cli("--approve", "adapters", "rollback", provider, target)
    assert cli("adapters", "validate", *params)["valid"]
    cli("--approve", "adapters", "rollback", provider, target)
    assert not (target / entry.instructions).exists()


def test_conflicts(cli, tmp_path):
    path = tmp_path / "AGENTS.md"
    path.write_text("mine")
    with pytest.raises(ValueError, match="Conflictos"):
        cli("--approve", "adapters", "sync", "codex", tmp_path)
    assert path.read_text() == "mine"
    path.unlink()
    cli("--approve", "adapters", "sync", "codex", tmp_path)
    path.write_text("changed")
    with pytest.raises(ValueError, match="Conflictos"):
        cli("--approve", "adapters", "rollback", "codex", tmp_path)
    assert path.read_text() == "changed"


def test_tampering(cli, tmp_path):
    (tmp_path / "home/skills/engineering/SKILL.md").write_text("replaced")
    with pytest.raises(ValueError, match="Invalid integrity checksum"):
        cli(
            "--approve",
            "adapters",
            "sync",
            "claude",
            tmp_path,
            "--skill",
            "engineering",
        )
    with pytest.raises(ValueError):
        safe(tmp_path, "../oops")
    with pytest.raises(ValueError):
        cli("adapters", "plan", "generic", tmp_path, "--mcp")


def test_registry(cli, tmp_path, monkeypatch):
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    assert not probe("github")["connected"]
    with pytest.raises(ValueError, match="approve"):
        cli("integrations", "connect", "github")
    assert not cli("--approve", "integrations", "connect", "github")["connected"]
    assert not cli("integrations", "list")["github"]["enabled"]
    assert not cli("--approve", "integrations", "disconnect", "github")["connected"]
    for name in TOOLS:
        assert manifest(name)["license"]
    path = tmp_path / "user"
    path.write_text("private")
    cli("--approve", "tools", "register", "external", path)
    assert cli("tools", "inspect", "external")["path"] == str(path.resolve())
    assert cli("tools", "doctor")[-1]["name"] == "external"
    cli("--approve", "tools", "remove", "external")
    assert path.exists()
    with pytest.raises(ValueError, match="approve"):
        cli("tools", "remove", "ffmpeg")
