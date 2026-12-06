#!/usr/bin/env bash
# WP8.01's environment (D3), restored by WP8.02: spikes/wp8.02/.venv from the project's lock, the gui extra, the
# repository editable, then each plugin wheel in wheels/. `uv run` would sync the project's own .venv
# and remove a wheel the lock lacks, so the trial keeps its own.
#
#   bash spikes/wp8.02/env.sh            # build it, or install the wheels again
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(git -C "$here" rev-parse --show-toplevel)"
venv="$here/.venv"
cd "$root"
if [[ ! -x "$venv/bin/python" ]]; then
    requirements="$(mktemp)"
    trap 'rm -f "$requirements"' EXIT
    uv export --frozen --extra gui --no-dev --no-hashes --no-emit-project > "$requirements"
    uv venv -q "$venv"
    uv pip install -q --python "$venv/bin/python" -r "$requirements"
    uv pip install -q --python "$venv/bin/python" --no-deps -e .
fi
shopt -s nullglob
wheels=("$here"/wheels/*.whl)
if (( ${#wheels[@]} )); then
    uv pip install -q --python "$venv/bin/python" --force-reinstall --no-deps "${wheels[@]}"
fi
"$venv/bin/python" -c 'from importlib.metadata import entry_points as e; print("plugins:", *sorted(p.name for p in e(group="nanopnp_trial.plugins")))'
