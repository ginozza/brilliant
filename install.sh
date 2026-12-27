#!/bin/sh
set -eu
cd "$(dirname "$0")"
command -v uv >/dev/null || { echo "Instala uv desde https://docs.astral.sh/uv/getting-started/installation/" >&2; exit 1; }
uv sync --locked --no-dev --python 3.13
.venv/bin/brilliant init "$@"
.venv/bin/brilliant doctor
