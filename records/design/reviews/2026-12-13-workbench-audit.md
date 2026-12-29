# Rebuilt workbench audit: design, layout, functionality, and Phase 8 amendment input

Full design, layout, UX, robustness, and architectural audit of the rebuilt React/TypeScript
workbench (`WP8.03` to `WP8.10`: Frame, Shared Views, Molecular, Meso, Continuum, Physics, and
Study), plus a day-one blueprint for Analysis (`WP8.11` to `WP8.15`) and long-term multiscale
extensibility input prepared for a Phase 8 amendment after `WP8.11`.

**Placed** at `/np-plan amend 8` on 13 December 2026 (RUL-P8.4-1 to RUL-P8.4-13): every finding has its line, its
check against the code and its package in [the ledger](../../plans/phase-8/audit-ledger.md), and the items outside
v1's scope are in [the re-plan's note](../../plans/sessions/beyond-v1-the-audits-platform-vision.md), for the project re-plan after
Phase 8's close.

**Scope and author direction (13 December 2026).** Conducted on `main` after `WP8.10` merged,
combining frontend/backend code inspection across `web/` and `src/nanopnp/gui/workbench/` with live
headless-Chromium inspection of `nanopnp gui --state solved` at `1440 × 900` in light, dark, and
compact modes. Author direction recorded alongside this review:

- **Timing:** Apply as input to a Phase 8 amendment (amending existing packages and creating new
  packages as needed) **after `WP8.11`** (currently in progress).
- **Layout density overhaul (Wireframe A):** Approved by the author as the target shell direction
  (merge `FoldedRail` into `ActivityBar`, make `Properties` foldable with a single-row breadcrumb
  header and sticky `Build` footer, and add Zen/Focus mode).
- **Analysis (`WP8.12`) and platform items:** To be scheduled and scoped during the Phase 8
  amendment.

Items below are tagged by effort (**`[Small]`** quick polish or bug fix, **`[Medium]`** workflow,
layout, or robustness improvement, **`[Large]`** architectural or suite capability), affected
personas (**P1** method developer, **P2** collaborating computational scientist, **P3** experimental
nanopore laboratory), and suggested Phase 8 target package (`WP8.12` to `WP8.18`, new Phase 8 WP, or
post-`v0.9` / Phase 9+).

---

## 1. Executive summary

### Strengths to preserve
- **Strict `QR-13` separation:** Zero physics lives in TypeScript; suites stay thin
  (`web/plugins/physics/index.ts` is 55 lines; `web/plugins/study/index.ts` is 78 lines) over
  declarative `ServedForm` payloads and binary `Arrays` transport.
- **Accessible, clean foundation:** WCAG 2.2 AA tokens (`docs/design/tokens.css`), keyboard-first
  focus work, live KaTeX equations from physics declarations, and clean dark-theme palette balance.
- **Coherent mental model:** *"Suites in a project"* (`WB-01`) cleanly separates reusable **Build**
  models (`Molecular`, `Meso`, `Continuum`, `Physics`) from **Use** workflows (`Study`, `Analysis`).

### Five systemic tensions to resolve
1. **Left chrome starves the viewport on laptops (`604 px` fixed at `1280 px`).** Three left panels
   (`ActivityBar` + `Rail` + `Properties`) plus 5 nested heading levels in `Properties` leave only
   `~664 px` for 3D/2D views and plots, and `compact` density barely reclaims space because
   `web/src/frame/frame.css` hard-codes pixel heights and paddings.
2. **Verbose forms repeat obvious disclaimers while hiding active controls.** Repeated italic
   disclaimers (*"pnp-ns does not read this value. Choose another model in Equations."*), clipped
   buttons, non-searchable dropdowns, and non-sticky `Build` buttons force scrolling while
   `60–70%` of the right canvas sits empty on screens such as Study Setup and Electrolyte.
3. **Interactive fluency breaks during real scientific iteration.** Clicking a mesh triangle
   re-uploads the entire 120k-element mesh; changing any Mol* visual option resets the 3D camera
   (`keepCamera` bug); Plotly disables zoom, hover, and legend isolation; `Prepare structure` gives
   no live 3D preview when clicking `Estimate`/`Flip`; and there is no Undo/Redo (`Ctrl+Z`).
4. **Confirmed robustness and scaling hazards.** Silent bugs include unable-to-clear optional
   numbers, unreachable mesh probe `clear`, `overlay` reset buttons that never render, `3×`
   redundant disk validation per edit, `3×` `held_record` JSON parses per sweep row per tick
   (`REV-8.10-5`), VTK WebGL buffer leaks on `setScene()`, and missing SSE reconnect handling.
5. **Hard-coded suite and plugin ceilings limit the multiscale future.** Suites, project item kinds,
   `BottomPanel` tabs, form widgets, and Queue/streaming access are hard-coded to the six continuum
   suites, blocking future **Brownian Dynamics (BD)**, **Molecular Dynamics (MD)**, **Inverse
   Design**, and **Python/Marimo Console** plugins.

---

## 2. Live visual audit findings (`1440 × 900` Chromium captures)

Inspecting live renders of `nanopnp gui --state solved` exposed concrete visual and clipping defects
across light, dark, and compact modes:

- **`[Small]` ActivityBar label clipping (`Continuum`):** `"Continuum"` touches and clips against
  the `76 px` ActivityBar right border when selected (`web/src/frame/frame.css:51,153`).
- **`[Small]` Button overflow in `Properties` (`Molecular › Prepare structure`):** `"From this
  computer…"` overflows past the right edge of the `280 px` Properties column.
- **`[Small]` Command Palette vertical overflow (`Ctrl+K`):** `"Go to a suite"` clips below the
  bottom border of the modal container, and internal plumbing commands (`Show a field in its form`,
  `Show a tool under an item`) appear alongside user commands.
- **`[Small]` Contradictory purple ON switches (`Physics › Equations` & `Electrolyte`):** `Bulk`
  and `Wall` toggles render bright purple **ON** directly beneath `none ▼` with italic disclaimers
  repeating *"pnp-ns does not read this value. Choose another model in Equations."* under every
  correction, while the entire right canvas shows a blank `0..2` white grid.
- **`[Small]` Misleading info icon on passing gate (`Continuum › Mesh`):** `Quality gate passed`
  renders with a blue info `(i)` icon instead of green `✓` (`--ok`).
- **`[Small]` Redundant `, <model>` tab suffixes (`Study › Runs`):** Appending `, charged-tube` to
  every tab truncates all titles (`Case, charg… | Study, charg… | Convergence, cha…`). Omit the
  model suffix when all open tabs belong to the active item (show it on hover or when comparing two
  models).
- **`[Medium]` Dynamic dark-mode Plotly desync:** Switching `data-theme="dark"` leaves the Plotly
  `Convergence` canvas blinding white `#ffffff` until a full re-read. Conversely, `compact` mode
  eliminated `Runs` and `Rungs` column truncation (`Conducta` → `Conductance`, `3.14e-13 ≤` →
  `3.14e-13 ≤ 1e-06`), validating compact density as a major readability win.
- **`[Small]` Biome CSS specificity warnings:** `uv run just web` currently logs 9
  `lint/style/noDescendingSpecificity` warnings in `web/src/frame/frame.css:1952-2099`.

### Captured screens (`nanopnp gui --state solved`, `1440 × 900`)

<details>
<summary>View all 9 captured screenshots (Molecular, Meso, Continuum, Physics, Study, Dark Compact, Command Palette)</summary>

**Molecular (`Prepare structure`, light)** — `"From this computer…"` overflows Properties; duplicated PQR note; blank 3D viewport:
![Molecular Prepare structure in light mode](https://github.com/willemsk/nanopnp/raw/design-rounds/reviews/2026-12-13-workbench-audit/01-molecular-light.png)

**Meso (`Density`, light)** — Large empty `Residues` panel (`0 rows`) and repeated `"stages 2 to 4"` note in narrow right strip:
![Meso Density in light mode](https://github.com/willemsk/nanopnp/raw/design-rounds/reviews/2026-12-13-workbench-audit/02-meso-light.png)

**Continuum (`Mesh`, light)** — `"Continuum"` clipped on ActivityBar; blue `(i)` on `Quality gate passed`; cramped `Mesh parts` rows; `Mesh quality` hidden in background tab:
![Continuum Mesh in light mode](https://github.com/willemsk/nanopnp/raw/design-rounds/reviews/2026-12-13-workbench-audit/03-continuum-mesh-light.png)

**Physics (`Equations`, light)** — Clean KaTeX equations beside tautological `"The study uses this model."` card and contradictory ON switches:
![Physics Equations in light mode](https://github.com/willemsk/nanopnp/raw/design-rounds/reviews/2026-12-13-workbench-audit/04-physics-equations-light.png)

**Physics (`Electrolyte`, light)** — Purple ON switches contradicting `none ▼` dropdowns, repeated warnings, and blank `0..2` right canvas:
![Physics Electrolyte in light mode](https://github.com/willemsk/nanopnp/raw/design-rounds/reviews/2026-12-13-workbench-audit/05-physics-electrolyte-light.png)

**Study (`Study setup`, light)** — Clean DAG above ~65% empty white space; checkboxless `Outputs` list:
![Study Setup DAG in light mode](https://github.com/willemsk/nanopnp/raw/design-rounds/reviews/2026-12-13-workbench-audit/06-study-setup-light.png)

**Study (`Runs`, light normal)** — Truncated `, charged-tube` tab titles; clipped `Conducta` and `3.14e-13 ≤`; overlapping rung labels:
![Study Runs in light normal mode](https://github.com/willemsk/nanopnp/raw/design-rounds/reviews/2026-12-13-workbench-audit/07-study-runs-light.png)

**Study (`Runs`, dark compact)** — Zero table truncation in compact mode, while Plotly stays white `#ffffff` under dynamic dark theme:
![Study Runs in dark compact mode](https://github.com/willemsk/nanopnp/raw/design-rounds/reviews/2026-12-13-workbench-audit/08-study-runs-dark-compact.png)

**Command Palette (`Ctrl+K`, light)** — `"Go to a suite"` clips past the bottom modal border; internal plumbing commands exposed:
![Command Palette in light mode](https://github.com/willemsk/nanopnp/raw/design-rounds/reviews/2026-12-13-workbench-audit/10-palette-light.png)

</details>

---

## 3. Shell, layout, and interaction fluency

### 3.1 Approved target shell layout (Wireframe A)

Default chrome currently takes **`604 px` horizontally** (`76 + 240 + 4 + 280 + 4`) and **`104 px`
vertically**, plus 5 stacked heading levels inside `Properties` (`~155 px` before the first input).
Even with `Rail` folded, `ActivityBar (76 px)` + `FoldedRail (44 px)` forms a **120 px double icon
strip** repeating the same four icons (`web/src/frame/App.tsx:85-91`, `Rail.tsx:35-88`).

```text
BEFORE (604 px left chrome, 5 stacked headings in Properties, scrolling Build CTA)
┌──────┬────────────┬──────────────────┬────────────────────────────────────────┐
│BUILD │ solved  ⋯  │ Properties     ⋯ │ Mesh, charged-tube | Mesh quality, ... │
│ Mol  │ ▾ Mol    1 │ △ charged-tube   ├────────────────────────────────────────┤
│ Meso │ ▾ Cont   1 │ Mesh             │ [✋][⌖][+][-][⛶]                     │
│[Cont]│   Region ✓ │ Built over [None]│                                        │
│ Phys │  [Mesh]  ✓ │ (i) Quality gate │         (only 664 px at 1280px)        │
│USE   │   Expose - │ [Build mesh]     │                                        │
│ Stdy │ ▾ Phys   1 │ Mesher [netgen]  │                                        │
│ Anly │ ▾ Stdy  1+ │ Size scale [5]   │                                        │
│      │            │ MESH PARTS       │                                        │
│      │            │ ▾ Domains (cramp)│                                        │
└──────┴────────────┴──────────────────┴────────────────────────────────────────┘

AFTER (~440 px default, ~56 px Zen/Focus; ~160 px horizontal + ~90 px vertical reclaimed)
┌────┬───────────┬───────────────────┬──────────────────────────────────────────┐
│ 🧬 │ solved  + │ △ charged-tube ›  │ Mesh  │ Mesh quality  [⊞][⤢][↓]         │
│ ◫  │ ▾ Mol   1 │   Mesh          ⋯ ├────────────────────────┬─────────────────┤
│[△] │ ▾ Cont  1 ├───────────────────┤  [✋][⌖][📏][+][-][⛶]  │ SICN histogram  │
│ Σ  │   Region✓ │ Mesher  [netgen▾] │                        │ █████           │
│ ── │  [Mesh] ✓ │ Scale   [ 5   ] ↺ │   2D Axisymmetric      │ ███             │
│ 🧪 │   Expose- │                   │   Mesh Viewport        │ █  ← click bar  │
│ 📈 │ ▾ Phys  1 │ ▾ Domains (dense) │   (hover = live SICN)  │    to highlight │
│    │ ▾ Stdy  1 │   Protein  [0.1]nm│                        ├─────────────────┤
│    │           │   Electr.  [2.8]nm│                        │ Worst elements  │
│    │           │ ▾ Boundaries      │                        │ #412  0.34 [⌖]  │
│    │           │   Wall     [auto ]│                        │ #889  0.38 [⌖]  │
│    │           ├───────────────────┤                        │                 │
│    │           │ ✓ SICN 0.72       │                        │                 │
│    │           │ [  Build mesh   ] │ ← sticky footer bar    │                 │
└────┴───────────┴───────────────────┴────────────────────────┴─────────────────┘
  52px   188px           230px                  ~810 px at 1280px
  (badges live on suite icons when Rail folds — eliminates 44px FoldedRail)
```

### 3.2 Layout and docking improvements
- **`[Medium]` Foldable `Properties`, Zen/Focus mode, and viewport clamping (`P1`/`P2`/`P3`):** Add
  `properties_folded` (`web/src/frame/store.ts:104-111`, `src/nanopnp/io/project.py:102-111`), wire
  the fold item in `PaneHead.tsx:34,61` (whose `aria-label` already says *"Size or hide the
  properties"*), add **Zen / Focus mode** (`Ctrl+Shift+F`) toggling Rail + Properties + BottomPanel
  together, and clamp pane widths dynamically so `ViewArea` never collapses below `420 px`
  (`PaneHead.tsx:11-15`).
- **`[Medium]` Remove `44 px` `FoldedRail` duplication (`P1`/`P2`/`P3`):** Move item count/status
  badges onto a cleaner `56–60 px` `ActivityBar` (preventing `"Continuum"` clipping) so folding
  `Rail` reclaims the full width.
- **`[Small]` Breadcrumb `Properties` header + sticky `Build` footer (`P1`/`P2`/`P3`):** Collapse
  `PaneHead` + `ItemHead` + `ToolHead` (`Properties.tsx:176,217,261`) into one compact `<Icon> item
  › tool` header (`~34 px`), and keep stage verdict + primary `Build` CTA in a sticky footer.
- **`[Small]` Honour `compact` and `tight` tokens in `frame.css` (`P1`/`P2`):** Replace hard-coded
  `px` heights and paddings (`frame.css:51,84,153,210,284,343,510,623,844`) with `var(--row)`,
  `var(--pad)`, and `var(--gap)`, and resolve the 9 Biome `noDescendingSpecificity` warnings.
- **`[Medium]` Docking ergonomics and inactive-suite WebGL hibernation (`P1`/`P2`):**
  `web/src/platform/dock.ts` spends 404 lines monkey-patching Lumino (`TabBar.prototype.currentIndex`,
  private `_dragData`, global `Tab` capture). Add `workspace:close-view` (`Ctrl+W`),
  focus-next-group, tab-bar actions (`split`, `maximize`, `close others`), and release/hibernate
  WebGL contexts for inactive suites (`workspace.ts:18,205-208` currently retains views across all
  suites indefinitely). Longer-term, evaluate replacing Lumino with **Dockview** (`RSK-20`).
- **`[Small]` Narrow viewports (`< 960 px`):** Replace full vertical stacking of all 6 regions
  (`frame.css:1608-1668`) with a tabbed or slide-over Rail/Properties drawer so plots remain
  visible beside controls down to `~768 px`.

### 3.3 Interaction fluency, form bugs, and robustness
- **`[Small]` Eight concrete form and chrome bugs (`P1`/`P2`/`P3`):**
  1. **Optional `NumberField` cannot be cleared (`Form.tsx:223`, `served.py:302-326`):** Empty input
     yields `NaN` and is ignored, and exposed range bounds omit `changed`, hiding Reset.
  2. **Duplicate write on Enter → Blur (`Form.tsx:318-332`):** Track last committed text to avoid
     double POSTs; let `Escape` revert uncommitted edits.
  3. **Non-focusing `<Label>` (`Form.tsx:414-420`):** Associate `<Label htmlFor={id}>` with inputs.
  4. **`ChangedOnly` & `hasFields` bugs (`ChangedOnly.tsx:18`, `Properties.tsx:97`):** Filter
     `section.tables` in `ChangedOnly`; check `tables`/`notes`/`actions` in `Properties.tsx`'s
     `hasFields()`.
  5. **Command Palette defects (`Palette.tsx:28-34,60-64`, `commands.ts:233-274`):** Hide internal
     `app:show-field`, `app:show-tool`, and `app:ask`; fix `areaOf()` so `app:new-study` and
     `app:changed-only` do not land under **Help**; fix bottom clipping; and serialise
     `Setting.keywords` (`frame.py:190-205`) for Palette and Settings search.
  6. **Dialogs do not submit on Enter (`Dialogs.tsx:163-214`):** Wrap `Ask` in `<form onSubmit>`.
  7. **Missing pending state & duplicate DOM IDs (`Form.tsx:386-394,558-570`):** Disable actions
     while pending, show upload progress on `FileControl`, and use `useId()` for held-action IDs.
  8. **Motion & settings subscriber (`frame.css:2196`, `main.tsx:126`):** Honour
     `data-motion="reduce"`, and run `applySettings` only when `settings` changes. Also subscribe
     `TitleBar.tsx:41-69` to `commands.onChange`/`workspace.onLayout`, add `enabled()` guards on
     workspace split commands, and add a User/Project scope toggle in `Settings.tsx:15-17`.
- **`[Large]` Undo / Redo (`Ctrl+Z` / `Ctrl+Shift+Z`) & scientific notation (`P1`/`P2`):** Support
  `1e-6`/`5e-4` and unit-aware input (`100 mM` → `0.1 M`) in `NumberField` (`Form.tsx:215-229`), and
  add a per-project edit history stack so single-field resets do not require modal confirmation
  dialogs (`Form.tsx:450`).
- **`[Medium]` SSE resilience, concurrency, and request-storm fixes (`P1`/`P2`):**
  - Add SSE disconnect/reconnecting banner + state resync on reconnect (`platform/server.ts:66-82`).
  - Add request generation/abort guards in `store.ts:242-262` and remove double-fetch on
    `servedForm` writes (`served.ts:37,121`); handle stale-tab switches consistently in `served.ts`.
  - Batch `Rail.tsx:103-148` (`useToolStates`) into one HTTP request per suite instead of N requests
    per SSE tick, and add model create/clone/rename/delete actions in `Rail`.
  - Deduplicate `frame.py:338-400` so `FILE_TOPICS` does not run `_problems()` 3× and
    `listed_changes()` 2× per edit.
  - Lock `Opened.switch()` (`opened.py:60-65`) and scope/clear `queue` per project so jobs and log
    lines never bleed across projects.
  - Upgrade `BottomPanel.tsx`: visual progress bars, ETA, multi-job folded status when
    `solves_at_once > 1`, `Clear finished` / `Cancel all` / `Retry`, and virtualised `Log` with tail
    auto-scroll, search, and Copy.

---

## 4. Suite-by-suite critique and recommendations

### 4.1 Molecular (`web/plugins/molecular/`, `suites/molecular.py`)

| Size | Personas | Finding and recommendation |
|---|---|---|
| **`[Large]`** | P3, P2 | **Live 3D orientation/membrane preview in `Prepare structure`:** `Estimate`, `Flip`, `Tilt`, `Azimuth`, and `Centre, z` update `draft(model)` (`suites/molecular.py:491-497`), but `scene()` never reads `draft()` (`suites/molecular.py:263-328`, `molview.py:268-315`). Apply draft transforms and leaflet planes live before saving. |
| **`[Large]`** | P1, P2, P3 | **Core molecular workflows:** (a) **Trajectory scrubber** in `Ensemble` (slider, step buttons, play/pause, frame timestamp, RMSD summary); (b) **Searchable combobox** in `Charge edit` (`edit.residue` currently forces scrolling 200+ flat options) + inline edit + live `ΔQ_net` preview across `n` copies; (c) **Titration curve $Q_{\text{net}}(\text{pH})$** & multi-frame pKa spread in `Protonation` (currently frame 0 only, `suites/molecular.py:366`) with click-through to `Charge edit`; (d) **Drag-and-drop dropzone** on empty 3D canvas and optional opt-in RCSB PDB ID fetch for P3. |
| **`[Medium]`** | P3 | **`.pdb.gz` / `.cif.gz` renders blank in Mol*:** `_take()` accepts `.gz` (`molecular.py:56,612`), but `molview.py:311-312` returns `""` when `".gz" in suffixes`. Decompress `.gz` on the fly in `structure_text()`. |
| **`[Medium]`** | P2, P3 | **`Trajectory` file picker (`suites/molecular.py:934-941`):** Give `structure.ensemble.trajectory` `kind = "file"` with `Browse…`. |
| **`[Medium]`** | P1, P2 | **PDB re-serialised & hashed on every click (`suites/molecular.py:276,454`):** Cache `structure_text` by `(artefact.hash, frame)` and isolate selection/look topics. Also fix `pane()` mutating server state on read (`suites/molecular.py:245-246`). |
| **`[Small]`** | P3 | **Action hierarchy & wording:** Pin `Save prepared structure` in the sticky footer; expose `Cut away front half` and `Representation` on `views:molecule`'s toolbar; remove duplicate PQR warning; reword `"Figure"` → `"Value"`, `unit="times"` → `"×"`, `"State expects, e"` → `"Expected charge (e)"`, and `"Put it on the workbench's computer"`. |

### 4.2 Meso (`web/plugins/meso/`, `suites/meso.py`)

| Size | Personas | Finding and recommendation |
|---|---|---|
| **`[Large]`** | P1, P2, P3 | **CAD-grade `Outline` vertex editing:** (a) Wire **`Ctrl+Z` / `Ctrl+Shift+Z`** (`map/gestures.ts:133` ignores ctrl/meta keys); (b) **Fix single-click vertex teleportation** (`map/view.ts:887-900` teleports the selected vertex on casual canvas clicks—make clicking empty space deselect); (c) Add **box/span multi-select, local Laplacian smoothing, snap-to-isocontour/axis, vertex coordinate table copy/paste**, and **"Zoom to constriction / failed check"** buttons; (d) Scale vertex markers (`map/furniture.ts:597`) with zoom so 190-vertex ClyA outlines stay readable; (e) Separate vertex tools from session commit/discard actions (`suites/meso.py:1114-1171`). |
| **`[Medium]`** | P1, P2, P3 | **Complete bidirectional linking & `Charge map` probing:** (a) Add a visible probe mark + local $\rho_q(r, z)$ and ranked contributing-residue readout in `Charge map` (currently `probes=[]` at `suites/meso.py:407-408`); (b) Optionally **focus Mol* camera** when picking a residue; (c) Draw a client-side **live isolevel preview contour** on the loaded `mean` grid as `geometry.contour.isolevel` changes; (d) Decouple `pick()`/`probe()` from full 2D grid binary reloads (`suites/meso.py:98`). |
| **`[Small]`** | P2, P3 | **Bug fixes & plain language:** Pass `changed` on `overlay.<which>` (`suites/meso.py:1335-1343`) so its Reset button renders; stop `abs(r)` snapping negative-x stage-2 density probes onto `+x` (`meso.py:828`); add progress + Cancel for `Deployed on the mesh`; replace `"stages 2 to 4"`, `"Stage 4's checks"`, `"Picture"`, and `"Legs"` with tool names and `"Conservation checks"`. |

### 4.3 Continuum (`web/plugins/continuum/`, `suites/continuum.py`)

| Size | Personas | Finding and recommendation |
|---|---|---|
| **`[Large]`** | P1, P2 | **Interactive `Mesh quality` + "Zoom to worst element":** Dock `Mesh quality` beside/below `Mesh` instead of hidden in a background tab (`web/plugins/continuum/index.ts:20-23`), render the SICN/gamma histogram immediately even when `Coloured by` is `Material`, enable click-bar-to-highlight, add a **Worst 10 elements** list with one-click **Zoom to sliver**, and add a **Wireframe edges toggle** (`map/draw.ts:390`). |
| **`[Large]`** | P1, P2 | **Fix 120k-element mesh re-upload & VTK leak:** Every mesh click/probe/band currently publishes `TOPIC` (`suites/continuum.py:356`), re-serialising all 120k triangles (`plane.py:949`) and leaking old VTK actors without `.delete()` (`map/draw.ts:204-205`). Introduce `continuum:marks`, cache mesh geometry (`mesh_held`), and wire the dead `writes.clear` probe button (`suites/continuum.py:258` is never called by `map/view.ts`). |
| **`[Medium]`** | P2, P3 | **`Region` grips & domain clarity:** Add a grip for **`Membrane centre, z`**, add a **"Fit whole region"** button so the `r = 250 nm` reservoir grip is reachable by mouse, align `1.4 nm` (`at_nm`) vs `2.8 nm` (`thickness`) labels (`map/view.ts:1200`), and highlight selected-domain fields visually rather than silently reshuffling the flat form (`suites/continuum.py:724-750`). |
| **`[Small]`** | P2, P3 | **Compact `Mesh parts` & polish:** Consolidate `Domains`/`Boundaries`/`Global` (`suites/continuum.py:760-828`) into one dense table (~60% shorter); use green `✓` on `Quality gate passed`; indicate whether optional `gmsh` is installed (`CON-10`); reword `"Built over"` → `"Source molecular model (standalone)"`. |

### 4.4 Physics (`web/plugins/physics/`, `suites/physics.py`)

| Size | Personas | Finding and recommendation |
|---|---|---|
| **`[Medium]`** | P1, P2 | **Interactive `Equations` + `KernelTerm.verified_by` badges (`WP8.18` prep):** `docs/design/kernel.md:253-254` requires marking unverified terms on Equations, yet `suites/physics.py:790-866` ignores `declared.kernel_terms` / `verified_by`. Extend `EquationBlock` (`scenes.py:401-413`) with structured term chips (`active`, `verified`, `switch_path`, `slot`) supporting click-to-toggle/focus. |
| **`[Medium]`** | P1, P2, P3 | **Custom Electrolyte YAML, species table & clean disabled state:** Add a `file` picker / *"Clone & edit YAML"* flow for `electrolyte.parameters` (`web/physics.py:528` already resolves paths), show a collapsible parameter-set summary ($z_i, D_i^0, \mu_i^0, a_i, \eta_0, \varrho_0, T_{\text{fit}}$), add *All ePNP-NS* / *Classical (all none)* presets, mute/collapse inapplicable controls when `model == pnp-ns` (eliminating purple ON switches next to `none ▼` and the blank white grid), and draw wall-distance factors $f_w(d)$ even before `concentration_M` is entered (`plane.py:1466`). |
| **`[Medium]`** | P2, P3 | **Contextual assignment on `Conditions` map:** Clicking `cis`/`trans`, `pore_wall`, or a solid domain (`protein`/`membrane`, currently ignored at `suites/physics.py:247,256`) should focus/surface its editable condition (`bias_V`, `wall_charge_C_m2`, `solid_permittivities.*`). |
| **`[Small]`** | P1, P2 | **`Variable names` & `Exposed values` polish:** Keep `Variable names` populated via `PhysicsModel.named_fields()` even on unrelated study errors (`suites/physics.py:195`), showing units/vector suffixes (`_r`, `_z`) and output collisions; remove the redundant `"The study uses this model."` info box; persist one-sided bounds in `Exposing` (`served.py:246-257`) and expand `UNITS` (`served.py:62`); scope `shown_in`/`picked` per tab (`suites/physics.py:109`). |

### 4.5 Study (`web/plugins/study/`, `suites/study.py`)

| Size | Personas | Finding and recommendation |
|---|---|---|
| **`[Large]`** | P1, P2 | **Fix `REV-8.10-5` scalability, persist historical sweeps & upgrade `Runs`:** (a) Cache `_run_cells()` by `(directory, run.json mtime_ns)` and read `held_record` once per row instead of 3× (`suites/study.py:1006-1023`); (b) Enable `filter=True` on `Runs` (`suites/study.py:377`), add column sorting + row virtualisation, and group sweep points under collapsible sweep summary rows; (c) Discover completed sweeps from disk (`project.runs.sweeps(study)`) so sweeps survive restarts (`web/study.py:824`); (d) Throttle live convergence repaints and quiet `aria-live` chatter; (e) Add **Cancel sweep**, **Retry failed**, expandable **Manifest / Provenance inspector**, and **Diff two runs**. |
| **`[Medium]`** | P1, P2, P3 | **Active Study DAG pre-flight dashboard:** Show stage status badges (`✓ built` / `● stale` / `✕ blocked`) and override counts on DAG nodes (`graph.ts:146-191`); support drag-and-drop or quick-swap model pairing; add **Clone / Branch study** (`frame.py:582`); route `physics → solve` cleanly below `Charge map` (`graph.ts:115`) and wrap >5 `Outputs` into 2 columns; use explicit checkboxes in `Outputs`; and fill the empty canvas below the DAG with a compact **Pre-flight Case & Overrides Summary**. |
| **`[Medium]`** | P1, P2 | **Power-user `Sweep` & HPC/Slurm export:** Add inline generators (`Linear`, `Logspace`, `Symmetric ±V`), discrete multi-select chips, **Latin Hypercube / Sobol sampling** & CSV import (using existing `Axis(assignments=...)`, `sweep/document.py:44`), expose `origin`, `workers`, and `Warm-started from` (`Point.parent`), estimate wall time from historical run timings, and add **"Export Slurm / Shell array script"** built directly on `nanopnp sweep plan` + `nanopnp sweep run --index $SLURM_ARRAY_TASK_ID` (`cli/sweeping.py:63-119`, zero scheduler deps per `CON-07`). |

### 4.6 Shared Views (`web/plugins/views/*`)

| Size | Personas | Finding and recommendation |
|---|---|---|
| **`[Large]`** | P1, P2, P3 | **`views:map` inspection parity & performance:** Add **live hover value readout** (density, charge, SICN, material, field value), **distance ruler / caliper** (`Δr, Δz, d`), **colourbar/colormap/range/log-scale controls on `GridLayer` and `CellsLayer`** (`map/view.ts:1127`), **middle-drag pan** (`map/gestures.ts:45`), dynamic legend width instead of fixed `120 px` (`map/furniture.ts:71`), textured quad rendering for `GridLayer` instead of `nr×nz` explicit quads, elimination of per-triangle temporary arrays, and explicit VTK `.delete()` cleanup (`map/draw.ts:204,427,524`). |
| **`[Medium]`** | P1, P2, P3 | **Fix Mol* `keepCamera` bug (`molecule/view.ts:537`) & viewer presets:** `keepCamera: key === shownKey` inside `if (key !== shownKey)` is always `false`, resetting the 3D camera on every representation/colour/frame/overlay edit! Persist camera across same-model updates, add `Front` / `Top (cis)` / `Bottom (trans)` / `Ortho` / `Focus picked residue` controls, merge the second `Molecule switches` bar (`molecule/view.ts:431`) inline, and render an informative empty-state overlay when no structure is loaded. |
| **`[Medium]`** | P1, P2 | **Unlock `views:plot`, `views:table` & quick export:** Enable box-zoom, double-click reset, hover crosshair/readout, and click-legend-to-isolate in `views:plot` (`plot/view.ts:116,302`); fix dynamic dark-theme re-layout on Plotly; add click-to-sort headers, right-aligned `tabular-nums`, and scroll-preserving refreshes in `views:table` (`table/view.ts:31,114,325`); hide empty `.np-views-top` bars (`equations/view.ts:104`); add **camera-sync link** between side-by-side maps/molecules; and add lightweight **Copy CSV / Copy LaTeX / Save PNG** actions to every view toolbar. |

---

## 5. Forward-looking blueprint: Analysis suite (`WP8.12`+)

### Preserve from classic `analysis.py` and `docs/design/workbench.md`
- **Mirrored two-run comparison** (`Run A` reflected into `r < 0` beside `Run B`, `WB-50`, `WB-63`) with synchronised cuts and probes.
- **Pore close-up + full-domain backdrop** on shared close-up colour scaling (`WB-53`) and 99th-percentile clipping notes.
- **COMSOL-style persisted results tree** (`Data`, `Definitions`, `Probes and cuts`, `Quantities`, `Plot groups`, `WB-54` to `WB-63`) with provenance deviation banners and dark-midpoint `RdBu` positive-blue conventions (`WB-39`).

### Target Analysis layout (Wireframe B)

```text
┌────┬──────────────────┬────────────────────┬────────────────────────────────────────────┐
│    │ Analysis         │ 2D Potential Map ⋯ │ Field: φ (V)  │ Axial Cut  │ I–V  [⊞][↓][🐍]│
│    │ ▾ Data           ├────────────────────┼───────────────┴────────────┴───────────────┤
│    │   ★ Shown run    │ Dataset [2wcd-swp▾]│ [✋][⌖][📏][✂r][✂z][⇄Sync] [▶ V: +50mV ━━●]│
│    │   ▾ Sweeps       │ Mode [A|B Mirror▾] ├────────────────────────┬───────────────────┤
│    │     bias-1M (9)  │ Compare [no-ster▾] │                        │ I–V & Conductance │
│    │   ▾ Comparisons  │                    │    2D Field (r, z)     │  I (nA)   ● exp   │
│    │     ePNP vs PNP  │ ▾ Layers       [+] │  ┌──┬───────────┐      │     ╱───  ─ sim   │
│    │   ▾ Experimental │   [✓] Surface (φ)  │  │A │  B (r>0)  │      │   ╱               │
│    │     clya_1M.csv  │       RdBu [±0.15] │  │  │  → u(r,z) │      │ ╱   G = 1.72 nS   │
│    │ ▾ Definitions    │       [Lin | Log ] │  │  │  ∼ stream │      │     t+ = 0.81     │
│    │   E_mag = |∇φ|   │   [✓] Streamlines  │  └──┴───────────┘      ├───────────────────┤
│    │ ▾ Probes & cuts  │   [ ] Isolines (10)│  Hover: φ=-42mV c+=2.1M│ Axial cut (r=0)   │
│    │   Axial (r=0)    │   [✓] Outline      ├────────────────────────┴───────────────────┤
│    │   Constr. (z=-1) │   [ ] Mesh edges   │ ΔQoI (B vs A): ΔI +14.2% · Δt+ +0.04      │
│    │ ▾ Plot groups    │                    │ ⚠ Differs in: steric=none [Inspect diff]  │
│    │  [Field & Cut]   │ ▾ Export           │                                            │
│    │   I–V & Select.  │  [SVG/PNG] [CSV]   │                                            │
│    │   QoI Summary    │  [Copy Python 🐍]  │                                            │
└────┴──────────────────┴────────────────────┴────────────────────────────────────────────┘
```

### Five day-one capabilities for `WP8.12` (and `results.yaml` follow-ups)
1. **`[Large]` Sweep-aware electrophysiology & transport dashboard (`P1`/`P2`/`P3`):** Never merge
   unrelated runs into one zigzag I–V polyline (classic `analysis.py:621-659`). Group `Data` into
   **Shown run**, **Project runs & sweeps**, **Comparisons** (`A − B`, `A | B` mirrored, and **N-run
   ablation sets**), **3D Revolutions**, and **Experimental datasets**. Auto-generate (`WB-62`)
   presets covering every registered `post/outputs.py:225-297` quantity: total & per-ion $I_i(V)$,
   chord/differential conductance $G(V)$, transport numbers $t_i$, rectification ratio $R(|V|)$, EOF
   rate (`eof_m3_s`), reversal potential, and $\log G$ vs $\log c$ scaling—using explicit run `keys`
   on click.
2. **`[Large]` Interactive 2D/3D field viewer (`P1`/`P2`/`P3`):** Add **`ArrowsLayer`** (`WB-56`),
   **library-computed RK4 Streamlines** (emitted as `LinesLayer` with arrowheads, keeping `QR-13`
   pure), **log/symlog colour scaling**, **radial ($z = z_0$) & arbitrary 2-point line cuts**,
   **cross-sectional radial averages/integrals** ($\langle \phi(z) \rangle_r$, $I(z)$), a **Sweep
   Scrubber** across bias/salt on a locked colour scale, and **3D quarter-cutaway revolution**
   (`WB-56`).
3. **`[Medium]` N-run ablation overlays & relative difference maps (`P1`/`P2`):** Support N-run
   overlays on any 1D cut or I–V plot, plus **Absolute (`B − A`)**, **Relative (`(B − A) / max(|A|,
   ε)`)**, and **Mirrored (`A | B`)** 2D maps with a **Delta-QoI summary strip** and one-click
   **"What differs between A and B?"** manifest diff banner.
4. **`[Medium]` Experimental data CSV overlay (`P3`):** `Data › Import experimental CSV…` (column
   mapping, unit selection `mV`/`pA`/`nA`/`nS`/`M`, optional $\pm$ error bars), plotted directly on
   matching 1D plot groups with library-computed RMSE/MAE residuals.
5. **`[Medium]` Publication figure export (`FR-28`) & "Copy Python snippet" (`P1`/`P2`):** Vector
   **SVG/PDF** or 300/600 DPI **PNG** on white background (`WB-26`) with journal width presets
   (`85 mm` / `175 mm`) and embedded manifest hashes, raw **CSV/NPZ/VTU** export, and one-click
   **"Copy Python snippet"** emitting a self-contained `nanopnp.api` script reproducing the active
   view.

---

## 6. Long-term platform vision: extensibility, multiscale, and inverse design

Four architectural evolutions keep *"suites in a project"* (`WB-01`), `QR-13`, and `FR-25` intact as
`nanopnp` grows into a multiscale simulation and inverse-design platform:

1. **`[Large]` Break the three hard-coded plugin ceilings:**
   - **Data-driven Suite & Item-Kind Registry:** Remove hard-coded suite/kind enums across
     `commands.ts:14`, `Rail.tsx:19`, `icons.tsx:31`, `Dialogs.tsx:278`, `BottomPanel.tsx:63`,
     `main.tsx:83`, `frame.py:20`, and `io/project.py:159` so plugins can register new suites, SVG
     icons, item kinds, and tree CRUD actions via `Registrar.workbench_plugin()`.
   - **Symmetric plugin backend context:** Give third-party plugins scoped access to cancellable
     Queue jobs, per-plugin SSE/WebSocket streaming (for live MD/BD trajectories, optimisation
     traces, and a console), binary multipart uploads (replacing base64 JSON in `Form.tsx:147`),
     and `Registrar` doors for Settings (`settings.py:99`) and Glossary.
   - **Extensible UI contribution points:** Open `BottomPanel` tabs (`BottomPanel.tsx:35`),
     TitleBar/context menus, a client-side inter-view event bus (for 60 fps cross-view brushing),
     dynamic tab titles (`workspace.ts:67`), and richer `Form` primitives (`slider`/`range`,
     `multi-select`, `code/YAML`, `color`, custom plugin widget slot). Resolve dead
     `Command.group === "view"` (`workbench-api.d.ts:263`).
2. **`[Large]` Multiscale workflow architecture (Continuum ↔ BD ↔ MD):**
   - Tag registered `Physics` models by modality (`continuum-fem`, `brownian-dynamics`,
     `molecular-dynamics`), sharing the same `Exposed values` mechanism.
   - Generalise `Study` and `study:graph` from a fixed 3-model / 4-column continuum chain to a
     **typed workflow DAG** backed by `Registrar.stage`, connecting content-hashed artefacts across
     scales (`ePNP-NS Solve → BD Trajectory → Noise/Current Outputs`; `MD Production → Molecular
     Ensemble + Extracted D(r,z)/ε(r,z) YAML → ePNP-NS Solve`).
   - Add `TrajectoryDataset` (time-series $I(t)$, translocation dwell times, PSD, PMF $W(z)$) beside
     `FieldDataset` and `ExperimentalDataset` in `results.yaml`.
3. **`[Large]` Inverse design & calibration (`Study › Optimise`):**
   - Add a library-first `nanopnp/optimise/` package + `Registrar.optimiser` exposed as an execution
     mode in `Study`: bind decision variables directly to `Exposed values` (`[low, high]` bounds),
     target any `Output`, `Definitions` expression, or experimental CSV RMSE, and support Bayesian
     Optimisation / Pareto active learning, CMA-ES, and adjoint shape-gradient steps—recording every
     candidate as a content-hashed run + manifest (`FR-25`) with live Pareto/convergence views.
4. **`[Medium]` Two-tier Python / Marimo bridge (`WB-10`):**
   - **Tier 1:** `"Copy Python snippet"` + project `notebooks/` + **"Open in Marimo"** launching
     reactive `.py` notebooks pre-bound to the active project/study/run, with a file watcher
     emitting `FILE_TOPICS` so notebook mutations refresh the GUI automatically.
   - **Tier 2:** Docked `web/plugins/console/` BottomPanel plugin backed by an isolated Python worker
     subprocess routing all mutations through `nanopnp.api` to preserve schemas and provenance.

---

## 7. Suggested mapping for the Phase 8 amendment (after `WP8.11`)

This table maps every finding onto the existing Phase 8 packages (`docs/plans/phase-8/phase-8-the-workbench-rebuilt.md`) and highlights candidate new packages so `/np-plan amend` can schedule them cleanly once `WP8.11` lands:

| Target package | Recommended scope from this review |
|---|---|
| **`WP8.12` — The tree of results (Analysis)** | Full Day-One Analysis blueprint (§5): sweep-aware `Data` grouping, electrophysiology QoI dashboard (all `outputs.py` quantities), `ArrowsLayer` + RK4 streamlines + radial/arbitrary cuts + radial averages + sweep scrubber + log scale, N-run ablation overlays & relative `A − B` diffs + manifest diff, experimental CSV overlay with error bars, SVG/PDF/PNG export (`FR-28`), and `"Copy Python snippet"`. |
| **`WP8.14` — The structure's layers** | Molecular & Meso visual/workflow upgrades: live 3D `Prepare structure` preview from `draft()`, `.pdb.gz`/`.cif.gz` decompression, `Trajectory` file picker & scrubber, `Charge edit` searchable combobox + `ΔQ_net`, Mol* `keepCamera` fix + view presets + non-blank empty state, Meso `Charge map` probe mark + live isolevel preview + `overlay` reset fix. |
| **`WP8.15` — The performance package** | Continuum 120k-element click re-upload fix (`continuum:marks` + `mesh_held`), VTK `.delete()` leak fix, `GridLayer` textured quads & per-triangle temp-array cleanup; `REV-8.10-5` (`Runs` 3× `held_record` cache + virtualisation + throttled convergence); `Rail` N+1 HTTP batching; `frame.py` 3× validation deduplication; `servedForm` double-fetch fix; inactive-suite WebGL hibernation. |
| **`WP8.16` — The audit and polish** *(or split into a dedicated **Frame density & fluency** WP)* | **Wireframe A shell overhaul** (merge `FoldedRail` into `ActivityBar`, `properties_folded`, Zen/Focus mode, viewport clamping, 1-row Properties breadcrumb, sticky `Build` footer, wire `compact`/`tight` tokens, Biome CSS warnings); all Wave 1 visual/form/palette/dialog fixes (§2, §3.3); dynamic dark-mode Plotly sync; drop `, <model>` tab suffixes; jargon cleanup (`Legs`, `Stage N`, `Figure`, `Built over`, `Picture`); interactive `Mesh quality` + worst-element zoom + wireframe toggle + dead `writes.clear`; Meso `Ctrl+Z` + non-teleporting `Outline` editing; Study DAG pre-flight badges + Clone + Slurm export + Cancel-sweep/Retry/Manifest diff + persisted historical sweeps; Plotly zoom/legend-toggle; `views:table` sorting; SSE reconnect banner + `Opened.switch()` lock + `BottomPanel` queue/log upgrades. |
| **`WP8.17` — The guided route and the full guide** | Actionable empty/unbuilt states with direct CTAs across all suites, drag-and-drop PDB dropzone, and P3-first onboarding polish. |
| **`WP8.18` — The composer's tool** | Interactive `Equations` term chips + `KernelTerm.verified_by` badges (`docs/design/kernel.md:253-254`), contextual `Conditions` boundary/solid-domain editing, custom Electrolyte YAML import + species summary table + clean muted `pnp-ns` state. |
| **Post-`v0.9` / Phase 9+ (or new platform WPs)** | Undo/Redo transaction stack; data-driven Suite & Item-Kind registry; symmetric plugin Backend Context (Queue, streaming, multipart upload, Settings/Glossary doors) + extensible UI slots (BottomPanel console, sliders/code widgets, client pub-sub); Marimo bridge + Console plugin (`WB-10`); modality-tagged Physics models + typed Study workflow DAG (`Continuum ↔ BD ↔ MD`); `Study › Optimise` inverse-design loop; Lumino vs Dockview evaluation (`RSK-20`). |
