"""Brilliant Creator Studio."""

from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import sys
import tempfile
import textwrap
import urllib.request
import uuid
from pathlib import Path

from .render import (
    AUDIO,
    CACHE,
    CLI,
    FORMATS,
    IMAGE,
    MOVIE,
    asset,
    compose,
    run,
    setup,
    timeline,
    validate,
)


def register(subparsers: argparse._SubParsersAction) -> None:
    studio = subparsers.add_parser(
        "studio", help="Build, narrate, render and inspect video projects"
    )
    studio.set_defaults(handler=handle)
    actions = studio.add_subparsers(dest="studio_action", required=True)
    actions.add_parser("doctor", help="Check local dependencies")
    actions.add_parser(
        "templates", help="Show storyboard guides and delivery dimensions"
    )
    actions.add_parser(
        "setup", help="Install locked Remotion packages in the user cache"
    )
    actions.add_parser("check", help="Probe and decode an MP4").add_argument(
        "file", type=Path
    )
    actions.add_parser(
        "stats", help="Analyze views, likes and shares from CSV"
    ).add_argument("file", type=Path)
    gen = actions.add_parser("generate", help="Queue a reviewed ComfyUI API workflow")
    gen.add_argument("graph", type=Path)
    gen.add_argument(
        "--cloud", action="store_true", help="Use Comfy Cloud instead of localhost"
    )
    gen.add_argument("--port", type=int, default=8188)
    for action, description in [
        ("new", "Create a storyboard. Separate scenes with |"),
        ("import", "Copy a local asset. Optionally assign it to a scene"),
        ("produce", "Import Motion Canvas PNG frames or render trusted external code"),
        ("voice", "Create narration using local system speech"),
        ("transcribe", "Generate SRT from local audio or video with Whisper"),
        ("render", "Render and verify a versioned MP4"),
        ("prepare", "Create a publication checklist and description"),
    ]:
        p = actions.add_parser(action, help=description)
        p.add_argument("directory", type=Path)
        if action == "new":
            p.add_argument("--brief", required=True)
            p.add_argument("--template", choices=FORMATS, default="shorts")
        if action == "produce":
            p.add_argument(
                "engine", choices=("blender", "manim", "moviepy", "motion-canvas")
            )
        if action in ("import", "produce"):
            p.add_argument("file", type=Path)
            p.add_argument("--scene", type=int, help="One-based scene number")
        if action == "transcribe":
            p.add_argument("file", help="Filename inside the project")
            p.add_argument(
                "--model",
                choices=["tiny", "base", "small", "medium", "turbo"],
                default="base",
            )
        if action == "render":
            p.add_argument("--engine", choices=["ffmpeg", "remotion"], default="ffmpeg")


def write_manifest(root: Path, data: dict) -> None:
    for scene in data["scenes"]:
        scene.pop("frames", None)
        scene.pop("start", None)
    data.pop("label", None)
    with tempfile.NamedTemporaryFile(
        mode="w", dir=root, encoding="utf-8", delete=False
    ) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    Path(f.name).replace(root / "studio.json")


def new(root: Path, template: str, brief: str) -> dict:
    w, h, guide = FORMATS[template]
    scenes = [
        {"text": line, "seconds": max(3, round(len(line) / 13))}
        for s in brief.split("|")
        for line in textwrap.wrap(s.strip(), width=96)
    ]
    if not 1 <= len(scenes) <= 100:
        raise ValueError("The brief must produce 1–100 scenes")
    root.mkdir(parents=True, exist_ok=False)
    write_manifest(
        root,
        {
            "template": template,
            "guide": guide,
            "width": w,
            "height": h,
            "fps": 30,
            "scenes": scenes,
        },
    )
    return {
        "manifest": str(root / "studio.json"),
        "scenes": len(scenes),
        "guide": guide,
    }


def add_media(root: Path, file: Path, index: int | None) -> dict:
    data = timeline(root)
    suffix = file.suffix.lower()
    if suffix in IMAGE + MOVIE:
        if index is not None:
            if not 1 <= index <= len(data["scenes"]):
                raise ValueError("Scene number out of range")
            data["scenes"][index - 1]["asset"] = file.name
    elif suffix in AUDIO + (".srt",) and index is None:
        data["captions" if suffix == ".srt" else "audio"] = file.name
    else:
        raise ValueError(
            "Use a supported image, video, audio or SRT file. Only visuals take --scene"
        )
    dest = root / file.name
    if not file.is_file():
        raise ValueError("Media file not found")
    with file.open("rb") as src, dest.open("xb") as out:
        shutil.copyfileobj(src, out)
    write_manifest(root, data)
    return {"imported": str(dest)}


def sound(root: Path, args: argparse.Namespace) -> dict:
    data = timeline(root)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        work = Path(tmp)
        if args.studio_action == "transcribe":
            file = asset(root, args.file, AUDIO + MOVIE)
            run(
                [
                    "whisper",
                    file,
                    "--model",
                    args.model,
                    "--output_format",
                    "srt",
                    "--output_dir",
                    work,
                ],
                work,
            )
            result = next(work.glob("*.srt"), None)
            if result is None:
                raise ValueError("Whisper returned no subtitles")
        else:
            text = "\n".join(s["text"] for s in data["scenes"])
            (work / "script.txt").write_text(text, encoding="utf-8-sig")
            if sys.platform == "win32":
                run(
                    [
                        "powershell.exe",
                        "-NoProfile",
                        "-NonInteractive",
                        "-Command",
                        (
                            "$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.Speech;"
                            "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
                            "$s.SetOutputToWaveFile((Join-Path $PWD 'voice.wav'));"
                            "$s.Speak((Get-Content -LiteralPath script.txt -Raw -Encoding UTF8));$s.Dispose()"
                        ),
                    ],
                    work,
                )
                result = work / "voice.wav"
            elif sys.platform == "darwin":
                run(["say", "-f", "script.txt", "-o", "voice.aiff"], work)
                result = work / "voice.aiff"
            else:
                run(["espeak-ng", "-f", "script.txt", "-w", "voice.wav"], work)
                result = work / "voice.wav"
        renamed = work / (uuid.uuid4().hex[:10] + result.suffix)
        result.rename(renamed)
        return add_media(root, renamed, None)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def generate(graph: Path, cloud: bool, port: int) -> dict:
    prompt = json.loads(graph.read_text(encoding="utf-8-sig"))
    if (
        not isinstance(prompt, dict)
        or not prompt
        or not all(
            isinstance(n, dict) and "class_type" in n and "inputs" in n
            for n in prompt.values()
        )
    ):
        raise ValueError(
            "Export API format in ComfyUI and inspect every node before submitting"
        )
    headers = {"Content-Type": "application/json"}
    if cloud:
        url = "https://cloud.comfy.org/api/prompt"
        if not os.environ.get("COMFY_CLOUD_API_KEY"):
            raise ValueError("Set COMFY_CLOUD_API_KEY for Comfy Cloud")
        headers["X-API-Key"] = os.environ["COMFY_CLOUD_API_KEY"]
    else:
        if not 1 <= port <= 65535:
            raise ValueError("Invalid port")
        url = f"http://127.0.0.1:{port}/prompt"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    req = urllib.request.Request(
        url, json.dumps({"prompt": prompt}).encode(), headers=headers
    )
    with opener.open(req, timeout=30) as r:
        result = json.loads(r.read(1_000_000))
    if not result.get("prompt_id"):
        raise ValueError("ComfyUI did not return a job ID")
    return {"queued": result["prompt_id"], "service": url}


def handle(args: argparse.Namespace) -> dict:
    action = args.studio_action
    if (
        action in ("setup", "voice", "transcribe", "generate")
        or getattr(args, "engine", None) == "remotion"
    ) and not getattr(args, "approve", False):
        raise PermissionError("Review inputs and run brilliant --approve studio ...")
    if action == "templates":
        return FORMATS
    if action == "doctor":
        return {
            "tools": {
                name: shutil.which(name)
                for name in (
                    "ffmpeg",
                    "ffprobe",
                    "node",
                    "npm",
                    "whisper",
                    "manim",
                    "blender",
                    "espeak-ng",
                    "say",
                    "powershell",
                )
            },
            "remotion": CLI.is_file(),
            "cache": str(CACHE),
            "cloud_key_present": bool(os.getenv("COMFY_CLOUD_API_KEY")),
        }
    if action == "setup":
        return setup()
    if action == "generate":
        return generate(args.graph, args.cloud, args.port)
    if action == "check":
        return validate(args.file)
    if action == "stats":
        with args.file.open(encoding="utf-8-sig", newline="") as f:
            totals = dict.fromkeys(("views", "likes", "shares"), 0)
            for row in csv.DictReader(f):
                for k in totals:
                    n = int(row.get(k, ""))
                    if n < 0:
                        raise ValueError("Expected nonnegative counts")
                    totals[k] += n
        views = totals["views"]
        return dict(
            totals,
            interactions_per_view=(totals["likes"] + totals["shares"]) / views
            if views
            else None,
        )
    root = args.directory.resolve()
    if action == "produce":
        if not getattr(args, "approve", False):
            raise PermissionError(
                "Inspect the source before --approve. External scripts can access your account."
            )
        from .external import produce

        data = timeline(root)
        with tempfile.TemporaryDirectory() as tmp:
            output = produce(args.engine, args.file, Path(tmp).resolve(), data["fps"])
            return add_media(root, output, args.scene)
    if action == "new":
        return new(root, args.template, args.brief)
    if action == "render":
        return compose(root, args.engine)
    if action == "import":
        return add_media(root, args.file, args.scene)
    if action == "prepare":
        data = timeline(root)
        out = root / f"publication-{uuid.uuid4().hex[:10]}.md"
        with out.open("x", encoding="utf-8") as f:
            f.write(
                "# "
                + data["label"]
                + "\n\n"
                + "\n\n".join(s["text"] for s in data["scenes"])
            )
            f.write(
                "\n\n- [ ] Confirmar fuentes, licencias y consentimiento\n- [ ] Revisar recortes, voz y subtítulos\n- [ ] Autorizar publicación manual\n"
            )
        return {"draft": str(out)}
    return sound(root, args)
