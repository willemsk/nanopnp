# Code review 105: WP6.12, a model as a list of terms, and the full check

2026-11-28 · PR #231, branch `claude/clever-lamport-4y01q3`, head `081ad85` on base `3404d47` · scope: ten commits,
108 files, +3,414 and −2,687, read from `git diff 3404d47...081ad85`, against
[the plan](../plans/phase-6/wp6.12-a-model-as-a-list-of-terms.md), FR-20, FR-40 (in part), QR-13, QR-14, VER-56
(restated), VER-65 (amended), VER-62, VER-80, VER-12 to VER-22, VER-31, VER-42, VER-77, VER-81, VER-82, §5.4.1,
§5.4.3, §5.4.4, §5.5, ADR-005 and MOD-10 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with seven hunt findings
· status: completed.

Probes: `create("pnp-ns", dielectric_gradient_forces=True)` at the head: its terms in force lack both PHY-23 terms,
while its provenance lists `physics.dielectric_gradient_forces` among the deviations and `switches` records it true;
each coupled model's default `switch_values()` against its declaration's honoured values (`pnp`'s defaults hold
`variable_density` and `inertia` true where its declaration honours false alone, so a check against the declaration
in `create` would refuse `pnp` itself); the moved `CoupledModel` body diffed against `physics/models.py`'s at the
base (the two term edits alone). `uv run pytest` of `test_model_interface.py`, `test_charge_quadrature.py`,
`test_kernel.py`, `test_switches.py`, `test_physics_models.py`, `test_stabilisation.py`, `test_nernst_planck.py`,
`test_flow.py`, `test_manifest.py`, `test_backend_guard.py`, `test_forces.py`, `test_linear_solver.py`,
`test_ngsolve_traps.py`, `test_solution_state.py`, `test_continuation.py`, `tests/tier2/test_electroosmosis.py`,
`test_electrostatic_benchmarks.py` and `test_stern_layer.py` after the fixes: 293 passed; `test_sweep_plan.py`,
`test_physics_model.py`, `test_case_schema.py`, `test_case_leaves.py`, `test_gui_screens.py`, `test_public_api.py`,
`test_layering.py` and `tests/tier2/test_mms.py`: 133 passed, 142 skipped (the browser tests). No benchmark, sweep,
`gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Medium | `src/nanopnp/physics/coupled_model.py:116-136`, `:153-155`, `:265-269` | Axis 2 and 3, §5.4.4's Model rule (declared terms are those assembled) and FR-25. `PNP_NS` lacks Dielectric decrement and Dielectric-gradient force, but `CoupledModel` still takes the switch, so `create("pnp-ns", dielectric_gradient_forces=True)` from Python records the PHY-23 deviation and `switches.dielectric_gradient_forces: true` and assembles neither term; at the base the same call assembled both. Likewise a list without Steric flux built with the steric leaf on recorded `steric: true`. A case file cannot reach either (the declaration honours false). Hunt finding 1. Confirmed | Fixed in `cbb820b`: `__post_init__` refuses a switch set true off its default whose terms the list lacks; `steric` is true only where a listed term reads the steric leaf, so `steric_form`, the provenance and the deviation follow what is assembled; the six registered models' values are unchanged. §5.4.4's Model row and `CHANGELOG.md` say so; `test_ver56_a_term_left_out_of_the_list_is_not_assembled_whatever_its_switch` asserts both |
| 2 | Medium | `src/nanopnp/physics/pb.py:96-152` | Axis 3, QR-12. The new `terms=` of `solve_pb_recorded` is not checked against `nonlinear`: `nonlinear=False` with `PB` takes one undamped step on the `sinh` residual and returns it with no record, so no gate fires. Its one caller in `src/` passes the matching list. Hunt finding 2. Confirmed | Fixed in `cbb820b`: `nonlinear=False` refuses any list but `PB_LINEAR`; a nonlinear list is solved by damped Newton |
| 3 | Low | `tests/tier1/test_charge_quadrature.py:73-97` | Axis 1, §7.1 (no kept test weakened). The VER-41 / QR-03 walk skipped every slot-builder call whose rule argument is a literal `None`, so a module that hands a gridded `FixedCharge` to the kernel and builds `potential_slots(None, 0)` passed; it read the rule positionally, so a keyword raised `IndexError`. Hunt finding 3. Confirmed | Fixed in `cbb820b`: every `coupled_slots` or `potential_slots` call of a module that builds an `Inputs(fixed_charge=…)` must carry `fixed_charge.rule_order`, whatever its arguments' form; `pb.py`, which hands no fixed charge, is the one module skipped |
| 4 | Low | `src/nanopnp/physics/kernel.py:69-80` | Axis 1, `python.md` (a docstring on every public method, dunders included): `Side.__init__` had none. Hunt finding 4. Confirmed | Fixed in `cbb820b` with finding 5: the hand-written `__init__` is gone |
| 5 | Low | `src/nanopnp/physics/kernel.py:56-93` | Axis 1. `Side` became `@dataclass(init=False)` with fields `given_variables` and `given_coefficients` and an `__init__` taking `variables` and `coefficients`, so `dataclasses.replace(side, …)` raised `TypeError`, where `Context` and `Inputs` are copied by `replace`. No caller copies a `Side` today. Hunt finding 5. Doubt | Fixed in `cbb820b`: a plain frozen dataclass whose `given_*` fields default to None, read through the `variables` and `coefficients` properties as before; the six constructions pass `given_variables=` and `given_coefficients=`, in `CHANGELOG.md` |
| 6 | Low | `src/nanopnp/physics/interface.py:135-142` | Axis 2, NUM-27 and NUM-28. `ModelSolution.concentration` cast the model to `TransportModel`, so a model with a concentration field and no `log_variables` failed with `AttributeError` in place of the transport `TypeError` naming the model. The plan's item 4 chose the cast because `interface.py` cannot read the registry. Hunt finding 6. Doubt | Fixed in `cbb820b`: it reads `log_variables` and raises the `TypeError` naming the model where it is not a flag; the registry stays unread |
| 7 | Low | `docs/design/kernel.md:185-194` | Axis 2. The living design page described the lists only as designed (`pnp-ns` as `epnp-ns` with the classical correction set; the single-field models "become compositions"). The display tuples it names are of the page's *today*, which it defines as before WP6.10. Hunt finding 7. Confirmed | Fixed in `cbb820b`: a paragraph states the lists as built, `variant`, `CLASSICAL` and `WITHOUT_FLOW`, and the refusal of finding 1 |
| 8 | Low | `tests/tier1/test_model_interface.py:346-348` | Axis 1, §7.1 and §8.2.13 N1 (a refusal is tested only where it is a numerical or physical gate). `register_model`'s refusal of an empty list is an input check: an empty model fails loudly at its solve. The repeated-term refusal beside it guards a contribution assembled twice, a silent wrong answer, and stays. Confirmed | Dropped in `9a68c7b` |

The hunt's findings:

| Hunt | Outcome |
|---|---|
| 1. `pnp-ns` with PHY-23's switch records terms it never assembles | Fixed in `cbb820b` (finding 1). The hunt's alternative, enforcing the declaration's honoured values in the builder, would refuse `pnp`'s own defaults (`variable_density` and `inertia` true, honoured false), so the refusal is of a true switch off its default whose terms are absent |
| 2. `solve_pb_recorded(terms=…)` is not checked against `nonlinear` | Fixed in `cbb820b` (finding 2) |
| 3. The VER-41 walk skips a literal `None` rule | Fixed in `cbb820b` (finding 3) |
| 4. `Side.__init__` has no docstring | Fixed in `cbb820b` (finding 4) |
| 5. `replace` on a `Side` raises | Fixed in `cbb820b` (finding 5) |
| 6. `ModelSolution.concentration` lost the transport `TypeError` | Fixed in `cbb820b` (finding 6) |
| 7. The design page's paragraph on the lists | Fixed in `cbb820b` (finding 7) |

## Checked and found true

- **The single-field forms (D3).** `boltzmann_charge` closed by `times_test` beside `permittivity_flux` at
  permittivity 1 gives `∫ (∇φ̃·∇v + λ_D⁻² sinh φ̃ v) r dr dz`, the residual of `∇²φ̃ = sinh φ̃ / λ_D²` (PHY-21);
  `linearised_charge` its linearisation. The surface charge enters the residual as `−σ v`, as the fixed charge does,
  and the linear branch's one step on that residual solves `a(φ, v) = ∫σ v`, the old load's sign. The screening sits
  on the `fluid` slot, bound to `ions` where given, so `definedon` is kept.
- **The quadrature.** `potential_slots(rule, RADIAL_WEIGHT_ORDER)` adds the `r` weight's order to `poisson`'s
  stiffness and surface charge and to a fixed charge without a rule, and none to one with a rule, as
  `PoissonModel.residual_form` did; `pb` and `pb-linear` and the coupled models take bonus 0, as before. No form of
  this diff carries `1/r`.
- **The lists (D1, D2).** `PNP_NS` drops the four terms and rewrites five records and `Corrections` from `CLASSICAL`;
  `PNP` drops the eight terms `flow` governs and Pressure constraint. `_side` reads the density from Variable density
  in force, which equals `flow and variable_density` on `epnp-ns`'s list and is constant on `pnp-ns`'s classical
  electrolyte. `create` compares the built list with the declaration's by equality of `KernelTerm`s, whose functions
  compare by identity.
- **The split (D4).** `CoupledModel`'s body is the base's but for the two term edits; the importers name the defining
  modules; no re-export remains; `physics/poisson.py` imports no backend and is on `term_modules:` (VER-65, MOD-10).
- **The tests.** The new VER-56 tests read the declarations, the built models and a table written by hand, so a
  derived display that drifted from the list fails; the stage-twelve test compares states bitwise with `pnp`'s. The
  carried tests keep their tolerances; the QR-03 assembly test negates the residual at zero potential, which is the
  fixed charge's load alone.
- **The records.** QR-13, QR-14, VER-56, VER-65, §5.4.1's, §5.4.3's and §5.4.4's NOTEs, §5.5's table, ADR-005's NOTE
  and Appendix A's rows say what the code does; `holds-now.yaml` closes BC1 and BC4's WP6.12 entries.

## Not assessed

- Item 5's thirteen walks and the operator comparison of items 1, 2 and 4 are read from the plan's Outcomes, not
  repeated.
- The workbench's rendering of the derived equations in a browser.
