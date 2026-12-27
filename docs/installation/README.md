# Installation, Updating, and Removal

uv 0.11.16 is recommended. Install it via the [official procedure](https://docs.astral.sh/uv/getting-started/installation/) or with `python -m pip install uv==0.11.16`. Internet access is required to fetch Python and packages during the initial installation. The scripts accept `--level minimal`, `standard`, `full`, and `--level custom --profiles engineering automation`. Re-running adds and enables the selected profiles without removing others.

On Windows, run `.\install.ps1`. If execution policy blocks scripts, run `uv sync --locked --no-dev --python 3.13`, `.\.venv\Scripts\brilliant.exe init`, and `.\.venv\Scripts\brilliant.exe doctor`. On macOS, Linux, and WSL2, run `sh install.sh`. Do not share a `.venv` between Windows and WSL. You can install a private wheel with `uv tool install path/to/file.whl`; in that case, transitive dependency resolution depends on the package index. For development, run `uv sync --locked`.

To update, keep the current wheel or revision and an encrypted backup. Switch to the reviewed revision in a clean tree, then run `uv sync --locked`, `uv run brilliant update`, and `uv run brilliant doctor`. The `update` command regenerates profile skills from the installed version. To roll back, check out the previous revision, sync its lockfile, and restore the backup into a new directory. No automatic `git pull` is performed.

`brilliant --approve uninstall` renames the entire store and returns the preserved path. The code remains separate. Remove the installation with `uv tool uninstall brilliant-personal-os` if you used `uv tool`. The repository environment can be removed by deleting only its `.venv` after verifying the path. Roll back any adapters you no longer need first. External tools keep their own installations.

## Container

Run `docker build -t brilliant-local .` and `docker run --rm -v brilliant-home:/home/brilliant brilliant-local init`. Repeat with `doctor` instead of `init`. The base container does not include FFmpeg, Node, authenticated clients, or access to host Ollama. The Dev Container prepares the development environment.
