# WP8.12 hand-off, plan

- **Step:** Plan, finished: the plan is written, self-checked and committed; its review has not run.
- **Done:** `cc8f74a` docs: WP8.12 plan draft; `f9a42d8` docs: WP8.12 implementation plan.
- **Measured:** The plan is 3,580 words: 1,646 outside `### Grounding` and `### Implementation details` (1,650 allowed), the implementation details 1,050 (1,100 allowed), the In brief 274 (275 allowed). The estimate is 2,390 agent minutes serial: the library 240, the seam 240, the first cut 200, the boards of three layouts 510, the round 90, the side as ruled 360, `views:revolved` 180, the browser tests 180, the measures 240, the records and the digest 150. With the library and the seam as lanes it is 2,165, under a quarter saved, so D14 is serial. `uv run just docs` and `uv run pytest -m records` pass at `f9a42d8`.
- **Decided:**
  - The author's answers: "One step, as planned (Recommended)" (RUL-8.12-1) and "Three whole layouts, live" (RUL-8.12-2, against the recommendation). Fable 5.2 at high wrote the draft and the plan.
  - Close calls decided by the plan, which the review may put to the author: setting *Shown run* is a step of the history, since it changes the results file; WB-59's three tables are built now through `panels.register`, not left for WP8.23; the revolved view's swept boundary carries no colour, only its two cut faces do.
  - Not checked: vtk.js's camera methods beyond those `map/draw.ts` already calls, because Context7 gave no answer and the worktree holds no `web/node_modules`; the plan names only the calls already in use.
  - The pull request's title and body are in `np-pr-title` and `np-pr.md` under the git common directory, for the main session to open after the land.
- **Open:** None.
- **Next:** The main session lands, opens the plan's pull request from `np-pr-title` and `np-pr.md`, and runs the fresh-context review of the plan at `f9a42d8`'s landed head (`.claude/skills/np-plan/review.md`; RUL-p855-1). A review fixer, if findings come, starts at `docs/plans/phase-8/wp8.12-the-tree-of-results.md` with steps 3 to 5 of *The review*.
