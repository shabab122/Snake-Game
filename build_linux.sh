#!/usr/bin/env bash

set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
python_bin="${PYTHON_BIN:-python3}"
build_venv="$project_dir/.build-venv"

if [[ "$(uname -s)" != "Linux" ]]; then
    echo "This script builds the Linux executable and must be run on Linux." >&2
    exit 1
fi

if ! command -v "$python_bin" >/dev/null 2>&1; then
    echo "Python was not found. Install Python 3.10 or newer first." >&2
    exit 1
fi

"$python_bin" -m venv "$build_venv"
"$build_venv/bin/python" -m pip install --upgrade pip
"$build_venv/bin/python" -m pip install -r "$project_dir/requirements-build.txt"

cd "$project_dir"
"$build_venv/bin/pyinstaller" --noconfirm --clean SnakeGame.spec

echo
echo "Build complete: $project_dir/dist/SnakeGame"
echo "Run it with: ./dist/SnakeGame"
