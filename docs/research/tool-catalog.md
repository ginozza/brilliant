# Tools and Services

Primary sources consulted on December 27, 2026. Recommendations are by Brilliant.

The source of truth for commands is [registry.py](../../brilliant/ecosystem/registry.py). On each host, run `brilliant tools inspect NAME`. System matrices vary by package manager and architecture. System packages follow the user's configured channel. An omitted manager requires manual installation. Commands affect the host and may require elevated privileges.

| Category | Inventory | Usage and dependencies |
|---|---|---|
| CLI & runtimes | `git`, `rg`, `python`, `node`, `uv`, `ruff` | Development and search. [Ruff](https://github.com/astral-sh/ruff/releases) pinned to `0.17.8` via [`uv tool`](https://docs.astral.sh/uv/guides/tools/). |
| Documents | `jupyter`, `quarto` | Python environment for [Jupyter](https://jupyter.org/), per-language kernel and format for [Quarto](https://quarto.org/). |
| Media | `ffmpeg`, `ffprobe`, `blender`, `inkscape`, `gimp` | The first two share a package; the rest are desktop apps. [FFmpeg](https://ffmpeg.org/ffmpeg-filters.html) depends on compiled filters. |
| Services & containers | `ollama`, `n8n`, `docker` | Check client, daemon, account, image disk space, and model memory separately. [Ollama](https://ollama.com/docs/api), [n8n](https://docs.n8n.io/api/authentication/). |
| API & cloud | `github`, `openai`, `comfyui`, `ollama`, `n8n` | Read-only health checks. [GitHub API](https://docs.github.com/en/rest/users/users), [ComfyUI server](https://docs.comfy.org/development/comfyui-server/comms_routes). |
| MCP | [OpenAI Docs](https://developers.openai.com/resources/docs-mcp/) | Optional remote documentation server in compatible adapters. |
| Library | [Remotion](https://github.com/remotion-dev/remotion/releases) | Consulted history includes `v4.0.551`. Use the version pinned by Studio and its project dependencies. |

[WinGet](https://learn.microsoft.com/en-us/windows/package-manager/winget/) was chosen for Windows (PowerShell), [Homebrew](https://docs.brew.sh/Manpage) for macOS, and [apt-get](https://manpages.debian.org/stable/apt/apt-get.8.en.html) for Debian-based Linux/WSL. Bash serves as the POSIX launcher. [DNF](https://dnf.readthedocs.io/en/latest/) and [pacman](https://man.archlinux.org/man/pacman.8.en) remain manual due to naming and repository differences. [mise](https://mise.jdx.dev/) simplifies multiple runtimes on machines already using it. The core requires only Python and its dependencies. Docker helps reproduce Linux tests and requires verifying mounts, networking, and GPU access separately.
