import argparse
import json
import os
import shutil
import wave
from pathlib import Path

import pytest

from brilliant.studio import register
from brilliant.studio.render import run, timeline


def studio(*args):
    parser = argparse.ArgumentParser()
    parser.add_argument("--approve", action="store_true")
    register(parser.add_subparsers())
    args = parser.parse_args(list(map(str, args)))
    return args.handler(args)


@pytest.fixture
def project(tmp_path):
    root = tmp_path / "Film review"
    studio("studio", "new", root, "--brief", "50% complete | What’s next?")
    manifest = root / "studio.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    for scene in data["scenes"]:
        scene["seconds"] = 1
    data.update(width=360, height=640, fps=24)
    manifest.write_text(json.dumps(data), encoding="utf-8")
    return root


def test_studio_access(project):
    with pytest.raises(PermissionError):
        studio("studio", "generate", "unused")
    with pytest.raises(PermissionError):
        studio("studio", "render", project, "--engine", "remotion")
    with pytest.raises(ValueError):
        studio("studio", "new", project.parent / "empty", "--brief", " ")
    assert timeline(project)["scenes"][1]["start"] == 24
    draft = studio("studio", "prepare", project)
    assert "50%" in Path(draft["draft"]).read_text(encoding="utf-8")
    manifest = project / "studio.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    data["scenes"][0]["asset"] = "../private.jpg"
    manifest.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError):
        timeline(project)


def test_studio_stats(tmp_path):
    file = tmp_path / "stats.csv"
    file.write_text("views,likes,shares\n100,6,2\n100,10,2\n")
    assert studio("studio", "stats", file)["interactions_per_view"] == 0.1


@pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="missing FFmpeg"
)
def test_studio_local_render(project):
    voice = project.parent / "test.wav"
    with wave.open(str(voice), "wb") as f:
        f.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        f.writeframes(bytes(32000))
    caption = project.parent / "title.srt"
    caption.write_text("1\n00:00:00,100 --> 00:00:01,600\nNarration\n")
    photo = project.parent / "photo.png"
    run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=blue:s=320x240",
            "-frames:v",
            "1",
            photo,
        ],
        project.parent,
    )
    studio("studio", "import", project, photo, "--scene", 1)
    for file in (voice, caption):
        studio("studio", "import", project, file)
    result = studio("studio", "render", project)
    assert result["audio"] and result["height"] == 640
    assert abs(studio("studio", "check", result["file"])["seconds"] - 2) < 0.2


@pytest.mark.skipif(
    os.getenv("BRILLIANT_TEST_REMOTION") != "1",
    reason="opt in with BRILLIANT_TEST_REMOTION=1 after studio setup",
)
def test_studio_remotion(project):
    result = studio("--approve", "studio", "render", project, "--engine", "remotion")
    assert result["engine"] == "remotion" and result["width"] == 360
    assert abs(result["seconds"] - 2) < 0.2


@pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="missing FFmpeg"
)
def test_studio_frames(project):
    folder = project.parent / "frames"
    folder.mkdir()
    with pytest.raises(PermissionError):
        studio("studio", "produce", project, "motion-canvas", folder)
    run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=blue:s=320x240",
            "-frames:v",
            "4",
            folder / "%05d.png",
        ],
        folder,
    )
    studio(
        "--approve", "studio", "produce", project, "motion-canvas", folder, "--scene", 2
    )
    assert timeline(project)["scenes"][1]["asset"].endswith(".mp4")


@pytest.mark.skipif(
    not os.getenv("BRILLIANT_MEDIA_PYTHON"),
    reason="isolated media Python not configured",
)
@pytest.mark.parametrize(
    ("engine", "script"),
    [
        (
            "moviepy",
            "from moviepy import ColorClip\nColorClip((320,240),color=(32,46,58),duration=1).write_videofile('clip.mp4',fps=24,codec='libx264')",
        ),
        (
            "manim",
            "from manim import Scene, Circle, Create\nclass BrilliantScene(Scene):\n    def construct(self):\n        self.play(Create(Circle()))",
        ),
    ],
)
def test_studio_python_media(project, engine, script):
    src = project.parent / "input.py"
    src.write_text(script)
    studio("--approve", "studio", "produce", project, engine, src, "--scene", 1)
    assert timeline(project)["scenes"][0]["asset"].endswith(".mp4")
