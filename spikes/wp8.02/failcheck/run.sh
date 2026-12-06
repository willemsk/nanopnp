#!/usr/bin/env bash
# K10: installs three plugins that cannot load beside the trial's own into its .venv, opens the page,
# then uninstalls them. One throws as it is evaluated, one is written for interface 2, one has no file.
#
#   bash spikes/wp8.02/failcheck/run.sh
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
trial="$(dirname "$here")"
py="$trial/.venv/bin/python"
for n in broken future missing; do (cd "$here/$n" && uv build --wheel -q --out-dir ../wheels); done
uv pip install --python "$py" -q --force-reinstall --no-deps "$here"/wheels/*.whl
"$py" "$trial/server/server.py" --fixture "$(git -C "$trial" rev-parse --path-format=absolute --git-common-dir)/wp8.01/fixture" --dist "$trial/host/dist" --port 8822 > "$here/server.log" 2>&1 &
pid=$!
sleep 3
node "$here/check.cjs" http://127.0.0.1:8822/ "$here/plugin-failure.png" || true
kill "$pid"
uv pip uninstall --python "$py" -q nanopnp-trial-broken nanopnp-trial-future nanopnp-trial-missing
