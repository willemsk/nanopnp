# Code review wp8.18-2: the composer's library, part 1 of 2

2026-12-26 · PR #1098, base `070d417b`, head `036c3ad3` · scope: `git diff 070d417b...036c3ad3`, items 1 to 5 of the
plan [`docs/plans/phase-8/wp8.18-the-composers-tool.md`](../plans/phase-8/wp8.18-the-composers-tool.md), against FR-40,
FR-25, FR-45, QR-12, QR-13, NUM-16, NUM-18, PHY-04, PHY-07, PHY-08, VER-61, VER-127, VER-128, WB-136, §5.3.1 to §5.3.3,
§5.4.3, §5.4.4, §5.5, RUL-8.18-1 and RUL-8.18-2 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's
nine leads · status: completed. The plan's review is [`wp8.18.md`](wp8.18.md).

Checks run: the library, the workbench's readers, the tests, the clauses and the guides of the diff read against D1 to
D7 and D10 to D12. Both of the guides' example lists were composed. Each new test was run on the reviewed head's code
and failed there. Tests run on the fixes, all passing: in `tests/tier1/`, `physics/test_composition.py`,
`physics/test_model_interface.py`, `physics/test_kernel.py`, `physics/test_switches.py`, `pipeline/test_case_terms.py`,
`pipeline/test_extensions.py`, `pipeline/test_keying.py`, `pipeline/test_case_leaves.py`,
`pipeline/test_stage_conformance.py`, `api/test_models.py`, `api/test_project_library.py`, `gui/test_gui_physics_side.py`,
`gui/test_gui_library_side.py`, `gui/test_gui_study_side.py`, `gui/test_gui_answers.py`, `architecture/` and `cli/`; in
`tests/tier2/`, `mesh/test_installed_package.py` and `physics/test_composed_models.py`. The strict documentation build
passed. One batch first ran without the thread limits, and two tests of `test_model_interface.py` failed in it; with
one thread for each linear-algebra library they pass, as the hand-off says. Not run here: the browser suite, the
component tests, macOS and Windows. No gate, no benchmark, no sweep and no `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 9 are the hunt's leads, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/web/fields.py:112`, `src/nanopnp/gui/workbench/suites/study.py:1943`; specification axis (§5.3.1; the plan's D2, *Study reads a value typed there as YAML*) | Confirmed. Study's *More values* drew the list of terms as a choice of one term, and wrote any text as one word, so every value was refused | Fixed: a path that takes a list of words has a text box, read as YAML writes a list or as names with commas between, which is how the box shows one. New test |
| 2 | Important | `src/nanopnp/physics/registry.py:114`; specification axis (§5.5, one name is one term) | Confirmed. A term whose display record had another name registered, and no case could then use it | Fixed: the door and a variant refuse it. §5.5, VER-127 (d) and the guide say so. The door's test covers both |
| 3 | Important | `src/nanopnp/physics/coupled_model.py:535`; numerics axis (§5.3.2, REV-71; §5.4.4) | Confirmed by reading. A variant's term with a drift and a force kept its drift with the flow off before this change, and its stored solve had the key of the new one | Fixed: a solve whose model leaves a term out for want of a slot names it under `unfit_terms` in its key. The revision stays at 2, so no shipped model's key moves; §5.3.2 has the same precedent for a correction model with no `use_wall`. New test |
| 4 | Important | `src/nanopnp/physics/terms.py:435`; physics axis (PHY-08) | Confirmed. With Body force out, a package's own equation for the force was written `0 = …`, and the momentum's right side as zero, while the solve held the force | Fixed: the symbol stays where a term in force has an equation for it, and the guide says how a force term joins Body force. New test. A force written under another symbol and joined to nothing still leaves the momentum at zero: see below |
| 5 | Minor | `src/nanopnp/api/project/studies.py:515`; standards axis | Confirmed by a test. `physics: {terms: 5}` stopped the change of a study's model with a `TypeError` | Fixed: the case's own refusal names the path. Test not kept, as outside the test scope |
| 6 | Minor | `src/nanopnp/solve/stage.py:226`; specification axis (§5.3.3) | Refuted. §5.3.3's NOTE has the deviation name the terms that *the case* leaves out and adds, not those in force. `solver.terms` lists the terms in force beside it, and the flow's switch off is a deviation of its own | None |
| 7 | Minor | `src/nanopnp/pipeline/checks.py:883`; specification axis (VER-127 (c)) | Confirmed. The refusal of a list named the switch to set in its words and not in its case paths | Fixed: the paths are the list's, the switch's or the correction's, and the model's. New test |
| 8 | Minor | `src/nanopnp/cli/reference.py:445`; specification axis (PHY-07) | Confirmed. The terms reference said that no case key takes out Momentum or Velocity continuity, and did not say that Advection and Body force need the flow | Fixed: each row names the switches that govern its term. Read in the generated page; no test |
| 9 | Minor | `src/nanopnp/physics/registry.py:427`; standards axis | Confirmed by reading. `composes` read the table of coupled models before the installed packages had filled it. The two loops over that table had the same fault: a first read inside one could change the table under it | Fixed: all three read the registry, whose first read loads the packages. No test |
| 10 | Minor | `src/nanopnp/gui/web/physics.py:679`; standards axis | This review's, confirmed by a test. The same `terms: 5` in a physics model's file stopped *Equations* with a `TypeError` | Fixed: the screen reads the list only where the file holds one, and the refusal stands on the pane. Test not kept, as outside the test scope |

**Left to the author:** nothing blocks the merge. Two recommendations.

- **A variant whose term can never fit its base** (from lead 3; older code, `src/nanopnp/physics/registry.py:287`). A
  variant of `pnp` whose term states a force is accepted, and never assembles the term. *Equations* gives the reason
  and `solver.terms` lacks the term, but nothing refuses it, as a list is refused. VER-127 (d) has such a term out in a
  variant, so a refusal would amend the clause. Recommendation: refuse it in `coupled_variant` in a later change.
- **A force that joins nothing** (from finding 4). The door could refuse a force term that neither joins Body force nor
  is an equation for the force. It would be one more rule of the extension interface. Recommendation: decide it with
  part 2's design round, whose card of a package's term shows the case.

For part 2's changelog note: the rule of one name in finding 2 is a new refusal of the doors `term` and `variant`.

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped. Each test of the diff is of a claim that VER-127, VER-128,
  VER-85 or VER-120 names.
- **The fit (§5.4.4).** For the six shipped models no term is out for want of a slot alone: their recorded solve keys
  hold. The fit is read before the correction, as D4 has it.
- **VER-128's oracles.** The two solves share one stored mesh, so the difference of the vectors is the difference of the
  fields; the norm carries `r dr dz`; and the test that the flow moves each field above 10⁻⁶ fails where a list is not
  applied. No tolerance of the row moved.
- **One rule (QR-13).** `composed`, `with_term`, the terms reference and *Equations* read `controls`. No weak form is
  written twice, and `physics/` gains no backend construct.
