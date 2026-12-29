# WP7.13 — The mesh-error estimate

**Status: delivered, 4 December 2026.**
`nanopnp mesh-error <case>` and `Session.mesh_error` solve a case on its own mesh and on three finer ones,
`size_scale` over 1.5ᵏ, and print each quantity's order, bar and verdict, the value the case mesh's; a sweep over
`numerics.mesh.size_scale` asking for `mesh_error` writes the same into its dataset, one entry per quantity on each
ladder (FR-46; NUM-32's NOTE; RUL-7.13-1; `post/mesh_error.py`, `sweep/collect.py`). VER-100 in
`tests/tier2/test_mesh_error.py`: VER-14's flow rate, orders 3.68 and 3.46, the true error 0.82 of the bar; VER-18,
4.15, 0.33 of the bar under the factor 3; an exact Gouy–Chapman current between coaxial electrodes, 3.74 and 3.37,
0.79 (RUL-7.13-2); VER-17's pore, 2.13 and 1.75, 0.82. The arithmetic in
`tests/tier1/test_mesh_error_estimate.py`. REV-286 is `fixed`: Netgen meshes the wall at `λ_D/5` at 1 M and 5 M
([the concept](../../../knowledge/06-numerics-fem/the-mesh-error-estimate.md)). No stored key or result moves.
Live: the bar leaves out the mesher's grading; a supplied mesh gets no estimate.
Planned on 4 December 2026, on `f1ed6b6`, under `/np-carry`: drafted, then finished on the author's rulings, by
two helpers on Fable 5.2 at high effort. It inherits WP7.10's sweep outputs (`reversal_crossing`) and
WP7.12's `ledger` fixture.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** A user will be able to ask, with one command, how far a result may be from the answer on an ever
finer mesh. The program solves the case again on three finer meshes and prints each result with the order at
which it converged and an error bar. The reported value stays the one of the user's own mesh. A hand-written sweep
over the mesh size gets the same table. The bar is proved on four problems whose answer is known. One is new,
built because you asked for a current that visibly converges: a charged wall between two ring electrodes, whose
current is known exactly. No stored number of any run moves.

**Cost.** One carried session, three to four agent hours; your touches are the two answers you gave and two
merges. For a user, the command takes eight to twelve times one run of the case.

**What could go wrong.** The bar could be too small on a mesh too coarse for the estimate's theory: the estimate
then says so and triples its bar, and the tests check the bar against the exact answer on each problem. An order
could leave its band on another operating system's meshes: the checks' first run there would show it.

**Your call.** Both are taken: one command with four meshes, and a new exact current in this package in place of
the thin-film benchmark, which shows no convergence. What remains is approving the plan, by merging it.

## Execution brief

**Scope.** FR-46's estimate, the reported value staying the case mesh's. Proved by VER-100 on VER-14, VER-18, an
exact current built here and VER-17's idealised pore (criterion 7; RUL-7.13-2). REV-286's trial. No stored key or
number moves, and no run's result.

**Dependencies.** WP7.12, merged at `f1ed6b6`. No other stream is open.

**Pointers.** FR-46; FR-29; FR-45; NUM-16; NUM-24 to NUM-26; NUM-30; IF-02's NOTE on configuration; VER-12; VER-14;
VER-17; VER-18; §8.2.53 BC9; RUL-P7.1-8; RUL-7.13-1, RUL-7.13-2; REV-286; RSK-09. Amended in this
plan's commit: NUM-32's NOTE; IF-02's NOTE on reading; §5.3.1's NOTE on `outputs`; §5.3.4; VER-100 and its NOTE,
new; Appendix A's FR-46 row; the phase entry.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. How a user asks | `mesh_error`, a sweep's own output as `reversal_crossing` is: on each ladder, a line of three or more members that differ only in `numerics.mesh.size_scale`, each quantity's estimate, into the dataset's `mesh_error`; refused on one run and on a sweep with no ladder. And one command, `nanopnp mesh-error <case>`, with `Session.mesh_error(case, meshes=4, ratio=1.5)`: it plans that sweep from the case's own mesh, `size_scale × ratio⁻ᵏ`, runs it and prints the table. The command has no flag for the ladder (IF-02's NOTE): another one is the method's arguments or a written sweep | FR-46 says "on request", not how. Ruled by the author (RUL-7.13-1) |
| D2. The ladder | Finer only: the estimate is of a ladder's coarsest member, whose value is reported untouched. A ladder of three takes D3's larger factor. One where a member failed, or where the element count grows by under 1.21 between neighbours, gets a note and no estimate | Four at 1.5 cost 7.5 to 12 times the run, three 4 to 5. Decided by the plan |
| D3. The estimate | `post/mesh_error.py:estimate`, on values and element counts alone, with `h_k = N_k^(−1/2)`. Each three neighbouring meshes give an order `p`, solved for their unequal ratios. The finest readable three give the reported order and Richardson's limit `F`, `p` capped at twice the element order; `δ` is the larger of `\|f₁ − F\|` and the largest `\|f₁ − f_k\|`, and the latter alone where that triple gives no order or one under 0.5. The bar is `1.25 δ` where the ladder is *asymptotic*: two triples or more, each order in [0.5, twice the element order + 0.5], their spread at most 0.5. Otherwise it is `3 δ`. The verdicts: `asymptotic`, `not-asymptotic`, `no-order`, `floor` | Roache's grid convergence index and its two factors, with Celik's unequal ratios. The bar holds the true value on every ladder measured. Decided by the plan |
| D4. The floor | A difference under `10 × numerics.nonlinear.rtol` of the finest value is not read: a triple holding one gives no order, and no bar is under the floor. With none readable the verdict is `floor` | NUM-16's test bounds a field's last update by `rtol`; the routes differ by up to 9.0 × 10⁻⁶. Decided by the plan |
| D5. The quantities | Each number an asked output writes into the members' `quantities`: a scalar, and each species of `currents_A`. Never one of `ALWAYS_KEYS`, nor another nested record, as `analyte_force` | FR-46: "a quantity". Decided by the plan |
| D6. VER-100 | Marks set here (Verification), on VER-14's thin regime, VER-18's first solution, an exact current and VER-17's pore through the case path. The exact current is a Gouy–Chapman layer on the wall `z = 0` of an annulus between electrodes at `r = a` and `r = b`: it solves PNP exactly, its current is closed (VER-100's row), and it converges at fourth order where VER-16's shows none. | An exact current in this package: ruled by the author (RUL-7.13-2). The problem and the marks: decided by the plan (Grounding) |
| D7. REV-286 | `fixed`: Netgen meshes the wall at `λ_D/5` and at 0.3 of it by grading alone, every gate passing, recorded in a knowledge concept. NUM-32's NOTE names the mesher's grading, which `size_scale` does not scale, with its measured share | Measured (Grounding). Decided by the plan |
| D8. Lanes | Serial | Serial 215 minutes, lanes 179 (item 2 and item 8's trial against items 3 to 5, after item 1): 17%, under *Does it pay*'s quarter. Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Each fact is read on `f1ed6b6`; the prototypes ran there, in scratch, on `linux-x86_64` with NGSolve 6.2.2608
and one thread, and are not kept.

**D1.**

- `sweep/plan.py:SWEEP_ONLY_OUTPUTS` holds `rectification` and `reversal_crossing`. `_member` strips them from a
  member's `outputs`; `build_plan` sets `SweepPlan.rectification` and `crossing` from the base case's
  `outputs`, `pairs` from `_pairs` and `lines` from `_check_lines(_lines(...))`. `_lines_by_rest` keys each
  point by its resolved document less `name`, `variables` and `boundary_conditions.bias_V`, so a bias set
  through a variable lines up. `SweepPlan.document_record` writes `crossing` and `lines` only where asked, and
  `SweepPlan.hash` covers neither.
- `post/outputs.py:OUTPUTS` registers each of the two with a `refusal`, which a single run raises.
- `sweep/collect.py:collect` writes `reversal` and `reversal_notes` only where `plan.crossing`, from
  `_crossings(plan, by_index)`; `cli/reading.py:dataset_lines` prints the table and the rectification, and
  no crossing.
- `sweep/plan.py:WARM_START_BARRIERS` holds `numerics.mesh`: each member of a `size_scale` axis is its own
  cold root. Such a sweep runs today: four members of VER-17's pore in 19 s through `Session.sweep`.
- `sweep/run.py:MemberResult` holds no element count, and `collect` reads the members' rows alone.
  `api/sweep.py:_run_point` holds `result.artefacts["mesh"]`, whose summary has `elements`
  (`mesh/adapter.py:MeshData.summary`; the manifest's `geometry_and_mesh.elements`). `member_from_row` reads
  `iterations` by `row.get`, the precedent for a key an older row lacks.
- `io/case.py:Nonlinear.rtol` and `Elements` (`phi`, `c`, `u` at `P2`) are on each member's document, which
  `SweepPlan.case(index)` returns.
- `cli/sweeping.py:register` adds `sweep plan`, `run` and `collect`. `api/session.py:Session.sweep` wraps `api/sweep.py:sweep`. `gui/web/tools.py` shows `outputs` as a field of
  several words, its options from `pipeline/checks.py:options_at`, which reads the registry: the workbench
  offers a registered word with no change.
- Beside `inputs.mesh`, `numerics.mesh.size_scale` away from 1 is refused (§5.3.1's NOTE on `numerics.mesh`).
- IF-02's NOTE on configuration lets no flag change what is solved, and
  `tests/tier1/test_sweep_cli.py:test_ver38_no_sweep_flag_changes_a_case_file_field` guards `sweep`'s.
- `api/case.py:Case.__getitem__` reads a field by its dotted path, `outputs` among them; `Case.with_` sets one.

**D2.**

- `mesh/generate.py:idealised_recipe` multiplies the global size and the wall size by `size_scale`;
  `mesh/idealised.py:generate_idealised` passes `mesh/sizing.py:GRADING`, 0.2, unscaled.
- VER-17's pore (`Case.cylinder`, radius 2 nm, membrane 13 nm, reservoir 50 nm, `maxh_nm` 50/12, `wall_h_nm`
  0.5, classical `pnp`, `continuation: none`, 1 M, 25 mV) at `size_scale` 1, 2/3, 4/9, 8/27, 16/81: 1,041,
  1,988, 3,987, 8,584 and 17,845 elements; 0.8, 1.1, 2.1, 5.7 and 11.7 s; currents 2.456400, 2.453669,
  2.452229, 2.451389 and 2.451033 × 10⁻¹⁰ A.
- Four meshes over the case's run: 12 times on that pore; 7.5 on example 02's `epnpns.case.yaml` (36 s against
  4.8 s); 10 and 9 with `wall_h_nm: auto` at 1 and 5 M. Three meshes: 4.2 to 5.2 times.
- A wall-graded mesh grows more slowly than `size_scale⁻²`: examples 01's and 02's pore has 392, 583, 943 and
  1,500 elements, 1.49 to 1.62 per rung. VER-16's slab at `maxh_nm` `L`/4 and a wall of 4 `λ_D` gives 109
  elements on three rungs running.

**D3.**

- Each ladder, with `p` from the element counts. The true value is the closed form, or for the pore the current at a wall of 0.0148 nm and
  `maxh_nm` 1.233, 2.450368 × 10⁻¹⁰ A, which a grading of 0.1 moves by 5.0 × 10⁻⁶ and then a `maxh_nm` of 0.6
  by 9 × 10⁻⁹.

  | Ladder | Orders | Verdict | `δ` | `δ` / true | True / bar |
  |---|---|---|---|---|---|
  | VER-14, `λ_D` 0.2 nm, `∫u_z r dr dz`, four from `maxh_nm` 0.2 | 3.68, 3.46 | asymptotic | 3.06 × 10⁻⁶ | 0.98 | 0.82 |
  | The same, three | 3.68 | not-asymptotic | 3.03 × 10⁻⁶ | 0.97 | 0.34 |
  | VER-18, `∫ũ_z r dr dz`, 0.4, 0.2, 0.1 nm, `rtol` 10⁻¹⁰ | 4.15 | not-asymptotic | 4.18 × 10⁻⁶ | 1.00 | 0.33 |
  | The same with 0.05 nm | 4.15, 4.06 | asymptotic | 4.18 × 10⁻⁶ | 1.00 | 0.80 |
  | VER-17's pore, current, four | 2.14, 1.75 | asymptotic | 2.40 × 10⁻³ | 0.97 | 0.82 |
  | The same, three | 2.14 | not-asymptotic | 2.23 × 10⁻³ | 0.90 | 0.37 |
  | D6's exact current, four from `maxh_nm` 0.2, `rtol` 10⁻¹⁰ | 3.74, 3.37 | asymptotic | 1.30 × 10⁻⁴ | 1.007 | 0.79 |
  | Example 02's pore, current, four | 8.97, 4.72 | not-asymptotic | 6.3 × 10⁻³ | none | none |
  | The same, `eof_m3_s` | 5.92, 5.26 | not-asymptotic | 9.9 × 10⁻³ | none | none |

- VER-14's thick regime has a flow rate within 4.5 × 10⁻⁹ on the test's mesh, and its centreline velocity, a
  point value, does not fall monotonically in either regime: (a) takes the thin regime's integral. The closed
  form is `E ζ L (a λ I₁(a/λ)/I₀(a/λ) − a²/2)`; `tests/tier2/test_electroosmosis.py:stokes_flow` takes the
  mesh, and `test_three_d_flow.py` imports it.
- VER-18's `∫φ̃ r dr dz` converges at 5.9 and 5.0, above twice the element order, and its `∫c̃_Na r dr dz`
  changes sign between rungs: (b) takes the axial velocity. `CoupledModel.solve(settings=NewtonSettings(
  relative_tolerance=1e-10))` gives the default's values to twelve digits. The 0.05 nm solve takes 22 s, the
  other three 5 s.
- The corner at a pore's mouth has a fluid angle of 3π/2, whose singular exponent 2/3 bounds a current's order
  by 4/3 on meshes refined evenly; the wall's finer size holds the measured orders at 1.75 to 2.16.
- With `f = F + C h^p`, three meshes coarse to fine give
  `(f₂ − f₁)/(f₃ − f₂) = r₃₂^p (r₂₁^p − 1)/(r₃₂^p − 1)`, `r₂₁ = h₁/h₂`, `r₃₂ = h₂/h₃`, and
  `F = f₃ + (f₃ − f₂)/(r₃₂^p − 1)`. `scipy.optimize.brentq` finds the root of its logarithm on [0.01, 30] where
  the two differences share a sign; `scipy` is imported inside the function (`.claude/rules/python.md`).

**D4.**

- `numerics.nonlinear.rtol` at 10⁻⁶, 10⁻⁸ and 10⁻¹¹: VER-17's current moves by 5.6 × 10⁻¹⁴; the quick-start's
  and example 02's current and `eof_m3_s` by nothing.
- NUM-26's measured route differences are 4 × 10⁻⁶ and 5 × 10⁻⁷; on the examples' 392 elements the
  quick-start's is 5.9 × 10⁻⁶ and example 02's 9.0 × 10⁻⁶, falling to 9 × 10⁻⁸ on 1,500, a resolution diagnostic
  there (NUM-26).
- VER-14 solves `solve_pb_recorded(nonlinear=False)` and one Stokes system: no Newton step, so (a) hands its
  own floor.
- VER-18's differences of `∫ũ_z r dr dz` are 3.9 × 10⁻⁶ and 2.3 × 10⁻⁷: under the default floor, read under
  `rtol` 10⁻¹⁰.

**D6.**

- VER-16's current moves by at most 9.4 × 10⁻⁶ between its mesh and three finer, of mixed sign, and stands
  1.65 × 10⁻² from the closed form, the thin layer's limit and not the mesh's: it shows no order (RUL-7.13-2).
- The exact current is VER-100's row's, derived in its NOTE: at 1 M (`λ_D` 0.3035 nm), `a` 2, `b` 5, `H` 3 nm,
  `ζ̃` −2, `V` 1, it is −7.085779 × 10⁻⁹ A.
- `CoupledModel.solve` takes the exact fields as `potential_values` and `concentration_values`, as VER-18's test
  passes them, under `CoupledBoundaries(potential="wall|bulk|cis|trans", concentration="cis|trans")`. With the
  concentrations held on `bulk` too, the indicator is no test function there and the routes differ by 10⁻³.
- `post/qoi.py:reaction_flux_currents(solution, "cis", measures=AXISYMMETRIC)` gives each species' current in
  amperes; `indicator_currents` agrees within 1.9 × 10⁻⁸ where its `ψ` is set with `dual=True`.
- Measured there, `maxh_nm` 0.2 × 1.5⁻ᵏ, `rtol` 10⁻¹⁰: 536, 1,138, 2,664 and 5,988 elements; relative errors
  1.29 × 10⁻⁴, 3.19 × 10⁻⁵, 6.89 × 10⁻⁶ and 1.05 × 10⁻⁶, as under the default `rtol`; the error's order from first
  to last 3.99; 7 s. The last difference, 5.8 × 10⁻⁶, is under the default floor.
- Twelve more ladders of it, from 0.15 to 0.4 nm at ratios of 1.5 and 2, two nested: single orders 2.0 to 5.7,
  the error's order across four meshes 3.3 to 4.3, `δ` 0.996 to 1.022 of the true error.
- `mesh/primitives.py` holds no annulus; `CylinderGeometry` names its two ends alike.
- `tests/tier1/test_extensions.py:test_fr45_the_ledger_measures_every_stated_case_and_no_other` fails on a ledger
  case that no term, `CORRECTION_CASES` nor `STERIC_CASES` states; none states VER-14.
- `tests/tier2/test_reversal_potential.py:_case` builds VER-17's pore through `Case.cylinder(...).with_(
  **CLASSICAL_PNP)`; its reference at a wall of 0.0148 nm and `maxh_nm` 1.233 has about 26,800 elements and
  takes 12 to 14 s.
- `tests/conftest.py:ledger` takes `(case, quantity, kind, value, limit)`: `kind` is `order`, above its limit, or
  `error`, at most it. `uv run just ledger` records.

**D7.**

- VER-17's pore with `wall_h_nm: auto` on four rungs. At 1 M, `λ_D/5` 0.0607 nm: walls 0.0500 to 0.0148 nm,
  6,250 to 26,725 elements, the wall's segments 1.047 to 1.088 times the target on average and 1.104 to 1.148
  at most, minimum SICN 0.708, minimum gamma 0.618; 29 s. At 5 M: 0.0271 to 0.0080 nm, 11,308 to 44,437
  elements, 1.056 to 1.087 and 1.102 to 1.152, SICN 0.703, gamma 0.604; 51 s. The gates' bounds are 1.15, 2.0
  and 0.3.
- At a wall of 0.5 nm a grading of 0.1 moves the current by 4.2 × 10⁻⁴, a sixth of that mesh's error; at
  0.0148 nm by 5.0 × 10⁻⁶.
- `knowledge/06-numerics-fem/08-mesh-resolution-and-adaptivity.md` holds the reference region's wall table.

**Survey for the items.**

- `docs/project/modularity-layering.yaml` holds `sweep → post`, `api → sweep` and `cli → sweep`: no row moves.
- `docs/guide/outputs.md` and `docs/guide/sweeps.md` state `reversal_crossing` for a user.
- `tests/tier1/test_sweep_cli.py` and `test_sweep_plan.py` hold the sweep's Tier 1 tests.

### Implementation details

**Item 1.** `post/mesh_error.py`:

- `MeshErrorEstimate`, frozen, with `record()`, its mapping: `value` (`f₁`), `elements`, `values`, `orders` (one
  per triple, or `None`), `order`, `extrapolated`, `estimate` (`δ`), `safety_factor`, `floor` (absolute), `bar`,
  `verdict`.
- `estimate(values, elements, *, floor, element_order) -> MeshErrorEstimate`, coarse to fine, `floor` relative.
  `InvalidValueError` under three values, on unlike lengths, and where a count is under 1.21 times the one before.
  1. `h_k = N_k^(−1/2)`, `d_k = f_(k+1) − f_k`; `d_k` is read where `|d_k| ≥ floor × |f_last|`, the absolute floor.
  2. A triple whose two differences are read and share a sign gets `p` by Grounding D3's `brentq`, or `None`
     where that finds no sign change; any other triple gets `None`.
  3. No difference read: `floor`; `δ` is the largest `|f₁ − f_k|`, the factor 3.
  4. Else the finest triple whose two differences are read: with no `p`, or `p < 0.5`, `no-order`, as 3.
  5. Else `F` from that triple with `min(p, 2 × element_order)`, D3's `δ`, and D3's `asymptotic` at 1.25 or
     `not-asymptotic` at 3; every triple needs an order for `asymptotic`.
  6. `bar = max(factor × δ, the absolute floor)`.

**Item 2.** `mesh/primitives.py:AnnulusGeometry(inner_radius_nm, outer_radius_nm, height_nm)`, with `generate(*,
maxh_nm, check_quality=True)` as `CylinderGeometry`'s on `occ.MoveTo(inner, 0).Rectangle(outer − inner, height)`:
edges `cis` at the inner radius, `trans` at the outer, `wall` at `z = 0`, `bulk` above. In the test,
`ψ = 2 log((1 + t e^(−y/λ_D))/(1 − t e^(−y/λ_D)))`, `t = tanh(ζ̃/4)`, on `ngs.x`, `ngs.y`; the model is
`create("pnp", electrolyte=Electrolyte.from_parameter_file(), classical=True, concentration_M=1.0,
fluid="electrolyte")`; the current in amperes is the row's `Ĩ` times `model.scales.current_A`, with `D̃_i = diffusivity_0 /
REFERENCE_DIFFUSIVITY_M2_S`. (a) integrates `stokes_flow`'s velocity, imported as
`tests/tier2/test_three_d_flow.py` imports it, on `CylinderGeometry`'s meshes at `maxh_nm` 0.2 × 1.5⁻ᵏ with
`wall_h_nm` a quarter of it: with the wall held at `λ_D/4` no order shows; (b) solves as
`tests/tier2/test_mms.py:_refine` does, with `settings=NewtonSettings(relative_tolerance=1e-10)`, against SymPy's
integral of `ManufacturedSolution.velocity[1]`. `validation/ledger.py:ESTIMATE_CASES = ("VER-100",)` joins `stated`
in the guard. Each mark calls `ledger("VER-100", "<mark> order", "order", <its smallest order>, <the band's lower
end>)` and `ledger("VER-100", "<mark> error over bar", "error", <the ratio>, 1.0)`. Then `uv run just ledger`.

**Item 3.** `sweep/plan.py`: `MESH_ERROR = "mesh_error"` joins `SWEEP_ONLY_OUTPUTS`. `_lines_by_rest(points,
resolved, path, key)` drops the dotted `path` from each dump and keys by `key(case)`: `_pairs` and `_lines` pass
`boundary_conditions.bias_V` and `case.bias_V`, as now; `_ladders` passes `numerics.mesh.size_scale` and the
document's value, and keeps each line of three or more, by falling scale. `SweepPlan` gains `mesh_error: bool =
False` and `ladders`, as `crossing` and `lines` are: written by `document_record` only where asked, read by
`raw.get`, outside `hash`. Where it is asked and no ladder is found, `build_plan` raises `SweepPlanError` with
`case_paths=("numerics.mesh.size_scale",)`. `post/outputs.py` registers `mesh_error` with `needs=frozenset()` and a
`refusal` that names the command.

**Item 4.** `sweep/run.py:MemberResult.elements: int | None = None`, in `row()` only where set, read by `row.get`.
`api/sweep.py:_run_point` sets it where `plan.mesh_error`: `_count` of
`result.artefacts["mesh"].summary["elements"]`. `sweep/collect.py:_mesh_errors(plan, rows)`, as `_crossings`: per
ladder, a note and no entry where a member is not `ok` or lacks `elements`, or `estimate` refuses. The quantities
are each key of the coarsest member's `quantities` outside `ALWAYS_KEYS` whose value is a number, not a `bool`, in
every member, and `currents_A.<species>` for each species. The floor is `10 × numerics.nonlinear.rtol` and the
element order the largest of `numerics.elements`' `phi`, `c` and `u` (`P2` is 2), both of `plan.case(ladder[0])`.
An entry is `{"line": [...], "quantity": ..., **record()}`. `collect` writes `mesh_error` and `mesh_error_notes`
only where `plan.mesh_error`.

**Item 5.** `api/sweep.py:mesh_error(case, *, session, meshes=4, ratio=1.5, workers=1) -> SweepResult`:
`InvalidValueError` where `meshes < 3` or `ratio < 1.1`; then `sweep` of the case, `mesh_error` added to its
`outputs` where absent, with `axis="numerics.mesh.size_scale"`, `values=[scale / ratio**k for k in range(meshes)]`,
`scale` the case's own, and `origin=0`. `Session.mesh_error` wraps it as `Session.sweep` does `sweep`.
`cli/sweeping.py` registers `mesh-error` with `case`, `--store` and `--workers`: `Case.load`,
`Session(Store(args.store)).mesh_error`, then `_emit` of the dataset's summary and `dataset_lines`.
`cli/reading.py:dataset_lines` appends, where the summary holds `mesh_error`, the heading `mesh error` and a
`_table`: the held assignments as the rectification's, then `quantity`, `value`, `order`, `bar`, the bar over
`|value|` and `verdict`; then each note.

**Item 8.** Grounding D7's trial, run again, with D3's table and the exact current, into
`knowledge/06-numerics-fem/the-mesh-error-estimate.md`. `docs/guide/outputs.md`, `docs/guide/sweeps.md`: the
command, its table and cost. `changelog.d/wp7.13.md`; `knowledge/log.d/2026-12-04-wp7.13.md`; REV-286 `fixed`.

### Work items

- [x] 1. `post/mesh_error.py`, `tests/tier1/test_mesh_error_estimate.py`: the estimate (D3, D4); done when
  `tests/tier1/test_mesh_error_estimate.py` passes. **Executor:** main
  > **Outcome — the Tier 1 file is `test_mesh_error_estimate.py`.** Two test files of one basename fail
  collection, the test directories being no packages; VER-100's NOTE and Appendix A follow.
- [x] 2. `mesh/primitives.py`, `validation/ledger.py`, `tests/tier1/test_extensions.py`,
  `tests/tier2/test_mesh_error.py`, `tests/data/ledger.json`: the annulus and marks (a) to (c) (D6); done when
  `tests/tier2/test_mesh_error.py` and `tests/tier1/test_extensions.py` pass. **Executor:** main
- [x] 3. `sweep/plan.py`, `post/outputs.py`, `tests/tier1/test_sweep_plan.py`: the output and the ladders (D1,
  D2); done when `tests/tier1/test_sweep_plan.py` passes. **Executor:** main
- [x] 4. `sweep/run.py`, `api/sweep.py`, `sweep/collect.py`, `tests/tier1/test_sweep_plan.py`: the element counts
  and the collection (D2, D5); done when `tests/tier1/test_sweep_plan.py` passes. **Executor:** main
- [x] 5. `api/sweep.py`, `api/session.py`, `cli/sweeping.py`, `cli/reading.py`, `tests/tier1/test_sweep_cli.py`:
  the method, the command and the table (D1); done when `tests/tier1/test_sweep_cli.py` passes.
  **Executor:** main
- [x] 6. Compaction checkpoint. **Executor:** main
- [x] 7. `tests/tier2/test_mesh_error.py`, `tests/data/ledger.json`: mark (d) and the command's smoke test (D1,
  D6), then `uv run just ledger`; done when `tests/tier2/test_mesh_error.py` passes. **Executor:** main
- [x] 8. REV-286's trial, the knowledge concept, the two guides and the notes (D7); done when the land's push
  gate passes. **Executor:** main

  > **Outcome — the review fixed seven findings, refuted one and left none.** It fixed an element order that counted
  > the velocity field of a model that solves no flow (a P1 case got a cap of 4 and could read `asymptotic`), a
  > collection that failed on an edited or moved base case (each ladder's `rtol` and element order are now in the
  > plan, outside its hash), an empty table with no note, the guide's floor bar, the held columns of the table and
  > the reason given for an `ok` member with no quantities; it dropped five tests outside the test scope and
  > refuted a ratio floor of 1.1 on a supplied mesh, which a case's validation refuses
  > ([report](../../code_reviews/wp7.13.md)). Item 4 above names `max(phi, c, u)` and `plan.case(ladder[0])` as
  > planned; NUM-32's NOTE and §5.3.4 govern. Measured cost: 2.7 agent hours for the carry (plan, implement,
  > review) so far, against the estimate of three to four; 7 sub-agents and 5 touches.

### Verification

Each row runs as `uv run pytest <file>`; the marks are Grounding D3's and D6's.

| Test file | Tier | Identifiers | Oracle | Tolerance and its source |
|---|---|---|---|---|
| `tests/tier1/test_mesh_error_estimate.py` | 1 | VER-100 | `estimate` on built ladders `F + C hᵖ` at unequal ratios. One assertion each: each verdict; `not-asymptotic` by three meshes and by spread; `no-order` by a sign change and by `p < 0.5`; the cap; no order from a triple with an unread difference; no bar under the floor; each refusal | `p` and `F` within 10⁻⁸, `brentq`'s tolerance (D3, D4) |
| `tests/tier1/test_sweep_plan.py`, `tests/tier1/test_sweep_cli.py` | 1 | FR-46 | A plan over `size_scale` and a bias: one ladder per bias, coarse to fine; refused with no line of three; `mesh_error` in no member's `outputs`; a plan without it writes as before. `collect` on built member records: the entry's keys; each species of `currents_A`; no key of `ALWAYS_KEYS`; no nested record; a note for a failed member and for counts under 1.21. In `tests/tier1/test_sweep_cli.py`, `dataset_lines` prints a built dataset's table | D1, D2, D5 |
| `tests/tier2/test_mesh_error.py` | 2 | VER-100 (a) to (c) | (a) VER-14's thin regime, `∫u_z r dr dz` on four meshes from `maxh_nm` 0.2, floor 10⁻¹⁰. (b) VER-18's first solution, `∫ũ_z r dr dz` on its three meshes, `rtol` 10⁻¹⁰. (c) D6's current at Grounding's sizes on `maxh_nm` 0.2 × 1.5⁻ᵏ, `k` 0 to 3, `rtol` 10⁻¹⁰. Each against its closed form | Each: orders in [2.8, 4.5], the bar holding the true error. (a) `asymptotic`; `δ` within [0.8, 1.25] of the true error. (b) The factor 3; under the default floor `floor`, the bar holding. (c) `δ` as (a)'s; the true error's order from first to last in [3.5, 4.5]; under the default floor one order, the factor 3, the bar holding |
| The same | 2 | VER-100 (d) | Grounding D2's pore, built as `tests/tier2/test_reversal_potential.py:_case` builds its own, through `Session.mesh_error`; the reference one run at `wall_h_nm` 0.0148 and `maxh_nm` 1.233. `nanopnp mesh-error` on the case's file, into the same store, prints the table | Orders in [1.2, 2.8]; the entry's `value` within 10⁻¹² of a lone run's `current_A` in a fresh store; the bar holds the reference |

### Out of scope

- Adaptive refinement, and an estimate on a supplied mesh, which has no `size_scale`: the round that plans FR-29,
  after version 1.
- The estimate in the workbench beyond the `outputs` word: Phase 8's rebuild.
- The paper's comparison with a known mesh error: Phase 12.

### Open questions

None.
