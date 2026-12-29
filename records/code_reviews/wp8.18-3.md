# Code review wp8.18-3: the composer's tool, part 2 of 2

2026-12-26 · PR #1099, base `0dfdd6d7`, head `2d4fb42b` · scope: `git diff 0dfdd6d7...2d4fb42b`, items 6 to 19 of the
plan [`docs/plans/phase-8/wp8.18-the-composers-tool.md`](../plans/phase-8/wp8.18-the-composers-tool.md), against FR-20,
FR-25, FR-40, FR-45, QR-13, QR-16, IF-09, PHY-08, VER-127 (d) and (g), VER-129, §5.4.3, §5.4.4, §5.5, WB-134, WB-136,
WB-142, WB-156 to WB-158 and RUL-8.18-3 to RUL-8.18-6 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review`
hunt's twelve leads · status: completed. Part 1's review is [`wp8.18-2.md`](wp8.18-2.md).

Checks run: the server's code, the view, the tests, the clauses, the guides, the changelog note and the records of the
diff, read against D7 to D11 and D14 and the plan's Outcomes. Each new server test, and each new or extended component
test, failed on the reviewed head's code. Tests run on the fixes, all passing: in `tests/tier1/`, `architecture/`,
`gui/test_gui_physics_side.py`, `gui/test_gui_study_side.py`, `gui/test_gui_library_side.py`, `gui/test_gui_answers.py`,
`physics/test_composition.py`, `pipeline/test_case_terms.py` and `pipeline/test_extensions.py`; the component tests
`views/equations`, `suites/physics` and `writes`; and the browser's `tests/gui/suites/test_gui_physics.py`. The strict
documentation build passed. The answers of `project/shared` were recorded again. Not run here: the rest of the browser
suite and of the component tests, the kit's measures K1 to K11 on the changed view, macOS and Windows. No gate, no
benchmark, no sweep and no `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 12 are the hunt's leads, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/suites/physics.py:1440`, `web/plugins/views/equations/view.ts:309`; specification axis (WB-156, VER-129 (b)) | Confirmed. A listed term that the model can never solve stood under *Add*, and the press deleted its name | Fixed: `TermOffer.drops` marks such a write; its button reads *Remove*, beside the reason. VER-129 (a) and (f) and the guide say so. New tests, on the server and on the page |
| 2 | Important | `src/nanopnp/physics/registry.py:569`; specification axis (VER-129 (b)) | Confirmed. A press deleted every listed name that no term here has, without a word | Fixed: `with_term` keeps such a name after the others. The solve still refuses the list and names it, and the form's button takes the list away. VER-129 (b) says so. New test |
| 3 | Important | `src/nanopnp/physics/terms.py:320`; physics axis (NUM-04, PHY-07) | Confirmed. With the density correction `none`, Variable density was offered as `ϱ⁰ = ϱ⁰(⟨c⟩)` and Density continuity with `∇ϱ⁰`; with variable density off, Inertia was offered with `ϱ`, which the momentum then wrote `ϱ⁰` | Fixed: `alone` leaves a term the property that it needs, and writes the symbols of the terms that stay out (`PhysicsModel.still_out`). VER-129 (a) says so. New test, which compares Inertia's part with the equation that takes it |
| 4 | Important | `src/nanopnp/gui/workbench/suites/physics.py:907`; specification axis (VER-129 (e)) | Confirmed. Nothing said that the shown study sets its own `physics.terms`, so the chips described a model that the study does not run | Fixed: a note in the form names the study and what it runs. The note stands in the form alone, which holds the box of the terms, and not in the scene as well. New test |
| 5 | Important | `web/plugins/views/equations/view.ts:97`; specification axis (VER-129 (f)) | Confirmed by a test. KaTeX refuses an alignment inside the marked group, so the card showed the marked source | Fixed: the equation is then set without its marks. New test |
| 6 | Important | `web/plugins/views/equations/view.ts:329`; specification axis (FR-40's tool alone composes) | Confirmed. Every `views:equations` scene had the column and its sentence, which is false where nothing composes a model | Fixed: the column stands where the scene names a write or offers a term. The plugin guide says so. New test |
| 7 | Minor | `web/src/frame/commands.ts:178`; specification axis (VER-129 (f)) | Confirmed by a test. A link to `physics.terms` focused nothing and gave up after 10 s | Fixed: a chip or a term to add whose press writes the list carries its path. The first of them takes the focus, which is the refused term's where no other term is out. Existing tests extended |
| 8 | Minor | `src/nanopnp/gui/workbench/suites/physics.py:1408`; physics axis | Confirmed. A part in force whose host is not written stood on the Poisson card | Fixed: it stands at the first equation that it adds to. New test |
| 9 | Minor | `src/nanopnp/gui/workbench/suites/physics.py:1255`; specification axis (WB-42) | Confirmed: the recorded *spare* model lacked `μᵢᵉˣ`, `R` and `T` | Fixed: the offers' equations are read too. Seen in the recorded answer; no test of its own |
| 10 | Minor | `src/nanopnp/physics/terms.py:51`; standards axis | Confirmed. The docstring of `READS` stood under `_FORCE` | Fixed |
| 11 | Minor | `web/plugins/views/equations/view.ts:524`; specification axis (QR-16) | Confirmed by a test. A redraw moved the focus to the other chip of the same name | Fixed: the chip of the same equation takes it, and another of the name only where that one is gone. New test |
| 12 | Minor | `src/nanopnp/gui/workbench/suites/physics.py:1466`; standards axis | Confirmed by reading. A term of an unknown slot was said to set a property | Fixed: its reason stands alone. No test |
| 13 | Minor | `src/nanopnp/gui/web/physics.py:701`; specification axis (§5.4.4; VER-129 (a)) | This review's, by reading. A listed single term that adds to no slot, or that a switch or a correction governs, read as in force in the equations, though the solve refuses the list | Fixed: `term_state` gives the control's reason, so the term stands among those to add, with *Remove*. No test of its own |
| 14 | Minor | `changelog.d/wp8.18.md:27`; standards axis (`.claude/rules/python.md`, an extension-interface break) | This review's. The note left out part 1's new refusals of a variant's term by its name, which `wp8.18-2.md` had asked for | Fixed: recorded with its migration |
| 15 | Minor | `src/nanopnp/gui/workbench/scenes.py:61`; standards axis | This review's. The plugin guide names `TermOffer`, and `__all__` lacked it | Fixed |

**Left to the author:** nothing.

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped: each test of the diff is of a claim that VER-104, VER-127 or
  VER-129 names.
- **One rule (QR-13).** The chips, the refusals and the solve read `controls`. The equation a term adds to and the forces
  the solve applies are read from the kernel's slots, never declared, and no weak form is written in a screen.
- **The forces (PHY-08; RUL-8.18-4).** The momentum keeps `f` while any force is in force, and the sentence leaves out
  the inertia, which its left side writes. The test takes the forces from the built model's own densities.
- **A variant's fit (RUL-8.18-3).** The refusal reads the fit under every setting of the base, so a force in a variant of
  `pnp-ns` stays accepted. No shipped model is touched.
- **The records.** The Outcomes, the status lines, the design rows WB-156 to WB-158, §5.5's NOTE and the holds file agree
  with the code. REV-8.18-1 and REV-8.18-2 were recorded before this review.

## The focus after *Remove*

2026-12-26 · PR #1099, base `d3e2b15d`, head `8cc7d415` · scope: `git diff d3e2b15d...8cc7d415`, the fix that keeps the
focus on a removed term's row, against VER-129 (f) and QR-16 (WCAG 2.2's 2.4.3 and 2.4.7) · reviewer: `np-reviewer`,
Opus 5.6, with no hunt · status: completed.

Checks run: the view, its test, the clause, the criteria's walk and the plan's Outcome, read against one another. The
diff's test fails on the base's view, and its extension fails on the reviewed head's. Tests run on the fix, all passing:
the component tests `views/equations` alone, in Chromium. Not run: the browser suite, the kit's measures, and any
screen reader.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Minor | `web/plugins/views/equations/view.ts:344`; specification axis (QR-16) | Confirmed by a probe in the component tests. Every offered row with no button took the focus on a click of its text, with no ring. Each later redraw then scrolled the column back to that row: from 600 px to 160 px, where the base's view stayed at 600 px | Fixed: only the row that the view itself focuses can hold the focus, and it is named and described then. A click elsewhere focuses the column, as before the diff. The diff's test is extended to say so |

**Left to the author:** nothing.

**Checked and found true.** VER-129 (f)'s new words are what the view does: the server offers the term again after the
press, with its reason and no write, and the view gives such a row no button. Where a control governs the term, its row
has a link to it instead, which takes the focus. The row is ringed after a press by the keys and is no stop of the Tab
key, which goes on from it to the next term's button. The clause needed no change for the fix above. The focus still
prefers the same equation's chip, then the equations before the column.
