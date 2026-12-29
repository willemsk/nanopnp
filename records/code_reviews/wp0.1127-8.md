# Code review wp0.1127-8: The author's marks on round 3, part 5 of 5

2026-12-28 · PR #1138, base `46e5195`, head `b33b6c3` · scope: `git diff 46e5195...b33b6c3`, what part 5 gained after its
[second review](wp0.1127-7.md): the marks on round 3 of the design digest
([review record](../design/reviews/2026-12-28-explainers.md)), under the plan
[`docs/plans/standalone/wp0.1127-interactive-explainers.md`](../plans/standalone/wp0.1127-interactive-explainers.md),
against VER-132 (r) and (s), VER-46 and the rulings RUL-0.1127-15, -25 and -26 · reviewer: `np-reviewer`, without a hunt ·
status: completed.

Checks run: the diff read against the plan, the clauses and the rule files. The 42 drawings were made again with the
released maps. The README's figure was stopped in Chromium at eight times of its loop, wide and light and narrow and dark,
of which three each were looked at. Seven faults were put into the wide figure to see whether its test notices them. The
axis ranges of `axes.mjs` and `sweep.py` were compared over 4000 random ranges. The site was built, and both pages were
opened at 1440 and 390 px. The static figures were drawn with every current at zero, and with no result. Tests run, all
passing with the fixes: `web/tests/explainers/`, `tests/tier1/validation/test_explainer_figure.py` and
`test_explainers.py`; `figures.py --check`; the strict site build, before the last edits to a docstring;
`uv run just web`. No gate by hand, no benchmark, no sweep, no `--nightly`, no workflow. No file of `docs/explainers/`
changed.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `docs/scripts/_figures/explainers.py:81`; specification axis (VER-132 (q)) | Confirmed: where every current of a study, or of one panel, is zero, as where nothing drives an ion, `_opened` found one round value alone and stopped the build with an `IndexError`. Before this change it drew | Fixed: the axis then goes from 0 to 1, as in the viewer. Checked by hand on both studies |
| 2 | Important | `tests/tier1/validation/test_explainer_figure.py:120`; specification axis (VER-132 (s)) | The test did not hold the figure to its clause: a rest was a moment as good as a time, the rule for reduced motion was not read, a keyframe of another opacity was passed over, and no blend was asked for between each two neighbours | Fixed: the test asks for all four. It now fails on a rest of no length, on a missing rule for reduced motion, on a loop that does not turn back, on maps that skip a state, on numbers of a neighbour and on a missing last keyframe. It does not fail on a move of 1 ms, because the clause names no duration |
| 3 | Important | `web/tests/explainers/drawings.test.ts:642`; standards axis (`tests.md`, *Regression discipline*) | The five values of the current's axis had become "500 apart", which fewer ticks would pass too. Of what clause (r) gained, no test read the ticks at the ends, the present state's values or the distance axis | Fixed: the five values are back. The ends of the current's axis, the heights and the distances, the slider's end values, and the present voltage and current at the axes are asserted |
| 4 | Minor | `docs/javascripts/explainers/profile.mjs:29`; physics axis | A profile whose terms are all zero had an axis labelled about 5·10⁻³¹² pA. No present state is hit | Fixed: the axis goes from −1 to 1 pA |
| 5 | Minor | `docs/javascripts/explainers/maps.mjs:558`, `axes.mjs:82`, `docs/scripts/_figures/sweep.py:678`, `explainers.py:65`; standards axis | What a round value is stood twice in each language, with two tolerances, and `regular` repeated `multiples` | Fixed: once in each language. No drawing changed |
| 6 | Minor | `specification/history/wp0.1127-interactive-explainers.md:65`; standards axis | RUL-0.1127-25 still says "Each frame is one solved state" with no mark that RUL-0.1127-26 replaces it | Fixed: *Narrowed by RUL-0.1127-26* |
| 7 | Minor | `README.md:54`, `docs/model/index.md:29`; standards axis | Lines far over the width of their paragraphs | Fixed: wrapped again |
| 8 | Doubt, refuted | `docs/javascripts/explainers/maps.mjs:467` | The builder's observation: at 390 px a hidden potential bar holds ±504.2 as ticks | None. The bar was drawn before the page changed to one map at a time. On the tab's press it is drawn again at its 276 px, with −400 to 400, and no reader sees the first ticks. The same holds for the velocity |
| 9 | Minor | `docs/scripts/_figures/explainers.py:129`, `:225`; specification axis (VER-132 (q)) | Confirmed: `min(0.0, *known)` failed with a `TypeError` where a study, or one panel, has no solved state, so the documentation build stopped. Older than this diff | Fixed on the calling session's word, because the code is this package's own. Each state of such a panel reads *no result*, and curves without any point say so too, on an axis from 0 to 1 pA. Both kinds of figure were drawn so and looked at, wide and narrow. The test of the panels now has a panel without a result |

## Left to the author

- **The axis is written in two languages.** `opened`, `capped` and the round values stand in `axes.mjs` and `maps.mjs`
  and in `sweep.py`, and `explainers.py` has a third `_opened` that picks its step by Matplotlib. The first two agree in
  all 4000 ranges tried. A shared source is not worth its cost here, because the viewer runs in a browser without Python.
  Recommended: none now, and one `_opened` for the Python side in the chore on the axis rules.

## What looks different

Nothing. The committed drawings are unchanged, and so are both pages. Only a study or a profile whose currents are all
zero, or a study or a panel without a result, looks different, and no page has one.

## Checked and found true

- **The figure's timing.** 13 states rest 1 s, the first and the last 2 s across the turn, and 12 moves take 0.6 s each
  way: 40.4 s. The animation alternates between two rests, so its ends join. Easing holds within each move.
- **A rest shows one state.** Its maps are opaque, its numbers stand alone and its marker is on its point. Half-way
  through a move no number is visible, and labels that the next value would touch have gone too.
- **The committed drawings** are what the generator makes, all 42.
- **Other studies.** One value on the swept axis, no result and zero currents give the live curve a finite axis. This was
  read from the code, and `opened` was run on its own for zero currents. No such page was drawn.
- **The pages without the software's name** still say that the model report governs, and cite it: `CONTRIBUTING.md` by a
  link to its entry, the others by reference. `docs/guide/stabilisation.md` names the software where the sentence is about
  what it did.
