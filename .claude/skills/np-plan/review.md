# Review a plan and summarise it for approval

`/np-plan <level> [n] review` runs after the plan is committed and the author has compacted the session, so that the review reads the plan fresh rather than through the context that wrote it (§8.2.33 AI2, AI3; RUL-p855-1).

Under `/np-carry`, the main session runs step 2 itself on the plan's landed head, reporting only, and a fresh `np-planner` starts at step 3 with the findings in its prompt. That helper writes step 2's report from those findings, and at step 5 hands back `DONE` with the summary.

1. **Check out the head** of the open PR titled `docs: plan WP<n>: <title>` for `wp`, or with the level's commit subject for another level, as step 2 of *The package's PR and branch* in the core says, with a clean working tree. Read the plan, `records/plans/current.md`, and, except for a standalone package, the stream's `records/plans/phase-<p>/current.md` there.
2. **Run the review** directly from this session, never inside an `Agent`:

   ```
   Skill(skill="code-review", args="medium --fix --max-findings all --include-nits --include-pre-existing <head branch> -- Write the report to records/code_reviews/<unit>.md, the unit as section 8.4.6 names it. Review of a plan commit. Report, but do not fix, a finding in older text or code that the plan neither touched nor broke. Check each claim the plan makes about the code against the code at this head, each decision against SPECIFICATION.md and the author's rulings, each verification row for how its test gets the object it checks, and the plan against its level's sections in .claude/skills/np-plan/. Run no tests and no gate.sh: the review turn gates afterwards.")
   ```

   Its two `--include` options keep the minor findings and those in older text, which the skill otherwise leaves out without saying so (RUL-p1078-7).

   If the review of a `wp` plan finds nothing, write no report and make no commit; tick the PR body's *Fresh-context review* box where it has one, stating the head and that the review found nothing, and go to step 5. Otherwise, make sure that `records/code_reviews/<unit>.md` exists in the format of the most recent report: `wp<n>.md` for a work-package plan, `pr<number>.md` for another level, with `-2` appended if the unit already has one (§8.4.6).
3. **Apply the fixes.**
   - Keep every ruling the author made. If a finding would change one, put the choice to the author before committing (`.claude/workflow/author.md`), and record any new ruling as `rulings.md` describes.
   - Fix every small finding in the plan's own changes now (§8.2.58 BH1). Record a finding in older text or code that they neither touched nor broke (RUL-p988-4), and any other that outlives this session, as a review item (*Open items* in the core) unless one already records it, or as one of the plan's open questions if it blocks implementation.
   - If a fix changes specified behaviour, amend `SPECIFICATION.md` in the same commit.
   - Where a fix takes the plan over its level's word targets, keep every required check and grounding fact, and give the count and the reason in the report (RUL-p988-3).
4. **Commit and update the PR.** Use the subject `docs: <the level's commit subject>, review fixes`, with the identifiers in the body. Set the position page, or a standalone package's **Status** line, named under *The pause* in `SKILL.md` to the level's own next step. Gate and push. Bring the PR body up to date (*The PR contract* in `.claude/workflow/pr.md`), list the report and each finding's outcome under **Verification**, and tick the *Fresh-context review* box where there is one. A `/np-carry` helper leaves the box unticked, because the main session ticks it once the fixes have landed.
5. **Make the PR ready** (*Making it ready* in `.claude/workflow/pr.md`; under `/np-carry` the main session does so once it has ticked the box, so hand back `land: yes`), **deliver the summary** (*The manager's summary* in `.claude/workflow/author.md`), and stop.
