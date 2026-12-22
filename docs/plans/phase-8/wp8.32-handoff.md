# WP8.32 hand-off, plan review

- **Step:** Plan, its review. The sixteen findings are applied (`np-plan/review.md`, step 3); three choices are with
  the author before step 4's commit.
- **Done:** `412cf91` docs: WP8.32 plan, review fixes drafted, on `4833ec5`.
- **Measured:** The plan holds 4,274 words of 3,850; 1,916 of 1,650 outside its grounding and details, 89 of them the
  two open questions; 1,322 of 1,100 in its details; 1,036 in its grounding. The fixes added about 1,000 words. The
  strict documentation build, the decisions check and the 14 `records` tests pass.
- **Decided:** By the fixer, each in [the report](../../code_reviews/wp8.32.md): finding 15 is fixed otherwise than
  proposed, by `ProjectLibrary.take(study=)` inside the import's clean-up; finding 2 is wider than reported, since a
  user reaches a tool by its row alone and the fixture `pore` holds no study. The plan writes the recommended answer
  to questions 1 and 2 and lists both under *Open questions*.
- **Open:**
  1. "Where should a model that no study uses show while you edit it?" Options: at the foot of the list while it is
     selected (recommended); a folded branch of every such model; not in the list, its tools picked in the properties.
  2. "When you switch a study from a simpler model to the full model, should nanopnp turn the step-by-step solve back
     on?" Options: turn the ladder back on, and say so (recommended); keep the setting, and warn.
  3. "The plan for the project tree, the map and the Library (WP8.32) is now longer than a plan may be. Should it stay
     one package, or be split in two?" Options: one package, over its limits (recommended); split in two.
- **Next:** With the author's three answers, in
  `docs/plans/phase-8/wp8.32-the-project-tree-the-map-and-the-library.md`:
  1. Record each answer as RUL-8.32-4 to RUL-8.32-6 in
     `specification/history/wp8.32-the-project-tree-the-map-and-the-library.md`, each row opening *Added 22 December
     2026, at the review of WP8.32's plan.*, with a line each in its `.holds.yaml`, and add a sentence on this round
     to the record's opening paragraph and its description (`np-plan/rulings.md`).
  2. For question 1, amend WB-137 in `docs/design/workbench.md` and, where the answer is not the recommendation, D1,
     item 6, the grounding's bullet on `select_item` and VER-120 (i). For question 2, where the answer is to keep the
     key, rewrite D9, item 1's sentence on `set_value` and VER-120 (a). For question 3, where the answer is a split,
     hand back `BLOCKED`: the Phase 8 plan needs `/np-plan amend 8`.
  3. End D1's and D9's *Why/source* cells with `ruled by the author` and the ruling; set *Open questions* to `None.`;
     name the caps' ruling on the status line; add the two rulings to VER-120's first cell and to the brief's
     *Amended with the plan*; write the In brief's last line as "your choices are in", and one sentence on the
     model at the list's foot.
  4. In `docs/code_reviews/wp8.32.md`, set the status to `completed`, say each ruling in findings 2 and 13, and
     rewrite *The caps* with the final counts (`wc -w`, by section).
  5. In `docs/plans/phase-8/current.md`, set **Next** to `/np-implement wp 8.32` and name the two new rulings.
  6. Run `uv run just docs`, `uv run .claude/scripts/decisions.py --check` and `uv run pytest -m records`; commit as
     `docs: WP8.32 implementation plan, review fixes`.
  7. Write the pull request's new body to `$(git rev-parse --git-common-dir)/np-pr.md` (the In brief, the report and
     its sixteen fixed findings under **Verification**, the *Fresh-context review* box left unticked) and run
     `gh api -X PATCH repos/{owner}/{repo}/pulls/963 -F body=@<file>`.
  8. Hand back `DONE` with the manager's summary (`np-plan/summary.md`).
