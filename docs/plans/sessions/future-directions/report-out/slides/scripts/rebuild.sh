#!/usr/bin/env bash
# Build the deck from the writer's deck.md, and check it at both sizes.
# Usage: ./rebuild.sh [commit]. Without a commit it reads slides/deck.md of the working tree.
set -euo pipefail
cd "$(dirname "$0")"
given=(${1:+--ref "$1"})
uv run --frozen python build.py "${given[@]}"
uv run --frozen python check.py "${given[@]}"
