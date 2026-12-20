# WP8.14 hand-off, plan reviewed and fixed

- **Step:** Plan, review finished: the five findings of the main session's review at `7c0b5d9` are fixed, and the
  question the first fix raised is ruled (RUL-8.14-6). The plan waits for the main session to tick PR #920's
  *Fresh-context review* box once this lands, then for the author's merge.
- **Done:** `216d053 docs: WP8.14 implementation plan, review fixes`; `docs: WP8.14 implementation plan, review fixes 2`
  (this commit): RUL-8.14-6 and its hold, D11, its Grounding, item 19, (o)'s two rows, VER-116 (o) and its pointers,
  FR-32's row, the report, `current.md` and this note. PR #920's body is updated.
- **Measured:** the plan is 6,431 words, 1,485 of them `### Grounding` and 1,382 `### Implementation details`; its
  In brief 285. `decisions.py --check`, `duplicates.py` and the `records` tests passed.
- **Decided:** the author's answer, "On the continuum model (Recommended)", recorded as RUL-8.14-6. §5.3.1's owners
  sentence changes with item 19, as §5.3.5's NOTE changes with items 4 to 6; a study that sets the width keeps it as
  an override (§5.3.1's overrides).
- **Open:** none.
- **Next:** the main session lands this commit, ticks PR #920's *Fresh-context review* box (head and the report
  `docs/code_reviews/wp8.14.md`), and gives the author the manager's summary below. After the merge:
  `/np-implement wp 8.14`, whose first action is item 1, `read_pore` and `placement` in
  `src/nanopnp/structure/orient.py`, checked by `uv run pytest tests/tier1/structure/test_structure_axis.py`.
