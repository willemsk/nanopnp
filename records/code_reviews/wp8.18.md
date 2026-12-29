# Code review wp8.18: the composer's tool, the plan's review

2026-12-26 · PR #1095, head `45fbf85be` · scope: the plan
[`docs/plans/phase-8/wp8.18-the-composers-tool.md`](../plans/phase-8/wp8.18-the-composers-tool.md) and its amendments
(VER-127 to VER-129, Appendix A's FR-40 row, the Phase 8 plan's entry, the position page and the ruling record),
against `SPECIFICATION.md`, RUL-8.18-1 and RUL-8.18-2, criteria 4, 10 and 12 of the Phase 8 plan, and `np-plan/wp.md`
· reviewer: the main session of `/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1);
the fixes by a fresh `np-planner`, Fable 5.2 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `45fbf85be`, whose `src/`, `web/` and `tests/` are
those of `d4743cb` (`pipeline/checks.py`'s `REGISTRIES`, `selected_values`, `check_document`, `_check_strategy` and
`_check_ladder_can_honour`; `pipeline/case.py:_extensions`; `pipeline/registrar.py`'s `variant`, `_record` and
`_term_code`; `core/registry.py:Registry`; `core/extensions.py:ExtensionState.record`; `io/switches.py`, whole;
`io/keying.py`, whole; `io/models.py`'s `_merge` and `merge_layers`; `io/manifest.py`'s `physics_switches`;
`io/case.py:Physics`; `physics/terms.py`'s `Term`, `Written`, `written` and the records; `physics/coupled.py`'s
`COUPLED_TERMS`, `coupled_slots`, `variant`, `PNP_NS` and `PNP`; `physics/coupled_model.py`'s `__post_init__`,
`fields` and `_in_force`; `physics/registry.py`, whole; `physics/kernel.py:KernelTerm`;
`validation/case_leaves.py`; `api/project/models.py`'s `choose_physics`, `set_values`, `_edited`, `_put_default`
and `_same_as_source`; `api/project/studies.py`'s `ladder_off` and `_needs_none`; `cli/workbench.py:_extensions`;
`gui/web/physics.py`'s `own`, `shown`, `held`, `term_state`, `_own_model`, `choose` and `undo`;
`gui/web/library.py`'s `equations_of` and `_physics_line`; `gui/web/study.py:offered`; `gui/web/fields.py`'s
`Field` and `label_of`; `gui/workbench/suites/physics.py`'s `set`, `pick`, `marks`, `_write`, `_Form._equations`,
`_equations`, `_followed`, `_write_table` and `_paths`; `gui/workbench/suites/served.py`'s `typed` and
`write_value`; `gui/workbench/suites/library.py:differences`; `gui/workbench/suites/study.py`'s `_more_offered`,
`_typed` and `_ladder_notes`; `gui/workbench/scenes.py`'s `Marks`, `PlotScene`, `EquationBlock`, `EquationsScene`
and `equations`; `web/plugins/views/equations/view.ts`; `web/plugins/views/map/view.ts`'s writes;
`web/src/frame/commands.ts`'s `app:show-field`; `web/tests/writes.json`; `web/tests/mount.ts`;
`web/tests/views/equations.test.ts`; `.claude/scripts/gui/gallery/gallery.py`'s `equations`, `sample_set` and its
writes; `tests/conftest.py:FIXTURE_EXTENSION_SOURCE`; `tests/tier1/pipeline/test_extensions.py`'s helpers and its
tests of the registries; `tests/tier1/pipeline/test_case_leaves.py`'s probes; `tests/tier1/pipeline/test_keying.py`;
`tests/tier2/mesh/test_installed_package.py`'s test of `env`). One survey, of the places that list every case leaf,
whose cited lines were read. The plan's words counted by section. No test and no gate: the land gates the tree.

## Findings

All seventeen are the review's, in its order; line numbers are the reviewed head's. Each was confirmed against the
code. None changes one of the author's rulings (RUL-8.18-1, RUL-8.18-2), so none went back to the author. Where the
review offered two fixes, the disposition says which was taken and why.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 114; item 2; D2, D4 | `selected_values` skips only a path under an absent block and unpacks only a `list`. An unset `physics.terms` would be checked as the name `None`, and a tuple as one text, so listing `TERMS` in `REGISTRIES` refused every case. Confirmed | Fixed by both halves of the second proposal: the key is `list[str] \| None`, as `outputs` is a list, and `selected_values` skips a None leaf, which a fork's explicit null gives too. The grounding states what the function does. VER-127 (a) asserts a case with the key unset and one with it null |
| 2 | Important | Line 238; item 1; D3, D7 | `governing` returns a term's records with every switch they require, so "the first record of `governing` that names no essential term" gave Density continuity `physics.variable_density`. Confirmed | Fixed as proposed: a term's own switch is the first record of `SWITCHES` whose own `terms` hold the term and no essential term. VER-127 (c) asserts that Density continuity's refusal names `physics.density_continuity` |
| 3 | Important | Line 280; item 6; D8 | `PhysicsSide._write` sends a value through `served.py:typed`, which returns the text of every kind but a switch and a number. A chip's list would reach the schema as one string. Confirmed | Fixed by the first proposal: `_write` takes `physics.terms` in a branch of its own, before the tool's paths, and hands a list to `set_value` as a list. `typed` is left alone, because no other list is written through it. VER-129 (b) sends each chip's write through the suite's `set` |
| 4 | Important | Line 280; item 6; D8 | With the flow off, Inertia's and Variable density's chips read off while their own switches are true, so the write "the other value" turned the switch off, and Advection's asked for a list it already had. Confirmed; `held` holds neither | Fixed, a new choice of the first cut, which the round's card `composer-flow-off` shows to the author: a chip whose term another control than its own keeps out reads out with that reason, names no write and leads to that control (`PhysicsModel.kept_out`, new). D8, item 6's five rules in order, and VER-129 (a), which names the six chips that lead to the flow's switch |
| 5 | Important | Line 279; items 1, 2 and 6; D7 | The fit of a term was added to `CoupledModel._in_force` alone, while `_equations` writes by `term_state`, which reads no fit and no list. A package's term could read in force on the screen while the solve left it out. Confirmed | Fixed: `Control` gains `needs` and `fits`, derived in `physics/registry.py`, and `term_state` reads them and the list through `controls`, so the shell holds no rule of its own (QR-13). VER-129 (a) asserts, for every registered coupled model, each value of each switch and a variant whose term states a force, that the chips in force are the displayed terms the built model assembles |
| 6 | Important | Line 274; item 2; D8 | Body force is the host that defines the force, Momentum always writes it on its right side, and `written` drops a part whose host is out. Without Body force the screen showed an undefined symbol, and a dielectric force in force had no block. VER-127 (g) used `written` as its own oracle. Confirmed | Fixed as proposed: Body force takes `Term.absent`, which writes the momentum's right side as zero, and a new `Term.shell`, by which a force still in force is written in a block of its own. `_equations` hands `written` the base's terms, so that the swap is known. VER-127 (g) and its row assert the three texts, and the blocks against the built model's terms in force |
| 7 | Important | Line 247; item 6; D10 | `with_term` answers None for the base, `write_value` resets with `resets=`, and a fork that held a list then reads its source's. A fork that holds none is not written at all. Confirmed in `_edited` and `_write` | Fixed by the second proposal: the branch of finding 3 writes None with `defaults=("physics.terms",)`, as `_write_table` does, so a fork whose source holds a list keeps an explicit null, which `_merge` lays over it. VER-129 (b) asserts both forks |
| 8 | Important | Line 308; items 1 and 2 | `test_extensions.py` finds every `Registry` built with a door and requires it in `REGISTRIES` with a real case path, so item 1 could not pass with the door and without the key. Confirmed | Fixed by neither proposal as written, because the first would leave a list accepted and not applied between two commits: item 1 builds the registry with no door and no case path, which works as any other registry, and item 2 gives it both with the key, the registrar's door and §5.5. Item 2 names the test's `term` entry, its `_selecting` and its `isolated` |
| 9 | Important | Line 314; item 2 | `LEAVES` must classify every case leaf, and the test requires a probe of each `solve` leaf. Confirmed | Fixed: item 2 names `validation/case_leaves.py` and the leaf's kind, `solve`. It takes no probe: a probe's value is applied to all six models and a list's names are one model's, so the test names it beside `physics.model`, and VER-127 (b) is its probe. The survey found one more table, `test_keying.py:OFF_DEFAULT`, which item 2 now names |
| 10 | Important | Line 277; items 6 and 7; D8 | The scene's `write` held `field` and `value` alone, while `physics/set` requires `root`, `item` and `tool`, and the gallery has no write `set`. Confirmed in `writes.json` | Fixed as proposed: the scene carries `writes.set` and `context`, as `PlotScene` does, and the view sends the write under that name with that context. The gallery gains a write of its own, `gallery/set-term`, recorded in `writes.json`. VER-129 (b) and (f) |
| 11 | Important | Line 164; item 2; D7 | `ladder_off`'s `physics` is a name alone, and `suites/library.py:differences` reads it with `equations_of`, so the Library's note misread a composed candidate. Confirmed | Fixed as proposed: `ladder_off` takes `terms` too, `gui/web/library.py:terms_of` is new, and item 2 names both files and the two test files that hold the existing cases. VER-127 (g) |
| 12 | Nit | Line 324; item 4 | The fixture's third registration breaks the exact list that `test_ver85_env_lists_the_installed_registrations` asserts, and `_term` fixes its name. Confirmed | Fixed: item 4 names the test file and `cli/workbench.py`, `_term` takes a name, and a registration of kind `term` reports `unverified` as a model's does |
| 13 | Nit | Line 54; item 2; D6 | `_check_strategy`'s sentence names `physics.model` and offers the models that take the ladder, the composed model's own base among them. Confirmed | Fixed as proposed: a composed model takes a sentence of its own, with the case paths `numerics.continuation` and `physics.terms`. D6 and VER-127 (c) |
| 14 | Nit | Line 232; items 1 and 2; D4 | The door refused any name in a coupled model's list, and a variant only a name given to another term, so the order of a package's two calls decided. Confirmed | Fixed by accepting, since a term that is equal names one thing wherever it is found: both directions refuse a name given to another term. Refusing in both would forbid a package a named model beside its single term. D4, and VER-127 (d) with both orders |
| 15 | Nit | The hand-off, line 5; the plan's Status and Grounding | `a9bee455b`, `7e8eefe6c` and `c6e4869` are not ancestors of the head. Confirmed | Fixed: the plan names its commits by subject and grounds at `d4743cb`, an ancestor whose code is the head's; the hand-off is rewritten |
| 16 | Nit | `current.md`, line 23 | The earlier *Your call*, the colour of a positive value in a saved figure, left the page unanswered. Confirmed: it is the first lead of REV-p973-1 | Fixed: the question stands under *Waiting on the author* with its link |
| 17 | Nit | `current.md`, line 3 | The Status line stopped at 24 December. Confirmed | Fixed: 26 December added |

**What the fixes moved besides.** A new leaf reaches the workbench before any screen is built for it: Study's *More
values* offers every case path, and a manifest's rows dump the `physics` block, so item 2 gives the key its label and
records again the folders that VER-122 (c) names. Item 6 records with its own change for the same reason, where the
plan had left every recording to item 7; no component test reads what leaves. *Out of scope* says what Study offers.
VER-127 is amended in (a), (c), (d) and (g), and VER-129 in (a), (b) and (f), in the fixes' commit.

## The word targets

With the fixes the plan holds 7,733 words: 3,487 outside *Grounding* and *Implementation details*, 2,303 in the
grounding and 1,943 in the details, against targets of 3,500, 1,500 and 1,000. Before the review it held 5,570, 3,068,
1,488 and 1,014. The fixes added about 2,160 words: 815 of grounding facts, 930 of details (the control's two new
fields, the chip's five rules, the written equations without Body force, the list's own write and the gallery's) and
420 in the decisions, the items and the verification rows. The plan stands over its targets because eleven findings
each named code that it had not read, and each fix settles a case that the builder would otherwise have chosen; no
check and no grounding fact was cut (RUL-p988-3). The In brief is unchanged. Open: none.
