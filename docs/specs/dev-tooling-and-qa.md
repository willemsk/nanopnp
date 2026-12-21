# Nanopnp Developer Tooling, Comment Mode, and E2E QA Specification

**Status:** Approved, Hardened & SOTA-Aligned Blueprint (v1.2)
**Repository:** `willemsk/nanopnp`
**Stack:** FastAPI / Starlette (Pydantic v2, NGSolve) + Vite (7.3.2+ / 8.0.5+) / Preact (Signals) / TypeScript / Three.js

---

## 1. Overview & Architecture Goals

This specification defines three tightly integrated developer-experience pillars for `nanopnp`:

1. **Unified Dev Server (`nanopnp dev`):** Single-command hot-reload environment uniting Vite HMR and `uvicorn --reload` (`watchfiles`) with process-isolated NGSolve solves and ephemeral port isolation for agent runs.
2. **Comment Mode (Dev-Only Overlay):** In-browser visual annotation, source-location, and telemetry capture tool shared asynchronously by humans and computer-use agents, writing structured feedback bundles directly to local disk.
3. **Antigravity Exploratory & Visual E2E QA (`nanopnp-qa`):** Read-only QA agent (enforced via official `tools:` allowlist, `PreToolUse` hook, and working-tree content fingerprint), modular Agent Skills (`.agents/skills/`), coarse-mesh real-solver fixtures, and a closed triage loop for coding agents.

### Architectural Invariants
* **Zero Production Footprint:** Comment Mode UI, dev helper controls, JSX source-location tagging, and `window.__NANOPNP_DEV__` are tree-shaken out of production bundles via `import.meta.env.DEV`. Backend `/api/dev/*` routes are registered only when `NANOPNP_DEV=1`, bound strictly to `127.0.0.1`, and hardened against loopback CSRF, DNS rebinding, clickjacking, and path traversal.
* **No Direct-API Bypass for QA Captures:** Both human reviewers and computer-use agents file visual/UX/physics annotations exclusively through the Comment Mode UI so browser compositing, DOM/3D anchoring, and client telemetry are always exercised identically.
* **Strict Tester/Fixer Separation:** The QA agent never modifies `nanopnp` source code; remediation happens in a separate coding session via the `/triage-feedback` skill (`.agents/skills/triage-feedback/SKILL.md`).
* **Gitignored Artifacts:** All feedback bundles and QA summaries live under `.nanopnp/feedback/` (must be listed in `.gitignore`).

---

## 2. Pillar 1: Unified Dev Server (`nanopnp dev`)

### 2.1 CLI Interface
Add a `dev` command group to the `nanopnp` CLI:

```bash
# Manual development (predictable default ports)
nanopnp dev [--port 5173] [--api-port 8000] [--open]

# Isolated run for Antigravity / parallel sessions (ephemeral free ports)
nanopnp dev --isolated

# Cleanup utility for gitignored feedback artifacts
nanopnp dev clean-feedback [--older-than 7d] [--resolved-only] [--all] [--dry-run] [--force]
```

#### `clean-feedback` Safety Rules
* **Age Calculation:** `--older-than` evaluates the **latest filesystem `mtime`** across all files inside each session/run directory (never relying solely on directory name timestamps).
* **Active-Session Guard:** Directories modified within the last **10 minutes** are skipped automatically to protect in-progress manual or QA sessions unless `--force` is passed.
* **Dry Run:** `--dry-run` prints the exact directories that would be deleted and exits without touching disk.

### 2.2 Process Lifecycle, Port Safety & Solver Isolation
* **Single Managed Process Group:** `nanopnp dev` spawns both `uvicorn` and Vite (`npm run dev` / `pnpm dev`) inside a single OS process group (`start_new_session=True` on POSIX; Job Object on Windows). Receiving `SIGINT` or `SIGTERM` cleanly terminates both child trees (including any active solver subprocesses) and waits for shutdown.
* **Environment Wiring & Vite Security:**
  * Generates a unique `NANOPNP_DEV_INSTANCE_ID` (UUIDv4) per launcher invocation.
  * Sets `NANOPNP_DEV=1` and binds `uvicorn` strictly to `127.0.0.1:<api_port>`.
  * Passes `VITE_API_PORT=<api_port>` and launches Vite (pinned to Vite 7.3.2+ or 8.0.5+ to avoid CVE-2026-39364) with `--host 127.0.0.1 --port <frontend_port> --strictPort` so Vite **never** silently port-hops on collision.
  * `vite.config.ts` keeps `server.fs.strict: true`, never sets `server.allowedHosts: true` (allowing only `localhost` / `127.0.0.1`), and proxies `/api/*` (HTTP) and `/ws/*` (WebSocket) to `http://127.0.0.1:<api_port>`.
* **`--isolated` Readiness Contract (TOCTOU-Safe):**
  * Allocates two free ephemeral loopback ports and retries up to 3 times if either child fails to bind due to a port race.
  * Polls `GET http://127.0.0.1:<frontend_port>/api/health` (through Vite's proxy) until it returns `200 OK` with `{ "status": "ok", "boot_id": "<uuid>", "instance_id": "<NANOPNP_DEV_INSTANCE_ID>" }`, guaranteeing both Vite and the exact spawned FastAPI backend are live and wired together.
  * Prints a single machine-parseable readiness line to `stdout`:
    ```text
    NANOPNP_DEV_READY url=http://127.0.0.1:<frontend_port> api=http://127.0.0.1:<api_port> instance_id=<uuid>
    ```
* **Strict Backend Watch Scope (Clean Restart over In-Process HMR):**
  * Require `uvicorn[standard]` with Rust-based `watchfiles`, launched with `--reload --reload-dir src/nanopnp --reload-include '*.py'` and explicit `--reload-exclude` for `.nanopnp`, `frontend`, `.agents`, and `tests`. Writing feedback bundles must never trigger a Python reload.
  * *Architectural Note:* In-process Python HMR (`uvicorn-hmr`) is **deliberately rejected** because `nanopnp` embeds NGSolve/Netgen C++ (`pybind11`) extensions where live module reloading risks C++ singleton leaks, broken class identity checks, and segfaults.
* **Process-Isolated NGSolve Solver Execution (`spawn`):**
  * CPU-bound NGSolve meshing and ePNPNS solves **must** run in a dedicated `multiprocessing.Process` created via `multiprocessing.get_context("spawn")` (never inside FastAPI's `asyncio` event loop, a `ThreadPoolExecutor`, or `fork()` which can deadlock OpenMP/TBB threads).
  * This keeps `/ws/events` heartbeats 100% responsive and ensures **Cancel** and `POST /api/dev/reset` can signal cooperative cancellation via IPC and cleanly `.terminate()` the worker process after a brief grace timeout (e.g., $1\,\text{s}$), making Scenario 04 cancellation rock-solid.

### 2.3 Hot Reload, Preact Signal Preservation & Schema-Drift State Machine
1. **Frontend Edits & Signal Preservation:**
   * Handled by Vite HMR via `@preact/preset-vite` (which enables Prefresh and auto-imports `preact/debug` in dev).
   * **Signal HMR Isolation Rule:** Because module-level Preact signals reset to initial values whenever their defining module hot-reloads, core workspace signals (`activeCase`, `isDirty`, `solverStatus`, `cameraPreset`) **must** live in a dedicated `frontend/src/state/store.ts` module that preserves signal state across HMR updates via `import.meta.hot?.data` (`import.meta.hot.dispose(...)`).
2. **Backend Restarts:** In-memory NGSolve solver subprocesses and cached meshes are dropped cleanly on Python reload. Each backend boot generates a fresh `boot_id` returned by `/api/health` and the initial `/ws/events` hello frame.
3. **Cold Start vs. Restart Transition:**
   * **Cold start (`prevBootId === null`):** Record `prevBootId = boot_id` and fetch initial state via `GET /api/schema` and `GET /api/case`. Never push frontend state on cold start.
   * **Backend restart (`prevBootId !== null && prevBootId !== newBootId`):**
     1. Update `prevBootId = newBootId`.
     2. Display a non-blocking `"Backend restarted"` toast.
     3. If the frontend solver state was `"running"`, transition it immediately to `"interrupted"` with a clear notification (preventing stuck spinners for dropped jobs).
     4. Re-fetch `GET /api/schema` to refresh parameter metadata.
     5. **Multi-Tab Safe Case Re-Sync:** Re-push the active in-memory Preact case document via `PUT /api/case` **only** if this tab holds local unsaved edits (`isDirty === true`) or wins a `BroadcastChannel("nanopnp-dev-sync")` leader claim; non-leader clean tabs simply re-fetch `GET /api/case`.
4. **Schema-Drift Handling (`422 Unprocessable Entity`):**
   * If a backend Pydantic v2 edit makes the unsaved frontend case invalid, `PUT /api/case` returns `422` with structured Pydantic error details.
   * The frontend **must not** overwrite or discard the user's in-memory case document.
   * Instead, it renders a non-destructive top banner (`data-testid="schema-drift-banner"`) listing the validation errors with two explicit actions:
     * **Reset to default case** (`data-testid="schema-drift-reset"`)
     * **Export unsaved JSON** (`data-testid="schema-drift-export"`)

### 2.4 Standard Case JSON Import / Export (No OS Dialog Dependency)
To support fast manual debugging and computer-use browser sessions where native OS file pickers (`<input type="file">`) and `~/Downloads` are sandboxed, the standard Load/Save UI includes a **"Paste / Copy Case JSON"** modal alongside file upload/download:
* `[data-testid="case-import-json-open"]` / `[data-testid="case-import-json-input"]` / `[data-testid="case-import-json-apply"]`
* `[data-testid="case-export-json-open"]` / `[data-testid="case-export-json-output"]` / `[data-testid="case-export-json-copy"]`

---

## 3. Pillar 2: Comment Mode & Dev Control Strip

### 3.1 Build Gating & Loopback Security Hardening
* **Frontend Tree-Shaking:** Entry point dynamically mounts `<CommentModeRoot />`, the compact dev utility strip, and `window.__NANOPNP_DEV__` strictly inside `if (import.meta.env.DEV)`.
* **Dev-Only Source-Location & Component Introspection (AFS-Inspired):**
  * In dev mode only, configure a tiny Vite JSX dev transform (or read Preact's dev VNode `__source` metadata via `preact/debug`) so DOM annotations automatically resolve **source file and line number** (e.g., `frontend/src/components/ParameterPanel.tsx:42`), **Preact component ancestry**, and **compact computed CSS styles** (`fontSize`, `color`, `padding`, `overflow`, `boundingBox`). This gives coding agents direct file/line jump targets without grepping CSS selectors.
* **Three.js Dev Capture & Scene Introspection Hooks:** Strictly under `import.meta.env.DEV`, the viewport exposes:
  * **Zero-Overhead WebGL Frame Grab (`captureWebGLFrame()`):** Keep `preserveDrawingBuffer: false` (default—avoiding per-frame GPU copy overhead on tiled/Apple Silicon GPUs). On capture, synchronously call `renderer.render(scene, camera)` (or `composer.render()`) and immediately composite `renderer.domElement` via `ctx.drawImage(...)` / `toBlob(...)` **in the exact same JavaScript task** before browser presentation, preserving MSAA and tone-mapped sRGB output.
  * **Raycast Helper (`raycastAtCanvasUV(u, v)`):** Queries the paused scene with the current camera for `hit_object_name`, `hit_object_id`, and `world_xyz`.
  * **Read-Only Debug Bridge (`window.__NANOPNP_DEV__`):** Exposes `getSceneSummary()` (loaded mesh names, vertex/node counts, camera pose, active field name, scalar min/max) as an optional precision boost for Chrome DevTools MCP (never required by the App built-in browser).
  * **UI Camera Presets:** Standard viewport toolbar buttons (`[data-testid="camera-preset-iso"]`, `[data-testid="camera-preset-throat"]`, `[data-testid="camera-preset-axis"]`, `[data-testid="camera-reset"]`) benefit both human scientists and automated visual QA by avoiding flaky mouse-orbit drags.
* **Backend `/api/dev/*` Hardening (2026 Loopback SOTA):**
  1. Mounted exclusively when `os.environ.get("NANOPNP_DEV") == "1"`.
  2. **Defense-in-Depth Middleware (Anti-DNS-Rebinding, Anti-CSRF, Anti-Clickjacking):** Reject any `/api/dev/*` request unless **all** of the following hold:
     * `Host` header matches strictly `^(127\.0\.0\.1|localhost)(:\d+)?$` (defeats DNS rebinding, where `Sec-Fetch-Site` is spoofed as `same-origin`).
     * `Sec-Fetch-Site` (when present) is **not** `cross-site`.
     * `Origin` header (when present) matches `^http://(127\.0\.0\.1|localhost)(:\d+)?$`.
     * Custom header `X-Nanopnp-Dev: 1` is present (forces CORS preflight and blocks simple cross-origin browser CSRF).
     * Wildcard CORS (`Access-Control-Allow-Origin: *`) is **never** enabled on `/api/dev/*`.
     * Responses include `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, and `Cache-Control: no-store`.
  3. **Path-Traversal Guard:**
     * `slug` is normalized and validated against `^[a-z0-9][a-z0-9-]{0,63}$`.
     * `session_id` is validated against `^\d{8}-\d{6}-[a-z0-9][a-z0-9-]{0,63}$`.
     * Every filesystem read/write/patch asserts `resolved_path.resolve().is_relative_to(feedback_root.resolve())`.

### 3.2 Freeze-on-Toggle UX, SnapDOM Compositing & Multi-Pin Staging
* **Activation:** Keyboard shortcut `Ctrl+Shift+K` or the bottom-right dev pill (`[data-testid="comment-mode-toggle"]`).
* **Author Attribution:** Read from URL query param `?author=nanopnp-qa` (persisted to `sessionStorage` under `nanopnp.commentAuthor`), falling back to `"nanopnp-qa"` if the session slug begins with `qa-`, and `"human"` otherwise. Displayed in `[data-testid="comment-author-badge"]`.
* **True Freeze-at-Toggle Compositing:**
  1. Immediately upon activating Comment Mode—**before** rendering the Comment Mode toolbar or backdrop—the client captures the **canonical raw frame** (`rawCanvas`) at exact viewport dimensions (`width * dpr`, `height * dpr`):
     * Captures the live Three.js WebGL frame via same-task `captureWebGLFrame()`.
     * Rasterizes the DOM using **SnapDOM** (`@zumer/snapdom`, zero core deps, auto-embedded web fonts, accurate live input values; `modern-screenshot` as fallback), excluding `[data-comment-mode-root]`, and composites the WebGL frame at its exact `canvas.getBoundingClientRect() * dpr` rect so WebGL content is never blank and DPR scaling matches pixel-for-pixel.
  2. Displays `rawCanvas` as the frozen interactive backdrop (`[data-testid="comment-freeze-surface"]`), locking tooltips, hover states, and active renders in place while underlying page interaction pauses.
  3. **Hit-Testing Through the Freeze Layer:** On click or drag, the overlay resolves targets by:
     * Calling `document.elementsFromPoint(clientX, clientY)` while filtering out `[data-comment-mode-root]` to find the exact underlying DOM element (`data-testid`, CSS selector, Preact component path, dev `source_location`, compact computed styles, snippet).
     * If the hit element is the Three.js `<canvas>`, converting `(clientX, clientY)` to canvas-normalized `(u, v)` and calling `raycastAtCanvasUV(u, v)` for camera pose, hit mesh name/ID, and `world_xyz`.
* **Session Persistence:** Active `session_id` is stored in `sessionStorage` under `nanopnp.commentSessionId` (surviving Vite HMR/reloads) and displayed read-only in `[data-testid="comment-session-id"]`.
* **Annotation Primitives, Multi-Pin Staging & Copy Markdown:**
  1. **Point Pin** (`mode="pin"`): Single click places a numbered badge at normalized `(x, y)` in $[0, 1]^2$.
  2. **Region Box** (`mode="region"`): Click-and-drag draws a normalized bounding box `(x, y, w, h)` in $[0, 1]^2$.
  3. **Capture View (No Pin)** (`mode="view"`): Whole-screen observation with no pointer placement required (zero-drag friendly for agents).
  * Each annotation carries a `tag` (`bug`, `ux`, `physics`, or `polish`), `status` (`pending | acknowledged | resolved | dismissed`, defaulting to `pending`), and comment body.
  * Clicking **Add Annotation** (`[data-testid="comment-add-annotation"]`) stages the current pin/box into `[data-testid="comment-annotation-list"]` so multiple numbered annotations can be attached to one frozen frame.
  * Clicking **Copy Markdown** (`[data-testid="comment-copy-markdown"]`) copies the structured agent-ready Markdown summary (including `source_location`, selectors, and active session path) directly to the clipboard for instant manual paste into Claude Code or Antigravity.
  * Clicking **Save Capture** (`[data-testid="comment-save-capture"]`) automatically commits any currently drafted (un-staged) annotation too, keeping single-pin and Capture View workflows 1-click fast.
* **Offscreen Annotated Rendering & Resilient Upload:**
  * On **Save Capture**, the client never re-rasterizes the live DOM:
    * `raw_png`: encoded via `rawCanvas.toBlob("image/png")`.
    * `annotated_png`: drawn offscreen onto a clone of `rawCanvas` with crisp numbered badges/boxes indexed to `annotations[]`, then encoded via `toBlob("image/png")`.
  * Uploaded via `multipart/form-data` (`raw_png`, `annotated_png`, `payload` JSON) with header `X-Nanopnp-Dev: 1`.
  * **Failure Recovery:** If the upload returns non-2xx or times out (e.g., backend mid-reload), Comment Mode **stays open** with all annotations and the frozen canvas intact, displaying an inline error banner and **Retry Save** button (`[data-testid="comment-save-retry"]`). Only on HTTP `200`/`201` does Comment Mode exit back to live interaction.

### 3.3 Required `data-testid` & ARIA Contract (Agent Ergonomics)
All dev controls expose explicit `data-testid` and ARIA roles/names so both Chrome DevTools MCP and the Antigravity App built-in browser work reliably without `evaluate_script`:

| Element | `data-testid` | Accessible Role / Name |
| :--- | :--- | :--- |
| Dev pill toggle | `comment-mode-toggle` | `button` / `"Toggle Comment Mode"` |
| Active session ID badge | `comment-session-id` | `status` / `"Active Session ID"` |
| Author attribution badge | `comment-author-badge` | `status` / `"Session Author"` |
| Session slug input | `comment-session-slug` | `textbox` / `"Session Name"` |
| New session button | `comment-new-session` | `button` / `"New Session"` |
| End session button | `comment-end-session` | `button` / `"End Session"` |
| Mode: Point Pin | `comment-tool-pin` | `radio` / `"Point Pin"` |
| Mode: Region Box | `comment-tool-region` | `radio` / `"Region Box"` |
| Mode: Capture View | `comment-tool-view` | `radio` / `"Capture View"` |
| Tag selector | `comment-tag-select` | `combobox` / `"Annotation Tag"` |
| Comment textarea | `comment-body-input` | `textbox` / `"Comment"` |
| Stage annotation button | `comment-add-annotation` | `button` / `"Add Annotation"` |
| Staged annotations list | `comment-annotation-list` | `list` / `"Staged Annotations"` |
| Copy Markdown button | `comment-copy-markdown` | `button` / `"Copy Markdown"` |
| Save capture button | `comment-save-capture` | `button` / `"Save Capture"` |
| Retry save button (on error) | `comment-save-retry` | `button` / `"Retry Save"` |
| Cancel / exit button | `comment-cancel` | `button` / `"Cancel"` |
| Freeze canvas surface | `comment-freeze-surface` | `region` / `"Annotation Surface"` |
| Dev fixture picker | `dev-fixture-select` | `combobox` / `"Load Dev Fixture"` |
| Dev fixture load button | `dev-fixture-load` | `button` / `"Load Fixture"` |
| Dev backend reset button | `dev-reset-backend` | `button` / `"Reset Backend State"` |
| Dev solver step delay input | `dev-step-delay-ms` | `spinbutton` / `"Solver Step Delay (ms)"` |
| Viewport camera presets | `camera-preset-iso`, `camera-preset-throat`, `camera-preset-axis`, `camera-reset` | `button` / `"Isometric View"`, `"Throat Closeup"`, `"Axisymmetric View"`, `"Reset Camera"` |

### 3.4 Anchoring & Telemetry Capture

#### UI vs. Three.js Anchoring
* **UI Panels:** `target_type: "dom"`, nearest `data-testid` (if any), compact CSS selector, element tag/text snippet, dev `source_location` (`"frontend/src/...tsx:line"` or `null`), `component_path` (array of Preact component names), `computed_styles` (compact layout/typography subset), and viewport-normalized `(x, y)` in $[0, 1]^2$ (plus `[w, h]` for `region` boxes).
* **Three.js Viewport:** `target_type: "three_viewport"`, normalized viewport `(x, y)`, canvas-normalized `(u, v)`, active camera pose (`position`, `target`, `up`, `fov` / orthographic bounds), and raycast hit metadata:
  * `hit_object_name: str | null`
  * `hit_object_id: str | null`
  * `world_xyz: [float, float, float] | null`
  * *(Live physical scalar sampling at hit coordinates—e.g., $\phi$ or $c_i$—is intentionally deferred past v1.)*

#### Client-Side Telemetry Buffer
In dev mode, a lightweight telemetry interceptor maintains:
* Ring buffer of the last 50 `console.warn` / `console.error` / unhandled rejection events.
* Ring buffer of the last 25 failed HTTP responses (`status >= 400`) and WebSocket disconnect/error events.
* Active case JSON (from Preact signals), solver status (`idle | running | completed | cancelled | interrupted | error`, `run_id`, and scalar summary metrics), viewport size, `devicePixelRatio`, and current URL.
* **Explicit Exclusion:** Raw binary `ArrayBuffer` field arrays are never serialized into feedback bundles.

### 3.5 Backend Dev API (`/api/dev/*`)
All routes require `NANOPNP_DEV=1` and pass the loopback defense-in-depth middleware (`Host`, `Origin`, `Sec-Fetch-Site`, `X-Nanopnp-Dev: 1`):
* `POST /api/dev/reset` -> Signals cancellation and terminates any active NGSolve solver subprocess, clears cached meshes/results in backend memory, resets solver step delay to `0`, and restores the clean default case.
* `GET /api/dev/fixtures` -> Lists committed JSON fixtures discovered under `.agents/e2e/fixtures/*.json` (excluding `*.ref.json`).
* `POST /api/dev/fixtures/{name}/load` -> Loads the named fixture file from `.agents/e2e/fixtures/` through the exact same Pydantic v2 validation path as `/api/case` (returning `422` for deliberately invalid fixtures like `invalid-schema-sample.json` so validation UX is exercised faithfully).
* `POST /api/dev/feedback/sessions` -> Validates `slug` (`^[a-z0-9][a-z0-9-]{0,63}$`), creates `.nanopnp/feedback/<YYYYMMDD-HHMMSS>-<slug>/`, and initializes `session.json` + `REPORT.md`. Returns `{ session_id, dir_path }`.
* `POST /api/dev/feedback/sessions/{session_id}/captures` -> Accepts `multipart/form-data` (`raw_png`, `annotated_png`, `payload` JSON), writes `captures/NN-raw.png` and `captures/NN-annotated.png`, appends to `session.json`, and regenerates `REPORT.md`.
* `PATCH /api/dev/feedback/sessions/{session_id}` -> Updates session `status` (`open` | `resolved`), `resolution_notes`, and/or per-annotation statuses (`pending | acknowledged | resolved | dismissed`), and regenerates `REPORT.md`.
* `GET /api/dev/feedback/sessions` -> Lists existing sessions with `session_id`, `slug`, `status`, `author`, `dir_path`, and capture counts.

### 3.6 Feedback Bundle Directory Layout & `session.json` Schema

```text
.nanopnp/feedback/
  20261221-113000-mesh-clipping/
    session.json
    REPORT.md
    captures/
      01-raw.png
      01-annotated.png
```

```json
{
  "schema_version": "1.2",
  "session_id": "20261221-113000-mesh-clipping",
  "slug": "mesh-clipping",
  "status": "open",
  "resolution_notes": null,
  "author": "human",
  "created_at": "2026-12-21T11:30:00Z",
  "updated_at": "2026-12-21T11:32:14Z",
  "git": {
    "branch": "main",
    "sha": "a1b2c3d",
    "dirty": false
  },
  "captures": [
    {
      "index": 1,
      "timestamp": "2026-12-21T11:30:12Z",
      "raw_image": "captures/01-raw.png",
      "annotated_image": "captures/01-annotated.png",
      "annotations": [
        {
          "id": "ann_01_01",
          "number": 1,
          "kind": "pin",
          "tag": "ux",
          "status": "pending",
          "resolution_note": null,
          "comment": "Pore throat clips when zooming in past 5x.",
          "anchor": {
            "target_type": "three_viewport",
            "viewport_xy": [0.54, 0.48],
            "canvas_uv": [0.61, 0.52],
            "source_location": "frontend/src/viewport/NanoporeCanvas.tsx:118",
            "component_path": ["App", "Workspace", "NanoporeCanvas"],
            "computed_styles": null,
            "camera": {
              "position": [0.0, 0.0, 25.0],
              "target": [0.0, 0.0, 0.0],
              "up": [0.0, 1.0, 0.0],
              "fov": 45.0
            },
            "hit_object_name": "pore_membrane_mesh",
            "hit_object_id": "mesh-01",
            "world_xyz": [0.12, -0.04, 1.85]
          }
        }
      ],
      "telemetry": {
        "url": "http://127.0.0.1:5173/",
        "viewport": { "width": 1440, "height": 900, "dpr": 2.0 },
        "solver": {
          "status": "completed",
          "run_id": "run_01J...",
          "summary_metrics": { "current_nA": 1.42, "dofs": 18420 }
        },
        "active_case": {},
        "console_errors": [],
        "network_errors": []
      }
    }
  ]
}
```

---

## 4. Pillar 3: Antigravity E2E QA System

* **Agent Definition:** `.agents/agents/nanopnp-qa/agent.md` using official Antigravity YAML frontmatter (`mainAgent: true`, `subagent: true`, explicit read-only `tools:` allowlist omitting `write_file`/`edit_file`, `commandExecutionPolicy: sandbox`, and `skills: [//.agents/skills/e2e-qa]`).
* **Lifecycle Hook Guard:** `.agents/hooks.json` configures a fail-closed `PreToolUse` safety gate for QA runs alongside the pre/post working-tree content-fingerprint check.
* **Agent Skills (Replacing Deprecated `.agents/workflows/`):**
  * `.agents/skills/e2e-qa/SKILL.md` (invoked via `/e2e-qa`): Runs single-scenario or full-suite exploratory E2E QA with isolated server lifecycle (`nanopnp dev --isolated` logging inside `.nanopnp/feedback/qa-<timestamp>/dev-server.log`, or `--url` override), browser + backend (`POST /api/dev/reset`) isolation between scenarios, optional built-in `browser` subagent delegation per scenario, native Antigravity Walkthrough artifact, and `.nanopnp/feedback/qa-<timestamp>/summary.json` + `SUMMARY.md`. *(If the suite grows large enough to benefit from parallel browser workers, this skill can later be orchestrated via Antigravity Dynamic Workflows `/run-workflow`.)*
  * `.agents/skills/triage-feedback/SKILL.md` (invoked via `/triage-feedback`): Enables coding agents (Antigravity or Claude Code) to ingest `REPORT.md`, `session.json`, `summary.json`, and annotated PNGs, jump straight to `source_location`, implement fixes, graduate deterministic regressions into `pytest`/CI smoke tests, and transition annotation/session statuses to `resolved`.
* **Scenarios & Fixtures:** Modular Markdown files in `.agents/e2e/scenarios/01-*.md` through `06-*.md` (each carrying `status: active | planned` and `fixtures` / `references` arrays) backed by committed coarse-mesh real-solver fixtures and CLI-generated reference sanity bounds in `.agents/e2e/fixtures/`.

### 4.1 Suite `summary.json` Schema

```json
{
  "schema_version": "1.2",
  "run_id": "qa-20261221-120000",
  "started_at": "2026-12-21T12:00:00Z",
  "finished_at": "2026-12-21T12:03:45Z",
  "git": {
    "branch": "main",
    "sha": "a1b2c3d",
    "dirty_before": false,
    "dirty_after": false,
    "tree_fingerprint_before": "<sha256>",
    "tree_fingerprint_after": "<sha256>",
    "source_integrity_ok": true
  },
  "target_url": "http://127.0.0.1:54321",
  "overall_status": "PASS | WARN | FAIL",
  "scenarios": [
    {
      "id": "04-pnp-solve-and-cancel",
      "status": "PASS | WARN | FAIL | SKIPPED",
      "duration_sec": 34.2,
      "rubric": {
        "functional": "PASS",
        "physical_sanity": "PASS",
        "visual_ux": "WARN"
      },
      "feedback_sessions": [
        ".nanopnp/feedback/20261221-120112-qa-04-pnp-solve"
      ],
      "notes": "Progress bar text slightly overlaps cancel icon at 1280px width."
    }
  ]
}
```

---

## 5. Recommended Implementation Sequence

1. **Phase 1 — Dev Server & Isolated Solver (`nanopnp dev`):** Implement process-group launcher with Vite (7.3.2+/8.0.5+) `--strictPort` + `server.fs.strict: true` + `instance_id` readiness polling, `uvicorn[standard]` (`watchfiles`) scoped to `src/nanopnp/`, `multiprocessing` (`spawn`) solver worker isolation, Preact signal HMR preservation (`import.meta.hot.data`), cold-start vs. restart `boot_id` state machine (`interrupted` solver handling + multi-tab safe re-sync), `422` schema-drift banner, and Paste/Copy Case JSON modal.
2. **Phase 2 — Hardened Dev Backend & Comment Mode UI:** Implement `NANOPNP_DEV=1` + `Host`/`Origin`/`Sec-Fetch-Site`/`X-Nanopnp-Dev: 1` + path-traversal guards on `/api/dev/*` (`reset`, `fixtures`, `feedback/*`), `.gitignore` entry for `.nanopnp/feedback/`, `nanopnp dev clean-feedback` (`--dry-run`, 10-min guard), SnapDOM + same-task WebGL `render()->drawImage` compositing, dev JSX `source_location` + Preact component ancestry + computed styles, camera presets + `window.__NANOPNP_DEV__`, multi-pin staging + Copy Markdown, `multipart/form-data` upload with retry, and `REPORT.md` generation.
3. **Phase 3 — Coarse Fixtures & Reference Generator:** Commit the lightweight fixtures (`cylindrical-coarse.json`, `cylindrical-reverse-bias.json`, `cylindrical-cancel-test.json`, `invalid-schema-sample.json`) under `.agents/e2e/fixtures/` and add `python -m nanopnp.dev.generate_e2e_refs` to generate `*.ref.json` sanity bounds with explicit electrokinetic sign conventions.
4. **Phase 4 — Antigravity QA Calibration:** Implement `.agents/hooks/qa_readonly_guard.py` wired into `.agents/hooks.json`, verify `nanopnp-qa` tool bindings, flip implemented scenarios to `status: active`, and run `/e2e-qa` + `/triage-feedback` to validate the full loop.
