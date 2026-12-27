from pathlib import Path
from runpy import run_path

import pytest

script = Path(__file__).resolve().parents[1] / "scripts" / "verify_clients.py"
matches = run_path(str(script))["is_brilliant_hook"]
command = "C:/Brilliant/bridge/Scripts/python.exe -I -m brilliant.hook codex"
hook = {
    "source": "user",
    "eventName": "userPromptSubmit",
    "async": False,
    "command": command,
}


def test_identifies_hook_even_when_disabled_or_untrusted():
    assert matches(dict(hook, enabled=False, trustStatus="untrusted"))


@pytest.mark.parametrize(
    "change",
    [
        {"source": "project"},
        {"eventName": "stop"},
        {"async": True},
        {"command": None, "description": command},
        {"command": "echo " + command},
        {"command": command + " --other"},
    ],
)
def test_ignores_unrelated_hooks(change):
    assert not matches(hook | change)
