# WP8.15 hand-off, plan

- **Step:** Plan, its review's fixes applied. [The plan](wp8.15-the-performance-package.md) waits for this commit's
  land, the main session's tick of the pull request's *Fresh-context review* box, and the author's merge.
- **Done:** `docs: WP8.15 implementation plan, review fixes`, this commit: the plan, VER-124 (d) to (i), the position
  page and [the report](../../code_reviews/wp8.15.md). Before it, `docs: WP8.15 plan draft` (95fafc3) and `docs:
  WP8.15 implementation plan` (a95e7e7).
- **Measured:** The review on `0a6d391` gave 17 findings: 17 confirmed against the code, 17 fixed in the plan, none
  dropped and none left open. The plan is 8,354 words: 275 in the In brief, 2,723 in `### Grounding`, 1,937 in
  `### Implementation details` and 3,694 elsewhere, against targets of 3,500, 1,000 and 1,500; before the review
  6,424. The serial estimate is about 825 min, 145 of them the fixes, and the one split saves at most 130 min. The
  position page is 497 words of 500. `uv run pytest -m records`: 14 passed.
- **Decided:** No ruling changed and no question was put. Technical choices that the fixes made, all in the plan: a
  view is woken in `ViewWidget.resize()` and the budget's pass runs in `layoutChanged`; a resting drawing keeps the
  newest scene, look and camera and touches no graphics object; a kept layer's signature holds its height;
  `StoreFolders.take()` reads the listing whenever the mark is named or settled; `big` is served where it was built
  (`SERVED_IN_PLACE`), its sample on `study-50`; `--measures <name>` belongs to `render_workbench.py` and reads
  `named_measures`; `fixture_folder` reads `NANOPNP_GUI_CACHE`; the card's pack carries the boards' two pictures,
  and its environment the `gui` and `structure` extras and the Python `playwright`. Fixed on Fable 5.2 at high, the
  author's choice, by a fresh helper.
- **Open:** None handed back. The author has not yet confirmed the reading of "A, with a toggle for B in options."
  (RUL-8.15-3): the plan's In brief, the pull request and the summary each put it, and the merge confirms it. Not
  checked by this helper: the trial's fixture, how many WebGL contexts the test browser allows (item 10 measures
  it), whether the stored Colab login is still valid, and whether a bottom tab's embedded view is disposed when its
  tab is hidden (such a view is outside the graphics budget either way).
- **Next:** The main session lands this commit, ticks the *Fresh-context review* box of pull request #1047 with the
  landed head, and makes the pull request ready (`.claude/workflow/pr.md`, *Making it ready*). After the author
  merges the plan, `/np-implement wp 8.15` starts at item 1, whose first hand-back is a `RUN` for the project `big`.
