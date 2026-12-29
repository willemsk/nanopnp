# Code review wp0.1127-6: The two pages and the pinned data, part 5 of 5

2026-12-28 · PR #1138, base `9c8b1054`, head `3e112610` · scope: `git diff 9c8b1054...3e112610`, items 20 to 24 of the
plan [`docs/plans/standalone/wp0.1127-interactive-explainers.md`](../plans/standalone/wp0.1127-interactive-explainers.md),
against VER-132 (above all (i), (j) and (q)), VER-45, VER-46, §8.1, §8.4.1, FR-24, FR-25, QR-12, QR-13, QR-15 and the
rulings RUL-0.1127-1, -2, -3, -7, -9, -11, -12, -14, -18 and -22 · reviewer: `np-reviewer`, with the `/code-review` hunt's
sixteen leads · status: completed. Part 4's review is [`wp0.1127-5.md`](wp0.1127-5.md).

Checks run: the diff read against the plan, the clauses and `.claude/rules/user-docs.md`. The numbers of the plan's
*Measured in the computation*, the pull request's text and the pages were computed again from the two indexes. `take` was
run again on run 52245171592 and gave both indexes byte for byte. The site was built with the fixes and the run's maps, and
both pages and the front page were opened in Chromium at 1440 and 390 px. Each link of the prose to a state was followed
from the keyboard. Tests run, all passing with the fixes: `tests/tier1/validation/test_explainers.py` with its `ci` test,
`tests/tier1/validation/test_bibliography.py`, `web/tests/explainers/host.test.ts`; `uv run just docs-build`; the types and
the lint of the viewer. No gate by hand, no benchmark, no sweep, no `--nightly`, no workflow started. No file of
`docs/explainers/` changed.

## Findings

Line numbers are the reviewed head's. Findings 1 to 16 are the hunt's leads in its order; 17 to 19 are the reviewer's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `docs/scripts/_figures/explainers.py:98`; physics axis (VER-132) | Confirmed. No present study is hit | Fixed: the figure takes its positions from the index's values, and 0 is a tick only where the axis passes it. An axis of words or of `assignments:` is refused by every command of `explainers.py`, before a solve (`drawable`) |
| 2 | Important | `docs/scripts/explainer_pages.py:57`; physics axis (VER-132) | Confirmed | Fixed by a refusal: a voltage that is no whole number of millivolts is refused with its path. New test |
| 3 | Important | `docs/scripts/explainer_pages.py:111`, `:88`; standards axis | Confirmed | Fixed: the heading is the path's last key without its unit, and only the first letter is raised, as in `study.mjs` |
| 4 | Minor, older code | `docs/scripts/explainers.py:251`; specification axis (RUL-0.1127-14) | Confirmed. The loop is part 3's; that the pages are left behind too is this part's | Fixed: every study is joined before one index is written. Checked by the second `take`; no test |
| 5 | Minor | `docs/scripts/explainer_pages.py:58`; standards axis | Confirmed | Fixed: one rule for a unit in both places, a last part that begins with a capital. `wall_h_nm` then reads "0.025" under the heading "Wall h nm" in both |
| 6 | Minor | `docs/scripts/explainer_pages.py:217`; specification axis (VER-132) | Confirmed | Fixed: `check` reads `data-state` as it reads the links. Test extended |
| 7 | Minor | `docs/scripts/explainer_pages.py:230`; specification axis | Confirmed | Closed by the refusal of finding 1: an axis holds numbers alone |
| 8 | Minor | `docs/scripts/explainers.py:319`; standards axis | Confirmed | Fixed: a missing page and lost marks each have their own message. The new test covers the first |
| 9 | Minor | `tests/tier1/validation/test_explainers.py:479`; specification axis (VER-132 (q)) | Confirmed | Fixed: the comments' letters are right, and a new test alters a table, then a label, then removes the page, and `check` refuses each |
| 10 | Minor | `docs/javascripts/explainers/study.mjs:134`; standards axis (VER-132 (j)) | Confirmed in the browser | Fixed: the focus goes to the figure with the view, and the next Tab stays in it. Test extended |
| 11 | Minor | `docs/project/contributing.md:84`; standards axis | Confirmed | Fixed: the caption and `data-state` are in the list, and the limits of a study are stated |
| 12 | Minor | `docs/plans/standalone/wp0.1127-handoff.md:21`; standards axis | True of the reviewed head | No edit needed: the hand-off written since has no such paragraph, and neither has the pull request's text |
| 13 | Minor | `.claude/scripts/user_docs_lint.py:35`; standards axis | Confirmed | Fixed |
| 14 | Minor | `docs/scripts/_figures/explainers.py:38`, `docs/scripts/explainer_pages.py:130`, `:152`; standards axis (`python.md`) | Confirmed | Fixed: the five docstrings are gone, and two are comments |
| 15 | Minor | `.claude/scripts/links.py:163`; standards axis (VER-45) | Confirmed | Fixed: a link that begins with `?` passes only on a page of `docs/explore/` with a study file |
| 16 | Minor | `docs/scripts/_figures/explainers.py:79`; standards axis | Confirmed. Drawn with three and with four panels, the numbers of neighbours run into each other | Fixed by a refusal: a study with switches has two points of its axes at most, as the present one has |
| 17 | Minor | `docs/explore/equations.md:55`, `docs/explore/voltage-and-salt.md:46`; standards axis (VER-46) | Confirmed. "Every number of this figure is in its data file" is not true of the maps' readings, which come from the release's files | Fixed |
| 18 | Minor | `docs/explore/index.md:13`, `docs/explore/voltage-and-salt.md:55`; standards axis (RUL-0.1127-9) | Confirmed. "a button on each part" and "switch each part of the model off" are not true: diffusion, inertia, the body force and the density are fixed | Fixed |
| 19 | Minor | `specification/07-verification/02-tier-1.md`, VER-132 (q); specification axis | Findings 2 and 6 change what is refused | Written into (q), and into the plan's *As built (item 22)* |

## Left to the author

Nothing.

## Checked and found true

- **The numbers.** The states, the refusals with their gates and places, each click's change on both meshes, the 1,536
  combinations with 32 lacking a result, the zeros at 0 mV and the agreement of the two pages are the indexes'.
- **The label.** The mesh check moves a checked current by at most 0.054% and 0.033%, over 24 and 2 states with a current.
- **The prose holds no computed number,** and every equation stands inside the figure with its clause's link (§8.1).
- **The sign of a current** and the sides of the pore, on all three pages (NUM-24).
- **The knowledge notes.** The departures of 0.013 to 0.086 pA agree with the index. Their largest share of a term is
  4.6 × 10⁻⁵ there, and 4.7 × 10⁻⁵ in the note, which gives the measurement made before the run.
- **`Classical`** is said not to be PNP-NS whole, which part 4's review had left open.
- **The tests' scope.** No test of this part lies outside it, so none was dropped.
