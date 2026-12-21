---
name: triage-feedback
description: Ingests nanopnp Comment Mode feedback bundles and QA suite summaries, jumps directly to annotated source locations, plans and verifies code fixes, graduates confirmed bugs into regression tests, and marks annotations resolved. Do not use for running live exploratory browser QA (use e2e-qa instead).
---

# Skill: `triage-feedback` — Close the Feedback & QA Loop

Use this skill inside a **coding agent session** (Antigravity coding agent or Claude Code) after either a manual Comment Mode review or an `/e2e-qa` run.

## Inputs / Targets
* Path to a specific `.nanopnp/feedback/<session-id>/` bundle, **or**
* Path to `.nanopnp/feedback/qa-<timestamp>/summary.json`, **or**
* `open` to triage all sessions with `"status": "open"` (default: latest open bundle or latest `qa-*` run).

---

## Step 1: Discover & Ingest Evidence
1. Locate the requested target under `.nanopnp/feedback/`:
   * If given a `qa-*` directory, read `summary.json` and `SUMMARY.md` first (checking `source_integrity_ok` and `dev-server.log` if server startup failed), then gather every linked Comment Mode session directory for `FAIL` and `WARN` scenarios.
   * If given `open`, scan `.nanopnp/feedback/*/session.json` for `"status": "open"`.
2. For each feedback bundle:
   * Read `REPORT.md` and `session.json`.
   * Inspect linked `captures/NN-annotated.png` (and `captures/NN-raw.png` if fine detail is obscured by pin badges).
   * Inspect each annotation's structured anchor:
     * `anchor.source_location` (`file:line`) and `anchor.component_path` to jump straight to the responsible Preact component.
     * `anchor.computed_styles` and `anchor.data_testid` / CSS selector for layout/UX issues.
     * `anchor.camera`, `anchor.hit_object_name`, and `anchor.world_xyz` for Three.js viewport defects.
   * Inspect `telemetry.console_errors`, `telemetry.network_errors`, `telemetry.solver`, and `telemetry.active_case`.

---

## Step 2: Categorize & Prioritize Findings
Group all `pending` annotations across bundles by severity and root cause:
1. **P0 — Functional / Crashes (`bug`):** Uncaught exceptions, HTTP 5xx, broken workflows, reload/sync or solver-cancellation regressions.
2. **P1 — Physical Sanity (`physics`):** NaN/Inf outputs, inverted current signs, unit scaling mistakes, solver/post-processing discrepancies against fixture `.ref.json` bounds.
3. **P2 — UX & Layout (`ux`):** Clipped labels, unintuitive controls, missing loading/error states, camera framing issues.
4. **P3 — Polish (`polish`):** Minor spacing, color contrast, aesthetic refinements.

Present a concise **Triage Plan** mapping each annotation ID (`ann_NN_MM`) to the suspected `src/nanopnp/` or `frontend/` files before making edits. If a dev server is running, optionally mark targeted annotations as `"acknowledged"` via `PATCH /api/dev/feedback/sessions/{session_id}`.

---

## Step 3: Implement, Graduate Regressions & Verify
1. Fix findings in priority order (P0 -> P1 -> P2 -> P3), keeping changes tightly scoped to the documented evidence.
2. **Regression Graduation Rule:** For every fixed P0 (`bug`) or P1 (`physics`) defect, add a fast deterministic regression test (`pytest` for backend/solver/API schemas, or unit/Playwright smoke test for frontend state) so CI catches future regressions without needing a full LLM browser run.
3. Run backend tests (`pytest`) and frontend checks (`npm run typecheck` / `npm run build`).
4. Verify the fix visually or by delegating a targeted single-scenario re-run to `nanopnp-qa` (e.g., `/e2e-qa 04-pnp-solve-and-cancel`).

---

## Step 4: Update Annotation & Session Statuses
1. Once verified, update each addressed bundle's `session.json` (via `PATCH /api/dev/feedback/sessions/{session_id}` with header `X-Nanopnp-Dev: 1` if running, or directly on disk):
   * Set each addressed annotation's `"status"` to `"resolved"` (or `"dismissed"` with rationale if intentionally declined) and populate `"resolution_note"`.
   * Once all annotations in a session are resolved/dismissed, set session `"status": "resolved"` and `"resolution_notes"` with a concise summary / commit reference.
   * Update `REPORT.md` status headers to match.
2. Remind the user they can preview or prune resolved bundles anytime with:
   ```bash
   nanopnp dev clean-feedback --resolved-only --dry-run
   nanopnp dev clean-feedback --resolved-only
   ```
