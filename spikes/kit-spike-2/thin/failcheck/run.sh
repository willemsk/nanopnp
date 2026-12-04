#!/usr/bin/env bash
# From the spike's directory: thin/failcheck/run.sh. Installs three plugins that cannot load beside the
# real three, opens the page, then uninstalls them.
set -euo pipefail
py=thin/.venv/bin/python
for n in broken future missing; do (cd thin/failcheck/$n && uv build --wheel -q --out-dir ../wheels); done
uv pip install --python $py -q --force-reinstall --no-deps thin/failcheck/wheels/*.whl
$py shared/server.py --dist thin/dist --port 8822 > thin/failcheck/server.log 2>&1 & pid=$!; sleep 3
node thin/failcheck/check.cjs http://127.0.0.1:8822/ thin/shots/plugin-failure.png || true
kill $pid; uv pip uninstall --python $py -q kitspike-broken kitspike-future kitspike-missing
