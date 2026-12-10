# Review a plan and summarise it for approval

Every level of `/np-plan` ends in two calls. The level's own call writes, commits, gates and pushes the
plan, opens its PR, reports and pauses. After the author compacts, `/np-plan <level> [n] review` reviews
the plan, fixes what the review finds, gates and pushes again, and ends with the manager's summary
(§8.2.33 AI2, AI3). The review reads the plan after a compaction, not through the context that wrote it.
A work package's plan has no review run: its review is *The self-check*, `self-check.md` beside this
file, which its writer also runs before the commit (§8.2.56 BF3).

## The review

1. **The head.** For `wp`, take the plan's open PR, `docs: plan WP<n>: <title>` (`.claude/workflow/package.md`'s *The
   package's PR and branch*). For another level, take the open PR whose title is the level's commit
   subject. Fetch it and check out
   its head as `package.md` says. The tree is clean. Read the plan, `docs/plans/current.md` and the
   stream's `docs/plans/phase-<p>/current.md` from it.
2. **The review.** For `wp`, run *The self-check* (`self-check.md`) and write its result as the report. For
   another level, call the skill directly from this session, never inside an `Agent`:

   ```
   Skill(skill="code-review", args="medium --fix --max-findings all <head branch> -- Write the report to docs/code_reviews/<unit>.md, the unit as section 8.4.6 names it. Review of a plan commit. Check each claim the plan makes about the code against the code at this head, each decision against SPECIFICATION.md and the author's rulings, each verification row for how its test gets the object it checks, and the plan against its level's caps and sections in .claude/skills/np-plan/. Run no tests and no gate.sh: the review turn gates afterwards.")
   ```

   If the review wrote no report, write `docs/code_reviews/<unit>.md` in the shape of the latest one:
   `wp<n>.md` for a package's plan, `pr<number>.md`, the plan's pull request, for another level, with
   `-2` where the unit has a report (§8.4.6). A self-check that finds nothing writes no
   report and commits nothing: go to step 5.
3. **The fixes.**
   - A fix keeps every ruling of the author. A finding that would change one goes to the author as
     *Putting a choice to the author* in `.claude/workflow/author.md` says, before the commit; the ruling is recorded as
     `rulings.md` says.
   - A small finding is fixed (§8.2.58 BH1). A finding not fixed, which outlives the session, is a
     review item (the core's *Open items*), or one of the plan's open questions if
     it blocks the implementation.
   - A fix that changes specified behaviour amends the specification in the same commit (the core's
     *Normativity*).
   - Count the plan's words again against its level's caps, each with its 10% allowance. Trim prose
     only beyond it; never drop a required check or a grounding fact. If the caps cannot hold the
     fixes, split the package.
4. **The commit.** Commit `docs: <the level's commit subject>, review fixes`, with the identifiers in
   the body. The page that `SKILL.md`'s *The pause* names holds the level's own next step. Gate and
   push (the core). Bring
   the PR's body to the tree's state (`.claude/workflow/finish.md`, *The PR contract*): its In brief if a decision moved, and
   under **Verification** the review's report and its findings' outcomes.
5. **The summary.** Report the manager's summary, as `summary.md` beside this file says. Then stop.
