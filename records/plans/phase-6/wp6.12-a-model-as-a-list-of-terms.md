# WP6.12 — A model as a list of terms, and the full check

**Status: delivered, 28 November 2026.** Each of the six registered models is a list of kernel terms, which its
declaration holds as `kernel_terms`; its displayed terms are derived, and `create` refuses a built model holding
another list (D1, D2; FR-20; §5.4.3, §5.4.4). `pnp-ns` and `pnp` are `variant`s of `epnp-ns`'s list; `poisson`, `pb`
and `pb-linear` are one term each in `physics/poisson.py`, composed by the kernel, their NGSolve forms deleted (D3;
QR-13). `physics/models.py` is split into five modules with no re-export (D4). VER-56 and QR-14 restated: a model is
a registered list of terms (D5; BL1); VER-65's `term_modules:` cover every model, MOD-10 fixed (D6; BL6). Each
operator equal bit for bit after items 1, 2 and 4; the thirteen walks hold to 2.9 × 10⁻¹², none re-pinned (D7; BC4;
BL2, BL3; item 5). Live: `CoupledModel` builds the three coupled lists; `default_ladder` names models (§6.5); the
prototype's branch may be deleted after the merge (BJ3).

Written 28 November 2026 by Fable 5.2 at high effort, on the code at `3404d47`.
Inherits §8.2.53 BC1 and BC4, §8.2.62 BL1 to BL3 and BL6, [the kernel's design](../../../docs/design/kernel.md),
[WP6.10](wp6.10-the-composition.md)'s kernel, [WP6.11](wp6.11-switches-as-data-and-the-forces.md)'s switch records,
MOD-10 and the test scope (§8.2.13 N1). Its last commit on `main` takes `v0.7.0-alpha.12` (§8.4.1).

The [Phase 6 plan](phase-6-library-foundations.md)'s WP6.12 entry sets this scope. `SPECIFICATION.md` governs:
where they disagree this plan is wrong, and identifiers are pointers into it.

## In brief

**What changes.** This is the last of three packages that rebuild the model's equations from small registered
pieces. Each of the six shipped models becomes a named list of those pieces, and the equations the workbench
displays are read from the list the solver assembles, so the two cannot drift apart. The three simplest
models, which solve for the electric potential alone, are assembled from the pieces too, so no model writes its
equations against the finite-element library any more. The largest source file of the equations is split into
five. A user notices nothing: the same case files run, the screens show the same equations, and no stored
number is expected to move. A developer who adds a model registers a list of pieces, not a class.

**Cost.** About 1 session carried, 3 to 5 agent hours and 5 to 7 times you act. The two packages before took 1
session each, 4.0 and 3.0 agent hours, 7 and 6.

**What could go wrong.** A piece could be lost or change sign in the move. So each model's assembled equations
are stored before the first edit and compared entry by entry after each step; a trial showed the three simple
models equal to the last digit. All thirteen stored runs are repeated before the merge. A number that moves
beyond round-off falls under your rule: explained and listed in the pull request, or back to you.

**Your call.** No decision is open: your rulings and the specification settle what a user sees. Do you approve
this plan? *Recommendation:* approve. After the merge you can delete the trial branch of the kernel's design.

## Execution brief

Scope: each registered model a list of kernel terms, its declared terms derived; `poisson`, `pb` and
`pb-linear` composed; `physics/models.py` split; criterion 3's full check; MOD-10 closed.

It discharges FR-40's library half but the installed packages (WP6.16), and QR-13 for every model. It claims
no new clause. It restates VER-56 and QR-14, and amends VER-65, the NOTEs of §5.4.1, §5.4.3 and §5.4.4, §5.5's
table, ADR-005's NOTE and Appendix A's FR-20, FR-40, QR-13 and QR-14 rows, each in the item that builds it. It
fixes MOD-10.

No decision is the author's: §5.5's table and ADR-005's NOTE end the one-class model at this package, BL2
rules a moved number, and §8.2.6 F4 covers the one public signature that changes (D8).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| **D1 The list is the model's** | A declaration holds its model's list of kernel terms, `kernel_terms`; its `terms`, the display records, are derived. A built model holds the same list as `terms`. Registration refuses an empty list or a repeated term name; `create` refuses a model whose list is not its declaration's. No provenance gains a key | §5.4.4's Model rule: declared terms are those assembled. Decided by the plan |
| **D2 The six lists** | `epnp-ns` is `COUPLED_TERMS`. `pnp-ns` is it without Steric flux, Dielectric decrement, Variable density and Dielectric-gradient force, with the classical display records. `pnp` is it without each term the `flow` record governs and Pressure constraint. `poisson`, `pb` and `pb-linear` are one term each. The derived display records are today's six tuples, compared before the five go | §5.4.4; no screen changes (BC1). Decided by the plan |
| **D3 The single-field models composed** | Their residual is `compose` over their list. `physics/poisson.py` becomes a term module with Poisson's four contributions and the two screenings; its three NGSolve forms and `pb.py`'s two are deleted, no alias. `solve_pb_recorded` keeps its signature and composes; its linear branch is one step on the composed residual. Slots keep today's rules, `poisson`'s one order above the estimate | QR-13; BL6 and BL1; measured bit for bit (*Grounding*). Decided by the plan |
| **D4 The split** | `physics/models.py` goes. `interface.py` holds the protocols and the declaration, `coupled_model.py` and `single_field.py` the classes, `registry.py` the registry, the builders and the six registrations, `dielectric.py` the permittivity field. No re-export: each importer names the defining module | The design page's split and its nine names; BL1. Decided by the plan |
| **D5 One registration, not one class** | QR-14 and VER-56 are restated: a physics model is added by registering a list of terms with a builder. The forwarding class's test becomes a registered list's | Ruled by the author, BL1: §5.5's table ("one class until WP6.12") and ADR-005's NOTE |
| **D6 The guard covers every model** | VER-65's `term_modules:` are the modules defining a function of any registered model's terms or a slot's closing: `physics/poisson.py` joins. MOD-10 is `fixed` | Ruled by the author, BL6 ("MOD-10 closes at WP6.12") |
| **D7 A moved number, and the full check** | Predicted: none. Each model's operator is stored before the first edit and equal after items 1, 2 and 4 within 10⁻¹². Before the merge the thirteen stored walks hold 10⁻⁸ in one run, and the push gate passes VER-12 to VER-22, VER-31, VER-42 and VER-77 unchanged. A miss is re-pinned on VER-62's three conditions or stops the package | Ruled by the author, BL2 and BL3; BC4; the phase plan's criterion 3 |
| **D8 What a user sees** | Nothing at a case file or a screen. `ModelDeclaration` takes `kernel_terms=` in place of `terms=`, listed in `CHANGELOG.md`; `nanopnp.PUBLIC`'s names stay, their modules in `core/public.py` moving | §8.2.6 F4. Decided by the plan |

### Grounding

Verified at `3404d47`, on the cylinder of `tests/tier1/test_kernel.py` (118 elements); the measurements are
`"$(git rev-parse --git-dir)/wp6.12/ground.py"`'s, uncommitted.

**D1**

- `physics/models.py:ModelDeclaration.terms` is a field of display `Term`s, set in the six `register_model`
  calls from six tuples of `physics/terms.py`. `CoupledModel.terms_in_force` filters the one constant
  `COUPLED_TERMS` for all three coupled models, so `pnp-ns` assembles `Variable density`, which its display
  tuple lacks.
- With that term out (`variable_density=False`), `pnp-ns`'s residual and Jacobian at a smooth state are equal
  bit for bit: its density is constant.
- `CoupledModel._side` sets `Side.density` from `self.flow and self.variable_density`, not from the terms in
  force.
- `create` checks the built model's name alone; `register_model` refuses a repeated name and the ladder off
  its targets.
- `declared.terms` is read by `gui/web/physics_tools.py` (`written`, `term_state`), `ModelDeclaration.__post_init__`
  and `tests/tier1/test_model_interface.py:test_ver56_every_registered_model_states_its_terms`.
- `CoupledModel.provenance` and the two single-field ones name no term, so `test_model_interface.py`'s
  `SOLVE_HASHES` and `RUNG_HASHES` hold. Six test files construct `CoupledModel(` directly, with no list.

**D2**

- `EPNP_NS_TERMS`' order is Poisson, Nernst–Planck, Steric flux, Advection, Dielectric decrement, Momentum,
  Inertia, Velocity continuity, Variable density, Body force, Dielectric-gradient force, Corrections.
  `PNP_NS_TERMS` is that order without the four terms of D2, with `No corrections` (PHY-21) where `Corrections`
  stands, and its own records for Poisson, Nernst–Planck, Momentum, Inertia and Velocity continuity.
  `PNP_TERMS` is Poisson, Nernst–Planck, Steric flux, Corrections, with its own records for the second and
  the fourth.
- `io/switches.py:governing(term)` holds the `flow` record for eight terms: its own six and PHY-23's two.
- `COUPLED_TERMS` ends with `Pressure constraint`, `Stabilisation` and `Sources`, which have no display record;
  `CoupledModel._in_force` holds their three rules.
- `PB_TERMS`, `PB_LINEAR_TERMS` and `POISSON_TERMS` hold one record each. No module but `terms.py` and
  `models.py` names a tuple other than `EPNP_NS_TERMS`.

**D3**

- `pb.py:linear_pb_operator` and `nonlinear_pb_residual` write `poisson.py:poisson_operator` at permittivity 1
  and `λ_D⁻² φ̃ v` or `λ_D⁻² sinh(φ̃) v`, on `ions` where given, at the estimated rule.
  `PoissonModel.residual_form` adds `RADIAL_WEIGHT_ORDER`, 1, to the stiffness, to the surface charge, and to
  the fixed charge where it states no rule. `coupled.py:coupled_slots` gives Poisson's four slots no bonus.
- Measured: `pb` and `pb-linear` with a surface charge, composed by hand from `coupled.py`'s Poisson
  contributions and a screening on `poisson.mobile_charge` with `fluid=mesh.Materials(".*")`, equal today's
  residual and Jacobian bit for bit; so does `poisson` with a surface charge and a fixed charge, at the
  estimated rule and at rule 8, on slots with `extra_order=1`. On the coupled slots' rule `poisson` differs by
  9.5 × 10⁻⁴. `pb-linear`'s one step on the residual differs from `solve_linear`'s state by 2.1 × 10⁻¹⁵.
- `kernel.Side` requires `variables` and `coefficients`; `kernel._parts` reads them for a flux alone, and the
  measurement passed `None` for both. No caller copies a `Side`.
- `solve_pb_recorded` is called by `ElectrostaticModel.solve`, `tests/tier2/test_electrostatic_benchmarks.py`
  (VER-12, VER-13), `test_stern_layer.py` (VER-31, with `ions=`), `test_electroosmosis.py` and
  `tests/tier1/test_linear_solver.py` and `test_ngsolve_traps.py`. `solve/continuation.py:default_ladder`
  builds its first two rungs by `create`, so every ladder walk passes through it.
- The deleted forms are called by `tests/tier1/test_charge_quadrature.py`, `test_newton.py`,
  `test_ngsolve_traps.py`, and `tests/tier2/test_maxwell_sphere.py` (VER-20) and
  `test_electrostatic_benchmarks.py`. `numerics/linear.py:solve_linear` keeps `physics/distance.py` and `tests/tier2/test_electroosmosis.py`.
- `surface_charge_term`'s `load` side has one caller, `solve_pb_recorded`'s linear branch.

**D4**

- `physics.models` is imported by `post/` (`forces`, `outputs`, `export`, `qoi`, `stage`), `gui/web/`
  (`plane`, `study_tools`, `physics_tools`), `pipeline/` (`case`, `checks`), `api/project.py`, `solve/`
  (`continuation`, `state`, `stage`), `validation/` (`mms`, `compare`, `apbs`, `runs`), `io/resolved.py` and
  `nanopnp/__init__.py` (both under `TYPE_CHECKING`), and 41 test files.
- It is named as a string by `core/public.py` (five rows), `cli/reference.py` (its section title),
  `validation/costs.py:A8_BUILD` (three dotted paths), `validation/modularity.py:EXTENSION_POINTS` (the home of
  `call:register_model`, read from module-level calls with a literal name) and
  `test_model_interface.py:test_ver56_the_source_walk_fires_where_it_should`; in docstrings by
  `mesh/ingest.py` and `mesh/primitives.py`.
- `ModelSolution.concentration` calls `transport_model`, which reads the registry: `interface.py` cannot import
  it. A model with a concentration field is a transport model.
- `inf_sup_problem` and `equal_order_stabilisations` serve `pipeline/checks.py` and `CoupledModel` and read the
  stabilisation registry alone. `relative_permittivity_field` and `solid_branch` have a test each.
- `tests/tier1/test_layering.py:test_ver61_top_level_module_imports_are_acyclic` reads module-scope imports.
  `physics`' edges to other subpackages do not change.
- Living pages that name the module: `docs/design/kernel.md`, `docs/project/physics-models.md`,
  `architecture-survey.md`, `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md` and
  `knowledge/07-software-stack/25-complexity-and-import-contract-tools.md`.

**D6**

- `tests/tier1/test_backend_guard.py:_defining_modules` reads `COUPLED_TERMS` and `coupled_slots`;
  `modularity-layering.yaml` lists four `term_modules:`. `poisson.py` imports `ngsolve` in `poisson_operator`
  alone; `surface_charge_region` calls the mesh's own methods. `pb.py` keeps the solver, which imports it.
- `physics/distance.py` solves PHY-02's auxiliary field against NGSolve. It is no term of a model, and
  `physics` stays on `backend:`.

**D7**

- The thirteen walks ran in 406 s at WP6.10. Five of their files and `test_guard_numbers.py` are `nightly`;
  naming a file runs it. The guard walks skip outside the reference environment.
- WP6.11's ship compiled each slot's integrand (`9670852`) after the guard walks' last recorded run.

### Implementation details

**The comparison (items 1, 2 and 4).** In the git directory beside `ground.py`, uncommitted: a script that
builds, through `create` from whichever module holds it, `pb` and `pb-linear` with a surface charge, `poisson`
with a surface charge and a fixed charge at the estimated rule and at rule 8, and `pnp`, `pnp-ns` and `epnp-ns`
at their defaults, on `ground.py`'s mesh and states; `--write` stores each residual vector and Jacobian's
values, `--against` prints the largest difference of each relative to the stored largest entry. Item 1 writes
the file before it edits `src/`.

**Item 1, the lists.**

- `physics/terms.py`: `EPNP_NS_TERMS` stays; the five other tuples go.
  `CLASSICAL` maps Poisson, Nernst–Planck, Momentum, Inertia and Velocity continuity to `pnp-ns`'s records and
  `Corrections` to `No corrections`; `WITHOUT_FLOW` maps Nernst–Planck and Corrections to `pnp`'s. The three
  single records become `POISSON_BOLTZMANN`, `LINEARISED_POISSON_BOLTZMANN` and `POISSON_ALONE`.
- `physics/coupled.py`: `variant(terms, *, without=(), displays=None)` returns the terms not named, each one
  `displays` names rebuilt with that record's name, clause and display and its own functions. `EPNP_NS` is
  `COUPLED_TERMS`; `PNP_NS` and `PNP` are D2's variants, `PNP`'s `without` computed from `governing`.
- `ModelDeclaration`: the field `kernel_terms: tuple[KernelTerm, ...]` replaces `terms`; the property `terms`
  returns each one's display, those with none left out; `__post_init__` checks the derived records as today.
- `PhysicsModel` gains the property `terms`. `CoupledModel` gains the field `terms`, default `COUPLED_TERMS`;
  `terms_in_force` filters it; `_side` sets the density where `Variable density` is in force.
- `coupled_builder(name, terms, *, flow=True, classical=None)` returns the builder the three registrations use,
  in place of `_build_epnp_ns`, `_build_pnp_ns` and `_build_pnp`; `classical=None` leaves it a builder's option,
  as `pnp`'s is.
- `register_model` refuses a declaration with no kernel term or two of one name; `create` raises a `ValueError`
  naming both lists where `tuple(model.terms)` is not the declaration's.
- The single-field models take their list in item 2; until then their declarations hold a display-only kernel
  term of their record, and the classes return it.
- VER-56's row: the forwarding class's sentence becomes the three sentences of *Verification* rows 1 and 2.
  QR-14: "adding a physics model SHALL require only the registration of a list of terms". §5.4.3's NOTE: the
  declaration's terms are derived from its list. §5.5's row 3 and ADR-005's NOTE lose "until WP6.12".

**Item 2, the single-field models.**

- `physics/poisson.py`, no backend import: `permittivity_flux`, `mobile_charge`, `fixed_charge` and
  `surface_charge` moved from `coupled.py`; `boltzmann_charge`, which is `inputs.screening * ops.sinh(φ̃)`, and
  `linearised_charge`, `inputs.screening * φ̃`; the closings `times_test` and `dot_test_gradient`;
  `potential_slots(fixed_charge_rule, extra_order)`, Poisson's four slots, the fixed charge's bonus zero where
  it states a rule; `surface_charge_region` stays. `coupled_slots` starts with `potential_slots(rule, 0)`.
- The lists, there: `POISSON` is one term of `POISSON_ALONE` with the stiffness, the fixed charge and the
  surface charge; `PB` one of `POISSON_BOLTZMANN` with the stiffness, `boltzmann_charge` on
  `poisson.mobile_charge` and the surface charge; `PB_LINEAR` likewise with `linearised_charge`.
- `kernel.py`: `Side`'s `variables` and `coefficients` default to `None`, and reading an absent one raises a
  `RuntimeError` that names it; the type at each read stays as it is. `Inputs` gains `screening: float | None`,
  `λ_D⁻²` in nm⁻².
- `pb.py`: `screened_residual(space, measures, terms, *, debye_length_nm, ions, surface_charge,
  surface_region)` builds the context (`permittivity=1.0`, the fluid `ions` or `mesh.Materials(".*")`, the mode
  `none`) and composes over `potential_slots(None, 0)`. `solve_pb_recorded` gains `terms=None`, which takes
  `PB` or `PB_LINEAR` by `nonlinear`; its linear branch takes the step `PoissonModel.solve` takes, moved to
  `numerics/linear.py` as `solve_step(form, state, *, solver)`.
- `ElectrostaticModel` and `PoissonModel` gain `terms`; `residual_form` composes it, `PoissonModel`'s over
  `potential_slots(rule, RADIAL_WEIGHT_ORDER)` with its permittivity among the inputs.
- A carried test keeps its assertion and tolerance and builds its form through `compose`, with a context made
  as `ground.py:context` makes it.
- `modularity-layering.yaml`: `term_modules:` gains `physics/poisson.py`. `_defining_modules` walks every
  registered declaration's `kernel_terms`, and `coupled_slots` and `potential_slots`.

**Item 4, the split.** No statement changes but an import.

| Module | Holds |
|---|---|
| `physics/interface.py` | `Field`, `ModelSolution`, `ModelDeclaration`, `PhysicsModel`, `TransportModel`, `ModelBuilder`, `COEFFICIENTS`, `DIRICHLET_BULK`, `LADDER_STRATEGY`, `LADDER_TARGETS` |
| `physics/dielectric.py` | `relative_permittivity_field`, `solid_branch`, `solid_blend` |
| `physics/coupled_model.py` | `CoupledModel` |
| `physics/single_field.py` | `ElectrostaticModel`, `PoissonModel`, `RADIAL_WEIGHT_ORDER` |
| `physics/registry.py` | the registry's nine functions, the builders, the declarations and their leaf sets, the six registrations |
| `physics/stabilisation.py` | gains `inf_sup_problem` and `equal_order_stabilisations` |

`ModelSolution.concentration` takes the field by `component`, which raises for a model without it, and reads
the branch from the model cast to `TransportModel`. `EXTENSION_POINTS`' home, `A8_BUILD`'s paths,
`cli/reference.py`'s key, `core/public.py`'s rows and the walk test's path follow; `MODEL_CLASSES` is unchanged.

**The run (item 5).** [WP6.08's command](wp6.08-the-guard-numbers.md) for the thirteen walks (*Item 2, the
run*), its cap included, its log at `"$(git rev-parse --git-dir)/wp6.12/walks.log"`.

### Work items

- [x] 1. 3ef64e4 The stored operators, then `src/nanopnp/physics/terms.py`, `coupled.py`, `models.py` and
  `tests/tier1/test_model_interface.py`; QR-14, VER-56's row, §5.4.3's NOTE, §5.5's table, ADR-005's NOTE
  (D1, D2, D5, D8); done when each derived tuple equals today's before the five are deleted, the
  comparison is within 10⁻¹² and `tests/tier1/test_model_interface.py`, `test_switches.py`, `test_kernel.py`,
  `test_physics_models.py`, `test_gui_screens.py` and `test_backend_guard.py` pass. **Executor:** main
- [x] 2. 52d9ac1 `physics/poisson.py`, `pb.py`, `kernel.py`, `coupled.py`, `models.py`, `numerics/linear.py`,
  `docs/project/modularity-layering.yaml`, the tests *Grounding* D3 names, `tests/tier1/test_backend_guard.py`;
  VER-65's row and §5.4.1's NOTE (D3, D6); done when the comparison is within 10⁻¹² and
  `tests/tier1/test_backend_guard.py`, `test_scaling.py`, `test_charge_quadrature.py`, `test_newton.py`,
  `test_ngsolve_traps.py`, `test_linear_solver.py`, `test_model_interface.py`,
  `tests/tier2/test_electrostatic_benchmarks.py`, `test_stern_layer.py` and `test_maxwell_sphere.py` pass.
  **Executor:** main
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. 4984881 The split of *Implementation details*, every importer of *Grounding* D4 and the 41 test files (D4);
  done when the comparison is within 10⁻¹², `tests/tier1/test_model_interface.py`, `test_layering.py`,
  `test_backend_guard.py` and `test_public_api.py` pass, and the land's push gate. **Executor:** main
- [x] 5. The thirteen walks, a `RUN` hand-back with no commit (D7); done when the log shows thirteen walks,
  none failed or skipped. The Outcome lists each walk's largest drift. **Executor:** main, the run by the main
  session

  > **Outcome — the thirteen walks hold, the largest drift 2.9 × 10⁻¹².** On the tree at `13e8996`, on
  > linux-x86_64/X86_V3, VER-62's walks (`.git/wp6.12/walks.log`): 43 passed in 308 s, none failed or skipped,
  > every walk on the same mesh. The largest relative drift of each: `2wcd-charged` 2.898 × 10⁻¹²
  > (`currents_A[Cl-]`), `2wcd-shell` 1.347 × 10⁻¹² (`currents_A[Cl-]`), `example-01` 1.650 × 10⁻¹³ (`eof_m3_s`),
  > `example-02-classical` 1.684 × 10⁻¹⁶, `example-02-epnpns` 4.493 × 10⁻¹⁶, `example-03-charged` 6.892 × 10⁻¹⁶,
  > `example-07` 1.739 × 10⁻¹⁵, `guard-constant-density` 2.246 × 10⁻¹⁶, `guard-dielectric` 1.778 × 10⁻¹⁶,
  > `guard-log` 1.783 × 10⁻¹⁶, `guard-no-inertia` 3.566 × 10⁻¹⁶, `guard-reference` 6.727 × 10⁻¹⁶, `guard-supg`
  > 2.264 × 10⁻¹⁶. All within VER-62's 10⁻⁸, and at WP6.10's run's order; no stored value is re-pinned (D7).
- [x] 6. The records: `CHANGELOG.md`, `specification/05-software-design/04-component-design.md` (§5.4.4's
  NOTE), `specification/a-traceability-matrix.md`, `docs/design/kernel.md`, `docs/project/physics-models.md`,
  `architecture-survey.md`, `modularity-findings.md` and `modularity.md` (MOD-10 `fixed`), the two knowledge
  pages of *Grounding* D4 with `knowledge/log.md`, `specification/history/holds-now.yaml`, this plan, the
  Phase 6 plan, `docs/plans/current.md`; done when the code and review say so. **Executor:** main

  > **Outcome — the records follow the tree.** Beyond the list: QR-13's text loses "until the kernel's packages
  > compose them"; `holds-now.yaml` holds BC1, BC4, BL1 and BL6 with WP6.12's clauses and no package open;
  > `architecture-survey.md`, a dated survey, gains a pointer from `physics/models.py` to its five modules in its
  > header, its reports left unedited; `modularity.md`'s measured tables, dated `97f2b3d`, keep the old path; the
  > knowledge base's §8.7 gains the single-field models' measurements; and the decisions pages.

  > **Outcome — the review (CODE_REVIEW_105).** It confirmed every finding of the hunt, fixed them in `cbb820b` and
  > dropped one test outside the test scope in `9a68c7b`; none was left to the author, so no `REV` row. The package's
  > measured cost to the review: 1 session, 7 sub-agents, 1.9 agent hours and 3 touches, against the estimate of 3 to 5
  > hours and 5 to 7 touches.

### Verification

Rows 1 to 3 are `tests/tier1/test_model_interface.py`, with its `pore_mesh`, `case_text`, `_run` and `_state`.

| Test | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| A registered list runs from a case file | 1 | VER-56; FR-20, FR-40, QR-14 | `pnp`'s list, registered in a fixture under a name of its own through `coupled_builder` with `pnp`'s declaration, runs stages 10 to 12; its state and stage-11 summary equal `pnp`'s on the same case; `restore` rebuilds a model of that name | Bitwise |
| Declared terms are those assembled | 1 | VER-56; §5.4.4 | For each registered model, `declaration(name).terms` is the display records of the built model's `terms`, in order, their names and clauses those of a table written in the test. `create` raises for a builder whose model holds another list; `register_model` raises for an empty list and for a repeated term name. `pnp`'s list without Steric flux, registered and built with the steric leaf on, has no Steric flux in `terms_in_force()`, and `pnp` has | Exact |
| The source walk | 1 | VER-56 | As today, firing on `physics/registry.py` | Exact |
| `tests/tier1/test_backend_guard.py` | 1 | VER-65; QR-13 | The modules defining a function of any registered model's terms or a closing of `coupled_slots` or `potential_slots` equal `term_modules:` in both directions and hold no backend reference | Exact |
| The carried tests of *Grounding* D3 | 1, 2 | VER-20 and each file's own | Unchanged, the form built through `compose` | Unchanged |
| `tests/tier2/test_electrostatic_benchmarks.py`, `test_stern_layer.py` | 2 | VER-12, VER-13, VER-31 | Their closed forms, the files' calls of `solve_pb_recorded` unedited | Unchanged |
| `tests/tier1/test_kernel.py`, `test_switches.py` | 1 | VER-81, VER-82 | Unchanged | Unchanged |
| Item 5's run and the land's push gate | 2 | VER-62, VER-80; VER-12 to VER-22, VER-31, VER-42, VER-77 | The stored values; each benchmark's own | 10⁻⁸; unchanged |

```bash
uv run pytest tests/tier1/test_model_interface.py tests/tier1/test_backend_guard.py \
  tests/tier2/test_electrostatic_benchmarks.py tests/tier2/test_stern_layer.py -q
```

### Out of scope

- A registrar, a list from an installed package, `register_model` leaving `nanopnp.PUBLIC`, the reference of
  registered terms: WP6.16 (BL8).
- A record of a model's field set and strategy apart from its class, and one class for the two single-field
  models: no package.
- The wall-distance field's solve against NGSolve (`physics/distance.py`): no package; VER-65's `backend:`
  list holds it.
- Deleting `prototype/wp6.09-kernel`: the author, after the merge (BJ3).

### Open questions

None.
