# The Living Nanopore Monograph: vision report

**Status:** design proposal. Nothing in this document changes `SPECIFICATION.md` or ships in the current release.
**Audience:** the author, contributors and reviewers who need the case for the direction before the detail.
**Detail:** the [master design specification](./gui-next-design-spec.md) holds the normative layout, tokens, interfaces and release gates.

---

## 1. Summary

The `nanopnp` Workbench is a careful, trustworthy simulation package in the manner of COMSOL or VS Code. It suits configuring meshes, checking provenance and running studies. It makes the user think like a solver operator, though, when the question is usually an experimentalist's: *why does this pore behave as it does, and which mutation should I clone next?*

This report proposes **the Living Nanopore Monograph**: a visual perspective *inside* the existing Workbench, not a second application. The Monograph replaces form-filling with direct manipulation. The user orbits a real 3D molecule, wipes between two variants across the same view, watches ion and water flow, and moves from an instant estimate to a converged finite-element (FEM) result without losing track of which is which. The design leaves clean seams for three later capabilities: true 3D solves, time-domain solves and companion packages for bio–solid-state devices.

![Specimen view in the dark theme: borderless telemetry margin on the left, ClyA pore with an amber DHFR analyte, axial spine on the right and the Experiment Tape along the bottom.](./images/v10-specimen-dark.png)

*The `Specimen` lens in the dark theme for wild-type ClyA with apo-DHFR at +100 mV (cis grounded): I₀ = +125.8 pA, G = 1.26 nS. The reversal potential shown is an analytic GHK estimate, and the interface badges it as such.*

---

## 2. The interface

The Monograph should feel like a precision optical instrument, closer to a Zeiss microscope than to a dashboard or a sci-fi head-up display. Every element earns its pixels, and the molecule and the physics carry the colour.

### 2.1 Defining features

- **Warm editorial precision.** The default dark theme, *Smoked Titanium* (`#101114`), pairs warm bone-ivory text with a serif used only for the specimen title and two hero readouts (ionic current and reversal potential). Every control, unit and plot label is set in tabular monospace with proper subscripts (`I₀`, `V_rev`, `λ_D`, `k_B T`). A one-click toggle switches to *Warm Alabaster* (`#f3f1ec`) for lab meetings and figure preparation.
- **Borderless layout.** Telemetry prints onto a quiet left margin, held readable by a soft directional fade and an adaptive contrast scrim. A slim right-hand **axial spine** plots the potential of mean force (PMF) and the net axial force `F_net` along the pore axis, beside a draggable analyte bead and a clickable `I–V` sparkline.
- **Figure–ground separation (`Studio` surface mode).** Painting the pore and the analyte in the same red–blue electrostatic palette makes them camouflage each other. In `Studio` mode, the default, the pore is a matte sculptural surface with electrostatics confined to a luminous wash inside the lumen, and the analyte is a warm-amber body. The full electrostatic surface (red − / blue +), the electro-osmotic-flow (EOF) leverage `∂EOF/∂q` and an inter-subunit contact-risk surface remain one click away, each with a synchronised colour bar.
- **The 3D split-wipe (`WT ◂ | ▸ E18K`).** Dragging a hairline curtain across the live 3D cutaway splits the molecular surface tint, the embedded continuum field and the 3D ion and water tracers between two variants. Both halves share one **locked colour scale**, and the telemetry margin switches to `A → B (Δ)` differences. Double-clicking collapses the view to a full-pore `Δ (B − A)` map, and `X` blinks between `A` and `B`. When the comparison is between two *analyte* states in the same pore (`Apo-DHFR` against `DHFR·NADPH`), the host pore stays unified and the analyte shows two force vectors. The host field has not changed, and the interface does not imply that it has.
- **The Experiment Tape.** One slim (`58 px`) floating filmstrip replaces separate variant buttons, batch staging, job lists and comparison pickers. Wild type is pinned in slot 0. Each frame carries a small biophysical signature: EOF direction, selectivity sign, a capture/eject chevron and a solid or dashed fidelity bar. Hovering a frame shows live deltas in the margin and curves. Dragging one frame onto another, or `Shift`-clicking, arms the split-wipe, and `←` / `→` step through frames. When time-domain solving arrives, the same strip gains a `Variants | Timeline` switch.

![Oblique split-wipe: wild-type ClyA on the left of a world-plane curtain and E18K on the right, with the margin showing Δ readouts.](./images/v10-oblique-split-wipe.png)

*The split-wipe at an oblique camera angle. The curtain is a plane in world space, so it stays geometrically correct under any orbit (§4.2).*

### 2.2 Three lenses

| Lens | Purpose |
|---|---|
| **`Specimen`** (default) | Full-bleed 3D pore, split-wipe, telemetry margin and axial spine. |
| **`Causality`** | Physical attribution beside wet-lab validation: see the list below. |
| **`Landscape`** (`Space`) | A translucent phenotype map over the dimmed live pore. Tap `Space` to lock it open or hold to peek. Hovering a dot previews that mutant on the pore behind it, and dragging one dot onto another opens their split-wipe. |

The `Causality` lens combines five things:

- the governing-equation terms, each translated into plain electrophysiology and mapped onto the pore cross-section where it dominates;
- a Clampfit `I–V` overlay with `12/13/14-mer` oligomer reference bands;
- stacked Na⁺/Cl⁻ current shares and the electrophoretic, electro-osmotic and steric force breakdown;
- Kramers dwell-time and Bessel-filter signal-to-noise guidance;
- a matrix of residue leverage against `<4 Å` inter-subunit contacts.

![Causality lens: four panels showing the Borukhov steric packing fraction, the I–V curve with Clampfit overlay, force decomposition with SNR, and charge leverage against structural contacts.](./images/v10-causality-steric.png)

*The `Causality` lens for ClyA. The first panel maps the prototype's illustrative Borukhov packing-fraction overlay, Φ = Σⱼ N_A aⱼ³ cⱼ, which peaks at 0.736 here using larger effective hydrated volumes (`N_A a³ = 0.225` and `0.173 M⁻¹`) computed client-side. Under `PHY-05` (`a_i = 0.5 nm`, `N_A a_i³ ≈ 0.0753 M⁻¹`), peak Φ is strictly below 0.33 for wild-type ClyA at +100 mV. The production build computes Φ server-side under `PHY-05`, and the solver requires Φ < 1 at every iteration.*

### 2.3 Residue picking and the `⌘K` palette

Left-clicking a 12-fold residue ring opens the **Structural Lens**. It fades a local glass band to reveal 3D ball-and-stick side chains and `<4 Å` salt-bridge lines. Right-clicking opens a cursor-local **radial quick-mutate wheel**.

![Structural Lens showing the Glu18 ring as ball-and-stick side chains inside a translucent slab, with an inline mutation preview.](./images/v4_15_lens_glu18_kr.png)

*The Structural Lens on the Glu18 ring, with the charge-reversing `K/R (+1)` substitution previewed inline. This frame comes from an earlier prototype: its "risk 2 %" verdict is superseded by the factual contact counts described in §5.*

There is no permanent chat sidebar. `⌘K` opens a palette with two strictly separate layers: a deterministic local command palette, and an assistant that is off until the user enables it for the project (§3 of the [design specification](./gui-next-design-spec.md)).

### 2.4 Themes and further views

![Specimen view in the light theme, showing a standalone 3D DHFR surface with electrostatic colouring, a Debye shell and a path PMF.](./images/v10-daylight.png)

*The light theme, calibrated for bright rooms, lab meetings and paper figures. This frame shows the standalone-protein preview planned for `v1.5` (§4), with a `Preview` badge.*

![Landscape lens: a translucent phenotype map floating over the dimmed pore, with mutation trajectories and a two-node comparison.](./images/v9-landscape-dark.png)

*The `Landscape` lens: each variant sits at its selectivity (horizontal) and EOF flux (vertical). The horizontal axis here is an analytic GHK estimate. The production lens plots the server-computed FEM reversal potential.*

> [!NOTE]
> The screenshots come from interactive prototypes that use 24 stored `nanopnp` ePNP-NS solutions (six ClyA variants at −100, −50, +50 and +100 mV) and the real `2WCD` (ClyA) and `1RX2` (DHFR) structures. The prototype still contains hard-coded PDE zone boxes and client-side GHK helpers. The production build SHALL replace both with server-computed `nanopnp` outputs (`QR-13`).

---

## 3. Fast exploration without losing scientific trust

A live tool needs answers in milliseconds, but a production FEM solve takes tens of minutes. The obvious remedy is a neural "super-resolution" for solutions. Measured against the actual solver, three facts rule it out for the core install.

### 3.1 What the benchmarks show

1. **Real solves are slow.** The `QR-07` benchmark (`docs/project/speed-up.json`) is a production-sized problem with 108,512 cells and 1,000,560 unknowns, solved with the default UMFPACK direct solver on four cores. A full cold ePNP-NS solve takes **1,468.5 s (about 24.5 min)** and peaks at **8.0 GiB** (8,205 MiB; the `QR-07` limit is 8.9 GiB). The linear solves account for 1,326.9 s of that. Each of the 33 factorisations takes 32.7–36.6 s, and one Newton step in the flow stage takes about 35 s. Even three "polish" steps at full resolution take around 105 s.
2. **Neural warm-starts are brittle here.** The solver works in primitive concentrations and checks strict positivity and steric-packing gates *before* the first Newton iteration (`NUM-17`, `PHY-06`). A neural guess with a 1–3 % error, projected onto curved quadratic elements, readily yields small negative concentrations or over-packed pockets. The solver then rejects the warm start and restarts cold. Shipping an ML framework and hundreds of megabytes of weights also conflicts with the install promise (pure wheels, no compiler, no unsolicited network access: `CON-07`, `CON-15`). A training corpus of 50,000–200,000 solves that covers arbitrary user-uploaded pores is out of reach.
3. **First-order adjoints rank leverage but fail on large charge changes.** In the ClyA solves behind the prototype, a linear extrapolation in charge from `WT → E18Q` (ΔQ = +12 e) predicts an E18K (ΔQ = +24 e) EOF of **−153 nm³/µs** at +100 mV. The converged FEM result is **−53 nm³/µs**, so the linear prediction overshoots by a factor of about 2.9, because an ionic diode junction forms in the throat. Adjoints are reliable for *ranking which rings matter*. They cannot stand in for the nonlinear response to a charge flip.

### 3.2 The multi-fidelity ladder

Responsiveness therefore comes from physics-respecting tiers, each honest about what it knows:

```mermaid
flowchart LR
    A["Cache and ln c interpolation (under 1 ms)"] --> B["Precomputed charge adjoints (under 10 ms)"]
    B --> C["Browser WebGPU Debye-Hückel preview (under 15 ms)"]
    C --> D["Online POD-DEIM ROM (under 15 ms, v2.0)"]
    D --> E["Optional neural preconditioner (companion package)"]
    E --> F["Validated FEM (real solver with forecast)"]
```

- **Cache and log-space interpolation (`< 1 ms`).** Scrubbing across completed sweeps runs at 60 fps. Interpolating in `ln c` keeps concentrations strictly positive inside steep double layers.
- **Precomputed fixed-atom charge adjoints (`< 10 ms` lookup).** At the end of each solve, while the converged factorisation is still in memory, the solver computes the charge sensitivity of each scalar output `Q` with one adjoint solve, `Jᵀλ = (∂Q/∂u)ᵀ`, and stores a small per-ring table (about 10 kB). The table ranks hot-spot rings and shows local trends. The interface flags **`Nonlinear Regime — Queue FEM`** whenever a proposed change exceeds about 6 elementary charges or flips sign.
- **Browser WebGPU screened-Coulomb preview (`< 15 ms`, no server training).** When a user uploads a new PDB file, server-side protonation and meshing take 80–120 s. A small WebGPU shader meanwhile evaluates the analytic Debye–Hückel (screened-Coulomb) potential of the atomic charges at 60 fps. It has no training set, so it has no out-of-distribution failure mode. It ignores the protein–water dielectric boundary and is therefore strictly a qualitative preview.
- **Online parametric reduced-order model (`POD-DEIM`, `v2.0`).** Once a study holds 6–20 converged 3D or transient snapshots, a reduced-order model in log variables, written in pure SciPy with no ML weights, lets the user scrub continuously across voltage, salt, pH or ring charge. An exact residual check costs under 2 ms.
- **Optional neural preconditioner (`nanopnp-surrogate` companion package).** Once large 3D and transient archives exist, a neural model belongs *outside* core `nanopnp`. It predicts log-concentrations and a bounded packing fraction, so positivity holds by construction, and it accelerates iterative solvers. The [neural-surrogate report](./neural-surrogate-sota-report.md) sets out the gates it must pass.
- **Validated FEM.** The interface shows an honest runtime forecast and streams Newton residuals. Sweeps warm-start deterministically from a converged neighbour.

### 3.3 The visual trust contract

Every view labels its fidelity in one of three classes, plus a transient *solving* state:

| Class | Appearance | Meaning |
|---|---|---|
| **`Preview`** | Dashed amber | Cache interpolation between solved points, a Debye–Hückel preview, an adjoint tangent, or an open-pore point-particle force estimate. |
| **`FEM · Open-Pore`** | Solid, neutral or teal | A converged finite-element solve with its manifest. The displayed current is the open-pore `I₀`. |
| **`FEM · Blocked`** | Solid, with markers at every solved node | A self-consistent solve with the analyte in the pore, which gives `I_res/I₀(z)` without hiding coarse points under a smooth spline. |

---

## 4. Beyond `v1.0`: true 3D, time domain and bio–solid-state devices

The codebase already has the foundations: dimension-neutral weak forms, a 3D block-preconditioned Krylov solver (`SplitGmres`, `NUM-22`) that converged in 21 iterations for 3-field `pnp` (`212,466` unknowns, `0.64 GiB` peak RSS) and 29 iterations for 5-field `pnp-ns` (`435,028` unknowns, `3.12 GiB` peak RSS), and a registrar for companion-package extensions (`nanopnp.extensions`).

### 4.1 Roadmap

```mermaid
flowchart TD
    V1["v1.0: 2D-axisymmetric pores and the Monograph plugin"] --> V15["v1.5: true 3D static, 3D protein analysis, harmonic EIS"]
    V15 --> V2["v2.0: time-domain DAE, POD-DEIM ROM, 4D Timeline Tape"]
    V2 --> V25["v2.5+: companion packages (Bio-FET, electrochemistry, HPC, surrogate)"]
```

**`v1.5` — 3D asymmetric pores and standalone proteins.**

- *Why not earlier.* An axisymmetric solver azimuthally averages an asymmetric enzyme, so its off-axis active-site cleft becomes a 360° ring and the transverse electric field disappears. Standalone enzymes therefore have no place in the 2D-axisymmetric `v1.0`.
- *What 3D enables.* Asymmetric pores (αHL side portals, helicase–MspA), off-axis and tumbling analytes, and 3D substrate steering (`PMF(s)` and the association rate `k_on`) become physically sound. Because biopores already bring PDB preparation, PROPKA, surface generation and 3D electrostatics into core `nanopnp`, standalone protein and enzyme electrostatics belong in core too.
- *A permanent limit.* A uniform `ε_protein = 20` (`PHY-20`) is calibrated for ionic conductance. It cannot predict vibrational Stark fields (MV/cm) on buried, `<3.5 Å` H-bonded catalytic bonds, which need QM/MM or polarisable molecular dynamics.
- *Harmonic impedance spectroscopy (EIS).* Small-signal EIS computes Nyquist and Bode curves over 1 Hz–10 MHz with one linear solve per frequency, so about 25 solves (seconds) replace long time-stepping.

**`v2.0` — time-domain electrophysiology and cyclic voltammetry.**

- Capacitive voltage steps, translocation traces `I(t)`, memristive ion-concentration-polarisation hysteresis and cyclic voltammetry (`j–E`).
- L-stable implicit stepping (`TR-BDF2` or `ESDIRK`) in log-concentrations, with the Maxwell displacement current `−∂ₜ(ε₀ ε_r ∇φ)` included so that transient charge is conserved across sections (§6.1 of the design specification).

**`v2.5+` — bio–solid-state devices as companion packages.** Core `nanopnp` stays focused on electrolyte transport, which protects a sole maintainer (`RSK-16`), while companions register their own physics through `nanopnp.extensions`:

| Package | Scope |
|---|---|
| `nanopnp-electrochem` | Redox kinetics (Butler–Volmer, Marcus–Hush–Chidsey) on 3D enzyme electrodes. Mediated, mass-transport-limited electrocatalysis comes first. Direct electron transfer with a rigid docking pose is too sensitive to geometry: the rate varies by 100–1,000× across `2–4 Å`. |
| `nanopnp-biofet` | 3D nanowire and ribbon Bio-FETs: threshold-voltage shifts `ΔV_th` against the Debye screening length `λ_D`. Solved in smooth quasi-Fermi potentials with edge-averaged (Scharfetter–Gummel-type) or HDG discretisations, because primitive carrier densities span too many decades to discretise stably. |
| `nanopnp[hpc]` | Optional cluster scaling (PETSc, Hypre). |
| `nanopnp-surrogate` | Log-variable neural preconditioners, if the spike passes its gates. |

### 4.2 Enabling technologies

| Technology | Licence | Why it matters |
|---|---|---|
| `ngsxfem` | LGPL-3.0 | One fixed, high-quality 3D pore mesh with a moving or rotating level-set analyte. It removes remeshing jitter, which matters when the net force is a `~0.1 pN` residual of two `~10 pN` terms (`RSK-04`). |
| `fTetWild` and `MMG3D` | MPL-2.0 and LGPL-3.0 | Sliver-free tetrahedral meshing with anisotropic refinement of thin Debye layers, without the GPL and AGPL conflicts of default-path Gmsh (`CON-10`) and TetGen (`CON-12`). |
| Asymptotic far-field boundaries (`R = 15–25 nm`) | — | A 3–5× reduction in 3D problem size against meshing 250 nm reservoirs, subject to a 0.5 % access-conductance check. |
| `VTKHDF` and `Zarr v3` | BSD-3 and MIT | Archival and chunked streaming storage for 4D data, so that only the active time chunk and slice brick reach the browser, within a 160 MB GPU budget. |

### 4.3 Five low-cost seams to fix now

1. **Generalised path coordinates** (`origin`, `normal`, `s_nm`) in the UI view-model, in place of a scalar `z_nm`. 3D enzyme tunnels and Bio-FET gate normals can then be added without a rewrite.
2. **An optional `(time_s | freq_Hz)` index** on every Experiment Tape frame and binary array payload from the start.
3. **World-plane fragment-shader clipping** instead of 2D `gl.scissor` for the split-wipe. The world-plane test is five lines of GLSL. A screen-space scissor slices diagonally across `(r, z)` as soon as the camera leaves the side-on view and cannot follow an off-centre orbit target.
4. **`.solve_transpose()`** on the linear-solver interface and on `SplitGmres`. It enables 2D charge adjoints in `v1.0` and 3D adjoints in `v1.5`.
5. **`ln c` as the canonical variable** for interpolation, reduced-order models and any later neural helper. Strict positivity then holds everywhere by construction.

---

## 5. Design choices and the alternatives rejected

| Choice | Rationale | Alternative rejected |
|---|---|---|
| Monograph ships as a **Workbench plugin perspective** (`web/plugins/monograph/`) | It shares the server, server-side undo, binary array channels and project folders. One maintainer cannot sustain two browser applications on the scale of the existing Workbench (tens of thousands of lines). | A separate frontend with its own `/api/next/*` protocol would split undo and project state. |
| **Hybrid layout**: borderless fixed margins by default, optional detachable mini-widgets (`Compare Mini-Lens`, `Solver Outliner`) and a `Presentation` mode | It gives the best legibility by default and leaves power users a way to pin what they need. | Fully draggable, edge-snapping docks on every panel: too cluttered. A fully fixed layout: too rigid for long sessions. |
| **World-plane shader clipping** for the split-wipe, with dual-mesh picking | It is correct at any `Oblique`, `Cis` or `Trans` camera angle. | A 2D screen-space scissor (wrong under orbit), or locking the camera to the cutaway (which forbids free orbit). |
| Fast exploration by **deterministic tiers** (cache, adjoints, WebGPU preview, `POD-DEIM`) | It needs no ML dependency in core, and every tier carries a trust badge. | A neural surrogate in core `v1.0`: the positivity gates, packaging rules and data economics above rule it out. Neural work proceeds in a separate spike (see the [neural-surrogate report](./neural-surrogate-sota-report.md)). |
| **Adjoints rank, not predict** | First-order sensitivities cannot follow a `\|ΔQ\| ≥ 6 e` change (§3.1). | Presenting adjoint slopes as mutation predictions. |
| **Server-computed physics only** | Current, `E_rev` and force terms come from `nanopnp` (`QR-13`), including the Borukhov steric term. Deep links use the canonical case hash. | Client-side GHK, hard-coded zone boxes and ad hoc `NP9\|…` share strings. |
| **Factual structural descriptions** | The interface reports, for example, "0 inter-chain polar contacts < 4.0 Å in 2WCD; folding stability unmeasured". | Authoritative verdicts such as "SAFE (2 % risk)", which imply knowledge the model does not have. |
| **`⌘K` in two layers** | A deterministic command palette needs no network. The assistant is opt-in per project, routes edits through Workbench undo and asks for approval before starting any solve (`FR-56`, `FR-57`, `CON-15`). | A single always-on assistant, or deferring the assistant altogether. |
| **Standalone enzymes wait for 3D**, then ship in core | 2D-axisymmetric averaging makes them physically invalid. Core already owns the shared PDB, PROPKA and solver machinery. | Enzymes in `v1.0`, or in a separate package. |
| **Bio-FETs and enzyme electrodes ship as companions** | They add physics outside electrolyte transport in pores (`N1`), and they need 3D and transient cores first. | Integrating them in core `nanopnp`. |

---

*Next: the [master design specification](./gui-next-design-spec.md) for the normative detail, and the [README](./README.md) for the full document set and the runnable prototype.*
