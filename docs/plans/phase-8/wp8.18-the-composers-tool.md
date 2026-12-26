# WP8.18 — The composer's tool

**Status: planned, not started, 26 December 2026.** Written by Fable 5.2 at high, for the package's signals
(RUL-p927-1, RUL-p927-2): one helper drafted it at `a9bee455b` and, resumed with the author's answers, finished it.
Lanes where they pay and a stack of linked pull requests are the author's answers before planning (RUL-p722-1;
RUL-p986-1). It inherits the Phase 8 plan's entry and its criteria 4, 10 and 12, [the audit's ledger](audit-ledger.md)
(4.4-1), [the kernel's design](../../design/kernel.md) and [the design document](../../design/workbench.md)'s *Later
tools*. Its rulings are
[RUL-8.18-1 and RUL-8.18-2](../../../specification/history/wp8.18-the-composers-tool.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.18 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer, and where this plan disagrees with it, the plan is wrong.

## In brief

**What changes.** A physics model can be put together from its terms. On the Equations screen every term becomes a
chip that shows whether it is in force and why, and that you press to switch it. Two terms that could never be
switched alone become free: the flow carrying the ions, and the ions driving the flow. As you ruled, an
installed package can also register single terms, and you can mix the terms of several packages in one model. A
composed model is an ordinary physics model, shared, forked and undone like any other, and a case file can name
its terms. The screens open with your design round: one working cut and two drawn boards.

**Cost.** About 4 sessions, 11 to 19 agent hours, and about 7 times you act: this merge, a question after the
library part's review, the round's marks and questions, the closing digest's marks, and the last merge. It arrives as
two linked pull requests, the library first.

**What could go wrong.** A composed model solves in one stage, without the continuation ladder, so on a strongly
charged pore it may not converge; nanopnp then stops and says so. Nobody has verified a model mixed from several
packages' terms as a whole; every run's record names the terms left out and added, and each package's version.
A package's term that needs the flow is never half applied: it is out while the flow is off.

**Your call.** Will you merge this plan's pull request, or name a decision to change?
*Recommendation:* merge: your two rulings settle every open choice, and the screens' details return in the round.

## Execution brief

**Scope.** The rest of FR-40: a physics model composed from registered terms as data in the case file, single terms
registered by installed packages, and the composition offered in the workbench's Physics suite, on *Equations*, after
its design round. **Depends on** nothing unmerged. **Pointers:** FR-40, FR-45, FR-25, FR-20; §5.3.1, §5.3.3, §5.4.3,
§5.4.4, §5.5; PHY-08, PHY-21, PHY-23; NUM-18; QR-13, QR-14, QR-16; WB-34, WB-38, WB-64, WB-134, WB-136, WB-142; S3;
BC6; AJ8; RUL-P8.3-5. **Amended with the plan:** VER-127, VER-128 and VER-129, new, and Appendix A's FR-40 row; the
Phase 8 plan's entry and its open decision 7; the record `specification/history/wp8.18-the-composers-tool.md`. Each
item amends the clause of the behaviour it builds.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What the composer may compose | The terms of a registered coupled model, each kept or left out, and beside them any single term that an installed package registers, the terms of several packages mixed in one model | The Phase 8 plan's open decision 7; FR-40 ("a term found in any installed package"); the recommendation kept to one model's terms; ruled by the author (RUL-8.18-1) |
| D2. A composition as data | A case names its model's terms in `physics.terms`, a list of the names that *Equations* shows. Unset, the model is the registered one of `physics.model`, which stays the base: it gives the fields, the boundary vocabulary and the builder's arguments. Each name is the base's own term of that name, else a registered single term. The terms that no display shows (the pressure constraint, the stabilisation, the sources) are never listed and always kept. The key is keyed only when set, so no stored key moves, and it is a value of the physics model's file. A term the user writes would later be one more name in this list, which is the room FR-40 asks for; no code is built for it | FR-40; S3; the design document's *Later tools* ("composer blocks as data"); the case file is the unit of reproducibility (FR-25); decided by the plan |
| D3. Which of the base's terms may be left out | A term may be left out of the list only where all four hold: it has a display record; it adds to a slot; it is not essential; and neither a switch of its own nor a correction governs it. Essential are Poisson, Nernst–Planck, Momentum and Velocity continuity, each the operator of its field's equation, without which the Jacobian is singular. A switch is a term's own where it names no essential term, so `flow` owns none and `inertia` owns Inertia. Of the shipped terms this frees Advection and Body force; every other already has its switch or its correction, which stays the one way to leave it out. A term that a package's variant added is free likewise. A refusal names the term, the reason and the key to set instead | PHY-03, PHY-04, PHY-07, NUM-04 for the essential four; PHY-08 and PHY-23 bind the dielectric decrement to the dielectric-gradient force, and their switch stays the pair's only control; `.claude/rules/physics-numerics.md` (*Assert rather than hope*); decided by the plan |
| D4. A single term from a package | A package registers a term through a new door of the registrar, `term`, into a registry of single terms, and a case adds it by naming it in the list. One name is one term: the door refuses a name already registered or held by a registered coupled model's list. Whether a term fits is derived, never declared: a term is in force only while every slot family it adds to is among the model's slots, so a term that states a force is out while the flow is off, whole and never in part, and is refused on a model that never solves the flow. Added terms are assembled after the base's, in the order registered | RUL-8.18-1; §5.5, one registrar; `kernel.py:integrals` drops a contribution to an absent slot without a word, which a mixed model would turn into a term recorded and not assembled (QR-12); decided by the plan |
| D5. When a composed model is the registered one | A list that names exactly the displayed terms of its base is the base: resolving the case drops it, so the solve's key and the built model's terms are the registered model's own. Any other list enters the solve's key in the order of D4, whatever order the file writes. The case's own hash follows its text, as for any key | The Phase 8 plan's criterion 10; §5.3.2; decided by the plan |
| D6. What a composed model records, and how it solves | The manifest lists the terms in force, as today; names the terms left out and added as a deviation that the solve contributes; and names the registration of each added term, with its package, version and digest, which also keys the solve. A composed model takes `numerics.continuation: none` alone, as a variant and as every switch off its default do, and the refusal names the key | FR-25; §5.5's NOTE on a run's extensions; NUM-18 and §6.5, the ladder a path through named models; decided by the plan |
| D7. One rule, read twice | `physics/registry.py` holds the rules of D3 and D4 once, as `controls(name)`: for each displayed term of the model and each registered single term, what switches it (a switch's path, a correction's leaf, the list, or nothing, with the reason). `composed(of, terms)` refuses by it and the workbench draws by it. `declaration(name, terms=None)` answers for a case: a composed declaration differs from its base's in its terms and its strategies alone, so only the readers of those two pass the list | QR-13, the shell holds no physics; §5.4.3's NOTE; decided by the plan |
| D8. The tool's first cut | On *Equations*, each equation's block carries a chip for each term written into it; the terms that are out stand as chips under *Terms not used*, and the registered terms the model lacks under *Terms that can be added*. A chip says whether its term is in force, out, or fixed, with the reason, and whether an analytic case verifies it. Pressing it sends the write the server named for it: the term's switch, or the list; a term that a correction governs leads to that correction's field. Focusing a chip marks the term's place in its equation. The note that composing "comes in a later phase" leaves. The round judges this cut; nothing in it binds the round | The Phase 8 plan's entry ("chips that show and switch a term and lead to its slot"); the audit's 4.4-1; WB-64; decided by the plan |
| D9. The design round | The first cut working on the charged tube of the shipped states, in five states (as shipped, a term left out, the flow off, refused beside the ladder, shared by two studies) and a sixth with a package's term added, beside two drawn boards of other designs (a table of terms; a builder of two columns), as one digest of cards; then at most two calls of questions on what stays open; the rulings as rows of the design document; the screens built as ruled; a closing digest of what the round changed | AJ8 and RUL-P8.3-5, the composer's tool keeps its round; WB-38; ruled by the author (RUL-8.18-2) |
| D10. Where a composed model lives | It is the physics model being edited, a project item like any other: made, forked, shared and taken from a library as WB-134 to WB-136 say. The Library's *Description* and *Before the run* name the terms left out and added. Choosing another registered model drops the list and says so in its notice, with *Undo* | WB-134, WB-136, WB-142; the design document's *Later tools*, amended in item 11: a composed model is a project's physics model, not a seventh name in the list of registered models; decided by the plan |
| D11. Verification | VER-127, Tier 1: the equal key and terms of D5, each refusal of D3 and D4, the fit, the records and the composed declaration's two differences. VER-128, Tier 2, from case files: without Advection the ion fields are those of `pnp`; without Body force there is no flow; a package's single term reproduces VER-85's closed form. VER-129: the chips, on the server, in component tests and in one browser test, amended by the round's rulings | FR-40 ("its own Tier 1 and Tier 2 tests"); the Phase 8 plan's criterion 10; RUL-p827-3; decided by the plan |
| D12. Delivery | A stack: part 1 (items 1 to 5: the library, with the case key, the registry, the door, the manifest, VER-127 and VER-128), part 2 (items 6 to 17: the tool, with the first cut, the round, the screens as ruled, VER-129, the guide and the records), bottom to top | Part 1 passes the gate alone and is read without a screen; ruled by the author (RUL-p986-1) |
| D13. Lanes | Serial | Part 1: serial 175 min, lanes 170 min, the reference and the extension guide beside item 2. Part 2: serial 190 min, lanes 165 min, the boards beside the first cut. Each saves under 30 min; the first cut's page reads its server's recorded answers, so point 3 of *Can it be split* fails for the larger split; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Checked at `d4743cb`; the registry of single terms (D4) at `c6e4869`, whose code is the same.

**D1.**

- `physics/coupled.py:COUPLED_TERMS` holds 16 terms, 13 with a display record. `EPNP_NS` is all of them, and `PNP_NS`
  and `PNP` are `coupled.py:variant` of it, so every composition of shipped terms is `epnp-ns` with terms left out.
- `io/switches.py:SWITCHES` holds six records. `flow` names Advection, Momentum, Inertia, Velocity continuity,
  Variable density and Body force; `variable_density`, `inertia` and `density_continuity` name one term each;
  `dielectric_gradient_forces` names Dielectric decrement and Dielectric-gradient force; `log_variables` names none.
  Steric flux is governed by its correction's leaf (`physics/terms.py:Term.correction`).
- No shipped key leaves out Advection or Body force alone. The kernel already assembles without either:
  `tests/tier1/physics/test_kernel.py` (VER-81 (b)) leaves each out of `epnp-ns` and compares the slots.
- A package adds terms only as a whole model today: `pipeline/registrar.py:Registrar.variant` calls
  `physics/registry.py:coupled_variant`, which appends `add` to a coupled model's list. No registry holds single terms:
  `coupled.py:term` looks up `COUPLED_TERMS` alone, and `pipeline/checks.py:registered_terms` lists by model.

**D2.**

- `io/case.py:Physics` is `_Strict` (`extra="forbid"`), with `model: str` and no validator of the name, because `io/`
  imports only `core`. The name is checked in `pipeline/checks.py:check_document`, so the list's names are checked
  there too, against the registries.
- `io/keying.py:KEYED_WHEN_SET` marks a field that enters a key only away from its default, and
  `io/keying.py:unkeyed` reads an optional field whose default is `None` (`electrolyte.trans_concentration_M`).
- `io/models.py:OWNERS` gives the whole `physics` block to the physics model's file, and a fork's `_merge` replaces
  a list whole, so `physics.terms` needs no rule of its own there.
- `physics/coupled_model.py:CoupledModel._in_force` reads a term with no display by name, and knows three: the
  pressure constraint and the stabilisation, each following an option of its own, and the sources, always in force.

**D3.**

- `physics/kernel.py:KernelTerm` has no field that says a term is essential; the change adds `essential: bool = False`
  and sets it on the four terms in `COUPLED_TERMS`. It is an addition to a record the extension interface takes.
- `CoupledModel.terms_in_force` keeps a term that is in the model's list and that `_in_force` admits, so a list and
  the switches are two conditions on one term. `CoupledModel.__post_init__` refuses only a switch set true away from
  its default whose terms the list lacks. `pnp-ns` admits `variable_density: true` alone while its list holds no
  Variable density, so a declaration's switch values are not derived from its list today, and the change derives
  none: a term with a switch of its own cannot leave the list.
- Corrections and Variable density add to no slot (`KernelTerm.slots` is empty): they write how other terms read
  their coefficients.
- With Body force out, `post/forces.py:_domain_force` stays consistent: the hydrodynamic half reads
  `kernel.py:force_density`, the sum of the forces in force, and the electromagnetic half subtracts the densities of
  `coupled.py:MAXWELL_FORCES` from the Maxwell stress, which holds whatever the momentum carries.
- With Advection out, the wind (`kernel.py:wind`) and NUM-24's indicator read the drifts in force, so neither keeps
  the term.

**D4.**

- `core/registry.py:Registry` takes a `door`, the `case_paths` that name an entry, and `found`, names known beside the
  registered ones. `pipeline/checks.py:REGISTRIES` lists the registries a case names an entry of;
  `checks.py:selected_values` reads a list's values one by one, and `check_document` refuses a value outside
  `Registry.options()`.
- `pipeline/case.py:_extensions` walks `REGISTRIES` and keeps `Registry.used(value)` for each value a case selects, so
  a registry of terms with the case path `physics.terms` has each added term's registration in
  `ResolvedCase.provenance["extensions"]`, in the solve's key and in the manifest, with no code of its own. A base's
  own term is in no extension's record, so `used` answers `None` for it.
- `api/reproduce.py` compares a manifest's extensions with those loaded by kind and name, whatever the kind.
  `core/extensions.py:ExtensionState.record` refuses a second registration of one kind and name, naming the earlier
  package.
- `registrar.py:_term_code` gives the code of a term that `_model_digest` hashes; the door hashes it with
  `handed_digest`.
- `coupled.py:coupled_slots` leaves out the slots of fields the model does not solve, and `kernel.py:integrals` walks
  the slots, so a contribution to an absent family is dropped. `CoupledModel._in_force` admits a displayed term that
  no switch governs whatever its slots: a variant of `pnp` whose added term states a force is listed in force today
  and assembles nothing (read from the code, not run). The change closes that for a variant too.
- `tests/tier1/pipeline/test_extensions.py` runs its claims over every registry of `REGISTRIES`, so the new door is
  held by them once its registry is listed.

**D5.**

- `pipeline/case.py:_model_options` builds the builder's options and keeps those that `declaration(...).options`
  names; `registry.py:_COUPLED_OPTIONS` gains `terms`. `io/resolved.py:ResolvedCase.provenance` records `model` and
  `model_options`, `solve_provenance` is the solve's key (`solve/stage.py:SolveStage.key`), and
  `registry.py:case_model` rebuilds the model from the two, so the list reaches the key and a restored solve with no
  other change.
- `registry.py:create` passes its keywords to the builder and then refuses a model whose terms are not its
  declaration's. `registry.py:coupled_builder`'s `build` hands its keywords to `CoupledModel`, which has a field
  `terms`, so a `terms` keyword must be taken out in `create` and answered by `composed`.
- `io/artefact.py:CaseArtefact` hashes the document, for the manifest's `case_hash` and for the forecast of a stage
  that does not forecast itself (`pipeline/run.py`). `SolveStage.key` does not read it.

**D6.**

- `io/manifest.py` writes `solver.terms` from `pipeline/run.py`'s `terms_in_force(case_model(...))`, each with its
  clause and its case, and `solver.physics_switches` is the dump of the `physics` block.
- The manifest's deviations are `io/defaults.py:deviations` over `SWITCH_PATHS`, a comparison of the document with
  the validated case, and what a stage contributes through `core/stages.py:ContributesDeviations`.
  `solve/stage.py:SolveStage` contributes none today. A list equal to its base's is no deviation, which the document
  cannot tell, so the solve's stage tells it from its artefact's `model_options`.
- `registry.py:coupled_variant` gives a variant `strategies=("none",)`. `pipeline/checks.py:_check_strategy` refuses
  another strategy, and `_check_ladder_can_honour` already refuses the ladder beside any switch off its default.
- `sweep/plan.py:WARM_START_BARRIERS` names `physics.model` and `physics.flow` for the declared set of fields. A
  list changes no field, so it is no barrier.

**D7.**

- `registry.py:declaration` has 36 callers outside `physics/`. A composition changes `kernel_terms` and `strategies`
  alone, so the callers that read `options`, `switches`, `unread`, `solids`, `coefficients`, `transport`,
  `wall_distance`, `reports_newton` or `title` stay as they are.
- The readers that pass the list: `pipeline/case.py:resolve` (`ResolvedCase.declaration`),
  `pipeline/checks.py:_check_strategy`, `api/project/studies.py:ProjectStudies.ladder_off` and `_needs_none`,
  `gui/workbench/suites/physics.py:_equations`, and `gui/web/physics.py:PhysicsModel._own_model`, which builds the
  stand-in model.
- `api/project/models.py:ProjectModels.choose_physics` collects the values that another model refuses and writes them
  at once through `set_values`; the list joins them.

**D8.**

- `gui/workbench/suites/physics.py:_equations` builds the scene from `physics/terms.py:written`, which writes one
  equation per host term and joins each part in force into its host's placeholders. A chip of a part therefore has a
  place inside its host's equation, and a host's chip has the whole block.
- `gui/workbench/scenes.py:EquationBlock` holds `id`, `title`, `latex`, `defines`, `notes` and `unverified`;
  `web/plugins/views/equations/view.ts` draws it, with *Unverified* beside the title.
- `web/src/frame/Math.tsx` typesets with KaTeX 0.19.1 (`web/vendor/katex`) under `strict: "ignore"` and no `trust`.
  KaTeX's `\htmlData` marks a part of a formula once `trust` admits that command (checked in KaTeX's documentation
  with Context7), which is how a chip finds its term's place.
- The kit has no chip control: `gui/workbench/forms.py:FormField.kind` lists ten kinds, none a chip, and the view's
  own buttons are the precedent (`web/plugins/study/map.ts`).
- A view writes and leads today: `web/plugins/views/map/view.ts` sends its source plugin's `pick` and runs
  `app:show-field` with the `{item, field}` it answers, and `web/src/frame/commands.ts:focusField` unfolds, scrolls
  and focuses. The form's write is `physics/set`, admitted in `web/tests/writes.json` with `field` and `value`, so a
  chip needs no new write.
- The note is `suites/physics.py:COMPOSER`, drawn by `_Form._equations` as the form's last section, and the recorded
  answers under `web/tests/answers/` hold its text. The glossary's *Later phase* stays: Meso's and Continuum's forms
  use it.

**D9.**

- `.claude/scripts/gui/physics.states.json` draws the project `charged-tube`, an NaCl case, where AJ8 named example
  01's. Drawn boards are pages under `docs/design/concepts/<topic>/`, which `/np-gui render` shoots. The digest and
  its marks are `/np-gui publish` and `collect`, which a helper hands back as `PUBLISH` and `MARKS`.

**D10.**

- `gui/web/library.py:_physics_line` writes a physics model's *Description* from `declaration(model).title`, the salt
  and the concentration. `gui/workbench/suites/study.py` lists the physics of *Before the run* (`BEFORE`).
- `gui/web/fields.py:FIELDS` gives each case path its label, from which `gui/workbench/history.py` names an undo
  step, and `gui/web/screens.py`'s `Tool("equations", ...)` lists the paths its form may write; `physics.terms` is in
  neither yet.

**D11.**

- Tier 1 obtains its objects from helpers that exist: `tests/tier1/pipeline/test_case_leaves.py:fingerprint` resolves
  a case mapping and applies the top rung's residual to a fixed state;
  `tests/tier1/physics/test_model_interface.py` has `case_text`, `pore_mesh` and `_run`, which walk a case file
  through stages 10 to 12 on a small mesh; `tests/tier1/physics/test_kernel.py:_slot_vectors` gives a term list's
  vector per slot; `tests/tier1/pipeline/test_extensions.py` has `_added`, `isolated` and `_declared`, a term, a
  scoped state and a registrar.
- Tier 2 follows `tests/tier2/mesh/test_installed_package.py`, which installs `tests/conftest.py`'s fixture
  distribution (`FIXTURE_EXTENSION_SOURCE`, two variants of `pnp` with the term *Extra migration*), writes a case file
  over a pore meshed by `mesh/primitives.py:mesh_cylinder_pore` and solves it with `continuation: none`.
  `tests/tier2/physics/test_wall_surface_charge.py:_pore_case` writes a `pnp-ns` case over `geometry.pore` with
  `boundary_conditions.wall_charge_C_m2`, runs it with `Session.run(..., upto="solve")` and reads the solved fields
  through `post/export.py:restored`.
- The highest identifier in use was VER-126.

### Implementation details

**Item 1, the rule and the registry.**

- `coupled.py:slot_families(fields)` returns the names of `coupled_slots(("x",), fields, None, ())`, with `FLUX` and
  `FORCE` among them where their slots are. A term fits a set of fields where `set(term.slots)` is within it.
- `CoupledModel._in_force` returns False for a displayed term that does not fit the model's own fields, after its
  switches and before its correction.
- `registry.py:TERMS` is `Registry("term", door="term", case_paths=("physics.terms",), found=...)`, where `found`
  gives the displayed names of every coupled model in `_COUPLED_ARGUMENTS`, so `options()` is every name a list may
  hold. `Registrar.term(term)` opens the door, refuses a term with no display record (as `coupled_variant` does) or
  whose name `found` gives, registers it and records `Registration(kind="term", name=term.name, ...)` with
  `handed_digest(*_term_code(term))`. `coupled_variant` refuses an added term whose name `TERMS` gives to another
  term.
- `registry.py:controls(name)` returns one `Control(term, by, path, why)` per displayed term of the coupled model
  `name`, then one per term of `TERMS.order()` that its list lacks. `by` is `"switch"` with the path of the term's
  own switch; `"correction"` with its leaf; `"list"` with `physics.terms`; or `"fixed"` with `why`, one sentence in
  plain words: essential, adds to no slot, or, for a registered term, a slot family that no admitted value of the
  model's switches brings (`pnp` and a force). A term's own switch is the first record of `governing(name)` that
  names no essential term.
- `registry.py:composed(of, terms)` returns the base's `Model` where the names are exactly its displayed ones, in
  any order. Otherwise it returns `Model(coupled_builder(of, kept, **_COUPLED_ARGUMENTS[of]), replace(declaration(of),
  kernel_terms=kept, strategies=("none",)))`, where `kept` is the base's terms without those left out, in the base's
  order, then the added terms in `TERMS.order()`. It refuses with `InvalidValueError(case_paths=("physics.terms",),
  rule=...)`: a base outside `_COUPLED_ARGUMENTS`; a name that is neither; a term left out or added whose control is
  not `"list"`, with the control's `why` or the key to set. It keeps no cache, because `Registry.scoped` restores
  entries under it.
- `registry.py:with_term(of, terms, name, kept)` returns the list that `composed` accepts with `name` in or out, as
  names in D4's order, or None where the result is the base; the workbench's writes are computed with it.
- `declaration(name, terms=None)` returns `composed(name, terms).declaration` where `terms` is given. `create` takes
  `terms` out of its keywords and reads its registration from `composed`.

**Item 2, the key.**

- `Physics.terms: Annotated[tuple[str, ...] | None, KEYED_WHEN_SET] = None`, validated to hold at least one name and
  none twice (`RuledValueError`, rule `§5.3.1`).
- `REGISTRIES` gains `TERMS`. `_check_terms(document)` runs before `_check_physics_switches`, calls `composed` and
  re-raises its refusal as `CaseValidationError` with the case paths `physics.terms` and `physics.model`.
- `_model_options` adds `terms`, the names of `composed(...).declaration.kernel_terms` that have a display, only
  where `composed` returned another model than the base's.
- `SolveStage.deviations(inputs)` reads `inputs.require(self.name).parameters["model_options"]`; with `terms` there
  it returns one `ContributedDeviation("physics.terms", ...)` whose sentence names the terms left out and the terms
  added against `declaration(model)`, and otherwise none.
- `choose_physics` sets `physics.terms` to None in `wanted` where the file holds one.
- §5.3.1 gains the key in its listing and a NOTE (the names, the base, the order, the equal list, the refusals);
  §5.3.3 the contributed deviation; §5.4.3's NOTE the composed declaration and its one strategy.

**Item 4, VER-128.** The case is `_pore_case`'s shape: `pnp-ns`, classical, 0.1 M, a cylinder of radius 5 λ_D, a bias
of 25 mV, `numerics.continuation: none`, `numerics.nonlinear.rtol: 1e-9`, and a wall charge of −0.01 C m⁻². If the
cold rung does not converge, halve the charge, at most three times; if it still does not, stop and hand back
`BLOCKED`. If `pnp-ns` and `pnp` differ in the current by less than 10⁻⁶ relative, double the bias once, then stop
likewise. No bound of the row moves. `FIXTURE_EXTENSION_SOURCE` gains `registrar.term(_term("VER-85"))` under a
name of its own, *Extra migration alone*.

**Item 6, the scene.** `physics/terms.py:Written` gains `marked`, the equation with each joined part wrapped as
`\htmlData{term=<k>}{...}`, `k` the part's index in `joined`. `scenes.py:EquationBlock` gains `marked: str` and
`terms: list[EquationTerm]`; `EquationsScene` gains `out` and `offered`, lists of `EquationTerm`. An `EquationTerm`
holds `name`, `state` (`on`, `off` or `fixed`), `why` (None while on), `verified: bool`, `mark` (the `k` of its place,
None for a host or a term not written), `write` (`{field, value}` for `physics/set`, or None) and `leads` (`{item,
field}`, or None). `_equations` fills them from `controls` and `PhysicsModel.term_state`: a switch's write is its path
and the other value; the list's write is `physics.terms` and `with_term`'s answer; a correction's chip has `leads`
alone; a switch that `PhysicsModel.held` holds gives `fixed` with that reason. *Terms not used* and its sentences
leave for `out`. `screens.py`'s tool gains the path `physics.terms`, and `FIELDS` the row `Field("Terms", "list")`;
`_Form._equations` leaves the path out of its sections, because the chips are its control.

**Item 7, the page.** `Math.tsx`'s options gain `trust: (context) => context.command === "\\htmlData"`.
`equations/view.ts` typesets `marked`, keeps `latex` for *Copy LaTeX*, and draws each `EquationTerm` as a `button`
with `aria-pressed` for `on` and `off`, `aria-disabled` and its `why` as its description for `fixed`, and the
*Unverified* mark inside the chip where `verified` is false. A press sends the scene's `write` through the source
plugin's `set`, as `map/view.ts` sends `pick`, or runs `app:show-field` with `leads`. Focus and hover set
`data-marked` on the element that carries `data-term=<k>`, or on the block for a host. Record every answers folder
that holds an Equations form or scene (`grep -rl "physics-equations\|physics-pane-.*-equations" web/tests/answers`)
with `uv run just web-answers <suite>/<state>`, the gallery's folder that `equations.test.ts` reads among them.

**Item 9, the round's cards.** States in `physics.states.json` on `charged-tube`: `composer-shipped`,
`composer-left-out` (Advection out), `composer-flow-off`, `composer-refused` (a study on the ladder),
`composer-shared` (the model under two studies) and `composer-added`, each light and dark at 1440 × 900.
`composer-added` is rendered with `tests/conftest.py`'s fixture distribution written to a folder on `PYTHONPATH`,
which `render_workbench.py` hands to its server; if the server does not load it, draw that card as a third board.
Boards: `docs/design/concepts/composer/a-terms-table.html` and `b-builder.html`, on `board.css`.

| Part | Items | Writes | Test files |
|---|---|---|---|
| 1 | 1 to 5 | `src/nanopnp/{physics,pipeline,io,solve,core,api/project,cli}/`, `specification/05-software-design/`, `docs/guide/{case-files,extensions}.md` | `tests/tier1/physics/test_composition.py`, `tests/tier1/pipeline/test_case_terms.py`, `tests/tier2/physics/test_composed_models.py` |
| 2 | 6 to 17 | `src/nanopnp/gui/`, `src/nanopnp/physics/terms.py`, `web/`, `docs/design/`, the records | `tests/tier1/gui/test_gui_physics_side.py`, `web/tests/views/equations.test.ts`, `web/tests/suites/physics.test.ts`, `tests/gui/suites/test_gui_physics.py` |

### Work items

- [ ] 1. The rule and the registry of terms (D3, D4, D7): `physics/kernel.py`, `physics/coupled.py`,
  `physics/coupled_model.py`, `physics/registry.py`, `pipeline/registrar.py`, `core/extensions.py`; §5.4.4's NOTE
  (an essential term; a term's fit), §5.5's NOTE and table (the door `term`); done when
  `tests/tier1/physics/test_composition.py`, `tests/tier1/pipeline/test_extensions.py`,
  `tests/tier1/physics/test_model_interface.py`, `tests/tier1/physics/test_kernel.py` and
  `tests/tier1/physics/test_switches.py` pass. **Executor:** main
- [ ] 2. The case key, its checks, its key and its record (D2, D5, D6, D7, D10): `io/case.py`,
  `pipeline/checks.py`, `pipeline/case.py`, `solve/stage.py`, `api/project/models.py`, `api/project/studies.py`, and
  D7's two readers in the workbench, `gui/workbench/suites/physics.py:_equations` and
  `gui/web/physics.py:PhysicsModel._own_model`, so that part 1 alone writes a composed model's equations from its
  own terms; §5.3.1, §5.3.3 and §5.4.3's NOTE; `docs/guide/case-files.md`; done when
  `tests/tier1/pipeline/test_case_terms.py`, `tests/tier1/pipeline/test_keying.py`,
  `tests/tier1/pipeline/test_case_leaves.py`, `tests/tier1/io/test_case_json_schema.py`,
  `tests/tier1/api/test_models.py`, `tests/tier1/physics/test_model_interface.py` and
  `tests/tier1/gui/test_gui_physics_side.py` pass. **Executor:** main
- [ ] 3. Compaction checkpoint. **Executor:** main
- [ ] 4. VER-128 and the references (D11): `tests/tier2/physics/test_composed_models.py`, `tests/conftest.py`,
  `specification/07-verification/03-tier-2.md` (VER-128's row names the test file, which VER-79 refuses before it exists),
  `cli/reference.py` (the terms reference gains *Switched by*, from `controls`, and the registered single terms),
  `docs/guide/extensions.md` (the door, and a term's fit); done when `tests/tier2/physics/test_composed_models.py`
  and `tests/tier2/mesh/test_installed_package.py` pass and `uv run just docs` builds. **Executor:** main
- [ ] 5. Close part 1 (D12); done when it lands and its pull request is open. **Executor:** main
- [ ] 6. The first cut on the server (D8, D10): `physics/terms.py`, `gui/workbench/scenes.py`,
  `gui/workbench/suites/physics.py`, `gui/web/physics.py`, `gui/web/fields.py`, `gui/web/screens.py`,
  `gui/web/library.py`, `gui/workbench/suites/study.py`; done when `tests/tier1/gui/test_gui_physics_side.py`,
  `tests/tier1/gui/test_gui_history.py`, `tests/tier1/gui/test_gui_library_side.py` and
  `tests/tier1/gui/test_gui_study_side.py` pass. **Executor:** main
- [ ] 7. The first cut on the page (D8): `web/src/scenes.d.ts`, `web/src/frame/Math.tsx`,
  `web/plugins/views/equations/view.ts`, `.claude/scripts/gui/gallery/gallery.py`, the recorded answers; done when
  `uv run just web-test web/tests/views/equations.test.ts web/tests/suites/physics.test.ts` passes and, `ci`,
  `tests/gui/suites/test_gui_physics.py` and `tests/gui/views/test_gui_views_others.py`. **Executor:** main
- [ ] 8. Compaction checkpoint. **Executor:** main
- [ ] 9. The round's cards (D9): `.claude/scripts/gui/physics.states.json`, `docs/design/concepts/composer/`; the
  digest (`/np-gui publish composer`); done when the digest is published. **Executor:** main
- [ ] 10. Compaction checkpoint; the round (D9): the marks collected, the questions asked, the record in
  `docs/design/reviews/`; done when each card has its verdict and each question its answer. **Executor:** main
- [ ] 11. The rulings (D9, D10): `docs/design/workbench.md` (new rows, *Later tools*, the Equations row of *Tools*),
  the ruling record's rows, VER-129 as ruled, `audit-ledger.md`; done when `uv run just docs` passes.
  **Executor:** main
- [ ] 12. The screens as ruled (D8, D9): the files of items 6 and 7; done when
  `tests/tier1/gui/test_gui_physics_side.py` and
  `uv run just web-test web/tests/views/equations.test.ts web/tests/suites/physics.test.ts` pass and, `ci`,
  `tests/gui/suites/test_gui_physics.py` and `tests/gui/views/test_gui_views_others.py`. **Executor:** main
- [ ] 13. Compaction checkpoint. **Executor:** main
- [ ] 14. The measures (criterion 4): the round's states kept in `physics.states.json`; a `RUN`, a miss fixed or
  put to the author (RUL-P7.1-8); done when `docs/design/audit/wp8.18.json` holds K1 to K4 and K11 and the land's
  push gate passes. **Executor:** main
- [ ] 15. Records: `changelog.d/wp8.18.md` (the key, the door, `KernelTerm.essential`, `EquationBlock`'s fields);
  `docs/guide/workbench/physics.md` (composing a model); `docs/guide/plugins.md`; `docs/design/kernel.md` (the
  door); `knowledge/07-software-stack/the-physics-suite-served-to-the-rebuilt-workbench.md` and its log note; the
  ledger's 4.4-1; Appendix A's FR-40 row; the Phase 8 plan's delivered line; `current.md`; done when the code and
  review say so. **Executor:** main
- [ ] 16. The closing digest (`/np-gui publish`), of what the round changed; done when its marks are collected.
  **Executor:** main
- [ ] 17. The verdicts: each fault fixed, each wish a review item in `docs/project/review/`; done when each card
  has its line. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/physics/test_composition.py` | 1 | VER-127 (b), (c), (d), (f); FR-40 | `composed` and `controls` over the registered coupled models and terms made by `test_extensions.py:_added` under `MODELS.scoped()` and `TERMS.scoped()`; slot vectors from `test_kernel.py:_slot_vectors`; one assertion per refused term of (c), by name | Entry for entry outside a term's families; more than 10⁻⁸ of the largest entry inside (VER-81 (b)'s) |
| `tests/tier1/pipeline/test_case_terms.py` | 1 | VER-127 (a), (c)'s case refusals, (e), (g); criterion 10 | Case mappings resolved as `test_case_leaves.py:fingerprint` does, and case files walked through stages 10 to 12 with `test_model_interface.py`'s `case_text`, `pore_mesh` and `_run`; the stage-10 key, `model_options`, the terms by identity, the manifest's `solver.terms` and deviations, the restored model's terms | Exact |
| `tests/tier1/pipeline/test_extensions.py` | 1 | VER-127 (d), (e) | The door through `_declared` in `isolated`: its three refusals, the registration's kind and digest, and the file's claims over `REGISTRIES`, which now reach the door | Exact |
| `tests/tier1/api/test_models.py` | 1 | VER-127 (g) | A project made in `tmp_path` by the file's own helper; the model's file before and after `choose_physics`, and `ladder_off` | Exact |
| `tests/tier1/gui/test_gui_physics_side.py` | 1 | VER-127 (g) | The file's `bench`, its model's file given a list without Advection: the scene's blocks against `written` over the composed declaration's terms | Exact |
| `tests/tier2/physics/test_composed_models.py` | 2 | VER-128 (a) to (c) | Case files run by `Session.run`, the fields read through `restored` and the fixture distribution installed as `test_installed_package.py` does; (a), (b) against the same case as `pnp`, (c) against VER-17's closed form times 1.5 | (a), (b) 10⁻⁸ relative, from NUM-16's stop at 10⁻⁹ on each of two solves; (c) 2 %, VER-85's |
| `tests/tier1/gui/test_gui_physics_side.py` | 1 | VER-129 (a) to (e) | The file's `bench`; each chip against `controls` and `term_state`; each chip's `write` sent as it stands, the model's file read back; `marked` against `latex` | Exact |
| `web/tests/views/equations.test.ts`, `web/tests/suites/physics.test.ts` | component | VER-129 (f) | `mountView` over `gallery/equations` and `openPage("physics/charged-tube")`: the chips, the write sent, the mark on focus | Exact |
| `tests/gui/suites/test_gui_physics.py` | `gui` | VER-129 (g) | `gui_physics.served` after `reset_physics`: Advection left out, followed to the file, through a reload and an undo | Exact |

### Out of scope

- The continuation ladder ending at a composed model: the next change of NUM-18, by the project's re-plan
  (RUL-P8.4-13).
- A term the user writes in the workbench: no amendment of QR-13 or RSK-15 is planned (S3); the project's re-plan.
- A composition of a model of one field (`poisson`, `pb`, `pb-linear`), each one term: the project's re-plan.
- A study's own override of `physics.terms` drawn in Study: the file takes it as any value; a screen for it is the
  next change of Study's setup, by a review item of item 17 if the round asks.
- A sweep over lists of terms: the next change of the sweeps, by a review item if asked.
- A stable version of the extension interface for the new door: the author, when asked for (RUL-P8.3-6;
  RUL-7.07-3).

### Open questions

None. The screens' details are the round's (items 9 to 11), not this plan's.
