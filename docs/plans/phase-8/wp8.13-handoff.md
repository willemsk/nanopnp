# WP8.13 hand-off, plan review

- **Step:** Plan, finished at `np-plan/review.md`'s step 5: the review's nine findings, from the main session's
  `code-review` on `d682144`, are fixed in the plan, the report is written and the PR's body is updated, its
  *Fresh-context review* box left for the main session to tick once the fixes have landed.
- **Done:** `10b563d` docs: WP8.13 implementation plan, review fixes (the plan, `docs/code_reviews/wp8.13.md`, the phase's
  position page) with this note.
- **Measured:** The plan: 3,824 words (cap 3,850), 1,649 outside `### Grounding` and `### Implementation details` (cap
  1,650), 1,021 in the details (cap 1,100), the In brief 249. The position page: 468 words.
- **Decided:** The fixes change no ruling. The server's test helpers move to a helper module,
  `tests/tier1/gui_server.py`, not to a test file, so no test file imports another (finding 2). `shoot.cjs
  --self-check` keeps its WebGL check on a page it writes in Node (finding 5). Settings reads `store` on a new topic,
  `frame:store` (finding 8). Grounding added at `d682144` stands beside the draft's at `f8714cb`.
- **Open:** None.
- **Next:** The main session lands this commit, ticks PR #884's *Fresh-context review* box stating the head and that
  the review's nine findings are fixed (`docs/code_reviews/wp8.13.md`), and puts the plan to the author for merging;
  `/np-implement wp 8.13` follows the merge.
