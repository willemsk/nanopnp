# WP8.22 hand-off

**Step:** plan, finished. The plan is committed with its rulings and amendments; its fresh-context review and its
pull request are the main session's. Written by Fable 5.2 at high, the draft's helper resumed.

**Done:**

- `a5ad8e9` docs: WP8.22 plan draft
- `e6848a3` docs: WP8.22 hand-off, plan draft
- `ea37e03` docs: WP8.22 implementation plan

**Measured:**

- 3,477 words: the plan (cap 3,850); 1,551 outside *Grounding* and *Implementation details* (cap 1,650); 819 its
  *Implementation details* (cap 1,100); 272 its In brief (cap 275).
- 496 words: the stream's position page (cap 500).
- 570 and 495 minutes: the build's estimate serial and in lanes, so the build is serial (D10).
- 3 passed: `uv run pytest -m records`; exit 0: `uv run just docs`, `decisions.py --check` and `duplicates.py`.

**Decided:**

- The author's three answers, each the recommendation, are RUL-8.22-1 to RUL-8.22-3 in
  `specification/history/wp8.22-undo-and-redo.md`.
- The self-check changed three things: item 2's test file is `tests/tier1/test_meso.py`, item 6 names the five
  suites' states files and no Physics test, and the last out-of-scope line names its owner.
- The pull request's title and body wait in `$(git rev-parse --git-common-dir)/np-pr-title` and `np-pr.md`; its
  *Fresh-context review* box is unticked for the main session.

**Open:** none.

**Next:** The main session lands `ea37e03` and this note, opens the pull request from the two files above, and runs
the review of the plan's landed head (`.claude/skills/np-plan/review.md`, the paragraph on `/np-carry`). Where it
reports findings, a fresh planner starts at step 3 of *The review* with them, on
`docs/plans/phase-8/wp8.22-undo-and-redo.md`.
