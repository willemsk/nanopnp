# Nanopnp Dev Tooling & E2E QA — Implementation Playbook & Handoff Plan

Because the design session does not have direct write access to `willemsk/nanopnp`, the cleanest way to build this is a **spec-first handoff**: drop the finalized blueprints into your repo once, then execute four small, independently testable PRs using your local coding agent (**Claude Code** or **Antigravity**) which *does* have live access to your actual file tree, Python environment, and NGSolve runtime.

## 1. Step 0 — Bridging These Specs Into Your Repo

1. **Commit the finalized blueprint files** into `willemsk/nanopnp`:
   * `docs/specs/dev-tooling-and-qa.md`
   * `docs/specs/dev-tooling-implementation-plan.md`
   * `docs/specs/sota-research-and-adaptations.md` (optional reference)
   * `.agents/agents/nanopnp-qa/agent.md`
   * `.agents/skills/e2e-qa/SKILL.md`
   * `.agents/skills/triage-feedback/SKILL.md`
   * `.agents/hooks.json`
   * `.agents/e2e/fixtures/README.md`
   * `.agents/e2e/scenarios/01-*.md` through `06-*.md`

2. **Ensure `.gitignore` includes:**
   ```gitignore
   .nanopnp/feedback/
   ```

3. **Run a 2-minute "Repo Reality Check" before coding:** Have Claude Code or Antigravity inspect the actual repository first and reconcile any naming differences (e.g., whether your CLI uses `typer`/`click`/`argparse`, your exact frontend folder path, current FastAPI routes, and how your Three.js scene is structured) against `docs/specs/dev-tooling-and-qa.md`.

## 2. Phase-by-Phase Engineering Strategy

Each phase is scoped as one focused git branch / PR with a clear verification gate.

### Phase 1: Unified Dev Server, Process-Isolated Solver & Reload Sync

**Goal:** `nanopnp dev` and `nanopnp dev --isolated` work reliably, reloads never lose unsaved frontend edits, and solver runs are genuinely cancellable.

* **Backend & CLI Files (new/updated):**
  * `src/nanopnp/dev/launcher.py` — Manages the unified process group (`start_new_session=True` on POSIX; `subprocess.CREATE_NEW_PROCESS_GROUP` + Job Object on Windows). Allocates ephemeral ports for `--isolated` with up to 3 bind-retry attempts, exports `NANOPNP_DEV=1` and `NANOPNP_DEV_INSTANCE_ID=<uuid4>`, launches `uvicorn[standard]` (`--reload --reload-dir src/nanopnp --reload-include '*.py'` + `--reload-exclude` for `.nanopnp`, `frontend`, `.agents`, `tests`), launches Vite (`--host 127.0.0.1 --port <p> --strictPort`), polls `GET /api/health` through Vite's proxy until `instance_id` matches, and emits `NANOPNP_DEV_READY ...`.
  * `src/nanopnp/dev/cli.py` — Wires `nanopnp dev` and `nanopnp dev clean-feedback` (`--older-than`, `--resolved-only`, `--all`, `--dry-run`, `--force`, 10-minute `mtime` active-session guard) into your existing CLI entry point.
  * `src/nanopnp/gui/solver_worker.py` (or existing solver runner) — Moves NGSolve meshing/solving into a `multiprocessing.get_context("spawn").Process` communicating progress frames via a `multiprocessing.Queue` and cooperative stop via a `multiprocessing.Event`. On Cancel or `POST /api/dev/reset`, set the stop event and `.terminate()` + `.join()` after a $1\,\text{s}$ grace timeout.
  * `src/nanopnp/gui/app.py` — Adds `boot_id` (generated per FastAPI process boot) and `instance_id` to `GET /api/health` and the initial `/ws/events` hello message.

* **Frontend Files (new/updated):**
  * `frontend/vite.config.ts` — Pin Vite to `7.3.2+` or `8.0.5+`, enforce `server.fs.strict: true`, keep `allowedHosts` restricted to loopback, proxy `/api` and `/ws` to `http://127.0.0.1:${process.env.VITE_API_PORT ?? 8000}` (`ws: true`).
  * `frontend/src/state/store.ts` — Isolate core Preact signals (`activeCase`, `isDirty`, `solverStatus`, `cameraPreset`) and wire `import.meta.hot?.data` + `import.meta.hot.dispose(...)` so component edits never reset live case state.
  * `frontend/src/api/devSync.ts` — Implements the cold-start (`prevBootId === null`) vs. restart (`prevBootId !== newBootId`) state machine: shows `"Backend restarted"` toast, flips `"running"` solver state to `"interrupted"`, refreshes `/api/schema`, uses `BroadcastChannel("nanopnp-dev-sync")` leader/dirty gating before `PUT /api/case`, and renders `[data-testid="schema-drift-banner"]` on HTTP `422`.
  * `frontend/src/components/CaseJsonModal.tsx` — Standard "Paste / Copy Case JSON" modal with the required `data-testid` attributes.

* **Phase 1 Verification Gate:**
  1. Run `nanopnp dev --isolated`, verify `NANOPNP_DEV_READY` prints and `Ctrl+C` leaves zero orphan `uvicorn`/`vite` processes.
  2. Edit a frontend `.tsx` component -> verify unsaved parameter edits survive HMR.
  3. Touch a Python file under `src/nanopnp/` -> verify `"Backend restarted"` toast, clean case re-sync, and `422` schema-drift banner when a field is temporarily made invalid.
  4. Write a `pytest` test confirming a mid-solve cancel terminates the `spawn` worker cleanly within $2\,\text{s}$.

### Phase 2: Hardened `/api/dev/*` Endpoints & Comment Mode Overlay

**Goal:** Zero-production-footprint dev API + full Comment Mode freeze/annotate/save loop writing structured bundles to `.nanopnp/feedback/`.

* **Backend Files (registered *only* when `NANOPNP_DEV=1`):**
  * `src/nanopnp/dev/middleware.py` — Defense-in-depth middleware enforcing loopback `Host` regex, `Origin` allowlist, `Sec-Fetch-Site != cross-site`, required `X-Nanopnp-Dev: 1`, no wildcard CORS, and `X-Frame-Options: DENY` / `nosniff` / `no-store`.
  * `src/nanopnp/dev/feedback_store.py` — Strict regex validation for `slug` and `session_id`, `Path.resolve().is_relative_to(feedback_root)` assertions, atomic writes for `session.json` + `captures/NN-{raw,annotated}.png`, and deterministic `REPORT.md` renderer.
  * `src/nanopnp/dev/routes.py` — Implements `/api/dev/reset`, `/api/dev/fixtures`, `/api/dev/fixtures/{name}/load` (routed through Pydantic v2 validation), and `/api/dev/feedback/sessions` (`GET`/`POST`/`PATCH` + `multipart/form-data` `/captures`).

* **Frontend Files (dynamically imported *only* under `if (import.meta.env.DEV)`):**
  * `frontend/src/viewport/devCapture.ts` — Exposes:
    * `captureWebGLFrame()`: synchronous `renderer.render(scene, camera)` + immediate offscreen canvas `drawImage` in the same JS task (`preserveDrawingBuffer: false`).
    * `raycastAtCanvasUV(u, v)`: returns `{ camera, hit_object_name, hit_object_id, world_xyz }`.
    * `window.__NANOPNP_DEV__ = { getSceneSummary }`.
    * Plus standard viewport camera preset buttons (`camera-preset-iso`, `camera-preset-throat`, `camera-preset-axis`, `camera-reset`).
  * `frontend/src/dev/telemetry.ts` — Dev-only interceptor holding ring buffers for the last 50 `console.warn`/`error`/rejections and last 25 failed HTTP/WS events.
  * `frontend/src/dev/sourceInspect.ts` — Resolves DOM target `data-testid`, CSS selector, Preact dev VNode `__source` (`file:line`) + component ancestry (via `preact/debug`), and compact computed styles.
  * `frontend/src/dev/commentMode/CommentModeRoot.tsx` — Freeze-at-toggle SnapDOM (`@zumer/snapdom`) + WebGL composite onto `rawCanvas`, `document.elementsFromPoint` hit-testing through the freeze surface, Point Pin / Region Box / Capture View modes, multi-pin staging, Copy Markdown, offscreen annotated PNG rendering, `multipart/form-data` upload with inline error + Retry Save, and `sessionStorage` session/author persistence.

* **Phase 2 Verification Gate:**
  1. Run `npm run build` and grep `dist/` for `comment-mode-toggle` and `__NANOPNP_DEV__` -> confirm **zero matches** (100% tree-shaken).
  2. Run `pytest` on `/api/dev/*` verifying: 404 when `NANOPNP_DEV` is unset; 403 on bad `Host`, missing `X-Nanopnp-Dev`, cross-site `Sec-Fetch-Site`, or `../` path traversal in `slug`/`session_id`.
  3. Manually toggle `Ctrl+Shift+K`, drop a UI pin and a Three.js mesh pin, save capture, and inspect `.nanopnp/feedback/<session>/captures/01-raw.png`, `01-annotated.png`, `session.json` (confirming `source_location` and `world_xyz`), and `REPORT.md`.

### Phase 3: Coarse-Mesh Real-Solver Fixtures & Reference Generator

**Goal:** Fast, real NGSolve fixtures (`< 8 s`) with anchored physical sanity bounds.

* **Files to Create:**
  * `.agents/e2e/fixtures/cylindrical-coarse.json` (canonical $+100\,\text{mV}$ case, calibrated to $< 8\,\text{s}$)
  * `.agents/e2e/fixtures/cylindrical-reverse-bias.json` ($-100\,\text{mV}$ twin)
  * `.agents/e2e/fixtures/cylindrical-cancel-test.json` (bounded $15\text{–}20\,\text{s}$ mesh/iteration cap for Scenario 04)
  * `.agents/e2e/fixtures/invalid-schema-sample.json` (deliberately invalid fields for Scenario 02)
  * `src/nanopnp/dev/generate_e2e_refs.py` — Runs the verified Python core solver on solvable fixtures and writes `*.ref.json` with explicit `conventions`, `surface_charge_regime`, CLI-computed padded `potential_mV_range`, `current_nA_range`, and mesh node count bands.

* **Phase 3 Verification Gate:**
  1. Run `python -m nanopnp.dev.generate_e2e_refs .agents/e2e/fixtures/` and confirm `cylindrical-coarse.json` & `cylindrical-reverse-bias.json` each solve in $< 8\,\text{s}$ with opposite ionic current signs.
  2. Load `invalid-schema-sample.json` via `/api/dev/fixtures/invalid-schema-sample.json/load` and verify structured HTTP `422`.

### Phase 4: Fail-Closed Read-Only Hook & Antigravity QA Calibration

**Goal:** Lock down `nanopnp-qa` with the `PreToolUse` hook and complete one live `/e2e-qa` -> `/triage-feedback` loop.

* **Files to Create / Update:**
  * `.agents/hooks/qa_readonly_guard.py` — Reads the Antigravity `PreToolUse` JSON payload from `stdin`. When active for a QA run (e.g., via session/agent context or env flag), denies `write_file`/`edit_file` outright and inspects `run_command` strings against a tight allowlist (blocking redirections/writes outside `.nanopnp/feedback/`). Wrapped in a top-level `try/except` that **always exits `0` with `{"decision": "deny", "reason": "..."}`** on any parse error (fail-closed).
  * `.agents/hooks.json` — Flip `"enabled": true` once `qa_readonly_guard.py` is unit-tested.
  * `.agents/e2e/scenarios/01-*.md` – `06-*.md` — Flip `status: planned` -> `status: active` **only** for views already implemented in your web GUI.

* **Phase 4 Verification Gate:**
  1. Unit-test `qa_readonly_guard.py` by piping mock `write_file`, `run_command` (`rm`, `sed -i`, `echo > src/foo.py`), and malformed JSON to `stdin`, asserting `{"decision": "deny"}` in every case.
  2. Run `nanopnp-qa` via `/e2e-qa 01` on a single active scenario, verify `summary.json` has `source_integrity_ok: true` and annotated PNGs are non-blank.
  3. Open a coding session and run `/triage-feedback` on that bundle to verify end-to-end resolution.

## 3. Ready-to-Use Prompts for Claude Code / Antigravity

Once unpacked into `willemsk/nanopnp`, feed these prompts sequentially to your local coding agent (one branch per phase):

### Prompt 0 — Repo Reality Check (Run First)

> Read `docs/specs/dev-tooling-and-qa.md` and inspect the current `willemsk/nanopnp` repository structure (CLI entry point, FastAPI routes, NGSolve solver invocation, Vite/Preact/Three.js frontend layout). Produce a short gap/mapping report listing exact existing file paths, which E2E scenarios (`01`–`06`) correspond to already-implemented web GUI features, and any minor path or schema adjustments needed before starting Phase 1. Do not edit code yet.

### Prompt 1 — Implement Phase 1 (`nanopnp dev` + Isolated Solver + Reload Sync)

> Implement Phase 1 of `docs/specs/dev-tooling-and-qa.md` on a new branch `feat/dev-server-and-reload`. Follow every requirement in Sections 2.1–2.4: process-group launcher with `--isolated` + Vite `--strictPort` + `instance_id` readiness check, `uvicorn[standard]` (`watchfiles`) scoped strictly to `src/nanopnp/`, `multiprocessing` (`spawn`) solver isolation with clean cancel/terminate, Preact Signal HMR preservation via `import.meta.hot.data`, cold-start vs. restart `boot_id` state machine (`interrupted` solver handling, `BroadcastChannel` sync, `422` schema-drift banner), Paste/Copy Case JSON modal, and `nanopnp dev clean-feedback`. Add `pytest` coverage and verify all Phase 1 gates before finishing.

### Prompt 2 — Implement Phase 2 (Hardened `/api/dev/*` + Comment Mode)

> Implement Phase 2 of `docs/specs/dev-tooling-and-qa.md` on a new branch `feat/comment-mode`. Build the `NANOPNP_DEV=1` backend routes and defense-in-depth loopback middleware (`Host`, `Origin`, `Sec-Fetch-Site`, `X-Nanopnp-Dev: 1`, strict path-traversal guards), plus the `import.meta.env.DEV`-gated Comment Mode overlay using SnapDOM + same-task WebGL `render()->drawImage`, `elementsFromPoint` + `raycastAtCanvasUV`, dev `source_location` + Preact component path + computed styles, viewport camera presets + `window.__NANOPNP_DEV__`, multi-pin staging, Copy Markdown, and `multipart/form-data` capture upload with retry. Prove via `npm run build` that zero dev/comment code enters `dist/`, and add `pytest` security tests for `/api/dev/*`.

### Prompt 3 — Implement Phase 3 (Coarse Fixtures & Reference Bounds)

> Implement Phase 3 of `docs/specs/dev-tooling-and-qa.md` and `.agents/e2e/fixtures/README.md` on a new branch `feat/e2e-fixtures`. Create `cylindrical-coarse.json`, `cylindrical-reverse-bias.json`, `cylindrical-cancel-test.json` (bounded $15\text{–}20\,\text{s}$ runtime), and `invalid-schema-sample.json`, plus `python -m nanopnp.dev.generate_e2e_refs`. Run the generator to produce `*.ref.json`, confirm forward/reverse coarse solves complete in $< 8\,\text{s}$ with opposite ionic current signs, and verify `invalid-schema-sample.json` returns `422` through `/api/dev/fixtures/.../load`.

### Prompt 4 — Implement Phase 4 (Fail-Closed Hook & Live QA Calibration)

> Implement Phase 4 of `docs/specs/dev-tooling-and-qa.md`: write `.agents/hooks/qa_readonly_guard.py` (fail-closed `PreToolUse` guard exiting `0` with `{"decision": "deny"}` on disallowed writes or parse errors), add unit tests for the hook, enable `.agents/hooks.json`, and flip `status: active` on every `.agents/e2e/scenarios/0*.md` whose GUI view is implemented. Verify `nanopnp-qa`'s frontmatter tool names against the local Antigravity CLI/IDE version, then run a single-scenario `/e2e-qa` smoke test to confirm the full loop.
