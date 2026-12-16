# WP8.13 hand-off, plan review

- **Step:** Plan, finished at `np-plan/review.md`'s step 5, then a CI follow-up: PR #884's `documentation (strict
  build)` job failed at `duplicates.py` because the list file `wp8.13-what-todays-workbench-does.md` counted as a
  second plan of WP8.13 (`PLAN = ^wp(\d+(?:\.\d+)?)-`). The review's nine findings stay fixed in the plan, its
  report is written, and the PR's *Fresh-context review* box is left for the main session to tick.
- **Done:** `10b563d` docs: WP8.13 implementation plan, review fixes; the follow-up's commit, `docs: WP8.13 list
  file renamed`, renames the list to `docs/plans/phase-8/what-todays-workbench-does.md` and repoints its links in the
  plan, the ruling record (`specification/history/wp8.13-todays-workbench-leaves.md`), the position page and
  `docs/code_reviews/wp8.13.md`, with this note. PR #884's body now names the new path.
- **Measured:** `uv run .claude/scripts/duplicates.py` exits 0 and `uv run just docs` exits 0 on the renamed tree.
  The plan's word counts are unchanged in substance (a link target lost its `wp8.13-` prefix).
- **Decided:** The list file is named without a `wp<n>-` prefix so the check does not count it as a plan; no
  decision changes.
- **Open:** None.
- **Next:** The main session lands this commit, ticks PR #884's *Fresh-context review* box stating the head and that
  the review's nine findings are fixed (`docs/code_reviews/wp8.13.md`), reads CI, and puts the plan to the author
  for merging; `/np-implement wp 8.13` follows the merge.
