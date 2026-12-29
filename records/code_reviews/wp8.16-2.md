# Code review wp8.16-2: the wording and the messages, part 1 of 4

2026-12-24 · PR #1062, base `35e8e8b5`, head `d1d17ec0` · scope: `git diff 35e8e8b5...d1d17ec0`, items 1 to 8 of the
plan [`docs/plans/phase-8/wp8.16-the-audit-and-polish.md`](../plans/phase-8/wp8.16-the-audit-and-polish.md), against
VER-88 (e), VER-125 (a), VER-102, VER-120, FR-35's NOTE, WB-21, WB-52, WB-78, WB-80 and WB-81 · reviewer:
`np-reviewer`, Opus 5.6, with the `/code-review` hunt's two leads · status: completed. The plan's review is
[`wp8.16.md`](wp8.16.md).

Checks run: the diff of code, tests, scripts, clauses and guide read against the plan's D2 and D3; the 203 changed
answers not read one by one, but compared with the server by `test_gui_answers.py`. Every string literal of `gui/` was
scanned for a semicolon, a modal verb and an opening clause, since VER-88 (e) reads a form's literal keywords alone.
Findings 1 and 3 were reproduced on the reviewed head. Tests run on the fixes, each file alone and all passing:
`tests/tier1/gui/test_gui_answers.py`, `test_study_runs.py`, `test_gui_scenes.py`, `test_gui_settings.py`,
`test_gui_study_side.py`, `test_gui_analysis_side.py`, `test_gui_meso_side.py`, `test_gui_continuum_side.py` and
`test_gui_frame_side.py`; `tests/tier1/physics/test_analysis.py`; `tests/tier1/charge/test_charge_deposit.py` and
`test_derived_dielectric.py`; `tests/tier1/validation/test_error_base.py`; and `web/tests/views/table.test.ts`,
`plot.test.ts`, `web/tests/suites/meso.test.ts` and `study.test.ts`. No browser suite, gate, benchmark or `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 and 2 are the hunt's leads.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/web/runs.py:650`, by `gui/web/numbers.py:science`; numerics axis (VER-44) | Confirmed, and wider than the lead: `science` raised on a NaN tolerance of an older record, and on a NaN or infinite update too, so the view of a solve that diverged would not open | Fixed: `science` writes a number that is not finite as `nan` or `inf`, as the view did before. New test of VER-44, three cases |
| 2 | Important | `src/nanopnp/gui/web/study.py:430`; specification axis (WB-112; VER-103 (x)) | Confirmed. *Points* copied a negative bias with U+2212 and a small value as a raised power, which a spreadsheet reads as text. Other tables' cells did so before this part | Fixed on the page: a cell that is one number is copied in ASCII, `-2.5e-10`; every other text is copied as shown. A number box's reader, `typedText`, moves to `chrome.ts` for both. WB-112 and VER-103 (x) say it; new test of (x) |
| 3 | Minor | `src/nanopnp/gui/web/fields.py:220`; specification axis (WB-78; VER-125 (a)) | Confirmed. A refusal about a whole supplied input read "supply the charges through Pqr", as `INPUT_BLOCKS` named the leaves alone; `inputs.eps_r` read "Eps r" | Fixed: a block reads by its own name, *PQR*, *Permittivity map*. Asserted in the test of (a) |
| 4 | Minor | `src/nanopnp/gui/web/checks.py:131`, `:138`, `:217`, `:331`, `:656`, `:743`; `gui/web/analysis.py:188`; `suites/meso.py:1689`; `workbench/app.py:339`; standards axis (WB-52; D3) | Confirmed. Nine texts that the one read left kept a modal verb or an opening *Its*; `analysis.py`'s *may* is this part's own | Fixed: each is reworded. Two tests of the charge gates name the new title |
| 5 | Minor | `src/nanopnp/gui/web/analysis.py:888`; specification axis (D3) | Doubt. A swept axis was titled by its path's last part, so a sweep over the pH read "ph" and one over the pore's radius "radius (nm)" | Fixed: the title is the field's label. "bias (mV)" and "concentration (M)" are unchanged, and so is every factor |
| 6 | Minor | `src/nanopnp/gui/web/settings.py:470`, `gui/workbench/interface.py:327`; standards axis (WB-81) | Confirmed. Two reworded messages quoted a name as Python does | Fixed |

## Left to the author

- **Quoted names in the workbench's refusals** (confirmed by reading, minor; older code). Some 40 refusals of `gui/`,
  most in `suites/{molecular,meso,continuum,physics,served}.py` and `workbench/{app,frame}.py`, still write a name or a
  value with `!r`, as "The project has no molecular model 'x'." and "is a number, not None", which WB-81 bars.
  *Recommendation:* a review item, or part 4's item 23: drop `!r` from a name and write a value with `text_of`, as
  Study does, and let VER-88 (e) count `!r` under `gui/`.
- **VER-88 (e) reads no text that reaches a form through a constant, a variable or a position** (confirmed, minor).
  Finding 4's texts passed it so. The clause says *literal text*, so the code holds the clause. *Recommendation:* a
  review item: read each literal of two words or more that `gui/` holds outside a docstring for the modal, semicolon and
  possessive rules, with `STYLE_EXEMPT` for a header or a command.

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped: each is of VER-88 (e) or VER-125 (a), or guards that a number, a
  hash or a date in a message is not changed.
- **VER-88 (e).** `STYLE_LEFT_OUT` and `ALWAYS_RULES` are gone; the two rows of `STYLE_EXEMPT` are fragments of a
  template; `kit.cjs`'s `code` pattern is `_CODE`'s.
- **VER-125 (a).** Every dotted path of `case_fields` has a label of its own; a file's name, a word that is no path and a
  path of one word stay, and `_reason` finds its line and number before the label is put in.
- **Boxes.** A box is written by `_boxed`, in plain text with every figure, and reads back whole.
- **Numerics.** No form, flux, boundary condition, gate or tolerance changes; the axes' factors are as before.
