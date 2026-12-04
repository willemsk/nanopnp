# WP7.13 — The mesh-error estimate

**Status: planned, not started; a draft, its two marked decisions with the author.**
Drafted on 4 December 2026, on `f1ed6b6`, under `/np-carry`, by Fable 5.2 at high effort. It inherits WP7.10's
sweep outputs (`reversal_crossing`) and WP7.12's `ledger` fixture.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

*Draft: the In brief, the implementation details, the work items, the verification rows and the amendments are
written on the author's rulings.*

## Execution brief

**Scope.** FR-46's estimate: a quantity solved on a ladder of finer meshes and reported with its observed order
and an error bar, the reported value staying the case mesh's. Proved on VER-14, VER-16, VER-18 and VER-17's
idealised pore (the phase's criterion 7). REV-286's trial. No stored key or number moves, and no run's result.

**Dependencies.** WP7.12, merged at `f1ed6b6`. No other stream is open.

**Pointers.** FR-46; FR-29; NUM-32 and its NOTE; NUM-16; NUM-26; NUM-30; §5.3.1's NOTE on `outputs`; §5.3.4;
VER-14; VER-16; VER-17; VER-18; §7.1; §8.2.13 N1; §8.2.53 BC9; RUL-P7.1-8; REV-286; RSK-09.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. How a user asks | Both. `mesh_error`, a sweep's own output as `reversal_crossing` is: on each line of members that differ only in `numerics.mesh.size_scale`, the estimate of each quantity, into the dataset's `mesh_error`; refused on one run, and on a sweep with no line of three. And one command, `nanopnp mesh-error <case>` with `Session.mesh_error(case, meshes=4, ratio=1.5)`, which plans that sweep from the case's own mesh, `size_scale × ratio⁻ᵏ`, runs it and prints the table | FR-46 says "on request" and not how. **The author's** (question 1; the recommendation is this row) |
| D2. The ladder | Finer only: the estimate is of a line's coarsest member, whose value is reported untouched. Four meshes at a ratio of 1.5 where the command plans it; a line of three is taken, under D3's larger factor; a line of two is refused when the plan is built. A line where a member failed, or where the element count grows by under 1.21 between neighbours, gets no estimate and a note | NUM-32's NOTE: "four meshes or a safety factor". Four at 1.5 cost 7.5 to 12 times the run, three 4 to 5 (Grounding). The default is **the author's** with D1; the rest decided by the plan |
| D3. The estimate | `post/mesh_error.py:estimate`, on values and element counts alone, with `h_k = N_k^(−1/2)`. Each three neighbouring meshes give an order `p`, solved for their unequal ratios. The finest readable three give the reported order and Richardson's limit `F`, `p` capped at twice the element order; the estimate `δ` is the larger of `|f₁ − F|` and the largest `|f₁ − f_k|`, and the latter alone where no order is found, the differences change sign or `p` is under 0.5. The bar is `1.25 δ` where the ladder is *asymptotic*: two triples or more, each order in [0.5, twice the element order + 0.5], their spread at most 0.5. Otherwise it is `3 δ`. Verdicts `asymptotic`, `not-asymptotic`, `no-order`, `floor` | Roache's grid convergence index and its two factors, with Celik's unequal ratios; NUM-32's NOTE. The bar holds the true value on every ladder measured (Grounding). Decided by the plan |
| D4. The floor | A difference under `10 × numerics.nonlinear.rtol` of the finest value is not read: a triple holding one gives no order, and no bar is under the floor. Where none is readable the verdict is `floor` | NUM-32's NOTE. NUM-16's test bounds a field's last update by `rtol`; the routes differ by up to 9.0 × 10⁻⁶; tightening `rtol` moved no current by 10⁻¹³ (Grounding). Decided by the plan |
| D5. The quantities | Each number an asked output writes into the members' `quantities`: a scalar, and each species of `currents_A`. Never one of `ALWAYS_KEYS`, nor a nested record such as `analyte_force` | FR-46: "a quantity". Decided by the plan |
| D6. VER-100 | Tier 1: `estimate` on built ladders, one assertion per verdict and refusal. Tier 2, marks set here. (a) VER-14's thin regime, `∫u_z r dr dz` on four meshes, floor 10⁻¹⁰: orders in [2.8, 4.5], `asymptotic`, the bar holds the closed form, `δ` within [0.8, 1.25] of the true error. (b) VER-18's first solution, `∫ũ_z r dr dz` on its three meshes under `rtol` 10⁻¹⁰: order in [2.8, 4.5], factor 3, the bar holds the exact integral; under the default floor, `floor`, and the bar holds it. (c) VER-16 at its bias of 8 on four meshes: `floor`, no order, the bar 10⁻⁵ of the current, holding each finer member. (d) VER-17's pore through the case path on four meshes: orders in [1.2, 2.8], the reported value a lone run's, the bar holding the current at a wall of 0.0148 nm. Each order and each true error over its bar goes to `ledger` | Smooth cases: between the fields' third order and a functional's fourth. The pore: its mouths' corners hold it near 2, above the corner's own 4/3. VER-16 shows no order, where the phase proposed one (Grounding): (c) is **the author's** (question 2; the recommendation is this row). The rest decided by the plan |
| D7. REV-286 | `fixed`: Netgen meshes the wall at `λ_D/5` and at 0.3 of it by grading alone, every gate passing, recorded in a knowledge concept with the ladder's measurements. The mesher's grading, which `size_scale` does not scale, is named in NUM-32's NOTE with its measured share | Measured (Grounding). Decided by the plan |
| D8. The records | NUM-32's NOTE states D2 to D4; §5.3.1's NOTE on `outputs` and §5.3.4 state `mesh_error`; VER-100 with its NOTE; FR-46's Appendix A row; the phase entry's verification row; the sweeps and outputs guides; `changelog.d/wp7.13.md`; the ledger recorded again | Outside the test scope (§8.2.13 N1). Decided by the plan |
| D9. Lanes | Judged when the items are drafted | Ruled by the author, "Lanes where they pay" (RUL-p722-1) |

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
- `cli/sweeping.py:register` adds `sweep plan`, `run` and `collect`; `cli/parser.py` registers five modules.
  `api/session.py:Session.sweep` wraps `api/sweep.py:sweep`. `gui/web/tools.py` shows `outputs` as a field of
  several words, its options from `pipeline/checks.py:options_at`, which reads the registry: the workbench
  offers a registered word with no change.
- Beside `inputs.mesh`, `numerics.mesh.size_scale` away from 1 is refused (§5.3.1's NOTE on `numerics.mesh`).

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

- Each ladder below, with `p` from the element counts, the estimate over the true error and the true error
  over the bar. The true value is the closed form, or for the pore the current at a wall of 0.0148 nm and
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

- VER-16's current on its own mesh (`maxh_nm` `L`/40, wall `λ_D`/5) and three finer: the largest difference
  between neighbours is 2.6 × 10⁻⁸ at a bias of 0.5, 9.4 × 10⁻⁹ at 4, 2.3 × 10⁻⁷ at 8, 1.9 × 10⁻⁶ at 12 and
  9.4 × 10⁻⁶ at 20, of mixed sign. Its distance from the closed form is 3.3 × 10⁻³ at 8 and 1.65 × 10⁻² at 20
  (the ledger's `plateau`): the limiting current is the limit of a thin double layer, not the mesh's.
  Coarsened to `L`/10 and a wall of `λ_D`, the differences stay under 8.0 × 10⁻⁶ and give no order.
- The strip is refined along one direction, so `N^(−1/2)` is not its `h`: 213, 279, 401 and 584 elements.
- `tests/tier2/test_reversal_potential.py:_case` builds VER-17's pore through `Case.cylinder(...).with_(
  **CLASSICAL_PNP)`; its reference at a wall of 0.0148 nm and `maxh_nm` 1.233 has about 26,800 elements and
  takes 12 to 14 s.
- `tests/conftest.py:ledger` takes `(case, quantity, kind, value, limit)`, `kind` `order` or `error`;
  `uv run just ledger` records.
- VER-99 is the highest identifier.

**D7.**

- VER-17's pore with `wall_h_nm: auto` on four rungs. At 1 M, `λ_D/5` 0.0607 nm: walls 0.0500 to 0.0148 nm,
  6,250 to 26,725 elements, the wall's segments 1.047 to 1.088 times the target on average and 1.104 to 1.148
  at most, minimum SICN 0.708, minimum gamma 0.618; 29 s. At 5 M: 0.0271 to 0.0080 nm, 11,308 to 44,437
  elements, 1.056 to 1.087 and 1.102 to 1.152, SICN 0.703, gamma 0.604; 51 s. The gates' bounds are 1.15, 2.0
  and 0.3.
- At a wall of 0.5 nm a grading of 0.1 moves the current by 4.2 × 10⁻⁴, a sixth of that mesh's error; at
  0.0148 nm by 5.0 × 10⁻⁶.
- `knowledge/06-numerics-fem/08-mesh-resolution-and-adaptivity.md` holds the reference region's wall table at
  0.05, 0.035 and 0.027 nm.

**Survey for the items.**

- `docs/project/modularity-layering.yaml` holds `sweep → post`, `api → sweep` and `cli → sweep`: no row moves.
- `specification/05-software-design/03-1-case-file.md`'s NOTE on `outputs` states `reversal_crossing`'s
  collection; `docs/guide/outputs.md` and `docs/guide/sweeps.md` the user's side.
- `tests/tier1/test_sweep_cli.py` and `test_sweep_plan.py` hold the sweep's Tier 1 tests.
