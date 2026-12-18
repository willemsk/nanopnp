# Code review wp8.24-2: the results extended, the package's review

2026-12-18 · PR #904, base `f72b241`, head `241dc60` (reviewed at `38dc2ed`, whose two later commits are a hand-off
note and `chore: log the measures`) · scope: `git diff f72b241...241dc60`, against the plan
[`docs/plans/phase-8/wp8.24-the-results-extended.md`](../plans/phase-8/wp8.24-the-results-extended.md),
criterion 18 of the Phase 8 plan, VER-114 (a) to (k), FR-28, FR-32, FR-44, WB-56, NUM-23, NUM-24 and its NOTE on a
section's band, §5.3.5's NOTE, RUL-8.24-1 to RUL-8.24-3 and REV-8.24-1 · reviewer: `np-reviewer`, Opus 5.5 at
medium, with the `/code-review` hunt's four leads · status: completed. The plan's review is [`wp8.24.md`](wp8.24.md).

Checks run: `post/sections.py`, `post/streamlines.py`, `post/datasets.py`, `FieldDifference.relative`,
`RunResult.section_currents` and `api/project/exports.py` read against D1 to D11 and VER-114's oracles (the measure
`2π ∫ f r dr` in metres, four Gauss points on each stretch, the band's half-width, the indicator's sides, the
cis-referenced bias of a recorded run, a sweep's line and a measured file); every new test read against the test
scope; REV-8.24-1 probed on the `solved` state, booted with a logging handler that prints each warning's stack, then
`Project.results.section_currents` called in the booting process and in a fresh one, with `Project.problems()` and
the project's files compared before and after; a measured file with R's quoted header read before and after the fix;
a current panel with no series drawn to PDF; the gallery's stale import run. Tests run:
`tests/tier1/post/test_datasets.py`, `tests/tier1/api/test_project_exports.py`,
`tests/tier1/api/test_project_results.py` and `tests/tier1/gui/test_gui_analysis_side.py` (168 passed), then
`test_project_results.py` after the drop (35 passed). The browser suite could not run: this host has no Playwright
browser. No benchmark, no gate, no `--nightly`.

## Findings

Line numbers are the reviewed head's. Leads 1 to 4 are the hunt's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/api/project/exports.py:248`; specification axis (D4, D11; FR-28, FR-44) | The hunt's lead. `_section` called `section_currents` for each run with no `try`, so one run without a membrane, a transport model or its solve made the figure, the data file and both commands fail, where Analysis's `_section_currents` notes that run and draws the rest. Confirmed | Fixed in `e602a1c`: each run's `NanopnpError` becomes the same note as Analysis's, in the panel's notes; a panel with no series still draws |
| 2 | Important | `src/nanopnp/api/project/exports.py:577`, `src/nanopnp/gui/workbench/suites/analysis.py:1030`; physics and numerics axis (a plausible wrong answer); D6, FR-44 | The hunt's lead. A fixed `range` on a relative map was read as percent by the export and as the quantity's display factor times the range, read as percent, by Analysis: a potential's `±0.05` gave ±0.05 % in the PDF and ±50 % on screen. `MapGroup.range` is documented in SI, which for a fraction is `±5 %`. Confirmed | Fixed in `e602a1c`: both read a relative map's range as a fraction and draw it in percent (`scenes.PERCENT`, `100.0`); `MapGroup.range`'s docstring says so. No clause moves: §5.3.5 gives the range no unit and the model held it in SI |
| 3 | Important | `.claude/scripts/gui/gallery/gallery.py:435`; standards axis (item 8 moved `pore_window`) | The hunt's lead. The gallery's `outline` imported `pore_window` from `gui.web.analysis`, which item 8 emptied of it; the import raises. Confirmed by running it | Fixed in `e602a1c`: imported from `nanopnp.plot.data` |
| 4 | Minor | `src/nanopnp/post/datasets.py:94`; specification axis (D8; §5.3.5) | The hunt's lead. `_rows` split lines by `str.split`, so R's `write.csv` header `"bias","current"` gave columns named with their quotes and a refusal that names `"bias"` beside the `bias` asked for. Confirmed | Fixed in `e602a1c`: `csv.reader` with the chosen delimiter; the quoted header and quoted cells read, a semicolon file as before |
| 5 | Minor | `tests/tier1/api/test_project_results.py:806, 832`; standards axis (`.claude/rules/tests.md`, test scope; §8.2.13 N1) | `test_ver114_h_a_group_the_new_kinds_cannot_draw_is_refused` and `test_ver114_h_a_cut_placed_twice_or_off_the_half_plane_is_refused` test the results file's schema refusals, which enforce no numerical or physical gate; VER-114 (h) and the plan's row name neither | Fixed in `d9f6cc9`, in its own commit |
| 6 | Minor | `tests/tier1/api/test_project_results.py:892`; standards axis (*Identifiers*) | The residuals test against a sweep's line carried `ver114_a`, the streamlines' item; it is (f)'s | Fixed in `e602a1c`: renamed `test_ver114_f_…` |
| 7 | Minor | `tests/gui/suites/test_gui_analysis.py:798`; standards axis (prose in code, §8.4.2) | The comment gave REV-8.24-1's cause as a restore logging the run's mesh warning again, which finding 8 refutes, and cited the item's identifier in prose | Fixed in `cf8b1b9`: the comment says the cause is not yet found |
| 8 | Low | REV-8.24-1; standards axis (the browser test's independence) | The open item's diagnosis does not hold. The warning "The wall size 0.2500 nm is coarser than lambda_D/5" is logged once, by `mesh/stage.py:_generate` while `boot("solved")` solves the run; `RunResult.section_currents` reads the stage-6 artefact through `deployed_mesh`, and in the booting process and in a fresh one it logged nothing, left `Project.problems()` empty and wrote no project file but the store's `last-read` marks. The workbench's *Problems* list is `project.problems()` and `builds.refusals`, never a log record, so no warning becomes *Problems1*. What did is not found: it needs the browser pair, which this host cannot run | Left to the author. Recommendation: keep the item open with this diagnosis; run the section test with `current` on, then `test_ver112_k_…`, on one shared server, and read the problem's `item` and `message` from `frame/problems`; restore the smoke test's `current` once it is found. Not small: it needs a browser |

## Checked and found true

- **Section values (D3; VER-114 (c)).** The stretches come from the quantity's own cells' corner edges, crossings
  merged at 10⁻¹² of the span; each stretch is integrated by four Gauss points with weight `half · w · r`, both in
  metres, and multiplied by `2π`; a stretch whose midpoint reads NaN, through the solid, is left out of the integral
  and the area alike. The average divides by the covered area and is NaN where none is.
- **Section currents (D4; NUM-24's NOTE; RUL-8.24-2).** The span is `membrane_band(data, fraction=1.0)`; a height
  not strictly inside it is refused, naming the span, with `rule=("NUM-24", "NUM-26")`; the band's half-width is the
  least of a tenth of the span and the distances to both faces, so it never reaches a face, and `axial_indicator`'s
  check still runs. The order and the measures are the solve's (`model_options.order`); the answer is the
  indicator form's, never a cross-section sum. The test holds each species and the total at 10⁻⁶ of the largest
  species current, and a face and a height beyond it are refused. `departure` is None at zero bias between equal
  reservoirs.
- **Streamlines (D1; VER-114 (a)).** RK4 on the unit direction, the step judged against two half steps to
  `tolerance · s`, halved on refusal, doubled to a cell under a 32nd of it; a NaN anywhere in a step refuses it
  until the step is under 10⁻⁶ s, so no line is carried through a NaN; a step leaving the window is retaken to the
  edge. The stall rule added at `6d98fc0` is in its knowledge note with an in-scope test.
- **The relative difference (D6; VER-114 (e)).** The floor is 10⁻³ of the largest finite `|first|` or the one
  given, refused unless finite and above zero; a zero first run gives NaN everywhere.
- **Residuals (D9; VER-114 (f)).** A sweep's line stands at the cis-referenced bias (`sweep_lines`), a run's marker
  at its recorded `bias_V`, which is also cis-referenced; a point beyond the line's ends is left out of every sum;
  χ² divides by error bars in `y`'s unit.
- **The export (D10, D11).** `api/project/exports.py` imports nothing of `gui`; the PNG's width is rounded to whole
  pixels; each format carries the fingerprint under the key the plan names; the CLI offers 85 and 175 mm and 300 and
  600 dpi alone.
- **The tests kept.** No tolerance moved and no test was skipped; the other new tests test physics, numerics, a core
  mechanism, the plan's GUI checks of VER-114 (k), or are thin smoke tests of an entry point.
- **REV-8.24-2 and REV-8.24-3** are the author's, from the digest's notes, and were not reviewed here.
