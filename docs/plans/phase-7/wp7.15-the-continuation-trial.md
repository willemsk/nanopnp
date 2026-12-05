# WP7.15 — The continuation trial

**Status: planned, not started; a draft, its two marked decisions with the author.**
Drafted on 5 December 2026, on `a79bc43`, under `/np-carry`, by Fable 5.2 at high effort. It inherits NUM-18's
ladder, WP7.01's re-pin procedure and WP7.09's algorithm revision.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

*Draft: the In brief, the implementation details, the work items, the verification rows and the amendments are
written on the author's rulings. No climb of the trial's path has been run.*

## Execution brief

**Scope.** REV-283 (§8.2.53 BC24): a second path to the same operating point, which sweeps the salt in the
classical model and switches the corrections on at the target concentration, tried at the corners of FR-17's
envelope against two marks registered here, with the log branch climbed beside it. A full pass amends NUM-18,
adopts the path and re-pins the stored walks that ride it; any miss leaves NUM-18 as it is.

**Dependencies.** WP7.14, merged at `a79bc43`. No other stream's package.

**Pointers.** NUM-18 and its NOTEs; NUM-16; NUM-02; NUM-30; FR-17; FR-24's NOTE; PHY-05; PHY-06; VER-62; VER-80;
RSK-01; §8.2.7 G10; §8.2.53 BC24; RUL-P7.1-3; RUL-P7.1-8; RUL-7.01-4; REV-283; GU-22; GU-23.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The trial's path | Stages 1 to 6 as NUM-18 has them, at the build salt, 0.05 M. Then the salt sweep, its geometric rungs unchanged, on the classical flow model; then the corrections without the steric term; then the steric term, both at the target salt. `default_ladder` builds it under a keyword, `corrections_at="target"`; the default, `"build"`, is NUM-18's ladder, and no case key reaches the keyword. The last rung's model is today's last rung's | NUM-18's trial NOTE states the path, and its first NOTE that the ladder is a fixed path, not a configuration. Decided by the plan |
| D2. The corners | 0.005 and 5 M at −200 and +200 mV, every correction on, the ladder's default steps. **The tube:** `test_envelope.py`'s 2 nm × 13 nm pore at wall charges of −0.02 and −0.05 C/m², its first wall layer `min(0.035 nm, λ_D/5)`: eight corners. **The protein pore:** example 07's case as shipped, at the four points, through `Session`: four corners | BC24 names FR-17's envelope and no pore; the repository holds no charged ClyA. **The author's** (question 1; the recommendation is this row) |
| D3. Mark 1: every corner converges | A climb *converges* when it returns: every rung met NUM-16's test and no gate refused. The trial's path converges at each of the tube's eight corners, and on the protein pore at each corner where NUM-18's ladder does. NUM-18's ladder is climbed at every corner too and recorded beside it: the rungs, the iterations, the smallest damping, the seconds, the five quantities and the two routes' agreement. A corner NUM-18's ladder fails is a review item, whatever the trial's path does there | BC24's first mark, on the path tried. The record of today's ladder is what a reader compares with. Decided by the plan |
| D4. Mark 2: no stored number moves beyond Newton's stopping tolerance | With the trial's path the default, in the reference environment, each scalar the golden holds for a walk that rides the ladder lies within 10⁻⁶ relative of its pin, on the reference mesh deployed again: VER-62's `example-01`, `example-02-classical`, `example-02-epnpns`, `example-03-charged` and `example-07`, and VER-80's `guard-reference` and `guard-supg`, their stabilisation currents among them. The seven walks of a single rung hold their pins to 10⁻⁸, untouched. Before the change every walk holds its pin to 10⁻⁸ on the same machine. The fold applies the bound | BC24's second mark; NUM-16's relative tolerance is 10⁻⁶. BC24 names VER-62's walks, and VER-80's two ride the ladder in the same file, re-pinned only by ruling (G10). **The author's** (question 2; the recommendation is this row) |
| D5. The log branch | Each tube corner is climbed a third time: the trial's path with every transport rung on NUM-02's log branch. Recorded beside the two: whether it converges, its iterations and damping, and each quantity's difference from the primitive climb. It is no mark, moves no default and leaves GU-23 at "keep" | BC24: "compares the log branch in the same runs". A deviation becomes a default only when verified against the reference (`.claude/rules/physics-numerics.md`). Decided by the plan |
| D6. The outcome | Mark 1 is judged first, from the records; mark 2 is run only when it passes. **A full pass** adopts in one commit: NUM-18's list reads 7 the salt sweep, 8 the corrections, 9 the steric term, and its NOTEs follow; `default_ladder` keeps the new path alone, its rungs `7-salt-…`, `8-corrections` and `9-steric`; the solve's algorithm revision is 3, so each stored solve is computed again once; the seven walks are re-pinned, each on its one mesh of the reference environment, and macOS's and Windows's records are folded from their first run on `main`. **Any miss** deletes the keyword and its path; NUM-18 stands and its NOTE states the miss. Either way REV-283 is `fixed`, the corner table is this plan's Outcome and a knowledge note, and the trial's test file goes: the tube's four corners at −0.05 C/m² stay as one `slow` test on the ladder shipped, where it converges at each | BC24: adopted with no further ruling, NUM-18 standing on any miss, which is a ruled fallback (RUL-P7.1-8). WP7.01's D9 for the platforms' records. Decided by the plan |
| D7. Lanes | Serial | The two items no other reads, the path's keyword and the fold's bound, are about 40 and 30 minutes: serial about 70, lanes about 58, a saving under 30 minutes. The corner runs and the walks are `RUN` hand-backs, which no lane makes (*Can it be split*, point 5). Ruled by the author, "Lanes where they pay" (RUL-p722-1), and decided by the plan |

### Grounding

Each fact is read on `a79bc43`. Nothing was run: the times are earlier packages' measurements, and the estimates
say so.

**D1.**

- `solve/continuation.py:default_ladder` builds, in order: `1-pb-linear` and `2-pb`; `3-equilibrium-pnp` on
  `reference = _coupled("pnp", classical, flow=False, salt=build_M)`; `4-ramp-charge-<f>` over
  `ramp_schedule(charge_steps)`, only where a charge is given; `5-ramp-bias-…`; `5-ramp-trans-<f>` where
  `reservoir_ratio` is set; from `physics_stages`, `6-flow` (`pnp-ns`, `classical`), `7-corrections` (`epnp-ns`,
  `without_steric`) and `8-steric` (`epnp-ns`, `corrected`), all at `build_M`, the last two only when
  `corrections_active`; then, where `start_concentration_M is not None and not math.isclose(build_M,
  concentration_M)`, `9-salt-<c>M` over `ramp_schedule(concentration_steps)` at `build_M * ratio**fraction`, on
  `_coupled(target_name, target_switches, flow=True, salt=salt)`. So six rungs carry the corrections today, and
  two on the trial's path.
- `LADDER_START_CONCENTRATION_M` is 0.05; `charge_steps` and `concentration_steps` default to 4.
- It is the default path: `solve/state.py:ladder` calls it for every case but `continuation: none`, passing
  neither step count nor `start_concentration_M`. `solve/stage.py:SolveStage.run` solves `ladder(…)`, and
  `rungs[-1:]` from a neighbour's state; `solve/state.py:load_initial` and `restore_rung` take `ladder(…)[-1]`
  as the target's operator. The last rung therefore stays the case's model at the case's salt, built by the same
  expression, `build_M * ratio**fraction` at fraction 1.
- Variants. A `pnp-ns` target builds no stage 7 or 8 today: its path is the trial's already, and only its salt
  rungs' names change. A target at the build salt, or `start_concentration_M=None`, builds no salt rung: the
  corrections' two rungs follow `6-flow` on both paths. With `reservoir_ratio`, every rung from stage 6 takes
  `_reservoirs()` and `_potential(bias_V, reservoir_ratio)`. `_wall(model)` hands `wall_distance_nm` to a model
  that reads it.
- A rung's `name` and `stage` go into the Newton history (`solve/stage.py:SolveStage._instrumented`) and the
  ladder's summary (`RungResult.summary`), and `gui/web/runs.py` shows them. Nothing compares them, and
  `solve/state.py:_descriptor` holds neither.
- The tests that name a late stage or rung: `tests/tier1/test_continuation.py` (stages 7, 8 and 9, in six
  tests); `tests/tier1/test_model_interface.py:RUNG_HASHES` with `_SALT`, each rung's name and its model's
  digest less `scales`, for `epnp-ns` and `pnp-ns`;
  `tests/tier2/test_ladder.py::test_num18_a_ladder_to_unequal_reservoirs_ends_where_a_cold_solve_of_its_top_does`
  (`top.stage == 9`). `SOLVE_HASHES` in the second pins the solve's key, which holds
  `io/resolved.py:SOLVE_ALGORITHM_REVISION`, 2 since WP7.09.
- `pipeline/checks.py:_check_ladder_can_honour` says "the flow on from stage 6", true of both paths.

**D2.**

- FR-17's envelope is 0.005 to 5 M and ±200 mV. `tests/tier2/test_envelope.py` measures 0.05 to 3 M, every
  ladder test of it `slow`; no test or example climbs to 0.005 M or to 5 M.
- That file holds what a tube corner needs: `PORE` (`CylinderPore(pore_radius_nm=2.0,
  membrane_thickness_nm=13.0, reservoir_radius_nm=20.0)`), `MEMBRANE_PERMITTIVITY`, `MAXH_NM` (6.0),
  `SURFACE_CHARGE_C_M2` (−0.02), `HARD_CORNER_SURFACE_CHARGE_C_M2` (−0.05), `_distance`, `_indicator`, and the
  calls `mesh_cylinder_pore(PORE, maxh_nm=…, wall_h_nm=…)`, `default_ladder(mesh, concentration_M=…, bias_V=…,
  surface_charge_C_m2=…, solid_permittivities=…, wall_distance_nm=…)`, `run_ladder` and `qoi.extract(solution,
  AXISYMMETRIC, indicator, bias_V=…)`.
- Measured there (`knowledge/06-numerics-fem/05-nonlinear-solution.md`): 3 M, +200 mV, −0.05 C/m², the wall
  at `λ_D(3 M)/5`, 0.035 nm, is 66,000 unknowns, 22 rungs, 106 iterations and 500 s, the charge ramp's damping
  0.08; at 0.09 nm the classical charge ramp is refused by the positivity gate, on rungs both paths share.
  Hence the 0.035 nm cap. `core/scaling.py:debye_length_nm` gives 0.136 nm at 5 M, a wall of 0.027 nm.
- `data/corrections/willems2020_nacl.yaml`: `concentration_validity_M: [0.0, 5.3]`, and `steric_diameter_nm`
  0.5 for both ions. The bulk's packing fraction at 5 M is then 0.75, and PHY-06's limit is passed where the
  classical concentrations sum to 1.33 times the bulk's: by Gouy and Chapman's relation at `ε_r` 78, a wall of
  about −0.11 C/m², twice the tube's stronger charge. Estimated, not run.
- `examples/07-pdb-to-charged-run/2wcd.case.yaml`: `epnp-ns`, every correction, 0.15 M, +50 mV, the default
  continuation, `numerics.mesh: {size_scale: 4.0}`; its README gives about five minutes on one core.
  `mesh/sizing.py` sizes the wall from the case's Debye length, so each salt meshes anew.
- Its calls exist: `validation/examples.py:copy_example(example, root, repository=…)`;
  `Case.load(path).with_({"electrolyte.concentration_M": …, "boundary_conditions.bias_V": …})` and
  `Session(Store(…), workspace=…, write=False).run(case)`, as `tests/tier2/test_guard_numbers.py` has them.
  `Session.run` solves in the caller's process, so `monkeypatch.setattr("nanopnp.solve.state.default_ladder",
  partial(default_ladder, corrections_at="target"))` reaches the solve; the solve artefact's
  `summary["rungs"]` names the rungs run. The solve's key holds no path, so each path takes a store of its own.
- The five frozen ClyA cases, `docs/validation/cases/clya-*.case.yaml`, carry no charge, and example 05's solve
  took 2,512 s on one core (WP7.09's item 3): no corner pore.
- Estimated from the 500 s climb: the tube's 24 climbs about 4 machine hours, the protein pore's 8 about 1; on
  this host's four cores and 15 GB, about 1.5 hours of waiting.

**D3.**

- `numerics/newton.py:damped_newton` raises `NewtonDivergenceError` where NUM-16's test is unmet; a gate
  raises its own `NanopnpError`; `run_ladder` logs the rung and raises again. A climb that returns has
  converged on every rung. `LadderResult.rungs`, `.iterations`, `.seconds` and `.minimum_damping_used`, and
  `RungResult.newton["converged"]`, are the record.
- `post/qoi.py:ROUTE_AGREEMENT_TOLERANCE` is 10⁻³; `QuantitiesOfInterest.agreement.relative_difference` is the
  routes' agreement.
- `tests/conftest.py` gives a `slow` test `LONG_TEST_TIMEOUT_S`, 7,200 s, and selects it only under `--slow`.

**D4.**

- `tests/tier2/data/number_stability.json` holds 14 walks. The seven that ride the ladder, each with four salt
  rungs from 0.05 M: examples 01, 02 (both cases) and 03's charged sweep at 0.1 M, example 07 at 0.15 M, and
  `guard-reference` and `guard-supg`, which run example 02's case with no `SINGLE_RUNG` and hold
  `stabilisation_currents_A[…]` too (`tests/tier2/test_guard_numbers.py`). `2wcd-charged` and `2wcd-shell`
  (`pnp`, `continuation: none`) and the other five guards build no ladder.
- Example 02's classical case is `epnp-ns` with every correction `none`: it builds the corrections' two rungs
  with the classical switches, so its numbers may move as the others'.
- `tests/conftest.py:NumberStability`: under `NANOPNP_RECORD_STABILITY=<dir>` a walk writes
  `<dir>/<walk>.json` and compares nothing; it is refused under `CI`.
- `validation/stability.py:pin_drift(golden, record)` returns the largest drift from the reference mesh's
  values, and its quantity. `fold(…, update=True)` refuses a record from another environment or beyond
  `golden.ceiling`, 10⁻³, and keeps each older mesh within it. `compare` holds a known mesh at 10⁻⁸ and fails
  an unseen mesh of a walk with one mesh, printing its record. An older mesh kept after this re-pin would hold
  another path's values at 10⁻⁸: the bound's fold drops them.
- `tests/tier2/data/merge_number_stability.py` takes `--update`, `--replace` and `--entry`;
  `tests/tier1/test_stability_golden.py` holds the fold's tests.
- `CONTRIBUTING.md`, *Updating a dependency*, steps 2 and 3, is the before-and-after run: the eight walk
  files, one thread, and `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"`, which makes this host the
  reference environment. WP7.01 measured 43 tests in 267 s with `-n auto`.

**D5.**

- `physics/coupled_model.py:CoupledModel` is a frozen dataclass with `log_variables: bool = False`:
  `dataclasses.replace(rung.model, log_variables=True)` is a rung's twin, and
  `physics/registry.py:solves_transport` tells the two Poisson–Boltzmann rungs, which have none.
- `solve/continuation.py:transfer` carries a concentration, not the solved variable, across a change of
  branch, and copies the vector between two rungs of one branch.
- `pipeline/checks.py:_check_ladder_can_honour` refuses `numerics.log_variables` beside the ladder, so the leg
  calls `default_ladder` itself: the tube can, the protein pore's walk cannot. `guard-log`, a single rung, is
  the one log-branch number stored.

**D6.**

- The text that names the late stages: NUM-18's list, its Rationale and three of its NOTEs (the fixed path's
  "the corrections at rung 7", the reservoirs' "stage 9's sweep", FR-24's "stage 9 of it"); RSK-01's
  mitigation; `knowledge/06-numerics-fem/05-nonlinear-solution.md`, §5.1; `docs/guide/running.md`,
  *Continuation*, which gives the order in words.
- WP7.09 moved the revision from 1 to 2 and re-recorded `SOLVE_HASHES`, as that table's docstring says.
- `docs/project/review/REV-283.md` is `accepted`, its ruling BC24's.
- The push gate walks example 01 and example 02's ePNP-NS case; the other walks carry `nightly`, and the
  guards run in the reference environment alone. macOS and Windows run the per-push selection after a merge (§7.6).
