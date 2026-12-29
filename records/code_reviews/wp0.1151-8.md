# Code review wp0.1151-8: Analysis and Study split, part 7 of the stack

2026-12-29 · PR #1160, head `e003d26` on base `061f549` · scope: `git diff 061f549...e003d26` against D2, D3, D8, D10 and items 32
to 37 of the plan [`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md),
RUL-0.1151-1, VER-134 (a) and (b), VER-125 and VER-126 · reviewer: `np-reviewer`, Opus 5.6, with the `/code-review` hunt's one
finding as a lead · status: completed. Part 6's review is [`wp0.1151-7.md`](wp0.1151-7.md).

Checks run: with the fixes, `tests/tier1/architecture/`, `test_{error_base,source_conventions}.py` and
`test_gui_{study_side,analysis_side,history,follow,notebooks}.py`; before them, `test_gui_expanded.py` too; the browser files
`test_gui_{analysis,study}.py`; mypy over `src/`; `same_tree.py --moved` on every split of the package so far; and the recorded
answers of the two trees, compared by value as described below. Not run: Tiers 2 and 3, the other browser files, the component tests
(no file under `web/` changes), the strict documentation build, and any gate, benchmark, sweep or `--nightly`. Line numbers are the
reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `src/nanopnp/gui/workbench/suites/analysis/tree.py:82` and nine more | Axis 1 (§8.4.2). The hunt's lead, confirmed. Ten public methods of the parts had no docstring, because it stayed on the method of `AnalysisSide` or `StudySide` that hands the call on: `tools` and `tree`, `forms.py:pane`, `maps.py:map`, `saving.py:{notebook, notebook_address}`, `shown.py:{tools, pane, states}` and Study's `writes.py:set` | Fixed: each has a summary line. The full text stays on the class that other code calls |
| 2 | Minor | `.claude/scripts/same_tree.py:184` | Axis 2 (D2). Confirmed on a small example. The join's fix reads `self.<part>.x` as `self.x` only in a part and in a class that was cut up, but it took any old class that names a part for a cut-up one. A form that is only moved and now takes a part, as part 8's forms will, could still have `self._side.x` written for `self.x` with no line in the report. No class of this part's splits is in that case | Fixed: a class counts as cut up where it lost a method. The example is now named, and the output for the 21 splits made so far is the same, byte for byte |

The fixes are one commit, `fix: close the review gaps in the split of Analysis and Study`. The diff adds no test, so none was dropped.

## Checked and found true

- **The statements are the same.** `same_tree.py --moved` finds all 50 of `gui/web/analysis.py` and all 165 of `gui/web/study.py`
  the same. In the suites, 220 and 232 are the same and three each differ, by an annotation, by the parts that `__init__` makes, or by
  the object a call is made on. The new ones are the parts, their `__init__` and the methods that hand a call on. The script reads no
  comments, so these were compared apart: only the headings between groups of methods are gone.
- **No call reaches the wrong part.** Each method that the parts call on one another is defined in one part alone, so mypy finds a call
  to any other. The names held twice are the methods that hand a call on, `_sweep`, and `_sample` and `_outputs`, which the form
  and the writes each had before.
- **The state is held once.** `unfolded`, `scrubbed`, `columns`, `kept` and each lock stay on the side. The parts reach them through
  it at each call and copy none. `_SweepForm` takes five values from its form, which sets each once, before it makes the part.
- **The order of effects.** The sides register the same calls with `opened` in the same order, and making a part does nothing else.
  `reads()` and `writes()` give the same names in the same order, with the same arguments.
- **The answers are the same by value.** Every folder of `web/tests/answers/` and `writes.json` was recorded from a copy of each tree.
  Of the folders' 1,048 files, 1,014 are equal once dates and temporary folders are set aside. The other 34 differ in the queue's
  clock times, in seconds measured and, in two manifests, in hashes. With both trees run in one folder, the case's, the quantities'
  and the report's hashes are equal, and the manifest's own differs with its seconds and its time of creation.
- **Names and imports.** Each new module imports alone in a fresh process and loads no heavy package. Every name that the four
  packages export has a reader outside, and `index.json`'s `suites.study.MapScene` resolves. No part imports its own package.
- **The patches in tests.** Each is at the part that reads the name. `sweep_label` is read in two parts, and the test patches
  `web/study/runs.py`, whose read it is about. With the parts' names set aside, no test changes an expected value, and both files
  hold as many tests as before.
- **The records.** VER-125, the knowledge note on the Study suite and the row in `errors.py` name the new places. The size list loses
  its three files, and the largest part has 956 lines (VER-134 (a)).
