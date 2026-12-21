# WP8.31 hand-off, plan review fixes

- **Step:** Plan, its review (`np-plan/review.md`): steps 3 and 4 are done but for the caps. The fifteen findings are
  fixed in the plan, VER-119 and the ruling record, and the report is `docs/code_reviews/wp8.31.md`. The fixes take
  the plan over its word caps, so one question is handed back; step 5, the manager's summary, waits on its answer.
- **Done:** `d5f28fd` docs: WP8.31 implementation plan, review fixes.
- **Measured:** 4,115 words, the plan, of a cap of 3,850; 1,737 of them outside `### Grounding` and
  `### Implementation details`, of 1,650; 1,143, `### Implementation details`, of 1,100; 1,235, `### Grounding`; 274,
  the In brief, of 275. Under the registered model `poisson`, the charged tube: 1.4 s, a first solve; 0.2 s, each
  next; 1.3 s, a two-point sweep. 20 s, two solves under the full model (`test_project.py`'s `solved_tube`).
  `uv run pytest -m records`: 7 passed; `uv run just docs`: built in 21 s.
- **Decided:** By the plan at its review, held by the report and the plan: the record of a rename is `renames.yaml`
  beside the project file, not a key of the project file, since an undo restores that file byte for byte (VER-111
  (a); findings 4 and 13); `take_update` brings in an input a taken row newly names, noted in RUL-8.31-3's
  consequence (finding 9); lanes stay serial at about 550 min (D11). PR #956's body is updated from
  `np-pr-956.md` in the common git directory, its *Fresh-context review* box left unticked.
- **Open:** "The plan for the library of models (WP8.31) is now longer than a plan may be. Should it stay one
  package, or be split in two? Its review found 15 problems, and fixing them added about 570 words: after
  tightening, the plan holds 4,115 words against a limit of 3,850, and a further cut would drop a check or a fact
  the builder needs. The rules say to split a package whose plan cannot fit; you kept WP8.26 and WP8.27 whole over
  the same limits (the plan's caps; RUL-8.26-1, RUL-8.27-1)."
- **Next:** With the author's answer, in `specification/history/wp8.31-the-library-of-models.md` add RUL-8.31-4 with
  the question and the answer as given, and its line in the `.holds.yaml` (`np-plan/rulings.md`). Then:
  1. Where the answer is *One package, over its limits*: name RUL-8.31-4 on the plan's status line and in D11's row,
     set the report's status to completed and rewrite its *The caps* as `docs/code_reviews/wp8.27.md` words a waiver,
     put `docs/plans/phase-8/current.md`'s **Next** and **Waiting on the author** back to the plan's merge, update
     the pull request's *Measured* and *Verification* lines (`gh api -X PATCH repos/{owner}/{repo}/pulls/956 -F
     body=@<file>`), commit `docs: WP8.31 plan, its caps ruled`, and hand back `DONE` with the manager's summary
     (`np-plan/summary.md`).
  2. Where the answer is *Split in two*: the second package is D6 to D9 with item 7 and the `take`, `save`,
     `updates` and `update` commands, VER-119 (g) to (i) and criterion 23. A new package is an amendment of the
     Phase 8 plan (`np-plan/amend.md`), which a helper of `/np-carry` does not make: record the ruling, commit, and
     hand back `BLOCKED`, naming `/np-plan amend 8`.
