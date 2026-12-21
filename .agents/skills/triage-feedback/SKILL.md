---
name: triage-feedback
description: Reads nanopnp Comment Mode bundles and QA run summaries, plans and makes the fixes through the project's own workflow, turns each confirmed bug into a deterministic test, and marks the annotations resolved. Do not use to run browser QA (use e2e-qa).
---

# Skill: `triage-feedback`, from a bundle to a fix

Draft (status: planned). The design is `docs/plans/sessions/dev-tooling-and-qa.md` (D5, *Triage*). Run it in a coding
session, which follows `CLAUDE.md` and the project's workflow in full.

## Inputs

- a bundle folder `.nanopnp/feedback/<session-id>/`;
- a QA run's `.nanopnp/feedback/qa-<timestamp>/summary.json`; or
- `open`, every bundle whose `session.json` has `"status": "open"`.

## Step 1: read the evidence

1. For a QA run, read `summary.json` and `SUMMARY.md` first. If `source_integrity_ok` is false, report that before
   anything else. Then gather the bundles of every scenario that failed or warned.
2. For each bundle, read `REPORT.md` and `session.json`, look at `captures/NN-annotated.png` (and `NN-raw.png` where a
   badge hides detail), and read each annotation's anchor: the suite, tool row, item and view; the case path of a form
   field; the `(r, z)` and value of a map point; the residue of a molecule pick.
3. Read the telemetry: console and page errors, failed requests, `window.__nanopnp.state()`, the queue.

## Step 2: sort and plan

Group the `pending` annotations as P0 functional (`bug`), P1 physical (`physics`), P2 look and use (`ux`) and P3
polish (`polish`). Present a plan that maps each annotation id to the files you suspect, then choose its door:

| The finding | Its door |
|---|---|
| Belongs to a work package in flight | That package's plan or build, through its own commands |
| A fix outside any package | `/np-chore <what>` |
| Not fixed now | A review item, `docs/project/review/REV-<unit>-<k>.md`, in the format `.claude/workflow/core.md` gives |
| A design question about a screen | `/np-gui grill`, for the author |

## Step 3: fix, test, verify

1. Fix in priority order, keeping each change to the evidence.
2. For each fixed P0 or P1, add a test that fails without the fix, in `tests/gui/` (or a `*_side` test without a
   browser) under `.claude/rules/tests.md`. Never relax a tolerance or weaken a test.
3. Verify with `uv run just web` where the front end changed and with the tests the change touches
   (`uv run pytest tests/gui/<file>` with `NANOPNP_REQUIRE_BROWSER=1` for browser tests); the gate runs the rest.
4. Optionally ask for a single-scenario re-run, `/e2e-qa <scenario>`.

## Step 4: close the annotations

Set each addressed annotation to `resolved` (or `dismissed`, with the reason) and its `resolution_note` to the commit
or review item, through Comment Mode's write when a server runs or in `session.json` on disk; when every annotation of a
session is closed, set the session's `status` to `resolved` and regenerate `REPORT.md`. Resolved bundles can be pruned
with `just clean-feedback --resolved-only --dry-run`, then without `--dry-run`.
