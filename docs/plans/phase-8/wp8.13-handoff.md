# WP8.13 hand-off, plan

- **Step:** Plan, finished at `np-plan/write.md`'s *Finishing*: the plan is committed with its self-check passed,
  and the PR's title and body wait in the git common directory (`np-pr-title`, `np-pr.md`) for the main session to
  open after the land.
- **Done:** `0cb727a` docs: WP8.13 plan draft; `12c7d9f` docs: WP8.13 hand-off, plan draft; `e19cbb7` docs: WP8.13
  implementation plan (the plan's remaining sections, the list's lines 20 and 21 kept, the record of RUL-8.13-1 and
  RUL-8.13-2 with its holds, the Phase 8 plan's WP8.13 entry widened and the old entry quoted in the Phase 8 record,
  the phase's position page).
- **Measured:** The plan: 3,504 words, 1,650 outside `### Grounding` and `### Implementation details` (cap 1,650),
  883 in *Implementation details* (cap 1,100), an In brief of 260 (cap 275). The position page: 472 words, its
  In brief 201. The list: 44 present, 1 later (WP8.27), 3 restored, 2 kept, 2 leave. `uv run just docs` passed at
  `e19cbb7` in 31 s.
- **Decided:** The author's answers, both the recommendation, are recorded as RUL-8.13-1 and RUL-8.13-2. The
  self-check added two verification rows the draft lacked: `test_project.py`'s v0.6 project file gains a `layout`,
  read and written again without it (D5; FR-32), and VER-44's five other test files, unchanged. The plan holds eight
  decisions against about six: each of D2, D3, D5 and D6 decides what a user keeps or how the package is shown to
  work, and the summary says so. Grounding at `f8714cb` stands at `d713a22`, which changed no code.
- **Open:** None.
- **Next:** The main session lands `e19cbb7` and this note, opens the PR from `np-pr-title` and `np-pr.md`, and runs
  the fresh-context review of the committed plan, `code-review` at medium on the plan's head
  (`.claude/skills/np-plan/review.md`, *The review*; RUL-p855-1), on
  `docs/plans/phase-8/wp8.13-todays-workbench-leaves.md` and `docs/plans/phase-8/wp8.13-what-todays-workbench-does.md`.
  It reports only; findings go to a fresh `np-planner`, the review fixer, from step 3 of *The review*. With none, the
  main session ticks the PR's *Fresh-context review* box and puts the plan to the author for merging.
