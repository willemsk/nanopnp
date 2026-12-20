# WP8.14 hand-off, plan finished

- **Step:** Plan, finished: the plan is written and self-checked, and waits for the main session's review in a
  context that did not write it (RUL-p855-1), then the author's merge. Fable 5.2 at high wrote the draft and the
  finish; lanes serial, by the author.
- **Done:** `e9fc1ca docs: WP8.14 plan draft`; `docs: WP8.14 implementation plan` (this commit): the plan, the
  ruling record and its holds, VER-116 with its Appendix A rows, WB-125 and WB-126, the Phase 8 plan's entries and
  its record, REV-242's placement, RUL-8.20-2's pointer, `current.md` and this note.
- **Measured:** the plan is 5,935 words, 1,347 of them `### Grounding` and 1,282 `### Implementation details`; its
  In brief 274 words. `current.md` is 498 words. `decisions.py --check`, `duplicates.py`, the six `records` tests and
  `uv run just docs` each passed on the tree before the commit.
- **Decided:** the author's answers, recorded as RUL-8.14-3 (one package), RUL-8.14-4 (one layer list a model, saved
  in the project, against the recommendation) and RUL-8.14-5 (a first structure's point group from the count of its
  file's chains); the two additions relayed earlier as RUL-8.14-1 and RUL-8.14-2. After the ruling on the layers, the
  list goes in a new top-level key of the project file, `layers`, beside `built_with`, since the history counts a
  change under `workspace` as no edit. The faults' item was moved before Ensemble's, as Protonation's link needs the
  `shown` write: the record's item numbers follow the plan's.
- **Open:** none for the author before the review. The plan is over its word caps, as ruled (RUL-8.14-3); the
  implementation details exceed their own cap by 182 words for the same reason.
- **Next:** the main session lands this commit, opens the plan's pull request from `np-pr-title` and `np-pr.md` in
  the git common directory, and runs the plan's review, `code-review` at medium on the plan's head
  (`.claude/skills/np-plan/review.md`, the paragraph on `/np-carry`). With findings, it starts a fresh planning
  helper as the review's fixer, whose prompt carries them; without, it ticks the pull request's *Fresh-context
  review* box and gives the author the manager's summary. After the author's merge: `/np-implement wp 8.14`, whose
  first action is item 1, `read_pore` and `placement` in `src/nanopnp/structure/orient.py`, checked by
  `uv run pytest tests/tier1/structure/test_structure_axis.py`.
