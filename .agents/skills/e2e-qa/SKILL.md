---
name: e2e-qa
description: Runs single-scenario or full-suite exploratory, visual, and physical-sanity end-to-end QA against the nanopnp web GUI using the read-only nanopnp-qa agent and Comment Mode. Do not use for writing code fixes or triaging existing feedback bundles (use triage-feedback instead).
---

# Skill: `e2e-qa` — Nanopnp End-to-End QA Suite

Use this skill to execute exploratory, visual, and scientific E2E verification against `nanopnp`.

## Decision Tree (Scope & Target)
* **User asks for full QA / pre-merge check** -> Run all scenarios in `.agents/e2e/scenarios/` with `status: active`.
* **User names a specific scenario** (e.g., `04-pnp-solve-and-cancel` or `04`) -> Run only that scenario (runs even if `status: planned`, noting that in the report).
* **User passes `--url <http://...>`** -> Attach to that running `nanopnp dev` instance and do **not** terminate it on exit.
* **No `--url` provided** -> Spawn and manage an isolated `nanopnp dev --isolated` server automatically.
* **If invoked from a general coding agent** -> Delegate execution via `invoke_subagent` to `nanopnp-qa` so read-only guardrails remain strictly enforced.

---

## Step 1: Pre-Flight, Run Directory & Working-Tree Fingerprint
1. Verify `.nanopnp/feedback/` is gitignored (`git check-ignore -q .nanopnp/feedback/`). If not, abort immediately and instruct the user to add `.nanopnp/feedback/` to `.gitignore`.
2. Create the run directory immediately: `.nanopnp/feedback/qa-<YYYYMMDD-HHMMSS>/`.
3. Capture the pre-flight git & content fingerprint:
   * `git rev-parse --abbrev-ref HEAD` and `git rev-parse --short HEAD`
   * `git status --porcelain` (record `dirty_before`)
   * Content fingerprint `tree_fingerprint_before`: SHA-256 combining `git status --porcelain`, `git diff`, and SHA-256 hashes of any pre-existing untracked files outside `.nanopnp/feedback/`.
4. Discover scenario files in `.agents/e2e/scenarios/*.md` sorted numerically.
5. Read each scenario's YAML frontmatter (`id`, `status`, `fixtures`, `references`) and build the execution plan:
   * Mark unselected or `status: planned` (when running `all`) scenarios as `SKIPPED`.
   * **Fixture Pre-Flight Check:** For every selected scenario, verify every listed file in `fixtures` and `references` exists on disk. If any required file is missing, mark that scenario `FAIL` immediately with `"Missing fixture/reference"` rather than failing mid-browser.

---

## Step 2: Target Server Lifecycle
* **If `--url` was provided:**
  * Verify `<url>/api/health` responds `200 OK` before opening the browser. Do **not** kill this server on exit.
* **Otherwise (default):**
  1. Start `nanopnp dev --isolated` in the background, redirecting stdout/stderr strictly to `.nanopnp/feedback/qa-<timestamp>/dev-server.log`.
  2. Wait (up to 45 seconds) for the readiness line in `dev-server.log`:
     ```text
     NANOPNP_DEV_READY url=http://127.0.0.1:<frontend_port> api=http://127.0.0.1:<api_port> instance_id=<uuid>
     ```
  3. Parse `target_url` and `api_url`. If startup fails or times out, capture the tail of `dev-server.log`, mark the run `FAIL`, and proceed to Step 5 cleanup.

---

## Step 3: Scenario Execution Loop (Strict Browser + Backend Isolation)
For each selected scenario with valid fixtures, in numeric order:

1. **Reset Backend & Browser State:**
   * Reset FastAPI backend memory and terminate any residual solver subprocesses via `POST <target_url>/api/dev/reset` with header `X-Nanopnp-Dev: 1` (or click `[data-testid="dev-reset-backend"]`).
   * Open a clean browser tab/context (or delegate to a fresh built-in `browser` subagent) at `<target_url>/?author=nanopnp-qa` on a `1440x900` viewport, ensuring `sessionStorage` and `localStorage` start empty.
2. **Load All Fixture Reference Bounds:**
   * Read every `.ref.json` listed in the scenario's `references` frontmatter array before interacting with the UI.
3. **Execute Scenario Steps:**
   * Follow the scenario's **User Journey** like a real scientist—loading fixtures via `[data-testid="dev-fixture-select"]` or the Case JSON modal (never relying on native OS file pickers), using camera preset buttons alongside interactive orbit/zoom, and waiting naturally for real solver progress.
   * File all defects, visual/UX warnings, and mandatory verification checkpoints through the **Comment Mode UI** using slug `qa-<scenario-id>`.
   * When using Chrome DevTools MCP, capture an optional native browser MP4 recording for motion, flickering, or cancellation-timing bugs, and optionally inspect `window.__NANOPNP_DEV__.getSceneSummary()` for extra 3D verification.
4. **Grade & Close Scenario:**
   * Record the exact session ID(s) from `[data-testid="comment-session-id"]` (cross-checking via read-only `GET <target_url>/api/dev/feedback/sessions` with `X-Nanopnp-Dev: 1` if needed).
   * Close any active Comment Mode session (`[data-testid="comment-end-session"]`).
   * Assign `PASS`, `WARN`, or `FAIL` across all 3 rubric tiers (`functional`, `physical_sanity`, `visual_ux`) and compute overall scenario status.
   * Record duration, linked `.nanopnp/feedback/<session-id>` path(s), and concise notes.
   * **Never abort remaining scenarios** if one fails; reset backend + browser state and continue.

---

## Step 4: Post-Flight Source Integrity Check & Summary Emission
1. If you spawned `nanopnp dev --isolated`, terminate its process group cleanly and confirm no orphan `uvicorn`, NGSolve worker, or `vite` process remains.
2. Recompute `tree_fingerprint_after` using the exact same method as Step 1.
   * If `tree_fingerprint_after !== tree_fingerprint_before`, set `source_integrity_ok: false` and force `overall_status: "FAIL"` (**Source Integrity Violation**).
3. Inside `.nanopnp/feedback/qa-<timestamp>/`, write:
   * `summary.json` matching Section 4.1 of `docs/specs/dev-tooling-and-qa.md`.
   * `SUMMARY.md` with run metadata, per-scenario 3-tier rubric table, and prioritized findings linked to each bundle's `REPORT.md` and annotated PNGs.
4. Emit the consolidated **Antigravity Walkthrough** artifact summarizing the run and linking to `.nanopnp/feedback/qa-<timestamp>/SUMMARY.md`.

---

## Step 5: Guarantee Cleanup
Even on early abort or browser crash, always terminate any `nanopnp dev --isolated` process spawned in Step 2 before finishing.
