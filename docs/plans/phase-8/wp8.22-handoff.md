# WP8.22 hand-off

**Step:** plan, the review's fixes (`np-plan/review.md`, step 3), waiting on the author's answers to two questions.
Written by Opus 5.5 at high, the review fixer, from the main session's findings on `cf8b417`.

**Done:**

- `docs: WP8.22 hand-off, review fixes asked` (this commit): the report `docs/code_reviews/wp8.22.md`; findings 1 to 6
  and 8 to 14 fixed in the plan, VER-111 ((a), (e), (g)) and Appendix A's FR-32 row and coverage note.

**Measured:**

- 3,848 words: the plan (cap 3,850); 1,639 outside *Grounding* and *Implementation details* (cap 1,650); 922 its
  details (cap 1,100); 273 its In brief (cap 275). Counted by section with `wc`-style splitting.

**Decided:**

- Finding 7 is the author's: an input file kept through its undo, and a project setting that is no edit, narrow
  RUL-P8.4-3's "every served write". `export` is no narrowing (it writes outside the project, so its recording keeps
  nothing); D8 says so.
- Finding 9: ten decision rows stay. Three are the round's rulings, four state what RUL-P8.4-3 settles for distinct
  surfaces, and *Lanes* is required (RUL-p722-1); merging would hide choices the implementer must not re-decide. Say
  so in the summary.

**Open:**

- "Should undoing an edit that copied a structure file into the project also remove that file?"
- "Should undo take back a project's own settings?"

**Next:** With the answers, append RUL-8.22-4 (inputs) and RUL-8.22-5 (settings) to
`specification/history/wp8.22-undo-and-redo.md` and its `.holds.yaml` (`rulings.md`), and remove those two items
from the record's paragraph "Decided by the plan and told to the author". Then, in
`docs/plans/phase-8/wp8.22-undo-and-redo.md`: end D2's *Why/source* with "ruled by the author (RUL-8.22-4,
RUL-8.22-5)" and, where an answer is not the recommendation, change D2, its grounding, item 1's tracked files, the
In brief's "stays there after its undo" and VER-111 (a) and (c) in `specification/07-verification/02-tier-1.md`;
add the rulings to the Execution brief's amended list and the In brief's *Your call* ("the five open choices are
ruled"). Retitle `docs/plans/phase-8/phase-8-record.md`'s heading "Amended 15 December 2026 (RUL-8.22-1 to
RUL-8.22-3)" to "(RUL-8.22-1 to RUL-8.22-4)", and if inputs are removed, rewrite criterion 17 in
`phase-8-the-workbench-rebuilt.md`. Update finding 7's row in `docs/code_reviews/wp8.22.md` and its status, re-count
the caps, set `docs/plans/phase-8/current.md`'s next step (`review.md`, step 4), run `uv run .claude/scripts/decisions.py --check` and `uv run pytest -m records`, commit
`docs: WP8.22 implementation plan, review fixes` (identifiers in the body), update PR #867's body by
`gh api -X PATCH` (`helper.md`), leaving *Fresh-context review* unticked, and hand back `DONE` with the summary.
