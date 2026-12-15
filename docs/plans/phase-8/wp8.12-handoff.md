# WP8.12 hand-off, plan review

- **Step:** Plan, its review finished. All 19 findings of the main session's review at `c3864ab` are settled. 18 are
  fixed, and the author ruled finding 6 (RUL-8.12-3). The plan waits on the author's merge. Opus 5.5 at high, the
  author's choice.
- **Done:**
  - `7babc5d` docs: WP8.12 implementation plan, review fixes.
  - `db847f4` docs: WP8.12 hand-off, plan review.
  - `6842f86` docs: WP8.12 implementation plan, review fixes, which records RUL-8.12-3 and amends WB-107.
  - This note.
  - The body of PR #873 is updated from `$(git rev-parse --git-common-dir)/np-pr-873.md`. Its *Fresh-context review*
    box is left for the main session to tick.
- **Measured:** The plan holds 3,778 words in all, 1,642 of them outside *Grounding* and *Implementation details*
  (1,650 allowed). The details hold 1,099 (1,100 allowed) and the In brief 268 (275 allowed). `uv run pytest -m
  records`, `uv run .claude/scripts/decisions.py --check` and `uv run just docs` pass on the tree.
- **Decided:**
  - The author's answer: "Steps of the history (Recommended)" (RUL-8.12-3).
  - Finding 7: plugins' bottom-panel tabs stay with WP8.23, as the phase plan enters them. The three tables are
    tabs that the host lists while Analysis is shown.
  - Finding 12: the plan keeps fourteen decisions. D2, D3 and D14 are a ruling or a required row. Each of the
    other eleven fixes a different surface that the builder must not decide again.
- **Open:** None.
- **Next:** The main session lands, ticks the *Fresh-context review* box of PR #873 at the landed head, and puts the
  plan's merge to the author. After the merge, `/np-implement wp 8.12` starts at item 1 of
  `docs/plans/phase-8/wp8.12-the-tree-of-results.md`.
