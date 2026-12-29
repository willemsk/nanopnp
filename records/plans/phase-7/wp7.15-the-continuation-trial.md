# WP7.15 — The continuation trial

**Status: delivered, 5 December 2026.**
The trial missed its first mark, so NUM-18's ladder stands and the second mark was not run (D6; NUM-18's NOTE on the
trial of another path). The path that sweeps the salt in the classical model and switches the corrections on at the
target is refused at the tube's two 5 M corners at −0.05 C/m², past the packing limit (PHY-05, PHY-06); where both
paths return quantities they lie within 2.0 × 10⁻¹² relative (item 4's Outcome). The keyword and its path are
withdrawn; `validation/stability.py:fold` keeps its `bound` (VER-62). REV-283 is `fixed`; example 07 fails at three of
its corners on NUM-18's ladder, REV-7.15-1 to REV-7.15-3. The knowledge is in
[the continuation trial](../../../knowledge/06-numerics-fem/the-continuation-trial.md). No result, stored key or pin
moved.
Measured cost, against In brief's estimate of three to five agent hours: 1 session, 10 sub-agents, 2.5 agent hours, 5
touches; claude-fable-5-2 0.08 M out, 10 M cached, claude-opus-5-5 0.22 M out, 38 M cached, claude-sonnet-5-5 0.00 M
out, 0 M cached (`usage.py --label carry`, the package's whole to the review).
Live: `test_envelope.py::test_fr17_the_four_corners_converge_at_the_hard_wall_charge`, `slow`, holds the ladder at the
tube's four corners at −0.05 C/m²; a later change to NUM-18 reads this trial's table first.
Drafted on 5 December 2026, on `a79bc43`, under `/np-carry`, by Fable 5.2 at high effort; the rulings recorded and the
plan finished the same day by Opus 5.5 at high effort. It inherits NUM-18's ladder, WP7.01's re-pin procedure and
WP7.09's algorithm revision.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** The program reaches a result in steps. Today it switches on the corrections that depend on the
salt early, at a weak salt, and carries them through every later step. This package tries a second order: the
cheaper classical model carries the salt steps, and the corrections switch on last, at the salt asked for. It is
tried at the four extreme operating points, the weakest and the strongest salt at the largest voltage of either
sign, on a charged tube at two wall charges and on the worked example's protein pore with its charge. The new order
replaces today's only if it reaches every point and the seven stored check runs that use it move by less than one
part in a million; every stored solve is then computed once more. Otherwise nothing changes. Either way the results
are recorded, with a variant of the solver beside them.

**Cost.** One carried session, three to five agent hours and about six machine hours of runs; your touches are the
two answers given and two merges. On a pass a user's results move by less than one part in a million.

**What could go wrong.** The classical model at strong salt near a charged wall can crowd the ions past their room,
and the last step is refused: the point's record shows it, and today's order stays. A stored number that moves more
than the mark stops the change in the same way. A point that today's order fails becomes a review item.

**Your call.** None: you answered both questions. Merging the plan approves it.

## Execution brief

**Scope.** REV-283 (§8.2.53 BC24): a second path to the same operating point, which sweeps the salt in the
classical model and switches the corrections on at the target concentration, tried at the corners of FR-17's
envelope against two marks registered here, with the log branch climbed beside it. A full pass amends NUM-18,
adopts the path and re-pins the stored walks that ride it; any miss leaves NUM-18 as it is. The plan's commit
registers the marks in NUM-18's trial NOTE, VER-62's and VER-80's rows and the phase entry; no new identifier.

**Dependencies.** WP7.14, merged at `a79bc43`. No other stream's package.

**Pointers.** NUM-18 and its NOTEs; NUM-16; NUM-02; NUM-30; FR-17; FR-24's NOTE; PHY-05; PHY-06; VER-62; VER-80;
RSK-01; §8.2.7 G10; §8.2.53 BC24; RUL-P7.1-3; RUL-P7.1-8; RUL-7.01-4; RUL-7.15-1; RUL-7.15-2; REV-283; GU-22; GU-23.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The trial's path | Stages 1 to 6 as NUM-18 has them, at the build salt, 0.05 M; then the salt sweep, its geometric rungs unchanged, on the classical flow model, `7-salt-<c>M`; then `8-corrections`, without the steric term, and `9-steric`, both at the last salt rung's salt. `default_ladder` builds it under `corrections_at="target"`; the default, `"build"`, is NUM-18's ladder, and no case key reaches the keyword. The last rung's model is today's last rung's | NUM-18's trial NOTE states the path, and its first NOTE that the ladder is a fixed path, not a configuration. Decided by the plan |
| D2. The corners | 0.005 and 5 M at −200 and +200 mV, every correction on, the ladder's default steps. **The tube:** `test_envelope.py`'s 2 nm × 13 nm pore at −0.02 and −0.05 C/m², its first wall layer `min(0.035 nm, λ_D/5)`: eight corners. **The protein pore:** example 07's case as shipped, through `Session`: four corners | BC24 names FR-17's envelope and no pore; the repository holds no charged ClyA. Ruled by the author (RUL-7.15-1) |
| D3. Mark 1: every corner converges | A climb *converges* when it returns: every rung met NUM-16's test and no gate refused. The trial's path converges at each tube corner, and on the protein pore at each corner where NUM-18's ladder does. NUM-18's ladder is climbed and recorded beside it: rungs, iterations, smallest damping, seconds, the five quantities, the routes' agreement. A corner NUM-18's ladder fails is a review item | BC24's first mark, on the path tried. Decided by the plan |
| D4. Mark 2: no stored number moves beyond Newton's stopping tolerance | With the trial's path the default, in the reference environment, each scalar the golden holds for `example-01`, `example-02-classical`, `example-02-epnpns`, `example-03-charged`, `example-07`, `guard-reference` and `guard-supg`, the stabilisation currents among them, lies within 10⁻⁶ relative of its pin, on the reference mesh. Before the change every walk holds 10⁻⁸ on the same machine. The seven single-rung walks hold 10⁻⁸ untouched. The fold applies the bound | BC24's second mark; NUM-16's relative tolerance is 10⁻⁶; the guards ride the ladder in the same file (G10). Ruled by the author (RUL-7.15-2) |
| D5. The log branch | Each tube corner is climbed a third time: the trial's path with every transport rung on NUM-02's log branch, recorded beside the two with each quantity's difference from the primitive climb. No mark; no default moves; GU-23 stays "keep" | BC24: "compares the log branch in the same runs". A deviation becomes a default only when verified against the reference. Decided by the plan |
| D6. The outcome | Mark 1 is judged first; mark 2 runs only on its pass. **A full pass** adopts in one commit: NUM-18's list reads 7 the salt sweep, 8 the corrections, 9 the steric term, its NOTEs following; `default_ladder` keeps D1's path alone; the solve's algorithm revision is 3, so each stored solve is computed again once; the seven walks are re-pinned, each on its one mesh. **Any miss** deletes the keyword and its path; NUM-18 stands and its NOTE states the miss. Either way REV-283 is `fixed`, the corner table is this plan's Outcome and a knowledge note, and the trial's test file goes: the tube's four corners at −0.05 C/m² stay as one `slow` test on the ladder shipped, where it converges | BC24: adopted with no further ruling, NUM-18 standing on any miss, a ruled fallback (RUL-P7.1-8). Decided by the plan |
| D7. Lanes | Serial | Items 1 and 2, which no other reads, are about 40 and 30 minutes: a saving under 30. The corner runs and the walks are `RUN` hand-backs, which no lane makes (*Can it be split*, point 5). Ruled by the author, "Lanes where they pay" (RUL-p722-1); decided by the plan |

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

### Implementation details

**Item 1, the path.** `default_ladder(..., corrections_at: Literal["build", "target"] = "build")`; another value
raises `InvalidValueError` naming both. Under `"target"`, `physics_stages` holds `6-flow` alone; the salt rungs are
built as today but named `7-salt-{salt:.4g}M`, `stage=7`, on `_coupled("pnp-ns", classical, flow=True, salt=salt)`;
then, where `corrections_active`, `8-corrections` (`epnp-ns`, `without_steric`) and `9-steric` (`epnp-ns`,
`corrected`) at `top_salt`, the last salt rung's `salt` (the same `build_M * ratio**fraction` at fraction 1) or
`build_M` where no salt rung is built, each with today's stage 7 and 8 `solve_kwargs`. A `pnp-ns` target builds the
same models as today, only the salt rungs renamed. Tests in `tests/tier1/test_continuation.py`, on its `mesh`
fixture: the order and models of a 3 M `epnp-ns` ladder; at 3 M, with `reservoir_ratio=0.5`, with
`target="pnp-ns"` and with `start_concentration_M=None`, the last rung's `model.provenance` and
`model.concentration_M` equal (`==`) to `"build"`'s; with `None`, `8-corrections` follows `6-flow`.

**Item 2, the bound.** `fold(..., bound: float | None = None)`: refused without `update` or above
`golden.ceiling`; with it, a `pin_drift` above `bound` raises `FoldError("{walk}: {quantity} drifts {drift:.3e} from
its pin, above the bound {bound:g}.")`, and the folded walk keeps the record's mesh alone, its reference.
`merge_number_stability.py --bound <float>`, refused by `parser.error` without `--update`. Tests in
`tests/tier1/test_stability_golden.py` on its synthetic golden: 2 × 10⁻⁶ refused at 10⁻⁶ naming the quantity;
5 × 10⁻⁷ folded, one mesh left; a bound without `update` refused.

**Item 3, the trial.** `tests/tier2/test_continuation_trial.py`, `pytestmark = pytest.mark.slow`; imports `PORE`,
`MAXH_NM`, `MEMBRANE_PERMITTIVITY`, `SURFACE_CHARGE_C_M2`, `HARD_CORNER_SURFACE_CHARGE_C_M2`, `_distance` and
`_indicator` from `test_envelope`, as `test_term_effects.py` imports a sibling. `CORNERS = ((0.005, -0.2), (0.005,
0.2), (5.0, -0.2), (5.0, 0.2))`.

- `test_num18_the_trial_path_converges_at_each_tube_corner`, parametrised over the two charges and `CORNERS`:
  `mesh_cylinder_pore(PORE, maxh_nm=MAXH_NM, wall_h_nm=min(0.035, debye_length_nm(c) / 5))`; legs `build`,
  `target` and `target-log`, each `default_ladder(mesh, concentration_M=c, bias_V=v, surface_charge_C_m2=q,
  solid_permittivities=MEMBRANE_PERMITTIVITY, wall_distance_nm=_distance(mesh), corrections_at=…)`, the log leg's
  rungs `replace(rung, model=replace(rung.model, log_variables=True))` where `solves_transport(rung.model)`.
  `run_ladder(rungs, on_rung=…)` keeps the rung's name; a `NanopnpError` is recorded with it. A converged leg
  records `qoi.extract(result.solution, AXISYMMETRIC, _indicator(mesh), bias_V=v)`. Asserts the `target` leg
  converged.
- `test_num18_the_trial_path_converges_on_the_protein_pore_where_the_ladder_does`, over `CORNERS`: a module fixture
  `copy_example(REPOSITORY / "examples" / "07-pdb-to-charged-run", …)` and `run_tagged(example, "run",
  only=("../06-pdb-to-mesh/prepare.py",))`, which writes `2wcd-prepared.pdb` (`only` matches a whole argument); legs `build` and `target`, each `Session(Store(tmp_path /
  leg), workspace=tmp_path, write=False).run(Case.load(example / "2wcd.case.yaml").with_({"electrolyte.concentration_M":
  c, "boundary_conditions.bias_V": v}))`, the `target` leg under `monkeypatch.setattr("nanopnp.solve.state.default_ladder",
  partial(default_ladder, corrections_at="target"))`. The rungs are the solve artefact's `summary["rungs"]`; a
  failed rung is `caplog`'s last `"The continuation failed on rung %r"` record's first argument. Asserts the
  `target` leg converged where `build` did.

Each climb writes `<pore>-<c>M-<mV>mV-<leg>.json` to `NANOPNP_TRIAL_RECORD`, or `tmp_path` without it: `pore`
(`tube-0.02`, `tube-0.05`, `2wcd`), `concentration_M`, `bias_V`, `leg`, `converged`, `failed_rung`, `error`, `rungs`
(each `name`, `stage`, `iterations`, `seconds`, `minimum_damping`), `iterations`, `seconds`, `minimum_damping`,
`unknowns`, `quantities` (the five VER-62 keys present) and `route_agreement`, null where not reached. The `RUN`:

```bash
G="$(git rev-parse --absolute-git-dir)/trial"; mkdir -p "$G/records"
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NANOPNP_TRIAL_RECORD="$G/records" \
  uv run pytest --slow -n 4 -q -rP --log-level=INFO tests/tier2/test_continuation_trial.py > "$G/trial.log" 2>&1
```

**Item 6, mark 2.** `git worktree add --detach "$G/tree" HEAD`; in it, the adoption's code: `default_ladder`
without the keyword, D1's path alone; `io/resolved.py:SOLVE_ALGORITHM_REVISION = 3`; `test_continuation.py`'s
stage tests on the new stages; `test_model_interface.py`'s `_SALT` as `7-salt-…`, `epnp-ns`'s rows `6-flow`, the
salt rungs, `8-corrections`, `9-steric`, digests and `SOLVE_HASHES` re-recorded from the failures, their docstrings
naming WP7.15; `test_ladder.py`'s `top.stage == 7`. Commit it there (`feat: WP7.15 the trial's path as the
ladder`) and name its sha in the hand-off note. The `RUN` is `CONTRIBUTING.md`'s step 2 with `$G/tree` for
`$W/tree`, records to `$G/records-walks`; `before.log` must pass.

**Item 7, the outcome.** On a pass: `git cherry-pick --no-commit <sha>`, then `uv run python
tests/tier2/data/merge_number_stability.py --update --bound 1e-6 "$G/records-walks"`. A refusal is mark 2's miss:
`git reset --hard HEAD`, the tree clean before the pick, then the miss. On either branch the kept test,
`test_envelope.py::test_fr17_the_four_corners_converge_at_the_hard_wall_charge`, parametrised over the corners
where the shipped ladder converged in item 3's records, the trial file deleted; its run a `RUN` with `--slow -n 4`.

### Work items

- [x] 1. `src/nanopnp/solve/continuation.py`, `tests/tier1/test_continuation.py`: the trial's path (D1); done when
  `tests/tier1/test_continuation.py` passes. **Executor:** main
- [x] 2. `src/nanopnp/validation/stability.py`, `tests/tier2/data/merge_number_stability.py`,
  `tests/tier1/test_stability_golden.py`: the fold's bound (D4); done when `tests/tier1/test_stability_golden.py`
  passes. **Executor:** main
- [x] 3. `tests/tier2/test_continuation_trial.py`: the corners (D2, D3, D5); done when its `RUN` has written every
  climb's record. **Executor:** main

  > **Outcome — every climb recorded, in two runs.** The first `RUN`, `-n 4`, wrote the 32 records in 860 s. Its
  > protein-pore `target` legs shared the `build` legs' workspace, and the structure stage refused them
  > (`WorkspaceInUseError`). Each leg now has its own store and workspace, and records its rungs before the
  > quantities. The second `RUN` climbed the protein pore's four corners again in 356 s, 4 passed. The tube's
  > records are the first run's, the protein pore's the second's; item 4 holds them.
- [x] 4. Mark 1 judged from the records: the corner table as this plan's Outcome; a review item for each corner
  NUM-18's ladder fails (D3, D6); done when the code and review say so. **Executor:** main

  > **Outcome — mark 1 missed.** The trial's path is refused at the tube's two 5 M corners at −0.05 C/m², where NUM-18's
  > ladder converges. Its last salt rung, `7-salt-5M`, on the classical model, passes the packing limit on the pore wall
  > near its mouths, Φ = 1.0006 at r = 2 nm, z = −5.725 and +5.726 nm (PHY-05, PHY-06), and the log leg is refused on
  > the same rung. At every other tube corner, and on the protein pore at 0.005 M, −200 mV, the `target` leg ends on the
  > `build` leg's state: their quantities differ by at most 2.0 × 10⁻¹² relative. The log branch differs from the
  > primitive climb by up to 2.5 × 10⁻⁴ at 0.005 M and 9.0 × 10⁻⁷ at 5 M. At −0.05 C/m² and 0.005 M it climbs the charge
  > ramp at damping 0.2, where the primitive climb needs 0.08, in 132 iterations against 142.
  >
  > Example 07 fails at three corners on NUM-18's ladder, REV-7.15-1 to REV-7.15-3. At 5 M, ±200 mV, its last rung,
  > `9-salt-5M`, is refused by the packing gate with the corrections on (Φ = 1.20 and 1.28 at r = 2.366 nm,
  > z = −1.734 nm). There the trial's path is refused earlier, on `7-salt-0.5M` at +200 mV and on `7-salt-0.1581M`
  > at −200 mV (Φ = 1.22 and 1.87 at r = 2.107 nm, z = 0.388 nm). At 0.005 M, +200 mV, both legs return and the
  > quantities are refused: the routes differ by 2.175 × 10⁻³ against 10⁻³ (NUM-24, NUM-25). The cell Péclet
  > diagnostic there reaches 2.45 for Cl⁻ in 108 fluid samples (NUM-12). Item 6 does not run (D6).
  >
  > Each run is in the reference environment, one thread per worker, stabilisation `none`, every correction on. The
  > tube has 64,042 unknowns at 0.005 M, with a wall layer of 0.035 nm, and 81,970 at 5 M, with 0.027 nm. The
  > protein pore runs example 07's mesh at `size_scale` 4: 6,059 elements at 0.005 M, wall 0.200 nm; 7,490 at 5 M,
  > wall 0.109 nm, coarser than λ_D/5 = 0.027 nm (NUM-30). Seconds are wall time under `-n 4`. A refused leg
  > records no rungs. Records: `<git dir>/trial/records`, logs `trial.log` and `trial-2wcd.log` beside them.
  >
  > | Pore | Corner | Leg | Rungs | Iterations | Smallest damping | Seconds | Route agreement | Largest difference from `build` |
  > |---|---|---|---|---|---|---|---|---|
  > | tube −0.02 | 0.005 M, −200 mV | `build` | 25 | 132 | 0.20 | 86 | 2.94e-8 | |
  > | tube −0.02 | 0.005 M, −200 mV | `target` | 25 | 132 | 0.20 | 74 | 2.94e-8 | 5.30e-15 (I(Na⁺)) |
  > | tube −0.02 | 0.005 M, −200 mV | `target-log` | 25 | 132 | 0.20 | 76 | 2.92e-8 | 7.04e-5 (I(Cl⁻)) |
  > | tube −0.02 | 0.005 M, +200 mV | `build` | 25 | 131 | 0.20 | 83 | 2.96e-8 | |
  > | tube −0.02 | 0.005 M, +200 mV | `target` | 25 | 131 | 0.20 | 71 | 2.96e-8 | 2.00e-12 (I(Cl⁻)) |
  > | tube −0.02 | 0.005 M, +200 mV | `target-log` | 25 | 132 | 0.20 | 78 | 2.89e-8 | 8.06e-5 (I(Cl⁻)) |
  > | tube −0.02 | 5 M, −200 mV | `build` | 25 | 132 | 0.20 | 116 | 7.98e-8 | |
  > | tube −0.02 | 5 M, −200 mV | `target` | 25 | 134 | 0.20 | 103 | 7.98e-8 | 1.65e-15 (I(Na⁺)) |
  > | tube −0.02 | 5 M, −200 mV | `target-log` | 25 | 134 | 0.20 | 106 | 7.82e-8 | 3.97e-7 (I(Na⁺)) |
  > | tube −0.02 | 5 M, +200 mV | `build` | 25 | 132 | 0.20 | 114 | 1.10e-7 | |
  > | tube −0.02 | 5 M, +200 mV | `target` | 25 | 134 | 0.20 | 102 | 1.10e-7 | 9.91e-16 (I(Na⁺)) |
  > | tube −0.02 | 5 M, +200 mV | `target-log` | 25 | 134 | 0.20 | 109 | 1.09e-7 | 8.96e-7 (I(Na⁺)) |
  > | tube −0.05 | 0.005 M, −200 mV | `build` | 25 | 142 | 0.08 | 89 | 2.85e-8 | |
  > | tube −0.05 | 0.005 M, −200 mV | `target` | 25 | 142 | 0.08 | 77 | 2.85e-8 | 7.08e-15 (I(Na⁺)) |
  > | tube −0.05 | 0.005 M, −200 mV | `target-log` | 25 | 132 | 0.20 | 78 | 3.86e-8 | 2.11e-4 (I(Cl⁻)) |
  > | tube −0.05 | 0.005 M, +200 mV | `build` | 25 | 142 | 0.08 | 87 | 3.12e-8 | |
  > | tube −0.05 | 0.005 M, +200 mV | `target` | 25 | 142 | 0.08 | 78 | 3.12e-8 | 1.95e-15 (Q_EOF) |
  > | tube −0.05 | 0.005 M, +200 mV | `target-log` | 25 | 132 | 0.20 | 78 | 4.04e-8 | 2.52e-4 (I(Cl⁻)) |
  > | tube −0.05 | 5 M, −200 mV | `build` | 25 | 146 | 0.08 | 130 | 5.96e-8 | |
  > | tube −0.05 | 5 M, −200 mV | `target` | refused on `7-salt-5M` | | | | | packing gate, Φ = 1.00059 at r = 2 nm, z = −5.72473 nm |
  > | tube −0.05 | 5 M, −200 mV | `target-log` | refused on `7-salt-5M` | | | | | packing gate, Φ = 1.0006 at r = 2 nm, z = −5.72473 nm |
  > | tube −0.05 | 5 M, +200 mV | `build` | 25 | 146 | 0.08 | 125 | 3.97e-8 | |
  > | tube −0.05 | 5 M, +200 mV | `target` | refused on `7-salt-5M` | | | | | packing gate, Φ = 1.00058 at r = 2 nm, z = 5.72621 nm |
  > | tube −0.05 | 5 M, +200 mV | `target-log` | refused on `7-salt-5M` | | | | | packing gate, Φ = 1.00058 at r = 2 nm, z = 5.72621 nm |
  > | 2wcd | 0.005 M, −200 mV | `build` | 25 | 149 | 0.08 | 86 | 2.86e-4 | |
  > | 2wcd | 0.005 M, −200 mV | `target` | 25 | 149 | 0.08 | 80 | 2.86e-4 | 9.95e-15 (I(Na⁺)) |
  > | 2wcd | 0.005 M, +200 mV | `build` | 25 | 148 | 0.08 | 87 | refused, 2.175e-3 | |
  > | 2wcd | 0.005 M, +200 mV | `target` | 25 | 148 | 0.08 | 78 | refused, 2.175e-3 | none: no quantities |
  > | 2wcd | 5 M, −200 mV | `build` | refused on `9-salt-5M` | | | | | packing gate, Φ = 1.27722 at r = 2.36621 nm, z = −1.73436 nm |
  > | 2wcd | 5 M, −200 mV | `target` | refused on `7-salt-0.1581M` | | | | | packing gate, Φ = 1.86554 at r = 2.10654 nm, z = 0.38806 nm |
  > | 2wcd | 5 M, +200 mV | `build` | refused on `9-salt-5M` | | | | | packing gate, Φ = 1.2042 at r = 2.36621 nm, z = −1.73436 nm |
  > | 2wcd | 5 M, +200 mV | `target` | refused on `7-salt-0.5M` | | | | | packing gate, Φ = 1.22162 at r = 2.10654 nm, z = 0.38806 nm |
  >
  > The quantities of each `build` leg that returned them. The ion currents are I(Na⁺) = t·I and I(Cl⁻) = (1 − t)·I;
  > the protein pore's quantities hold no `eof_m3_s`.
  >
  > | Pore | Corner | I (A) | t | G (S) | Q_EOF (m³/s) |
  > |---|---|---|---|---|---|
  > | tube −0.02 | 0.005 M, −200 mV | −1.9690e-11 | 0.99136 | 9.8449e-11 | −1.6442e-19 |
  > | tube −0.02 | 0.005 M, +200 mV | 1.9693e-11 | 0.99136 | 9.8466e-11 | 1.6445e-19 |
  > | tube −0.02 | 5 M, −200 mV | −3.3858e-9 | 0.36998 | 1.6929e-8 | −9.5176e-20 |
  > | tube −0.02 | 5 M, +200 mV | 3.3858e-9 | 0.36998 | 1.6929e-8 | 9.5175e-20 |
  > | tube −0.05 | 0.005 M, −200 mV | −2.8782e-11 | 0.99833 | 1.4391e-10 | −2.1022e-19 |
  > | tube −0.05 | 0.005 M, +200 mV | 2.8789e-11 | 0.99833 | 1.4395e-10 | 2.1027e-19 |
  > | tube −0.05 | 5 M, −200 mV | −3.3860e-9 | 0.39991 | 1.6930e-8 | −2.5300e-19 |
  > | tube −0.05 | 5 M, +200 mV | 3.3860e-9 | 0.39990 | 1.6930e-8 | 2.5300e-19 |
  > | 2wcd | 0.005 M, −200 mV | −3.0925e-11 | 0.65074 | 1.5462e-10 | none |
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. On mark 1's pass alone: the adoption's code in a worktree and the eight walk files before and after, a
  `RUN` (D4, D6); done when `before.log` passes and each walk has its record. **Executor:** main

  > **Outcome — not run: mark 1 missed (D6).**
- [x] 7. The outcome's commit (D6). On a pass: the fold with `--bound 1e-6`, which is mark 2; NUM-18's list,
  Rationale and NOTEs, the trial NOTE stating the outcome; RSK-01's mitigation;
  `knowledge/06-numerics-fem/05-nonlinear-solution.md`; `docs/guide/running.md`. On a miss: the keyword, its path
  and its tests deleted; the trial NOTE stating the miss and its number. Either way the trial file
  deleted and the kept test in `tests/tier2/test_envelope.py`; done when `tests/tier1/test_continuation.py`,
  `tests/tier1/test_model_interface.py`, `tests/tier1/test_stability_golden.py`,
  `tests/tier1/test_number_stability_file.py` and `tests/tier2/test_ladder.py` pass, the kept test's `RUN` passes
  and the land's push gate passes. **Executor:** main

  > **Outcome — the miss: NUM-18's ladder stands.** The keyword, its path and item 1's tests are gone; the fold's
  > bound stays. NUM-18's trial NOTE states the miss. The kept test,
  > `test_envelope.py::test_fr17_the_four_corners_converge_at_the_hard_wall_charge`, climbs the shipped ladder at the
  > tube's four corners at −0.05 C/m², each converged in item 3's records: its `RUN`, `--slow -n 4`, 4 passed in
  > 127.5 s, one thread per worker.
- [x] 8. The records: a concept in `knowledge/06-numerics-fem/` with the corner table, `[tested: …]` the kept test;
  its note in `knowledge/log.d/`; `changelog.d/wp7.15.md`; `docs/project/review/REV-283.md` `fixed`; the phase
  plan's live line and `current.md` (D6); done when the code and review say so and `uv run just docs` passes.
  **Executor:** main

### Verification

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier2/test_continuation_trial.py`, `slow` | 2 | NUM-18; FR-17 | Mark 1: one test per corner; the `target` leg returns at each tube corner, and on the protein pore where `build` returns | NUM-16's test on every rung (D3) |
| `tests/tier1/test_continuation.py` | 1 | NUM-18 | The trial path's stages and models; its last rung's provenance and salt against today's last rung's, in four variants | exact |
| `tests/tier1/test_stability_golden.py` | 1 | VER-62 | A synthetic golden: a drift above the bound refused naming its quantity; within it, one mesh kept | exact |
| The eight walk files, `CONTRIBUTING.md`'s step 2 | 2 | VER-62; VER-80 | Mark 2: before, each pin at 10⁻⁸; after, the fold's `pin_drift` on each of the seven walks | 10⁻⁶, NUM-16 (RUL-7.15-2) |
| `tests/tier2/test_envelope.py`, the kept test, `slow` | 2 | FR-17; NUM-18 | The shipped ladder returns at each corner kept | NUM-16's test |

Items 3, 6 and 7 run the `slow` tests and the walks as `RUN` hand-backs; the rest, `uv run pytest <file>`.

### Out of scope

macOS's and Windows's records of the seven re-pinned walks: folded from their first run on `main` by the chore
that reads it (WP7.01's D9). The log branch on the ladder: refused (BM2); GU-23 stays "keep". A charged ClyA at the
corners: the close's comparison runs ClyA at three salts (WP7.17).

### Open questions

None: the author ruled D2 and D4 (RUL-7.15-1, RUL-7.15-2).
