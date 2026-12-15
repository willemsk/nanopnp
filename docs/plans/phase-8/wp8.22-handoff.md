# WP8.22 hand-off

**Step:** plan, reviewed and fixed (`np-plan/review.md`, steps 3 to 5). The plan waits for the author's merge of PR
#867; its *Fresh-context review* box is the main session's to tick once these fixes land. Written by Opus 5.5 at
high, the review fixer, resumed with the author's answers.

**Done:**

- `613215c` docs: WP8.22 hand-off, review fixes asked
- `docs: WP8.22 implementation plan, review fixes` (this commit): RUL-8.22-4 and RUL-8.22-5 recorded and cited (D2,
  WB-107, VER-111, the Phase 8 entry, criterion 17, the phase record's heading); the report's finding 7 closed; the
  position page's next step.

**Measured:**

- 3,845 words: the plan (cap 3,850); 1,646 outside *Grounding* and *Implementation details* (cap 1,650); 922 its
  details (cap 1,100); 275 its In brief (cap 275).
- 491 words: the stream's position page (cap 500).
- 3 passed: `uv run pytest -m records`; exit 0: `decisions.py --check`, `duplicates.py` and `uv run just docs`.

**Decided:**

- The author's answers, each the recommendation: the copied input file stays (RUL-8.22-4); a setting is no edit
  (RUL-8.22-5).
- Ten decision rows stay: three are the first round's rulings, four state what RUL-P8.4-3 settles for distinct
  surfaces, and *Lanes* is required (RUL-p722-1); merging would hide choices the implementer must not re-decide.

**Open:** none.

**Next:** The main session lands this commit, ticks PR #867's *Fresh-context review* box, and puts the plan to the
author for merging; once merged, `/np-implement wp 8.22` starts at item 1 of
`docs/plans/phase-8/wp8.22-undo-and-redo.md`.
