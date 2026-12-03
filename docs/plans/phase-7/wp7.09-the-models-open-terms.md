# WP7.09 — The model's open terms

**Status: delivered, 3 December 2026.**
PHY-07's density continuity is a kernel term under `physics.density_continuity`, off by default (RUL-7.09-1; VER-18:
`tests/tier2/test_mms.py`; VER-80: `guard-density-continuity`); measured on the five ClyA cases and example 02, it
moves no compared quantity by 10⁻³, the flow rate's 2.25 × 10⁻⁴ the largest (NUM-04's NOTE; item 3). NUM-28's
pore-charge force enters `F^em` (VER-22: `tests/tier2/test_force_routes.py`). `ε_p` is continuous in the
electrolyte and `∇ε_r` carries `χ ∇ε_p` (PHY-20, PHY-23: `tests/tier1/test_dielectric_field.py`); VER-62's
`2wcd-shell` re-pinned within 1.25 × 10⁻⁴. The equations follow the corrections set to none; the correction file's
comments are corrected. REV-223, REV-224, REV-230 and REV-257 are fixed, REV-255's equations too. Live: the solve's
algorithm revision is 2 and the correction file's bytes moved, so every stored solve's key moved; the density
continuity stays off until Phase 12 rules the row.

Drafted on 3 December 2026 on the code at `ffef379`, under `/np-carry`, by Fable
5.2 at high effort; the rulings recorded and the plan finished by Opus 5.5 at high effort. It inherits WP6.12's kernel and WP7.01's re-pin
procedure.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** The article's flow equations list a term that the program leaves out: how the fluid's density,
which rises with salt, changes along the flow. This package builds it as a setting, off by default, checks it
against a made-up flow with a known answer, and measures its effect on the currents, the water flow and the
in-pore averages. Two gaps in the force on a molecule in the pore are closed: the pull of the pore's own charge
where it reaches into the water, and a jump where protein meets membrane. Only the jump's fix moves a stored
number. The workbench's equations follow the corrections switched off, and the correction file's comments are
corrected.

**Cost.** One carried session, five to eight agent hours, and about four machine hours for the measurement;
your touches are three answers and two merges. Every stored solve is computed again once: the correction
file's text changes.

**What could go wrong.** The term could get the wrong sign: the check with a known answer fails. The
measurement could mislead: the repository's five ClyA cases carry no pore charge, so their water flow is likely
small; the report says which numbers were judged where. A stored number could move too far: the package stops
and asks.

**Your call.** The plan's merge. You ruled the three questions as recommended: the other equation built as a
setting and measured, the reference report settling it later; the five cases with the charged example pore; one
part in a thousand.

## Execution brief

**Scope.** REV-223, REV-224, REV-257, REV-255's equations and REV-230 (§8.2.46 AV5; §8.2.53 BC7): PHY-07's
density continuity as a kernel term under a switch, off by default, with AM2's measurement; NUM-28's pore-charge
force; PHY-20's blend made continuous, with its gradient in PHY-23's terms; the drawn equations under `none`
corrections; the correction file's comments. VER-62 takes one re-pin, `2wcd-shell`, and one new walk.

**Dependencies.** WP7.08, merged. WP7.12 inherits D6's manufactured solution.

**Pointers.** PHY-07; PHY-08; PHY-16; PHY-20; PHY-23; NUM-04; NUM-18's NOTE; NUM-28; NUM-29; §4.6; §5.3.1;
§5.4.4; FR-25; QR-13; VER-18; VER-22; VER-62; VER-80; VER-81; VER-82; §8.2.37 AM2; §8.2.49 AY6; §8.2.51 BA3;
§8.2.62 BL2; RUL-7.01-4; RUL-7.09-1 to RUL-7.09-3. The plan's commit amends PHY-07's NOTE, PHY-22's table,
PHY-20's and PHY-23's NOTEs, §4.6's row 2, NUM-04's, NUM-18's and NUM-28's NOTEs, §5.3.1, VER-18, VER-22, VER-62,
VER-80 and VER-82; item 10 writes the measured move into NUM-04's NOTE.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The flow's continuity | The default row stays `ϱ ∇·u = 0`. A kernel term `Density continuity` (PHY-07) adds `ũ·∇ϱ̃` to the `continuity` slot, so the row reads `∇·(ϱu) = 0`, under a switch `density_continuity` at `physics.density_continuity`: off by default, requiring `flow` and `variable_density`, a deviation in the manifest when on, and left out of the case hash and the model options while off. `guard-density-continuity` pins it on example 02 (VER-80) | PHY-07 gives the reference's hand-added term and not its sign against the reference's own continuity row, which the knowledge base does not hold. Ruled by the author: not settled now, built and measured (RUL-7.09-1) |
| D2. The measurement's cases | The five frozen ClyA cases as written, each solved by the ladder, then with the switch on by one Newton solve from that state; and example 02's charged pore, by the guard walk against `example-02-epnpns`. The frozen cases name no pore charge, so the flow rate is judged on example 02 and recorded on the five | §8.2.37 AM2 names "the reference case at the envelope's corners"; the delivered charge table is not in the repository. §8.2.51 BA3: nothing is compared with the paper. Ruled by the author (RUL-7.09-2) |
| D3. The size of a move | One bound, 10⁻³ relative. The term *moves* a quantity that VAL-16 or VAL-17 compares when it changes by 10⁻³ at any case: REV-223 then stays open with the table for Phase 12, and otherwise closes; the default stays. A re-pin holds §8.2.62 BL2's conditions: the old pins to 10⁻⁸ with the change undone; each moved quantity within 10⁻³ of its old pin; VER-12 to VER-22, VER-31, VER-42 and VER-77 unchanged; a miss stops for the author | Ruled by the author: 10⁻³ for both, settling the phase plan's open decision 11 (RUL-7.09-3) |
| D4. The pore charge's force | `Pore-charge force` (NUM-28), density `−ρ̃_pore ∇φ̃`, a kernel term in `MAXWELL_FORCES` and in no model's list: the momentum does not carry it (PHY-08). `F^em` subtracts the work of each of the three densities; `F^hd` stays | REV-224; AM2's "add the term". Decided by the plan |
| D5. The blend's jump | `ε_p` is continuous in the electrolyte: a P1 field holding the nearest solid's value at each vertex; a solid keeps its own. `blend_gradient` gains `χ ∇ε_p`, so PHY-23's terms and `f_KH` carry it. `SOLVE_ALGORITHM_REVISION` moves to 2; `2wcd-shell` is re-pinned under D3; the new part's force is measured there, switch on | REV-257 allows an edge term or a smooth blend; an edge term needs skeleton integrals, a slot kind the kernel lacks. Decided by the plan |
| D6. VER-18, extended | A second manufactured solution: the density's correction alone on, the switch on, 2 M, so that the term omitted or mis-signed leaves an error floor. It is the term's `verified_by` | A term enters the kernel with its oracle (§5.4.4; VER-81). Decided by the plan |
| D7. The drawn equations | `written` takes the properties whose correction is `none` and the driver: such a property is written `X⁰`, all five write the classical record, `ionic_strength` writes `I` for `⟨c⟩`, and no note claims a term that is off | REV-255; out of test scope (§8.2.13 N1). Decided by the plan |
| D8. The correction file | The header's count and equation number, the `0.62e1` lines and the wall function's rationale are corrected, with §4.6's row 2. Every stored solve's key moves | REV-230; §8.2.46 AV5; REV-227. Settled |

### Grounding

Each fact is read on `ffef379`.

**D1.**

- `physics/coupled.py:COUPLED_TERMS` holds `Velocity continuity` with `Contribution("continuity",
  flow.continuity)`; `coupled_slots` closes the `continuity` slot with `-tests[PRESSURE] * total`.
  `physics/flow.py:continuity` returns `rho~ div(u~)`, and 1 for an absent density. A second contribution to
  the slot is summed before the close (VER-81 (a)).
- `physics/nernst_planck.py:state_gradient(ops, expression, coefficients, variables)` is the chain rule in each
  `c~_i`, and in `d` only for a permittivity wall fit, so it gives `grad(rho~)` under NUM-02's both branches.
- `physics/coupled_model.py:CoupledModel` holds one attribute per record of `io/switches.py:SWITCHES`;
  `_side` sets `Side.density` only when `Variable density` is in force; `provenance["switches"]` is a literal
  dictionary; `_deviations` reads `away(self.switch_values())`.
- `io/switches.py:Switch` takes `requires`; `dielectric_gradient_forces` requires `flow` and is the pattern.
- `io/artefact.py:CaseArtefact` and `pipeline/case.py:_model_options` delete `log_variables` while it is off;
  `tests/tier1/test_switches.py::test_ver82_an_unset_log_key_moves_no_case_hash_and_no_model_option` is the
  test to copy.
- `physics/interface.py:ModelDeclaration.__post_init__` requires every record in `switches`;
  `physics/registry.py:_COUPLED` states both values for each, `pnp-ns` and `pnp` override, and
  `_ELECTROSTATIC_SWITCHES` and `_COUPLED_OPTIONS` list the names.
- `tests/tier1/test_warm_start_descriptor.py` requires a key of `solve/state.py:SPACE_KEYS` or `OPERATOR_KEYS`
  for every descriptor leaf; `load_initial` records a differing operator key and refuses none.
- `tests/tier2/test_guard_numbers.py` runs `Case.load(CASE).with_(edits)` with `SINGLE_RUNG`, since the ladder
  refuses a switch off its default (NUM-18's NOTE), and checks `DEFAULT` against the stored descriptor.
- A new leaf needs a row in `validation/case_leaves.py` and in `gui/web/tools.py:FIELDS`, as
  `physics.variable_density` has.

**D2.**

- `docs/validation/cases/clya-*.case.yaml`, five files, name `inputs.mesh` alone, no charge and no wall
  charge, with `continuation: default_ladder` and `nonlinear: {rtol: 1.0e-6}`. `nanopnp --env` reports no
  reference data here.
- `tests/tier2/test_axis_weight_order.py` (`slow`) is the precedent: it writes the mesh with
  `main(["mesh", "reference", "--out", …])`, solves example 05 through `Session`, and holds `_in_pore`
  (VAL-17's averages) and `_numbers`. Example 05's solve took 2,512 s on one core; no corner has a recorded
  solve.
- `validation/runs.py:reopen` returns `ReopenedRun` with `solution` and `resolved`; `solve/state.py:restore`
  builds the ladder's top `Rung` and drops it. `solve/continuation.py:run_ladder(rungs, initial=…)` solves one
  rung warm, as `solve/stage.py` does for a sweep's neighbour.
- `post/qoi.py:extract(solution, measures, indicator, *, bias_V, …)` returns every quantity of a solution;
  `post/stage.py:QoIStage.run` shows the call.

**D3.**

- `tests/tier2/data/number_stability.json` holds 13 walks by mesh hash, with `ceiling` 10⁻³;
  `merge_number_stability.py` folds a recording, with `--replace` for a known mesh; `CONTRIBUTING.md`,
  *Updating a dependency*, is the procedure. `2wcd-shell` (`tests/tier2/test_exclusion_2wcd_walk.py`) is the
  one walk with a solid fraction; `guard-dielectric` has none.

**D4.**

- `physics/poisson.py:fixed_charge` returns `-charge.density` from `context.inputs.fixed_charge`, a
  `numerics/measures.py:FixedCharge(density, rule_order)`, in the units of `S Σ z_i c~_i`.
- `post/forces.py:_integrands` calls `model.context(…)` with no fixed charge; `_domain_force` subtracts
  `ionic_work + dielectric_work` from `em_N`; `_Integrands.work` integrates over `context.fluid`.
- `physics/interface.py:ModelSolution` holds no fixed charge; `CoupledModel.solve` takes one, and
  `solve/state.py:restore` holds it in `residual_keywords(top)`.
- The routes' check refuses a case whose omitted work exceeds NUM-29's 0.1 pN and passes a smaller one
  inside `F^em`.
- `tests/tier2/test_force_routes.py` puts its charge inside the body, by
  `FixedCharge(mesh.MaterialCF({"analyte": density}, default=0.0), None)`, with the shell at `(2.5, 6.0)` nm.

**D5.**

- `materials/fields.py:nearest_solid_permittivity` returns an order-0 `L2` field, cached on the mesh;
  `blend_gradient` returns `(1 − χ)∇ε_f + (ε_p − ε_f)∇χ`; `physics/dielectric.py:solid_branch` is its one
  caller in `src/`.
- Prototyped: `H1(mesh, order=1, definedon=<the other materials>)` numbers its degrees of freedom as the
  vertices, `mesh.MaterialCF(values, default=field)` takes the field, and its gradient integrates to the jump.
- `tests/tier1/test_dielectric_field.py` asserts the field's values and the cache;
  `tests/tier1/test_forces.py::test_ver81_the_force_split_reads_each_density_in_force` writes the blend's
  gradient out by hand.

**D6.**

- `validation/mms.py:constant_coefficients` refuses a varying `rho~`; `_continuity_source` and
  `_momentum_source` read `constants.mass_density`. `tests/tier2/test_mms.py:_model` is classical with
  Borukhov at 0.1 M, on meshes of 0.4, 0.2 and 0.1 nm.
- `materials/forms.py:poly_quadratic` is the density's form; `MathOps` is a protocol, and
  `FittedCorrection.evaluate` clips its driver through it.

**D7.**

- `physics/terms.py:written(terms, in_force)` swaps a term's `absent` symbols; its one caller is
  `gui/web/physics_tools.py:draw_equations`. `Velocity continuity`'s note says the model leaves the term out.

**D8.**

- `data/corrections/willems2020_nacl.yaml`'s bytes enter `materials/stage.py`'s `correction_file_hash`; no
  test pins them. Its header says four traps and eq. 5.11; §4.6 counts six and the wall function is eq. 5.23.

### Implementation details

**Item 1, the switch and the term.**

- `io/switches.py`: after `inertia`, `Switch("density_continuity", "physics.density_continuity", False,
  ("Density continuity",), requires=(Relation("flow", …), Relation("variable_density", …)))`.
- `io/case.py:Physics.density_continuity: bool = False`. `io/artefact.py` and `pipeline/case.py` delete the
  key while it is false, beside `log_variables`.
- `physics/flow.py:density_continuity(context) -> Expression | None`: `None` where `context.trial.density` is
  `None`, else `dot(u~, state_gradient(ops, density, coefficients, variables))`.
- `physics/terms.py`: a record `Density continuity`, clause PHY-07, equation `\mathbf{u} \cdot \nabla \varrho`,
  joining `Velocity continuity` on the left; that term's note goes.
- `physics/coupled.py`: `KernelTerm("Density continuity", "PHY-07", _display(…),
  (Contribution("continuity", flow.density_continuity),), verified_by="VER-18")` after `VARIABLE_DENSITY`;
  `PNP_NS` and `PNP` leave it out.
- `CoupledModel.density_continuity: bool = False`; `provenance["switches"]` gains the name; `OPERATOR_KEYS`
  gains `model.switches.density_continuity`. `registry.py`: both values under `_COUPLED`, `(False,)` elsewhere.
- Tests: the unset key moves no case hash and no model option; the term on changes the `continuity` slot alone
  (VER-81 (b)'s pattern); on without `variable_density`, the model and the case check refuse.

**Item 2, the manufactured solution.** `constant_coefficients(model, *, varying=frozenset())` skips the check
of a named coefficient. `ManufacturedSolution._density()` returns the constant, or, with `"rho~"` varying,
`NondimensionalCoefficients(…, concentrations=<the solution's expressions>, ops=<a SymPy MathOps>)
.mass_density()`; that `MathOps` has `sqrt` and `exp` from SymPy and a `clip` that returns its argument, the
test asserting first that the driver stays inside the fit's range on the domain. `_continuity_source` returns
`−(ρ̃ div ũ + ũ·∇ρ̃)`, the second part only with the switch on; `_momentum_source` uses `_density()`. The test's
model is `replace(CorrectionSwitches.classical(), density=<the file's choice>)` at 2 M with
`density_continuity=True`.

**Item 3, the measurement.** `restore` is split: `restore_rung(…) -> tuple[ModelSolution, Rung]`, `restore`
returning its first; `ReopenedRun.rung` holds the second. `validation/terms.py:switched(run, **switches) ->
ModelSolution` runs `run_ladder((replace(run.rung, model=replace(run.rung.model, **switches)),),
initial=run.solution)` under the case's Newton settings. `tests/tier2/test_term_effects.py` (`slow`),
parametrised over the five case files: mesh and off-solve as `test_axis_weight_order.py` does, importing its
`_in_pore`, refactored to take a solution, and `_numbers`; then `switched(run, density_continuity=True)`,
`extract`, and one log line per quantity with both values and the relative change. It asserts convergence and
that the manifest of the off run names no deviation. The run:

```console
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  uv run pytest --slow tests/tier2/test_term_effects.py -n 5 -o log_cli=true --log-cli-level=INFO
```

The guard walk's change is `guard-density-continuity`'s values against `example-02-epnpns`'s on the same mesh.
The table goes into this plan's Outcome and its largest entry into NUM-04's NOTE. REV-257's force is
`2π · force_N · ∫ −½|∇φ̃|² χ ∂_z ε̃_p r` over the fluid of `2wcd-shell`'s state as solved, in pN, logged by a
`nightly` test in `test_exclusion_2wcd_walk.py`. *Corrected at item 7:* the walk solves `pnp`, which refuses
`dielectric_gradient_forces` (PHY-23's NOTE), so the state is the walk's own and no switched solve is made.

**Item 5, the force.** `physics/flow.py:pore_charge_force(context, side)`: `None` without
`context.inputs.fixed_charge`, else `-charge.density * grad(phi~)`. `physics/coupled.py`:
`PORE_CHARGE_FORCE = "Pore-charge force"`, its `KernelTerm(…, "NUM-28", force=flow.pore_charge_force,
verified_by="VER-22")` and display record, and `MAXWELL_FORCES = (term(BODY_FORCE), term(DIELECTRIC_FORCE),
<it>)`. `ModelSolution.fixed_charge: FixedCharge | None = None`, set by `CoupledModel.solve` and `restore`.
`post/forces.py:_integrands` passes it to `model.context`; `_domain_force` adds the pore charge's work to the
subtraction, integrated at `charge.rule_order`; `_density` finds its term in `MAXWELL_FORCES` by name, as `term` looks in `COUPLED_TERMS` alone. VER-22 gains a case: the same sphere with a Gaussian charge
centred in the fluid inside the shell.

**Item 6, the blend.** `nearest_solid_permittivity` returns `mesh.MaterialCF(<each solid's value>,
default=field)`, `field` on `H1(mesh, order=1, definedon=<the materials without a value>)` with each vertex's
value that of the nearest solid element's centroid (`cKDTree`, as today). `nearest_solid_gradient` returns
`grad(field)` there and zero in the solids; both are cached. `SolidBlend.solid_gradient` holds it;
`blend_gradient` adds `solid.chi * solid.solid_gradient`. `io/resolved.py:SOLVE_ALGORITHM_REVISION = 2`.

**Item 7, the walks.** In the reference environment, with `NANOPNP_RECORD_STABILITY=<dir>`: the new guard walk
and `2wcd-shell`; `merge_number_stability.py <dir> --replace`; the other environments' entries by
*Updating a dependency*. Before the fold, `2wcd-shell` passes its old pin with `blend_gradient` and the field
restored, and the log holds each old and new value.

**Item 9, the equations.** `written(terms, in_force, *, constant=(), driver="average")`; a table in
`terms.py` maps each of `diffusivity`, `mobility`, `viscosity`, `permittivity` and `density` to its corrected
symbol and its `X^0`. `draw_equations` passes the leaves the page shows.

**Item 10, the file.** The header: six traps, eq. 5.23. The `0.62e1` lines: the report writes it, and the ESI, the report
and the thesis all give 6.2 nm⁻¹ (REV-227). The wall function's rationale, from
`knowledge/01-physics-epnpns/04-rationale-worth-preserving.md`: Simakov's offset makes the function negative
over the first 0.22 nm, and the clamp that Pederson et al. added left the dead zone.

### Work items

- [x] 1. `src/nanopnp/io/switches.py`, `io/case.py`, `io/artefact.py`, `pipeline/case.py`, `physics/flow.py`,
  `physics/terms.py`, `physics/coupled.py`, `physics/coupled_model.py`, `physics/registry.py`,
  `solve/state.py`, `validation/case_leaves.py`, `gui/web/tools.py`, `docs/guide/case-files.md`: the switch
  and the term (D1); done when `tests/tier1/test_switches.py`, `test_kernel.py`, `test_flow.py`,
  `test_case_leaves.py`, `test_warm_start_descriptor.py`, `test_physics_models.py` and
  `test_stability_golden.py` pass. **Executor:** main
- [x] 2. `validation/mms.py`, `tests/tier2/test_mms.py`: VER-18's second solution (D6); done when
  `tests/tier2/test_mms.py` passes. **Executor:** main
- [x] 3. `solve/state.py`, `validation/runs.py`, `validation/terms.py`, `tests/tier2/test_term_effects.py`,
  `tests/tier2/test_axis_weight_order.py`, `tests/tier2/test_guard_numbers.py`: the measurement (D2, D3); done
  when `tests/tier2/test_term_effects.py` passes under `--slow`, a `RUN` hand-back, and its table is in this
  plan's Outcome. **Executor:** main

  > **Outcome — no compared quantity moves: the largest change is the flow rate's, 2.25 × 10⁻⁴ on example 02's
  > charged pore; REV-223 closes at item 10.** Six cases, 6 passed in 2,044 s with `-n 2` (one factorisation at the
  > reference mesh is 6.2 GB, §6.6), on `linux-x86_64/AVX512_SPR`. Each ClyA case is solved by its ladder at the
  > reference mesh, then with `density_continuity` on by one Newton solve from that state; example 02's charged
  > pore the same way at its own mesh, in `test_term_effects.py` rather than by the guard walk, which runs only in
  > the reference environment. Every solve converged and every off run's manifest names no deviation. The change
  > is (on − off)/off; the potential is the pore's mean, as `_in_pore` gives it.
  >
  > | Quantity | Clause | Largest change | Case | Largest on the five ClyA cases |
  > |---|---|---|---|---|
  > | `eof_m3_s` | VAL-16 | −2.25 × 10⁻⁴ | example 02 | +1.15 × 10⁻⁴, 0.05 M −200 mV |
  > | `current_A`, `conductance_S` | VAL-16 | +3.60 × 10⁻⁶ | example 02 | +1.25 × 10⁻⁶, 0.05 M +200 mV |
  > | `currents_A`, Cl⁻ and Na⁺ | VAL-16 | +4.13 × 10⁻⁶ (Cl⁻) | example 02 | −2.61 × 10⁻⁶ (Na⁺), 0.05 M −200 mV |
  > | Rectification, I(+200)/\|I(−200)\| | VAL-16 | +1.55 × 10⁻⁷ | 0.05 M | — |
  > | `transport_number` | VAL-16 | +1.51 × 10⁻⁶ | 0.05 M −200 mV | as left |
  > | `in_pore.c_Na+_M`, `in_pore.c_Cl-_M` | VAL-17 | +2.20 × 10⁻⁶ (Na⁺) | 0.05 M −200 mV | as left |
  > | `in_pore.phi_mean_V` | VAL-17 | +3.92 × 10⁻⁷ | 0.05 M +200 mV | as left |
  > | `in_pore.mobile_charge_e` | VAL-17 | +8.00 × 10⁻⁷ | 0.05 M +200 mV | as left |
  > | `…_surface_e`, `…_bulk_e` | VAL-17 | +1.05 × 10⁻⁶, +6.12 × 10⁻⁷ | 0.05 M +200 mV | as left |
  >
  > The 3 M and 0.5 M cases change by 1.6 × 10⁻⁷ or less but in the flow rate (2.6 × 10⁻⁵ at 3 M −200 mV); the
  > 0.05 M ones by up to 2.6 × 10⁻⁶. Example 02 has no in-pore averages. The route agreement's relative difference moves by
  > 2.5 × 10⁻⁴ of its own 5.6 × 10⁻⁹. The tables are the test's JSON records; the run wrote them outside the tree.
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. `physics/flow.py`, `physics/terms.py`, `physics/coupled.py`, `physics/interface.py`,
  `physics/coupled_model.py`, `solve/state.py`, `post/forces.py`, `tests/tier2/test_force_routes.py`: the pore
  charge's force (D4); done when `tests/tier2/test_force_routes.py` and `tests/tier1/test_forces.py` pass.
  **Executor:** main

  > **Outcome — VER-22's new case: a Gaussian charge of 1 e in the fluid, centred on the axis 1.3 nm below the
  > sphere, where `w = e_z`, width 0.4 nm.** Its own work is +1.57 pN; the domain and surface routes agree to
  > 0.024 pN with `f_pore`, and the reaction route confirms `F^hd` to 1.3 × 10⁻⁴ pN. With the term omitted or its
  > sign flipped the routes disagree by about 1.6 pN and the check refuses. The display record is
  > `terms.PORE_CHARGE_FORCE_RECORD`, outside `EPNP_NS_TERMS`, as no model draws it.
- [x] 6. `materials/fields.py`, `physics/dielectric.py`, `io/resolved.py`,
  `tests/tier1/test_dielectric_field.py`, `tests/tier1/test_forces.py`: the blend (D5); done when those two
  test files pass. **Executor:** main

  > **Outcome — `ε_p` continuous outside the solids, with `nearest_solid_gradient`; revision 2.** The
  > Equations tool's `∇ε_r` gains `χ ∇ε_p`, and `tests/tier1/test_model_interface.py`'s stage-ten keys are
  > re-recorded, each at revision 1 equal to its old digest.
- [x] 7. `tests/tier2/data/number_stability.json`, `tests/tier2/test_exclusion_2wcd_walk.py`, `CONTRIBUTING.md`'s count of the walks: the walks
  recorded and folded, REV-257's force logged (D3, D5); done when `tests/tier2/test_guard_numbers.py` and
  `tests/tier2/test_exclusion_2wcd_walk.py` pass under `--nightly`, a `RUN` hand-back. **Executor:** main

  > **Outcome — `2wcd-shell` re-pinned, `guard-density-continuity` pinned; REV-257's force is zero in the
  > fluid.** Recorded on `linux-x86_64/X86_V3` at `fe74f2d8` (14 064 elements). With D5 undone (`ede98f19`)
  > `2wcd-shell` holds its old pin to 5.7 × 10⁻¹⁵. Its moves on mesh `edd876d8d795`, old → new: `conductance_S`
  > 9.195671e-10 → 9.196218e-10 (5.95 × 10⁻⁵), `current_A` 4.597835e-11 → 4.598109e-11 (5.95 × 10⁻⁵),
  > `currents_A[Cl-]` 2.099239e-11 → 2.099202e-11 (1.80 × 10⁻⁵), `currents_A[Na+]` 2.498596e-11 → 2.498908e-11
  > (1.25 × 10⁻⁴, the largest), `q_mesh_e` −60 unchanged; each is within D3's 10⁻³. The fold is `--update`
  > (`CONTRIBUTING.md`, *Updating a dependency*), which drops the walk's three other meshes, seen on X86_V2,
  > X86_V3 and X86_V4: they hold the old blend's values, 1.3 × 10⁻⁴ off, and re-record when a nightly
  > leg meets them. `guard-density-continuity` against `example-02-epnpns` on mesh `11ec286086b6`: currents
  > within 4.1 × 10⁻⁶, `transport_number` 4.5 × 10⁻⁷, `eof_m3_s` 1.350373e-19 → 1.350069e-19 (2.25 × 10⁻⁴, the
  > largest). REV-257's force over the fluid, `electrolyte`, is 0 pN exactly, because `χ` is zero there;
  > the same integral over the `exclusion` layer, where `χ` is non-zero, is +0.022 pN (a probe on the walk's
  > state, not logged by the test).
- [x] 8. Compaction checkpoint. **Executor:** main
- [x] 9. `physics/terms.py`, `gui/web/physics_tools.py`: the drawn equations (D7); done when the code and
  review say so. **Executor:** main
  > **Outcome — the equations follow the corrections set to none.** `terms.CORRECTED` holds each property's swaps
  > to `X^0` and the terms a constant property empties: the variable density and the density continuity under a
  > constant density, the dielectric decrement under a constant permittivity; the page lists them under *Not in
  > force* as adding nothing. With no corrected property read, the law gives way to PHY-21's record, or to a
  > PHY-22 record `f^c = f^w = 1` where the steric flux stays. `Written.declared` names the model's own term, so
  > its case is still found. Rendered with `/np-gui render shell --only physics`: `fresh-equations`, `epnp-ns` with
  > all five none, writes `pnp-ns`'s block; no page error. The tree's selected-fill (1.2:1) and a hidden input's
  > target finding stand on the base render too, and are not this item's.
- [x] 10. `data/corrections/willems2020_nacl.yaml`, `specification/06-numerics.md` (NUM-04's NOTE),
  `changelog.d/wp7.09.md`, the five review items' status, this plan's Outcome and
  `docs/plans/phase-7/current.md` (D8); done when `uv run just docs` builds and the land's push gate passes.
  **Executor:** main

  > **Outcome — the file's comments corrected; four items fixed, REV-255's equations.** The header counts six
  > traps, numbered as §4.6 numbers them, and cites eq. 5.23; `0.62e1` is the report's; the rationale names
  > Pederson's clamp. The file's digest moves from `38f07876…` to `e47446f5…`, so VER-59's stage-ten key is
  > re-recorded in `tests/tier2/test_exclusion_keys.py`, its digest at revision 1 and the file before equal to the
  > old (asserted). `knowledge/00-orientation/02` placed `0.62e1` in the ESI; it now names the report.

  > **Outcome — the review, [wp7.09](../../code_reviews/wp7.09.md): 11 findings, 9 fixed, 1 refuted, 1 left.** Fixed:
  > the density continuity's gradient takes each unknown's own gradient (right on the log branch), the density's wall
  > fit, and a density no fit moves; the term-effects test asserts the 10⁻³ bound; REV-257's force now integrates
  > over every material and records +0.022 pN in the exclusion layer; the drawn equations' claim of `f^w = 1`, the
  > identifiers in prose and the `PORE_CHARGE_FORCE` clash are corrected; two tests outside the test scope are
  > dropped. Item 7's `--update` fold was judged to keep VER-62's and VER-80's intent. Left: REV-7.09-1, grad-div
  > under the density continuity. Cost of the package, plan, implement and ship, `usage.py --label carry`: 1 session,
  > 9 sub-agents, 2.1 agent hours, 1 touch; claude-opus-5-5 0.32 M out, 66 M cached, claude-sonnet-5-5 0.01 M out.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance source | Command |
|---|---|---|---|---|---|
| `tests/tier2/test_mms.py` | 2 | VER-18; PHY-07; NUM-04 | The manufactured fields under a varying density with the term on: rates above 2.8 (P2) and 1.8 (pressure), finest error below 10⁻⁴; the term's part of the source exceeds 10⁻³ of the row's | VER-18 | `uv run pytest tests/tier2/test_mms.py` |
| `tests/tier1/test_switches.py`, `test_kernel.py` | 1 | VER-82; VER-81 | The unset key moves no hash and no option; the term changes its slot alone; the switch alone is refused | VER-81's 10⁻⁸ | `uv run pytest tests/tier1/test_switches.py` |
| `tests/tier2/test_force_routes.py` | 2 | VER-22; NUM-28; NUM-29 | The surface route, with a charge in the fluid inside the shell whose own work exceeds 0.1 pN | NUM-29's 0.1 pN | `uv run pytest tests/tier2/test_force_routes.py` |
| `tests/tier1/test_forces.py`, `test_dielectric_field.py` | 1 | VER-81 (c); PHY-20; PHY-23 | The split's densities written by hand with `χ ∇ε_p`; the field's vertex values and continuity across a fluid edge | 10⁻¹² | `uv run pytest tests/tier1/test_forces.py` |
| `tests/tier2/test_guard_numbers.py`, `test_exclusion_2wcd_walk.py` | 2, `nightly` | VER-80; VER-62 | The golden's pins; `2wcd-shell` re-pinned only when its old pin holds 10⁻⁸ with D5 undone and each move is within 10⁻³ | The golden's; RUL-7.09-3 | Both files, with `--nightly` |
| `tests/tier2/test_term_effects.py` | 2, `slow` | NUM-04; AM2 | Each solve's convergence; the changes recorded, each asserted below 10⁻³, on which REV-223 closes (the review's fix) | NUM-16; RUL-7.09-3 | *Implementation details*, item 3 |

### Out of scope

- Which continuity the model states, from the report's Laminar Flow section (§2.5), the term in the default
  model, and any comparison with the reference or paper: Phase 12 (BA3; RUL-7.09-1).
- PHY-23's own manufactured solution and the ledger of oracles: WP7.12.

### Open questions

None: D1 to D3 are ruled (RUL-7.09-1 to RUL-7.09-3).
