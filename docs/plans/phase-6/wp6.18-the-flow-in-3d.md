# WP6.18 — The flow in 3D

**Status: delivered, 30 November 2026; VER-86 and VER-87 hold on every mesh.** Written 30 November 2026 by Fable 5.2 at high effort, on the code at
`c744efc`. Inherits RUL-P6.19-1 to RUL-P6.19-3, CON-01's NOTE,
[WP6.16](wp6.16-ver-17-on-a-3d-mesh.md)'s trial and its prototype `prototype/wp6.16-flow-3d` at `a63c036`,
[WP6.15](wp6.15-the-iterative-solver.md)'s solver and the test scope (§8.2.13 N1). Its last commit on `main` takes
`v0.7.0-alpha.18` (§8.4.1).

The [Phase 6 plan](phase-6-library-foundations.md)'s WP6.18 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong; identifiers are pointers into it.

## In brief

**What changes.** This package adds the two checks you ruled for the fluid flow in 3D. The first solves the
textbook flow in a straight charged tube on a 3D mesh and compares its velocity with the formula, for a thick
and a thin charged layer at the wall. The second solves a small charged pore twice, in 3D and 2D, and
compares the electrical current, each ion's share of it and the flow rate. Planning measured both: the tube
lands at a sixth of the 0.1 % it is allowed, and the pore's 3D answers close on the 2D ones as the wall's mesh
is refined. A user notices nothing: only tests and records change.

**Cost.** About 1 session carried, 3 to 5 agent hours and 5 to 7 times you act. Every push's checks grow by
about 80 seconds of one of four workers, and each night's by three minutes.

**What could go wrong.** The total current barely feels the flow, so the check also holds each ion's current,
which the flow moves by 2 to 3 %. Meshes differ a little between Linux, macOS and Windows: a check that passes
here with under three times its margin could fail there, and would show at night or at the close.

**Your call.** You ruled the one decision that was yours: the pore's check runs on a coarse 3D mesh on every
push, within 1 % in the currents and 2 % in the flow rate, and on a fine one each night. It remains to
approve the plan by merging its pull request. *Recommendation:* merge it; planning measured every check to pass.

## Execution brief

Scope: two Tier 2 benchmarks of the flow on a 3D mesh, in a new test file; their clauses in §7.3; the records.
No file under `src/` changes (N4).

It discharges RUL-P6.19-1 and RUL-P6.19-3, the Phase 6 plan's criterion 17 and its open decision 27. It claims
**VER-86** and **VER-87**, new in §7.3 with this plan's commit, and amends CON-01's NOTE and Appendix A's CON-01
row to name them. PHY-08 binds the body force, NUM-17 the gates, NUM-22 the solver, NUM-24 to NUM-27 the current
and the flow rate. No `IF-`, no open `OPN-`.

D7 is ruled by the author, RUL-6.18-1 ([the record](../../../specification/history/wp6.18-the-flow-in-3d.md));
the other seven are the plan's.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The tube** | The whole cylinder, no symmetry cut: radius 2 nm as VER-14's, **0.5 nm long**, its axis along `z`, faces `wall` and `end`. Netgen at 0.2 nm with `min(0.2, λ_D/4)` on the wall, as VER-14's 2D mesh is sized, grading 0.2, eight 3D optimisation steps, gated by `check_tetrahedra`, then curved to order 2. On the ends the potential is natural, the transverse velocity zero and the axial velocity natural. **Not** 1 nm long, and not VER-83's `_cylinder`, which stays | The closed form does not depend on `z` (VER-83's NOTE). At 1 nm the thin regime's direct solve peaks at 7.1 GiB; at 0.5 nm, 2.2 GiB (*Grounding*). Decided by the plan |
| **D2 The tube's solve** | VER-14's own hand-built solve, shared: the builder of `tests/tier2/test_electroosmosis.py` takes the mesh, the measure and the velocity space, and the 3D test imports it. The linear double layer by `solve_pb_recorded`, the Stokes operator composed from the production terms, one direct solve by `solve_linear`. **Not** `SplitGmres`, and not a second copy of the builder | The phase entry: built by hand as the 2D test builds it. `SplitGmres` refuses a space with no scalar field. One builder cannot drift from VER-14's. Decided by the plan |
| **D3 The tube's oracle** | VER-86, at `λ_D` 2 nm and 0.2 nm: the axial velocity at 40 radii along each of eight directions of the mid-plane, each direction's relative ℓ² error under **10⁻³**. Also the transverse velocity under 10⁻³ of the largest axial speed, and the pressure under 10⁻³ at half the radius on three heights | RUL-P6.19-3: VER-14's 10⁻³ stands, in both regimes. VER-14's 10⁻⁴ on the radial velocity rests on its axis condition, which a 3D mesh lacks (*Grounding*). Measured 1.7 × 10⁻⁴ and 4.1 × 10⁻⁵. Decided by the plan |
| **D4 The twin** | VER-87: the trial's small charged pore, `pnp-ns` at 1 M and 25 mV, the wall at −0.5 in NUM-09's units. In 3D by `CoupledModel.solve` under `PLANAR_3D` and `SplitGmres`, NUM-17's gates on, then `qoi.extract`, which checks NUM-26. In 2D by the same calls under `AXISYMMETRIC` on a mesh at 0.3 nm with **0.0625 nm** on the wall, the membrane at 10⁻⁶, solved once a module | The phase entry; RUL-P6.19-1. At 0.0625 nm the twin is within 0.02 % of its own limit; at the trial's 0.125 nm, 0.07 %. Decided by the plan |
| **D5 What the twin holds** | The total current, **each ion's current** and the flow rate, each relative to the twin's | Without the flow the total current moves by 0.05 % and the ions' by −3.2 % and +2.3 %: held by the total alone, a 3D solve whose ions ignore the flow passes (*Grounding*). RUL-P6.19-3 names the current and the flow rate. Decided by the plan |
| **D6 The twin's tolerance** | Three times the error that the 3D mesh's own refinement estimates, rounded. With 0.5 nm on the wall: **1 %** on each current and **2 %** on the flow rate. With 0.25 nm: half of each, **0.5 %** and **1 %** | RUL-P6.19-3: argued before the benchmark's first run from the 3D mesh's refinement, never from the difference to the twin. Wall sizes 1, 0.5 and 0.25 nm give 0.35 % and 0.65 % at 0.5 nm. A wall halved at least halves the error. 1 % stays under half the flow's footprint in an ion's current. Decided by the plan |
| **D7 The mesh on every push** | One test over two meshes at `maxh` 2.5 nm: 0.5 nm on the wall with no marker, 48 s and 0.8 GiB (55 s at the build); 0.25 nm under `slow`, 177 s and 2.6 GiB (213 s at the build), each night on the three platforms and before a release. **Not** the fine mesh on every push, and not the coarse one alone | It trades time on every push against the size the benchmark gates at, as §8.2.66 BP1 did. §7.6 allows the `slow` case: the coarse one gates the same claim. Ruled by the author, RUL-6.18-1 |
| **D8 The file** | `tests/tier2/test_three_d_flow.py`, new. **Not** `tests/tier2/test_three_d_benchmarks.py` | The gate runs one file on one worker; the new tests take 80 s on a push and VER-83 with VER-84 31 s. §7.6 splits a file so that its parts run in parallel. Decided by the plan |

### Grounding

Verified at `c744efc` on NGSolve 6.2.2606, four cores, Intel Xeon at 2.10 GHz, 15 GiB, one thread. Planning's
scripts are uncommitted and changed no `src/`. Every 3D solve below ran with no change to the code.

**D1**

- `tests/tier2/test_three_d_benchmarks.py:_cylinder` builds VER-83's cylinder from
  `occ.Cylinder(occ.Pnt(0, 0, 0), occ.Z, r=..., h=...)`, names each face `end` or `wall` by `face.center[2]`,
  meshes at Netgen's default grading with no wall size and no gate, and curves to order 2.
- `mesh/primitives.py:mesh_cylinder_pore_3d` sets `face.maxh` on `wall`, meshes with `grading=GRADING`, 0.2, and
  `optsteps3d=PORE_3D_OPTIMISATION_STEPS`, 8 (`mesh/sizing.py`), gates by
  `check_tetrahedra(*mesh_tetrahedra(mesh, where=where), where=where)` (`mesh/quality.py`), then curves.
- VER-14's 2D mesh is `CylinderGeometry(2.0, 8.0).generate(maxh_nm=0.2, wall_h_nm=min(0.2, λ_D / 4))`.
- The thin regime, `λ_D` 0.2 nm, the whole circle, D2's solve under UMFPACK; the errors are D3's:

  | Length | `maxh` | Wall | Tetrahedra | Unknowns | Solve s | Peak GiB | Profile | Transverse | Pressure |
  |---|---|---|---|---|---|---|---|---|---|
  | 0.5 | 0.2 | 0.05 | 31,366 | 164,150 | 10.9 | 2.21 | 1.7 × 10⁻⁴ | 5.1 × 10⁻⁵ | 4.1 × 10⁻⁴ |
  | 0.5 | 0.2 | 0.035 | 72,760 | 362,037 | 45.4 | 6.05 | 1.6 × 10⁻⁴ | 4.5 × 10⁻⁵ | 4.0 × 10⁻⁴ |
  | 0.5 | 0.4 | 0.1 | 7,267 | 41,036 | 1.0 | 0.49 | 5.7 × 10⁻⁴ | 2.7 × 10⁻⁴ | 3.8 × 10⁻⁴ |
  | 1.0 | 0.2 | 0.05 | 65,355 | 324,994 | 69.6 | 7.12 | 1.6 × 10⁻⁴ | 7.4 × 10⁻⁵ | not taken |
  | 1.0 | 0.4 | 0.07 | 34,412 | 170,991 | 19.6 | 2.97 | 1.7 × 10⁻⁴ | 1.4 × 10⁻⁴ | 1.6 × 10⁻⁴ |

- The thick regime, `λ_D` 2 nm, at 0.5 nm long, `maxh` and wall 0.2: 3,107 tetrahedra, 18,900 unknowns, 0.35 s,
  0.29 GiB; 4.1 × 10⁻⁵, 4.9 × 10⁻⁶ and 8.2 × 10⁻⁶.
- The first row's mesh has a least SICN of 0.449, the thick one's 0.470, against the gate's 0.3. At 0.4 nm long
  the same sizes fail the gate at 0.237. At Netgen's default grading, 0.3, the first row's profile is
  5.7 × 10⁻⁴.
- As a process the thin case takes 21.6 s: mesh 4.3 s, double layer 1.3 s, assembly 2.8 s, solve 10.9 s. The
  thick one takes 2.0 s.

**D2**

- `tests/tier2/test_electroosmosis.py:_electroosmotic_flow` builds the mesh, the double layer by
  `solve_pb_recorded(..., nonlinear=False)`, the applied potential `-FIELD * ngs.y`, the space
  `ngs.VectorH1(mesh, order=2, dirichlet="wall", dirichletx="axis|end") * ngs.H1(mesh, order=1)`, the operator
  by `kernel.compose` of `COUPLED_TERMS`' `Momentum` and `Velocity continuity` over
  `coupled_slots((), {VELOCITY, PRESSURE}, None, ())`, the load from `kernel.integrand` of a `Body force` term,
  and calls `solve_linear`. It and `_stokes_context` read the module's `AXISYMMETRIC`. VER-14's and VER-15's
  three tests call it; the file takes 1.2 s.
- `physics/backend.py:geometry_of(mesh, PLANAR_3D)` gives `axial=2` and `radial=None`, so
  `physics/operators.py:hoop` returns None and `divergence` is the trace alone. `geometry.coordinates[geometry.axial]`
  is `ngs.y` in 2D and `ngs.z` in 3D.
- `ngs.VectorH1(mesh, order=2, dirichlet="wall", dirichletx="end", dirichlety="end")` fixes the transverse
  components on the ends and leaves the axial one free. The closed form has no pressure and no axial gradient,
  so the natural condition there is exact.
- `numerics/iterative.py:_velocity_index` raises a `ValueError` where the space's first component is not a scalar
  `H1`: `SplitGmres` does not take `VectorH1 × H1`. `numerics/linear.py:solve_linear` defaults to UMFPACK.
- `solve_pb_recorded(mesh, PLANAR_3D, debye_length_nm=..., dirichlet="wall", boundary_values=ngs.CF(ZETA),
  nonlinear=False)` is VER-83's call.

**D3**

- VER-14's test samples `velocity(mesh(r, midplane))[1]` at `np.linspace(0, 2, 41)`, asserts the relative ℓ²
  error under 10⁻³, the radial velocity under 10⁻⁴ of the largest exact speed, and `|p|` under 10⁻³ at `r` 1 nm
  on the two ends and the mid-plane. Its closed form is `_exact_profile`.
- On the curved wall the closed form and the no-slip value are both 0, so the 40 radii
  `np.linspace(0, 2, 41)[:-1]` give VER-14's norm. `velocity(mesh(x, y, z))` located each of the 320 points of
  eight directions, `k π/4`, and `pressure(mesh(x, y, z))` each point at `z` 0, 0.25 and 0.5.
- The transverse velocity does not fall with the wall's size, 5.1 × 10⁻⁵ and 4.5 × 10⁻⁵ at 0.05 and 0.035 nm:
  tetrahedra have no axis condition. VER-14's 10⁻⁴ would leave a factor of two.

**D4 and D5**

- `prototype/flow_3d.py:child_solve` and `child_flat` at `a63c036` are the two solves:
  `mesh_cylinder_pore_3d(CylinderPore(2.0, 6.0, 10.0), maxh_nm=..., wall_h_nm=...)`,
  `create("pnp-ns", concentration_M=1.0)`, `model.solve(mesh, PLANAR_3D, potential_values=mesh.BoundaryCF({"cis":
  0.0, "trans": 0.025 / model.scales.potential_V}), surface_charge=ngs.CF(-0.5), solver=partial(SplitGmres,
  measures=PLANAR_3D))`, `axial_indicator(mesh, lower_nm=..., upper_nm=...)` from `lumen_band(pore)`,
  `qoi.extract(solution, PLANAR_3D, indicator, bias_V=0.025)`; in 2D `mesh_cylinder_pore(pore, maxh_nm=...,
  wall_h_nm=...)`, `solid_permittivities={"membrane": 1.0e-6}`, `AXISYMMETRIC` and the default solver. Run at this
  head they give the trial's numbers to every digit it printed.
- `physics/registry.py` registers `pnp-ns` with `classical: True`. `model.scales.surface_charge_C_m2` is 0.017778,
  so −0.5 is −8.9 mC m⁻². `CoupledModel.solve` gates every iterate by default. `post/qoi.py:extract` raises
  `RouteDisagreementError` beyond `ROUTE_AGREEMENT_TOLERANCE`, 10⁻³; its `currents_A` is keyed `Na+` and `Cl-`.
- The 2D twin, `I` in 10⁻¹⁰ A and `Q` in 10⁻²⁰ m³/s, six Newton iterations each:

  | `maxh` | Wall | Unknowns | Solve s | `I` | `Q` |
  |---|---|---|---|---|---|
  | 0.6 | 0.25 | 14,727 | 1.5 | 4.454619 | 6.062714 |
  | 0.3 | 0.125 | 55,398 | 6.9 | 4.448385 | 6.075758 |
  | 0.15 | 0.0625 | 215,270 | 39.7 | 4.446634 | 6.079086 |
  | 0.3 | 0.0625 | 63,162 | 8.2 | 4.446659 | 6.079866 |

  Richardson on the first three: 4.44595 and 6.08023. The last row, D4's, is 0.016 % and 0.006 % from them; its
  ions carry 1.891023 and 2.555636, and it peaks at 0.52 GiB.
- On D4's 2D mesh `create("pnp", classical=True, ...)`, the same problem without the flow, gives `I` 4.444280 and
  `t₊` 0.4120 against 4.446659 and 0.4253: −0.053 % in the total, −3.17 % in Na⁺'s current and +2.25 % in Cl⁻'s.

**D6 and D7**

- In 3D, six Newton iterations at a least damping of 0.2 and 27 to 42 GMRES iterations a step on every mesh, the
  routes within 3 × 10⁻¹⁵; the differences are from D4's twin:

  | `maxh` | Wall | Tetrahedra | Unknowns | Solve s | Peak GiB | `I` | `Q` | `ΔI` % | `ΔQ` % |
  |---|---|---|---|---|---|---|---|---|---|
  | 2.5 | 1.0 | 2,939 | 30,136 | 12.3 | 0.37 | 4.486099 | 5.751240 | +0.89 | −5.40 |
  | 2.5 | 0.5 | 8,636 | 82,093 | 47.7 | 0.82 | 4.461356 | 6.036646 | +0.33 | −0.71 |
  | 2.5 | 0.4 | 12,276 | 115,306 | 71.7 | 1.16 | 4.457697 | 6.054563 | +0.25 | −0.42 |
  | 2.5 | 0.25 | 27,685 | 255,246 | 176.7 | 2.62 | 4.451757 | 6.071355 | +0.11 | −0.14 |
  | 1.25 | 0.5 | 12,718 | 127,162 | 75.1 | 1.17 | 4.461813 | 6.029961 | +0.34 | −0.82 |
  | 1.25 | 0.3 | 21,677 | 211,394 | 139.3 | 2.02 | 4.454230 | 6.058975 | +0.17 | −0.34 |
  | 1.25 | 0.25 | 31,955 | 301,343 | 207.9 | 3.00 | 4.451726 | 6.071522 | +0.11 | −0.14 |
  | 1.25 | 0.2 | 44,660 | 417,063 | 301.8 | 4.33 | 4.450208 | 6.072916 | +0.08 | −0.11 |

- The wall's size sets the error: halving `maxh` moves `I` by 0.01 % and `Q` by 0.11 % at 0.5 nm, and by under
  0.01 % at 0.25 nm.
- The 3D mesh's own refinement, the rows at `maxh` 2.5 and walls 1, 0.5 and 0.25: `I` falls at an observed order
  of 1.37 to a limit of 4.445673, `Q` rises at 3.04 to 6.076160. Against those limits the mesh at 0.5 nm is
  0.353 % and 0.650 % off, and the mesh at 0.25 nm 0.137 % and 0.079 %. The limits are 0.006 % and 0.067 % from
  the 2D twin's own.
- At 0.5 nm the ions' currents are 1.896769 and 2.564586, +0.30 % and +0.35 % from the twin's; at 0.25 nm,
  1.893090 and 2.558667, +0.11 % and +0.12 %.
- `mesh_cylinder_pore_3d` at `maxh` 1.25 and wall 0.35 fails its gate, a least gamma of 0.259; each row above
  passes it. The 3D mesh takes 1.2 s at wall 0.5 and 4.2 s at 0.25.
- `tests/conftest.py:pytest_collection_modifyitems` leaves a `slow` item out without `--slow`, a parameter's own
  marker included, and bounds it at 7,200 s; `pyproject.toml` bounds a per-push test at 600 s.

**D8**

- The gate and CI run `pytest -n auto --dist loadfile`: a file's tests share one worker. VER-83 takes 11.3 s and
  VER-84's coarse case 19.4 s ([WP6.16](wp6.16-ver-17-on-a-3d-mesh.md)'s *Grounding*). A test module imports a
  sibling by name, as `tests/tier2/test_three_d_benchmarks.py` imports `test_access_conductance`.
- Rows: none. No registry entry, `modularity-layering.yaml` row or public name is added.

### Implementation details

**Item 1, the shared builder.** In `tests/tier2/test_electroosmosis.py`:

- `stokes_flow(mesh, measures, debye_length_nm, velocity_space) -> tuple[GridFunction, GridFunction]` holds
  what `_electroosmotic_flow` does after its mesh: the double layer under `measures`, the applied potential
  `-FIELD * axial` with `geometry = geometry_of(mesh, measures)` and `axial =
  geometry.coordinates[geometry.axial]`, the space `velocity_space * ngs.H1(mesh, order=1)`, the operator, the
  load and `solve_linear`. It returns the velocity and the pressure.
- `_stokes_context(mesh, space, applied, measures)` takes the measure; `load` is `measures.volume(...)`.
- `_electroosmotic_flow` keeps its signature and its return: it builds the 2D mesh and
  `ngs.VectorH1(mesh, order=2, dirichlet="wall", dirichletx="axis|end")` and calls `stokes_flow(mesh,
  AXISYMMETRIC, ...)`. No assertion of the three tests changes.
- `exact_profile` loses its underscore, so that the 3D test imports it with `FIELD`, `ZETA`, `RADIUS_NM` and
  `stokes_flow`.

**Item 2, the tube.** In `tests/tier2/test_three_d_flow.py`:

- `LENGTH_NM = 0.5`, `MAXH_NM = 0.2`. `_tube(debye_length_nm)`: `occ.Cylinder(occ.Pnt(0, 0, 0), occ.Z,
  r=RADIUS_NM, h=LENGTH_NM)`; each face named as `_cylinder` names it, `wall` given
  `maxh = min(MAXH_NM, debye_length_nm / 4)`; `ngs.Mesh(occ.OCCGeometry(body).GenerateMesh(maxh=MAXH_NM,
  grading=GRADING, optsteps3d=PORE_3D_OPTIMISATION_STEPS))`; `check_tetrahedra(*mesh_tetrahedra(mesh,
  where=where), where=where)`; `mesh.Curve(2)`.
- One test over `("debye_length_nm", "regime")`, VER-14's two parameters with the ids `thick` and `thin`. It calls
  `stokes_flow(mesh, PLANAR_3D, debye_length_nm, ngs.VectorH1(mesh, order=2, dirichlet="wall",
  dirichletx="end", dirichlety="end"))`.
- `radii = np.linspace(0.0, RADIUS_NM, 41)[:-1]`; for `k` in 0 to 7, the points `(r cos(kπ/4), r sin(kπ/4),
  LENGTH_NM / 2)`. Per direction: the relative ℓ² error of `velocity(...)[2]` against `exact_profile` is under
  10⁻³. Over all 320 points: `hypot(v[0], v[1])` is under 10⁻³ of `abs(exact).max()`. At `r = RADIUS_NM / 2` on
  the eight directions and `z` in `(0, LENGTH_NM / 2, LENGTH_NM)`: `|p|` is under 10⁻³. Each message names the
  regime and the direction.
- It logs the tetrahedra, the unknowns and the three worst values.

**Item 3, the twin.** In the same file:

- `PORE = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)`,
  `CONCENTRATION_M = 1.0`, `BIAS_V = 0.025`, `SURFACE_CHARGE = -0.5`.
- `_quantities(solution, measures)`: `lumen_band(PORE)`, `axial_indicator`, `qoi.extract(solution, measures,
  indicator, bias_V=BIAS_V)`.
- A module-scoped fixture `twin` solves *Grounding* D4's 2D problem once, on
  `mesh_cylinder_pore(PORE, maxh_nm=0.3, wall_h_nm=0.0625)`, and returns its quantities.
- One test over `("wall_h_nm", "current_tolerance", "flow_tolerance")`:
  `pytest.param(0.5, 1.0e-2, 2.0e-2, id="coarse")` and
  `pytest.param(0.25, 5.0e-3, 1.0e-2, marks=pytest.mark.slow, id="fine")`, each on
  `mesh_cylinder_pore_3d(PORE, maxh_nm=2.5, wall_h_nm=wall_h_nm)`, solved as *Grounding* D4 says.
- It asserts `quantities.agreement is not None`; then `abs(a / b - 1)` under `current_tolerance` for
  `current_A` and for each key of `currents_A`, and under `flow_tolerance` for `eof_m3_s`, `b` the twin's. Each
  message names the quantity, both values and the tolerance.
- It logs the unknowns, the Newton iterations, the four differences and the routes' agreement.
- `[fine]` runs by a `RUN` (`.claude/workflow/helper.md`):
  `uv run pytest tests/tier2/test_three_d_flow.py --slow -q --durations=5 > <git dir>/wp6.18/slow.log 2>&1`.

**Item 5, the records.**

- `specification/07-verification/03-tier-2.md`: VER-86's and VER-87's NOTEs take items 2 and 3's measured
  numbers where they differ from the plan's.
- `knowledge/08-validation-benchmarks/02-tier-2-analytic-benchmarks-minutes.md`: both benchmarks, each
  `[tested: ...]`, with the flow's footprint in the ions' currents; `knowledge/log.d/2026-11-30-wp6.18.md`.
- `specification/history/phase-6.19-the-flow-in-3d-built.holds.yaml`: RUL-P6.19-1's and RUL-P6.19-3's `open:
  WP6.18` become `VER-86; VER-87`. `specification/history/wp6.18-the-flow-in-3d.holds.yaml`: RUL-6.18-1's line
  becomes `VER-87`.
- The Phase 6 plan: the status line, the delivered row, *True of the codebase today*, criterion 17 as met, open
  decision 27, the tube's row of *What the author supplies*. `CHANGELOG.md`, this plan and
  `docs/plans/phase-6/current.md`, which names the prototype's branch for the author to delete after the merge.

### Work items

- [x] 1. `tests/tier2/test_electroosmosis.py`: the builder takes the mesh, the measure and the velocity space
  (D2); done when `tests/tier2/test_electroosmosis.py` passes with no assertion changed. **Executor:** main
- [x] 2. `tests/tier2/test_three_d_flow.py`: the tube, VER-86 (D1, D3, D8); done when
  `tests/tier2/test_three_d_flow.py` passes and this item's Outcome holds both regimes' numbers.
  **Executor:** main
  > **Outcome — the tube reproduces planning's numbers to every printed digit.** `[thick]`: 3,107 tetrahedra,
  > 18,900 unknowns, worst profile error 4.09 × 10⁻⁵, transverse 4.94 × 10⁻⁶, `|p|` 8.16 × 10⁻⁶, 1.1 s.
  > `[thin]`: 31,366 tetrahedra, 164,150 unknowns, 1.72 × 10⁻⁴, 5.12 × 10⁻⁵ and 4.10 × 10⁻⁴, 16.3 s. Each
  > against 10⁻³; the thin pressure keeps 2.4 times its headroom.
- [x] 3. `tests/tier2/test_three_d_flow.py`: the twin, VER-87 (D4 to D7); done when
  `tests/tier2/test_three_d_flow.py` passes in the foreground and, under `--slow`, by a `RUN`, and this item's
  Outcome holds both meshes' numbers. **Executor:** main
  > **Outcome — `[coarse]` reproduces planning's numbers.** 82,093 unknowns, six Newton iterations, the routes
  > within 2.3 × 10⁻¹⁶: the total current +0.331 %, Na⁺'s +0.304 %, Cl⁻'s +0.350 %, the flow rate −0.711 %,
  > against 1 % and 2 %. The call takes 55 s and the twin's fixture 10 s. `[fine]`, by the `RUN`: 255,246
  > unknowns, six Newton iterations, the routes within 2.4 × 10⁻¹⁵: the total current +0.115 %, Na⁺'s +0.109 %,
  > Cl⁻'s +0.119 %, the flow rate −0.140 %, against 0.5 % and 1 %. The call takes 213 s, against planning's
  > 177 s, and the twin's fixture 11 s; the run took no peak memory.
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. The records of *Implementation details*; done when `uv run just docs` passes and the code and review
  say so. **Executor:** main

### Verification

Rows 2 and 3: `tests/tier2/test_three_d_flow.py`. Each builds its own meshes and solves cold; the twin's 2D
solve is the module's fixture. The closed form and `stokes_flow` are imported from `test_electroosmosis`.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier2/test_electroosmosis.py`, its three tests | 2 | VER-14; VER-15 | Unchanged: each assertion as today, through `stokes_flow` | Unchanged |
| `test_ver86_rice_and_whitehead_profile_on_a_3d_tube` | 2 | VER-86; CON-01; PHY-08 | On `[thick]` and `[thin]`: `exact_profile` along each of eight directions; the transverse velocity; the pressure at half the radius | 10⁻³, RUL-P6.19-3; measured 4.1 × 10⁻⁵ and 1.7 × 10⁻⁴. 10⁻³ and 10⁻³ (D3); measured at most 5.1 × 10⁻⁵ and 4.1 × 10⁻⁴ |
| `test_ver87_a_charged_pores_flow_in_3d_matches_its_axisymmetric_twin` | 2 | VER-87; CON-01; NUM-17; NUM-22; NUM-26; NUM-27 | On `[coarse]` and, under `--slow`, `[fine]` (D7): the twin's total current, each ion's current and flow rate; `qoi.extract` raises on NUM-26 and the solve on NUM-17 | 1 % and 2 %; 0.5 % and 1 % (D6). Measured 0.35 % and 0.71 %; 0.12 % and 0.14 % |
| The land's push gate | 1, 2 | Each file's own | Unchanged: no `src/` file changes | Unchanged |

```bash
uv run pytest tests/tier2/test_electroosmosis.py tests/tier2/test_three_d_flow.py -q --durations=5
```

### Out of scope

- The corrections solved in 3D: not built (RUL-P6.19-2); the round that plans N4. The forces in 3D: Phase 11.
- A case file, a screen or a public name in 3D: no package (N4).
- An iterative solve of the Stokes system alone, which a longer tube would need: no package.
- The benchmarks' time on macOS and Windows before the merge: the nightly run and the close.

### Open questions

None.

## Outcome

**Review.** [The report](../../code_reviews/wp6.18.md), head `87de962` on base `0f1278b`: four hunt findings and none
of the reviewer's own. All four fixed in `4d78fcf` (the Phase 6 plan's *The close* subsection restored; VER-87's NOTE
records its 2.8 times headroom and RUL-6.18-1's ruling on it; the tube's angle step follows `DIRECTIONS`;
`test_electroosmosis.py` gains `from __future__ import annotations`), none left, no test dropped.

**Measured cost** against the In brief's estimate (`usage.py --label carry`, no `--since`): 1 session, 8 sub-agents,
1.6 agent hours, 3 touches; claude-fable-5-2 0.14 M out, 14 M cached, claude-opus-5-5 0.11 M out, 18 M cached,
claude-sonnet-5-5 0.01 M out, 0 M cached.
