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
   - `src/nanopnp/geometry/shapes.py` defines `REGION_FACES = ("electrolyte", "membrane", "cis", "trans")` with no
     separate `protein` shell (`ε = 20` vs. membrane `ε = 3.2`), which volumetric biological
     blueprints feeding Tier C will require.
   - `exposes:` (`src/nanopnp/api/project/models.py`) currently exposes scalar numeric keys across
     separate model files (continuum vs. physics vs. study); joint spline/charge optimisation needs
     clean cross-model variable binding.
3. **Why Level 2 adjoint shape/charge gradients are NOT "free" via naive `DiffShape`:**
   - **Static wall-distance `GridFunction`:** `wall_distance()` and `mollify()` (`src/nanopnp/physics/distance.py`)
     solves screened-Poisson `decayed`,[^varadhan1967][^crane2013] clamps via nested `ngs.IfPos`, projects `-scale * log(...)`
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
     `VoxelCoefficient`. The same knowledge note records the remedy that exists for a gridded field,
     `density/grid.py:coefficient_gradient`; `CHARGE_FORMS`' builders are NumPy callables, so the
     symbolic route needs a second, symbolic builder for each form.
   - **Mesh deformation & conservation:** `DepositedCharge` (`src/nanopnp/charge/deposit.py:477–501`,
     bound via `gridfunction()` at `429–473`) is an `L2` `GridFunction` locked to one mesh via
     `mesh_geometry_digest(mesh)`. Deforming the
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
   `scipy.optimize` + `optuna`[^akiba2019] / `cma`[^hansen2001] (`CON-07` compliant; `botorch`[^balandat2020] optional extra for qEHVI[^daulton2020]) over
   `Exposed values`, parametric `PoreShape`, and `ChargeForm`. Requires zero FEM solver changes,
   handles multi-point objectives (rectification, $I$–$V$ curve fits via `WP8.24`, Phase 11 analyte
   trapping $\Delta U(z)$), treats exit codes `4` (a gate abort) and `5` (non-convergence) as first-class infeasible regions, and records
   every candidate with an `FR-25` manifest.
2. **Level 2 — Adjoint-driven local sculpting (20–200+ parameters, post-Spike 1):**
   L-BFGS-B[^byrd1995] / Hilbert-space shape gradient using exact symbolic charge adjoints (sharing Phase 9's
   `FR-47` infrastructure) and verified `DiffShape` + `SetDeformation`[^gangl] + quality-gated remeshing.

## 2D workhorse vs. 3D verification (`N4`)

On VER-17's pore, 3D `pnp-ns` took 117 s at `R/6` and 54 s/step at `R/12`, with 3D `epnp-ns` ~13×
slower (`SPECIFICATION.md` `CON-01` NOTE). A coarse 2D-axisymmetric cylinder solves in seconds on a
desktop, and a ClyA reference case takes tens of minutes (its hardest point 134 s at 25k unknowns and
500 s at 66k); an optimisation's budget follows from the case's size. 2D cases cover circular solid-state pores, $C_n$ biological pores (`CON-04` caveat),[^willems2020] and on-axis
sizing/trapping. 3D (`N4`) enters later strictly as a **multi-fidelity verification / refinement
stage** for off-axis analytes, dipole orientation, and non-axisymmetric geometries.

## Alternative strategies and calibration identifiability

- **1D reduced-order multi-fidelity (Spike 2):** Pure NumPy/SciPy (~10 ms/solve). Must include a
  **radial Poisson–Boltzmann EDL overlap closure** and **cis/trans Maxwell–Hall access resistance**[^hall1975]
  to correlate usefully with 2D ePNP-NS across `[0.01, 1.0] M` and `R ∈ [0.5, 5] nm`.
- **Brinkman fixed-mesh topology[^borrvall2003] over `solid_fraction` (`PHY-20`) — [Dropped; see 00-overview.md]:**
  `PHY-20` blends permittivity only while NP/NS live strictly on `fluid`, scaling $D_i(\chi)$ and
  $\mu_i(\chi)$ equally allows ions to partition unphysically into $\chi = 1$ solid zones, and
  `wall_distance()` (`NUM-31`) and its gate (`NUM-34`) lose crisp boundaries. Dropped in favour of smooth B-spline wall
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

[^varadhan1967]: S. R. S. Varadhan, *On the behavior of the fundamental solution of the heat equation
with variable coefficients*, *Commun. Pure Appl. Math.* **20**(2), 431–455 (1967),
`https://doi.org/10.1002/cpa.3160200210`.
[^crane2013]: K. Crane, C. Weischedel, and M. Wardetzky, *Geodesics in heat: A new approach to
computing distance based on heat flow*, *ACM Trans. Graph.* **32**(5), 152 (2013),
`https://doi.org/10.1145/2516971.2516977`.
[^gangl]: P. Gangl, K. Sturm, M. Neunteufel, and J. Schöberl, *Fully and semi-automated shape
differentiation in NGSolve*, *Struct. Multidisc. Optim.* **63**(3), 1579–1607 (2021),
`https://doi.org/10.1007/s00158-020-02742-w`.
[^akiba2019]: T. Akiba, S. Sano, T. Yanase, T. Ohta, and M. Koyama, *Optuna: A Next-generation
Hyperparameter Optimization Framework*, *Proc. 25th ACM SIGKDD Int. Conf. Knowledge Discovery & Data
Mining*, 2623–2631 (2019), `https://doi.org/10.1145/3292500.3330701`.
[^hansen2001]: N. Hansen and A. Ostermeier, *Completely Derandomized Self-Adaptation in Evolution
Strategies*, *Evol. Comput.* **9**(2), 159–195 (2001),
`https://doi.org/10.1162/106365601750190398`.
[^balandat2020]: M. Balandat *et al.*, *BoTorch: A Framework for Efficient Monte-Carlo Bayesian
Optimization*, *Adv. Neural Inf. Process. Syst.* **33** (NeurIPS 2020),
`https://arxiv.org/abs/1910.06403`.
[^daulton2020]: S. Daulton, M. Balandat, and E. Bakshy, *Differentiable Expected Hypervolume
Improvement for Parallel Multi-Objective Bayesian Optimization*, *Adv. Neural Inf. Process. Syst.*
**33** (NeurIPS 2020), `https://arxiv.org/abs/2006.05078`.
[^byrd1995]: R. H. Byrd, P. Lu, J. Nocedal, and C. Zhu, *A Limited Memory Algorithm for Bound
Constrained Optimization*, *SIAM J. Sci. Comput.* **16**(5), 1190–1208 (1995),
`https://doi.org/10.1137/0916069`.
[^willems2020]: K. Willems, D. Ruić, F. L. R. Lucas, U. Barman, N. Verellen, J. Hofkens, G. Maglia,
and P. Van Dorpe, *Accurate modeling of a biological nanopore with an extended continuum framework*,
*Nanoscale* **12**, 16775–16795 (2020), `https://doi.org/10.1039/D0NR03114C`.
[^hall1975]: J. E. Hall, *Access resistance of a small circular pore*, *J. Gen. Physiol.* **66**(4),
531–532 (1975), `https://doi.org/10.1085/jgp.66.4.531`.
[^borrvall2003]: T. Borrvall and J. Petersson, *Topology optimization of fluids in Stokes flow*,
*Int. J. Numer. Methods Fluids* **41**(1), 77–107 (2003), `https://doi.org/10.1002/fld.426`.
