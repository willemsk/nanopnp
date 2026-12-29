# Code review wp0.1151-11: the open items, part 10 of the stack

2026-12-29 · PR #1164, head `90853e7` on base `79464ab` · scope: `git diff 79464ab...90853e7` against D12 and items 53 to 59 of
the plan [`docs/plans/standalone/wp0.1151-tidy-codebase.md`](../plans/standalone/wp0.1151-tidy-codebase.md), RUL-0.1151-8 to
RUL-0.1151-15, IF-05, IF-02, §5.3.5, VER-29, VER-49, VER-70, VER-103 (e), VER-117 (k), VER-134 and WB-21 · reviewer: `np-reviewer`,
Opus 5.6, with the `/code-review` hunt's three findings and one red test of CI as leads · status: completed; one choice is left to the
author (finding 3). Part 9's review is [`wp0.1151-10.md`](wp0.1151-10.md).

Checks run: 26 damaged or unusual CCP4 files through `_read_ccp4` and through GridDataFormats; a map of 300 × 300 × 300 values kept
after gemmi's own object was gone; every changed line of the 96 recorded answers, by a script; the names of `kit.cjs`, by the
TypeScript compiler; 703 Tier 1 tests, the ones that only CI runs among them (all of `density/` and
`architecture/`, eight files of `gui/`, `geometry/` and `charge/` that the diff and the fixes reach most, and `test_nan_gates.py`, `test_error_base.py` and
`test_source_conventions.py`); the refusals of item 55 in `test_cli.py` and
`test_project_library.py`; the `records` tests; 127 component tests in four files; and 12 browser tests in three files. Not run: the render kit, the
strict documentation build, the 20 repeats of item 56, and any gate, benchmark, sweep or `--nightly`. Line numbers are the reviewed
head's.

## Findings

Findings 2 to 5 come from the hunt's leads, and finding 1 from CI.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Major | `src/nanopnp/density/grid.py:526` | Axis 1 (VER-70). Confirmed. `min(counts) < 1 … 401 <= group <= 630` is a form that a NaN would pass, so `test_ver70_no_gate_comparison_in_the_package_passes_a_nan` failed. Only CI runs that test. The words are integers, so no file was read wrongly | Fixed in a commit of its own: `not min(counts) >= 1` and `group in range(401, 631)`, which give the same result for every integer. `NAN_EXEMPT` is unchanged |
| 2 | Minor | `src/nanopnp/gui/workbench/suites/molecular/scenes.py:514`, `src/nanopnp/gui/web/analysis/charts.py:500`, `:588`, `src/nanopnp/gui/web/checks.py:424` | Axis 2 (WB-21, RUL-0.1151-14, item 57). Confirmed for these sites of the hunt's first lead. The titration table wrote the round steps of the pH as `0.1000` and `7.000`. The table of a sweep over a value other than the bias wrote the typed values as `0.1000`, beside a legend that says `0.1 M`, and a whole number as `2.000`. The radius that an outline is smoothed by, twice the grid's spacing, was missing from `_GIVEN` | Fixed: these axes are `exact`, `closing_nm` is in `_GIVEN`, and a series can say that its x values are computed, so that a group's pKa keeps its zeros. The titration's answer is recorded again: 141 texts of the pH differ, in their zeros alone |
| 3 | Minor | `src/nanopnp/gui/web/analysis/charts.py:635`, `src/nanopnp/gui/workbench/suites/study/words.py:616`, `src/nanopnp/gui/web/tree.py:190`, `src/nanopnp/gui/web/route.py:653` | Axis 2. The rest of the hunt's first lead: a bias in Analysis, the Runs table, the tree and the route reads `50.00 mV`. Not a fault: each site reads `bias_V` of the run's record, and RUL-0.1151-14 keeps the zeros of "a computed or a recorded value". The user also typed that bias, so the ruling's second sentence could be read the other way, and neither WB-21 nor the changelog said which holds | The code is left, by the ruling's first half and the session's recorded call (item 57's Outcome). WB-21 and the changelog now say it. Left to the author: whether a bias should read `50 mV` there too. Recommendation: keep it, because the bias then stands at the precision of the current beside it |
| 4 | Minor | `src/nanopnp/density/grid.py:546` | Axis 3 (IF-05). Confirmed; the hunt's third lead. A little-endian map with an extended header of length -1, -2 or -3 was read without an error, its values shifted into the header: 9.9 × 10⁻³² in place of 35. GridDataFormats refuses such a file | Fixed: a negative length is refused, saying so. IF-05's NOTE names it, and a case of `test_ver49_a_file_that_is_no_plain_map_is_refused` holds it |
| 5 | Nit | `src/nanopnp/density/grid.py:563` | Axis 2 (IF-05, "Every other file SHALL be refused, saying why"). Confirmed; the hunt's second lead. A big-endian `map.mrc.gz` of mode 1 that is cut short ended in `EOFError`, and one whose header announces 2⁵² values in `MemoryError` | Fixed: both, and a corrupt stream, are refused as an incomplete file. The test of compressed maps now also cuts the compressed file |
| 6 | Nit | `docs/guide/plugins-api.md:250`, `changelog.d/wp0.1151.md` | Axis 1 (`.claude/rules/python.md`, *Restructuring*). Confirmed; the reviewer's own. A plugin's `look.text` and `look.words` now keep trailing zeros, and neither page said so, or named `exact` | Fixed: both do |

Finding 1 is in `fix: state the CCP4 volume check so that no NaN could pass it`, and the others in `fix: close the review gaps in the
reader of maps and the zeros of numbers`. No test was dropped: each new one holds a silent failure of the numerics or of a core
mechanism.

One example of the hunt's first lead is refuted. The rows of a run comparison that come from the case do not pass through
`manifests.py:186`. They go through `words_apart`, which is `exact`: runs at 1 M and 0.15 M read `1 M` and `150 mM`, as before.
Line 186 writes what the manifest and the record hold.

## Checked and found true

- **The reader of maps (item 53).** The values, origin and spacing are those of GridDataFormats bit for bit over the axis orders, both
  byte orders, the five modes and the three lengths of extended header, and one node of each file is asserted by hand. The array keeps
  its data after gemmi's object is gone. A header that announces 2⁹⁰ values is refused before anything is reserved. A file with a cell
  division of 0 or an origin that is not a number is still refused by the range of the spacing.
- **What only CI runs.** CI's Tier 1 run of the head had one failure, finding 1. No Tier 2 test reads a CCP4 map through `nanopnp`, and
  none asserts a shown number. A search of the browser files found no assertion of such a number
  outside the files that item 57 ran.
- **`nanopnp model updates` (item 55).** A refused library is named whether or not a model was taken from it, its models are not named
  again, and a model refused itself, or whose source is, is named under `<kind>/<name>`. The text and `--json` agree with §5.3.5.
- **The worker's early end (item 56).** The poll ends on its condition or its deadline, one worker alone is ended, and both assertions
  stay.
- **The numbers (item 57).** Each call of `Look.text` and `Look.words` without `exact` was read. Besides finding 2's sites, each hands
  on a computed or a recorded value. The recorded answers differ in the zeros of numbers and in the glossary's entry alone. No form
  or page still names the id `switch`.
- **The render kit (item 54).** `kit.cjs` uses no name that it does not define and holds none that it does not use, and no other file
  names the removed phases or options.
- **The map (item 59).** `probe().box` gives the drag's box and is null before and after it. A refused read of the marks is passed over
  only where a newer one was asked.
- **The records.** IF-05's NOTE, §2.6, §5.2, §5.3.1, §5.3.2, §5.3.5, VER-29, VER-49, the lines of the rulings and what holds them, and
  REV-0.1151-1, -3, -5, -6 and -7 agree with the code.
