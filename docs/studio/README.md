# Creator Studio

Brilliant turns a script and local files into an H.264 MP4. Keep the production folder separate from your public repository. Each folder holds the script, media, and exports; copy the entire folder when migrating. Files outside Brilliant's data directory require a separate copy.

## First Piece

Use FFmpeg and FFprobe with `libx264`, `drawtext`, `libass` subtitles, and an available font. Verify your install with `ffmpeg -filters`. On Windows you can install `Gyan.FFmpeg` with `winget`, on macOS `ffmpeg` with Homebrew, and on Ubuntu or WSL `ffmpeg` and `fonts-dejavu-core` with `apt`.

```sh
brilliant init
brilliant studio doctor
brilliant studio templates
brilliant studio new workshop --template education --brief "How to separate voice and image? | Record a visible clap. | Align the audio peak with contact."
brilliant studio render workshop
brilliant studio prepare workshop
```

Each pipe separates scenes. Long text wraps at 96 characters. The `guide` field suggests a structure for each of the ten formats. In `studio.json`, edit text, integer duration from 1 to 120 seconds, `fps` (24, 25, 30, or 60), and even dimensions. Always check legibility, margins, and rights before publishing. The exporter checks duration, dimensions, codec, requested audio presence, and full decoding. You can also re-run `brilliant studio check path.mp4`. A distinct filename is generated per export.

```sh
brilliant studio import workshop shot.mp4 --scene 2
brilliant studio import workshop photo.jpg --scene 3
brilliant studio import workshop voiceover.wav
brilliant studio import workshop captions.srt
brilliant studio render workshop
```

Framing fills the scene and crops edges. Videos loop or trim without original audio. Text overlays the image. The single audio track starts at zero, passes through a high-pass filter and dynamic normalization, and pads or trims at the end. To use your own or licensed music, mix the track with narration beforehand. Imports copy files without overwriting and update the manifest. SRT files are burned into the video.

Run `brilliant --approve studio voice workshop` to synthesize narration using `System.Speech` on Windows, `say` on macOS, or `espeak-ng` on Linux. Adjust duration manually to match reading pace. Voices are not cloned. For transcription, install the [Whisper](https://github.com/openai/whisper) CLI in a compatible environment, for example with `uv tool install openai-whisper`, then run `brilliant --approve studio transcribe workshop voiceover.wav --model base` on the imported file. First use downloads weights. Check for errors and overlaps before rendering.

## Animated Composition

With Node and npm, review the [Remotion license](https://www.remotion.dev/docs/license) first and check your eligibility. The base FFmpeg workflow works without Remotion. `setup` runs `npm ci` with locked versions and install scripts disabled in a dedicated cache. To repair, re-run `setup`. To remove those modules, delete only the cache reported by `doctor`. The first render may download Chromium; to reuse an installed browser, set `BRILLIANT_CHROME` to its absolute path.

```sh
brilliant --approve studio setup
brilliant --approve studio render workshop --engine remotion
```

Remotion animates titles, geometry, and progress. Scenes with custom files replace animated cards and keep static text. For a series, keep one script per episode and create new folders in a shell loop. The `data` mode provides a narrative guide for figures; import charts rendered separately.

## Generated Material and External Tools

In ComfyUI, review a [text- or image-to-video](https://docs.comfy.org/tutorials/video/hunyuan/hunyuan-video) workflow, install weights suited to your GPU and their licenses, and test the workflow. Video-to-video graphs are also supported when the model and installed nodes allow it. Inputs and models must exist on the server. Export in API format, inspect the nodes, confirm you can share the data, and check costs.

```sh
brilliant --approve studio generate workflow_api.json --port 8188
brilliant --approve studio generate workflow_api.json --cloud
```

The first variant submits a local job to `127.0.0.1`; the second uses `COMFY_CLOUD_API_KEY` from the environment and may incur charges. [Comfy Cloud](https://docs.comfy.org/development/cloud/api-reference) receives the full graph. The returned ID confirms submission. Inspect the result in ComfyUI, download the file, and run `studio import`. Externally generated videos can be imported without configuring ComfyUI.

For MoviePy and Manim, prepare Python 3.13 in a separate environment and point `BRILLIANT_MEDIA_PYTHON` to its executable:

```sh
uv venv --python 3.13 .media
uv pip install --python .media moviepy==2.2.1 manim==0.19.0
```

Use `$env:BRILLIANT_MEDIA_PYTHON=(Resolve-Path .media/Scripts/python.exe).Path` in PowerShell or `export BRILLIANT_MEDIA_PYTHON="$PWD/.media/bin/python"` in Bash. On Linux, Manim may require system Cairo, Pango, and FFmpeg.

Run only reviewed scripts and trusted projects. Temporary directories and trimmed environment variables **do not isolate the user account**. Python scripts execute with your account privileges. Use an isolated machine for third-party files.

```sh
brilliant --approve studio produce workshop moviepy edit.py --scene 1
brilliant --approve studio produce workshop manim diagram.py --scene 2
brilliant --approve studio produce workshop blender scene.blend --scene 3
brilliant --approve studio produce workshop motion-canvas frames --scene 1
```

- MoviePy receives a self-contained script that must write `clip.mp4` with H.264 in the working directory.
- Manim must define a `Scene` subclass named `BrilliantScene`. It renders at medium quality.
- Blender must be on `PATH`. Auto-execution is disabled and animation is exported as PNG. Match the project's `fps`.
- [Motion Canvas](https://motioncanvas.io/docs/rendering/) connects via its PNG image-sequence exporter. Point it to a folder with sequentially numbered frames; Brilliant encodes the sequence at the production fps and does not control the editor.

## Tracking and References

`brilliant studio stats metrics.csv` sums views, likes, and shares and computes engagement per view. Import counts from the platform and use the same interval for comparisons. Publishing and analytics retrieval are manual.

Technical sources consulted on December 27, 2026, in addition to the links above: [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html), [Remotion CLI](https://www.remotion.dev/docs/cli/render), [MoviePy](https://zulko.github.io/moviepy/), and [Manim](https://docs.manim.community/en/stable/tutorials/output_and_config.html).
