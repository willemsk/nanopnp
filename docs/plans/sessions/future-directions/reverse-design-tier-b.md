# Reverse nanopore design — Tier B (continuum shape and charge sculpting)

See [00-overview.md](00-overview.md) for settled decisions, v1 prerequisites, and open rulings.

Tier B solves the continuum inverse problem: given a target electrokinetic behaviour (and optionally
a target analyte body), find an axisymmetric pore geometry $R(z)$ and wall or volumetric charge
distribution ($\sigma(z)$ or $\rho(r, z)$) that optimise the objective subject to geometric,
physical, and manufacturability constraints.

## Codebase realities that shape Tier B

1. **Existing extension hooks match Level 1 directly:** `geometry.pore.shape`
   (`src/nanopnp/geometry/shapes.py:PoreShape`, registering either a wall `Outline` or a full OCC
   `Drawing`) and `inputs.charge.form.name` (`src/nanopnp/charge/fields.py:CHARGE_FORMS`) already
   parameterise axisymmetric profiles and analytic charge distributions with content-hashed caching
   and provenance (`FR-25`, `FR-27`).
2. **Schema additions needed for full Tier B expressiveness:**
   - `boundary_conditions.wall_charge_C_m2` (`src/nanopnp/io/case.py:650–657`) is currently a single
     scalar float; spatially varying $\sigma(z)$ requires a schema extension (`nanopnp/case/v0.9+`).
   - `geometry.pore` defines `REGION_FACES = ("electrolyte", "membrane", "cis", "trans")` with no
     separate `protein` shell (`ε = 20` vs. membrane `ε = 3.2`), which volumetric biological
     blueprints feeding Tier C will require.
   - `exposes:` (`src/nanopnp/api/project/models.py`) currently exposes scalar numeric keys across
     separate model files (continuum vs. physics vs. study); joint spline/charge optimisation needs
     clean cross-model variable binding.
3. **Why Level 2 adjoint shape/charge gradients are NOT "free" via naive `DiffShape`:**
   - **Static wall-distance `GridFunction`:** `wall_distance()` (`src/nanopnp/physics/distance.py:46–115`)
     solves screened-Poisson `decayed`, clamps via nested `ngs.IfPos`, projects `-scale * log(...)`
     via `Set`, zeros boundary DOFs in-place with `ngs.Projector`, and optionally runs `mollify()`.
     `solve/state.py:192–201` passes that static `GridFunction` into `CoupledModel.residual_form`,
     so `Diff`/`DiffShape` on the ePNP-NS weak form sees **zero** sensitivity through `d`. An exact
     gradient requires a hand-wired **3-stage coupled transpose adjoint** (`mollify` → `Projector` +
     `Set` projection → screened-Poisson `varadhan_w`) plus smooth/subgradient handling of `IfPos`
     clamps (including `FittedCorrection.evaluate` in `materials/models.py:130–145`).
   - **`VoxelCoefficient` Trap 21:** `inputs.charge.form` compiles into a `RadialGrid` wrapped as an
     NGSolve `VoxelCoefficient`, whose symbolic `Diff(...)` **silently returns `0.0`**
     (`knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md:380–388`). Level 2 charge
     adjoints must evaluate analytic `ChargeForm` expressions symbolically rather than through
     `VoxelCoefficient`.
   - **Mesh deformation & conservation:** `DepositedCharge` (`src/nanopnp/charge/deposit.py:433–449`)
     is an `L2` `GridFunction` locked to one mesh via `mesh_geometry_digest(mesh)`. Deforming the
     mesh via `mesh.SetDeformation(gf)` (Gangl et al. 2021)[^gangl] requires an explicit
     $\det(F)^{-1}$ pullback (or re-deposition) to preserve `QR-03` charge conservation, and must
     watch `WallDistanceGate` (`min d̄ < -1e-3 nm`, sharp cliff around `wall_h = 0.35 nm`) and local
     `Pe_K >= 1` oscillations before triggering a quality-gated remesh through stages 5–6.
   - **Axisymmetric `r` weight:** Radial deformation shifts both the Jacobian and explicit `r = ngs.x`
     in `Measures`; all shape derivatives must pass finite-difference Taylor-remainder checks
     (Spike 1 in [00-overview.md](00-overview.md)).

## Two-level hybrid architecture (built above `nanopnp.api` first)

Keeping `optimise/` initially above `nanopnp.api` avoids premature `VER-79`/`VER-61` layering
changes while `nanopnp` finishes v1.

1. **Level 1 — Global & multi-objective derivative-free search (3–15 parameters, MVP):**
   `scipy.optimize` + `optuna` / `cma` (`CON-07` compliant; `botorch` optional extra for qEHVI) over
   `Exposed values`, parametric `PoreShape`, and `ChargeForm`. Requires zero FEM solver changes,
   handles multi-point objectives (rectification, $I$–$V$ curve fits via `WP8.24`, Phase 11 analyte
   trapping $\Delta U(z)$), treats exit codes `4`/`5` as first-class infeasible regions, and records
   every candidate with an `FR-25` manifest.
2. **Level 2 — Adjoint-driven local sculpting (20–200+ parameters, post-Spike 1):**
   L-BFGS-B / Hilbert-space shape gradient using exact symbolic charge adjoints (sharing Phase 9's
   `FR-47` infrastructure) and verified `DiffShape` + `SetDeformation` + quality-gated remeshing.

## 2D workhorse vs. 3D verification (`N4`)

On VER-17's pore, 3D `pnp-ns` took 117 s at `R/6` and 54 s/step at `R/12`, with 3D `epnp-ns` ~13×
slower (`SPECIFICATION.md` `CON-01` NOTE). 2D-axisymmetric parametric pores solve in seconds on a
desktop and cover circular solid-state pores, $C_n$ biological pores (`CON-04` caveat), and on-axis
sizing/trapping. 3D (`N4`) enters later strictly as a **multi-fidelity verification / refinement
stage** for off-axis analytes, dipole orientation, and non-axisymmetric geometries.

## Alternative strategies and calibration identifiability

- **1D reduced-order multi-fidelity (Spike 2):** Pure NumPy/SciPy (~10 ms/solve). Must include a
  **radial Poisson–Boltzmann EDL overlap closure** and **cis/trans Maxwell–Hall access resistance**
  to correlate usefully with 2D ePNP-NS across `[0.01, 1.0] M` and `R ∈ [0.5, 5] nm`.
- **Brinkman fixed-mesh topology over `solid_fraction` (`PHY-20`) — [Dropped; see 00-overview.md]:**
  `PHY-20` blends permittivity only while NP/NS live strictly on `fluid`, scaling $D_i(\chi)$ and
  $\mu_i(\chi)$ equally allows ions to partition unphysically into $\chi = 1$ solid zones, and
  `wall_distance()`/`NUM-26` lose crisp boundaries. Dropped in favour of smooth B-spline wall
  deformation + quality-gated remeshing (remains possible later as an external `Registrar.model`
  research plugin if exotic non-simply-connected topologies are ever needed).
- **Active-learning neural operators / conditional generative models:** Attractive later as optional
  plugins trained on cached sweep/optimisation archives (always ending with ePNP-NS + `FR-49`
  verification). Differentiable-FEM rewrites (JAX-FEM/Firedrake) are rejected under `QR-13`/`CON-06`.
- **Calibration non-uniqueness:** $R(z)$, $\sigma(z)$, $\varepsilon_{\text{protein}}$,
  `exclusion_offset_nm`, and `dielectric_transition_nm` strongly trade off in single-curve $I$–$V$
  fits. Calibration workflows should encourage **multi-observable datasets** ($I$–$V$ + multi-$c$
  $G(c)$ + selectivity/EOF) and report **posterior ensembles / Fisher-information uncertainty**
  rather than single point optima.

[^gangl]: P. Gangl, K. Sturm, M. Neunteufel, and J. Schöberl, *Fully and semi-automated shape
differentiation in NGSolve*, Struct. Multidisc. Optim. **63**, 1579–1607 (2021),
`https://doi.org/10.1007/s00158-020-02742-w`.
