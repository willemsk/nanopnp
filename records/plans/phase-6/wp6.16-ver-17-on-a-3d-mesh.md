# WP6.16 — VER-17 on a 3D mesh, and the flow in 3D priced

**Status: delivered; VER-84 holds on both meshes and the flow in 3D is priced (D6). Reviewed; CI pending the merge.** Written 29 November 2026 by Fable 5.2 at high effort, on the code at `0cd601d`.
Inherits §8.2.62 BL4, §8.2.64 BN1, §8.2.66 BP1, §8.2.60 BJ3, CON-01's NOTE,
[WP6.14](wp6.14-the-pores-3d-mesh.md)'s mesh and marks, [WP6.15](wp6.15-the-iterative-solver.md)'s solver and the
test scope (§8.2.13 N1). Its last commit on `main` takes `v0.7.0-alpha.16` (§8.4.1).

The [Phase 6 plan](phase-6-library-foundations.md)'s WP6.16 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong; identifiers are pointers into it.

## In brief

**What changes.** This package runs the second 3D check: the electrical conductance of an uncharged pore, solved
on the full 3D mesh with the iterative solver and compared with the textbook formula. Three parts of the program
written for two dimensions learn the third: the safety checks that sample every step of a solve, the measure of
the current along the pore's axis, and the factor that turns a 2D integral into a 3D quantity. Then a short
trial, on a branch that is never merged, measures what solving the fluid flow in 3D costs; its price comes to
you. A user notices nothing: no case file can ask for 3D. In planning the check landed 0.19 % from the formula
against the 2 % allowed, on the planned mesh and three coarser ones alike.

**Cost.** About 1 session carried, 3 to 4 agent hours and 5 times you act; the last package took 2.1 agent
hours. Every push's checks grow by 20 seconds of one of four workers, and each night's by a minute.

**What could go wrong.** Every push tests the coarse mesh alone, as you ruled: a fault that shows only on the
planned mesh is caught the night after its merge, by an issue the nightly run opens. The trial may find that
the flow needs more memory than the smallest test machine has: a finding, not a failure.

**Your call.** Approve the plan, or name the decision to change. You ruled the mesh: coarse on every push,
planned each night. After the package: whether the flow in 3D is built, on the trial's price.

## Execution brief

Scope: the gates' sampler, the indicator and the restored factor in the mesh's dimension; VER-17's benchmark on
the pore's 3D mesh with its clause; the flow's trial and its price.

It discharges BL4's last package and Phase 6's criteria 14 and 15, and leaves open decision 23 to the author
with the price. It claims **VER-84**, new in §7.3, and amends NUM-27's NOTE on the convention, CON-01's NOTE
and Appendix A's CON-01 row, each in its item's commit. NUM-17 and QR-12 bind the gates, NUM-24 to NUM-27 the
current, NUM-22 the solver. No `IF-`, no open `OPN-`.

D5 is ruled by the author (§8.2.66 BP1). No case file, screen or public name changes.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The gates in 3D** | `FieldSampler` samples a mesh of either dimension: a tetrahedron's four vertices, six edge midpoints and centroid, pulled in as a triangle's are. The measure names the coordinates, `x`, `y`, `z` under `planar3d`; every diagnostic names each one; a sampler whose names do not number the mesh's dimension is refused. So `CoupledModel.solve` runs on a 3D mesh with NUM-17's gates at every iterate. **Not** a 3D solve that skips them | NUM-17; QR-12; the rule *Assert, don't hope*. WP6.14 and WP6.15 left the sampler here. A 2D mesh's points do not move (*Grounding*). Decided by the plan |
| **D2 The indicator's axis** | `axial_indicator` steps along the mesh's last coordinate, the one `geometry_of` calls axial. Its signature stays | NUM-24. On a 3D mesh a step along `y` fails `check_indicator` (*Grounding*). Decided by the plan |
| **D3 The restored factor** | `Measures.azimuthal_factor`: 2π under the axisymmetric measure, 1 under `planar3d`, and a refusal under `planar`, whose integral is per unit depth. The indicator currents, the flow rate and the reaction-flux currents read it; `reaction_flux_currents` takes `measures`, a required keyword since the ship (REV-305; the plan had the axisymmetric one by default), and refuses a mesh of another dimension. `two_pi_included` stays true. The forces are not touched | NUM-27's NOTE: every SI quantity reported is three-dimensional. No test or stage extracts under `planar`. Decided by the plan |
| **D4 The benchmark** | VER-84, Tier 2, in `tests/tier2/test_three_d_benchmarks.py`: the pore's fluid at VER-17's sizes, `pnp`, classical, 1 M, 25 mV, by `CoupledModel.solve` under `PLANAR_3D` and `SplitGmres`, the gates on. `qoi.extract` checks the two routes; the conductance is within **2 %** of VER-17's closed form and positive. One reservoir, `R` 50 nm: VER-17 holds the reservoir's claim in 2D | Criterion 14 fixes the tolerance; a miss is investigated and it stands. Planning's trial: 0.19 %. Decided by the plan |
| **D5 The mesh on every push** | One test over two meshes, each held to D4's 2 %. `R/6`, 85,317 unknowns, carries no marker: 19 s, 0.49 GiB. `R/12`, WP6.14's planned mesh, carries `slow`: 60 s, 1.1 GiB, each night on the three platforms and before a release. **Not** `R/12` on every push, as WP6.14's D5 registered it | WP6.14's D5 expected under a minute; the gates' sampler takes 15 s of the 60. §7.6 allows both: the coarse case gates the same claim on the same kind of input, and passes at ten times the tolerance's headroom. Ruled by the author (§8.2.66 BP1) |
| **D6 The flow's trial** | One script on `prototype/wp6.16-flow-3d`, forked from this package's branch after item 3 and never merged. It solves five fields on the small charged pore in 3D against its 2D twin, measures one step at `R/6` and `R/12` and a solve at `R/6`, and lists what refuses or mishandles the flow in 3D. Each child is killed at 12 GiB or 900 s. It gates nothing. The price, in §8.3's units, is item 5's Outcome; the author rules after the package | BL4; BJ3; criterion 15; open decision 23. Planning's probe converged with D1 to D3 alone (*Grounding*). Decided by the plan |

### Grounding

Verified at `0cd601d` on NGSolve 6.2.2606, four cores, Intel Xeon at 2.10 GHz, 15 GiB, one thread. Planning's
scripts patched D1 to D3 in at run time and are uncommitted. The small pore is WP6.14's:
`mesh_cylinder_pore_3d(CylinderPore(2.0, 6.0, 10.0), maxh_nm=2.5, wall_h_nm=1.0)`, 2,939 tetrahedra.

**D1**

- `numerics/gates.py:FieldSampler._build_points` reshapes to two columns and takes the edges `(0, 1), (1, 2),
  (2, 0)`; `located` calls `mesh(points[:, 0], points[:, 1])`. `minimum`, `maximum`, `maximum_magnitude`,
  `WallDistanceGate.measure` and `PecletDiagnostic.measure` each return `points[index, 0]` and `[index, 1]`:
  on a 3D sampler they would drop `z` without an error.
- `GateViolationError`, `FieldSampler.coordinates` and `shared`, the two measurements' `location` and
  `solve/state.py:check_wall_distance` are annotated for two coordinates. No other module raises the error.
- `numerics/measures.py:Measures.coordinate_names` raises under `planar3d`, and
  `tests/tier1/test_measures.py::test_con01_a_measure_refuses_a_mesh_of_another_dimension` lists that among
  its refusals. Its callers pass the names to a sampler: `CoupledModel.gates`, `physics/pb.py`,
  `post/qoi.py:report_clamp_activations`, `solve/stage.py`, `solve/continuation.py`, `sweep/plan.py`.
- `report_clamp_activations` builds `(point[0], point[1])` for each sample;
  `materials/electrolyte.py:Electrolyte.report_clamp_activations` takes tuples of any length.
- With all pairs of an element's vertices for edges, a 2D mesh's points are bitwise equal to today's, with and
  without materials: 3,209 and 5,089 on VER-17's 2D mesh.
- On the small pore: 7,836 points without materials, `nv + nedge + ne`, and 32,329 with the fluid's, 11 a
  tetrahedron. At `R/12`: 117,265 and 510,873. Every point is located after `Curve(2)`, and `ngs.x`, `ngs.y`,
  `ngs.z` there return it within 2.8 × 10⁻¹⁴. A point outside the mesh raises `NgException` when evaluated.
- With `c = 1000 (z + 12)` at order 2 on the small pore, the fluid's sampler finds its minimum at
  (1.1 × 10⁻⁴, −3.7 × 10⁻⁵, −12.99994).
- At `R/12` the points take 1.5 s, their location 5.2 s and 25 evaluations 8.7 s, of a solve of 52.8 s.

**D2**

- `post/indicator.py:axial_indicator` sets `smoothstep(ngs.y, ...)`. `physics/backend.py:geometry_of` has
  `axial=dimension - 1`. `CylinderPore.solid()` puts `cis` at `z = +half`, as the 2D shape puts it at `y`.
- On the small pore a step along `ngs.y` raises `IndicatorError` in `check_indicator`; along `ngs.z` it
  passes, and `PLANAR_3D.integrate(ngs.grad(psi)[2], mesh, definedon=<the fluid>)` is `πa²` within
  1.3 × 10⁻⁴. Over the lumen alone it misses by 4.7 × 10⁻³: `Set` leaves `psi` short of 1 at the mouth.
- `check_indicator` integrates over the named boundaries with `ngs.Integrate`, in any dimension.

**D3**

- `post/qoi.py` multiplies by `TWO_PI` in `_indicator_integrals`, `indicator_eof` and
  `reaction_flux_currents`; the last takes no measure. `post/forces.py` imports `TWO_PI`.
- Tests call `reaction_flux_currents(solution)` and `(solution, "cis")`, each on an axisymmetric solve
  (`tests/tier1/test_solution_state.py`, `tests/tier2/test_current_routes.py`,
  `tests/tier2/test_stabilised_mode.py`). The planar 2D tests take `boundary_reaction_flux` and no SI
  current. Every stage builds `AXISYMMETRIC`.
- `Measures.require_dimension` raises a `ValueError` that names both dimensions.
- A `pnp-ns` cold state on the small pore with its velocity set to (0, 0, 1), as a `ModelSolution`:
  `indicator_eof` under `PLANAR_3D` with a factor of 1 is `scales.volumetric_flow_m3_s · πa²` within
  1.3 × 10⁻⁴. The fields are `potential`, `c_Na+`, `c_Cl-`, `velocity`, `pressure`.
- Rows: none. `post → numerics` is an edge (`docs/project/modularity-layering.yaml`); no public name is added.

**D4 and D5**

- `CoupledModel.solve` builds `gates` before `damped_newton`, so with D1 it runs under `PLANAR_3D`; it hands
  `solver=SplitGmres` on (WP6.15's D5). `create("pnp", classical=True, concentration_M=1.0)` needs no
  `solid_permittivities`: the mesh has no solid.
- `tests/tier2/test_access_conductance.py` holds `bulk_conductivity_S_m`, `maxwell_hall_conductance_S` and
  the constants; a test module imports a sibling by name, as `tests/tier1/test_project.py` does.
- Planning's trial, VER-17's pore at `R` 50 nm, wall 0.5 nm: 5 Newton iterations at every rung, a least
  damping of 0.2, the two routes within 1.8 × 10⁻¹⁴, `t₊` 0.3963, no clamp. The closed form is
  9.840818 × 10⁻⁹ S.

  | `maxh` | Unknowns | Mesh s | Solve s | Whole test s | Peak GiB | Error |
  |---|---|---|---|---|---|---|
  | `R/12` | 212,466 | 6.3 | 52.8 | 60.4 | 1.14 | 0.194 % |
  | `R/10` | 147,927 | 4.5 | 32.1 | 37.3 | 0.76 | 0.189 % |
  | `R/8` | 98,250 | 2.7 | 23.9 | 27.0 | 0.54 | 0.187 % |
  | `R/6` | 85,317 | 2.1 | 16.8 | 19.4 | 0.49 | 0.194 % |

- VER-17's 2D solve at `R` 50 nm is 0.15 % from the closed form, and the 3D conductance at `R/12` 0.040 %
  from it: the error is the finite reservoir's.
- VER-83 takes 11.3 s in the same file. `pyproject.toml` bounds a per-push test at 600 s. §7.6 moves a test
  to `slow` only where another on every push gates the same claim on the same kind of input.
- `tests/conftest.py:pytest_collection_modifyitems` leaves an item out without `--slow` where
  `item.get_closest_marker("slow")` finds the marker, a parameter's own included, and bounds it at 7,200 s.
  `tests/tier1/test_region.py` marks cases by `pytest.param`. None of *Verification*'s Tier 1 files holds a
  `slow` test.

**D6**

- `.claude/hooks/gate.sh` lets a push through only where `gate.sh run` stamped its tree, and the next run
  replaces the stamp; `just land` runs one (WP6.09's *Grounding* D2, whose protocol item 5 repeats).
- Planning's probe, `pnp-ns`, 1 M, 25 mV, `surface_charge=ngs.CF(-0.5)`,
  `solver=partial(SplitGmres, measures=PLANAR_3D)`, through `CoupledModel.solve` and `qoi.extract`:

  | Small pore | Unknowns | Newton | Solve s | Peak GiB | `I` A | `Q_EOF` m³/s |
  |---|---|---|---|---|---|---|
  | 3D, `maxh` 2.5, wall 1.0 | 30,136 | 6 | 17.9 | 0.37 | 4.4861 × 10⁻¹⁰ | 5.751 × 10⁻²⁰ |
  | 3D, `maxh` 1.25, wall 0.5 | 127,162 | 6 | 71.6 | 1.17 | 4.4618 × 10⁻¹⁰ | 6.030 × 10⁻²⁰ |
  | 2D, `maxh` 0.3, wall 0.125, membrane at 10⁻⁶ | 55,398 | 6 | 6.8 | 0.49 | 4.4484 × 10⁻¹⁰ | 6.076 × 10⁻²⁰ |

  The finer 3D solve is 0.30 % and 0.75 % from the 2D one. With the membrane at 2, the 2D flow rate moves
  by 0.7 %.
- One cold step of five fields, timed in parts: the small pore 0.75 s of assembly, 0.39 s of tables and 1.34 s
  of GMRES, 34 iterations; `CylinderPore(2.0, 13.0, 25.0)` at `maxh_nm=25/8`, `wall_h_nm=0.5`, 192,920
  unknowns: 5.8 s, 3.0 s and 11.2 s, 28 iterations, a peak of 1.42 GiB. Scaled by its tetrahedra, a step at
  `R/12`, about 450,000 unknowns, takes about 50 s and 3 to 4 GiB.
- `post/forces.py` writes `ngs.Id(2)` and `(ngs.x, ngs.y)`; `physics/distance.py` builds a planar 2D measure.
  Neither was tried in 3D.

### Implementation details

**Item 1, the sampler.**

- `numerics/measures.py:Measures.coordinate_names` returns `("r", "z")`, `("x", "y")` or `("x", "y", "z")`,
  typed `tuple[str, ...]`, and raises nothing.
- `numerics/gates.py`: `_where(coordinates, location, digits=6)` joins `"<name> = <value> nm"` with commas
  over a strict `zip`. `GateViolationError` takes tuples of any length and formats through it, its 2D text
  unchanged. `FieldSampler.coordinates` and `shared` are `tuple[str, ...]`. `_build_points` reads
  `dimension = int(self.mesh.dim)`, raises a `ValueError` naming both counts where
  `len(self.coordinates) != dimension`, reshapes to `dimension` columns, takes
  `itertools.combinations(range(corners.shape[1]), 2)` for the edges and tiles the centroids once an edge.
  `located` is `self.mesh(*points.T)`. A new `point(index) -> tuple[float, ...]` serves `minimum`,
  `maximum`, `maximum_magnitude` and the two `measure` methods; the measurements' `location` is
  `tuple[float, ...]`, their `summary` `list(self.location)`. The packing warning, the wall-distance debug
  line and the Péclet warning format through `_where`, each at its present digits.
- `solve/state.py:check_wall_distance`: the annotation. `post/qoi.py:report_clamp_activations`: each point
  whole, `tuple(map(float, point))`.

**Item 2, the indicator and the factor.**

- `post/indicator.py:axial_indicator`: `smoothstep((ngs.x, ngs.y, ngs.z)[int(mesh.dim) - 1], ...)`.
- `Measures.azimuthal_factor -> float`: `2π` where `is_axisymmetric`, `1.0` under `planar3d`, else a
  `ValueError` that says a planar integral is per unit depth and names NUM-27.
- `post/qoi.py`: the three `TWO_PI` become `measures.azimuthal_factor`.
  `reaction_flux_currents(solution, boundary="cis", *, measures=AXISYMMETRIC, load_form=None)` calls
  `measures.require_dimension(solution.space.mesh)` first; `extract` passes its measure. `TWO_PI` stays.
- NUM-27's NOTE on this implementation's convention, `specification/06-numerics.md`, gains:

> Under the planar 3D measure (CON-01's NOTE) the integral is over the volume itself: nothing is restored, and
> the quantity reported is three-dimensional as it stands. A planar 2D integral is per unit depth and has no
> SI current, so the extraction refuses that measure.

**Item 3, the benchmark.** One test over `maxh_nm` (D5), `pytest.param(50.0 / 6.0, id="coarse")` and
`pytest.param(50.0 / 12.0, marks=pytest.mark.slow, id="planned")`, built as
`tests/tier2/test_access_conductance.py:_solve` builds its own:
`mesh_cylinder_pore_3d(pore, maxh_nm=maxh_nm, wall_h_nm=0.5)`, no `solid_permittivities`,
`PLANAR_3D`, `solver=SplitGmres`, `axial_indicator(mesh, lower_nm=..., upper_nm=...)` from `lumen_band`,
`qoi.extract(solution, PLANAR_3D, indicator, bias_V=BIAS_V)`. It logs the unknowns, the Newton iterations,
`G`, `t₊` and the routes' agreement. VER-84's row, after VER-83's in
`specification/07-verification/03-tier-2.md`:

> | **VER-84** | Maxwell–Hall access conductance, on a 3D mesh (CON-01's NOTE) | VER-17's `G = σ[L/(πa²) + 1/(2a)]⁻¹` | The uncharged pore's fluid at VER-17's sizes (`a` = 2 nm, `L` = 13 nm, half-ball reservoirs of 50 nm) on §5.2.2's 3D mesh with 0.5 nm on the wall, asked for at `R/6` on every push and at `R/12` under `slow`: `pnp`, classical, at 1 M and 25 mV under the planar 3D measure, solved by NUM-22's iterative solver with NUM-17's gates at every iterate. On each mesh the conductance from NUM-24's indicator current, NUM-26's check passing, is positive and within **2 %** of the closed form | `tests/tier2/test_three_d_benchmarks.py` |

A NOTE after VER-83's:

> NOTE (VER-84; §8.2.62 BL4; §8.2.64 BN1; §8.2.66 BP1): the tolerance is VER-17's. Each silent failure the
> benchmark is for lies far outside it: a `2π` restored on an integral that is three-dimensional already is a
> factor of 6.3, an indicator along another coordinate fails its own check, and a route referenced to the
> other electrode changes the sign. Measured, the conductance is 0.19 % from the closed form on four meshes
> from `R/6` to `R/12` and 0.04 % from VER-17's 2D solve at the same reservoir: the error is the finite
> reservoir's, whose claim VER-17 holds in 2D. `R/12` is the mesh NUM-22's marks were met on; at 60 s it runs
> each night and before a release, and `R/6`, at 19 s and ten times the tolerance's headroom, on every push
> (§7.6).

CON-01's NOTE: "the pore's takes its clause in §7.3 with its package" becomes "the pore's is VER-84".
Appendix A's CON-01 row: "WP6.16's of VER-17, whose plan claims its clause" becomes "VER-84 (VER-17's pore on
a tetrahedral mesh, within 2 %)".

**Item 5, the trial.** `<package>` is this package's branch; `<git dir>` is `git rev-parse --git-dir`.

- After item 3: `git checkout -b prototype/wp6.16-flow-3d <package>`. `prototype/flow_3d.py`,
  committed as `chore: prototype, the flow in 3D`, under the commit hook; then `git checkout <package>`.
  The trial edits `src/` only where a refusal stops it, and the Outcome names each edit.
- The script's parent runs each child with the three thread variables at 1, samples `VmRSS` every 0.5 s and
  kills past 12 GiB or 900 s; a child prints one JSON line. The children, each `pnp-ns` at 1 M, 25 mV,
  `surface_charge=ngs.CF(-0.5)`, in 3D under `PLANAR_3D` and `partial(SplitGmres, measures=PLANAR_3D)`:
  1. `solve`, on the small pore at `maxh` 2.5 and wall 1.0, and at 1.25 and 0.5: `CoupledModel.solve`,
     `axial_indicator`, `qoi.extract`. It prints the unknowns, the Newton and GMRES iterations, the seconds,
     the peak, `I`, `Q_EOF` and the routes' agreement.
  2. `flat`: the small pore by `mesh_cylinder_pore` at `maxh` 0.3 and wall 0.125,
     `solid_permittivities={"membrane": 1.0e-6}`, `AXISYMMETRIC`, UMFPACK: `I` and `Q_EOF`.
  3. `step 6` and `step 12`, on VER-17's pore: one cold step as WP6.15's measure took its own, with the
     surface charge: the assembly, `SplitGmres(space, measures=PLANAR_3D)` and its `solve`, timed apart, the
     iterations, the peaks.
  4. `solve 6`: child 1 on VER-17's pore at `R/6`.
  5. `list`: on the small pore, one call each, caught and printed: a step with `stabilisation="reference"`;
     `create("epnp-ns")` with `physics/distance.py:wall_distance(mesh, "wall", order=2)`;
     `pressure_constraint=True`.
- Run child 1's first mesh in the foreground. Then hand back `RUN`:
  `git checkout prototype/wp6.16-flow-3d && uv run python prototype/flow_3d.py > <git dir>/wp6.16/flow.log
  2>&1; .claude/hooks/gate.sh run > <git dir>/wp6.16/gate.log 2>&1; echo "exit $?" >> <git
  dir>/wp6.16/gate.log; git checkout <package>`.
- The next helper's first command is `git push -u origin prototype/wp6.16-flow-3d`, once, before any commit.
  Refused for want of a stamp: the gate on the prototype again, as a `RUN`. Refused by `origin`:
  `git bundle create <git dir>/wp6.16-prototype.bundle origin/<package>..prototype/wp6.16-flow-3d`, and the
  hand-back asks the author to push it (WP6.09's item 6 has the commands). The pull request merges only
  once `git ls-remote origin refs/heads/prototype/wp6.16-flow-3d` prints the Outcome's sha.
- The Outcome: each child's row, the machine, the prototype's sha, the list, and the price: what a Tier 2
  benchmark of the flow in 3D takes, with its mesh, its oracle and its seconds on a push, and what each
  entry of the list takes, in §8.3's units.

**Item 6, the records.** `knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md`: the
factor by measure and the indicator's axis, each `[tested: ...]`;
`knowledge/08-validation-benchmarks/02-tier-2-analytic-benchmarks-minutes.md`: VER-84 with item 3's numbers;
`knowledge/06-numerics-fem/06-linear-solvers.md` §6.3: the five-field step in 3D, `[verified]` to this plan;
`knowledge/log.md`. CON-01's NOTE: the flow's cost as measured. `specification/history/holds-now.yaml`:
BL4's `open:` keeps the author's ruling alone, and BP1's becomes VER-84. The Phase 6 plan: the status line,
the delivered row, *True of the codebase today*, criteria 14 and 15, open decision 23 with the price.
`CHANGELOG.md`, this plan and `docs/plans/current.md`.

### Work items

- [x] `cf81bc2` 1. `src/nanopnp/numerics/gates.py`, `src/nanopnp/numerics/measures.py`, `src/nanopnp/solve/state.py`,
  `src/nanopnp/post/qoi.py`; `tests/tier1/test_gates.py`, `tests/tier1/test_measures.py` (D1); done when
  `tests/tier1/test_gates.py`, `tests/tier1/test_measures.py`, `tests/tier1/test_wall_distance.py` and
  `tests/tier1/test_qoi.py` pass, and the land's push gate. **Executor:** main
- [x] `cbfd44b` 2. `src/nanopnp/post/indicator.py`, `src/nanopnp/numerics/measures.py`, `src/nanopnp/post/qoi.py`;
  `tests/tier1/test_indicator.py`, `tests/tier1/test_measures.py`, `tests/tier1/test_qoi.py`; NUM-27's NOTE
  (D2, D3); done when those three files and `tests/tier1/test_solution_state.py` pass, and the land's push
  gate. **Executor:** main
- [x] `064f52b` 3. `tests/tier2/test_three_d_benchmarks.py`; VER-84's row and NOTE, CON-01's NOTE and
  `specification/a-traceability-matrix.md` (D4, D5); done when `tests/tier2/test_three_d_benchmarks.py`
  passes under `--slow`, about 95 s in the foreground, and this item's Outcome holds both meshes' numbers.
  **Executor:** main

  > **Outcome — VER-84 passes on both meshes.** `uv run pytest tests/tier2/test_three_d_benchmarks.py --slow`,
  > 3 passed in 89 s on *Grounding*'s machine, one thread. Against the closed form 9.840818 × 10⁻⁹ S:
  >
  > | Mesh | Unknowns | Newton | `G` S | Error | `t₊` | Routes | Test s |
  > |---|---|---|---|---|---|---|---|
  > | `coarse`, `R/6` | 85,317 | 5 | 9.821775 × 10⁻⁹ | 0.194 % | 0.3963 | 6.3 × 10⁻¹⁵ | 19.0 |
  > | `planned`, `R/12` | 212,466 | 5 | 9.821721 × 10⁻⁹ | 0.194 % | 0.3963 | 9.5 × 10⁻¹⁵ | 60.6 |
  >
  > Without `--slow` the `planned` case is deselected (2 of 3 collected). The conductivity is the model's own,
  > `model.electrolyte`'s, as VER-17's file computes it.
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] `c144380` 5. The trial of *Implementation details*, by a `RUN`, and its branch on `origin` (D6); done when this
  item's Outcome holds each child's row, the list, the price and the prototype's sha, and `git ls-remote`
  prints that sha: the code and review say so. **Executor:** main, the push by the author where the session's
  is refused

  > **Outcome — the flow runs in 3D with no edit to `src/`; a benchmark of it costs 71 s and 1.2 GiB a push.**
  > The prototype is `a63c036` on `origin/prototype/wp6.16-flow-3d`, `prototype/flow_3d.py` alone, pushed by
  > the session after `gate.sh run` passed on its tree (412 s). Nothing refused, so the trial edited no `src/`.
  > The log is `<git dir>/wp6.16/flow.log`: an Intel Xeon at 2.30 GHz, 4 cores, 15.7 GiB, Python 3.14.6,
  > NGSolve 6.2.2606, one thread a child, none killed. Each `pnp-ns` at 1 M, 25 mV, a surface charge of −0.5,
  > `SplitGmres` under `PLANAR_3D` in 3D; every solve took 6 Newton iterations at a least damping of 0.2.
  >
  > | Child | Mesh | Unknowns | GMRES a step | Solve s | Peak GiB | `I` A | `Q_EOF` m³/s | `t₊` | Routes |
  > |---|---|---|---|---|---|---|---|---|---|
  > | `solve`, small pore | `maxh` 2.5, wall 1.0, 2,939 tetrahedra | 30,136 | 34 to 41 | 13.7 | 0.37 | 4.4861 × 10⁻¹⁰ | 5.751 × 10⁻²⁰ | 0.4245 | 9.2 × 10⁻¹⁶ |
  > | `solve`, small pore | `maxh` 1.25, wall 0.5, 12,718 tetrahedra | 127,162 | 28 to 40 | 67.4 | 1.17 | 4.4618 × 10⁻¹⁰ | 6.030 × 10⁻²⁰ | 0.4251 | 1.0 × 10⁻¹⁵ |
  > | `flat`, its 2D twin | `maxh` 0.3, wall 0.125, 6,010 triangles, UMFPACK | 55,398 | — | 6.6 | 0.49 | 4.4484 × 10⁻¹⁰ | 6.076 × 10⁻²⁰ | 0.4253 | 2.9 × 10⁻¹¹ |
  > | `solve 6`, VER-17's pore | `R/6`, wall 0.5, 18,316 tetrahedra | 174,759 | 27 to 48 | 117.2 | 1.64 | 2.4412 × 10⁻¹⁰ | 3.880 × 10⁻²⁰ | 0.4299 | 6.1 × 10⁻¹⁵ |
  >
  > Against the 2D twin, the coarse 3D solve is 0.85 % off in `I` and −5.3 % in `Q_EOF`, the finer 0.30 % and
  > −0.75 %: the flow rate needs the wall at 0.5 nm. One cold step of five fields on VER-17's pore, timed apart:
  >
  > | Step | Unknowns (free) | Nonzeros | Assembly s | Tables s | GMRES s, iterations | Step s | Peak GiB, at assembly |
  > |---|---|---|---|---|---|---|---|
  > | `R/6`, 18,316 tetrahedra | 174,759 (151,809) | 29.5 M | 5.5 | 2.8 | 10.9, 27 | 19.2 | 1.29, 0.51 |
  > | `R/12`, 46,443 tetrahedra | 435,028 (383,866) | 74.3 M | 15.1 | 8.3 | 30.8, 29 | 54.2 | 3.12, 1.05 |
  >
  > Each step takes the free residual from about 3 × 10² to 0.6. *Grounding* scaled `R/12` to about 50 s and
  > 3 to 4 GiB.
  >
  > The list, on the small pore at `maxh` 2.5 and wall 1.0, each entry run and none refused:
  >
  > - a cold step without stabilisation, the reference for the next: assembly 0.74 s, GMRES 1.24 s and 34
  >   iterations, the free residual from 57.0 to 0.45;
  > - the same step with `stabilisation="reference"`: assembly 5.4 s, seven times the unstabilised, GMRES 32
  >   iterations, 57.0 to 0.72;
  > - `wall_distance(mesh, "wall", order=2)`: runs, and converges with the wall's mesh size. Against 2, 1, 0.5
  >   and 1 nm at (0, 0), (1, 0), (1.5, 0) and (0, 1) on the mid-plane, it gives 4.86, 1.57, −0.20 and 2.28
  >   at wall 1.0; 2.74, 1.03, 0.47 and 1.05 at wall 0.5; 1.60, 0.94, 0.47 and 0.93 at wall 0.25; and the 2D
  >   twin at wall 0.125 gives 1.86, 1.00 and 0.50. That is a limit of the wall's resolution, the diffusion
  >   length being 0.2 nm, not a fault of the dimension;
  > - `create("epnp-ns")` with that distance at wall 1.0: 6 Newton iterations, solve 176 s, 13 times `pnp-ns`'s on
  >   the same mesh, the corrections' assembly; `I` 2.465 × 10⁻¹⁰, `Q_EOF` 3.551 × 10⁻²⁰, on the wrong
  >   distance above;
  > - `pressure_constraint=True`: 30,137 unknowns, 6 Newton iterations, solve 14.6 s, `I` 4.4941 × 10⁻¹⁰,
  >   `Q_EOF` 5.747 × 10⁻²⁰, both within 0.1 % of the unconstrained solve.
  >
  > The list's peak is the child's high-water mark across its entries, 0.58 GiB.
  >
  > **The price**, for open decision 23, in §8.3's units:
  >
  > - **A Tier 2 benchmark of the flow in 3D.** The trial found no analytic oracle for a charged pore's
  >   flow. The bench it measured is the small pore at `maxh` 1.25 and wall 0.5, held to its 2D twin, the
  >   trial's `flat`: 71 s and 1.2 GiB in 3D plus 8 s in 2D, on every push, on one of four workers. That is
  >   four times VER-84's coarse case, and within the 600 s bound. The 3D solve is 0.30 % from the twin in `I`
  >   and 0.75 % in `Q_EOF`. An analytic oracle in 3D would be VER-14's Rice and Whitehead profile on VER-83's
  >   3D cylinder, and the trial did not measure it. VER-17's pore at `R/6`, at 121 s and 1.6 GiB, has no
  >   oracle for the flow. It is one package, carried: 1 session, 2 to 4 agent hours and 3 to 5 touches, the
  >   rate of the carried packages (§8.3) and of this one.
  > - **The list.** `stabilisation="reference"` and `pressure_constraint=True` run as they are and add nothing.
  >   `epnp-ns` runs, but a kept test of it needs the wall at 0.25 nm or finer for its distance, and its solve
  >   takes 13 times `pnp-ns`'s on one mesh. That is a second package, 1 session, 2 to 4 agent hours and 3 to 5
  >   touches, its machine time not measured on the finer wall. The forces (`post/forces.py`, `ngs.Id(2)`) were
  >   not in the list; they are Phase 11's.
- [x] `e7f5c96` 6. The records of *Implementation details*; done when `uv run just docs` passes and the code and review
  say so. **Executor:** main

  > **Outcome — the records name the trial.** The factor and the axis are in the quantities-of-interest concept,
  > VER-84 in the Tier 2 concept, and the five-field step in 3D in §6.3 of the linear solvers'. CON-01's NOTE states
  > the flow's cost. BL4 stays open for the author's ruling alone, and BP1 holds by VER-84. No `src/` changes.

### Verification

The small pore is *Grounding*'s. Rows 1 and 2: `tests/tier1/test_gates.py`. Rows 3 and 4:
`tests/tier1/test_measures.py`. Row 5: `tests/tier1/test_indicator.py`. Row 6: `tests/tier1/test_qoi.py`.
Row 7: `tests/tier2/test_three_d_benchmarks.py`, its closed form imported from `test_access_conductance`.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `test_ver08_the_sampler_covers_a_tetrahedral_meshs_p2_nodal_set` | 1 | VER-08; NUM-17; CON-01 | On the small pore: three columns; `nv + nedge + ne` points without materials, 11 a tetrahedron with the fluid's; `ngs.x`, `ngs.y`, `ngs.z` at `located` return the points | Exact counts; 10⁻¹², measured 5 × 10⁻¹⁵ |
| `test_qr12_a_gate_on_a_3d_mesh_names_three_coordinates` | 1 | VER-08; QR-12 | `c = 1000 (z + 12)` at order 2: `PositivityGate` raises, its location of three entries, the third −13, its message holding `x =`, `y =` and `z =`. A sampler given two names on that mesh raises a `ValueError` at `points`, an argument's refusal dropped at review (§8.2.13 N1; [code review 112](../../code_reviews/CODE_REVIEW_112.md)) | 10⁻² nm on the third; else exact |
| `test_con01_a_measure_refuses_a_mesh_of_another_dimension` | 1 | CON-01 | As today, less the refusal of `PLANAR_3D.coordinate_names`, which is `("x", "y", "z")` | Exact |
| `test_num27_the_restored_factor_is_the_measures` | 1 | NUM-27 | `2π`, 1 and a `ValueError` under `AXISYMMETRIC`, `PLANAR_3D` and `PLANAR` | Exact |
| `test_num24_the_indicator_steps_along_a_3d_meshs_axis` | 1 | NUM-24; CON-01 | `axial_indicator` on the small pore over `lumen_band` passes its check; `PLANAR_3D.integrate(ngs.grad(psi)[2], ...)` over the fluid is `πa²` | 5 × 10⁻³, WP6.14's for this mesh; measured 1.3 × 10⁻⁴ |
| `test_num27_a_3d_flow_rate_and_current_carry_no_two_pi` | 1 | NUM-27; CON-01 | *Grounding* D3's `ModelSolution`: `indicator_eof` under `PLANAR_3D` is `scales.volumetric_flow_m3_s · πa²`; `reaction_flux_currents(solution)`, its measure the default, raises a `ValueError` naming the 3D mesh | 5 × 10⁻³; exact |
| `test_ver84_access_conductance_on_a_3d_mesh_matches_maxwell_hall` | 2 | VER-84; CON-01; NUM-22; NUM-17 | On `[coarse]` and, under `--slow`, `[planned]` (D5): `maxwell_hall_conductance_S` at the model's own conductivity; `G > 0`; `qoi.extract` raises on NUM-26 | 2 %, criterion 14; measured 0.19 % on each |
| The land's push gate | 1, 2 | Each file's own | Unchanged: a 2D mesh's sample points are bitwise equal | Unchanged |

Row 7 holds `indicator_currents`' factor through both routes. The trial gates nothing (D6).

```bash
uv run pytest tests/tier1/test_gates.py tests/tier1/test_measures.py tests/tier1/test_indicator.py \
  tests/tier1/test_qoi.py tests/tier1/test_solution_state.py tests/tier1/test_wall_distance.py \
  tests/tier2/test_three_d_benchmarks.py --slow -q --durations=5
```

### Out of scope

- The flow, the forces and the corrections solved in 3D by a kept test: the package the author's ruling on the
  price opens (open decision 23).
- A bound on the solver's iteration count: REV-304, the author's to pull in.
- VER-17's reservoir doubling in 3D, a case file or screen in 3D, `MeshData` and the readers in 3D, the
  benchmark's time on macOS and Windows before the merge: no package (N4).

### Open questions

None.

## Outcome

**Review.** [CODE_REVIEW_112](../../code_reviews/CODE_REVIEW_112.md), head `69a0fa8` on base `0cd601d`: seven hunt
findings and none of the reviewer's own. Two fixed in `24e0ef2` (the restored `2π` defined once, as
`numerics.measures.TWO_PI`; the 3D indicator's y-step now tested), one test dropped outside the test scope in `18bf2ad`,
two refuted, two left: REV-305 (`reaction_flux_currents` defaults to the axisymmetric measure) and REV-306 (the forces
multiply by `2π` under any measure).

**Measured cost** against the In brief's estimate of 1 session, 3 to 4 agent hours and 5 touches: the carry to the
review, 1 session, 9 sub-agents, 2.2 agent hours, 4 touches; claude-fable-5-2 0.16 M out, 19 M cached,
claude-opus-5-5 0.17 M out, 29 M cached, claude-sonnet-5-5 0.00 M out, 0 M cached. The line includes the plan's and
implement's work.

**The pulled-in findings.** REV-304 to REV-306 were fixed by `np-builder` in `2c769ff`, `4fcca9a` and `af07ce0`, and
their diff reviewed alone at medium effort ([CODE_REVIEW_113](../../code_reviews/CODE_REVIEW_113.md), base `b93fd3f`,
head `af07ce0`): two findings, both fixed in `4a57650` (`reaction_force` took no measure and put `2π` on any; this
plan's D3 contradicted itself), none left.

**Measured cost, whole package** (`usage.py --label carry`, no `--since`): 1 session, 18 sub-agents, 3.4 agent hours,
6 touches; claude-fable-5-2 0.16 M out, 19 M cached, claude-opus-5-5 0.23 M out, 42 M cached, claude-sonnet-5-5
0.02 M out, 2 M cached.
