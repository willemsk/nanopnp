# WP8.31 hand-off, plan reviewed

- **Step:** Plan, its review done (`np-plan/review.md`, steps 3 to 5): the fifteen findings are fixed, the report is
  `docs/code_reviews/wp8.31.md`, the caps are ruled, and the manager's summary is in the `DONE` hand-back.
- **Done:** `d5f28fd` docs: WP8.31 implementation plan, review fixes; this step's commit, docs: WP8.31 plan, its caps
  ruled.
- **Measured:** 4,137 words, the plan, of a cap of 3,850; 1,759 of them outside `### Grounding` and
  `### Implementation details`, of 1,650; 1,143, `### Implementation details`, of 1,100; 1,235, `### Grounding`; 274,
  the In brief, of 275. Under the registered model `poisson`, the charged tube: 1.4 s, a first solve; 0.2 s, each
  next; 1.3 s, a two-point sweep. `uv run pytest -m records`: 7 passed; `uv run just docs`: built in 16 s.
- **Decided:** The author's answer, returned unchanged by the carrying session: "One package, over its limits
  (Recommended)", recorded as RUL-8.31-4. The carrying session told the author, before asking, that the ruling
  record was reworded in two places at the review (`renames.yaml`; a taken value that names another input file
  brings it in); the answer did not comment on it. PR #956's body is updated, its *Fresh-context review* box left
  unticked for the main session.
- **Open:** None.
- **Next:** The main session lands these commits, ticks the pull request's *Fresh-context review* box, and gives
  the author the manager's summary; then the author's merge of PR #956, then `/np-implement wp 8.31` at item 1 of
  `docs/plans/phase-8/wp8.31-the-library-of-models.md`.
