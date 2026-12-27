"""Optional native scene generators. Run only reviewed input with approval."""

from __future__ import annotations

import os
import re
import shutil
import sys
import uuid
from pathlib import Path

from .render import run, validate


def frames(source: Path, work: Path, fps: int, output: Path) -> None:
    # Motion Canvas exports numbered PNG sequences. Normalize digits and ordering.
    files = []
    if not source.is_dir():
        raise ValueError("Select the folder of numbered PNGs")
    for path in source.iterdir():
        match = re.fullmatch(r".*?(\d+)\.png", path.name, re.IGNORECASE)
        if match and path.is_file() and not path.is_symlink():
            files.append((int(match[1]), path))
    files.sort()
    if not files or any(n != files[0][0] + i for i, (n, _) in enumerate(files)):
        raise ValueError("Supply a single unbroken sequence of numbered PNGs")
    for i, (_, path) in enumerate(files):
        shutil.copyfile(path, work / f"frame{i:08}.png")
    run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-framerate",
            str(fps),
            "-i",
            "frame%08d.png",
            "-vf",
            "pad=ceil(iw/2)*2:ceil(ih/2)*2",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            output,
        ],
        work,
    )


def produce(engine: str, source: Path, work: Path, fps: int) -> Path:
    source = source.resolve(strict=True)
    output = work / "clip.mp4"
    if engine == "blender":
        if source.suffix.lower() != ".blend":
            raise ValueError("Select a .blend scene")
        run(
            [
                "blender",
                "--background",
                "--disable-autoexec",
                source,
                "-o",
                work / "shot########",
                "-F",
                "PNG",
                "-a",
            ],
            work,
            clean=True,
        )
        frames(work, work, fps, output)
    elif engine == "motion-canvas":
        frames(source, work, fps, output)
    else:
        if source.suffix.lower() != ".py":
            raise ValueError("Select a reviewed scene script")
        shutil.copyfile(source, work / "scene.py")
        interpreter = os.environ.get("BRILLIANT_MEDIA_PYTHON", sys.executable)
        if engine == "moviepy":
            run([interpreter, "-I", "scene.py"], work, clean=True)
        elif engine == "manim":
            run(
                [
                    interpreter,
                    "-I",
                    "-m",
                    "manim",
                    "-qm",
                    "--format=mp4",
                    "--media_dir",
                    "media",
                    "scene.py",
                    "BrilliantScene",
                ],
                work,
                clean=True,
            )
            matches = list((work / "media").rglob("BrilliantScene.mp4"))
            if len(matches) != 1:
                raise ValueError("Expected one Manim class named BrilliantScene")
            output = matches[0]
        else:
            raise ValueError("Unknown engine")
    if output.is_symlink() or not output.resolve().is_relative_to(work):
        raise ValueError("Refusing external output path")
    validate(output)
    dest = work / (uuid.uuid4().hex[:10] + ".mp4")
    output.rename(dest)
    return dest
