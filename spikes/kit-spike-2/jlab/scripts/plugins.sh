#!/usr/bin/env bash
# Builds the three plugins' prebuilt extensions and their wheels into wheels/. Needs Node, npm, uv, and
# .build-venv with jupyter-builder (uv venv .build-venv && uv pip install --python .build-venv/bin/python jupyter-builder==1.3.1).
set -euo pipefail
cd "$(dirname "$0")/.."
rm -f wheels/*.whl
for name in fields table volume; do
  (cd "plugins/$name" && npm ci --no-audit --no-fund > /dev/null && npm run build > /dev/null && uv build -q --wheel --out-dir ../../wheels)
done
ls wheels
