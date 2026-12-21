---
name: e2e-qa
description: Runs one scenario or the whole set of exploratory, visual and physical-sanity QA scenarios against the nanopnp workbench through the read-only nanopnp-qa agent and Comment Mode. Do not use to fix code or to triage existing bundles (use triage-feedback).
---

# Skill: `e2e-qa`, exploratory QA of the workbench

Draft (status: planned): Comment Mode, the `NANOPNP_DEV_TOOLS` switch and the guard hook do not exist yet. The design is
`docs/plans/sessions/dev-tooling-and-qa.md` (D1, D5).

## Scope

- **The user asks for a full pass:** run every scenario in `.agents/e2e/scenarios/` whose `status` is `active`.
- **The user names a scenario** (`04` or `04-run-progress-and-cancel`): run that one, even if `planned`, and say so
  in the report.
- **A general coding agent invokes this skill:** hand the run to `nanopnp-qa`, so its guard applies.

## Step 1: before the run

1. Check that the feedback root is ignored: `git check-ignore -q .nanopnp/feedback/`. If it is not, stop and tell the
   user to add it to `.gitignore`.
2. Create the run folder `.nanopnp/feedback/qa-<YYYYMMDD-HHMMSS>/`.
3. Record the working tree: the branch and commit (`git rev-parse --abbrev-ref HEAD`, `git rev-parse --short HEAD`),
   `git status --porcelain` as `dirty_before`, and `tree_fingerprint_before`, the SHA-256 of `git status --porcelain`,
   `git diff` and the hashes of the untracked files outside the feedback root.
4. Check that the front end is built (`src/nanopnp/gui/workbench/static/` holds `index.html`). If not, stop and ask
   the user to run `uv run just web`; never build it yourself.
5. Read each scenario's frontmatter (`id`, `status`, `state` or `project`) and plan the run. A scenario whose project
   source is missing fails at once with *missing project*.

## Step 2: each scenario, in numeric order

1. **Start its server.** Make a temporary configuration folder and start
   `NANOPNP_DEV_TOOLS=1 NANOPNP_CONFIG=<folder> uv run nanopnp gui --state <state> --port 0 --no-browser --json`
   (or with the scenario's project folder), logging to `<run folder>/<scenario-id>-server.log`. Keep its input open.
   Read the ready line, `nanopnp-gui ready http://127.0.0.1:<port>/?token=<token>`, or the one JSON object `--json`
   prints. If none comes within 60 s, fail the scenario with the log's tail and go on.
2. **Open a fresh browser context** at the ready address on a 1440 × 900 viewport, and wait for `body[data-ready=true]`.
   A browser subagent per scenario keeps each scenario's pictures out of the others' context.
3. **Walk the scenario's journey** as a scientist would, waiting on what the page shows rather than on the clock.
   `window.__nanopnp.state()` and `window.__nanopnp.probe(viewId)` may confirm what the screen shows; they never
   replace looking at it.
4. **File findings and the scenario's required checkpoints** through Comment Mode, with the slug `qa-<scenario-id>`.
5. **Grade** the three tiers, record the status, duration, session ids and notes.
6. **Stop its server** by closing its input, and wait for it to exit (within 10 s, VER-78 (g)). Never abort the
   remaining scenarios because one failed.

## Step 3: after the run

1. Confirm that no server or solver process you started is still alive.
2. Recompute the fingerprint as in step 1. If it differs, set `source_integrity_ok: false` and the overall status to
   `FAIL`.
3. Write `summary.json` and `SUMMARY.md` in the run folder: run metadata, the per-scenario rubric table, and the
   findings ordered by severity, each linked to its bundle's `REPORT.md` and pictures.

## Always

End every server you started, even after an error or a browser crash.
