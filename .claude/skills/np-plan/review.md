# Review a plan and summarise it for approval

Every level of `/np-plan` runs across two calls. The first call writes, commits, gates, and pushes
the plan, opens its PR, reports, and pauses. After the author compacts the session,
`/np-plan <level> [n] review` reviews the plan, fixes any findings, gates and pushes again, and ends
with the manager's summary (§8.2.33 AI2, AI3). Running the review after a compaction ensures it
reads the plan fresh rather than through the context that wrote it. A work package plan is reviewed
the same way, and its writer also runs *The self-check* (`self-check.md` in this directory) before
committing (§8.2.56 BF3; RUL-p855-1).

Under `/np-carry`, the main session runs step 2's review itself on the plan's landed head, reporting
only, and a fresh `np-planner` starts at step 3 with the findings in its prompt (`np-carry/SKILL.md`
§4, `DONE`, **plan**). That helper skips steps 1 and 2, writes the report of step 2's last paragraph
from those findings, and at step 5 hands back `DONE` with the summary.

## The review

1. **Check out the head.** For `wp`, locate the plan's open PR titled `docs: plan WP<n>: <title>`
   (see *The package's PR and branch* in `.claude/workflow/package.md`). For any other level, locate
   the open PR whose title matches that level's commit subject. Fetch the PR branch and check out its
   head as `package.md` describes, ensuring the working tree is clean. From that checkout, read the
   plan, `docs/plans/current.md`, and the stream's `docs/plans/phase-<p>/current.md`.
2. **Run the review.** At every level, `wp` included, invoke the `code-review` skill directly from
   this session—never inside an `Agent`:

   ```
   Skill(skill="code-review", args="medium --fix --max-findings all <head branch> -- Write the report to docs/code_reviews/<unit>.md, the unit as section 8.4.6 names it. Review of a plan commit. Check each claim the plan makes about the code against the code at this head, each decision against SPECIFICATION.md and the author's rulings, each verification row for how its test gets the object it checks, and the plan against its level's sections in .claude/skills/np-plan/. Run no tests and no gate.sh: the review turn gates afterwards.")
   ```

   If the review of a `wp` plan finds nothing, write no report and make no commit; tick the PR
   body's *Fresh-context review* box where it has one, stating the head and that the review found
   nothing, and go straight to step 5. Otherwise, if the review did not produce a report file, create
   `docs/code_reviews/<unit>.md` matching the format of the most recent report: use `wp<n>.md` for a
   work package plan, or `pr<number>.md` (using the plan's pull request number) for another level,
   appending `-2` if that unit already has a report (§8.4.6).
3. **Apply the fixes.**
   - Preserve every ruling made by the author. If a finding would change an existing ruling, put the
     choice to the author before committing (see *Putting a choice to the author* in
     `.claude/workflow/author.md`) and record any new ruling as `rulings.md` describes.
   - Fix every small finding in the plan's own changes now (§8.2.58 BH1). Record a finding in older
     text or code that they neither touched nor broke (RUL-p988-4), and any other that outlives this
     session, as a review item (see *Open items* in the core), or as one of the plan's open questions if it
     blocks implementation.
   - If a fix changes specified behaviour, amend `SPECIFICATION.md` in the same commit (see
     *Normativity* in the core).
   - Where a fix takes the plan over its level's word targets, keep every required check and
     grounding fact, and give the count and the reason in the report (RUL-p988-3).
4. **Commit and update the PR.** Commit the changes with the subject `docs: <the level's commit subject>, review fixes`
   and list the identifiers in the commit body. Update the position page named under *The pause* in
   `SKILL.md` so it holds the level's own next step. Run the gate and push as described in the core.
   Update the PR body to match the tree's current state (see *The PR contract* in
   `.claude/workflow/finish.md`): update its In brief if any decision changed, and list the review
   report and the outcome of its findings under **Verification**, ticking its *Fresh-context review*
   box where it has one. A helper of `/np-carry` updates the body as `.claude/workflow/helper.md`
   says and leaves the box unticked, because the main session ticks it once the fixes have landed.
5. **Deliver the summary.** Present the manager's summary as described in `summary.md` in this
   directory, and then stop.
