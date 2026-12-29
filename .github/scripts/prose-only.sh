#!/usr/bin/env bash
# Exit 0 if every path on stdin is prose, 1 if any is not.
#
# The one definition both the commit gate (.claude/hooks/gate.sh) and CI's
# `changes` job use to skip the lock check, mypy and pytest; both still run ruff
# and the records' check, and the gate the `records` tests, which hold
# code to a Markdown record (the specification's clauses, the findings
# registers). A path is prose when it is Markdown that no other test reads: *.md,
# except under
#   src/, data/ package data, THIRD-PARTY-LICENSES.md among it, which
#               tests/tier1/gui/test_gui_selftest.py asserts (CON-11);
#   examples/   the worked examples, whose READMEs tests/tier2/test_examples_*.py
#               executes (VER-46);
# docs/ is NOT prose as a directory: docs/sweeps/ and docs/validation/ hold the
# YAML that tests/tier1 reads (the section 8.3 reference sweep, the frozen
# cases, the probe grid). Only its Markdown is, and CI's documentation build runs
# on every change regardless.
#
# specification/history/holds-now.yaml and each record's own
# specification/history/*.holds.yaml (section 8.2.67 BQ9) are prose too: their
# readers are .claude/scripts/decisions.py, whose --check the gate and CI run on
# every change, and clause.py.
#
# So is the unified bibliography (bibliography/references.yaml and its generated
# bibliography/references.bib): .claude/scripts/bibliography.py --check runs on
# every change in the gate and CI's docs job.
#
# So are the development records, everything under records/, the design rounds' boards,
# scripts and measures among them: only the `records` tests and the scripts that write
# the site's record pages read the folder.
#
# So is the workflow, everything under .claude/, except the four scripts that
# tests load (section 8.2.56 BF11): tests/tier1/architecture/test_written_architecture.py
# loads .claude/scripts/decisions.py, and tests/tier1/validation/test_bibliography.py
# loads .claude/scripts/bibliography.py, .claude/scripts/links.py, and
# .claude/scripts/user_docs_lint.py, so changes to any of them run the suite.
# Ruff still covers the workflow's scripts.
#
# Empty input is prose: there is nothing to test.
set -uo pipefail

while IFS= read -r path; do
    [[ -z $path ]] && continue
    case $path in
        src/* | data/* | examples/*) exit 1 ;;
        .claude/scripts/decisions.py | .claude/scripts/bibliography.py | .claude/scripts/links.py | .claude/scripts/user_docs_lint.py) exit 1 ;;
        .claude/* | records/*) ;;
        *.md | specification/history/holds-now.yaml | specification/history/*.holds.yaml | bibliography/references.yaml | bibliography/references.bib) ;;
        *) exit 1 ;;
    esac
done
exit 0
