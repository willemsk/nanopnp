# WP6.13 — VER-13 on a 3D mesh

**Status: delivered, 28 November 2026.** `Measures` has a third symmetry, `planar3d` (`PLANAR_3D`), with a
dimension per symmetry; `Measures.integrate` and `geometry_of` refuse a mesh of another dimension, and
`coordinate_names` refuses `planar3d` (D1, D2, D4; CON-01's NOTE amended). `Measures.volume(rule_order=)` states its
rule on tetrahedra (D3). VER-83, new in §7.3 on every push: VER-13's cylinder, 1 nm long, on three tetrahedral meshes
under `PLANAR_3D`, at orders 2.86 and 3.04 against `h` and a floor of 2.5 fixed before the run; 9.3 s and 1.52 GiB
(D5, D6; item 2's Outcome). Appendix A's CON-01 row holds VER-83 and the two Tier 1 tests; 67 of 87 covered. One
grounding fact corrected: a Tier 1 test integrated a 1D mesh under `PLANAR` (*Grounding* D2). Live: no case reaches
3D; the gates' sampler in 3D and the pore's 3D mesh are WP6.14's and WP6.15's.

Written 28 November 2026 by Fable 5.2 at high effort, on the code at `52d69fc`.
Inherits §8.2.62 BL4 and BL6, CON-01's NOTE, [the kernel's design](../../../docs/design/kernel.md) with its 3D trial,
[WP6.12](wp6.12-a-model-as-a-list-of-terms.md)'s composed single-field models and the test scope (§8.2.13 N1). Its
last commit on `main` takes `v0.7.0-alpha.13` (§8.4.1).

The [Phase 6 plan](phase-6-library-foundations.md)'s WP6.13 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong, and identifiers are pointers into it.

## In brief

**What changes.** The program solves a pore as a body of revolution, in two dimensions. Its specification promises
that the design does not rule out a full 3D solve, and no test could fail that promise. This package adds the
first. A textbook case, the potential inside a charged cylinder, is solved on three 3D meshes of
tetrahedra, each half as coarse as the last, and compared with its exact formula. For that, the code that
integrates over a mesh learns a third geometry, and each geometry now refuses a mesh of the wrong dimension,
which today it integrates wrongly and silently. A user notices nothing: no case file can ask for 3D, and no
stored number moves.

**Cost.** About 1 session carried, 1 to 2 agent hours and 3 times you act; the last three packages took 1.9 to
4.0 agent hours each. Every push's checks grow by about 10 seconds, and one test needs 1.5 GB of memory.

**What could go wrong.** The 3D solve might converge more slowly than theory says. The pass mark, an error that
falls more than 5.6 times at each halving, is fixed here before the test has ever run, so it cannot be fitted to
the result; a miss comes to you, and the mark stays. The cylinder is 1 nm long, not the 2D test's 4 nm, whose
finest 3D mesh ran out of memory; the formula does not depend on the length.

**Your call.** No decision is open: your ruling on the 3D benchmarks settles the scope, and the phase plan left
the pass mark to this plan. Do you approve it? *Recommendation:* approve.

## Execution brief

Scope: a planar 3D symmetry in `Measures`, a stated rule on tetrahedra, each measure refusing a mesh of another
dimension, and VER-13's closed form on three tetrahedral meshes.

It discharges CON-01's cylinder (BL4) and meets Phase 6's criterion 13; its open decision 21 is D5 and D6. It
claims **VER-83**, new in §7.3, and amends CON-01's NOTE and Appendix A's CON-01 row and coverage count, each in
the item that builds it. QR-13's layer is exercised under a second measure (§5.4.1's NOTE). No `IF-`, no open
`OPN-`.

No decision is the author's: BL4 and CON-01's NOTE rule the scope, the phase plan gives the floor and the sizes
to this plan, §7.6's NOTE keeps an analytic benchmark on every push, and no case file, screen or public name
changes. Three items, no checkpoint: they fit one helper.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The 3D measure** | A third symmetry, `planar3d`, with the constant `PLANAR_3D`: unit weight, no radial direction. A symmetry states its mesh's dimension, `Measures.dimension`: 2, 2 and 3 | BL4 and CON-01's NOTE name a planar 3D measure. The dimension follows from the symmetry, so no invalid pair can be written. Decided by the plan |
| **D2 The refusal** | `Measures.require_dimension(mesh)` raises a `ValueError` naming the symmetry and both dimensions. `Measures.integrate` and `physics/backend.py:geometry_of` call it first: each point where a measure takes a mesh. Every measure refuses a mesh of another dimension, the axisymmetric one a 3D mesh among them | CON-01's NOTE's SHALL; the general rule costs nothing more and closes the reverse mistake. Decided by the plan |
| **D3 The rule on tetrahedra** | `Measures.volume(rule_order=)` gives the stated rule to `TET` beside `SEGM`, `TRIG` and `QUAD`, so no element of a mesh the project builds falls back to NGSolve's estimate. No 2D vector moves | BL4's "rules for tetrahedra". A prism, pyramid or hexahedron has no mesher path and no test, so no rule (*Out of scope*). Decided by the plan |
| **D4 What a 3D mesh reaches** | One linear solve of a single-field list, and the measure's three integrals. `coordinate_names` raises under `planar3d`, so the gates' sampler, written for triangles, is refused wherever `src/` builds one. No case reaches 3D: the adapters' refusal stands and no key names the symmetry | CON-01's NOTE ("those benchmarks alone"); N4. The sampler in 3D is WP6.15's, whose Newton solve needs it. Decided by the plan |
| **D5 The benchmark** | VER-83, Tier 2, on every push, in `tests/tier2/test_three_d_benchmarks.py`. VER-13's cylinder (radius 2 nm, `λ_D` 0.5 nm, `ζ̃` 1), 1 nm long, meshed by `netgen.occ` in the test at 0.4, 0.2 and 0.1 nm and curved to order 2; `PB_LINEAR` at order 2 under `PLANAR_3D` | Open decision 21; §7.6's NOTE. The closed form is independent of `z`, and the 4 nm cylinder's finest mesh was killed for memory (*Grounding*). Decided by the plan |
| **D6 The norm, the order, the floor** | The relative `L²` error over the cylinder, by `PLANAR_3D.integrate`. The order between consecutive meshes is taken against `h = (V/N)^(1/3)`. Both orders exceed **2.5**, a floor argued here before any run of the benchmark (VER-83's NOTE, in *Implementation details*). A miss is investigated; the floor, the sizes and the cylinder stand, and a miss no defect explains stops the package for the author | Criterion 13; open decision 21. Decided by the plan |

### Grounding

Verified at `52d69fc` on NGSolve 6.2.2606. The measurements are the planning session's scripts, uncommitted. **No
error of the 3D solve was evaluated**: the scripts meshed, counted, timed a solve and integrated the closed form.

**D1**

- `numerics/measures.py:Symmetry` is `Literal["axisymmetric", "planar"]`. `Measures` reads its
  symmetry through `is_axisymmetric` alone (`radial_weight`, `_form_bonus`, `coordinate_names`), as `geometry_of`
  and `validation/mms.py` do, so `planar3d` takes the planar branch of each.
- `symmetry=` is written by `physics/distance.py`, twice, and by the constants `AXISYMMETRIC` and `PLANAR`. No case
  key holds it: `io/case.py:Symmetry` is the structure's point group.
- `physics/backend.py:geometry_of` reads `mesh.dim` already: on a 3D mesh three coordinates, `axial=2`,
  `radial=None` off the axisymmetric measure, and `ngs.Id(3)`.
- The trial solved the cylinder under `PLANAR`, unchanged ([the design](../../../docs/design/kernel.md), *The 3D
  benchmark's price*): the terms need nothing.

**D2**

- `Measures.volume` and `surface` take no mesh; `integrate` does.
- `geometry_of` has two callers: `physics/pb.py:potential_context`, which `screened_residual`,
  `solve_pb_recorded` and `physics/single_field.py` build on, and `CoupledModel`. Every model's context passes it.
- Measured on the unit cube: `AXISYMMETRIC.integrate(1, cube)` returns 0.5, `∫x dV`, and `solve_pb_recorded`
  under `AXISYMMETRIC` returns a potential, 0.83 at the centre. Neither refuses.
- The other callers of the three integrals (`charge/fields.py`, `charge/dielectric.py`, `physics/distance.py`,
  `post/forces.py`, `post/qoi.py`, `solve/stage.py`) take a case's mesh, which `mesh/adapter.py:from_ngsolve`
  holds to two dimensions with a `MeshFormatError`; `validation/mms.py` builds its own 2D one.
- Corrected in item 1: `tests/tier1/test_charge_quadrature.py::test_qr03_an_explicit_rule_holds_on_a_one_dimensional_mesh`
  integrated a 1D mesh under `PLANAR`, which D2 refuses. Its `SEGM` rule's form is now asserted against the
  closed form 0.1 directly; the integral it compared with is the refused route.

**D3**

- `Measures.volume` builds `intrules` for `SEGM`, `TRIG` and `QUAD`. Measured on the unit cube (`occ.Box`,
  `maxh=0.5`, 28 tetrahedra), `H1` of order 1: the sum of the vector of `x⁸y⁶z⁴ v` at `rule_order=20` misses 1/315
  by 3.3 × 10⁻² today and by 3.9 × 10⁻¹⁴ with the `TET` rule.
- `integrate(rule_order=20)` misses by 4.0 × 10⁻¹⁴ today: it passes `order=` to `ngs.Integrate`, which needs no
  dictionary.
- With `TET`, `PRISM`, `PYRAMID` and `HEX` added to the dictionary, a 2D vector (`x⁵y³ w`, rule 8, VER-13's 2D
  mesh at 0.4) is bit-equal: a rule is taken by element type.
- `surface` takes no `rule_order`; in 3D its elements are triangles under `bonus_intorder`.

**D4**

- `solve_pb_recorded(nonlinear=False)` returns after `numerics/linear.py:solve_step` (UMFPACK), before
  `FieldSampler.shared(mesh, coordinates=measures.coordinate_names)`.
- `numerics/gates.py:FieldSampler._build_points` reshapes corners to two columns and takes three edge midpoints,
  `located` calls `mesh(x, y)`, and every location is a `tuple[float, float]`. On a 3D mesh it would sample
  wrongly without a word.
- Each construction of a sampler in `src/` passes `measures.coordinate_names`: `physics/pb.py`,
  `physics/coupled_model.py`, `solve/continuation.py`, `post/qoi.py`, and `solve/stage.py` and `sweep/plan.py`
  through `solve/state.py:check_wall_distance`.

**D5**

- Measured, the mesh alone: `occ.Cylinder(occ.Pnt(0, 0, 0), occ.Z, r=2, h=1)` through
  `occ.OCCGeometry(...).GenerateMesh(maxh=)` and `Curve(2)`; its lateral face has `center[2]` 0.5.

  | `maxh` | Tetrahedra | Order-2 `H1` unknowns | `h` | Meshed in |
  |---|---|---|---|---|
  | 0.4 | 750 | 1,523 | 0.2559 | 0.07 s |
  | 0.2 | 6,829 | 11,311 | 0.1225 | 0.45 s |
  | 0.1 | 50,334 | 76,192 | 0.0630 | 2.7 s |

  The sizes are in the ratios 2.09 and 1.94. The meshed volume misses `πa²L` by 8.5 × 10⁻⁶, 4 × 10⁻⁷ and
  8 × 10⁻⁸.
- Measured, no error evaluated, four cores: the solve at 0.1 takes 4.7 s and the process peaks at 1.5 GiB.
- The 4 nm cylinder has 2,868, 24,760 and 206,766 tetrahedra. At 0.2, 37,371 unknowns, the solve takes 1.6 s and
  620 MiB; at 0.1, 293,324 unknowns, the kernel killed it for want of memory on a machine of 16 GiB.
- `pyproject.toml` bounds a test at 600 s; a test's directory sets its tier.

**D6**

- `test_ver13_debye_huckel_in_a_cylinder` observes 2.92 and 2.90 at the same three sizes, on 118, 472 and 1,864
  triangles, by its sample along one radius, against its floor of 2.5.
- That radius crosses about five tetrahedra at 0.4. The trial's 3.8 × 10⁻³ is that norm on the 4 nm cylinder, and
  is not comparable with D6's.
- `I₀(x) = Σ_k (x²/4)^k / (k!)²`. Twenty terms by Horner in `s = (x² + y²)/(4λ_D²)`, at most 4 here, equal
  `scipy.special.i0` to 4 × 10⁻¹⁶ at `r` = 1.9; the square's integral at order 8 on the finest mesh takes 0.4 s.
- `Measures.integrate(extra_order=3)` evaluates at order 8 (`integration_order`). The error's leading part is
  cubic on an element, its square of degree 6.

### Implementation details

**Item 1, the measure.**

- `numerics/measures.py`: `Symmetry` gains `"planar3d"`. A module table gives each symmetry its dimension, and
  the property `Measures.dimension` reads it. `require_dimension(mesh)` compares it with `mesh.dim`.
  `coordinate_names` raises a `ValueError` under `planar3d`, saying that the gates sample a two-dimensional
  mesh; its return type stays. `volume`'s `intrules` gain `ngs.TET`, and the comment there says which types it covers. `integrate` calls
  `require_dimension` before it integrates. `PLANAR_3D = Measures(symmetry="planar3d", element_order=2)`. The
  module's docstring names the three symmetries.
- `physics/backend.py:geometry_of` calls `measures.require_dimension(mesh)` first.
- `tests/tier1/test_measures.py`, new. Its cube is
  `ngs.Mesh(occ.OCCGeometry(occ.Box(occ.Pnt(0, 0, 0), occ.Pnt(1, 1, 1))).GenerateMesh(maxh=0.5))`; its flat mesh
  is `CylinderGeometry(radius_nm=2.0, length_nm=4.0).generate(maxh_nm=0.4)` of `nanopnp.mesh.primitives`. The
  solve it refuses is VER-13's call: `debye_length_nm=0.5`, `dirichlet="wall"` on the flat mesh's names,
  `boundary_values=ngs.CF(1.0)`, `nonlinear=False`; the cube's faces are named by `box.faces.name = "wall"`
  before it is meshed.
- CON-01's NOTE, `specification/03-requirements.md`: "and the axisymmetric measure SHALL refuse a 3D mesh"
  becomes "and a measure SHALL refuse a mesh of another dimension than its symmetry's, the axisymmetric measure
  a 3D mesh".

**Item 2, the benchmark.** `tests/tier2/test_three_d_benchmarks.py`, new, one test.

- The mesh: D5's cylinder with `h=1.0`; each face named `end` where its `center[2]` is within 10⁻⁹ of 0 or 1,
  else `wall`; `ngs.Mesh(...)`, then `mesh.Curve(2)` before any space is built.
- The closed form: `s = (ngs.x**2 + ngs.y**2) / (4 * 0.5**2)`; `total = ngs.CF(1.0)`, then for `k` from 20 down
  to 1, `total = 1.0 + s / (k * k) * total`; `exact = total / i0(4.0)`. Assert it against
  `i0(1.9 / 0.5) / i0(4.0)` at `mesh(1.9, 0.0, 0.5)`.
- Per size: `solve_pb_recorded(mesh, PLANAR_3D, debye_length_nm=0.5, dirichlet="wall",
  boundary_values=ngs.CF(1.0), nonlinear=False)[0]`. The error is
  `sqrt(PLANAR_3D.integrate((solution - exact)**2, mesh, extra_order=3))` over the same of `exact**2`; `h` is the
  cube root of `PLANAR_3D.integrate(ngs.CF(1.0), mesh) / mesh.ne`.
- The order of a pair is `log(e_coarse / e_fine) / log(h_coarse / h_fine)`. The failure message gives the three
  errors and both orders.
- Measure, for the Outcome: `uv run pytest tests/tier2/test_three_d_benchmarks.py -q --durations=3` for the time,
  and the same run as a child of a one-line Python that prints
  `resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss` for the peak. Predicted: about 10 s and 1.5 GiB. Beyond
  60 s or 4 GiB, stop and hand the measure back: the push gate's cost is the author's.
- A miss, in order: confirm the mesh is curved before the space is built; repeat the norm at `extra_order=6`;
  print the orders against the nominal ratio 2. A defect of the test or the measure is fixed. Otherwise hand back
  `BLOCKED` with the three errors, the sizes and the orders.

VER-83's row, after VER-80's in `specification/07-verification/03-tier-2.md`:

> | **VER-83** | Debye–Hückel in a cylinder, on a 3D mesh (CON-01's NOTE) | VER-13's `φ(r) = ζ I₀(r/λ_D)/I₀(a/λ_D)`,
> with `r² = x² + y²` | On three tetrahedral meshes of the cylinder (`a` = 2 nm, 1 nm long, `λ_D` = 0.5 nm,
> `ζ̃` = 1 on the lateral face, the ends natural), asked for at 0.4, 0.2 and 0.1 nm and curved to order 2, the
> linearised Poisson–Boltzmann terms solved at order 2 under the planar 3D measure: the relative `L²` error over
> the cylinder falls at an observed order above **2.5** between each pair of consecutive meshes, the order taken
> against `h = (V/N)^(1/3)`, `V` the meshed volume and `N` the number of tetrahedra |
> `tests/tier2/test_three_d_benchmarks.py` |

Its NOTE, among §7.3's:

> NOTE (VER-83, the floor; §8.2.62 BL4): elements of order 2 on a boundary curved to order 2 converge at order 3
> in `L²` for a smooth solution. Each silent failure the benchmark is for converges at order 2 or not at all: a
> mesh left straight-sided misses the wall by `O(h²)`, a space of order 1 converges at order 2, and a weight, a
> term or a boundary value other than the closed form's leaves an error that does not fall. The floor is midway,
> as VER-12's and VER-13's is, and was fixed before the benchmark first ran; a miss is investigated and does not
> move it. The order is taken against `h` because a mesher asked for a size delivers another: the three meshes'
> sizes are in the ratios 2.09 and 1.94, which against a nominal 2 would move the order by +0.19 and −0.12. The
> cylinder is a quarter of VER-13's length: the closed form does not depend on `z`, and the direct solve of the
> 4 nm cylinder at 0.1 nm, 293,324 unknowns, was killed for want of memory on a machine of 16 GiB. The norm is over the volume because one radius
> crosses about five tetrahedra at the coarsest size.

CON-01's NOTE: "They are Phase 6's, and each takes its clause in §7.3 with its package" becomes "The cylinder's
is VER-83; the pore's takes its clause in §7.3 with its package". Appendix A's CON-01 row: VER-83 in one clause,
the two Tier 1 tests by name, then "WP6.15's of VER-17, whose plan claims its clause (§8.2.62 BL4)". Its
coverage line: 67 of the 87, and 20 "none yet".

**Item 3, the records.** `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md`: the bullet *A 3D
mesh is mishandled without a word below the adapters* states what holds now, with the two Tier 1 tests as its
`[tested:]` marks, and gains UMFPACK's memory on a 3D mesh from *Grounding* D5 and the Outcome; a line in
`knowledge/log.md`. `specification/history/holds-now.yaml`: BL4 gains VER-83, its `open:` WP6.14 and WP6.15. The
Phase 6 plan: the status line, the delivered row, *True of the codebase today*'s fourth bullet, criterion 13's
"Met by" with the three errors and both orders, and the verification row.

### Work items

- [x] `41242be` 1. `src/nanopnp/numerics/measures.py`, `src/nanopnp/physics/backend.py`, `tests/tier1/test_measures.py`;
  CON-01's NOTE (D1 to D4); done when `tests/tier1/test_measures.py`, `tests/tier1/test_kernel.py`,
  `tests/tier1/test_charge_quadrature.py` and `tests/tier2/test_electrostatic_benchmarks.py` pass, and the land's
  push gate. **Executor:** main
- [x] `0f40007` 2. `tests/tier2/test_three_d_benchmarks.py`; VER-83's row and NOTE, CON-01's NOTE,
  `specification/a-traceability-matrix.md` (D5, D6); done when `tests/tier2/test_three_d_benchmarks.py` passes.
  The Outcome lists each mesh's tetrahedra, unknowns, `h` and error, both orders, and the test's time and peak
  memory. **Executor:** main

  > **Outcome — VER-83 passes at its first run, at orders 2.86 and 3.04 against `h`.** NGSolve 6.2.2606, four
  > cores, no stabilisation (a single-field linear solve), UMFPACK, the extra order 3:
  >
  > | `maxh` | Tetrahedra | Order-2 unknowns | `h` | Relative `L²` error |
  > |---|---|---|---|---|
  > | 0.4 | 750 | 1,523 | 0.2559 | 3.765 × 10⁻³ |
  > | 0.2 | 6,829 | 11,311 | 0.1225 | 4.586 × 10⁻⁴ |
  > | 0.1 | 50,334 | 76,192 | 0.0630 | 6.055 × 10⁻⁵ |
  >
  > Against the nominal ratio 2 the orders would read 3.04 and 2.92. The errors at the extra order 6 agree to
  > four digits. The test takes 9.3 s and its process peaks at 1,598,256 KiB (1.52 GiB), as predicted.
- [x] `ce948a8` 3. The records of *Implementation details*, `CHANGELOG.md`, this plan and `docs/plans/current.md`; done
  when the code and review say so. **Executor:** main

  > **Outcome — the review (CODE_REVIEW_106).** It confirmed four findings of the hunt and fixed them in `d3b6ad2`:
  > `Measures` refuses a misspelled symmetry with a `ValueError`; the 1D-mesh test asserts that `PLANAR.integrate`
  > refuses it; CON-01's NOTE and the CHANGELOG say the refusal covers a measure given a mesh, not `volume` or
  > `surface`; `current.md` keeps BL5 and BL7. One finding was refuted: D4's refusal of `planar3d` at the gates'
  > sampler already stops the nonlinear 3D solve before any Newton iterate. No test fell outside the test scope and
  > none was left to the author, so no `REV` row. The package's measured cost to the review: 1 session, 5
  > sub-agents, 0.9 agent hours and 3 touches, against the estimate of 1 to 2 hours.

### Verification

Rows 2 and 3 are `tests/tier1/test_measures.py`, on the cube and the flat mesh of *Implementation details*.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `test_ver83_debye_huckel_on_a_3d_mesh_converges_at_order_three`, `tests/tier2/test_three_d_benchmarks.py` | 2 | VER-83; CON-01; QR-13 | The closed form as a coefficient function on the test's own three meshes; both observed orders against `h`. The series equals `scipy.special.i0` at one point | The floor 2.5 (VER-83's NOTE); the series 10⁻¹³ relative |
| `test_con01_a_measure_refuses_a_mesh_of_another_dimension` | 1 | CON-01 | A `ValueError` from each of: `AXISYMMETRIC.integrate` on the cube; `geometry_of(cube, AXISYMMETRIC)`; `solve_pb_recorded` on the cube under `AXISYMMETRIC`; `PLANAR.integrate` on the cube; `geometry_of(cube, PLANAR)`; `PLANAR_3D.integrate` on the flat mesh; `geometry_of(flat, PLANAR_3D)`; `PLANAR_3D.coordinate_names`. And `PLANAR_3D.integrate(1, cube)` is 1, with `geometry_of(cube, PLANAR_3D)` of dimension 3, axial 2 and no radial direction | Exact; the volume 10⁻¹² |
| `test_con01_a_stated_rule_is_exact_on_tetrahedra` | 1 | CON-01 | On the cube, `H1` of order 1: the sum of the vector of `PLANAR_3D.volume(x⁸y⁶z⁴ v, rule_order=20)`, and `PLANAR_3D.integrate(x⁸y⁶z⁴, cube, rule_order=20)`, each 1/315 | 10⁻¹² relative: the rule is exact at degree 19, measured 4 × 10⁻¹⁴, and the fallback misses by 3.3 × 10⁻² |
| The land's push gate | 1, 2 | VER-07, VER-12, VER-13, VER-81 and each file's own | Unchanged: no 2D vector moves (D3) | Unchanged |

```bash
uv run pytest tests/tier1/test_measures.py tests/tier2/test_three_d_benchmarks.py \
  tests/tier2/test_electrostatic_benchmarks.py -q --durations=3
```

### Out of scope

- The gates' sampler and `coordinate_names` on a 3D mesh, the pore's 3D mesh with its quality gates, and the
  direct solve's marks: WP6.14 and WP6.15.
- The indicator current along a 3D axis, VER-17 in 3D and the flow's price: WP6.15.
- A 3D geometry in a case file, a solver that fits the 4 nm cylinder, and a stated rule on prisms, pyramids and
  hexahedra: no package (N4).
- The 2D forms of `physics/distance.py`, `post/` and `charge/`: no package; a case's mesh is two-dimensional.

### Open questions

None.
