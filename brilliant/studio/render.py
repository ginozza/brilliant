"""Local timeline compiler and export checks. Text never becomes shell syntax."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import uuid
from pathlib import Path

HERE = Path(__file__).parent
LOCK = hashlib.sha256((HERE / "package-lock.json").read_bytes()).hexdigest()[:16]
CACHE = (
    Path(
        os.environ.get(
            "BRILLIANT_STUDIO_CACHE", Path.home() / ".cache" / "brilliant-studio"
        )
    ).resolve()
    / LOCK
)
CLI = CACHE / "node_modules/@remotion/cli/remotion-cli.js"
IMAGE = (".jpg", ".jpeg", ".png", ".webp")
MOVIE = (".mov", ".mp4", ".mkv", ".webm")
AUDIO = (".mp3", ".wav", ".m4a", ".aac", ".flac", ".aiff")
# Exclude playlists and nested formats for files received from other tools.
LOCAL_INPUT = [
    "-protocol_whitelist",
    "file",
    "-format_whitelist",
    "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,mp3,wav,aiff,flac,aac,png_pipe,jpeg_pipe,webp_pipe,image2,mjpeg",
]
FORMATS = {
    "tiktok": (1080, 1920, "Gancho · Demo · Acción"),
    "reels": (1080, 1920, "Antes · Cambio · Resultado"),
    "shorts": (1080, 1920, "Pregunta · Evidencia · Respuesta"),
    "education": (1920, 1080, "Objetivo · Ejemplo · Práctica"),
    "ad": (1080, 1080, "Problema · Beneficio · Oferta"),
    "explainer": (1920, 1080, "Contexto · Mecanismo · Utilidad"),
    "cinematic": (1920, 804, "Lugar · Tensión · Desenlace"),
    "motion": (1920, 1080, "Forma · Transformación · Marca"),
    "data": (1920, 1080, "Fuente · Métrica · Interpretación"),
    "series": (1080, 1920, "Recapitulación · Episodio · Avance"),
}


def run(cmd: list, cwd: Path, timeout: int = 1800, *, clean: bool = False) -> str:
    exe = shutil.which(cmd[0])
    if not exe:
        raise ValueError(f"Install {cmd[0]} and add it to PATH")
    try:
        # Never pass user controlled arguments to cmd/bat wrappers.
        if Path(exe).suffix.lower() in (".cmd", ".bat") and cmd[0] != "npm":
            raise ValueError(f"Expected a native executable for {cmd[0]}")
        result = subprocess.run(
            [exe, *cmd[1:]],
            env={
                k: v
                for k, v in os.environ.items()
                if k.upper()
                in (
                    "PATH",
                    "HOME",
                    "USERPROFILE",
                    "SYSTEMROOT",
                    "WINDIR",
                    "LOCALAPPDATA",
                    "APPDATA",
                    "TEMP",
                    "TMP",
                    "LANG",
                    "PATHEXT",
                    "COMSPEC",
                )
            }
            if clean
            else None,
            check=False,
            cwd=cwd,
            timeout=timeout,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
        )
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"{cmd[0]} timed out") from exc
    if result.returncode:
        raise ValueError(f"{cmd[0]}: {(result.stderr or result.stdout)[-1400:]}")
    return result.stdout


def setup() -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    for name in ("package.json", "package-lock.json", "index.jsx"):
        shutil.copyfile(HERE / name, CACHE / name)
    run(["npm", "ci", "--ignore-scripts", "--no-fund"], CACHE)
    if not CLI.exists():
        raise ValueError("Remotion CLI missing after npm ci")
    return {
        "cache": str(CACHE),
        "version": json.loads((CACHE / "package.json").read_text())["dependencies"][
            "remotion"
        ],
    }


def asset(root: Path, name: str, suffixes: tuple) -> Path:
    path = root / name
    if (
        not name
        or Path(name).name != name
        or path.resolve().parent != root.resolve()
        or path.is_symlink()
        or not path.is_file()
        or path.suffix.lower() not in suffixes
    ):
        raise ValueError("Use a local media filename imported into the studio folder")
    return path.resolve()


def validate(file: Path, expected: dict | None = None) -> dict:
    path = file.resolve(strict=True)
    data = json.loads(
        run(
            [
                "ffprobe",
                "-v",
                "error",
                *LOCAL_INPUT,
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                path,
            ],
            path.parent,
        )
    )
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    if (
        not video
        or video["codec_name"] != "h264"
        or "mp4" not in data["format"]["format_name"]
    ):
        raise ValueError("Expected H.264 in an MP4 container")
    seconds = float(data["format"].get("duration", 0))
    audio = any(s["codec_type"] == "audio" for s in data["streams"])
    if seconds <= 0 or (
        expected
        and (
            abs(seconds - sum(s["seconds"] for s in expected["scenes"])) > 0.2
            or (expected.get("audio") and not audio)
            or any(video[k] != expected[k] for k in ("width", "height"))
        )
    ):
        raise ValueError("Timeline and export do not match")
    run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            *LOCAL_INPUT,
            "-i",
            path,
            "-f",
            "null",
            "-",
        ],
        path.parent,
    )
    return {
        "file": str(path),
        "seconds": seconds,
        "audio": audio,
        "codec": "h264",
        "width": video["width"],
        "height": video["height"],
        "bytes": path.stat().st_size,
    }


def timeline(root: Path) -> dict:
    data = json.loads(
        asset(root, "studio.json", (".json",)).read_text(encoding="utf-8-sig")
    )
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("scenes"), list)
        or not 1 <= len(data["scenes"]) <= 100
    ):
        raise ValueError("Expected 1–100 scenes")
    for key in ("width", "height"):
        n = data.get(key)
        if type(n) is not int or not 240 <= n <= 3840 or n % 2:
            raise ValueError(f"{key} must be even and between 240 and 3840")
    if data.get("fps") not in (24, 25, 30, 60) or type(data["fps"]) is not int:
        raise ValueError("Choose 24, 25, 30 or 60 fps")
    data["label"] = str(data.get("template", "Brilliant"))[:22]
    frame = 0
    for scene in data["scenes"]:
        if (
            not isinstance(scene, dict)
            or type(scene.get("seconds")) is not int
            or not 1 <= scene["seconds"] <= 120
        ):
            raise ValueError("Use whole seconds from 1 to 120")
        if (
            not isinstance(scene.get("text"), str)
            or not 1 <= len(scene["text"].strip()) <= 160
        ):
            raise ValueError("Each scene needs 1–160 characters")
        if scene.get("asset"):
            asset(root, scene["asset"], IMAGE + MOVIE)
        scene.update(start=frame, frames=scene["seconds"] * data["fps"])
        frame += scene["frames"]
    if data.get("audio"):
        asset(root, data["audio"], AUDIO)
    if data.get("captions"):
        asset(root, data["captions"], (".srt",))
    return data


def remotion(data: dict, work: Path) -> None:
    if not CLI.is_file():
        raise ValueError("Run studio setup first")
    if (CACHE / "index.jsx").read_bytes() != (HERE / "index.jsx").read_bytes():
        raise ValueError("Remotion composition changed. Run studio setup again")
    props = work / "timeline.json"
    props.write_text(json.dumps(data), encoding="utf-8")
    cmd = [
        "node",
        CLI,
        "render",
        "index.jsx",
        "Brilliant",
        work / "design.mp4",
        "--props=" + str(props),
        "--concurrency=2",
        "--log=error",
    ]
    if chrome := os.environ.get("BRILLIANT_CHROME"):
        cmd.append("--browser-executable=" + str(Path(chrome).resolve(strict=True)))
    run(cmd, CACHE)


def compose(root: Path, engine: str) -> dict:
    data = timeline(root)
    w, h, fps = data["width"], data["height"], data["fps"]
    ff = ["ffmpeg", "-v", "error", "-nostdin", "-y"]
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        work = Path(tmp).resolve()
        if engine == "remotion":
            remotion(data, work)
        parts = []
        for i, scene in enumerate(data["scenes"]):
            duration = scene["seconds"]
            cmd = ff.copy()
            if scene.get("asset"):
                path = asset(root, scene["asset"], IMAGE + MOVIE)
                cmd += ["-stream_loop", "-1", *LOCAL_INPUT, "-i", path]
            elif engine == "remotion":
                cmd += ["-ss", str(scene["start"] / fps), "-i", "design.mp4"]
            else:
                color = "0x112940" if i % 2 == 0 else "0x613522"
                cmd += ["-f", "lavfi", "-i", f"color=c={color}:size={w}x{h}:r={fps}"]
            vf = f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"
            if engine == "ffmpeg" or scene.get("asset"):
                import textwrap

                text = textwrap.fill(scene["text"], width=21)
                (work / "text.txt").write_text(text, encoding="utf-8")
                size = int(min(w / 14, h / 12, h * 0.65 / (1 + text.count("\n"))))
                font = ""
                if os.name == "nt":
                    shutil.copyfile(
                        Path(os.environ["WINDIR"]) / "Fonts/arial.ttf",
                        work / "arial.ttf",
                    )
                    font = "fontfile=arial.ttf:"
                vf += (
                    f",drawtext={font}textfile=text.txt:expansion=none:fontsize={size}:fontcolor=white:"
                    f"x=(w-tw)/2:y=(h-th)/2:line_spacing=5:box=1:boxcolor=black@0.5:boxborderw=10,"
                    f"drawbox=x={w // 10}:y={h * 9 // 10}:width={int(0.8 * w * (i + 1) / len(data['scenes']))}:h=5:color=0xffc29b:t=fill"
                )
            part = f"clip{i}.mp4"
            run(
                cmd
                + [
                    "-t",
                    str(duration),
                    "-vf",
                    vf,
                    "-an",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-pix_fmt",
                    "yuv420p",
                    part,
                ],
                work,
            )
            parts.append("file " + part)
        (work / "parts.txt").write_text("\n".join(parts), encoding="ascii")
        cmd = ff + ["-f", "concat", "-safe", "1", "-i", "parts.txt"]
        if data.get("audio"):
            cmd += [
                *LOCAL_INPUT,
                "-i",
                asset(root, data["audio"], AUDIO),
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-af",
                "highpass=f=70,dynaudnorm=f=150:g=15:p=0.92,apad",
                "-ar",
                "48000",
                "-c:a",
                "aac",
                "-shortest",
            ]
        if data.get("captions"):
            shutil.copyfile(
                asset(root, data["captions"], (".srt",)), work / "captions.srt"
            )
            cmd += ["-vf", "subtitles=captions.srt", "-c:v", "libx264"]
        else:
            cmd += ["-c:v", "copy"]
        run(
            cmd
            + [
                "-t",
                str(sum(s["seconds"] for s in data["scenes"])),
                "-movflags",
                "+faststart",
                "result.mp4",
            ],
            work,
        )
        result = validate(work / "result.mp4", data)
        dest = root / f"export-{uuid.uuid4().hex[:12]}.mp4"
        (work / "result.mp4").rename(dest)
        return dict(result, file=str(dest), engine=engine)
