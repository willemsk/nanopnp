#!/usr/bin/env bash
# Build the page again from the writer's latest report.md, and check it at both widths.
# Usage: ./rebuild.sh [branch]. It stops with an error where the page has a fault.
set -euo pipefail
cd "$(dirname "$0")"
git fetch -q origin "${1:-claude/report-paper}"
uv run --frozen python page.py --ref FETCH_HEAD
uv run --frozen python check_page.py
