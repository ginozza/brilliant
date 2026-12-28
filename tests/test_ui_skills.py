import pytest

from brilliant.ui_skills import CUES, MANUAL, PINS, REGISTRY, recommend

PACK = {k: {"sha256": v} for k, v in PINS.items()}


def test_ui_registry():
    assert len(PINS) == 17
    assert set(CUES).isdisjoint(MANUAL)
    assert set(CUES) | MANUAL == set(REGISTRY)
    for key in PINS:
        assert recommend("/" + key, PACK) == key
        assert recommend("$" + key, {}) is None
        assert recommend("$" + key, {key: {"sha256": "changed"}}) is None
    for name in MANUAL:
        assert recommend(name, PACK) is None


@pytest.mark.parametrize(
    "query,expected",
    [
        ("Mejora las animaciones del botón", "improve-animations"),
        ("Revisa los saltos de diseño", "fix-layout-shift"),
        ("SwiftUI data model", "write-swift"),
        ("Build a swipe sheet with Expo", "animate-expo"),
        (
            "Edit video footage in FFmpeg, sync subtitles and audio to the cut at 00:00:05.",
            None,
        ),
        (
            "Remotion motion graphics animation, keyframes at frames 0 and 24, 24 fps",
            None,
        ),
    ],
)
def test_ui_suggestions(query, expected):
    assert recommend(query, PACK) == expected


@pytest.mark.parametrize(
    "skill,query,profile",
    [
        ("improve-animations", "Mejora las animaciones del botón", "design-studio"),
        ("write-swift", "Write a SwiftUI view", "engineering"),
    ],
)
def test_ui_workflow(tmp_path, monkeypatch, skill, query, profile):
    from brilliant import retrieval
    from brilliant.core import catalog, empty, provision, save

    state = empty()
    provision(
        tmp_path,
        state,
        catalog(state)[0],
        ["design-studio", "creator-studio", "engineering"],
    )
    save(tmp_path, state)
    monkeypatch.setattr(retrieval, "recommend", lambda *_: skill)
    original = retrieval.verify
    monkeypatch.setattr(
        retrieval,
        "verify",
        lambda root, name: None if name == skill else original(root, name),
    )
    answer = retrieval.recall(tmp_path, query)
    assert f"Client skill: {skill}" in answer
    assert f"Skill {profile}" in answer and "creator-studio" not in answer
