# WP6.14 — The pore's 3D mesh, its solve measured first

**Status: delivered; the measure missed, and the author ruled NUM-22's iterative solver first (§8.2.64 BN1).** Written 29 November 2026 by Fable 5.2 at high effort, on the code at `0309966`.
Inherits §8.2.62 BL4, CON-01's NOTE, [WP6.13](wp6.13-ver-13-on-a-3d-mesh.md)'s planar 3D measure and measured
solves, §5.2.2's quality gate and the test scope (§8.2.13 N1). Its last commit on `main` takes
`v0.7.0-alpha.14` (§8.4.1).

The [Phase 6 plan](phase-6-library-foundations.md)'s WP6.14 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong; identifiers are pointers into it.

## In brief

**What changes.** The next 3D test is the conductance of an uncharged pore. This package builds the pore's 3D
mesh, with the quality checks every 2D mesh passes, then measures what one step of the solve on it costs in
memory and time, before the test is written. A user notices nothing: no case file can ask for 3D. Planning
found that the mesh your ruling counted, 260,406 unknowns, fails the quality check on two of its 58,445
elements. With more of the mesher's own smoothing it passes, at 212,466 unknowns, and that mesh is measured.

**Cost.** About 1 session carried, 1 to 2 agent hours and 3 times you act, 4 if the measure misses; the last
package took 0.9 agent hours. Every push's checks grow by about 2 seconds. The measure takes up to an hour of
machine time, once.

**What could go wrong.** The measure will probably miss. Its pass marks are fixed here, before any run: at most
4 GB of memory, which the smallest test machine can hold, and 10 seconds a step, which keeps the future test
under a minute. The session predicts 8 to 12 GB and one to four minutes. On a miss, three coarser meshes are
measured too and the table comes to you; the marks stay. The mesher may also leave a poor element on macOS or
Windows, which the checks after the merge would show.

**Your call.** None now: the phase plan left the marks to this plan. At a miss you choose between a coarser
mesh, a nightly test, another solver and no 3D pore test. Do you approve the plan? *Recommendation:* approve.

## Execution brief

Scope: a 3D path in the mesher for the idealised pore's fluid, the quality gates on tetrahedra, a bounded
measure of the direct solve on that mesh against marks registered here, and REV-301's citations.

It discharges BL4's WP6.14, Phase 6's open decision 22 (D5) and the measure of its criterion 14, and sets
REV-301 `fixed`. Item 1 restates VER-10 for a tetrahedral mesh, amends §5.2.2's NOTE on SICN and gamma, adds a
NOTE on the pore's 3D mesh and amends Appendix A's CON-01 row. QR-12 binds the diagnostics; the measure is a
datum for NUM-22 and RSK-17. No `IF-`, no open `OPN-`, no new clause.

No decision is the author's now: BL4 and CON-01's NOTE rule the scope, the phase plan gives the marks and the
marker to this plan, §5.2.2 fixes the floor, and no case file, screen or public name changes. D5 takes the
tightest defensible marks, so each looser choice, a nightly test among them, reaches the author at a miss with
the numbers (D6).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The 3D path** | `CylinderPore.solid()` builds the fluid alone: the lumen `electrolyte` and two half-ball reservoirs `cis` and `trans`, with faces `wall`, `interface`, `membrane`, `cis` and `trans`. `mesh/primitives.py:mesh_cylinder_pore_3d(pore, *, maxh_nm, wall_h_nm, curve_order=2)` meshes it with netgen at `GRADING`, gates it (D2), then curves it. No case reaches it: the adapters' refusal stands and `MeshData` stays two-dimensional | BL4; CON-01's NOTE. The trial counted the fluid alone; a straight-sided lumen loses 0.88 % of its volume. Decided by the plan |
| **D2 The gates on tetrahedra** | The triangle's two measures in three dimensions: SICN `3/(‖J‖_F ‖J⁻¹‖_F)` with the sign of `det J`, `J` against the regular tetrahedron in the backend's vertex order, and gamma `3 r_in/R_circ`. The floor is 0.3 on each, an inverted element is its own failure, and the diagnostic names the element and its centroid in (x, y, z). The mesher takes no argument that skips them | §5.2.2's gate and NOTE; VER-10; QR-12. Both equal Gmsh's to 12 digits. Decided by the plan |
| **D3 The optimisation steps** | `optsteps3d` 8. Netgen's default of 3 gives the trial's mesh of 260,406 unknowns, which fails gamma on two tetrahedra (0.2701). The floor stands, so the registered size has 46,443 tetrahedra and **212,466 unknowns**; BL4's count is the ungated mesh's | No gate is slackened. 6 steps fail at a wall of 0.7 nm; from 7 the floor holds at each wall tried, and 8 is one more. Decided by the plan |
| **D4 The measure** | After item 1, on D1's mesh at VER-17's sizes (`a` 2, `L` 13, `R` 50 nm; `maxh` `R/12`, wall 0.5 nm): one Newton step of `pnp`, classical, 1 M, 25 mV, from the cold state under `PLANAR_3D` and UMFPACK, one BLAS thread, in a child process. It records the child's peak resident memory and the step's time. The child is killed at 12 GiB or 900 s, and a rung counts only if the step lowers the free residual by 10³. The script stays outside the tree | BL4; criterion 14. The mesh comes first because the trial's fails D2; no solve on a pore's 3D mesh precedes the measure. Decided by the plan |
| **D5 The marks** | Registered by this plan's commit, before a solve at any rung: **a peak of at most 4 GiB and a step of at most 10 s**. Met: WP6.16's benchmark runs on every push, unmarked, in VER-83's file. Predicted: a miss, at 8 to 12 GiB and 1 to 4 minutes | Open decision 22. 4 GiB fits macOS's runner of 7 GB, which criterion 1 does not waive; 10 s keeps five steps and the mesh under `slow`'s minute (§7.6). Decided by the plan |
| **D6 A miss** | The script then measures `R/10`, `R/8` and `R/6` in turn and stops at the first rung that meets both marks. The helper hands back `ASK` with the table: criterion 14's three options, and `slow` at a rung that holds the memory mark alone. The marks stand; no rung is adopted without the ruling | Criterion 14; the Phase 6 plan, *What the author supplies*. Decided by the plan |
| **D7 REV-301** | The three refusals and their two test comments cite CON-01 | REV-301's recommendation. Decided by the plan |

### Grounding

Verified at `0309966` on NGSolve 6.2.2606 and Gmsh 4.15.2, four cores, 15 GiB, no swap. The measurements are the
planning session's scripts, uncommitted. **No solve ran at any rung of D4 or D6.**

**D1**

- `geometry/pore.py:CylinderPore` builds four 2D faces (`faces`), names edges by their centres (`name_edges`) and
  glues them (`shape`); `MOUTH` is `"interface"`. `solid()` is new beside them.
- `mesh/primitives.py:mesh_cylinder_pore` meshes `pore.shape(name_mouths=False)` through
  `OCCGeometry(shape, dim=2)` at a literal grading of 0.2, and `_gated` reads the mesh through
  `mesh/adapter.py:from_ngsolve`, which refuses a 3D mesh. The 3D function calls neither.
- Measured, on *Implementation details*' construction: three solids, each named on `solids[0]`. Each face's
  `mass` equals its closed form to 10⁻¹³ relative (`2πaL`, `πa²`, `π(R² − a²)`, `2πR²`) and each flat face's
  `center[2]` is `±half` to 10⁻¹²; the meshed boundaries are the five names and no other.
- `physics/coupled_model.py:CoupledModel.space` takes `DEFAULT_BOUNDARIES`: `cis|trans` essential for the
  potential and the ions, the fluid `ELECTROLYTE_DOMAINS`. Both exist on the 3D mesh; `pnp` reads no `axis`.
- The small pore of the tests is `mesh_cylinder_pore_3d(CylinderPore(2.0, 6.0, 10.0), maxh_nm=2.5,
  wall_h_nm=1.0)`: measured, 2,939 tetrahedra in 0.5 s, SICN 0.5762, gamma 0.5260; with no optimisation step,
  SICN 0.0301 and 210 tetrahedra under the floor.
- At the registered size the straight-sided lumen misses `πa²L` by −8.8 × 10⁻³ and after `Curve(2)` by
  −1.9 × 10⁻⁵; on the small pore, −3.5 × 10⁻² and −3.0 × 10⁻⁴, each area then within 5.0 × 10⁻⁴. `Curve` moves no
  vertex.
- Rows: none. `mesh → geometry` is an edge and both are on `backend:`; no public name is added.

**D2**

- `mesh/quality.py:element_quality` scores a `MeshData`'s triangles; `QualityReport.centroid` returns two
  floats; `check_quality` writes `(r, z)` and blames the `r` weight. Its callers (`mesh/primitives.py:_gated`,
  `mesh/ingest.py`, `mesh/idealised.py`, `mesh/reference.py`, `plot/data.py`) pass 2D data and do not change.
- Measured on six tetrahedra against `gmsh.model.mesh.getElementQualities(..., "minSICN")` and `"gamma"`: D2's
  formulas agree to 12 digits. The mean ratio `3 det^(2/3)/‖J‖_F²` does not: 0.8399 against 0.8165 on the corner
  tetrahedron.
- In two dimensions `‖J⁻¹‖_F = ‖J‖_F/|det J|`, so the triangle's `2 det J/‖J‖_F²` is the same measure.
- The flat family of the tests is the unit equilateral base with its apex at height `t` over the centroid, in
  NGSolve's order: (0, 0, 0), (½, √3/2, 0), (1, 0, 0), (½, √3/6, `t`). Measured: at `t` 0.2, SICN 0.483787 and
  gamma 0.290026; at 0.1, 0.255041 and 0.084904.
- Sign: all 46,443 tetrahedra of the registered mesh have `det[p₀−p₃, p₁−p₃, p₂−p₃] > 0`, the Jacobian of
  NGSolve's map from its reference tetrahedron. `det[p₁−p₀, p₂−p₀, p₃−p₀]` is its negative.
- `tests/tier1/test_mesh_quality.py::test_ver10_gmsh_agrees_on_the_magnitude_of_both_measures` builds each
  element with `addDiscreteEntity` under the fixture `gmsh_module` of `tests/conftest.py`, at 10⁻⁹. Gmsh's
  element type 4 takes a tetrahedron the same way.

**D3**

- Measured, `R` 50, `maxh` `R/12`, wall 0.5, grading 0.2:

  | `optsteps3d` | Tetrahedra | Unknowns, three fields | Min SICN | Min gamma |
  |---|---|---|---|---|
  | 3, the default | 58,445 | 260,406 | 0.4081 | 0.2701, two under the floor |
  | 4 | 53,785 | 241,800 | 0.4702 | 0.3842 |
  | 5 | 50,823 | 229,980 | 0.4829 | 0.2982 |
  | 6 | 48,859 | 222,132 | 0.5079 | 0.4018 |
  | 7 | 47,401 | 216,306 | 0.5071 | 0.4087 |
  | 8 | 46,443 | 212,466 | 0.5067 | 0.4162 |
  | 10 | 45,474 | 208,581 | 0.5079 | 0.4167 |

- At a wall of 0.7 nm, 6 steps leave gamma 0.2715. At 7 and 8 steps the walls of 0.5, 0.7 and 1.0 nm all hold
  the floor, the least minimum 0.3573. At 8 steps the registered mesh takes 6.7 s.
- The mesh follows the construction, not the solid alone: with the reservoirs' boxes at `±R` in place of `±2R`,
  8 steps give 46,491 tetrahedra and gamma 0.3870.
- Each mesh of `src/` passes `optsteps2d` or nothing; `mesh/sizing.py` holds `GRADING` and
  `OPTIMISATION_STEPS`.

**D4**

- `CoupledModel.solve` builds `gates`, whose `FieldSampler.shared(mesh, coordinates=measures.coordinate_names)`
  raises under `planar3d`: measured, a `ValueError`. So the measure cannot call `solve`.
- `CoupledModel.cold_state`, `residual_form(space, PLANAR_3D, state=state)` and
  `numerics/linear.py:solve_step` run on a 3D mesh. On the small pore, 14,691 unknowns, one step takes the free
  residual from 56.9 to 6.3 × 10⁻⁶. `solve_step` is `AssembleLinearization`, `Apply` and
  `UmfpackSolver.solve`, which is `matrix.Inverse(freedofs, inverse="umfpack") * rhs`.
- `create("pnp", classical=True, concentration_M=1.0)` needs no `solid_permittivities`: the mesh has no solid.
  `physics/spaces.py:set_boundary_values(component, values, region)` writes the bias; the potential is
  `state.components[0]`.
- `.github/workflows/ci.yml` and `.claude/hooks/gate.sh` set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and
  `MKL_NUM_THREADS` to 1.
- `.claude/workflow/helper.md`: a command over about 4 minutes is a `RUN`, which writes no tracked file.

**D5**

- GitHub's documentation, read 29 November 2026, for a public repository: `ubuntu-latest` and `windows-latest`
  4 CPU and 16 GB, `macos-latest` 3 CPU and 7 GB. A pull request runs on ubuntu; a push to `main`, the nightly
  run and a release run on the three (§7.6).
- `pyproject.toml`: `slow` is "takes more than a minute". §7.6's NOTE: `nightly` never goes on an analytic
  benchmark, and `slow` only where another test on every push gates the same claim on the same kind of input.
- Measured: VER-17's 2D solve at `R` 50 has 1,041 triangles and 5,618 unknowns and takes 5 Newton iterations.
- The prediction. WP6.13 measured one scalar order-2 solve: 37,371 unknowns at 620 MiB, 76,192 at 1.5 GiB and
  4.7 s, 293,324 killed on 16 GiB. Three fields on 70,822 nodes cost about nine times a scalar factor's memory
  at that node count, about 1.2 GiB, and 27 times its time.
- SuperLU takes 3.4 times UMFPACK's memory in 2D
  (`knowledge/06-numerics-fem/06-linear-solvers.md` §6.1), so it is no rung.
- `--dist loadfile` runs one file's tests in one worker: two 3D solves in VER-83's file never overlap.

**D6**

- Measured at 8 steps, wall 0.5, grading 0.2, each mesh passing D2:

  | `maxh` | Tetrahedra | Unknowns, three fields | Min gamma |
  |---|---|---|---|
  | `R/12` | 46,443 | 212,466 | 0.4162 |
  | `R/10` | 31,797 | 147,927 | 0.4052 |
  | `R/8` | 20,681 | 98,250 | 0.3964 |
  | `R/6` | 18,316 | 85,317 | 0.4514 |

- The reservoirs set the count: at `R/4` 76,176 unknowns remain.

**D7**

- `mesh/adapter.py:_read_meshio` and `from_ngsolve`, and `mesh/quality.py:check_radii`, each cite `CON-04` in
  a message. `tests/tier1/test_mesh_adapter.py` matches "three-dimensional" and no test matches the identifier;
  a comment `# CON-04` stands over the refusal's test there and over the radius test of
  `tests/tier1/test_mesh_quality.py`.

### Implementation details

**Item 1, the mesh and its gates.**

- `geometry/pore.py:CylinderPore.solid()`: the lumen is
  `occ.Cylinder(occ.Pnt(0, 0, -half), occ.Z, r=pore_radius_nm, h=membrane_thickness_nm)`; each reservoir is
  `occ.Sphere(occ.Pnt(0, 0, ±half), R)` times `occ.Box(occ.Pnt(-2R, -2R, low), occ.Pnt(2R, 2R, low + R))`, `low`
  being `half` for `cis` and `−half − R` for `trans`: the trial's construction, on which each count here rests.
  Name each `solids[0]`, `occ.Glue` the three, then name every face: `wall` where `|center[2]| < half − TOL_NM`; at `|center[2]| = half`,
  `MOUTH` where the face's outermost vertex lies within `TOL_NM` of the pore radius (the review replaced the area
  rule, which at `R = √2·a` also matched the membrane annulus), else `membrane`; otherwise `cis` or `trans` by the
  sign of `center[2]`.
- `mesh/sizing.py`: `PORE_3D_OPTIMISATION_STEPS = 8`, its docstring one line.
- `mesh/quality.py`: `tetrahedron_quality(vertices, tetrahedra) -> QualityReport` with
  `J = [p₀−p₃, p₁−p₃, p₂−p₃] W⁻¹`, `W` the same three columns of the unit regular tetrahedron; a degenerate
  element scores 0 on both. `R_circ = √((aA+bB+cC)(aA+bB−cC)(aA−bB+cC)(−aA+bB+cC))/(24V)` over the three pairs of
  opposite edges, `r_in = 3V/ΣA_face`. `check_tetrahedra(vertices, tetrahedra, *, floor, where)` shares
  `check_quality`'s gate body, in its order: inverted, SICN, gamma. Its location reads `centroid (x, y, z)`, and
  its inverted detail names no `r` weight. `mesh_tetrahedra(mesh)` returns the two arrays from
  `mesh.ngmesh.Points()` and `Elements3D()`, and raises a `MeshQualityError` on a mesh with no volume element or
  one of other than four vertices. `QualityReport.centroid` returns a tuple of the mesh's dimension.
- `mesh/primitives.py:mesh_cylinder_pore_3d(pore=_DEFAULT_PORE, *, maxh_nm, wall_h_nm=None, curve_order=2)`:
  `shape = pore.solid()`; each face named `wall` takes `maxh = wall_h_nm` where one is given; `occ.OCCGeometry(shape).GenerateMesh(maxh=maxh_nm, grading=GRADING,
  optsteps3d=PORE_3D_OPTIMISATION_STEPS)`; `check_tetrahedra(*mesh_tetrahedra(mesh), where=...)`; then
  `mesh.Curve(curve_order)`. The module's docstring names the 3D pore.
- REV-301: the three `CON-04` become `CON-01`, with the two test comments; the row is set `fixed` and its
  section closed in item 3.

§5.2.2's NOTE (SICN and gamma), `specification/05-software-design/02-pipeline-stages.md`, gains:

> For a straight-sided tetrahedron they are the same two measures: SICN is `3/(‖J‖_F ‖J⁻¹‖_F)` with the sign of
> `det J`, `J` the Jacobian against the regular tetrahedron in the mesher's vertex order, and gamma is
> `3 r_in / R_circ`. Both equal Gmsh's, and the floor is the triangle's. On a unit equilateral base with the
> apex at height `t` over its centroid, `SICN = 0.3` at `t = 0.118496`, where gamma is 0.116545, and
> `gamma = 0.3` at `t = 0.204269`, where SICN is 0.492667.

A new NOTE after it:

> NOTE (the pore's 3D mesh; CON-01's NOTE; §8.2.62 BL4): the 3D benchmarks' pore is the fluid alone, the lumen
> and two half-ball reservoirs, meshed by netgen at the idealised pore's grading with `optsteps3d` 8, gated on
> its straight-sided tetrahedra and then curved to the solve's order. At VER-17's sizes netgen's default of 3
> steps leaves two of 58,445 tetrahedra at a gamma of 0.2701, and 8 steps give a minimum of 0.4162 on 46,443. A
> straight-sided lumen misses its volume by 0.88 % there.

VER-10's criterion, `specification/07-verification/02-tier-1.md`, gains: "On a tetrahedral mesh the same two
gates fire at the same floor on the tetrahedron's measures (§5.2.2's NOTE), the diagnostic naming the centroid
in (x, y, z), and the pore's 3D mesher has no path around them." Appendix A's CON-01 row gains "VER-10's gates
on a tetrahedral mesh" before WP6.16's clause.

**Item 2, the measure.** One script, `<git dir>/wp6.14/measure.py`, untracked.

- The child, `measure.py child <n>`: `mesh_cylinder_pore_3d(CylinderPore(2.0, 13.0, 50.0), maxh_nm=50.0 / n,
  wall_h_nm=0.5)`; the model of *Grounding* D4; `state = model.cold_state(mesh)`;
  `set_boundary_values(state.components[0], mesh.BoundaryCF({"cis": 0.0, "trans": 0.025 /
  model.scales.potential_V}), mesh.Boundaries("cis|trans"))`; a `BilinearForm` of
  `model.residual_form(space, PLANAR_3D, state=state)`. It times `solve_step`'s three parts apart: the
  assembly (`AssembleLinearization` and `Apply`), `form.mat.Inverse(space.FreeDofs(), inverse="umfpack")`, and
  the update. It prints one JSON line: `n`, tetrahedra, unknowns, free unknowns, `form.mat.nze`, the three
  times, the free residual's norm before and after, and `ru_maxrss` after the assembly and at the end. With
  `small` for `<n>` it takes the tests' small pore; run that in the foreground before the `RUN`.
- The parent, for `n` in 12, 10, 8, 6: starts the child with the three thread variables at 1, reads `VmRSS`
  from `/proc/<pid>/status` every 0.5 s, and kills it past 12 GiB or 900 s. A rung meets the marks when its
  child ended, the residual fell by 10³, `ru_maxrss` is at most 4 × 1024² KiB and the three times sum to at
  most 10 s. It stops at the first rung that does and prints the table.
- Hand back `RUN`: `uv run python <git dir>/wp6.14/measure.py > <git dir>/wp6.14/measure.log 2>&1`, at most an
  hour. The next helper writes the Outcome from the log: each rung's row, the machine, NGSolve's version, "no
  stabilisation, UMFPACK, one thread", and the verdict against D5.
- On a miss that helper hands back `ASK` as `.claude/workflow/author.md` says, the table in the question. It
  recommends the first rung that met both marks; with none, `slow` at the finest rung under 4 GiB; with none of
  those, that the benchmark stops at its mesh. The answer is recorded as `np-plan/rulings.md` says, in item 3.
  A deferred answer is a `REV` row for WP6.16's plan.
- A rung that the gate refuses, or a child that fails otherwise, is a defect of item 1: fix it and run again.

**Item 3, the records.** `knowledge/06-numerics-fem/06-linear-solvers.md`: a section 6.2, UMFPACK on the pore's
3D mesh, with the Outcome's table, marked `[verified]` to this plan; NUM-21's rationale gains a NOTE that cites
it. `knowledge/06-numerics-fem/13-tier-1-test-evidence-the-domain.md`: the tetrahedron's measures with their
`[tested:]` marks, the sign, and *Grounding* D3's table. `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md`:
the bullet on UMFPACK's memory points to 6.2. A line in `knowledge/log.md`.
`specification/history/holds-now.yaml`: BL4's `open:` loses WP6.14. `docs/design/kernel.md`'s count gains
D3's. The Phase 6 plan: the status line, the delivered row, *True of the codebase today*, criterion 14 with the
measure, and a miss's ruling in *What the author supplies*. `docs/project/review-findings.md` and
`review-items.md`: REV-301. `CHANGELOG.md`, this plan and `docs/plans/current.md`.

### Work items

- [x] `51386fe` 1. `src/nanopnp/geometry/pore.py`, `src/nanopnp/mesh/sizing.py`, `src/nanopnp/mesh/quality.py`,
  `src/nanopnp/mesh/primitives.py`, `src/nanopnp/mesh/adapter.py`; `tests/tier1/test_mesh_quality.py`,
  `tests/tier1/test_primitives.py`, `tests/tier1/test_mesh_adapter.py`; §5.2.2's two NOTEs, VER-10's row and
  `specification/a-traceability-matrix.md` (D1, D2, D3, D7); done when `tests/tier1/test_mesh_quality.py`,
  `tests/tier1/test_primitives.py` and `tests/tier1/test_mesh_adapter.py` pass, and the land's push gate.
  **Executor:** main
- [x] `c75e11c` 2. The measure of *Implementation details*, by a `RUN` (D4, D5, D6); done when this item's Outcome holds
  each rung's row and the verdict, and on a miss the `ASK` is handed back: the code and review say so.
  **Executor:** main

  > **Outcome — the registered mesh misses both marks of D5; `R/6` meets both, by 0.02 s.** Four cores, Intel Xeon
  > at 2.10 GHz, 15 GiB, no swap; NGSolve 6.2.2606; no stabilisation, UMFPACK, one thread. One Newton step of
  > `pnp`, classical, 1 M, 25 mV, from the cold state; the step is the assembly, the factor and the update; the
  > peak is the larger of the child's `ru_maxrss` and its sampled `VmRSS`. No child was killed and every gate
  > passed:
  >
  > | `maxh` | Tetrahedra | Unknowns | Non-zeros | Mesh s | Assembly s | Factor s | Update s | Step s | Peak GiB | Free residual | Verdict |
  > |---|---|---|---|---|---|---|---|---|---|---|---|
  > | `R/12` | 46,443 | 212,466 | 16,908,516 | 7.3 | 3.32 | 45.68 | 2.45 | 51.46 | 6.00 | 341 → 2.6 × 10⁻⁷ | misses both |
  > | `R/10` | 31,797 | 147,927 | 11,656,341 | 4.8 | 2.34 | 23.50 | 1.48 | 27.31 | 3.74 | 350 → 2.8 × 10⁻⁷ | misses the time |
  > | `R/8` | 20,681 | 98,250 | 7,648,470 | 2.8 | 1.41 | 9.72 | 0.76 | 11.89 | 1.82 | 346 → 2.6 × 10⁻⁷ | misses the time |
  > | `R/6` | 18,316 | 85,317 | 6,716,619 | 2.5 | 1.25 | 8.07 | 0.66 | 9.98 | 1.71 | 313 → 2.7 × 10⁻⁷ | meets both |
  >
  > The prediction of D5, 8 to 12 GiB and one to four minutes, was high: the registered mesh took 6.00 GiB and
  > 51.5 s. The factor is 83 to 89 % of each step, and the peak comes after the assembly (`ru_maxrss` 402, 323, 265
  > and 255 MiB there). `R/6` meets the time mark by 0.2 % on this machine, and its mesh saves 13 % of `R/8`'s
  > unknowns: the reservoirs set the count (*Grounding* D6). A miss: the `ASK` of D6 went to the author with this
  > table.

  > **Outcome — the author ruled the miss: NUM-22's iterative solver first (§8.2.64 BN1).** Offered `R/6` on every
  > push (the recommendation), `slow` at `R/10`, another solver (NUM-22) and the benchmark stopping at its mesh, the
  > author chose "Another solver first": "First build the iterative solver the specification already requires before
  > any 3D capability (NUM-22). Then measure the planned mesh again." No rung is adopted and D5's marks stand.
  > NUM-22's fallback is WP6.15, measured on the `R/12` mesh as this item measured the direct solve; VER-17 in 3D is
  > WP6.16 and the installed packages WP6.17. The measure is `knowledge/06-numerics-fem/06-linear-solvers.md` §6.2,
  > which NUM-21's NOTE on the direct solve in 3D cites.
- [x] `0179787` 3. The records of *Implementation details*, with the ruling of a miss; done when the code and review say
  so. **Executor:** main

  > **Outcome — the review (PR #234, base `0309966`, head `897cff6`): five findings fixed in `a887660`, two of the
  > hunt's refuted, none left.** [Report](../../code_reviews/CODE_REVIEW_107.md) (`d7f0e9d`). Fixed: a flat face is
  > `interface` only by its outermost vertex within `TOL_NM` of the pore radius (at `R = √2·a` no `membrane` face
  > existed); `mesh_tetrahedra` takes `where`; `_gate` names the actual floor and raises `MeshQualityError` on an
  > empty input; the knowledge page's marks are `[verified]` or cover only the unoptimised small pore. Refuted: no
  > check after `Curve` (§5.2.2's NOTE fixes the order; a probe found no negative `det J`); the test's exact gate name
  > `minimum SICN` stays. **Cost, measured whole (carry):** 1 session, 7 sub-agents, 1.5 agent hours, 4 touches;
  > claude-fable-5-2 0.13 M out, 15 M cached, claude-opus-5-5 0.16 M out, 22 M cached, claude-sonnet-5-5 0.00 M out;
  > the estimate was about 1 session, 1 to 2 agent hours and 4 touches.

### Verification

Rows 1 to 3 are `tests/tier1/test_mesh_quality.py`, on arrays the test writes; rows 4 and 5 are
`tests/tier1/test_primitives.py`, on the small pore of *Grounding* D1. The flat family is *Grounding* D2's.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `test_ver10_sicn_and_gamma_check_values_on_tetrahedra` | 1 | VER-10 | Closed forms. The regular tetrahedron, `t = √(2/3)`: 1 and 1, also scaled by 1,000 and moved. The corner tetrahedron (0, 0, 0), (0, 1, 0), (1, 0, 0), (0, 0, 1): √6/3 and √3 − 1. The family at `t` 0.3, 0.2 and 0.1: `3/√((2+s²)(2+s⁻²))`, `s = t√(3/2)`, and `3r/R`, `r = (√3/4)t/(√3/4 + (3/2)√(t² + 1/12))`, `R = (t² + 1/3)/(2t)`. The regular one with two vertices exchanged: −1 and 1 | 10⁻¹², round-off |
| `test_ver10_gmsh_agrees_on_tetrahedra` | 1 | VER-10; CON-10 | Gmsh's `minSICN` and `gamma` on row 1's tetrahedra, built as the triangles' test builds its own, type 4 | 10⁻⁹, the triangles' |
| `test_qr12_a_bad_tetrahedron_aborts_naming_its_gate_element_and_centroid` | 1 | VER-10; QR-12 | `check_tetrahedra` raises a `MeshQualityError` on each: `t = 0.2`, gate `minimum gamma` with 0.290026, its SICN of 0.483787 passing; `t = 0.1`, gate `minimum SICN` with 0.255041; two vertices exchanged, gate `inverted element`; the regular tetrahedron followed by `t = 0.1`, the location naming element 1 and its centroid's three coordinates | Exact |
| `test_ver10_the_3d_pore_mesh_is_named_and_curved` | 1 | VER-10; CON-01 | `mesh.dim` is 3; the materials are `electrolyte`, `cis`, `trans`, the boundaries `wall`, `interface`, `membrane`, `cis`, `trans`; under `PLANAR_3D.integrate` the lumen's volume is `πa²L` and each boundary's area its closed form (`VOL_or_BND=ngs.BND`) | 5 × 10⁻³ relative, between *Grounding* D1's 5.0 × 10⁻⁴ and 3.5 × 10⁻² |
| `test_ver10_the_3d_mesher_gates_what_it_generates` | 1 | VER-10 | With `nanopnp.mesh.primitives.PORE_3D_OPTIMISATION_STEPS` patched to 0 the call raises a `MeshQualityError` of gate `minimum SICN`. Unpatched, `check_tetrahedra(*mesh_tetrahedra(mesh))` returns minima above 0.3 and no inverted element | The floor |
| The land's push gate | 1, 2 | Each file's own | Unchanged: no 2D mesh or gate moves | Unchanged |

```bash
uv run pytest tests/tier1/test_mesh_quality.py tests/tier1/test_primitives.py \
  tests/tier1/test_mesh_adapter.py -q --durations=5
```

### Out of scope

- The gates' sampler and the indicator current in 3D, VER-17 in 3D with its clause, and the flow's price:
  WP6.16.
- A coarser rung adopted, the benchmark marked `slow`, or NUM-22's iterative solver: the author's ruling at a
  miss, then WP6.16's plan or a package the ruling opens: NUM-22's solver is WP6.15 (§8.2.64 BN1).
- The membrane meshed in 3D, a 3D geometry in a case file, `MeshData` and the readers in 3D, a quality
  measure on curved elements: no package (N4).
- The measure on macOS and Windows: no package.

### Open questions

None.
