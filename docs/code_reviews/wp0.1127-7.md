# Code review wp0.1127-7: The author's marks, the study limits and the README's figure, part 5 of 5

2026-12-28 · PR #1138, base `041eed4`, head `75dcd85` · scope: `git diff 041eed4...75dcd85`, what part 5 gained after
its [first review](wp0.1127-6.md): the marks on the design digest, the screen review's fixes and item 25 of the plan
[`docs/plans/standalone/wp0.1127-interactive-explainers.md`](../plans/standalone/wp0.1127-interactive-explainers.md),
against VER-132 (j), (o), (q), (r) and (s), VER-46, §8.1 and the rulings RUL-0.1127-15, -23, -24 and -25 · reviewer:
`np-reviewer`, with the `/code-review` hunt's seven leads and one failure of the early CI run · status: completed.

Checks run: the diff read against the plan, the clauses and the rule files. The CI failure was reproduced here with
DejaVu Sans as the only font. The reasons that the page gives for an idle part were checked over every solved state and
combination of `equations.json`. The README's drawings were drawn again from the released maps. The site was built, and
both pages and the front page were opened in Chromium at 1440 and 390 px. Tests run, all passing with the fixes:
`web/tests/explainers/` with Inter and with DejaVu Sans, `tests/tier1/validation/test_explainer_figure.py` and
`test_explainers.py`, `tests/tier1/plot/test_style.py`; `figures.py --check` for all 42 drawings, and for the README's
also without the maps; the strict site build; the types and the lint of the viewer. No gate by hand, no benchmark, no
sweep, no `--nightly`, no workflow. No file of `docs/explainers/` changed.

## Findings

Line numbers are the reviewed head's. Findings 1 to 7 are the hunt's leads in its order; 8 to 11 are the CI failure and
the reviewer's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `docs/scripts/_figures/sweep.py:316`; physics axis (VER-132 (s)) | Confirmed: without the maps, a changed colour gave new bars beside old pictures, and `--check` passed | Fixed: each drawing holds a digest of its colours, ranges, resolution and arrow spacing (`data-look`), and one drawn with others is not reused. Test extended, clause (s) and `figures.md` amended. A change to the drawing code itself is not noticed without the maps, and `figures.md` says so |
| 2 | Important | `docs/javascripts/explainers/study.mjs:352`; physics axis (VER-132 (j)) | Confirmed in 640 pairs of a combination and a factor, all with migration and the steric flux off | Fixed: a factor is idle because of parts that are off only where every part that holds it is off. The page now says "in this state, in which no ion moves". New test |
| 3 | Minor | `docs/javascripts/explainers/curve.mjs:121`; physics axis | Confirmed. No present page is hit | Fixed: a state that nothing drives lies on zero. New test |
| 4 | Minor | `docs/javascripts/explainers/words.mjs:78`; standards axis (VER-132 (o)) | Confirmed | Fixed, and checked by hand: 100.000000 reads 100, 100.500000 reads 100.5, and 1000 keeps its zeros |
| 5 | Minor | `docs/javascripts/explainers/table.mjs:37` | Refuted. The table has a row for a term only where the present state or the full model has its current. Where the full model has none, the present state has one, so the term's switch is on and the cell reads "no effect" | None |
| 6 | Minor | `docs/explore/equations.md:29`; standards axis (VER-46) | Confirmed | Fixed: the caption names the paired wall factors and the classical model |
| 7 | Minor | `changelog.d/wp0.1127.md:21`; standards axis | Confirmed | Fixed: the entry names the README alone |
| 8 | Important | `docs/javascripts/explainers/curve.mjs:81`; specification axis (VER-132 (r)) | The label "0.15 M" of the chosen curve, in bold DejaVu Sans, is 49.5 px wide in a margin of 48 px. In the site's own font "0.05 M" ran over by 1.4 px too, on a page 1440 px wide | Fixed: the curve measures its labels in the font that the page has, and again once a font has loaded. The test is as strict as before, and now also draws the labels with wider letters |
| 9 | Minor | `tests/tier1/validation/test_explainer_figure.py:99`, `:117`, `tests/tier1/plot/test_style.py:81`; standards axis (§8.2.13 N1) | Three tests lie outside the test scope: whole pixels, a text at the drawing's edge, and a refusal in a drawing helper | Dropped, in a commit of their own |
| 10 | Minor | `docs/scripts/_figures/physics.py:29`, `docs/scripts/_figures/explainers.py:55`; standards axis (`python.md`) | A docstring cites two clauses, and a comment gives its history | Fixed |
| 11 | Minor | `docs/javascripts/explainers/axes.mjs:10`; standards axis | A comment says that no letter is wider than a figure, and an M is | Fixed: the widths are those of a number's glyphs, and only numbers are measured by them |

## Left to the author

Nothing.

## What looks different

The curve of *Voltage and salt* is 2 px narrower on a wide page, because its right margin is 62 px in place of 60. On a
phone it is as before. The README's drawings were written again, and differ from the reviewed ones by the new attribute
alone. The caption of the static figure on *The equations at work* and one sentence for an idle factor have other words.

## Checked and found true

- **The README's figure.** Drawn again from the maps that the index names for each state, all eight drawings came out the
  same but for the new attribute. Each frame's voltage, current and marker are its state's, and the currents are those of
  the page's table.
- **The sign of a current** and the sides of the pore, on the pages, in the captions and in `pore-in-membrane` (PHY-09,
  NUM-24).
- **The physics of the pages.** The curve is least symmetric at 0.05 M, and the share of Na⁺ falls as the salt rises.
  The layer at the wall gets thinner, and at 0 mV the concentrations in the pore differ from the reservoirs'.
- **The switches that the README names** are the program's.
- **The limits of a study** (RUL-0.1127-23, RUL-0.1127-24) are in the clause, the guide and the code alike.
- **The membrane's outline** follows the region that the solver meshes, and the test's oracle is that region's area.
