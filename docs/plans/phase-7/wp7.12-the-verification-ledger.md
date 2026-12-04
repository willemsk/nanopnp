# WP7.12 — The verification ledger

**Status: planned, not started; a draft, its three marked decisions with the author.**
Drafted on 4 December 2026, on `636f873`, under `/np-carry`, by Fable 5.2 at high effort. It inherits WP6.17's
`verified_by` on every term and WP7.09's second manufactured solution.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

*Draft: the In brief, the work items, the verification rows and the amendments are written on the author's
rulings.*

## Execution brief

**Scope.** FR-45's ledger: a generated page that maps each registered term and correction to its analytic case
and to the error measured there. A case for each of the three shipped terms that state none (REV-6.17-2), so
that no shipped term reads unverified (the phase's criterion 8). No stored key or number moves.

**Dependencies.** WP7.11, merged at `636f873`. No other stream is open.

**Pointers.** FR-45; §5.5's NOTE on an installed package; PHY-10; PHY-23 and its NOTEs; NUM-04; VER-03; VER-18;
§7.1; §8.2.13 N1; §8.2.53 BC9; RUL-6.17-2; RUL-7.09-1; RUL-P7.1-8; REV-6.17-2.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Where the page's numbers come from | Each measuring test hands its measured error or order, with its limit, to a `ledger` fixture. `tests/data/ledger.json` holds them (`schema: nanopnp/ledger/v0.8`, `environment`, `commit`, `measurements` of `case`, `test`, `quantity`, `kind`, `value`, `limit`), written whole by `uv run just ledger`. On Linux each measuring test compares its value with the stored one, within a tenth, and a measurement the file lacks fails; a value under 10⁻³ of its limit is round-off and is not compared | FR-45 says "generated from the tests" and not where the numbers are kept. **The author's** (question 1; the recommendation is this row) |
| D2. The page | `_generated/reference/terms.md` becomes the ledger: each model's terms with clause and case; the corrections, one row for each property a shipped file fits and each steric form, with their cases; the cases, each with its test, what it measures, the measured value and its limit; the record's commit and platform. A term or correction with no case reads *unverified* | FR-45; the page exists and lists the cases (Grounding). Decided by the plan |
| D3. A correction's case | `validation/ledger.py:CORRECTION_CASES`, by correction model and property: VER-03 for the diffusivity, viscosity, permittivity and density, VER-04 and VER-05 for the mobility, VER-18 for `borukhov`, and D6's case for each fit. Tier 1's guard holds its keys to the shipped files' fits and the steric registry | A correction model carries no `verified_by`, and a key in the shipped file would move its hash. Decided by the plan |
| D4. `Variable density` | States VER-18: the second solution is its case as built | The term left out of that solve leaves the velocity's error at 1.3 × 10⁻², 4,500 times the finest mesh's (Grounding). Phase entry; WP7.09's D6. Decided by the plan |
| D5. PHY-23's two terms | VER-98, a manufactured solution with the permittivity's fit alone at 2 M, the switch on and the potential's amplitude doubled. Marks: `φ̃` and `ũ` above 2.8 as VER-18; `c̃_i` above 1.8, second order; `p̃` above 1.8; each finest error under 10⁻⁴; each term's part of its row at least 10⁻³. PHY-23 gains a NOTE that the decrement's drift takes the potential's second derivatives and holds the concentrations to second order | The phase proposed VER-18's order; measured, the concentrations converge at 2.0 (Grounding). **The author's** (question 2; the recommendation is this row) |
| D6. `Corrections` | VER-99, a manufactured solution with all five fits on, concentration and wall parts, at 1 M with `d = R − r`. Marks as VER-18. `Corrections` states it in `epnp-ns` and `pnp`; `pnp-ns` keeps VER-17 | REV-6.17-2 left it to this plan; a third solution widens the phase entry. Prototyped at third order (Grounding). **The author's** (question 3; the recommendation is this row) |
| D7. The manufactured sources | `ManufacturedSolution.varying` admits each coefficient's name and a wall distance; a varying coefficient is the fit evaluated in SymPy on the manufactured fields. Sources with one beyond the density are not reduced, and their axis check compares `r = 10⁻⁷` with `r = 10⁻⁴`. The SymPy operations take a fit's positive branch, and each test asserts its driver stays on it | `sp.cancel` does not finish on the Langevin form (Grounding). Decided by the plan |
| D8. Lanes | Judged when the items are drafted | Ruled by the author, "Lanes where they pay" (RUL-p722-1) |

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
