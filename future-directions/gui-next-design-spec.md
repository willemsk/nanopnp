# `nanopnp` GUI-next: master design and architecture specification

**Status:** design specification, compliant with `SPECIFICATION.md`. It proposes; it does not amend. Changes to normative clauses are collected in the [scope-amendment proposal](./scope-amendment-proposal.md).
**Scope:** the *Living Nanopore Monograph*, a perspective inside the Workbench (`web/plugins/monograph/`); a deterministic, speed-first multi-fidelity ladder grounded in measured solver timings; the core roadmap from `v1.0` to `v2.0`, which includes `v1.5` true 3D pores and standalone proteins and `v2.0` time-domain solves; the `v2.5+` companion-package ecosystem; and the charter for an isolated neural-surrogate spike (Appendix A).
**Companion documents:** the [vision report](./vision-report.md) gives the case for the design. The [branding and unification guide](./branding-and-workbench-unification.md) specifies the shared visual identity. The [neural-surrogate report](./neural-surrogate-sota-report.md) holds the state-of-the-art survey behind Appendix A. The interactive [prototype](./prototype-v10/index.html) realises the layout described here.
**Normative grounding:** this specification honours `CON-01`…`CON-15`, `QR-13`, `QR-14`, `QR-16`, `RSK-15`, `RSK-16`, `BL6`, and the Workbench requirements `WB-23` and `WB-24`, and it cites the `FR-`, `NUM-` and `PHY-` clauses it relies on where they apply.

### Conventions used throughout

- **Bias.** `V = V_trans − V_cis`, with the cis reservoir at ground. A positive current flows from **trans to cis** (in `+z`, `ψ = 1` in cis and `0` in trans per `NUM-24`) at positive `V`. The interface always prints `V_trans [cis GND]`.
- **Units.** Current in `pA`, conductance in `nS`, voltage in `mV`, lengths in `nm` (`Å` for contacts), forces in `pN`, energies in `k_B T`, and volumetric flow (EOF) in `nm³/µs`. Unit symbols are never upper-cased.
- **Packing fraction.** Φ = Σⱼ N_A aⱼ³ cⱼ < 1 (Borukhov steric term, `PHY-05`, `PHY-06`).
- **Canonical latent variable.** `w_i = ln c_i` for every interpolation, reduced-order model and surrogate, which guarantees positivity (`NUM-17`).

---

## 1. Workbench plugin architecture and thin-shell invariants

### 1.1 One application: `web/plugins/monograph/`

`nanopnp` already maintains a browser Workbench (`web/` and `src/nanopnp/gui/`) built on React 19, Lumino, React Aria, `vtk.js`, Mol\* and Plotly. It provides server-backed undo and redo (`history.py` holders), per-tab isolation (`X-Nanopnp-Tab`), binary Float32 array payloads (`ARRAYS_MEDIA_TYPE`) and WCAG 2.2 AA conformance (`QR-16`). A second standalone application (`web/src/next/`) or a parallel REST protocol (`/api/next/*`) would double the maintenance burden for a sole maintainer (`RSK-16`) and split undo and project state.

The Monograph therefore ships as a **first-class Workbench perspective plugin**, served by `src/nanopnp/gui/workbench/app.py`:

| Aspect | Monograph perspective (`web/plugins/monograph/`) | Engineering suites (`Molecular … Analysis`) |
|---|---|---|
| Audience and task | Experimentalist-first spatial inspection, world-plane split-wipe (`A \| B`), causal attribution, live multi-fidelity exploration, Clampfit overlay and lab-notebook export | Raw PDB and meshing set-up, custom refinement regions, stabilisation switches, correction YAML overrides, full provenance manifests and large sweeps |
| Shared infrastructure | `Opened` project state, undo and redo holders, `FR-32` project folders, `ARRAYS_MEDIA_TYPE` channels, the Workbench server-sent-event (SSE) queue, Mol\* and `vtk.js` | The same host, server process and project store |
| Deep links | `np://study/<name>@<run_hash8>?view=...`, backed by the full `nanopnp/case/v0.10` case file (`FR-25`, `IF-03`) | One click on `Open in Workbench Suites ↗` switches perspective on the exact `run_hash`, with no serialisation loss |

A link backed by the case hash replaces any lossy text code, because the receiver reconstructs the exact run from its manifest.

### 1.2 Normative invariants

1. **Thin shell (`QR-13`, `RSK-15`).** `web/plugins/monograph/` contains no physics. No Davies or GHK equation stands in for an FEM reversal potential. No hard-coded `z`-box PDE regions, dimensional constants, fitted `data/corrections/*.yaml` values or `ε_protein` values live in TypeScript. Every quantity arrives from `nanopnp.api` or `nanopnp.post` with its `FR-25` manifest and `FR-49` trust class (`validated`, `extrapolated` or `outside`).
2. **Packaging and offline guarantees (`CON-07`, `CON-09`, `CON-10`, `CON-12`, `CON-15`).** Core `nanopnp` installs from pure wheels with no C++ compiler or JIT toolchain and no GPL frontend dependency. It has no default-path Gmsh and no TetGen, and it makes no unsolicited network access. Optional HPC and surrogate capabilities live in companion packages (§6.2, Appendix A).
3. **Five seams fixed from the start.** Each costs little now and avoids a rewrite later:
   - **Seam 1, generalised coordinates.** Every spine or slice view-model stores `{ frame: "axis_z" | "path_3d", origin: [x, y, z], normal: [nx, ny, nz], s_nm: Float32Array }` instead of a scalar `z_nm`. 3D enzyme tunnels (`v1.5`) and Bio-FET gate normals (`v2.5+`) then need no schema change.
   - **Seam 2, 4D-ready artefacts.** Every `ARRAYS_MEDIA_TYPE` bundle and every Experiment Tape frame is indexed by `(variant_id, time_s | freq_Hz | null)`, so transient (`v2.0`) and harmonic EIS (`v1.5`) scrubbing plug in without change.
   - **Seam 3, world-plane GLSL clipping.** Fragment-shader clipping against a world-space plane replaces 2D `gl.scissor` from the outset (§3.1).
   - **Seam 4, transposed linear solves.** `LinearSolver` (`src/nanopnp/numerics/linear.py`) and `SplitGmres` (`src/nanopnp/numerics/iterative.py`) gain `.solve_transpose()`. It serves 2D UMFPACK adjoints (`FR-47`) in `v1.0` and 3D `SplitGmres` adjoints in `v1.5`.
   - **Seam 5, canonical `ln c_i`.** All sweep interpolation, reduced-order projection and surrogate inference uses `w_i = ln c_i`.

---

## 2. Spatial layout, visual system and accessibility

### 2.1 Themes and typography

| Token | Smoked Titanium (dark, default) | Warm Alabaster (light, `☀`) | Use |
|---|---|---|---|
| `--bg` / `--webgl-clear` | `#101114` / `#101114` | `#f3f1ec` / `#edeae3` | Backdrop, vignette origin and WebGL2 clear colour |
| `--glass` / `--glass-strong` | `rgba(20,21,25,0.82)` / `0.93`, `blur(16px)` | `rgba(250,248,243,0.86)` / `0.96`, `blur(16px)` | Top chrome, Tape, detachable mini-widgets, `⌘K` |
| `--ink` / `--ink-2` / `--muted` | `#eceae4` / `#c5c2b9` / `#9a9890` | `#1a1917` / `#3d3b36` / `#646159` | Text hierarchy (WCAG 2.2 AA, ≥ 4.5:1) |
| `--amber` | `#e2a04f` | `#b45309` (high-contrast for daylight) | Precision needle, analyte body, `Preview` badges |
| `--cobalt` / `--terra` / `--sage` | `#4a8fe7` / `#d45b52` / `#5ea98b` | `#2563eb` / `#c24138` / `#1e7a56` | Electrostatic `+` / electrostatic `−` / blocked-FEM and safe ticks |
| `--line` / `--line-strong` | `rgba(236,234,228,0.11)` / `0.22` | `rgba(26,25,23,0.12)` / `0.25` | Hairlines, curtain seam, `8 px` tactile detents |
| `--lut-zero` | `#17191f` (dark-centred LUT) | `#f1efe9` (light-centred LUT) | Zero midpoint for 2D and 3D `φ`, `u_z` and `Δ` fields |

The [branding and unification guide](./branding-and-workbench-unification.md) reconciles these tokens with `docs/design/tokens.css`. The two documents must agree, and that guide is authoritative for the token values that ship (in particular, it darkens daylight text `--accent` to `#9e4808` and adjusts the semantic hues so that every combination clears WCAG 2.2 AA `≥ 4.5:1` on `--bg` and `--sel`).

**Typography.** An editorial serif (`"Newsreader", "Iowan Old Style", Georgia, serif`) is restricted to the specimen masthead (`ClyA-AS · WT`, `WT ◂ | ▸ E18K`) and the two hero numerals (`28–30 px`, light weight, `tabular-nums`). Every control, readout and plot label uses Inter or JetBrains Mono with `tabular-nums`. The text floor is `10 px` in both DOM and canvas, which removes the `9–9.5 px` canvas text of the early prototypes. Physical units are never upper-cased (`mV`, `nm`, `nS`, `pA`, `e`, `k_B T`), and real `<sub>` and `<sup>` elements render subscripts and superscripts.

### 2.2 Layout: borderless frame, detachable mini-widgets, `Presentation` mode

The default frame is the borderless Monograph. Detachable widgets restore higher-density tools when the user asks for them.

- **Top chrome (`40 px`).** Brand, the three depth lenses (**`Specimen`**, **`Causality`**, **`Landscape [Space]`**) and an inline **condition strip**: `Pore · Analyte Q_net · [Salt] · pH · V_trans [cis GND] · [epistemic tier and FR-49 trust pill]`. Below `1360 px` the strip compacts so that badges never clip at `1280×800`. The chrome also holds the mini-widget toggles, `Presentation`, `Copy Link`, `Lab Card`, `☀/☾`, `⌘K` and `?`.
- **Left margin (`244 px`, borderless).** A smooth directional edge vignette and an **adaptive contrast scrim** behind the readouts keep WCAG AA `4.5:1` true even when a bright electrostatic surface orbits underneath. Interactive bias, surface, field and camera controls have `8 px` tactile detent outlines. Dotted underlines (`[data-tip]`) are reserved for lockable tooltips at most two levels deep.
- **Right axial spine (`150 px`).** `PMF(s)` and `F_net(s)` are drawn on a **linear metric axis**, never compressed or inverted when the camera pitches to `Cis` or `Trans`. A projected 2D leader line links the 3D analyte at `(0, 0, z_analyte)` to the draggable amber spine bead. A clickable mini `I–V` sparkline sits at the foot.
- **Bottom Experiment Tape (`58 px` high, `14 px` above the bottom edge).**
  - The 3D pore is framed in `y ∈ [10 %, 78 %]` above the plinth, and the synchronised colour bar docks at the Tape's left cap.
  - `WT` is pinned at slot `0`. Each variant is a **biophysical micro-glyph** showing its label, a `2 px` epistemic-status hairline, an EOF arrow, a selectivity-sign bar, a `↓ capture / ↑ eject` chevron and, on hover, a `◧` split-wipe pin.
  - Campaigns with more than 10 variants (30–80+ runs) add an expandable **Filter / Group drawer**, which filters by mutation site, bias, pH or `FR-49` trust class.
  - A `Variants | Timeline` switch is reserved for `v2.0` transient and EIS scrubbing.
- **Optional frosted-glass mini-widgets** (`13 px` outer and `8 px` inner radius; draggable; magnetic `16 px` edge snap; collapsible to a pill; position persisted in `localStorage`):
  1. **`Compare Mini-Lens`.** Pins signed deltas of `WT` against the active variant (`ΔI₀`, `ΔE_rev`, `Δt⁺`, `ΔQ_EOF`, `ΔF_net`) with an overlaid `I–V` sparkline.
  2. **`Solver Outliner`.** Streams live Newton residuals from the `SolveHook` over the Workbench SSE queue, shows `nanopnp project forecast` wall-clock estimates, offers cancel controls (`FR-27`) and loads completed runs on click.
- **`Presentation` mode.** One click hides every margin, the Tape and the mini-widgets. It leaves the full-bleed 3D stage, a minimal synchronised colour bar and a quiet `Exit Presentation (Esc)` pill.

![Specimen view with the Compare Mini-Lens and Solver Outliner pinned over the split-wipe.](./images/v10-hybrid-widgets.png)

*Detachable mini-widgets over the `Specimen` lens: the `Compare Mini-Lens` and the `Solver Outliner`.*

### 2.3 Keyboard and focus guardrails (WCAG 2.2 AA, `QR-16`)

- **`Space` focus guard.** The `Landscape` lens (tap to lock, hold for more than 250 ms to peek) responds only when `document.body` or `#gl-canvas` holds focus. It never intercepts activation of a `<button>`, `role="button"`, `<input>` or `<select>`.
- **Full keyboard operability.** Every 3D residue ring, each axial-spine `z`-step (`↑ / ↓`, with `Shift` for a fine step), the split-wipe curtain position, Tape stepping (`← / →`) and every radial-wheel action has a keyboard path. Focus rings meet at least `3:1` contrast (`WB-24`), targets are at least `24 px`, and all motion respects `prefers-reduced-motion` (`WB-23`).

---

## 3. World-plane split-wipe, lenses, wet-lab tools and `⌘K` governance

### 3.1 World-plane shader clipping

A 2D screen-space `gl.scissor` is correct only for the side-on cutaway. Once the user orbits to an `Oblique`, `Cis` or `Trans` view, it slices diagonally across `(r, z)` and detaches from an off-centre camera target. The Monograph therefore clips in **world space** with a fragment-shader test:

```glsl
// In SURF_FS and PLANE_FS (side A passes uClipSign = +1.0, side B passes -1.0)
if (uClipEnabled > 0.5 && dot(vWorldPos - uClipOrigin, uClipNormal) * uClipSign < 0.0) {
  discard;
}
```

- **Orbit-proof wipe (`A ◂ | ▸ B`).** Both halves share one camera matrix and one **locked union LUT `[−M, +M]`**. Side A renders `meshA`, `fieldA` and `tracersA`. Side B renders `meshB`, `fieldB` and `tracersB`. Framebuffer picking applies the same `discard` test to both meshes, so side-chain picking on the mutated side is exact.
- **Curtain.** A `1 px` hairline with a `24 px` grab corridor and detents at `0`, `50` and `100 %`. The default `50 %` position intersects `r = 0` in world coordinates. Dragging slides `uClipOrigin` along `uClipNormal`.
- **Related gestures.** Double-clicking toggles the full-pore `Δ (B − A)` map. `X` blinks between `A` and `B`. The left margin switches to `A → B (Δ)`, and the analyte shows two force vectors (state `A` and state `B`).
- **Comparing analyte states** (`Apo-DHFR` against `+NADPH`). The open-pore host stays unified (`Δφ_host = 0`). The analyte shows a ghosted apo force vector beside a solid `+NADPH` vector, and the spine overlays both curves, badged as open-pore point-particle estimates (`FR-55`) until a blocked-pore FEM run exists.

![Split-wipe at an oblique camera angle, with the world-plane curtain intersecting r = 0.](./images/v10-oblique-split-wipe.png)

*The world-plane curtain under an oblique orbit.*

**Surface modes and residue picking.**

- **Modes.** `Studio` (default: matte pore, luminous lumen wash, warm-amber analyte), `APBS (Red − / Blue +)`, `∂EOF/∂q` (`[5]`) and `Interface Risk` (`[6]`). All share the synchronised colour bar, a capsule-masked FEM slice, a 1:1 `λ_D` Debye annulus, `Δz` drop-lines and a single collision-solved margin callout rail.
- **Left-click** on a residue ring opens the **Structural Lens**: a `z ± 0.85 nm` glass fade, 3D ball-and-stick side chains and `< 4.0 Å` inter-chain polar contacts.
- **Right-click or `Shift`-click** opens the cursor-local **radial quick-mutate wheel** (`Lens / WT / Q / K / Ghost`).
- Dragging the 3D analyte vertically runs at 60 fps and stays synchronised with the linear axial spine.

### 3.2 `Causality` and `Landscape` lenses

**`Causality`** is a 2×2 attribution and rig-validation workbench.

1. **Server-computed PDE-term attribution.** `nanopnp.post.sections.section_currents(..., by_term=True)` (`NUM-24`) and the Stage 11 pointwise term norms decompose current and its spatial dominance into **electromigration**, **diffusion**, **Borukhov steric flux** (`PHY-05`) and **EOF advection**. Each term carries a plain-electrophysiology translation. No hard-coded `z`-boxes remain.
2. **Rig validation.** The panel shows the FEM `I–V` curve passing through `(0 mV, 0 pA)`, `12/13/14-mer` oligomer bands, stacked Na⁺/Cl⁻ attribution and the server-computed unequal-reservoir `E_rev` (`FR-48`, `NUM-27`). If the optional GHK calculator is opened, its output carries the badge **`Analytic GHK estimate ≠ FEM E_rev`**. The Clampfit and CSV importer requires explicit confirmation of the **current unit** (`pA` or `nA`), the **headstage ground convention** (`cis` or `trans`; NOTE to `NUM-24`), the **leak-subtraction state** and the **liquid-junction offset** `V_LJP` before experimental points are overlaid.
3. **Force and kinetic attribution.** A stacked `F_EP / F_EOF / steric` bar, `F(s)` and `PMF(s)`, the Kramers off-rate fold-change `τ_off` (with explicit orientation and friction caveats) and a selectable `1/2/5/10 kHz` Bessel-filter SNR window.
4. **Charge leverage against structural contacts.** `FR-47` charge leverage (`∂EOF/∂q`) plotted against **factual PDB contact counts**. Clicking a ring flies to `Specimen` with its Structural Lens open.

![Causality lens, four panels.](./images/v10-causality-steric.png)

*The `Causality` lens: steric packing attribution, rig validation, force and SNR guidance, and leverage against contacts.*

**`Landscape`** (`Space`) is a translucent phenotype map over the dimmed 3D pore. Labels are placed greedily without collisions (so that close nodes such as `E11Q` and `pH 5.0` stay legible). Hovering previews a mutant live on the pore behind the map. Dragging one node onto another, or `Shift`-clicking, launches the split-wipe.

![Landscape lens over the dimmed pore.](./images/v9-landscape-dark.png)

*The `Landscape` lens.*

**Factual structural descriptions.** The interface never shows verdicts such as "SAFE (2 % risk)". Such a claim has no basis in a continuum model, and a wet-lab user may act on it. It shows verifiable facts instead, for example: "0 inter-chain polar contacts < 4.0 Å in `2WCD` · lumen SASA 68 %; folding and oligomerisation ΔΔG unmeasured."

![Structural Lens on the Glu18 ring.](./images/v4_15_lens_glu18_kr.png)

*The Structural Lens (from an earlier prototype whose risk verdict is superseded by the factual descriptions above).*

### 3.3 Two-layer `⌘K` governance (`FR-56`, `FR-57`, `CON-15`)

`⌘K` comprises two isolated layers, so that no language-model dependency or silent autonomy can reach deterministic workflows.

1. **Layer A: deterministic command palette.** It is always on and uses no LLM and no network. It does fuzzy execution of lens, surface and field switching, arms the split-wipe, opens `Lab Card`, `Electrolyte Calc` and `Clampfit Import`, and resolves `np://study/...` deep links.
2. **Layer B: opt-in project assistant (`FR-57`).** It is disabled until the user enables it for the open project. It bridges `nanopnp.agent.actions` (audit log `agent/actions.jsonl`), routes every project edit through Workbench undo, and enforces the `FR-56` solve budget: a solve starts only after an explicit user *Approve*. It flags any derived figure that was not read verbatim from a stored `FR-25` run record.

---

## 4. Deterministic speed-first multi-fidelity ladder

### 4.1 Measured basis

All latency budgets rest on the `QR-07` benchmark in `docs/project/speed-up.json`: a production-sized problem with `108,512` cells and `1,000,560` unknowns, solved with the default UMFPACK direct solver on four cores of an Intel Xeon at 2.1 GHz.

| Quantity | Measured value |
|---|---|
| Whole cold ePNP-NS solve | `1,468.5 s` (about 24.5 min) |
| Of which linear solves | `1,326.9 s` (33 factorisations) |
| Factorisation time | `36.6 s` (first) and `32.7 s` (median thereafter) |
| One Newton step of the flow stage | about `35 s` |
| Peak resident memory | `8,205 MiB` (about 8.0 GiB; the `QR-07` limit is 8.9 GiB) |
| Small problems | about `9 s` (quickstart) and about `70 s` (the `2WCD` walk-through) |
| 3D `SplitGmres` | 3-field `pnp` (`212,466` unknowns): `21` GMRES iterations, `9.02 s`, `0.64 GiB` peak RSS. 5-field `pnp-ns` at `R/12` (`435,028` unknowns): `29` iterations, `54.2 s`, `3.12 GiB` peak RSS. |

### 4.2 The ladder

| Rung | Mechanism and normative seam | Latency | Valid domain and epistemic badge |
|---|---|---|---|
| **0: cache and `ln c_i` interpolation** | Content-addressed `FR-25` store lookup, then monotone bounded interpolation in `w_i = ln c_i` inside the convex hull of an `FR-24` sweep. Extrapolation is forbidden. Positivity (`NUM-17`) is preserved. | `< 1 ms` | Exact hit: **`FEM · Cached ✓`** with its `FR-49` trust class. Between nodes: **`Interpolated (in-hull)`** (`Preview`). |
| **1: precomputed `FR-47` adjoints** | Solve `Jᵀλ_Q = (∂Q/∂u)ᵀ` once per scalar `Q ∈ {I₀, I_Na, I_Cl, Q_EOF}` **during Stage 11 (`qoi`)** via `.solve_transpose()`. For direct solvers (UMFPACK, PARDISO), this reuses the converged LU factors before they are freed; for 3D `SplitGmres`, it runs an iterative transposed solve. The sensitivity `dQ/dq = −λ_Qᵀ ∂R/∂q` is stored as a per-ring table of about 10 kB. | `< 10 ms` UI read; no solve at hover time | **Fixed-atom charge ranking only**, valid at the run's exact `(V, c_salt, pH)` and never reused across reversed bias. A change with `\|ΔQ\| ≥ 6 e`, or one that flips sign, is badged **`Nonlinear Regime — Queue FEM Sweep`**. |
| **Onboarding preview: browser WebGPU Debye–Hückel** | A compute shader evaluates the analytic screened-Coulomb sum `φ_DH(r) = Σₖ qₖ·exp(−\|r − rₖ\|/λ_D) / (4π ε₀ ε_w \|r − rₖ\|)` onto a `128³` float texture while server-side PROPKA and meshing run (`80–120 s`). The sum ignores the protein–water dielectric boundary. | `< 15 ms` (60 fps) | Works on any user PDB file and has no training data, so it has no out-of-distribution failure. Qualitative only, badged **`Preview · 3D Debye–Hückel`** and never conflated with FEM. |
| **2 (`v2.0`): online `POD-DEIM` ROM in `ln c_i`** | A per-study reduced-order model built from `6–20` converged snapshots of `(φ̃, ln c̃_i, ũ, p̃)` with DEIM hyper-reduction, in pure SciPy with no external weights (`CON-07`, `CON-15`). Precomputed `r×r` Riesz inner-product matrices give the dual-norm residual `‖ℛ(u_ROM)‖_{H⁻¹}`. | `< 15 ms` field; `< 2 ms` residual (design targets) | Positivity holds by construction (`c_i > 0`). The residual certificate either accepts the result or supplies a warm start that is guaranteed to lie on the solution manifold. |
| **3: validated FEM** | The deterministic `NUM-18` neighbour warm-start (`FR-24`; about five Newton steps per rung in the benchmark bias ramp) or a full `SolveStage` continuation, with `SolveHook` residuals streamed over SSE. | about `10 s` to `25 min`, as forecast by `nanopnp project forecast` | Authoritative **`FEM · Open-Pore ✓`** or **`FEM · Blocked ✓`** (with explicit solved-node markers). `NUM-26` dual-route check and full `FR-25` manifest. |

An adjoint tangent is linear, and the nonlinear response can differ by a wide margin. For the ClyA solves behind the prototype, a linear extrapolation in charge from `WT → E18Q` predicts an E18K EOF of −153 nm³/µs at +100 mV. The converged FEM result is −53 nm³/µs, a factor of 2.9 lower in magnitude, because an ionic diode junction forms in the throat. The `6 e` threshold guards against that failure.

### 4.3 Epistemic states on Tape, spine and margin

Every Tape frame, spine trace and margin readout carries one of four states:

1. **`Preview · Debye–Hückel`**, **`Adjoint Rank`** or **`ROM (η < 10⁻²)`**. A dashed amber bottom hairline (`--amber`), dashed curves with an uncertainty envelope and deliberately modest precision (for example `~−3.3 pN`). An explicit `Nonlinear Regime` warning appears when `|ΔQ| ≥ 6 e`.
2. **`Solving · Newton k/N`**. An animated hairline along the frame bottom streams the real residual decay and the `nanopnp project forecast` estimate over SSE.
3. **`FEM · Open-Pore ✓`**. A solid ivory or cobalt hairline, solid curves, the `FR-49` trust pill and an explicit analyte disclosure (`I₀ is the open-pore current; run a blocked sweep for I_res/I₀`).
4. **`FEM · Blocked ✓`**. A solid sage hairline (`--sage`) and solid curves with **point markers at every solved `z` or `s` node**. An orientational-uncertainty disclosure (`±0.05–0.08` in axisymmetric mode) stays until `v1.5` 3D resolves it.

---

## 5. Core `v1.5`: true 3D and the standalone protein and enzyme mode

`v1.0` protects `RSK-15` and `RSK-16` by keeping core physics to steady, 2D-axisymmetric nanopores (`CON-01`). In `v1.5`, core `nanopnp` lifts `N4`. It builds on machinery that already exists: dimension-neutral weak forms (`terms.py`, `BL6`), the `planar3d` integration measures (`measures.py`) and the 3D `SplitGmres` (`iterative.py`, `NUM-22`).

### 5.1 The 3D enabling stack (vetted against `CON-07…12`)

- **Meshing.** Smooth implicit Gaussian-density surfaces, the same density field that builds the `PHY-20` dielectric and ion-exclusion contours, are tetrahedralised by Netgen OCC (in the wheel) or by **`fTetWild`** (MPL-2.0, an unmodified separate package under `CON-09`). **`MMG3D`** (LGPL-3.0) adapts the mesh to a wall-distance metric (`PHY-02`).
- **Far-field boundaries.** Asymptotic Robin (Maxwell–Hall type) conditions at `R = 15–25 nm` should reduce the 3D reservoir unknowns by 3–5× relative to meshing 250 nm reservoirs. The target is an access-conductance error under 0.5 % against a `R = 250 nm` reference (`QR-01` itself requires better than 2 %).
- **Unfitted moving analytes (`ngsxfem`, LGPL-3.0).** One fixed 3D pore mesh carries a signed-distance level set `φ_analyte(x, t) = 0`, enforced by Nitsche's method with ghost-penalty stabilisation. It removes remeshing jitter (`RSK-04`) and opens off-axis trapping stiffness `(k_x, k_y)` and orientation-dependent `I_res(θ, φ, x, y, z)`.
- **3D linear solvers.** `SplitGmres` gains **PyAMG** (MIT, pure wheel) for the vertex-coarse problem and a **wall-normal line-implicit smoother**, the standard remedy for the stalls of point smoothers on boundary-layer elements with aspect ratios up to 1000:1 (`NUM-22`). The exit gate below fixes the iteration count.
- **Small-signal impedance spectroscopy (EIS).** The linearised system `(J(u*) + iωM) û(ω) = b̂(ω)` yields Nyquist and Bode curves over `1 Hz – 10 MHz` with one linear solve per frequency, about 25–30 solves in all.

### 5.2 Standalone protein and enzyme mode (3D only)

Soluble proteins share `nanopnp`'s PDB preparation, PROPKA titration, molecular dielectric and 3D solver. The standalone mode therefore ships **inside core `nanopnp` at `v1.5`**. It must not ship in `v1.0`: azimuthal averaging turns an off-axis active site into a ring and removes the transverse fields.

- **Domain and physics.** Subdomain-restricted 3D `pb` and `epnp`. Restricting ionic screening to the electrolyte domain Ω_w lifts the `PHY-21` solid-domain refusal. The protein sits in an open spherical electrolyte bath with asymptotic Robin boundaries and no lipid bilayer or transmembrane bias.
- **In scope.** 3D surface and cleft potential maps φ(**r**) and variant shifts Δφ, shown by the world-plane split-wipe (`WT ◂ | ▸ Variant`, `Apo ◂ | ▸ Holo`); the active-site Structural Lens (`< 4.0 Å` polar and contact networks); the 1:1 `λ_D` Debye envelope; a **reaction-coordinate spine** `PMF(s)` along entry-tunnel paths `s ∈ [0, L]`; Smoluchowski electrostatic steering rates `k_on([salt], pH)`; and continuous titration `Q(pH)` with the `FR-47` leverage-against-contacts matrix.
- **Out of scope.** The uniform smeared-charge `ε_p = 20` (`PHY-20`) is calibrated for ionic conductance. It SHALL NOT be claimed to predict active-site **vibrational Stark fields** (`MV/cm`) on `< 3.5 Å` H-bonded catalytic bonds. Those need `ε_eff ≈ 2–4` electronic polarisability and atomistic or QM/MM ensembles.

![Light theme with the standalone 3D protein preview (DHFR, 1RX2) and a timeline seam.](./images/v10-daylight.png)

*The standalone protein mode, shown in the light theme as a `Preview`. Electrostatic surface, 1:1 Debye shell and a reaction-path spine.*

---

## 6. Time domain (`v2.0`) and the companion ecosystem (`v2.5+`)

### 6.1 Core `v2.0`: time-domain DAE, 4D streaming and Timeline Tape

Lifting `N3`, core `nanopnp` treats transient ePNP-NS as a stiff index-1 differential–algebraic system. Its dynamics span `10⁻¹⁰ s` (double-layer relaxation) to `10⁰ s` (voltammetry and translocation).

- **Displacement current (`NUM-24`, `NUM-26`).** Transient current extraction MUST include the Maxwell displacement current `−∂ₜ(ε₀ ε_r ∇φ)` (which reduces to `−ε₀ ε_r ∂ₜ∇φ` when `ε_r` is stationary), with `∇ψ` pointing from trans to cis per `NUM-24`, so that capacitive spikes at a voltage step conserve charge across every section. Extending the `NUM-24` domain-indicator form gives

  $$I_{\text{total}}(t) = \int_\Omega \left( F \sum_i z_i \mathbf{J}_i - \frac{\partial}{\partial t}\!\left(\varepsilon_0 \varepsilon_r \nabla\varphi\right) \right) \cdot \nabla\psi \,\mathrm{d}V ,$$

  and the `NUM-26` dual-route identity becomes the transient charge-conservation test.
- **L-stable, positivity-preserving stepping.** Adaptive **`TR-BDF2`** or **`ESDIRK3(2)`** on the `log c_i` branch of `NUM-02` removes the ringing of Crank–Nicolson and the `c_i ≤ 0` failures. Frozen-Jacobian and `SplitGmres` preconditioner reuse carries across stages and across 5–10 time steps.
- **4D storage and Timeline UI.** `IF-07` gains **`VTKHDF`** (BSD-3) for archival transient high-order FEM data, paired with chunked multiscale **`Zarr v3`** (MIT) for streaming. Only the active `[time_chunk, slice_brick]` tiles reach the browser, within `≤ 160 MB` of VRAM. The Tape switches to **`Timeline`** mode to scrub `t ∈ [0, T]` beside live `I(t)` and ion-concentration-polarisation hysteresis traces and animated 3D fronts.

### 6.2 Companion ecosystem (`v2.5+`, via `nanopnp.extensions`)

Solid-state devices, electrochemistry, HPC and ML surrogates ship as versioned companion packages. They register terms, solvers and Monograph panels through `nanopnp.extensions` (§5.5, `QR-14`). This protects core stability (`N1`, `RSK-16`) and avoids the second-system trap.

| Package | Physics and discretisation | Monograph extensions |
|---|---|---|
| **`nanopnp-biofet`** | 3D semiconductor drift–diffusion in **quasi-Fermi potentials** `(φ, φ_n, φ_p)`, with **3D `EAFE`** (edge-averaged, Scharfetter–Gummel-type) or NGSolve **`HDG`**. Primitive carrier densities span too many decades for stable continuous-Galerkin discretisation. Robin or Dirichlet–Neumann gate-oxide coupling and `FR-52` oxide site-binding. | **Interface Spine** (band bending `E_c, E_v, E_F` → oxide → double layer → biomolecule), a 1:1 `λ_D` Debye horizon on the gate surface, and `Causality` panels for `I_DS–V_G`, `g_m` and `ΔV_th`. |
| **`nanopnp-electrochem`** | Transient Butler–Volmer and Marcus–Hush–Chidsey redox boundaries. The primary target is **mediated, mass-transport-limited electrocatalysis**. Rigid-docking direct electron transfer (rate ∝ e^{−β d_ET}) carries explicit structural-uncertainty bands in the manner of `FR-55`. | Steady and cyclic `j–E` voltammograms, Nyquist and Bode EIS, overpotential η and limiting-current attribution. |
| **`nanopnp[hpc]`** | `ngsPETSc` (MIT) with PETSc, Hypre, MUMPS and HPDDM for `10⁶–10⁸` unknowns and optional GPU Krylov–AMG offload. | A cluster or workstation target in the `Solver Outliner`. |
| **`nanopnp-surrogate`** | Log-variable, steric-bounded neural preconditioners, contingent on the Appendix A gates. | An optional acceleration toggle in the project settings. |

### 6.3 Phased roadmap

| Release | Scope | Exit gates |
|---|---|---|
| **`v1.0`** (core, 2D-axisymmetric, steady) | `web/plugins/monograph/` inside the Workbench (`Specimen`, `Causality`, `Landscape`; world-plane GLSL split-wipe; detachable mini-widgets; `Presentation`; `Space` focus guard). Rung 0 cache and `ln c_i` interpolation. Rung 1 `FR-47` adjoints. Real `NUM-24` term currents and `FR-48` `E_rev`. A validated Clampfit CSV importer. The opt-in `FR-56` and `FR-57` assistant. Axisymmetric analyte forces (`FR-21`, `FR-22`) and `FR-55` trajectories. | No physics in JavaScript (`QR-13`). `FR-47` adjoints agree with finite differences to within 1 %. Playwright passes in dark and light themes at `1280×800` and `1440×900` with no errors or overflow. The `nanopnp/case/v0.10` deep-link round trip holds. |
| **`v1.5`** (core, true 3D, standalone proteins, EIS) | Lift `N4`. `SplitGmres` with PyAMG and the line-implicit smoother; `fTetWild` and `MMG3D` meshing with asymptotic Robin boundaries; `ngsxfem` unfitted 3D analytes; harmonic EIS; the core standalone protein and enzyme mode (`PMF(s)`, `k_on`, active-site Δφ split-wipe; no Stark claims); the WebGPU Debye–Hückel preview. | A 3D benchmark reproduces the axisymmetric validation to within 1 %. 3D `SplitGmres` converges in at most 45 iterations on `1000:1` layers. The world-plane split-wipe holds 60 fps under full 3D orbit. |
| **`v2.0`** (core, time domain, `POD-DEIM`) | Lift `N3`. Adaptive `TR-BDF2` or `ESDIRK3(2)` on `log c_i`; displacement current in `NUM-24` and `NUM-26`; `VTKHDF` and `Zarr v3` 4D streaming; the online `POD-DEIM` ROM (`< 15 ms` field, `< 2 ms` certified `H⁻¹` residual); the 4D Timeline Tape. | Transient dual-route charge conservation passes from `10⁻¹⁰` to `10⁰ s`. The ROM residual bound matches the true `H⁻¹` norm within a factor of 1.5. Browser VRAM stays at or below `160 MB`. |
| **`v2.5+`** (companion ecosystem) | `nanopnp-biofet`, `nanopnp-electrochem`, `nanopnp[hpc]` and, if the spike passes, `nanopnp-surrogate`, all via `nanopnp.extensions`. | Each package passes its own domain benchmarks without increasing the core wheel size or import latency (`CON-07`, `RSK-16`). |

The [scope-amendment proposal](./scope-amendment-proposal.md) translates this roadmap into clause-level changes and work packages.

---

## Appendix A: neural-surrogate spike charter

**Venue.** An isolated experiment in the separate repository `willemsk/nanopnp-spikes`. No core `nanopnp` code or dependency changes until every gate below passes.
**Hypothesis.** A geometry-aware neural operator that predicts positivity- and steric-bounded latent variables can accelerate 2D and 3D ePNP-NS solves, as a nonlinear preconditioner or warm-starter, better than the deterministic `NUM-18` neighbour warm-start and the `POD-DEIM` ROM, and it can reliably detect out-of-distribution geometries.
The [neural-surrogate report](./neural-surrogate-sota-report.md) gives the architecture survey, the proof of the bounded parameterisation and the experiment plan.

### A.1 Required investigations

1. **Positivity- and steric-bounded parameterisation (`NUM-17`, `PHY-06`).** Use a **Steric-Bounded Log-Simplex** head,

   $$\phi_j = \Phi_{\max}\,\frac{\exp(\zeta_j)}{\exp(\zeta_0) + \sum_m \exp(\zeta_m)}, \qquad c_j = \frac{\phi_j}{N_A a_j^3}, \qquad \Phi_{\max} = 0.90,$$

   which guarantees both `c_j > 0` and `Σ_j N_A a_j³ c_j < Φ_max < 1` by construction. Elevate linearly from `P1` vertex unknowns to `P2`, so that hierarchical `P2` overshoot cannot trip the Newton state gates (`GateViolationError` in `src/nanopnp/numerics/newton.py`) and force a cold restart.
2. **Architectures on graded unstructured meshes.** Benchmark **`Δ-Transolver++`** and **`Δ-UPT`** (avoiding vanilla GINO, whose uniform FFT grid aliases `λ_D ≈ 0.14 nm` double layers against `~1.56 nm` spacing) on graded pore meshes (`h = 0.03 nm` at the wall to `20 nm` in the reservoir), against strong non-ML baselines: Rung 0 `ln c_i` interpolation, the `POD-DEIM` ROM and **coarse-to-fine mesh continuation (`16k → 108k` cells)**.
3. **Cheap, mesh-independent residual scoring.** A full `H⁻¹` Riesz solve is too slow to run per query. Replace it with one `SplitGmres` preconditioner sweep,

   $$\eta_{\mathcal{R}} = \frac{\lVert P^{-1}\mathcal{R}(u_{\text{NN}}) \rVert_2}{\lVert P^{-1}\mathcal{R}(u_{\text{PB,lin}}) \rVert_2},$$

   verify its spectral equivalence to `H⁻¹`, and measure false-positive and false-negative out-of-distribution rates on held-out topologies (`ClyA → FraC, αHL, MspA, conical solid-state`).
4. **Corpus economics (`QR-06`) and packaging (`CON-07`, `CON-15`).** Quantify the CPU and GPU hours needed for useful cross-pore generalisation, against per-pore fine-tuning. Benchmark CPU-only ONNX Runtime latency on a wet-lab laptop (Python 3.12–3.14). Verify opt-in weight-download semantics that comply with `CON-15`, isolated in `nanopnp-surrogate`.

### A.2 Promotion gates

`nanopnp-surrogate` graduates from spike to `v2.5+` companion package **only if all four gates pass**:

1. **No `NUM-17` cold-ladder fallbacks.** Every neural initial guess passes `check_all(state_gates)`, and the solve reaches the same Newton tolerance at least **3× faster** in wall-clock time than **cold continuation (the `NUM-18` ladder)** and at least **1.5× faster** than **coarse-to-fine mesh continuation**.
2. **Out-of-distribution safety.** At least 95 % recall on held-out pore geometries where the scalar error in `I₀` or `Q_EOF` exceeds 10 %. Such cases downgrade automatically to `OOD · Low Confidence` and write nothing to the `FEM ✓` cache.
3. **CPU laptop usability.** End-to-end inference plus preconditioner residual scoring takes under 250 ms on a CPU-only laptop without CUDA.
4. **Isolation (`CON-07`, `CON-15`).** No change to the core install size, import time or offline behaviour when `nanopnp-surrogate` is not installed.
