# WP7.10 — Unequal reservoirs

**Status: delivered, 4 December 2026.**
FR-48's `electrolyte.trans_concentration_M`, a deviation, off, gives trans its own salt; the bias sits between
Ag/AgCl electrodes, `V_T ln(c_Cl,trans/c_Cl,cis)` added on the driven side (PHY-09; RUL-7.10-1). The ladder ends
stage 5 with a trans ramp, and its top matches a cold solve to 10⁻¹⁰ (NUM-18: `tests/tier2/test_ladder.py`).
`reversal_potential` searches the zero-current bias in four solves on VER-95's case, `reversal_crossing` reads it
from a sweep's lines, `slope_conductance` takes the central difference at the run's bias (NUM-27:
`tests/tier1/test_reversal_search.py`; RUL-7.10-2, RUL-7.10-3). Where the reservoirs differ, `conductance_S` is
none and NUM-26's check runs at zero bias against the species current (`tests/tier1/test_qoi.py`); the wall is
sized at the larger salt (NUM-30: `tests/tier1/test_mesh_sizing.py`). VER-95 (`tests/tier2/test_reversal_potential.py`):
`E_rev` at 1 and 3 M sits 3.331 × 10⁻⁴ of the junction's share from Planck's value against 10⁻³, the residual
shrinking with salt. No stored key moves. Live: a run with unequal reservoirs reports no `conductance_S`; the electrodes take
concentrations for activities.

Drafted on 4 December 2026 on the code at `d76c20f`, under `/np-carry`, by Opus
5.5 at xhigh effort; D1 and D4 moved to the author's answers, and D5 and the plan finished, the same day by Opus 5.5
at high effort. It inherits WP7.08's cylinder case and WP7.09's `restore_rung`.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** Each reservoir can hold its own salt concentration, as an experiment with 1 M on one side
and 0.15 M on the other does. It is a setting, off unless chosen, recorded as a step outside the validated
model. The voltage is applied between silver-chloride electrodes, as in the laboratory. The program can then
report the reversal potential, the voltage at which no current flows: searched on one run, or read from a
voltage sweep's table, and the pore's conductance as the slope of current against voltage. Its physics is
written into the specification first. A check against the textbook value for an uncharged pore catches a wrong
sign or a swapped reservoir.

**Cost.** One carried session, three to five agent hours; your touches are four answers and two merges. No
stored number moves. The reversal potential costs three to ten more solves of a run, the slope two.

**What could go wrong.** The textbook value holds only where the charged layer at the walls is thin: at 1 M
the program sits three parts in ten thousand of the junction's share from it, a gap the check shows
shrinking with salt. A step of the solver's climb could drop the second concentration: a test compares the
climb with a direct solve. The electrodes' potentials use concentrations, not activities, a few millivolts
at molar salt; a paper that subtracts them differs by their whole share.

**Your call.** The plan's merge. You ruled silver-chloride electrodes, both ways to the reversal potential, and
the slope at the run's voltage.

## Execution brief

**Scope.** FR-48 (§8.2.53 BC21): a bulk concentration for each reservoir, a switch away from the validated
default, off; its boundary conditions written into §4 first (§8.2.18 T6); the reversal
potential and the slope conductance as quantities; VER-95, a Tier 2 benchmark against Planck's closed form. No
stored key moves.

**Dependencies.** WP7.09, merged at `d76c20f`. No other stream is open.

**Pointers.** FR-23; FR-25; FR-48; PHY-09; PHY-22's NOTE; NUM-09; NUM-18; NUM-24; NUM-26; NUM-27; NUM-30;
§5.3.1; §5.3.3; VER-17; VER-24; VER-62; VER-71. The plan's commit amends §4.1.2, PHY-09, NUM-18, NUM-26's NOTE,
NUM-27, §5.3.1, FR-48's Appendix A row and the Tier 2 table (VER-95).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The reservoirs' conditions | `c_i = c_i,cis` on `Γ_w,c` and `c_i = c_i,trans` on `Γ_w,t`, `σ·n = 0`. The bias is set between Ag/AgCl electrodes: `φ_trans − φ_cis` on the boundaries is the cis-referenced bias plus `V_T ln(c_Cl,trans/c_Cl,cis)`, concentrations for activities, added on the driven side, `+` on trans, `−` on cis. Refused beside the key: an electrolyte with no species `Cl-` | BC21. Ruled by the author, RUL-7.10-1: "Each its own salt, silver-chloride electrodes" |
| D2. The key | `electrolyte.trans_concentration_M`, none by default: both reservoirs at `concentration_M`, which stays cis's and NUM-09's scale. Set, it is a deviation (FR-25) and enters the case hash and the solve key; unset, neither. Refused: not positive and finite; equal to `concentration_M` (PHY-22's NOTE); beside `pb`, `pb-linear` and `poisson`, which leave it unread | BC21 rules a switch, off. Decided by the plan |
| D3. The ladder | Stage 5 ends, where the reservoirs differ, with `concentration_steps` rungs `5-ramp-trans-<f>` of the classical `pnp` at the build salt, trans held at `r^f`, `r = c_trans/c_cis`; every later rung holds `r`, so stage 9 scales both reservoirs. `continuation: none`, a warm-started member and `restore_rung` hold it through `single_rung` and the ladder's top. NUM-18 amended | A ladder refusing it leaves a charged pore a cold solve alone. Decided by the plan |
| D4. The reversal potential | Both. `reversal_potential`, on one run: from the solved state, a secant search over the cis-referenced bias, steps capped at 25 mV, regula falsi once bracketed, to `|ΔV| ≤ rtol · V_T` (NUM-16), at most 20 solves; `reversal_potential_V`, `electrode_offset_V` (D1's term) and `reversal_search` recorded. `reversal_crossing`, a sweep's: on each line of members that differ only in `bias_V`, each sign change of `current_A` between adjacent recorded biases interpolated linearly, into the dataset's `reversal`; refused on one run as `rectification` is, and on a sweep with no line of two biases. Each refused beside equal reservoirs | Ruled by the author, RUL-7.10-2: "Both"; its two words are the plan's |
| D5. The quantities | Where the reservoirs differ: NUM-26's check runs at zero bias too, against the larger of `|I|` and the largest species current; `t₊` is reported there; `conductance_S` is none, the current at zero bias not being zero. `slope_conductance`, on request on any run: `G_d = (I(V + δ) − I(V − δ))/(2δ)`, `δ` = 1 mV, of the cis-referenced bias and the recorded current, two warm solves; `slope_conductance_S` and `slope_step_V` recorded. NUM-27's table and NOTE amended. Equal reservoirs keep today's code path | Relative to a vanishing total, two right routes disagree by order one (Grounding). Ruled by the author, RUL-7.10-3: "The slope at the run's voltage"; `δ` decided by the plan (NUM-27's NOTE) |
| D6. VER-95 | `E_rev = −(1 + t) V_T ln(c_trans/c_cis)`: Planck's junction `−t V_T ln r`, `t = (D₊⁰ − D₋⁰)/(D₊⁰ + D₋⁰)`, and the electrodes' `−V_T ln r` (D1), through the case path: VER-17's pore, classical `pnp`, `continuation: none`. Cis 1 M, trans 3 M within 10⁻³ of the junction's `|t V_T ln r|`; the deviation at 0.3 and 0.9 M over that at 1 and 3 M within [2.5, 4.0]; `ground: trans` within twice the search's tolerance; the crossing of biases −30, −20 and −10 mV within twice linear interpolation's bound, `|I₁ − 2I₂ + I₃| / (8|I′|)`, plus the search's tolerance | The residual is the double layer's, `O(λ_D²)`, measured; the electrodes' term is exact boundary data, so the tolerance sits on the junction's. Decided by the plan |
| D7. The mesh | `auto`'s wall and NUM-30's ratio read the larger reservoir's λ_D; `WALL_SIZE_PATHS` gains the key | The finer layer sets the wall (§5.3.1's NOTE). Decided by the plan |
| D8. The records | The clauses the Pointers name; the case-file and outputs guides; a knowledge concept on Planck's limit and the measured residual; `changelog.d/wp7.10.md` | T6; outside the test scope (§8.2.13 N1). Decided by the plan |

### Grounding

Each fact is read on `d76c20f`; the prototypes ran there.

**D1.**

- `physics/coupled_model.py:CoupledModel.solve` takes `concentration_values`, each species' essential data in the
  scale's units, `DIRICHLET_BULK` (1) by default; `_apply_essential` sets it on
  `boundaries.concentration_boundary(name)`, `cis|trans`, as `ln` on the log branch. A
  `mesh.BoundaryCF({"cis": 1, "trans": r})` per species gives two reservoirs: the kernel needs no change.
- `CoupledModel.boundary_conditions` writes `c_i = c_bulk` on both; `physics/registry.py:role_conditions` reads
  it for the workbench.
- `materials/electrolyte.py:IonSpecies.mobility_0` is `diffusivity_0 / V_T`.
- `default_ladder`'s `_potential(bias)` is `BoundaryCF({ground: 0, driven: bias / V_T})`, `driven` the other of
  `ELECTRODES`; `solve/state.py:single_rung` builds the same by hand. Under `ground: trans` the driven side is cis
  and the cis-referenced bias `−bias_V` (NUM-24's NOTE), so D1's term enters as `+ln r` on trans and `−ln r` on cis.
- `io/case.py:Species` holds `name` and `z`; `data/corrections/willems2020_nacl.yaml` and `io/defaults.py` name
  `Na+` and `Cl-`. One key scales every species, so `c_Cl,trans/c_Cl,cis` is `r`.

**D2.**

- `io/case.py:Electrolyte.concentration_M` is a float; `pipeline/checks.py:check_operating_point` refuses a
  non-finite or non-positive one; `pipeline/case.py:resolve` copies it to `ResolvedCase.concentration_M`, every
  model's scale (`physics/coefficients.py:mesh_unit_scales`).
- `io/resolved.py:ResolvedCase.provenance` names `wall_charge_C_m2` only when non-zero; `solve_provenance` keys
  the solve. `io/artefact.py:CaseArtefact` deletes `log_variables` and `density_continuity` while off.
- `io/defaults.py:SWITCH_PATHS` lists floats by hand; `deviations` compares each with `VALIDATED_DEFAULT_CASE`.
  `tests/tier1/test_manifest.py::test_ver24_a_moved_wall_distance_cap_is_recorded_as_a_deviation` is the test to
  copy.
- `physics/registry.py`'s `pb`, `pb-linear` and `poisson` declarations take `unread=`;
  `pipeline/checks.py:_check_unread` refuses an unread leaf off its default, naming it. VER-71's `SOLVE_PROBES`
  and `UNREAD` (`tests/tier1/test_case_leaves.py`) list each solve leaf; its `fingerprint` reads the rungs, the
  residual on a fixed state and the potential's essential data, so a concentration set on a single rung reads
  as inert until it reads the concentrations' too: each base sets `continuation: none`.
- `io/models.py:OWNERS` gives `electrolyte` to the physics model. `validation/case_leaves.py`,
  `gui/web/tools.py:FIELDS` (an optional number takes `hint=`, as `numerics.mesh.maxh_nm`) and
  `gui/web/screens.py`'s `electrolyte` tool each list the leaf.

**D3.**

- `solve/continuation.py:default_ladder`: `_potential(bias)` builds the electrodes' `BoundaryCF`; stage 5's
  `bias_schedule(bias_V)` is empty at zero bias; stages 6 to 9 solve at `_potential(bias_V)`; stage 9 rebuilds
  each model at `salt`, the scale, so a nondimensional trans value `r` holds the ratio.
- `solve/state.py:ladder` passes the resolved case to `default_ladder`; `single_rung` builds `potential_values`
  alone; `restore_rung` takes `ladder(...)[-1]`; `solve/stage.py:SolveStage.run` keeps `rungs[-1:]` on a warm
  start. `SOLVE_ONLY_KEYWORDS` holds `concentration_values`, so the stored descriptor does not move.
- Prototyped on `tests/tier2/test_ladder.py`'s `PORE` at −0.02 C/m², 0.5 M cis and 0.1 M trans, 30 mV, ending
  at `pnp-ns`: 15 rungs in 1.1 s; `I` = 1.2815276315 × 10⁻¹⁰ A, a cold solve of the top rung the same to
  round-off; equal reservoirs give 2.647 × 10⁻¹⁰ A.

**D4.**

- `post/outputs.py:Extraction` holds the solution, measures, mesh data, the cis-referenced `bias_V`, the band
  and the quantities: nothing to solve with. An `Output` with an extractor states its `keys`; `rectification`'s
  `refusal` is the pattern for a word one run cannot give.
- `post/stage.py:QoIStage.run` calls `solve/state.py:restore`, which drops `restore_rung`'s rung.
  `SolveStage._instrumented` adds `settings=resolved.newton` and `solver=resolved.linear_solver` to each rung.
  `post → solve` is an edge of `modularity-layering.yaml`.
- `core/quantities.py:unit_of` reads `_V`; `io/runs.py:RunRecord.quantities` is open, so no schema moves;
  `gui/web/study_tools.py:RECORD_KINDS` lists a potential in Runs.
- Prototyped: from 0 V and 10 mV the secant reaches 10⁻⁹ V in 5 solves, 0.9 s on VER-17's mesh.
- `sweep/plan.py:_member` drops `RECTIFICATION` from each member's `outputs`; `_pairs` keys members by the resolved
  document without `bias_V`, which also gives D4's lines; `build_plan` refuses `rectification` with no pair.
  `sweep/collect.py:_rectification` reads `current_A` and the cis-referenced `bias_V` from each member's record, and
  `collect` writes `rectification` and `rectification_notes` into the dataset; `SWEEP_SCHEMA` is checked equal on
  read, and the summary's keys are open. `api/session.py:Session.sweep` returns `result.dataset.summary`.

**D5.**

- `post/qoi.py:extract` sets `equilibrium = bias_V == 0.0`: no route check, `t₊` and `G` none. `G` is
  `conductance`, `I/V_bias`, under `current`'s `_CURRENT_KEYS`; `core/quantities.py:UNITS` reads `_S` as siemens.
  `RouteAgreement.relative_difference` divides by the larger total; `_check_species_routes` by `|Σ I_i|`.
- Measured at `E_rev`, 1 and 3 M: the species currents ±2.416 × 10⁻¹⁰ A; the total 5 × 10⁻²⁶ A by the
  indicator and 6 × 10⁻²¹ A by the reaction flux, 2 × 10⁻¹¹ of the species current apart.

**D6.**

- `tests/tier2/test_access_conductance.py` holds VER-17's pore, `maxh_nm` `R/12` and 0.5 nm on the wall.
  `tests/tier1/test_session.py::test_fr24_session_sweep_warm_starts_each_member_from_its_neighbour` builds a
  classical `pnp` cylinder through `Case.cylinder(...).with_(...)` and `Session(..., write=False)`;
  `pipeline/run.py:RunResult.quantities` reads the record.
- Measured, `E_rev` against Planck, relative, the membrane at VER-17's `ε` 2 (item 7's case path takes the parameter
  file's 3.2; its Outcome): 1 and 3 M, −3.011 × 10⁻⁴; 0.3 and 0.9 M, −9.819 × 10⁻⁴; 0.1 and 0.3
  M, −2.744 × 10⁻³ (ratios 3.26 and 2.79; λ_D² predicts 3.33 and 3); 0.1 and 1 M, −8.6 × 10⁻³. 0.25 nm on the wall
  with `R` 100 nm moves the first by 6 × 10⁻⁶; a membrane at `ε` 10⁻³ gives −2.47 × 10⁻⁴. `ground: trans` repeats
  it to 10⁻¹²; the mirror, 3 and 1 M, differs by 1.2 × 10⁻⁵, the mesh's asymmetry.
- 1 M beside 10 M is refused by the packing gate (`Φ` = 1.51).

**D7.**

- `mesh/sizing.py:resolve_wall_size` sizes `auto` at `case_debye_length_nm`, from `ionic_strength_M(document)`,
  or at `wall_for_concentration_M`; `corrected_debye_ratio` and `run_debye_record` read the case's
  concentration. `sweep/plan.py:WALL_SIZE_PATHS` names the paths that move the wall.

**D8.**

- FR-48's Appendix A row names no test; VER-94 is the last identifier.
  `knowledge/02-electrokinetics-background/06-selectivity-transport-number-reversal.md` says the reversal
  potential is not the simulated quantity. `post/export.py`'s `bulk_mol_m3` is cis's.

### Implementation details

**Item 1, the key.** `Electrolyte.trans_concentration_M: float | None = Field(default=None, gt=0.0,
allow_inf_nan=False)`. `CaseArtefact` deletes it while none. `ResolvedCase.trans_concentration_M`, copied by
`resolve`, named in `provenance` when set, and `reservoir_ratio`, `trans / concentration_M` or none.
`SWITCH_PATHS` gains the path by hand. `check_operating_point` refuses it equal to `concentration_M`, naming both,
and beside `electrolyte.species` with no `Cl-`, naming the species and the electrodes.
The three declarations' `unread` gain it. `mesh/sizing.py`: `reservoir_concentration_M(document)`, the larger of
the two, read by `ionic_strength_M`'s default and by `corrected_debye_ratio` and `run_debye_record`;
`WALL_SIZE_PATHS` gains the path. Rows: `case_leaves.py` as `concentration_M`'s; `FIELDS` `Field("Trans
concentration", "number", unit="M", hint="the cis value")`; the `electrolyte` tool after `concentration_M`. VER-71
gains the probe `0.5`, the three models' `UNREAD` entry, and each species' essential data in `fingerprint`.

**Item 2, the boundary data.** `solve/continuation.py:reservoir_values(species, mesh, ratio) -> dict[str,
Expression]`, one `BoundaryCF({"cis": 1.0, "trans": ratio})` per species. `default_ladder(..., reservoir_ratio:
float | None = None)`: after stage 5, for each `f` of `ramp_schedule(concentration_steps)`, a `reference` rung
`5-ramp-trans-{f:.2f}` at `_potential(bias_V, ratio**f)` with `reservoir_values(..., ratio**f)`; every rung after
them adds `concentration_values` and takes `_potential(bias_V, ratio)`. `electrode_potential(mesh, *, ground,
bias_V, ratio, thermal_V) -> Expression`, beside it, is `BoundaryCF({ground: 0, driven: bias_V / thermal_V + s ln
ratio})`, `s` `+1` where trans is driven and `−1` where cis is; `_potential`, `single_rung` and item 4's `solve_at`
each call it. `ladder` passes `resolved.reservoir_ratio`; `single_rung` adds the values where the declaration
solves transport, since `pb` refuses an unknown keyword. `boundary_conditions` writes `c_i =
c_i,cis` and `c_i = c_i,trans`, and `physics/terms.py`'s table gains both with their LaTeX; the potential's texts
stay, since `role_conditions` swaps them under `ground: trans` and the term's sign would not follow.

**Item 3, the quantities.** `extract(..., equal_reservoirs: bool = True)`: `equilibrium = bias_V == 0.0 and
equal_reservoirs`; with `equal_reservoirs` false, `G` is none and `RouteAgreement` and
`_check_species_routes` take `scale_A = max(|I|, max_i |I_i|)`, `RouteAgreement.summary` naming it only when set.
`QoIStage.run` passes `resolved.reservoir_ratio is None`.

**Item 4, the search and the slope.** `post/reversal.py:find_zero(current, start_V, start_A, *,
first_step_V=0.01, cap_V=0.025, tolerance_V, max_solves=20) -> Search(biases_V, currents_A)`: step `−sign(I)` by the first step; then the secant,
capped; once a sign change brackets the zero, regula falsi with the Illinois halving; stop when a step is within
`tolerance_V`; refuse, naming the iterates, a current that does not rise with the bias or a search that ends
unconverged. `Extraction` gains `solve_at: Callable[[float, ModelSolution], ModelSolution] | None = None`, which
`QoIStage.run` builds from `restore_rung`'s rung: `run_ladder` of that rung, its potential at the case-referenced
bias (`V` under `ground: cis`, `−V` under `trans`) through `electrode_potential` at the case's ratio, with the
case's `settings` and `solver` and a cancel check in `on_rung`. The extractor: `tolerance_V = rtol × thermal_voltage(T)`, `rtol` the case's `numerics.nonlinear.rtol`,
which `solve_at` carries; each iterate's current is `total_current(indicator_currents(...))` with the
stabilisation currents, on the band's indicator; the last iterate's routes are checked under D5's scale.
Registered as `reversal_potential`, `needs={"transport"}`, `keys={"reversal_potential_V", "electrode_offset_V",
"reversal_search"}`, `electrode_offset_V` `V_T ln r`. The slope: `post/reversal.py:SLOPE_STEP_V = 1e-3` and
`central_slope(current, bias_V, step_V) -> float`, `(current(bias_V + step_V) − current(bias_V − step_V)) / (2
step_V)`, `current` the search's; registered as `slope_conductance`, `needs={"transport"}`,
`keys={"slope_conductance_S", "slope_step_V"}`, the extractor checking each solve's routes as the search's last
iterate. `QoIStage.run` builds `solve_at` where `outputs` names either word, none otherwise. `outputs:` naming
`reversal_potential` or `reversal_crossing` beside no `trans_concentration_M` is refused in `pipeline/checks.py`.

**Item 5, the crossing.** `post/outputs.py` registers `reversal_crossing` with `refusal=` as `rectification`'s.
`sweep/plan.py`: `REVERSAL_CROSSING`; `_lines(points, resolved) -> tuple[tuple[int, ...], ...]`, `_pairs`'s grouping
factored out, each line's indices in increasing `bias_V`, only lines of two or more; `SweepPlan.crossing: bool` and
`lines`, written by `document_record` and read by `read_plan` only when `crossing`, so no stored plan moves; `_member`
drops both words; `build_plan` refuses `crossing` with no line, naming the axes. `sweep/collect.py:_crossings(plan,
rows)`: on each line, adjacent members `a`, `b` with `I_a I_b ≤ 0`, both `ok`, give `{"line": [indices], "between":
[a, b], "bias_V": V_a − I_a (V_b − V_a)/(I_b − I_a)}`, a zero current its own bias; a line with none, a failed member
or equal currents a note. `collect` writes `reversal` and `reversal_notes` only when `crossing`.

**Item 7, the benchmark.** `tests/tier2/test_reversal_potential.py`: `Case.cylinder(concentration_M=c, bias_V=0.0,
pore_radius_nm=2.0, membrane_thickness_nm=13.0, reservoir_radius_nm=50.0, maxh_nm=50/12, wall_h_nm=0.5,
outputs=("current", "reversal_potential"))` with `test_session.py`'s classical `pnp` edits and
`electrolyte.trans_concentration_M`; Planck's `t` from `Electrolyte.from_parameter_file()`'s `diffusivity_0`.
The crossing: `Session(tmp_path, write=False).sweep(case, axis="bias_V", values=[-0.03, -0.02, -0.01],
check_meshes=False)` at 1 and 3 M with `outputs=("current", "reversal_crossing")`, read from
`result.dataset.summary["reversal"]`, against the search at the same salts: the bound's `I₁`, `I₂`, `I₃` the three
members' currents and `I′` the slope between the two that bracket the crossing. The slope: the run at
`bias_V=-0.02` with `slope_conductance` added, and at `0.02` under `ground: trans`, each against
`sweep(..., values=[-0.021, -0.02, -0.019])`'s `(I₃ − I₁)/0.002`, at 1 and 3 M.

### Work items

- [x] 1. `src/nanopnp/io/case.py`, `io/artefact.py`, `io/resolved.py`, `io/defaults.py`, `pipeline/case.py`,
  `pipeline/checks.py`, `physics/registry.py`, `mesh/sizing.py`, `sweep/plan.py`, `validation/case_leaves.py`,
  `gui/web/tools.py`, `gui/web/screens.py`: the key (D2, D7); done when `tests/tier1/test_manifest.py`,
  `test_case_leaves.py` and `test_mesh_sizing.py` pass. **Executor:** main
- [x] 2. `solve/continuation.py`, `solve/state.py`, `physics/coupled_model.py`, `physics/terms.py`: the boundary data (D1, D3); done
  when `tests/tier2/test_ladder.py` passes. **Executor:** main

  > **Outcome — the climb and a cold solve agree; the Grounding's prototype had ideal electrodes.** On D3's
  > prototype case, 0.5 and 0.1 M, 30 mV, ending at `pnp-ns` with two-step ramps: 13 rungs in 0.94 s and
  > `I` = −5.2908175465 × 10⁻¹¹ A by the reaction flux, a cold solve of the top rung the same to 10⁻¹⁰; equal
  > reservoirs give 2.6473743921 × 10⁻¹⁰ A
  > (`test_num18_a_ladder_to_unequal_reservoirs_ends_where_a_cold_solve_of_its_top_does`). The Grounding's
  > 1.2815 × 10⁻¹⁰ A is the same climb without D1's term, `V_T ln 0.2` = −41.3 mV: with it dropped the build
  > gives 1.28152805 × 10⁻¹⁰ A. `pipeline/reservoirs.py` holds the reservoirs' checks, which keeps
  > `pipeline/checks.py` within MOD-13's bound.
- [x] 3. `post/qoi.py`, `post/stage.py`: the quantities (D5); done when `tests/tier1/test_qoi.py` and
  `test_qoi_stage.py` pass. **Executor:** main
- [x] 4. `post/reversal.py`, `post/outputs.py`, `post/stage.py`, `pipeline/checks.py`: the search and the slope (D4, D5); done when
  `tests/tier1/test_reversal_search.py` passes. **Executor:** main

  > **Outcome — the search converges in four solves on VER-95's case.** At 1 and 3 M from 0 V: −0.0223749 V in 4
  > solves, 1.4 s with the run; under `ground: trans` the same; `G_d` at −20 mV, 1.7892828 × 10⁻⁸ S, the same under
  > `ground: trans` at +20 mV to 2 × 10⁻¹⁵. On the closed-form cubic of `test_reversal_search.py` the search takes 7
  > solves from 0 V and 18 from 200 mV, within D4's 20: nine capped steps to cross 220 mV.
- [x] 5. `post/outputs.py`, `sweep/plan.py`, `sweep/collect.py`: the crossing (D4); done when
  `tests/tier1/test_sweep_plan.py` and `test_reversal_search.py` pass. **Executor:** main
- [x] 6. Compaction checkpoint. **Executor:** main
- [x] 7. `tests/tier2/test_reversal_potential.py`: VER-95 (D6); done when it passes and its numbers are in this
  plan's Outcome. **Executor:** main

  > **Outcome — VER-95 passes with each margin the plan set; the case path's membrane moves (a) to −3.331 × 10⁻⁴.**
  > Through `Session.run`, D6's mesh, classical `pnp`, `continuation: none`, no stabilisation: (a) `E_rev` at 1 and
  > 3 M −0.0223749314 V in 4 solves, Planck's −0.0223729818 V, the junction's share +0.0058532014 V
  > (`V_T` = 0.0256926 V, `t` from `diffusivity_0`), the deviation −3.331 × 10⁻⁴ of the junction's against 10⁻³;
  > the search's tolerance 2.569 × 10⁻⁸ V. (b) At 0.3 and 0.9 M −0.0223793089 V, −1.081 × 10⁻³; the ratio 3.245
  > in [2.5, 4.0]; at 0.1 and 0.3 M −3.006 × 10⁻³, the ratio 2.78. (c) `ground: trans`: the same to the last bit.
  > (d) The crossing of −30, −20 and −10 mV, −0.0223748760 V, 5.5 × 10⁻⁸ V from the search, against interpolation's
  > bound 9.6 × 10⁻⁸ V. (e) `G_d` at −20 mV 1.789282764981 × 10⁻⁸ S under either ground, the sweep's
  > 1.789282764982 × 10⁻⁸ S: 6 × 10⁻¹³ apart against 10⁻⁶. Six tests in 6.7 s. The Grounding's −3.011 × 10⁻⁴ was
  > VER-17's membrane at `ε` 2, reproduced here as −3.0107 × 10⁻⁴; `Case.cylinder` takes the parameter file's 3.2, which gives
  > −3.331 × 10⁻⁴. VER-95's NOTE now states the case path's figures.
- [x] 8. `docs/guide/case-files.md`, `docs/guide/outputs.md`, `changelog.d/wp7.10.md`: the guides (D8); done
  when the code and review say so and `uv run just docs` passes. **Executor:** general-purpose on Sonnet, high
  effort
- [x] 9. A concept in `knowledge/02-electrokinetics-background/` and `knowledge/log.d/`: Planck's limit, the
  electrodes' term and the measured residual, `[tested: test_ver95_…]` (D8); done when the code and review say so.
  **Executor:** main

  > **Outcome — the review, [wp7.10](../../code_reviews/wp7.10.md): 12 findings, 9 fixed, 3 left.** Fixed: a total
  > current of exactly zero gives a `null` transport number instead of raising, which the search's last iterate needs;
  > the crossing no longer reports an exact zero twice; a sweep asking for `reversal_crossing` without `current` is
  > refused at plan time; the guide and changelog say the search reaches about 0.4 V from `E_rev`; stale docstrings,
  > identifiers in prose and a number in a concept's title are corrected; two tests' imports are hoisted and one test
  > assertion outside the test scope is dropped. The author pulled in the three items the review left: REV-7.10-1,
  > the field figures draw trans against its own bulk (V16 amended); REV-7.10-2, `rectification` without `current`
  > is refused at plan time (§5.3.1's NOTE); REV-7.10-3, `t₊` is `null` where the total is at most 10⁻³ of the summed
  > species currents (NUM-27's NOTE and RUL-7.10-3 amended). Cost of the package, plan, implement and ship, `usage.py --label carry`:
  > 1 session, 18 sub-agents, 3.7 agent hours, 8 touches; claude-opus-5-5 0.53 M out, 102 M cached, claude-sonnet-5-5
  > 0.03 M out, 2 M cached; the In brief estimated three to five agent hours.

### Verification

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier2/test_reversal_potential.py` | 2 | VER-95; FR-48; NUM-27 | Planck's junction and the electrodes' term, `−(1 + t) V_T ln r`; the slope, a sweep's members at `V ± δ` | 10⁻³ of `|t V_T ln r|` at 1 and 3 M; the ratio in [2.5, 4.0]; `ground: trans` within twice the search's tolerance; the crossing within twice interpolation's bound plus that tolerance (D6); the slope within 10⁻⁶ under either ground (NUM-27's NOTE) |
| `tests/tier2/test_ladder.py` | 2 | NUM-18; FR-48 | the top rung solved cold | 10⁻⁸ on `I`; equal reservoirs at least 10 % away |
| `tests/tier1/test_reversal_search.py` | 1 | NUM-27 | the zero of a monotone cubic `I(V)`, and its slope `I′ + δ²I‴/6`; member records on a line `I = G(V − V*)` | `|V − V*|` within the tolerance; a falling current refused; the slope and the crossing exact to round-off |
| `tests/tier1/test_sweep_plan.py` | 1 | FR-24 | a bias axis beside another | `lines` group by the other axis; no line refused; the members ask neither word |
| `tests/tier1/test_qoi.py` | 1 | NUM-26 | opposite species currents, total near zero | routes 10⁻⁶ of the species current apart pass; 10⁻² apart fail |
| `tests/tier1/test_manifest.py` | 1 | VER-24; FR-25 | `deviations` | set: one deviation; unset: no hash moves |
| `tests/tier1/test_mesh_sizing.py` | 1 | NUM-30 | λ_D at the larger | exact |

Each runs by `uv run pytest <file>`; VER-62's walks run unchanged at the land.

### Out of scope

Measured reversal potentials beside the computed: after version 1 (GU-19), the paper's comparison Phase 12's.
A salt or a pressure differing between the reservoirs: not FR-48's. The rebuilt workbench's field: Phase 8. A
permeability ratio from `E_rev` by GHK: a formula of the user's.

### Open questions

None: the author ruled D1, D4 and D5 (RUL-7.10-1 to RUL-7.10-3).
