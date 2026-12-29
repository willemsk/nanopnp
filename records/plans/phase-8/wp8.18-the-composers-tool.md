# WP8.18 — The composer's tool

**Status: delivered, 26 December 2026.** Written by Fable 5.2 at high, for the package's signals
(RUL-p927-1, RUL-p927-2): one helper drafted it (`docs: WP8.18 plan draft`) and, resumed with the author's answers,
finished it; a fresh helper on Fable 5.2 at high, the author's choice, fixed the findings of
[the plan's review](../../code_reviews/wp8.18.md).
Lanes where they pay and a stack of linked pull requests are the author's answers before planning (RUL-p722-1;
RUL-p986-1). It inherits the Phase 8 plan's entry and its criteria 4, 10 and 12, [the audit's ledger](audit-ledger.md)
(4.4-1), [the kernel's design](../../../docs/design/kernel.md) and [the design document](../../../docs/design/workbench.md)'s *Later
tools*. Its rulings are
[RUL-8.18-1 to RUL-8.18-6](../../../specification/history/wp8.18-the-composers-tool.md).

**Delivered.** A physics model is composed from registered terms (FR-40): a case names them in `physics.terms`, an
installed package registers single terms through the door `term`, and one list may mix several packages'. On *Equations*
each equation has a card with a chip for each term and switch, beside the column *Terms you can add* (WB-156, WB-157),
and every force that the solve applies is named (WB-158). VER-127 to VER-129 hold in the files under *Verification*, and
the states meet every mark of criterion 4 ([the audit](../../design/audit/wp8.18.json);
[the criteria](../../design/audit/wp8.18-criteria.md)). The author's round chose the design
([its record](../../design/reviews/2026-12-26-composer.md)), and all ten cards of the closing digest were kept
([the record](../../design/reviews/2026-12-26-composer-2.md)). Part 1 is reviewed
([the report](../../code_reviews/wp8.18-2.md)), and part 2 ([the report](../../code_reviews/wp8.18-3.md)). Open:
[REV-8.18-1](../../project/review/REV-8.18-1.md) and [REV-8.18-2](../../project/review/REV-8.18-2.md). Live: a composed
model solves without the continuation ladder (NUM-18), and what else the
[phase plan](phase-8-the-workbench-rebuilt.md)'s entry lists.

> **Outcome — the cost.** By `usage.py --summary` at part 2's review: 2 sessions, 20 sub-agents, 5.7 agent hours and 14
> touches (0.28 M Fable, 0.68 M Opus and 0.07 M Sonnet tokens out, 162 M cached), against an estimate of about 4
> sessions, 11 to 19 agent hours and about 7 touches. Seven first windows of `/np-implement` read over the 10,000-word
> limit (11,637 to 24,513 words).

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
| D2. A composition as data | A case names its model's terms in `physics.terms`, a list of the names that *Equations* shows. Unset or null, the model is the registered one of `physics.model`, which stays the base: it gives the fields, the boundary vocabulary and the builder's arguments. Each name is the base's own term of that name, else a registered single term. The terms that no display shows (the pressure constraint, the stabilisation, the sources) are never listed and always kept. The key is keyed only when set, so no stored key moves, and it is a value of the physics model's file. A term the user writes would later be one more name in this list, which is the room FR-40 asks for; no code is built for it | FR-40; S3; the design document's *Later tools* ("composer blocks as data"); the case file is the unit of reproducibility (FR-25); decided by the plan |
| D3. Which of the base's terms may be left out | A term may be left out of the list only where all four hold: it has a display record; it adds to a slot; it is not essential; and neither a switch of its own nor a correction governs it. Essential are Poisson, Nernst–Planck, Momentum and Velocity continuity, each the operator of its field's equation, without which the Jacobian is singular. A switch is a term's own where it names no essential term, so `flow` owns none and `inertia` owns Inertia. Of the shipped terms this frees Advection and Body force; every other already has its switch or its correction, which stays the one way to leave it out. A term that a package's variant added is free likewise. A refusal names the term, the reason and the key to set instead | PHY-03, PHY-04, PHY-07, NUM-04 for the essential four; PHY-08 and PHY-23 bind the dielectric decrement to the dielectric-gradient force, and their switch stays the pair's only control; `.claude/rules/physics-numerics.md` (*Assert rather than hope*); decided by the plan |
| D4. A single term from a package | A package registers a term through a new door of the registrar, `term`, into a registry of single terms, and a case adds it by naming it in the list. One name is one term, by one rule in both directions: the door refuses a name already registered, and one that a registered coupled model's list gives to another term; a variant is refused an added term whose name the registry gives to another term; and a package may register one term singly and inside a variant, in either order. Whether a term fits is derived, never declared: a term is in force only while every slot family it adds to is among the model's slots, so a term that states a force is out while the flow is off, whole and never in part, and is refused on a model that never solves the flow. Added terms are assembled after the base's, in the order registered | RUL-8.18-1; §5.5, one registrar; `kernel.py:integrals` drops a contribution to an absent slot without a word, which a mixed model would turn into a term recorded and not assembled (QR-12); decided by the plan |
| D5. When a composed model is the registered one | A list that names exactly the displayed terms of its base is the base: resolving the case drops it, so the solve's key and the built model's terms are the registered model's own. Any other list enters the solve's key in the order of D4, whatever order the file writes. The case's own hash follows its text, as for any key | The Phase 8 plan's criterion 10; §5.3.2; decided by the plan |
| D6. What a composed model records, and how it solves | The manifest lists the terms in force, as today; names the terms left out and added as a deviation that the solve contributes; and names the registration of each added term, with its package, version and digest, which also keys the solve. A composed model takes `numerics.continuation: none` alone, as a variant and as every switch off its default do; its refusal names `physics.terms`, says to set `numerics.continuation: none` or to remove the list, and offers no other model | FR-25; §5.5's NOTE on a run's extensions; NUM-18 and §6.5, the ladder a path through named models; decided by the plan |
| D7. One rule, read twice | `physics/registry.py` holds the rules of D3 and D4 once, as `controls(name)`: for each displayed term of the model and each registered single term, what switches it (a switch's path, a correction's leaf, the list, or nothing, with the reason), and which other switch must be on for its slots to exist. `composed(of, terms)` refuses by it, and the workbench draws by it and takes from it its reason for a term out of force, which is therefore the solve's. `declaration(name, terms=None)` answers for a case: a composed declaration differs from its base's in its terms and its strategies alone, so only the readers of those two pass the list | QR-13, the shell holds no physics; §5.4.3's NOTE; decided by the plan |
| D8. The tool's first cut | On *Equations*, each equation's block carries a chip for each term written into it; the terms that are out stand as chips under *Terms not used*, and the registered terms the model lacks under *Terms that can be added*. A chip says whether its term is in force, out, or fixed, with the reason, and whether an analytic case verifies it. Pressing it sends the write the server named for it: the term's switch, or the list; a term that a correction governs leads to that correction's field. A chip whose term another control than its own keeps out, as the flow's switch does Inertia's, says so, switches nothing and leads to that control. With Body force out, the momentum's right side is written zero, and a force still in force is written in a block of its own. Focusing a chip marks the term's place in its equation. The note that composing "comes in a later phase" leaves. The round judges this cut; nothing in it binds the round | The Phase 8 plan's entry ("chips that show and switch a term and lead to its slot"); the audit's 4.4-1; WB-64; decided by the plan |
| D9. The design round | The first cut working on the charged tube of the shipped states, in five states (as shipped, a term left out, the flow off, refused beside the ladder, shared by two studies) and a sixth with a package's term added, beside two drawn boards of other designs (a table of terms; a builder of two columns), as one digest of cards; then at most two calls of questions on what stays open; the rulings as rows of the design document; the screens built as ruled; a closing digest of what the round changed | AJ8 and RUL-P8.3-5, the composer's tool keeps its round; WB-38; ruled by the author (RUL-8.18-2) |
| D10. Where a composed model lives | It is the physics model being edited, a project item like any other: made, forked, shared and taken from a library as WB-134 to WB-136 say. The Library's *Description* and *Before the run* name the terms left out and added. Choosing another registered model drops the list and says so in its notice, with *Undo* | WB-134, WB-136, WB-142; the design document's *Later tools*, amended in item 11: a composed model is a project's physics model, not a seventh name in the list of registered models; decided by the plan |
| D11. Verification | VER-127, Tier 1: the equal key and terms of D5, each refusal of D3 and D4, the fit, the records and the composed declaration's two differences. VER-128, Tier 2, from case files: without Advection the ion fields are those of `pnp`; without Body force there is no flow; a package's single term reproduces VER-85's closed form. VER-129: the chips, on the server, in component tests and in one browser test, amended by the round's rulings | FR-40 ("its own Tier 1 and Tier 2 tests"); the Phase 8 plan's criterion 10; RUL-p827-3; decided by the plan |
| D12. Delivery | A stack: part 1 (items 1 to 5: the library, with the case key, the registry, the door, the manifest, VER-127 and VER-128), part 2 (items 6 to 19: the tool, with the first cut, the round, the screens as ruled, VER-129, the guide and the records), bottom to top | Part 1 passes the gate alone and is read without a screen; ruled by the author (RUL-p986-1) |
| D13. Lanes | Serial | Part 1: serial 175 min, lanes 170 min, the reference and the extension guide beside item 2. Part 2: serial 190 min, lanes 165 min, the boards beside the first cut. Each saves under 30 min; the first cut's page reads its server's recorded answers, so point 3 of *Can it be split* fails for the larger split; ruled by the author (RUL-p722-1) and decided by the plan |
| D14. What part 1's review left open | Both findings are fixed in part 2: item 18 refuses a package's variant whose term can never fit its base, and item 19 keeps the momentum from being shown with a zero force while the solve applies one | [The review](../../code_reviews/wp8.18-2.md); ruled by the author (RUL-8.18-3, RUL-8.18-4). The round settled how item 19 does it: the screen names the force |

### Grounding

Checked at `d4743cb` (`fix: close the review gaps in WP8.17's part 3`), whose `src/`, `web/` and `tests/` are those
of the plan's commits; the facts that the plan's review added, at `45fbf85be`.

**D1.**

- `physics/coupled.py:COUPLED_TERMS` holds 16 terms, 13 with a display record. `EPNP_NS` is all of them, and `PNP_NS`
  and `PNP` are `coupled.py:variant` of it, so every composition of shipped terms is `epnp-ns` with terms left out.
- `io/switches.py:SWITCHES` holds six records. `flow` names Advection, Momentum, Inertia, Velocity continuity,
  Variable density and Body force; `variable_density`, `inertia` and `density_continuity` name one term each;
  `dielectric_gradient_forces` names Dielectric decrement and Dielectric-gradient force; `log_variables` names none.
  Steric flux is governed by its correction's leaf (`physics/terms.py:Term.correction`).
- `io/switches.py:governing` returns the records that name a term and every switch they require, so for Density
  continuity it returns `flow`, `variable_density` and `density_continuity`. A term's own switch is therefore read
  from the records' own `terms`, never from `governing`.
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
  `tests/tier1/pipeline/test_keying.py:OFF_DEFAULT` lists a value off its default for every such field, and its
  first test fails on a marked field that the table lacks.
- `validation/case_leaves.py:LEAVES` classifies every case leaf, and
  `tests/tier1/pipeline/test_case_leaves.py` asserts that it equals the walked fields and that each `solve` leaf
  is a path of `SOLVE_PROBES`, `physics.model` or the wall charge. A probe's value is applied to all six models,
  and a list's names are one model's, so `physics.terms` joins `physics.model` there, with VER-127 (b) as its
  probe.
- A new leaf reaches the workbench at once: `gui/workbench/suites/study.py:_more_offered` offers every case path
  that `gui/web/study.py:offered` admits, under `gui/web/fields.py:label_of`, and `io/manifest.py` dumps the
  `physics` block as `solver.physics_switches`. The recorded answers hold both, and
  `tests/tier1/gui/test_gui_answers.py` (VER-122 (c)) fails on a folder whose outline the server changed, naming
  it. Study reads a value typed there as YAML, a list included (`suites/study.py:_typed`).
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
  `checks.py:selected_values` reads a `list`'s values one by one (`outputs` is the one it reads today) and any
  other value as its text, a None leaf and a tuple included: it skips only a path under an absent block.
  `check_document` refuses a value outside `Registry.options()`. The change types the key as a list and makes
  `selected_values` skip a None leaf, which an unset key and a fork's explicit null both give.
- `pipeline/case.py:_extensions` walks `REGISTRIES` and keeps `Registry.used(value)` for each value a case selects, so
  a registry of terms with the case path `physics.terms` has each added term's registration in
  `ResolvedCase.provenance["extensions"]`, in the solve's key and in the manifest, once `selected_values` reads
  the key as above. A base's own term is in no extension's record, so `used` answers `None` for it.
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
  held by them once its registry is listed. It also finds every `Registry` built with a `door` in the package and
  requires each to be in `REGISTRIES` with a case path that exists, so the registry takes its door only in the
  commit that adds the key. A registry with no door works as any other (`core/registry.py:Registry.used` answers
  None, and no read loads the extensions). The file's `_register_through` has one entry per door, `_selecting`
  writes a list only where the case holds one, and its `isolated` scopes `MODELS` alone.
- `coupled_variant` checks only that an added term has a display record. `KernelTerm` is a frozen dataclass, so
  two terms are the same where they are equal. The fixture distribution's two variants each hold a term named
  *Extra migration* that differs in its `verified_by`.
- `cli/workbench.py:_extensions` gives a registration of kind `model` its `unverified` terms, and
  `tests/tier2/mesh/test_installed_package.py:test_ver85_env_lists_the_installed_registrations` asserts the exact
  list of registrations, reading `unverified` of each.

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
  another strategy in a sentence that names `physics.model` and lists the registered models that take the ladder,
  the composed model's own base among them, so a composed model takes a sentence of its own.
  `_check_ladder_can_honour` already refuses the ladder beside any switch off its default.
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
- `ladder_off`'s `physics` argument is a registered model's name alone. Its one caller that passes it,
  `gui/workbench/suites/library.py:differences`, reads the name of the Library's candidate with
  `gui/web/library.py:equations_of`, so the candidate's list needs an argument and a reader of its own.
  `suites/study.py:_ladder_notes` passes no model and reads the study's case.
- `gui/web/physics.py:PhysicsModel.term_state` says why a term is out from the switch records, the term's
  correction and the properties held constant, and `_equations` writes the equations by it. It reads neither a
  list nor a term's fit, so both come to it through `controls`, or the screen would show a term that the solve
  leaves out.
- `api/project/models.py:ProjectModels.choose_physics` collects the values that another model refuses and writes them
  at once through `set_values`; the list joins them.

**D8.**

- `gui/workbench/suites/physics.py:_equations` builds the scene from `physics/terms.py:written`, which writes one
  equation per host term and joins each part in force into its host's placeholders. A chip of a part therefore has a
  place inside its host's equation, and a host's chip has the whole block.
- Body force is a host, and the only record that defines `\mathbf{f}`; Momentum's right side is written
  `\mathbf{f}` whatever is in force; the Dielectric-gradient force joins Body force, and `written` drops a part
  whose host is out. `Term.absent` already swaps a symbol in every equation while its term is out (Variable
  density's `\varrho`), over the terms that `written` is given, so the scene hands it the base's terms and a
  composed model's list decides only which are in force.
- `gui/workbench/scenes.py:EquationBlock` holds `id`, `title`, `latex`, `defines`, `notes` and `unverified`;
  `web/plugins/views/equations/view.ts` draws it, with *Unverified* beside the title.
- `web/src/frame/Math.tsx` typesets with KaTeX 0.19.1 (`web/vendor/katex`) under `strict: "ignore"` and no `trust`.
  KaTeX's `\htmlData` marks a part of a formula once `trust` admits that command (checked in KaTeX's documentation
  with Context7), which is how a chip finds its term's place.
- The kit has no chip control: `gui/workbench/forms.py:FormField.kind` lists ten kinds, none a chip, and the view's
  own buttons are the precedent (`web/plugins/study/map.ts`).
- A view writes and leads today: `web/plugins/views/map/view.ts` sends its source plugin's `pick` and runs
  `app:show-field` with the `{item, field}` it answers, and `web/src/frame/commands.ts:focusField` unfolds, scrolls
  and focuses. The map takes its write's name and its context, the project's folder and the model, from the marks
  that its scene names (`suites/physics.py:PhysicsSide.marks`), and a plot's scene carries both itself
  (`scenes.py:PlotScene.writes` and `context`).
- The form's write is `physics/set`, which `web/tests/writes.json` admits only with `root`, `item` and `tool`
  beside `field` and `value`, and the Equations view's subject holds none of the three, so the scene carries
  them. `PhysicsSide._write` sends a value through `suites/served.py:typed`, which turns every kind but a switch
  and a number into text, and returns without writing where the value is None and the model's file holds none.
  `served.py:write_value` resets with `resets=`, under which a fork that holds a value loses it and reads its
  source's (`api/project/models.py:ProjectModels._edited`). With `defaults=`, as `suites/physics.py:_write_table`
  writes, a fork whose source sets the path holds the default itself, here an explicit null, which
  `io/models.py:_merge` lays over the source's list. The list therefore takes a branch of its own in `_write`.
- The gallery's plugin (`.claude/scripts/gui/gallery/gallery.py`) has no write named `set`, and both stand-ins
  fail a test whose page sends a write that `writes.json` does not admit. Its `Gallery` holds what its writes
  change and `reset` restores.
- The note is `suites/physics.py:COMPOSER`, drawn by `_Form._equations` as the form's last section, and the recorded
  answers under `web/tests/answers/` hold its text; no test reads it or the list *Terms not used*. The glossary's
  *Later phase* stays: Meso's and Continuum's forms use it.

**D9.**

- `.claude/scripts/gui/physics.states.json` draws the project `charged-tube`, an NaCl case, where AJ8 named example
  01's. Drawn boards are pages under `docs/design/concepts/<topic>/`, which `/np-gui render` shoots. The digest and
  its marks are `/np-gui publish` and `collect`, which a helper hands back as `PUBLISH` and `MARKS`.

**D10.**

- `gui/web/library.py:_physics_line` writes a physics model's *Description* from `declaration(model).title`, the salt
  and the concentration. `gui/workbench/suites/study.py` lists the physics of *Before the run* (`BEFORE`).
- `gui/web/fields.py:FIELDS` gives each case path its label, from which `gui/workbench/history.py` names an undo
  step, and `gui/web/screens.py`'s `Tool("equations", ...)` lists the paths its form may write; `physics.terms` is in
  neither yet. The label comes with the key (D2's last fact), and the tool's path with the chips.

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

- `coupled.py:slot_families(species, fields)` returns the families of `coupled_slots(species, fields, None, ())`, with
  `FLUX` and `FORCE` among them where their slots are. A term fits a set of fields where `set(term.slots)` is within it.
- `CoupledModel._in_force` returns False for a displayed term that does not fit the model's own fields, after its
  switches and before its correction.
- `registry.py:TERMS` is `Registry("term", found=...)`, with no door and no case path until item 2, where `found`
  gives the displayed names of every coupled model in `_COUPLED_ARGUMENTS`, so `options()` is every name a list may
  hold. `coupled_variant` refuses an added term whose name `TERMS` gives to a term that is not equal to it.
- `registry.py:controls(name)` returns one `Control(term, by, path, why, needs, fits)` per displayed term of the
  coupled model `name`, then one per term of `TERMS.order()` that its list lacks. `by` is the first that applies:
  `"switch"` with the path of the term's own switch; `"correction"` with its leaf; `"fixed"` with `why`, one
  sentence in plain words, for a term that is essential, adds to no slot, or does not fit; else `"list"` with
  `physics.terms`. A term's own switch is the first record of `SWITCHES` whose own `terms` hold the term's name and
  no essential term's: `density_continuity` for Density continuity, and none for Advection or Body force, which
  `flow` names beside the essential terms.
- `needs` holds the paths of the switches outside `governing(term.name)` that must be on for the term to fit:
  `("physics.flow",)` where the model admits the flow and the term fits the fields with it (the potential, a
  concentration, the velocity and the pressure) and not those without. `fits` is False, and
  `by` `"fixed"`, where the term fits neither, or fits only with a flow that the model does not admit (`pnp` and a
  force), or is governed by a switch that the model never honours true.

  > **Outcome — the pressure's mean is not among the fields.** No case key turns the pressure constraint on, so a
  > term that adds to its slot would be recorded and never assembled; it is refused instead. A registered term that
  > the model lacks and that a switch or a correction governs is `"fixed"` too, because neither adds a term to a
  > list.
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

- `Physics.terms: Annotated[list[str] | None, KEYED_WHEN_SET] = None`, validated to hold at least one name and
  none twice (`RuledValueError`, rule `§5.3.1`). `selected_values` skips a None leaf.
- `TERMS` takes `door="term"` and `case_paths=("physics.terms",)`, and `REGISTRIES` gains it. `Registrar.term(term)`
  opens the door, refuses a term with no display record (as `coupled_variant` does) or whose name a coupled model
  of `_COUPLED_ARGUMENTS` gives to a term that is not equal to it, registers it, which refuses a name already
  taken, and calls `self._record("term", term.name, handed_digest(*_term_code(term)))`.
- `_check_terms(document)` runs before `_check_physics_switches`, calls `composed` and re-raises its refusal as
  `CaseValidationError` with the case paths `physics.terms` and `physics.model`.
- `_check_strategy` reads `declaration(model, terms)`. Where the list composes another model than its base and the
  strategy is not `none`, it refuses in a sentence of its own: the terms named in `physics.terms` make a composed
  model, which is solved in one stage; set `numerics.continuation: none`, or remove `physics.terms`. Its case paths
  are `numerics.continuation` and `physics.terms`, its rule NUM-18, and it lists no model.
- `_model_options` adds `terms`, the names of `composed(...).declaration.kernel_terms` that have a display, only
  where `composed` returned another model than the base's.
- `SolveStage.deviations(inputs)` reads `inputs.require(self.name).parameters["model_options"]`; with `terms` there
  it returns one `ContributedDeviation("physics.terms", ...)` whose sentence names the terms left out and the terms
  added against `declaration(model)`, and otherwise none.
- `choose_physics` sets `physics.terms` to None in `wanted` where its `own` holds one.
- `ProjectStudies.ladder_off(name, physics=None, terms=None)` reads `declaration(model, terms)`: with no `physics`
  it takes the model and the list from the study's case, and with one, `terms` is that model's list. `differences`
  passes `gui/web/library.py:terms_of(path)`, new, beside `equations_of(path)`. `_needs_none` reads `physics.terms`
  as it reads the model, from the study's body and else from the physics model's file.
- `LEAVES` gains `physics.terms` as `Leaf("solve", "solve", ...)`, and `test_case_leaves.py`'s assertion on the
  solve leaves names it beside `physics.model`. `test_keying.py:OFF_DEFAULT` gains it with a list of one name, which
  the schema alone reads there. `FIELDS` gains `Field("Terms", "list")`.
- `test_extensions.py`: `_register_through` gains `"term": lambda: registrar.term(_added(name))`, `_selecting`
  writes `[value]` at `physics.terms`, and `isolated` scopes `TERMS` too.
- `physics/terms.py`: `Term` gains `shell: str = ""`, what a host writes while it is out and a part of it is in
  force. `_BODY_FORCE` takes `shell=r"\mathbf{f} = <parts>"` and `absent=(r"\mathbf{f}", r"\mathbf{0}")`. In
  `written`, a host that is out, has a shell and has a part in force is written at its place as its shell with the
  parts on the right: the block is the first part's (`term` and `declared` are that part, `joined` the others, the
  defines and notes the parts'), and the host's `absent` is then not applied. With no part in force its `absent`
  writes the momentum's right side as zero.
- `PhysicsModel.kept_out(term)`, new, returns `(why, path)` for the first that holds, else None: a record of
  `governing(term.name)` other than the term's own switch, or a path of its control's `needs`, whose value is off
  (`"<label> is off."` and that path); a property held constant that makes the term add nothing (today's sentence,
  and that correction's leaf). `term_state(term)` returns the control's `why` where `fits` is False; else
  `kept_out`'s sentence; else, by its control, its own switch off (`"<label> is off."`), its name absent from the
  list (`"Not among this model's terms."`) or its correction set to none (today's sentence); else None.
- `_equations` reads the terms that no case verifies from `declaration(name, terms)`, and calls `written` over the
  base's `declaration(name).terms` followed by the display records of the registered terms that the list names,
  with `in_force` as `term_state(term) is None`. `_own_model` passes the list among its options.
- Record again each folder that `tests/tier1/gui/test_gui_answers.py` names, with
  `uv run just web-answers <suite>/<state>`: Study's *More values* offers *Terms*, and a manifest's rows hold it.

  > **Outcome — five things the build settled.** The door's three refusals are `TERMS`' own `admit`, so a direct
  > registration meets them too. `_extensions` passes over a listed term that the base holds already, or a list equal
  > to a variant's own would key apart from it. `ladder_off` answers False for a list that the model refuses, because
  > the study's own refusal says why. `composes(name)` says whether a model takes a list. In `pnp-ns` the term
  > *Corrections* is named *No corrections*.

- §5.3.1 gains the key in its listing and a NOTE (the names, the base, the order, the equal list, the refusals);
  §5.3.3 the contributed deviation; §5.4.3's NOTE the composed declaration and its one strategy; §5.5's NOTE and
  table the door `term` and its rule of names.

**Item 4, VER-128.** The case is `_pore_case`'s shape: `pnp-ns`, classical, 0.1 M, a cylinder of radius 5 λ_D, a bias
of 25 mV, `numerics.continuation: none`, `numerics.nonlinear.rtol: 1e-9`, and a wall charge of −0.01 C m⁻². If the
cold rung does not converge, halve the charge, at most three times; if it still does not, stop and hand back
`BLOCKED`. If `pnp-ns` and `pnp` differ in the current by less than 10⁻⁶ relative, double the bias once, then stop
likewise. No bound of the row moves. In `FIXTURE_EXTENSION_SOURCE`, `_term(case, name="Extra migration")` takes the
name, and `register` gains `registrar.term(_term("VER-85", "Extra migration alone"))`, a name of its own because
the two variants give *Extra migration* to two terms. `cli/workbench.py:_extensions` gives a registration of kind
`term` its `unverified` list too, the term's name where `TERMS.get(name).verified_by` is empty and else nothing, so
`test_ver85_env_lists_the_installed_registrations` expects `("term", "Extra migration alone", [])` as a third entry.

  > **Outcome — met on the first case, at rounding.** On the case above (−0.01 C m⁻², 25 mV, 4,850 elements, no
  > stabilisation) each cold solve takes 6 iterations. Without Advection, and without Body force, the potential and
  > both concentrations are within 10⁻¹⁶ relative of `pnp`'s and the current within 8 × 10⁻¹⁶, because the ions'
  > equations then hold no velocity and Newton takes the same steps. `pnp-ns` differs from `pnp` by 1.3 % in the
  > current and by 1 to 4 × 10⁻⁴ in the fields, which the test asserts above 10⁻⁶ too, so that its measure of a
  > field's difference is seen to read one. Without Body force the flow rate is exactly zero. The package's term
  > gives a conductance 0.155 % from its target. The terms reference reads `controls`, so the layering's record gains
  > the edge from `cli` to `physics`, which points down. A third table column names *no case key* for a term that
  > nothing switches.

**Item 6, the scene.** `physics/terms.py:Written` gains `marked`, the equation with each joined part wrapped as
`\htmlData{term=<k>}{...}`, `k` the part's index in `joined`. `scenes.py:EquationBlock` gains `marked: str` and
`terms: list[EquationTerm]`; `EquationsScene` gains `out` and `offered`, lists of `EquationTerm`, and, as
`PlotScene` has them, `writes` (a record with `set`, the write's name or None) and `context`. An `EquationTerm`
holds `name`, `state` (`on`, `off` or `fixed`), `why` (None while on), `verified: bool`, `mark` (the `k` of its place,
None for a host or a term not written), `write` (`{field, value}`, or None) and `leads` (`{item, field}`, or None).
`_equations` gives `writes.set` as `physics/set` and `context` as the project's `root`, the `item` `physics/<name>`
and the `tool` `equations`, and fills each chip by the first that holds:

1. `kept_out` answers: `off` with its sentence, no write, and `leads` to its path.
2. The control is `"fixed"`: `fixed` with the control's `why`.
3. `"switch"`: `on` or `off` by the switch's value, the write its path and the other value; where
   `PhysicsModel.held(path)` gives a reason, `fixed` with that reason and no write.
4. `"list"`: `on` or `off` by the list, the write `physics.terms` and `with_term`'s answer, a list or None.
5. `"correction"`: `on` or `off` by the leaf, `leads` to the leaf, and no write.

A term in force stands in its block; any other term of the base in `out`; a registered term that neither the base
nor the list holds in `offered`. *Terms not used* and its sentences leave for `out`. `PhysicsSide._write` takes
`physics.terms` in a branch of its own, before the tool's paths: a list of names goes to `ProjectModels.set_value`
as a list, and None to `set_values("physics", name, {}, defaults=("physics.terms",))`, as `_write_table` writes an
empty table, so that a fork whose source holds a list keeps an explicit null and reads the base's terms; any other
value is refused. `screens.py`'s tool gains the path `physics.terms`, and `_Form._equations` leaves it out of its
sections, because the chips are its control. Record again each folder that `test_gui_answers.py` names.

  > **Outcome — five additions to the rules above.** `PhysicsModel.chip` holds them. A term that the model can never
  > hold is `fixed` before rule 1 is asked. Where the file's list disagrees with a term that the list does not
  > control, as one that lacks Poisson does, the chip is `off` and its write puts the list right, because the chips
  > are the list's only control. A model that takes no list has `fixed` chips alone, and so has a file that does not
  > load. A `reset` of `physics.terms` makes a fork read its source's list again. `registry.py:composition` names the
  > terms left out and added, for the solve's deviation, the Library's description, *Overview* and *Before the run*;
  > a fork's description still counts its changed values alone.

**Item 7, the page.** `Math.tsx`'s options gain `trust: (context) => context.command === "\\htmlData"`.
`equations/view.ts` typesets `marked`, keeps `latex` for *Copy LaTeX*, and draws each `EquationTerm` as a `button`
with `aria-pressed` for `on` and `off`, `aria-disabled` and its `why` as its description for `fixed`, and the
*Unverified* mark inside the chip where `verified` is false. A press sends `workbench.server.write(scene.writes.set,
{...scene.context, ...write})`, as `map/view.ts` sends `pick` with its marks' context, or runs `app:show-field` with
`{item, path: field}` of `leads`. Focus and hover set `data-marked` on the element that carries `data-term=<k>`, or
on the block for a host. The gallery gains a write of its own, `gallery/set-term`
(`set_term(context, field, value=None, source="")`), which keeps the names in `value` out of its equations until
`reset`; its scene names it in `writes.set` with the context `{"source": NAME}`, gives each joined part a chip that
is `on` with the write `{field: "out", value: <the names then out>}` or stands `off` in `out`, and each host a
`fixed` chip with a reason, the first one unverified as today, except the last, which is `on` and `leads` to
`physics.flow` of the project's first physics model, as a correction's chip leads. Record again each folder that
`test_gui_answers.py` names, `gallery/solved` among them, and the writes with `uv run just web-answers writes`.

  > **Outcome — how the page draws a chip.** A chip takes one press at a time: the next one waits until the scene read
  > after the write is drawn (`source.ts:Source.again`), because a list is written whole and a press on an older scene
  > would take the last write back. The focus stays on the term pressed, wherever its chip then stands, and the view
  > does not scroll. A fixed chip has a lock and no border, because a border at 1.37:1 missed WCAG 2.2 1.4.11. The
  > mark beside a block's title stays, which VER-118 (m) asks for, beside the chip's own. The gallery's equations
  > follow the gallery's topic. On `charged-tube` in four states, light and dark, K1, K2 and the cut boxes pass.

**Item 9, the round's cards.** States in `physics.states.json` on `charged-tube`: `composer-shipped`,
`composer-left-out` (Advection out), `composer-flow-off`, `composer-refused` (a study on the ladder),
`composer-shared` (the model under two studies) and `composer-added`, each light and dark at 1440 × 900.
`composer-added` is rendered with `tests/conftest.py`'s fixture distribution written to a folder on `PYTHONPATH`,
which `render_workbench.py` hands to its server; if the server does not load it, draw that card as a third board.
Boards: `docs/design/concepts/composer/a-terms-table.html` and `b-builder.html`, on `board.css`.

  > **Outcome — seven states, and four faults that the round's work found.** The package's terms are a fixture of
  > the renderer's own, `composer_terms.py`, which a server marked `terms` alone installs, because the fixture
  > distribution of `tests/conftest.py` holds no term that states a force. A seventh state, `composer-force`, shows
  > such a force with Body force out: the solve applies it while the momentum is written with a zero force.
  > `composer-left-out` and `composer-force` are 1100 and 1200 pixels high, so that one shot holds an equation and
  > the lists below it. Fixed on the way: *Equations* stopped on a list of parts alone, which presses reach only
  > from a list that the solve already refuses; a package's symbol **f**₂ was written **0**₂ while Body force was
  > out; an unverified chip's name did not begin with the words it shows; and `shoot.cjs` ignored
  > `NANOPNP_CHROMIUM`. The digest has 11 cards (`docs/design/composer/round-1/`), published on a private page at
  > `https://claude.ai/artifact/GZrd2ipqhUVpsEFoHWqBBR`. In the seven states, light and dark, K1, K2 and the cut
  > boxes pass.

**Item 12, the screens as ruled** (RUL-8.18-5, RUL-8.18-6; WB-156, WB-157). `EquationsScene.out` and `offered` give way
to `offers`, a list of `TermOffer(term, latex, goes, package)`. `EquationBlock` gains `switches`, and `EquationTerm` a
`switch`, a `TermSwitch` with what `_Form.field` says of the path. `physics/coupled.py:equations_of(term)` derives from
the slots which essential terms' equations a term adds to, and `switch_equation(record)` which equation a switch is set
at: the momentum's where the switch changes the momentum or no equation, else the first it changes. So Flow, Inertia,
Variable density and Dielectric forces stand at Momentum, and Density continuity at Velocity continuity. An essential
term out of force keeps its block, with an empty `latex` and a note, and a model with no momentum has that block too, for
its locked switches. A switch of one term, set at an equation that the term adds to, is that term's chip; any other has a
chip of its own, which its terms' chips lead to. A term out of force whose switch stands at its equation is in the column
too, with a link to the switch in place of *Add*. The form's note `composed` has the action `terms:all`. In
`commands.ts`, `focusField` looks for a path that no form holds in the view that sets it (`data-control`).

  > **Outcome — what the build settled.** The column always stands, and says so where no term can be added, because a
  > column that came with the first term taken out would move the model from under the pointer. The link of the form's
  > box is drawn as the button that every form's action is, since the forms keep links for what writes nothing. The
  > box counts the terms of the list alone: a switch away from its default shows its own mark and reset. A switch that
  > the records refuse on is turned off at its chip though its term is out, so that both remedies of the refusal
  > stay. Chips that the model locks stand last in their row. An eighth state, `composer-narrow`, shows the column
  > above the equations. In the eight states, light and dark, K1, K2 and the cut boxes pass.

**Item 18, the variant's fit.** `coupled_variant` refuses an added term for which `_unfit(term, declaration(of))` gives
a reason, in a sentence that names the variant, the term, the base and the reason, and says to add the term to a model
that has the flow, or to leave out the part that needs it. A term that is out under one setting of its base and in force
under another, such as a force in a variant of `pnp-ns`, stays accepted. The variant `pnp-pushed` of
`tests/tier1/pipeline/test_case_terms.py` is of `pnp` today, so its test takes `pnp-ns` with `physics.flow: false`.
VER-127 (d), §5.5's NOTE on the door and `docs/guide/extensions.md` say so in the same commit. A refusal at registration
stops nanopnp from running wherever the package is installed (`core/extensions.py`, exit code 3), as every refusal of a
door does; the message is therefore the package author's whole guide to the fix.

**Item 19, a package's force in the momentum.** What `physics/terms.py:written` gives today for a term that states a
force, run on `pnp-ns` (the momentum's right side, with Body force in and with it out):

| The term's display record | Body force in | Body force out |
|---|---|---|
| Joins Body force | `f`, whose equation holds the term | `f`, whose equation is the term |
| An equation for `f` of its own | `f`, with two equations that disagree | `f`, whose equation is the term |
| An equation for another symbol, `f_2` | `f`, whose equation lacks the term | `0` |
| Joins Nernst–Planck, as a term with a flux and a force does | `f`, whose equation lacks the term | `0`, and nothing names the force |

`Term` is a display record and does not say that the term states a force; `KernelTerm.slots` does, through `FORCE`. As the
author chose, the screen names the force (RUL-8.18-4; WB-158): `physics/coupled.py:applies_force(term)` reads the slots,
less a part of the momentum's left side, as the inertia is; `written` takes the names as `forces`, keeps `f` while one is
in force, and fills the momentum's note `FORCES` with a sentence that names each. The sentence stands wherever a force is
applied, Body force alone included, so that its absence means that no force drives the flow.

**Item 14, the measures.** The nine states `composer-*` and Physics' other states against criterion 4, into
[`wp8.18.json`](../../design/audit/wp8.18.json), with K4's walk in
[`wp8.18-criteria.md`](../../design/audit/wp8.18-criteria.md).

  > **Outcome — every mark met, and four faults fixed.** Over Physics' 24 states and the shared view's own, K1 has no
  > failing run of 50, K2 and the cut boxes none of 100; K3 has 26 of 26 key actions in each theme, six of them new, K4
  > 41 criteria that pass and 14 that do not apply, and K11 is met. The kit's marks passed before the fixes too: the walk
  > found the faults, all where the view is narrow or the window small. The column of terms was drawn over by the
  > equations, a tooltip opened below the window, a focus ring was cut at its edge, and a press on *Flow* moved its chip
  > out of sight. VER-129 (f) holds the three that a component test can. No `RUN` was handed back, because each of the
  > kit's runs takes under 4 minutes and none measures time. Part 2's review then added the *Remove* button, the form's
  > note on a study's own terms and the absent column, which were measured after it, by reading for K4, with one fault
  > fixed: the focus fell to the page after *Remove*, and now stands on the term's row. The 24 states' marks held again
  > on `e1e754c31`.

| Part | Items | Writes | Test files |
|---|---|---|---|
| 1 | 1 to 5 | `src/nanopnp/{physics,pipeline,io,solve,core,validation,api/project,cli}/`, the readers in `src/nanopnp/gui/` that items 2 and 4 name, `web/tests/answers/`, `specification/05-software-design/`, `docs/guide/{case-files,extensions}.md` | `tests/tier1/physics/test_composition.py`, `tests/tier1/pipeline/test_case_terms.py`, `tests/tier2/physics/test_composed_models.py` |
| 2 | 6 to 19 | `src/nanopnp/gui/`, `src/nanopnp/physics/{terms,registry}.py`, `web/`, `.claude/scripts/gui/`, `docs/design/`, the records | `tests/tier1/gui/test_gui_physics_side.py`, `web/tests/views/equations.test.ts`, `web/tests/suites/physics.test.ts`, `tests/gui/suites/test_gui_physics.py` |

### Work items

- [x] 1. The rule and the registry of terms, which no door fills yet (D3, D4, D7): `physics/kernel.py`,
  `physics/coupled.py`, `physics/coupled_model.py`, `physics/registry.py`; §5.4.4's NOTE (an essential term; a
  term's fit); done when `tests/tier1/physics/test_composition.py`, `tests/tier1/pipeline/test_extensions.py`,
  `tests/tier1/physics/test_model_interface.py`, `tests/tier1/physics/test_kernel.py` and
  `tests/tier1/physics/test_switches.py` pass. **Executor:** main
- [x] 2. The case key, the door, their checks, the key and the record (D2, D4, D5, D6, D7, D10): `io/case.py`,
  `pipeline/checks.py`, `pipeline/case.py`, `pipeline/registrar.py`, `core/extensions.py`, `physics/registry.py`,
  `physics/terms.py`, `validation/case_leaves.py`, `solve/stage.py`, `api/project/models.py`,
  `api/project/studies.py`, `gui/web/fields.py`, `gui/web/library.py`, `gui/workbench/suites/library.py`, and D7's
  readers in the workbench, `gui/workbench/suites/physics.py:_equations` and `gui/web/physics.py`'s `term_state`,
  `kept_out` and `_own_model`, so that part 1 alone writes a composed model's equations from its own terms; the
  recorded answers under `web/tests/answers/`; §5.3.1, §5.3.3, §5.4.3's NOTE, §5.5's NOTE and table (the door
  `term`); `docs/guide/case-files.md`; done when `tests/tier1/pipeline/test_case_terms.py`,
  `tests/tier1/pipeline/test_extensions.py`, `tests/tier1/pipeline/test_keying.py`,
  `tests/tier1/pipeline/test_case_leaves.py`, `tests/tier1/io/test_case_json_schema.py`,
  `tests/tier1/api/test_models.py`, `tests/tier1/api/test_project_library.py`,
  `tests/tier1/physics/test_model_interface.py`, `tests/tier1/gui/test_gui_physics_side.py`,
  `tests/tier1/gui/test_gui_library_side.py`, `tests/tier1/gui/test_gui_study_side.py` and
  `tests/tier1/gui/test_gui_answers.py` pass. **Executor:** main
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. VER-128 and the references (D11): `tests/tier2/physics/test_composed_models.py`, `tests/conftest.py`,
  `tests/tier2/mesh/test_installed_package.py` (the third registration), `cli/workbench.py`,
  `specification/07-verification/03-tier-2.md` (VER-128's row names the test file, which VER-79 refuses before it exists),
  `cli/reference.py` (the terms reference gains *Switched by*, from `controls`, and the registered single terms),
  `docs/guide/extensions.md` (the door, and a term's fit); done when `tests/tier2/physics/test_composed_models.py`
  and `tests/tier2/mesh/test_installed_package.py` pass and `uv run just docs` builds. **Executor:** main
- [x] 5. Close part 1 (D12); done when it lands and its pull request is open. **Executor:** main
- [x] 6. The first cut on the server (D8, D10): `physics/terms.py`, `gui/workbench/scenes.py`,
  `gui/workbench/suites/physics.py`, `gui/web/physics.py`, `gui/web/screens.py`, `gui/web/library.py`,
  `gui/workbench/suites/study.py`, the recorded answers; done when `tests/tier1/gui/test_gui_physics_side.py`,
  `tests/tier1/gui/test_gui_history.py`, `tests/tier1/gui/test_gui_library_side.py`,
  `tests/tier1/gui/test_gui_study_side.py` and `tests/tier1/gui/test_gui_answers.py` pass and
  `uv run just web-test tests/views/equations.test.ts tests/suites/physics.test.ts` still does.
  **Executor:** main
- [x] 7. The first cut on the page (D8): `web/src/scenes.d.ts`, `web/src/frame/Math.tsx`,
  `web/plugins/views/equations/view.ts`, `.claude/scripts/gui/gallery/gallery.py`, the recorded answers and
  `web/tests/writes.json`; done when `tests/tier1/gui/test_gui_answers.py` passes,
  `uv run just web-test tests/views/equations.test.ts tests/suites/physics.test.ts tests/writes.test.ts`
  passes and, `ci`, `tests/gui/suites/test_gui_physics.py` and `tests/gui/views/test_gui_views_others.py`.
  **Executor:** main
- [x] 8. Compaction checkpoint. **Executor:** main
- [x] 9. The round's cards (D9): `.claude/scripts/gui/physics.states.json`, `docs/design/concepts/composer/`; the
  digest (`/np-gui publish composer`); done when the digest is published. **Executor:** main
- [x] 10. Compaction checkpoint; the round (D9): the marks collected, the questions asked, the record in
  `docs/design/reviews/`; done when each card has its verdict and each question its answer. **Executor:** main
- [x] 11. The rulings (D9, D10): `docs/design/workbench.md` (new rows, *Later tools*, the Equations row of *Tools*),
  the ruling record's rows, VER-129 as ruled, `audit-ledger.md`; done when `uv run just docs` passes.
  **Executor:** main
- [x] 12. The screens as ruled (D8, D9): the files of items 6 and 7; done when
  `tests/tier1/gui/test_gui_physics_side.py` and
  `uv run just web-test tests/views/equations.test.ts tests/suites/physics.test.ts` pass and, `ci`,
  `tests/gui/suites/test_gui_physics.py` and `tests/gui/views/test_gui_views_others.py`. **Executor:** main
- [x] 18. A variant refuses a term that can never fit its base (D14; RUL-8.18-3): `physics/registry.py`; VER-127 (d),
  §5.5's NOTE on the door, `docs/guide/extensions.md`; done when `tests/tier1/physics/test_composition.py`,
  `tests/tier1/pipeline/test_case_terms.py`, `tests/tier1/pipeline/test_extensions.py` and
  `tests/tier1/gui/test_gui_physics_side.py` pass. **Executor:** main
- [x] 19. The momentum never shows a zero force while a package's force is applied (D14; RUL-8.18-4), as the round
  settles it; VER-127 (d) or (g) with it, and the guide; done when `tests/tier1/physics/test_composition.py`,
  `tests/tier1/pipeline/test_extensions.py` and `tests/tier1/gui/test_gui_physics_side.py` pass and the state
  `composer-force` shows it. **Executor:** main
- [x] 13. Compaction checkpoint. **Executor:** main
- [x] 14. The measures (criterion 4): the round's states kept in `physics.states.json`; a `RUN`, a miss fixed or
  put to the author (RUL-P7.1-8); done when `docs/design/audit/wp8.18.json` holds K1 to K4 and K11 and the land's
  push gate passes. **Executor:** main
- [x] 15. Records: `changelog.d/wp8.18.md` (the key, the door, `KernelTerm.essential`, `EquationBlock`'s fields);
  `docs/guide/workbench/physics.md` (composing a model); `docs/guide/plugins.md`; `docs/design/kernel.md` (the
  door); `knowledge/07-software-stack/the-physics-suite-served-to-the-rebuilt-workbench.md` and its log note; the
  ledger's 4.4-1; Appendix A's FR-40 row; the Phase 8 plan's delivered line; `current.md`; done when the code and
  review say so. **Executor:** main
- [x] 16. The closing digest (`/np-gui publish`), of what the round changed; done when its marks are collected.
  **Executor:** main
- [x] 17. The verdicts: each fault fixed, each wish a review item in `docs/project/review/`; done when each card
  has its line. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/physics/test_composition.py` | 1 | VER-127 (b), (c), (d), (f); FR-40 | `composed` and `controls` over the registered coupled models and terms made by `test_extensions.py:_added`, registered with `TERMS.register` under `MODELS.scoped()` and `TERMS.scoped()`; slot vectors from `test_kernel.py:_slot_vectors`; one assertion per refused term of (c), by name and by the key its refusal names, `physics.density_continuity` for Density continuity; a variant refused a name that the registry gives to another term, and given an equal one | Entry for entry outside a term's families; more than 10⁻⁸ of the largest entry inside (VER-81 (b)'s) |
| `tests/tier1/pipeline/test_case_terms.py` | 1 | VER-127 (a), (c)'s case refusals, (e), (g); criterion 10 | Case mappings resolved as `test_case_leaves.py:fingerprint` does, and case files walked through stages 10 to 12 with `test_model_interface.py`'s `case_text`, `pore_mesh` and `_run`; a case with the key unset, and one with it null, through `check_document`; the stage-10 key, `model_options`, the terms by identity, the manifest's `solver.terms` and deviations, the restored model's terms; the ladder's refusal by its case paths and its text, which names no model | Exact |
| `tests/tier1/pipeline/test_extensions.py` | 1 | VER-127 (d), (e) | The door through `_declared` in `isolated`: its three refusals, the registration's kind and digest, one term through `variant` and then `term`, and through `term` and then `variant`, and the file's claims over `REGISTRIES`, which now reach the door | Exact |
| `tests/tier1/api/test_models.py`, `tests/tier1/api/test_project_library.py`, `tests/tier1/gui/test_gui_library_side.py` | 1 | VER-127 (g) | A project made in `tmp_path` by each file's own helper; the model's file before and after `choose_physics`; `ladder_off` for a study with continuation off, given `epnp-ns` with and without a list that leaves out Advection; the Library's `differences` for the same two candidates | Exact |
| `tests/tier1/gui/test_gui_physics_side.py` | 1 | VER-127 (g) | The file's `bench`, its model's file given a list: the scene's blocks as text, without Advection no `\mathbf{u}` in an ion's flux, without Body force the momentum's right side `\mathbf{0}` and no block defining `\mathbf{f}`, and with the dielectric-gradient forces on as well one block that defines it; the blocks' terms against `terms_in_force` of the built case | Exact |
| `tests/tier2/physics/test_composed_models.py` | 2 | VER-128 (a) to (c) | Case files run by `Session.run`, the fields read through `restored` and the fixture distribution installed as `test_installed_package.py` does; (a), (b) against the same case as `pnp`, (c) against VER-17's closed form times 1.5 | (a), (b) 10⁻⁸ relative, from NUM-16's stop at 10⁻⁹ on each of two solves; (c) 2 %, VER-85's |
| `tests/tier1/gui/test_gui_physics_side.py` | 1 | VER-129 (a) to (e) | The file's `bench`; each chip against `controls`, `kept_out` and `term_state`, and the chips in force against `terms_in_force` of the built case, with the flow on and off and for a variant whose term states a force; each chip's `write` sent as it stands through `PhysicsSide.set` under the scene's `writes.set` and `context`, the model's file read back, in a fork of a composed model too; `marked` against `latex` | Exact |
| `web/tests/views/equations.test.ts`, `web/tests/suites/physics.test.ts` | component | VER-129 (f) | `mountView` over `gallery/equations` and `openPage("physics/charged-tube")`: the chips, the write sent under the scene's name with its context, which `writes.json` admits, the command run for a chip that leads, the mark on focus | Exact |
| `tests/gui/suites/test_gui_physics.py` | `gui` | VER-129 (g) | `gui_physics.served` after `reset_physics`: Advection left out, followed to the file, through a reload and an undo | Exact |

### Out of scope

- The continuation ladder ending at a composed model: the next change of NUM-18, by the project's re-plan
  (RUL-P8.4-13).
- A term the user writes in the workbench: no amendment of QR-13 or RSK-15 is planned (S3); the project's
  re-plan, to which [REV-8.18-1](../../project/review/REV-8.18-1.md) puts the question.
- A composition of a model of one field (`poisson`, `pb`, `pb-linear`), each one term: the project's re-plan.
- A study's own override of `physics.terms` drawn in Study: the file takes it as any value, and *More values*
  offers it as any case path, typed as a list; a control for it is the next change of Study's setup, by a review
  item of item 17 if the round asks.
- A sweep over lists of terms: the next change of the sweeps, by a review item if asked.
- A stable version of the extension interface for the new door: the author, when asked for (RUL-P8.3-6;
  RUL-7.07-3).

### Open questions

None. The screens' details are the round's (items 9 to 11), not this plan's.
