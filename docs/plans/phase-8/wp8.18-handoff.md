# WP8.18 hand-off, plan

- **Step:** Plan, finished: the plan is written, self-checked and committed. It waits for the main session's
  fresh-context review, and then for the author's merge.
- **Done:** `a9bee455b` `docs: WP8.18 plan draft`; `7e8eefe6c` `docs: WP8.18 implementation plan`, which finishes
  `docs/plans/phase-8/wp8.18-the-composers-tool.md`, defines VER-127 to VER-129, records RUL-8.18-1 and RUL-8.18-2,
  rewrites the Phase 8 plan's entry and moves `current.md`.
- **Measured:** The plan is 5,570 words: 1,488 of grounding, 1,014 of implementation details and 3,068 of the rest,
  against targets of 3,500 in all, 1,000 and 1,500. The In brief is 274 words. Thirteen decisions and seventeen work
  items. Lanes: part 1, 175 min serial against 170 in lanes; part 2, 190 against 165. The branch is 9 commits behind
  `origin/main`, none of which touches a file of the plan.
- **Decided:** The author's answers, 26 December 2026: "Also single terms from packages, mixed freely", against the
  recommended "One model's terms, kept or left out"; and "One working cut and two drawn boards (Recommended)". The
  first answer added the registry of single terms, the registrar's door `term`, and the rule that a term's fit is
  derived from its slots (D4); it needed no new survey, because the registries' own machinery already records a
  registration for each value of a list (`pipeline/checks.py:selected_values`, `pipeline/case.py:_extensions`). The
  plan is over its word targets for that reason and for its two parts with a design round. The pull request's title
  and body are in the shared git folder, `np-pr-title` and `np-pr.md`; its gate and documentation boxes are unticked
  for the main session, which runs both at its land. A new class of decision on `main`, *Untested* (RUL-p1090-5),
  was read: no decision of this plan rests on something unmeasured.
- **Open:** None for the author. One fact was read from the code and not run: that a variant of `pnp` whose added term
  states a force is listed in force today and assembles nothing (D4's grounding); item 1's test settles it.
- **Next:** The main session lands onto `main` (`uv run just land <log> --onto-main`), opens the draft pull request
  from `np-pr-title` and `np-pr.md`, and runs the fresh-context review of the plan (`/np-plan wp 8.18 review`,
  `.claude/skills/np-plan/review.md`). With findings, a fresh planner fixes them from the review's report. Without,
  the author merges the plan, and `/np-implement 8.18` starts at item 1 of the plan.
