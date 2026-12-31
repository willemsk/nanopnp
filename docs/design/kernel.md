# Kernel design

This document specifies the registered-term kernel built in Phase 6 (FR-40; §8.2.53 BC1, BC2), designed in WP6.09 and
evaluated in a throwaway prototype. **The author approved this design on 27 November 2026 (§8.2.62 BL1 to BL10),
subject to the amendments in *As ruled* below.** ADR-005, §5.4.1, §5.4.4 and §5.5 state the authoritative design as
ruled; this page documents the slots, the switch records, the names read by the workbench and the findings from the
prototype. WP6.10 to WP6.12 implement the kernel. WP6.10 built the terms, the slots, `compose`, and the drift and
force-density readers; item 2 of [its plan](https://github.com/willemsk/nanopnp/blob/main/records/plans/phase-6/wp6.10-the-composition.md) lists the slots as built,
combining inertia and the two forces into one slot, `momentum.force`. WP6.11 built the switch records. WP6.12 turned
each registered model into a list of terms, composed the single-field models and split `physics/models.py` into five
modules, listed in D4 of [its plan](https://github.com/willemsk/nanopnp/blob/main/records/plans/phase-6/wp6.12-a-model-as-a-list-of-terms.md). Throughout this page,
*today* refers to the codebase before WP6.10, at commit `5332fbd`.

The prototype lives on the branch
[`prototype/wp6.09-kernel`](https://github.com/willemsk/nanopnp/tree/prototype/wp6.09-kernel) at `1b5f5e3`, forked from
`main` and never merged (§8.2.60 BJ3). Its code remains available until the author deletes the branch after the final
kernel package lands; the implementation packages write all production code anew.

## As ruled

The author approved the five building blocks below and prioritised a more modular, maintainable structure over holding
exact bit-level numerical results (BL1). Where the rest of this page differs, these rulings govern:

- **A moved number is re-pinned once explained** (BL2; VER-62). The implementation packages define slot boundaries and
  quadrature rules for clarity rather than mirroring today's functions. A stored walk whose value shifts is re-pinned in
  its package provided that the old pin holds to 10⁻⁸ when the named change is reverted, the shift is within 10⁻³,
  and the analytic benchmarks pass unchanged.
- **The wind reads every drift** (BL5; REV-300). No flux term carries a flag that excludes its drift from a reader.
- **No term names the backend** (BL6; MOD-10; §5.4.1). Each term takes its operators and geometry—including spatial
  dimension and axial direction—from the context, assuming neither NGSolve nor two dimensions.
- **Readers use the switch records directly**; no compatibility alias is retained. The log-variable branch becomes a
  fifth switch record, a case key that excludes PHY-23's switch (BL7; REV-298).
- **Three packages**—WP6.10 to WP6.12—deliver the kernel, with the full regression check in the third (BL3).
- **Two 3D benchmarks** follow in WP6.13, WP6.14 and WP6.16, with NUM-22's iterative solver between them in WP6.15
  (§8.2.64 BN1) and a bounded trial pricing 3D flow (BL4); **installed extension packages through one registrar** follow
  in WP6.17 (BL8, BL9).

## The kernel in brief

The kernel comprises five building blocks, each stored as a record that readers can inspect without instantiating a
model:

- **A term** represents one equation component, corresponding to a single PHY or NUM clause. It pairs its display `Term`
  from `physics/terms.py` (which already declares when it is active) with the weak-form contributions it adds. A flux
  term also states its *drift*, and a force term states its *force density*, each written once (see below).
- **A slot** represents one integral of one equation, specifying the field whose test function it takes, its integration
  domain (Ω, the fluid, or a boundary), its quadrature rule and how summed contributions combine into the integrand. The
  kernel sums a slot's active contributions and integrates once. Integrating a flux term by term can change its
  quadrature rule—because the engine estimates quadrature order from the trial and test functions in each integral
  rather than from coefficients (see NUM-07's NOTE on the `r` weight)—so a term never owns an integral.
- **A coefficient** is a corrected physical property, constructed once per assembly from its registered correction model
  (PHY-22) and shared across every term that reads it.
- **A switch** is a declarative record specifying its name, case path, validated default, the terms it activates, and
  what it requires or excludes. PHY-08's rule is expressed by placing both terms under one record.
- **A model** is a list of terms paired with a field set, a boundary vocabulary and a solve strategy (§5.4.3). A variant
  is a difference in term lists or switch values, never a subclass.

`compose(terms, slots, context)` returns the sum over all slots, in order, of one integral each, omitting any slot with
no active contribution. `context` holds the trial, test and lagged functions, the coefficients on both sides, the
measures, the mesh, the fluid region, the inputs (fixed charge, surface charge and sources) and the active species.

The two Poisson–Boltzmann rungs on the NUM-18 ladder (`pb-linear` and `pb`) and the `poisson` model retain today's
code (BJ1): the prototype composes only `CoupledModel.residual_form`, which builds `pnp`, `pnp-ns`, `epnp-ns` and every
rung past the second.

## Today's integrals as slots

The prototype's slots mirror today's integrals in today's order (`CoupledModel.residual_form` and `_flow_residual`). The
implementation packages may partition them differently and specify each quadrature rule explicitly; any resulting
numerical shift is handled according to VER-62 (*As ruled*). In the table below, "estimated" denotes NGSolve's order
derived from the trial and test functions plus the measure's bonus, while "singular" denotes the order-3+ rule
required by `1/r` forms (VER-07).

| Slot | Test | Domain | Rule | Today's function | Terms that contribute |
|---|---|---|---|---|---|
| `poisson.stiffness` | φ | Ω | estimated | `poisson_operator` | Poisson |
| `poisson.mobile_charge` | φ | fluid | estimated | `charge_source` | Poisson |
| `poisson.fixed_charge` | φ | Ω | `FixedCharge.rule_order` | `charge_source` | Poisson, from the input |
| `poisson.surface_charge` | φ | charged wall | estimated, surface | `surface_charge_term` | Poisson, from the input |
| `flux`, per species | `c_i` | fluid | estimated | `nernst_planck_residual` of `species_flux` | Nernst–Planck (diffusion), Migration, Steric flux, Dielectric decrement, Advection |
| `streamline`, per species | `c_i` | fluid | streamline bonus | the mode's `transport_term` | Stabilisation |
| `crosswind`, per species | `c_i` | fluid | crosswind bonus | the mode's `transport_term` | Stabilisation |
| `momentum.viscous` | u | fluid | estimated | `viscous_operator` | Momentum |
| `momentum.hoop` | u | fluid | singular | `viscous_operator` | Momentum (axisymmetric measure only) |
| `momentum.pressure` | u | fluid | singular | `pressure_term` | Momentum |
| `continuity` | p | fluid | singular | `continuity_term` | Velocity continuity, scaled by Variable density |
| `momentum.inertia` | u | fluid | estimated | `inertia_term` | Inertia, scaled by Variable density |
| `momentum.body_force` | u | fluid | estimated | `electrical_body_force` | Body force |
| `constraint` | p̄ | fluid | estimated | in `_flow_residual` | Pressure constraint |
| `momentum.dielectric_force` | u | fluid | estimated | `dielectric_gradient_force` | Dielectric-gradient force |
| `flow.gls_momentum`, `flow.gls_pressure` | u, p | fluid | flow bonus | the mode's `flow_term` | Stabilisation |
| `flow.grad_div` | u | fluid | flow bonus, singular | the mode's `flow_term` | Stabilisation |
| `source.<field>` | each field | Ω for φ, fluid otherwise | estimated | in `residual_form` | Sources (manufactured solutions) |

The `flux` slot is the reason D3 exists in the plan: `species_flux` previously summed diffusion, migration, the steric
part, the decrement and advection inside one bracket and negated the sum once, and the slot closes identically as
`−(Σ) · ∇v_i`. With two species, the coupled model has 4 + 3·2 + 11 slots plus a source slot for each field; any slot
with no active contribution is omitted.

The prototype established three properties of slots, none of which contradicts D3:

- **Closing belongs to the slot.** Most slots multiply the summed expression by the test function or its gradient.
  Stabilisation integrands already carry their test function, so their slots close with the identity. A term never
  chooses its own test function.
- **Contributions can vanish by geometry.** The hoop term returns nothing under a planar measure, so its slot is
  automatically omitted without a special branch in the kernel.
- **Summation order affects only round-off.** At item 1, every slot matched today's result bit for bit except PHY-23's
  two flux slots (3.0 × 10⁻¹⁶), because composition sums the bracket in a different order. At item 2, rewriting the drift
  as `c̃_i b` shifted the flux slots by at most 3.2 × 10⁻¹⁶ while leaving the stabilisation slots bit-for-bit identical.

## Coefficients and corrections

`physics/coefficients.py:NondimensionalCoefficients` is built once inside `residual_form` for the trial state and once for
the lagged state, and its constructor evaluates the driver once for every property. The kernel retains this design:
`context` holds both states' coefficients, and every term reads the same object. A correction remains its property's
registered model (PHY-22, §5.4.2); switching a correction to `none` changes the coefficient object rather than swapping
terms. A term whose entire effect is a correction—such as the steric flux—is active whenever its correction leaf is not
`none`, as `Term.correction` already specifies.

The prototype kept this design unchanged. Because its context grew to twenty fields including the inputs, the kernel
splits it into functions, coefficients on each side and inputs, so each term declares which fields it reads.

## Switches as data and PHY-08's rule

Before WP6.11, switches were hard-coded across multiple modules: `physics/models.py:SWITCHES` held a closed tuple of four
names read by the case validator, `api/project.py` and two UI screens; `io/defaults.py:SWITCH_PATHS` duplicated those
four paths; and `CoupledModel._deviations` and `io/defaults.py:deviations` independently listed deviations from the
validated default.

`io/switches.py` now holds one declarative record per switch, from which every list is derived (WP6.11):

| Switch | Case path | Default | Terms in force | Requires | Excludes |
|---|---|---|---|---|---|
| `flow` | `physics.flow` | true | Advection, Momentum, Inertia, Velocity continuity, Variable density, Body force | | |
| `migration` | `physics.migration` | true | Migration | | |
| `variable_density` | `physics.variable_density` | true | Variable density | | |
| `inertia` | `physics.inertia` | true | Inertia | | |
| `density_continuity` | `physics.density_continuity` | by rule: true with the flow and a density that a fit moves | Density continuity | `flow`, `variable_density` | |
| `dielectric_gradient_forces` | `physics.dielectric_gradient_forces` | false | Dielectric decrement, Dielectric-gradient force | `flow` | |
| `log_variables` | `numerics.log_variables` | by rule: true with the flow, but not under `willems2020` | | | `dielectric_gradient_forces` |

A term is active when every switch record that names it is true, along with every switch those records require. `flow`
also names Variable density so that Variable density is deactivated when flow is off. PHY-08 and PHY-23 bind the
dielectric-gradient force to the dielectric decrement because either term alone is thermodynamically inconsistent. The
switch record expresses this coupling once by activating both terms together; nothing can toggle one without the other
because no record names either term alone. The `requires` and `excludes` fields replace the two conflict checks in
`CoupledModel.__post_init__` without adding new ones, and the case validator rejects the same conflicts.
`variable_density` and `inertia` declare no `requires` constraint: their terms already depend on `flow` through its
record, and `epnp-ns` with `flow` off and both at their defaults must remain valid, which a `requires` constraint would
reject. The `log_variables` record activates no term, because it belongs to the numerical settings.

Two records have the fields `on_ladder` and `by_rule`, `log_variables` and `density_continuity`. `on_ladder` says that
the NUM-18 ladder takes the switch as the case sets it, where the ladder rejects every other switch set away from its
default. `by_rule` says that the default depends on the case, and the schema leaves the key unset so that a stated value
can be told from the default. `log_by_default` gives the first from the flow and the stabilisation mode (NUM-02), and
`continuity_by_default` gives the second from the flow, the variable density and a density fit that applies (PHY-07).

Each model declaration names the switch records it honours, using
the value sets in §5.4.3's NOTE. Any value set away from its default is recorded as a deviation in the manifest (FR-25),
read directly from the switch record.

## One expression and its three readers

Today, the ionic force `−S ρ ∇φ` is written in three separate places: `flow.py:electrical_body_force`,
`CoupledModel._flow_state` (for flow stabilisation) and `post/forces.py:_integrands`. PHY-23's force is duplicated in
the same three places, and inertia in three others. Likewise, `stabilisation.py:advective_velocity` duplicates
migration, the steric part and advection.

In the kernel, a flux term defines its drift `b` once and contributes `c̃_i b` to the `flux` slot; a force term defines
its force density `f` once and contributes `−f · v` to its slot. Three readers consume the same expression:

1. **The weak form**, via the term's slot contribution.
2. **The stabilisation**, which takes `b̃_i` as the sum of active drifts and `f` as the sum of active force densities.
3. **Post-processed forces** in `post/forces.py`, which evaluate the active force densities at the converged state.

The prototype implemented the first two readers: `advective_velocity` and `_flow_state` read the active terms, leaving
the operator unchanged to within 3.2 × 10⁻¹⁶. Because `post/forces.py` was outside the prototype's scope, the third
reader remained on paper until WP6.11 implemented it: the hydrodynamic consistency term is the work of all active force
densities, the electromagnetic half is the work of the ionic and dielectric densities, and eight model variants matched
their reference forces to 2.6 × 10⁻¹⁶, verified by VER-22's routes and VER-81.

**Where the prototype contradicted D4.** Not every drift was read by every reader. Today, `advective_velocity` omits
PHY-23's decrement, so the stabilisation wind and approximate residual omit part of the flux retained in the weak form.
The prototype reproduced this behaviour with a per-term flag (`in_drift=False` on the decrement), preserving the guard
walks. NUM-12's NOTE writes the wind as `b_i = z_i μ_i ∇φ̃ + D_i β_i − Pe u` without the decrement, and no clause states
whether that holds under PHY-23 because NUM-14's reference settings were recorded without it. The author ruled that the
wind must read it (BL5), so the kernel has no exclusion flag and WP6.10 amends NUM-12's NOTE.

**A fourth reader the prototype left untouched.** NUM-24's indicator current previously took each species' flux from
`nernst_planck.py:species_flux`, the same function integrated by the weak form before WP6.10, ensuring both read one
flux (PHY-23's NOTE; FR-23); since WP6.10, it integrates each species' `flux` slot closed with `ψ`. The prototype
composed the flux from drifts while leaving the indicator on `species_flux`, retaining a duplicate flux definition; that
is why the control experiment below failed at NUM-26's route check. Once the indicator reads the active drifts as D4
requires, dropping a term removes it from both paths, so the route check no longer detects a discrepancy; the stored
walks and the Tier 1 check—that omitting a term changes only its own slots—remain the guards.

## A model as a list of terms

A model consists of a field set, a boundary vocabulary, solve strategies and a list of terms. Today, three model
names—`pnp`, `pnp-ns` and `epnp-ns`—instantiate one class, `CoupledModel`, distinguished only by electrolyte switches and
`flow`, while maintaining separate display lists (`PNP_TERMS`, `PNP_NS_TERMS` and `EPNP_NS_TERMS`). In the kernel, each
is a registered list of shared terms: `pnp-ns` is `epnp-ns` with classical corrections, and `pnp` is `epnp-ns` without the
flow terms, taking its corrections from the case. A variant is simply a difference—a subset of terms or a changed switch
value—never a subclass. `ModelDeclaration.terms` is derived from this list, so the workbench's equation display and
the assembled operator share a single source.

As built by WP6.12, the three display tuples are gone: `ModelDeclaration.kernel_terms` holds each model's term list,
and `terms` exposes its display records. `EPNP_NS` is `COUPLED_TERMS`; `PNP_NS` is `variant(COUPLED_TERMS)` excluding
Steric flux, Dielectric decrement, Variable density and Dielectric-gradient force, paired with the classical records
(`CLASSICAL`) and a classical electrolyte; `PNP` is the variant excluding every term governed by `flow` plus Pressure
constraint, paired with `WITHOUT_FLOW`'s records. Setting a switch away from its default to `true` when its terms are
absent from the model's list is rejected, so a manifest never records a deviation that was not assembled.

Since WP6.12, the single-field models (`poisson`, `pb` and `pb-linear`) are also composed as one term each in
`physics/poisson.py`. The prototype did not compose them (BJ1); their checks are VER-12, VER-13 and VER-31.

**`physics/models.py`** (2,076 lines) loses the body of `residual_form`, `_flow_residual`, and the duplicated drift and
force expressions—265 lines in the prototype, replaced by a context builder of roughly 160 lines while the term
expressions move to the kernel. As built by WP6.12, it splits into five modules: protocols and declarations
(`physics/interface.py`), the coupled model class (`coupled_model.py`), the single-field model classes
(`single_field.py`), the registry containing `create`, `declaration`, `case_model`, `role_conditions` and the six
registrations (`registry.py`), and the permittivity field (`dielectric.py`). The shipped models' term lists reside
alongside their terms in `coupled.py` and `poisson.py`.

**`default_ladder`** (293 lines) continues to reference models by name, as §5.4.3's NOTE permits, since §6.5 defines
the ladder as a path through named models. Its rungs past the second already call `create` and now read their terms from
the registry; its implementation shrinks by sharing the context builder with `create`, without needing a redesign.

## The nine names the workbench reads

The workbench imports nine symbols from `physics/` (§8.2.53 BC1). The kernel keeps five in place, moves three with the
registry, and derives one:

| Name | Today | In the kernel |
|---|---|---|
| `SWITCHES` | `physics.models`, a tuple of four names | `io.switches`, a tuple of the switch records (WP6.11) |
| `Term` | `physics.terms`, re-exported by `physics.models` | Kept: the display part of a kernel term |
| `case_model` | `physics.models` | Moved to `physics.registry` (WP6.12) |
| `declaration` | `physics.models` | Moved to `physics.registry`; its `terms` derived (WP6.12) |
| `role_conditions` | `physics.models` | Moved to `physics.registry` (WP6.12) |
| `CONDITIONS` | `physics.terms` | Kept |
| `Symbol` | `physics.terms` | Kept |
| `symbols_in` | `physics.terms` | Kept |
| `written` | `physics.terms` | Kept |

The shell updates its imports for moved symbols, and no screen changes (BC1). `SWITCHES` keeps its name as a tuple of
switch records; readers inspect each record's `name` and `path` directly, with no compatibility alias retained (BL7).

## Installed packages

Installed extension packages declare custom terms, corrections, shapes or solvers (§8.2.53 BC5) under the following
design:

- **Discovery by entry point.** A package declares an entry point in the `nanopnp.extensions` group, resolving to a
  function that receives one registrar and registers extensions through it. The kernel calls
  `importlib.metadata.entry_points(group="nanopnp.extensions")` once per process on first use of any registry, ensuring
  that the CLI, the workbench and the API find the same set while processes that register nothing incur zero cost.
- **Failures are errors.** An extension that fails to import or register raises an error naming its package and version;
  it is never skipped, because a run that silently lacks a term can produce a plausible-looking wrong answer.
- **Provenance in the manifest.** Each registration records its package name and version; a run's manifest records
  every extension whose registrations the run used, with its package name and version (FR-25).
- **Unverified until tested.** Each term states the analytic case that verifies it—a VER identifier or a manufactured
  solution; any term without one is marked unverified in the manifest and on the workbench's Equations view.

As built by WP6.17 (§8.2.62 BL8; RUL-6.17-1 to RUL-6.17-3), `nanopnp.Registrar` is the sole public registration type
while the underlying registries stay private; `register_model` and `registered_models` were removed from `nanopnp.PUBLIC`
in its favour.

- **Eight doors.** The registrar exposes eight methods—`model`, `variant`, `correction_model`, `steric_model`,
  `stabilisation`, `solver`, `mesher` and `output`—one for each registry selected by a case key, so extension usage is
  always traceable from the case file. Doors for a pore shape, a charge form or a pipeline stage belong to REV-6.17-1.
  `variant(name, of, add)` appends terms to a coupled model and registers the resulting list as a standalone model.
- **The door `term`** (WP8.18; RUL-8.18-1). `term(term)` registers one term by itself, and a case composes a coupled
  model by naming its terms in `physics.terms`, which BC6 had reserved for Phase 8. `physics/registry.py` holds the
  rules once: `controls(name)` says what switches each term, `composed(of, terms)` builds the list or refuses it, and
  *Equations* draws from both. One name is one term across every package, and whether a term fits a model is read from
  the slots it adds to, never declared; a variant whose added term can never fit its base is refused (RUL-8.18-3). An
  essential term (`KernelTerm.essential`), without which its field's equation is singular, always stays (§5.4.4).
- **Single load.** `core/extensions.py:load()` reads the entry-point group once per process on any registry access; if
  loading fails, the error is retained so every subsequent read, `nanopnp env`, and every CLI command fail with that
  error and exit code 3.
- **Interface versioning.** `Registrar.API_VERSION` (1) versions the eight doors, the record types they accept and the
  arguments passed to registered callables. Each extension's entry point calls `registrar.written_for(1)` before invoking
  any door; omitting this call or passing another version is rejected with an error naming both versions. Review ensures
  the version rises on breaking changes, as no automated test enforces it. WP7.07 temporarily set the number to 0,
  keeping all versions below 1 until the first stable release, so `written_for(0)` is the current call (RUL-7.07-3;
  §5.5).
- **Code digests.** Each registration records a SHA-256 digest of the submitted code: functions' bytecode, constants,
  names, nested code objects and defaults, plus a class's methods, properties and plain data attributes. This digest is
  included in cache keys for solves, generated mesh recipes and run directories alongside the package version, so edits
  to an editable install invalidate cached results; globals, closures and called helper functions are not hashed.
- **Per-term verification.** `KernelTerm.verified_by` names the verifying analytic case and is read by `solver.terms` in
  the manifest, the workbench's Equations view and the term reference. Three built-in library terms currently state none
  (REV-6.17-2).

## §5.4.1's interface

§5.4.1 lists the types and operators a second backend must implement—`FunctionSpace`, `TrialFn`, `TestFn`, `grad`,
`dx_axi`, `ds` and `Coefficient`—which §8.2.8 H3 left unbuilt (MOD-10). The kernel structures this seam: `context` holds
the trial and test functions and coefficients, each slot holds the domain and quadrature rule, and `Measures` holds the
integration measures. These cover every name in the table except `grad`, because term bodies still use NGSolve algebra
directly (`ngs.grad`, `ngs.InnerProduct` and the coordinate `ngs.x`): in the prototype, 11 kernel functions imported
NGSolve.

Two interpretations competed: either the seam stops at context, slot and measure while terms keep NGSolve algebra until
a second backend is planned, or terms also read their operators from `context`. The author chose the second (BL6): the
3D benchmarks already require every term to take its geometry from `context`, testing that half of the seam, and the
operators add only a thin layer beside it. VER-65 verifies that no module defining a term imports the backend.

## What the prototype showed

The pass criteria were registered in the plan before any run (D5). Runs for marks (b) to (e) used the prototype's head
commit with one thread per library and `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"` on `linux-x86_64/X86_V3`.
Mark (a) ran at `0867e2d`, whose code matches the head commit (`1b5f5e3` adds only `prototype/three_d.py`).

| Mark | Command on the branch | Result | Mode |
|---|---|---|---|
| (a) The composed operator equals today's on ten variants, within 10⁻¹² | `uv run python prototype/compare_operators.py --slots` | Passed: maximum difference of 2.1 × 10⁻¹⁶ in the residual and 1.2 × 10⁻¹⁶ in the Jacobian, at `0867e2d` | `none`, `willems2020` and `supg` |
| (b) Example 01's walk within 10⁻⁸ | the thirteen walks below | Passed: 8.7 × 10⁻¹⁴ (`eof_m3_s`) | `none` |
| (c) The other twelve walks, reported | the thirteen walks | Passed: example 02 classical 2.6 × 10⁻¹⁶, ePNP-NS 2.2 × 10⁻¹⁶, example 03 charged 6.3 × 10⁻¹⁶, example 07 4.3 × 10⁻¹⁵, 2WCD charged 2.9 × 10⁻¹², 2WCD shell 1.3 × 10⁻¹²; guards: constant density 3.8 × 10⁻¹⁶, dielectric 1.8 × 10⁻¹⁶, log 2.1 × 10⁻¹⁶, no inertia 1.8 × 10⁻¹⁶ | `none` |
| | | Guards: willems2020 2.3 × 10⁻¹⁶ and SUPG 5.3 × 10⁻¹⁶ | `willems2020`, `supg` |
| (d) Example 02's ePNP-NS walk without the steric term misses | `NANOPNP_PROTOTYPE_DROP="Steric flux" uv run pytest tests/tier2/examples/test_examples_02_epnpns.py -q` | Missed as expected: `nanopnp run` exits 4 at the route check | `none` |
| (e) The push gate's selection passes | `.claude/hooks/gate.sh run` | Passed in 474 s on tree `c0171d4` | each test's own |

The ten variants are `epnp-ns` at its default; single-switch variations setting `dielectric_gradient_forces`,
`log_variables`, `stabilisation="willems2020"`, `"supg"`, `variable_density=False`, `inertia=False` and
`pressure_constraint=True`; plus `pnp-ns` and `pnp`. Each is assembled at a smooth state built from the manufactured
fields of VER-18 on a 118-element cylinder with a fixed charge, a surface charge and a source for every field so that
every slot is populated. The dielectric variant omits any solid fraction because `nearest_solid_permittivity` rejects a
mesh with no solid regions, so PHY-23's blend across a solid fraction (PHY-20's NOTE) was not compared. With
`NANOPNP_PROTOTYPE_DROP="Steric flux,Inertia"`, every variant shifts by 6.9 × 10⁻⁶ to 3.3 × 10⁻², confirming that the
comparison detects term omissions.

The thirteen walks comprise VER-62's seven walks and VER-80's six, run through their own test suites as specified in
WP6.08's plan (item 2): `uv run pytest -q -rsfE -n auto --dist loadfile` on the test files for examples 01, 02 (both
variants), 03 and 07, 2WCD's two walks and the guard numbers. All 43 tests passed with none skipped in 426 s, using
their stored meshes.

**The control.** With the steric flux dropped, all four tests in example 02's ePNP-NS file error at setup because the run
is rejected before numerical comparison: NUM-24's indicator current (6.2718 × 10⁻¹¹ A) and NUM-25's reaction flux
(6.3127 × 10⁻¹¹ A) differ by 6.5 × 10⁻³, exceeding the route tolerance of 10⁻³. Against the stored total current
(6.2876 × 10⁻¹¹ A), they drift by 2.5 × 10⁻³ and 4.0 × 10⁻³, five orders of magnitude above 10⁻⁸. This rejection shows
that the solve reads the composed form: the reaction flux is taken from the composed weak form, whereas the indicator
computes the steric flux directly from the state. Today, the route check acts as an independent safeguard against a term
dropped from the form but kept in post-processing; once the indicator reads active drifts directly, it will no longer
catch that mismatch (*A fourth reader* above).

**What the prototype does not show.** The prototype is a rapid proof of concept. Where it holds the reference numbers,
it demonstrates that the design can match them, not that the production kernel automatically will: the implementation
packages write all code anew and must pass the same marks independently (BC4). The prototype did not compose
single-field models, did not read switch records, did not update `post/forces.py` and did not compare PHY-23's blend.

## The 3D benchmark's price

CON-01 states that nothing may preclude 3D, even though no test can fail on 3D (BC5). The bounded trial (BJ2), run at
`1b5f5e3` via `uv run python prototype/three_d.py` in 7 s, established the following:

- **VER-13 solved in 3D.** VER-13's cylinder (radius 2, length 4, lateral face named `wall`), meshed with Netgen at
  `maxh=0.4` and curved to order 2, produced 2,868 tetrahedra and 4,883 unknowns. It meshed in 0.25 s and solved in
  0.07 s using today's `solve_pb_recorded` unchanged under the planar measure. Its r-weighted relative error against
  `I₀(r/λ)/I₀(a/λ)` along a mid-height radius is 3.8 × 10⁻³, compared with 1.1 × 10⁻³ on VER-13's 2D mesh of 118
  triangles and 267 unknowns.
- **VER-17's fluid meshed and sized.** Meshing the lumen and two 50 nm hemispherical reservoirs at VER-17's sizes
  (`maxh=50/12`, wall at 0.5 nm, grading 0.2) without the membrane produced 58,445 tetrahedra in 5.4 s, giving 86,802
  order-2 `H1` degrees of freedom and 260,406 unknowns across VER-17's three fields (not solved). Two tetrahedra failed
  the quality gate with a minimum gamma of 0.2701; WP6.14 runs the mesh quality gate with Netgen's `optsteps3d` set to
  8, yielding 46,443 tetrahedra, 212,466 unknowns and a minimum gamma of 0.4162. One Newton step on that mesh under
  UMFPACK required 6.00 GiB and 51.5 s, exceeding the pre-registered limits of 4 GiB and 10 s, so NUM-22's iterative
  solver comes first (BN1).
- **What rejects or mishandles a 3D mesh.** `mesh/adapter.py:from_ngsolve` rejects 3D meshes (CON-01; its message cites
  CON-04), as does every quality gate. `Measures.volume(rule_order=)` lacks a `TET` rule and silently falls back to
  NGSolve's estimate (at order 20, an explicit rule shifts the vector by 8.5 × 10⁻⁴), while `AXISYMMETRIC` applies an
  `ngs.x` weight regardless of mesh dimension. Other 2D-specific code includes the eight `OCCGeometry(dim=2)` calls in
  `mesh/` and `geometry/`; `MeshData` and `to_ngsolve`; `Measures.symmetry` and `coordinate_names`; the two-component
  velocity and hoop terms in `flow.py` and the prototype kernel; `ngs.Id(2)` in `stabilisation.py` and `post/forces.py`;
  and assuming the axial direction is the second component in `post/forces.py` or `ngs.y` in `post/indicator.py`.

The weak forms did not block the 3D trial; the integration measures and mesh adapters did. Priced in §8.3's units:

| Option | Scope | Price |
|---|---|---|
| A. VER-13 in 3D | Add a planar 3D symmetry with `TET` rules to `Measures` and reject the axisymmetric measure on 3D meshes; mesh with Netgen inside the benchmark fixture outside the 2D adapters (leaving their rejection intact), and verify convergence across three meshes as element size halves | One package after the kernel: about 3 sessions, 2 to 4 agent hours, 5 touches |
| B. A and VER-17 in 3D | Option A, plus a 3D path in the mesher, indicator current along a 3D axis, and a Newton solve of 260,406 unknowns at the coarsest size (whose direct-factorisation cost is unmeasured) | Option A, plus about two more packages: 6 sessions, 5 to 10 agent hours, 10 touches, with machine time unknown |
| C. Neither | CON-01 remains a statement that no test can fail; this list serves as its record | None |

The author chose option B, with a bounded trial that prices 3D flow (BL4). Because VER-17 solves `pnp` (potential and
ions without flow), the two-component velocity and hoop terms listed above belong to the flow trial rather than option B.

## The kernel's packages

Three packages deliver the kernel as ruled (BL3), each pushed against the per-push test selection (BA14), with the final
package running the full verification suite (BC4; BL2). This page originally proposed four packages, with the fourth
dedicated solely to the full check. Effort estimates come from measured work: the prototype composed the full coupled
model (1,405 lines across two scripts) in 0.7 agent hours across two helpers and about 15 minutes of machine time;
WP6.08 (carried) took 1.5 agent hours and 4 touches, and WP6.06 took 3.3 agent hours and 5 touches. Each production
package adds tests, review, shipping and CI, and writes all code anew.

| Package | Scope | Tier 1 | Tier 2 | Price |
|---|---|---|---|---|
| WP6.10, the composition | Implement the kernel's term, slot, contribution, context and `compose`; expose operators and geometry on `context` so no term names the backend; compose the coupled residual and remove today's body; have stabilisation read every drift and force density, and have NUM-24's indicator current read active drifts | A slot with two contributions assembles as one integral rather than term by term under a shifted rule; omitting a term changes only its own slots; the wind equals the sum of drifts; no module holding a term imports the backend | VER-14 to VER-18, VER-42 and VER-77 unchanged; VER-62's two push walks; VER-80 nightly | 3 sessions, 3 to 7 agent hours, 5 touches |
| WP6.11, switches as data and the forces | Implement the switch records, including `log_variables`; derive every list of switches and deviations from records; express the two conflict checks as `requires` and `excludes`; have `post/forces.py` read active force densities (BC3) | PHY-23's switch activates both terms or neither; every switch set away from its default appears as a deviation in the manifest | VER-22's routes unchanged; VER-80's dielectric and log guards | 3 sessions, 2 to 4 agent hours, 5 touches |
| WP6.12, a model as a list of terms, and the full check | Express `pnp`, `pnp-ns` and `epnp-ns` as term lists; compose `poisson`, `pb` and `pb-linear`; derive the declaration's `terms`; split `physics/models.py`; move the three exported names and update the shell; verify VER-62's seven walks and VER-80's six within 10⁻⁸ of their pins before merge; close MOD-10 | VER-56 restated: a model registered as a list of terms runs from a case file; a declaration's `terms` match those assembled | VER-12 to VER-22, VER-31, VER-42 and VER-77 unchanged | 3 sessions, 3 to 5 agent hours, 5 touches |

Together, these require roughly 9 sessions, 8 to 16 agent hours and 15 touches, compared with §8.3's earlier estimate of
20 sessions, 12 to 24 agent hours and 32 touches for the kernel. The 3D benchmarks follow, then installed extension
packages (BL9).

## What the author ruled

The seven choices put forward on this page and the author's rulings from 27 November 2026 (§8.2.62 in the specification
history):

1. **The design**: approved, prioritising a modular structure over preserving exact numerical pins (BL1, BL2).
2. **The decrement in the stabilisation wind** (REV-300): included in the wind, overriding this page's recommendation
   (BL5).
3. **Number of kernel packages**: three packages, overriding this page's recommendation of four (BL3).
4. **MOD-10, §5.4.1's interface**: terms read operators and geometry from `context` without naming a backend,
   overriding this page's recommendation (BL6).
5. **REV-298, the log-variable branch**: exposed as a case key and recorded as a deviation (BL7).
6. **REV-67, public registration API**: a single registrar passed to each extension entry point (BL8).
7. **The 3D benchmark**: option B, plus a bounded trial pricing 3D flow (BL4); the 3D packages precede installed
   extension packages (BL9).
