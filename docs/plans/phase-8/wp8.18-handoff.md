# WP8.18 hand-off, plan review

- **Step:** Plan, its review's fixes applied and committed. The plan waits for the main session's land and its tick
  of the pull request's *Fresh-context review* box, and then for the author's merge.
- **Done:** `d630bab06` `docs: WP8.18 implementation plan, review fixes`, which applies the seventeen findings of the
  review run on `45fbf85be`, writes [the report](../../code_reviews/wp8.18.md), amends VER-127 and VER-129, and
  moves `current.md`. Before it, on this branch: `docs: WP8.18 plan draft` and `docs: WP8.18 implementation plan`.
- **Measured:** Seventeen findings, eleven important and six small: all confirmed against the code and fixed, none
  left open, none recorded as a review item. The plan is 7,733 words: 3,487 outside the grounding and the details,
  2,303 of grounding and 1,943 of details, against targets of 3,500 in all, 1,500 and 1,000; before the review,
  5,570. The In brief is 274 words. `current.md` is 498 words against 500. One survey, whose cited lines were read.
  The strict documentation build passed on the fixes' tree. The branch is 0 commits behind `origin/main`.
- **Decided:** No finding changed RUL-8.18-1 or RUL-8.18-2, so nothing went to the author. Two fixes are new
  choices of the first cut, which the design round judges: a chip whose term another control keeps out leads to
  that control and writes nothing (the round's card `composer-flow-off` shows it), and without Body force the
  momentum's right side is written zero, a force still in force taking a block of its own. Finding 8 took neither
  proposal as written: item 1 builds the registry of terms with no door, and item 2 gives it its door with the key.
  The survey added what no finding named: `test_keying.py:OFF_DEFAULT`, and the recorded answers that Study's
  *More values* and a manifest's rows change, which items 2 and 6 now record. The pull request's body lists each
  finding's outcome; its *Fresh-context review* box is unticked for the main session.
- **Open:** None for this plan. `current.md` again carries the author's unanswered question of REV-p973-1, the
  colour of a positive value in a saved figure.
- **Next:** The main session lands (`uv run just land <log>`), ticks the *Fresh-context review* box of pull request
  1095 with the landed head, and makes it ready (`.claude/workflow/pr.md`, *Making it ready*). Once the author has
  merged the plan, `/np-implement 8.18` starts at item 1 of
  `docs/plans/phase-8/wp8.18-the-composers-tool.md`.
