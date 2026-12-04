# WP7.12 — The verification ledger

**Status: delivered, 4 December 2026.**
The reference page *Terms, their cases and the verification ledger* maps each registered term, each shipped fit and
each steric form to its analytic case, with the error or order measured there and its limit, from
`tests/data/ledger.json`: 73 measurements, compared on Linux within a tenth on every push, recorded by
`uv run just ledger` (FR-45; RUL-7.12-1; `tests/tier1/test_ledger.py`, `tests/tier1/test_extensions.py`).
`Variable density` states VER-18 (NUM-04). VER-98 proves PHY-23's two terms: smallest rates 2.94 (`φ̃`), 3.04
(`ũ`), 2.61 and 2.12 (the ions, at second order, PHY-23's NOTE), 2.68 (`p̃`) (RUL-7.12-2). VER-99 proves the five
fits of `willems2020_nacl` and the wall distance by a solve, rates 2.99 and above, 2.52 for `p̃` (PHY-10;
RUL-7.12-3); both in `tests/tier2/test_mms.py`. No shipped term reads unverified; REV-6.17-2 is `fixed`. No
stored key or result moves. Live: a new measuring test records with `uv run just ledger`, never under CI.
Planned on 4 December 2026, on `636f873`, under `/np-carry`: drafted by Fable 5.2 at high effort, finished on the
author's rulings by Opus 5.5 at high effort. It inherits WP6.17's `verified_by` on every term and WP7.09's second
manufactured solution.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** The reference page that lists each part of the model beside the test that proves it now also
shows the error each test measured and the limit it must stay within, with the machine and the version measured
on. The numbers are kept beside the tests, and every check of a change compares them, so the page cannot go
stale quietly. The three parts of the model that read "unverified" today get their proofs: the varying water
density by an existing test, the two optional dielectric terms by a new one, and the salt and wall corrections,
proved until now by their published values alone, by a new solved test too. No part of the shipped model reads
unverified afterwards.

**Cost.** One carried session, about three to four agent hours; your touches are these three answers and two
merges. Each check of a change runs about half a minute longer. No result moves.

**What could go wrong.** A stored number could drift on another machine: it is compared on Linux alone, within a
tenth, and the failure says how to record it again. One dielectric proof converges more slowly than the rest of
the model, which its rule now states, so a fault that slows it further still fails. A measurement could miss the
mark set here: that stops the package and comes to you.

**Your call.** You chose each recommendation: the numbers stored and checked on each check of a change; the
dielectric proof at the order it measures; and a solved proof of the corrections now. Now: the plan's merge.

## Execution brief

**Scope.** FR-45's ledger: a generated page that maps each registered term and correction to its analytic case
and to the error measured there, from a stored file the tests check (RUL-7.12-1). VER-18's varying density as
NUM-04's case; VER-98 for PHY-23's two terms (RUL-7.12-2); VER-99 for the corrections (RUL-7.12-3). No shipped
term reads unverified (the phase's criterion 8). No stored key or number moves.

**Dependencies.** WP7.11, merged at `636f873`. No other stream is open.

**Pointers.** FR-45; §5.5's NOTE on an installed package; PHY-10; PHY-23 and its NOTEs; NUM-04; VER-03; VER-18;
VER-98; VER-99; §7.1; §8.2.13 N1; §8.2.53 BC9; RUL-6.17-2; RUL-7.09-1; RUL-P7.1-8; RUL-7.12-1 to RUL-7.12-3;
REV-6.17-2. The plan's commit claims VER-98 and VER-99 with their NOTE, amends VER-18's row, FR-45's Appendix A
row and PHY-23 with a NOTE on the decrement's order, and rewrites the phase entry.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Where the page's numbers come from | Each measuring test hands its measured error or order, with its limit, to a `ledger` fixture. `tests/data/ledger.json` holds them, written whole by `uv run just ledger`, refused under `CI`. On Linux each measuring test compares its value with the stored one within a tenth; a measurement the file lacks fails everywhere; a stored value under 10⁻³ of its limit is round-off and is not compared. No measurement comes from a `slow` test | FR-45 does not say where the numbers are kept. Ruled by the author (RUL-7.12-1) |
| D2. The page | `_generated/reference/terms.md` becomes the ledger: each model's terms with clause and case; the corrections, a row for each property a shipped file fits and each steric form, with their cases; the cases, each with its test, what it measures, the measured value and its limit; the record's commit and platform. A term or correction with no case reads *unverified*. The renderer is reviewed, not tested (N1) | FR-45; the page exists and lists the cases (Grounding). Decided by the plan |
| D3. A correction's case | `validation/ledger.py:CORRECTION_CASES`, by correction model and property: VER-03 and VER-99 for the diffusivity, viscosity, permittivity and density, VER-04, VER-05 and VER-99 for the mobility; `STERIC_CASES`, VER-18 for `borukhov`. Tier 1 holds their keys to the shipped files and the steric registry | A correction model carries no `verified_by`, and a key in the shipped file would move its hash. Decided by the plan |
| D4. `Variable density` | States VER-18: the second solution is its case as built | The term left out leaves the velocity's error at 1.3 × 10⁻², 4,500 times the finest mesh's (Grounding). Phase entry; WP7.09's D6. Decided by the plan |
| D5. PHY-23's two terms | VER-98, as its row says: the permittivity's fit alone at 2 M, the switch on, the potential's amplitude 0.6. `φ̃` and `ũ` above 2.8; `c̃_i` and `p̃` above 1.8; finest errors under 10⁻⁴; the force's and the decrement's parts at least 10⁻³ of the ionic force's and the migration's. Both terms state VER-98 | The concentrations converge at 2.0 (Grounding; PHY-23's NOTE). Ruled by the author (RUL-7.12-2) |
| D6. `Corrections` | VER-99, as its row says: the five fits on at 1 M, `d = R − r`, steric and PHY-23 off. VER-18's marks, and each fit's range on the domain, wall part saturated, at least 10⁻³ of its largest value. `Corrections` states VER-99 in `epnp-ns` and `pnp`; `pnp-ns` keeps VER-17 | Prototyped at third order; each fit left out leaves a floor (Grounding). Ruled by the author (RUL-7.12-3) |
| D7. The manufactured sources | `ManufacturedSolution.varying` admits each coefficient's name and takes a wall distance; a varying coefficient is the fit evaluated in SymPy on the manufactured fields. Sources with one beyond the density are not reduced, and their axis check compares `r = 10⁻⁷` with `r = 10⁻⁴`. The SymPy operations take a fit's positive branch and record its condition; each test asserts the condition and the driver's range on the domain | `sp.cancel` does not finish on the Langevin form (Grounding). Decided by the plan |
| D8. Lanes | Serial | Serial 185 minutes, lanes 159 (items 3 to 5 against 2 and 7, after item 1): 26 minutes saved, 14%, under *Does it pay*. Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Each fact is read on `636f873`; the prototypes ran there, in scratch, on `linux-x86_64`, and are not kept.

**D1.**

- `tests/conftest.py:NumberStability` is the precedent: a fixture that compares with a stored file,
  `tests/tier2/data/number_stability.json`, or records under `NANOPNP_RECORD_STABILITY`, refused under `CI`.
  It hands each drift to `record_property`, and `pytest_terminal_summary` reads the reports' `user_properties`
  on the controller, under `-n` too.
- The cases the shipped terms state are measured in `tests/tier2/test_mms.py` (VER-18),
  `test_pnp_benchmarks.py` (VER-16), `test_access_conductance.py` (VER-17),
  `test_electrostatic_benchmarks.py` (VER-12, VER-13), `test_stabilised_mode.py` (VER-42, two tests `slow`),
  `test_poisson_layers.py` (VER-56's capacitor) and `tests/tier1/test_corrections.py` (VER-03 to VER-05). Each
  already computes the number its criterion bounds.
- Timed: `test_mms.py` 42 s alone; the other files but `test_poisson_layers.py`, with `test_force_routes.py`,
  75 s on four workers. The site's build runs no test today: `.readthedocs.yaml` installs the `docs` group,
  which holds no pytest.
- `validation/stability.py:environment` names the platform and instruction set.

**D2.**

- `cli/reference.py:render_terms_reference` writes the page from `pipeline/checks.py:registered_terms`: model,
  term, clause, case, *unverified* where empty. Its one caller is `docs/scripts/generate.py:main`, which runs
  on a checkout; `mkdocs.yml` and `docs/reference/index.md` list the page as "Terms and their cases".
- `registered_terms` gives six models and 36 records: 21 state VER-18, three VER-16, three VER-42, two VER-03,
  one each VER-12, VER-13, VER-17 and VER-56, and three none.
- `tests/tier1/test_extensions.py:test_fr45_every_shipped_term_states_its_analytic_case` holds the table
  `VERIFIED_BY`; `test_fr45_the_manifest_lists_each_term_in_force_with_its_case` asserts
  `terms["Variable density"] == "unverified"`.
- `verified_by` is read by `io/manifest.py:solver_group`, `pipeline/run.py`, `pipeline/checks.py` and
  `gui/web/physics_tools.py:draw_equations`, and by no key: `pipeline/registrar.py:_term_code` leaves it out
  of an extension's digest.

**D3.**

- `materials/models.py:CORRECTION_MODELS` holds builders by name; `available_corrections()` gives
  `willems2020_nacl` alone, and `io/case.py:CORRECTION_PROPERTIES` its five properties.
  `physics/steric.py:STERIC_MODELS` holds `borukhov`. `Registrar.correction_model(name, builder)` takes no case.
- `tests/tier1/test_corrections.py` checks the ion wall function, the viscosity's and the values at 5.3 M of
  `η`, `ϱ`, `ε_r`, `D_Na` and `D_Cl` (VER-03), `μ_i⁰` (VER-04) and `D_i/μ_i` at four concentrations (VER-05).
  VER-18's first solution runs with `steric="borukhov"`.

**D4.**

- `tests/tier2/test_mms.py:_varying_model` has the density's fit alone on at 2 M, where `ϱ̃` runs from 1.0816 to
  1.0877 on the domain, and `density_continuity=True`. `coupled_model.py:_side` sets `Side.density` only where
  `Variable density` is in force.
- Solved with `variable_density=False` and `density_continuity=False` against the same sources, the errors
  stall on the three meshes: velocity 1.32 × 10⁻², concentrations 4.5 × 10⁻⁴, pressure 0.23. As built the finest
  errors are 2.9 × 10⁻⁶, 5.9 × 10⁻⁷ and 2.6 × 10⁻⁴.

**D5.**

- `physics/nernst_planck.py:excess_potential_gradient` returns
  `−(2 H(φ̃)∇φ̃ s_i + |∇φ̃|² ∇s_i)/(2S)`, `s_i = ∂ε̃_r/∂c̃_i`, with `ops.hessian`, NGSolve's `hesse` operator;
  `physics/flow.py:dielectric_force` returns `−½|∇φ̃|²∇ε̃_r`. `CoupledModel(dielectric_gradient_forces=True)`
  puts both in force.
- Prototyped on `polynomial()`'s fields with the permittivity's fit alone at 2 M, the sources `−∇·(ε̃_r∇φ̃) − Sρ̃`,
  the bracket with `D̃_i c̃_i ∇μ̃_ex,i`, `μ̃_ex,i = −|∇φ̃|² s_i/(2S)`, and the momentum's with `+½|∇φ̃|²∇ε̃_r`.
  At the potential's amplitude 0.6, rates on 0.4, 0.2, 0.1 nm: `φ̃` 3.65, 2.94; `ũ` 3.54, 3.04; `c̃_Na` 2.62,
  2.09; `c̃_Cl` 2.60, 1.93; `p̃` 2.79, 2.68. From 0.1 to 0.05 nm: `φ̃` 3.00, `ũ` 3.02, `c̃_Na` 2.04, `c̃_Cl` 2.00.
  Finest errors at 0.1 nm: 7.1 × 10⁻⁶, 2.9 × 10⁻⁶, 1.7 × 10⁻⁶, 1.7 × 10⁻⁶.
- At amplitude 0.3 the concentrations' rates are 2.74 and 2.24, then 2.41 and 2.10 at 0.05 nm: the second-order
  part is the decrement's, under a hundredth of the migration there. At order 3 they are 2.23 and 2.19 between 0.4
  and 0.2 nm, with `φ̃` at 4.49.
- At amplitude 0.3, a source without the force leaves the velocity at 2.3 × 10⁻⁵ against 2.9 × 10⁻⁶, and one
  without the decrement leaves the concentrations at 6.4 × 10⁻⁵ against 6.4 × 10⁻⁷. The force's largest value is
  1.5 × 10⁻³ of the ionic force's and the decrement's divergence 8 × 10⁻³ of the migration's; both ratios
  double at 0.6.
- At amplitude 0.6 a cold solve on a fourth mesh, 0.035 nm, fails the positivity gate, and at 1.2 the one at
  0.2 nm does.
- `willems2020_nacl`'s permittivity has no wall fit (PHY-23's NOTE).

**D6.**

- Prototyped with `CorrectionChoice(model="willems2020_nacl")` on all five properties at 1 M,
  `wall_distance_nm = 2 − r` handed to `CoupledModel.solve`, steric off, PHY-23 off: rates on 0.4, 0.2, 0.1 nm
  at least 2.99 for `φ̃`, `c̃_i` and `ũ`, 2.52 for `p̃`; finest errors 7.7 × 10⁻⁶, 1.4 × 10⁻⁶, 2.9 × 10⁻⁶; 9 s.
- With the concentration parts alone, each fit set to `none` in the solve by `Electrolyte.with_switches` leaves
  a floor: diffusivity 1.8 × 10⁻³ in `c̃_i`, mobility 1.7 × 10⁻² in `φ̃`, viscosity 1.9 × 10⁻³ in `ũ`,
  permittivity 6.6 × 10⁻³ in `φ̃`, density 6.6 × 10⁻³ in `ũ`; the finest errors as built are under 7.1 × 10⁻⁶.
- `dataclasses.replace` of an electrolyte's switches is refused: the switches and the built corrections
  disagree.

**D7.**

- `validation/mms.py:ManufacturedSolution.__post_init__` refuses any `varying` but `rho~`;
  `constant_coefficients` refuses a coefficient that varies and is not named, by the names `D~ of <species>`,
  `mu~ of <species>`, `eta~`, `rho~` and `eps~_r`. `_potential_source`, `_species_source` and `_stress` read
  `self.constants`.
- `_SympyOps.where_positive` returns a `Piecewise`, which `to_coefficient_function`'s namespace cannot turn
  into an NGSolve expression; `materials/forms.py:langevin` calls it twice, on `x − 3 × 10⁻⁴`.
- `_reduce`, `sp.cancel(sp.together(...))`, did not finish in 240 s on the Poisson source with the Langevin
  permittivity. Unreduced, the sources compile and the three solves take 17 s.
- `_assert_regular_on_axis` evaluates at `r = 0`, where an unreduced source is `0/0`. The radial momentum
  source is odd in `r`: 4.2 × 10⁻⁸ at `r = 10⁻⁷` against 4.2 × 10⁻⁵ at `10⁻⁴`.
- `tests/tier2/test_axis_weight_order.py` and `test_stabilised_mode.py` build `ManufacturedSolution` too.

**Survey for the items.**

- `physics/coupled.py:COUPLED_TERMS` gives `Variable density`, `Dielectric decrement` and
  `Dielectric-gradient force` no `verified_by` and `Corrections` VER-03; `PNP_NS` sets `Corrections` to VER-17 by
  `variant(cases=...)`, and `PNP` takes `COUPLED_TERMS`' cases.
- `physics/coefficients.py:NondimensionalCoefficients.permittivity_sensitivity` is `relative_permittivity()`
  differentiated in the trial concentration, by NGSolve's `Diff`; `wall_distance_nm` takes an expression.
  `physics/flow.py:ionic_force` is `−S Σz_i c̃_i ∇φ̃`, which VER-18's momentum source adds negated.
- `core/paths.py:available_corrections`; `physics/steric.py:STERIC_MODELS`, whose first name is `none`.
- `docs/project/modularity-layering.yaml` holds `cli → validation`, `validation → materials` and
  `validation → physics`: no row moves.
- Tried in scratch with pytest 9 and xdist on two workers: a `pytest_itemcollected` hook that adds `ledger` to an
  item using the fixture is selected by `-m ledger`, which overrides `addopts`' `-m`, and the controller's
  `pytest_terminal_summary` reads each `record_property` value three times, once per phase's report.
- At 1 M with `polynomial()`'s concentrations and the wall part saturated, each fit's range on the domain over its
  largest value: `D_Na` 4.9 × 10⁻³, `D_Cl` 7.4 × 10⁻³, `μ_Na` 1.4 × 10⁻², `μ_Cl` 1.0 × 10⁻², `η` 7.9 × 10⁻³,
  `ϱ` 3.0 × 10⁻³, `ε_r` 1.2 × 10⁻²; the driver runs from 1.04 to 1.12 M.

### Implementation details

**Item 1.** `src/nanopnp/validation/ledger.py`:

- `LEDGER_SCHEMA = "nanopnp/ledger/v0.8"`. Pydantic `Measurement(case, test, quantity, kind: Literal["error",
  "order"], value: float, limit: float)` and `LedgerFile(schema, environment, commit, measurements)`;
  `read_ledger(path) -> LedgerFile`; `write_ledger(path, environment, commit, measurements)`, sorted by `(case,
  test, quantity)`, `json.dumps(indent=2)` and a newline.
- `compare(stored: LedgerFile, measured: Measurement, *, platform: str = sys.platform) -> str | None`, a message
  or None: missing `(test, quantity)`, or a case, kind or limit unlike the stored one, fails anywhere; then None
  off `linux`, or where `|stored| < 10⁻³ |limit|`; else a message where `|value − stored| > 0.1 |stored|`. Each
  message names `uv run just ledger`.

`tests/conftest.py`, beside `NumberStability`: `LEDGER_FILE = tests/data/ledger.json`, `LEDGER_RECORD =
"NANOPNP_RECORD_LEDGER"`. Fixture `ledger(request, record_property)` returns a callable `(case, quantity, kind,
value, limit)`: it records `("ledger", Measurement(...).model_dump())` with `test=request.node.nodeid`; under
`LEDGER_RECORD`, `pytest.fail` under `CI` or off `linux`, else nothing more; otherwise `compare` against `read_ledger(LEDGER_FILE)`
and `pytest.fail(message, pytrace=False)`. `pytest_itemcollected` marks an item whose `fixturenames` hold
`ledger`. `pytest_terminal_summary`, under `LEDGER_RECORD`, reads the `when == "call"` reports alone and writes
the file at its path with `environment()` and `git rev-parse HEAD`, only where no report failed or erred and one
measurement exists; else it says why it wrote nothing. `pyproject.toml`: the `ledger` marker. `justfile`, after
`gate`:

```
# Record the verification ledger into tests/data/ledger.json (FR-45); on Linux, never under CI
ledger:
    NANOPNP_RECORD_LEDGER=tests/data/ledger.json OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 uv run pytest -m ledger -n auto --dist loadfile
```

**Item 2.** Before each bound it asserts, a test calls `ledger(...)` with what it bounds:

| File | Test | Case | Quantities: kind, limit |
|---|---|---|---|
| `tests/tier2/test_mms.py` | `..._second_order_fields_converge_at_third_order`; `..._taylor_hood_pressure_...`; `..._density_continuity_converges_under_a_varying_density` | VER-18 | per field, `<field> order` (min rate; 2.8, pressure 1.8) and `<field> error` (finest; 10⁻⁴); `varying ` prefixed in the third |
| `tests/tier2/test_electrostatic_benchmarks.py` | `test_ver12_gouy_chapman_profile`; `test_ver12_grahame_surface_charge`; `test_ver13_debye_huckel_in_a_cylinder` | VER-12; VER-13 | `phi order` (2.5), `phi error` (10⁻⁵; 5 × 10⁻⁵); `surface charge` relative error (10⁻⁴) |
| `tests/tier2/test_pnp_benchmarks.py` | `test_ver16_current_saturates_at_the_limiting_value` | VER-16 | `plateau`, the last current's relative departure from the limiting one (0.03) |
| `tests/tier2/test_access_conductance.py` | `test_ver17_access_conductance_matches_maxwell_hall` | VER-17 | `conductance`, its error (`TOLERANCE`) |
| `tests/tier2/test_stabilised_mode.py` | `..._stabilised_mode_loses_an_order_and_no_more`; `..._unstabilised_mode_..._still_gives_ver18s_rate` | VER-42 | per field, `<mode> <field> order` (`STABILISED_RATE_FLOOR`; 2.8) |
| `tests/tier2/test_poisson_layers.py` | `..._reproduces_the_three_layer_capacitor_to_round_off` | VER-56 | `phi`, error over scale (10⁻¹⁰) |
| `tests/tier1/test_corrections.py` | the VER-03, VER-04 and VER-05 tests but the cap's | VER-03 to VER-05 | each checked value's distance from its reference, named by the value, against its tolerance |

Then `uv run just ledger`, and commit `tests/data/ledger.json` with the item.

**Item 3.** `validation/mms.py`:

- `VARYING` admits `rho~`, `eta~`, `eps~_r` and `D~ of <species>`, `mu~ of <species>`; `constant_coefficients`
  skips each named. `ManufacturedSolution` gains `wall_distance: sp.Expr | float = SATURATED_WALL_DISTANCE_NM`;
  `polynomial(..., potential_amplitude=0.30, wall_distance=...)`.
- `_SympyOps` becomes per solution, its `where_positive` returning `if_true` and appending `condition` to
  `conditions`; `ManufacturedSolution.branch_conditions()` evaluates every coefficient and returns them.
- One accessor per coefficient returns the SymPy fit where varying, else the constant; the five sources read them.
- Under `dielectric_gradient_forces`: `s_i` is the permittivity built on symbols `c_i`, differentiated in `c_i`
  and substituted; the species bracket adds `D̃_i c̃_i ∇μ̃_ex,i`, `μ̃_ex,i = −|∇φ̃|² s_i/(2S)`; the momentum
  source adds `+½|∇φ̃|²∇ε̃_r`.
- Where `varying − {rho~}` is not empty, no `_reduce`, and the axis check refuses a non-finite value or
  `|f(10⁻⁷, z)| > 10 max(|f(10⁻⁴, z)|, 10⁻¹²)`.

**Items 4, 5.** `_refine` takes `wall_distance_nm` for the solve, `to_coefficient_function` of the solution's.
Each test asserts the driver inside `validity_M` and each branch condition positive on `_on_the_domain`, then its
part's mark: D5's on a grid from `r = 0.05` nm, the planar divergences; D6's each fit on `NUMPY_OPS` with the wall
part saturated. It hands each rate and finest error to `ledger` as item 2 does, cases VER-98 and VER-99. Then
`uv run just ledger`.

**Item 6.** `coupled.py`: `Variable density` VER-18, PHY-23's two VER-98, `Corrections` VER-99. In
`test_extensions.py`: `VERIFIED_BY` to match; the shipped models state no empty case; the cases the terms,
`CORRECTION_CASES` and `STERIC_CASES` state equal the ledger's, each way; `CORRECTION_CASES`' keys equal
`available_corrections()`, each one's `CORRECTION_PROPERTIES`; `STERIC_CASES`' keys equal `STERIC_MODELS`' names
but `none`. The manifest's test asserts no term in force reads `unverified`.

**Item 7.** `render_terms_reference(ledger: LedgerFile | None)`, D2's sections, values to three significant figures, and "recorded on <environment>, on a tree based on <commit>": the
file is recorded before the commit that holds it; `generate.py` passes `read_ledger(ROOT / "tests" / "data" / "ledger.json")`.

**Item 9.** `knowledge/06-numerics-fem/the-dielectric-decrements-order.md`, from VER-98's numbers; REV-6.17-2
`fixed`; `changelog.d/wp7.12.md`; `knowledge/log.d/2026-12-04-wp7.12.md`.

### Work items

- [x] 1. `validation/ledger.py`, `tests/conftest.py`, `pyproject.toml`, `justfile`, `tests/tier1/test_ledger.py`:
  the ledger's file, fixture, marker and recipe (D1); done when `tests/tier1/test_ledger.py` passes. **Executor:** main
- [x] 2. The existing cases' measurements, item 2's table, and `tests/data/ledger.json` (D1); done when
  `tests/tier2/test_mms.py`, `tests/tier2/test_electrostatic_benchmarks.py`, `tests/tier2/test_pnp_benchmarks.py`,
  `tests/tier2/test_access_conductance.py`, `tests/tier2/test_stabilised_mode.py`,
  `tests/tier2/test_poisson_layers.py` and `tests/tier1/test_corrections.py` pass. **Executor:** general-purpose
  on Sonnet, high effort
- [x] 3. `validation/mms.py`: varying coefficients, the wall distance, the branch, PHY-23's sources (D5, D7); done
  when `tests/tier2/test_mms.py` passes. **Executor:** main
- [x] 4. `tests/tier2/test_mms.py`: VER-98 (D5), and the ledger again; done when `tests/tier2/test_mms.py`
  passes. **Executor:** main
  > **Outcome — VER-98 within its marks.** On 0.4, 0.2 and 0.1 nm, steric `borukhov` on: smallest rates `φ̃` 2.94,
  > `ũ` 3.04, Na⁺ 2.61, Cl⁻ 2.12, `p̃` 2.68; finest errors 7.1 × 10⁻⁶ and under; 15 s
  > ([the concept](../../../knowledge/06-numerics-fem/the-dielectric-decrements-order.md)).
- [x] 5. `tests/tier2/test_mms.py`: VER-99 (D6), and the ledger again; done when `tests/tier2/test_mms.py` passes.
  **Executor:** main
  > **Outcome — VER-99 within its marks.** Smallest rates `φ̃` 2.99, `ũ` 3.01, Na⁺ 3.19, Cl⁻ 3.15, `p̃` 2.52; finest
  > errors 7.7 × 10⁻⁶ and under; 10 s. `uv run just ledger` recorded 73 measurements on `ace4901`.
- [x] 6. `physics/coupled.py`, `validation/ledger.py`, `tests/tier1/test_extensions.py`: each term's case, the
  corrections' cases and the guard (D3 to D6); done when `tests/tier1/test_extensions.py` passes. **Executor:** main
- [x] 7. `cli/reference.py`, `docs/scripts/generate.py`: the page (D2); done when the code and review say so.
  **Executor:** general-purpose on Sonnet, high effort
- [x] 8. Compaction checkpoint. **Executor:** main
- [x] 9. The knowledge concept, REV-6.17-2, the notes (D5, D6); done when the land's push gate passes.
  **Executor:** main

  > **Outcome — the review fixed seven findings, left one and refuted one.** It fixed a record run on part of the
  > suite overwriting the file, a drift message that hid a failed limit, the wall distance's unit, a private
  > docstring, an import, three comments and VER-18's branch check; it left the sources' own range check as
  > REV-7.12-1 and refuted a title rule ([report](../../code_reviews/wp7.12.md)). Measured cost: 2.7 agent hours for
  > the carry (plan, implement, review) so far, against the estimate of three to four.

### Verification

Each row runs as `uv run pytest <file>`; `uv run just ledger` records.

| Test file | Tier | Identifiers | Oracle | Tolerance and its source |
|---|---|---|---|---|
| `tests/tier1/test_ledger.py` | 1 | FR-45 | `compare` on a built `LedgerFile`: within a tenth passes; beyond it fails; a missing measurement fails off Linux too; a moved limit fails; round-off is not compared | D1 |
| `tests/tier1/test_extensions.py` | 1 | FR-45; VER-85 | Item 6's assertions, the ledger read from `tests/data/ledger.json`, one per point of failure | Equal sets |
| `tests/tier2/test_mms.py` | 2 | VER-18; VER-98; VER-99 | The manufactured fields; D5's and D6's parts and branches on the domain | VER-98's and VER-99's rows, set before any run (RUL-P7.1-8) |
| Item 2's other six files | 1, 2 | VER-03 to VER-05, VER-12, VER-13, VER-16, VER-17, VER-42, VER-56 | Their own, unchanged, and the stored value | Their own; D1's tenth |

A miss of a mark goes to the author before the merge (RUL-P7.1-8).

### Out of scope

- A measurement for an installed package's term: its own tests; the page lists its stated case.
- VER-22's force, in no model's list of terms: no row.
- A mesh ladder's error bar: WP7.13 (FR-46).

### Open questions

None: D1, D5 and D6 are ruled (RUL-7.12-1 to RUL-7.12-3).
