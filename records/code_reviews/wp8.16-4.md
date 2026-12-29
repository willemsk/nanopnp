# Code review wp8.16-4: the Units setting, part 3 of 4

2026-12-24 · PR #1067, base `de64c6e8`, head `f3154828` · scope: `git diff de64c6e8...f3154828`, items 17 to 22 of the
plan [`docs/plans/phase-8/wp8.16-the-audit-and-polish.md`](../plans/phase-8/wp8.16-the-audit-and-polish.md), against
VER-125 (e), (f), (g), (h), (m), (n) and (o), VER-79, WB-21, WB-78, WB-149 and RUL-8.16-1 to RUL-8.16-3, RUL-8.16-7 and
RUL-8.16-8 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's six leads and one lead of the rebase ·
status: completed. The plan's review is [`wp8.16.md`](wp8.16.md), part 1's [`wp8.16-2.md`](wp8.16-2.md) and part 2's
[`wp8.16-3.md`](wp8.16-3.md).

Checks run: the diff of code, tests, scripts, clauses and guide read against the plan's D4; the recorded answers not
read one by one, but compared with the server by `test_gui_answers.py`. The rebase's fix in `numbers.py:shown` and its merges
in `fields.py:plain` and `analysis.py:_axis_words` were read line by line, and `plain` run on eleven messages, twice
each, since the server words a refusal twice. Findings 1 to 9 were reproduced on the reviewed head, all
but 6 and 7 by the tests added here. Tests run on the fixes, each passing: `tests/tier1/gui/test_gui_analysis_side.py`,
`test_gui_answers.py`, `test_gui_meso_side.py`, `test_gui_molecular_side.py`, `test_gui_physics_side.py`,
`test_gui_scenes.py` and `test_gui_study_side.py`; `tests/tier1/api/test_models.py`; the folders `tests/tier1/sweep` and
`tests/tier1/architecture`; `tests/tier1/validation/test_error_base.py`; and `web/tests/frame/form.test.ts`. No browser
suite, gate, benchmark, sweep or `--nightly`.

## Findings

Line numbers are the reviewed head's. Findings 1 to 6 are the hunt's leads in its order, and 7 is the rebase's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/gui/workbench/suites/analysis.py:1147`; numerics axis (VER-125 (g)) | Confirmed. A range of 0 to 0.2 typed in M was drawn over a concentration map in mol m⁻³, ahead of the group's own range, because `_colours` rebuilt the bar's colours without their unit | Fixed: `_colours` drops a range of another unit first, `%` for a relative view. New test through `AnalysisSide.map` |
| 2 | Important | `src/nanopnp/gui/web/study.py:449`, by `suites/study.py:1477`; specification axis (WB-149; VER-125 (h)) | Confirmed. An axis over a study's variable took its unit from the variable's name: 150 typed for `c0`, declared in M and shown as 150 mol m⁻³ under *Variables*, was stored as 150 M, and `salt_M` took `150 mol/m^3` as a text | Fixed: list, steps, range, *Values* line and *Points* read the unit that the variable declares, and a typed unit is converted into it exactly (`typed_number(text, unit=...)`). It holds under *Natural* too. New test |
| 3 | Important | `src/nanopnp/gui/workbench/scenes.py:893`; numerics axis (VER-125 (g)) | Confirmed. The empty unit that the page sends for a bar with none was read as no unit named, so the range outlived a change to a quantity with one | Fixed: an empty unit is kept as a unit. The existing test gains the case |
| 4 | Important | `src/nanopnp/gui/workbench/forms.py:359`; specification axis (VER-125 (h)) | Confirmed, though not in the lead's scenario: the schema reads a quoted `"0.15"` as 0.15 and refuses nothing. A quoted number that it does refuse, as `"-0.15"`, was shown as −150 beside a refusal of −0.15 | Fixed: only a text that holds a list (`FormField.lists`, not served) has its numbers converted. The existing test gains the case |
| 5 | Important | `src/nanopnp/gui/web/study.py:597`, `src/nanopnp/sweep/generate.py:132`, `:143`, `:152`; specification axis (VER-125 (f)) | Confirmed. A range or steps refused in Study named 0.05 and 0.01 where the boxes hold 50 and 10 | Fixed: each number is written with its unit, which the workbench turns as it turns any other. A charge edit's stay in e. New test |
| 6 | Important | `src/nanopnp/sweep/generate.py:175`; specification axis (VER-125 (f)) | Confirmed. "The range of Concentration is 5000 mol m⁻³ to 1" | Fixed as 5, for the logarithmic range too; the command line names the units as well. Covered by 5's test |
| 7 | Minor | `src/nanopnp/gui/web/analysis.py:891`; specification axis (WB-78) | Confirmed for the name: a second axis over the pH read "ph 7.4", and one over the water's diameter "a water 0.3 nm". The unit under *SI* is right for each numeric case path | Fixed: `group_words` takes the sweep's rows and names each value by its path's label, as the axis's title does. Two paths of one last part keep the recorded name |
| 8 | Important | `src/nanopnp/gui/web/physics.py:381`; specification axis (WB-149) | Confirmed, no lead. Beside a Physics box in mol m⁻³ stood "Study X sets its own value, 0.2 M" | Fixed: `aside` takes the look. New test |
| 9 | Important | `src/nanopnp/gui/workbench/suites/study.py:1474`, `:1887`; specification axis (WB-149) | Confirmed, no lead. `1_000` typed in Study's value or list is no number to the page, which adds no unit, but one to YAML: it was stored as 1000 M | Fixed: refused under *SI*, as Physics refuses it. New test |
| 10 | Minor | `web/src/frame/Form.tsx:666`; specification axis (VER-125 (m)) | Confirmed, no lead. A number's box took a comma for a list's, so `0,15` was sent as `0 mol/m^3,15 mol/m^3`, and the refusal quoted a text never typed | Fixed: only a text's box is parted. The existing test gains the case |
| 11 | Minor | `src/nanopnp/gui/web/physics.py:889`; specification axis (WB-149) | Doubt. The note of a changed model converted a float alone, and a file may hold a whole number | Fixed |

VER-125 (f), (g), (h) and (m) say what findings 1 to 4, 5 to 7, 8, 9 and 10 now hold.

## Left to the author

- **A swept variable's unit in Analysis** (confirmed by reading, minor; older code, made larger by *SI*).
  `web/analysis.py:_axis_words` and `group_words` take a variable's unit from its name. A sweep over `c0` in M has an
  axis with no unit, and one over `salt_M` declared in mM reads a thousand times off in both modes. *Recommendation:* a
  review item: read the unit that the sweep's case declares, as Study now does. The sweep's rows do not hold it.
- **A variable declared in mM under *SI*** (doubt, minor). It stays in mM, in *Variables* and in its axis, because the
  library's table converts M alone. WB-149 says that a concentration reads in mol m⁻³. No number is wrong.
  *Recommendation:* leave it: the unit is the user's own.
- **A range typed on a map group with a logarithmic scale** (confirmed by reading, minor; older code).
  `suites/analysis.py:1149` takes the scale from the read once the read names anything of the bar, and the page sends no
  scale that the user did not choose, so the first end typed turns the map linear. *Recommendation:* a review item:
  let `BarColours.kind` be None where the read names no scale.
- **A quoted number that the schema accepts** (confirmed, minor; older code). A physics file with
  `concentration_M: "0.15"` runs at 0.15 M, but its box in Physics is empty in both modes, without a refusal
  (`suites/physics.py:_Form.field`). *Recommendation:* a review item: show the number that the model runs with.

## Checked and found true

- **The test scope (§8.2.13 N1).** No test is dropped: each is named by VER-125. No two test modules share a name
  (VER-79).
- **The rebase.** `shown` gives a and z to a charge alone, and each unit its own least prefix, with either number style
  and at 0. `plain` applied twice changes nothing, and a charge edit's paths keep e through both.
- **VER-125 (e).** The three factors hold: 1000 exactly, 1.602176634 × 10⁻¹⁹ C, and that charge times 10²⁷ for
  one per nm³.
- **What is typed.** A page read before the setting changed still sends what its box showed: a number with its unit, or
  a bare one from a box in M. The page's pattern of a bare number is the reader's own.
- **What is stored.** The relative floor and an overlay's level are divided by the factor that their box is multiplied
  by. Files, records, *Manifest* and the command line keep their units.
- **The page.** Forms, trees, views and marks read again on `frame:numbers`, and a plot's range is dropped by its axis's
  title.
- **Physics.** No form, flux, boundary condition, gate or tolerance changes.
