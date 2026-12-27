#!/bin/sh
set -eu
root=$(cd "$(dirname "$0")" && pwd)
BRILLIANT_MODEL=gguf exec uv run --no-project --python 3.12 --with-editable "$root" --with llama-cpp-python==0.3.16 brilliant "$@"
