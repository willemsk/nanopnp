# WP8.32 hand-off, plan

- **Step:** Plan, finished; its fresh-context review is next.
- **Done:** `8d17ec4` docs: WP8.32 implementation plan, on `ba5e2a3` docs: WP8.32 plan draft.
- **Measured:** The plan holds 3,269 words of 3,850; 1,647 of 1,650 outside its grounding and details; 1,005 of 1,100
  in its details. A fix that adds words outside those two sections must take as many out. The state `shared`, as
  item 2 describes it, was grown from `solved` by a script in 0.04 s with no solve; `boot("solved")` took 15 to 28 s.
  The strict documentation build, the decisions check and the `records` tests pass.
- **Decided:** The author took the three recommendations: RUL-8.32-1 (the table's line, D6), RUL-8.32-2 (the map
  scrolls sideways, D4), RUL-8.32-3 (the chooser's three columns, D7). By the plan, since the round's brief: the
  Library's chord is Ctrl+Alt+0, so that no chord moves; `library.save` is recorded by the history, where the draft
  left it out; a tool row's key stays `<item>#<tool>`, where the draft added the study; the build is serial (D12).
- **Open:** None.
- **Next:** The main session lands this branch, opens the plan's pull request from `np-pr-title` and `np-pr.md`, and
  runs the plan's fresh-context review (`.claude/skills/np-plan/review.md`; RUL-p855-1). A fixer, where it reports
  findings, reads this note, the plan and the review's findings. The author then merges the plan, and
  `/np-implement wp 8.32` starts at item 1.
