# Write a work package's plan: the items and the finish

`wp.md`'s *What to write* sends the plan's writer here once the decisions are ruled. Under
`/np-carry` the second plan helper reads it; the first ends before it (`np-planner`).

## Work items

Leave the boxes unticked; `/np-implement` ticks them. **Each item names its executor** (§8.2.16 R6,
R11): `main`, or a sub-agent type and model, such as `general-purpose` on Sonnet, high effort.

- A sub-agent takes only an independent, mechanical item whose checks it can run: a sweep, a slice,
  a rename, a fixed list of edits. Sonnet at high; Haiku only as `CLAUDE.md`'s *Models* allows, with
  the item covered in full by *Implementation details*, so it chooses nothing.
- Judgement on normative text, physics or numerics stays `main`.

**Lanes** (RUL-p722-1 to RUL-p722-3). On "Lanes where they pay", read `.claude/workflow/lanes.md`
and, once the items are drafted, judge the split by its *Can it be split* and *Does it pay*. Either
way write the `Lanes` row of `### Decisions`, and for a split the lane executors, the join item and
the lanes' table, as its *What the plan writes* says. On "Serial", the row says so; nothing else
changes.

The plan commits no tests: the implementer writes each with its item, from the *Verification* rows.
A decision that says *never*, *always* or *every* gets a row listing each point of failure, one
assertion each. An oracle looser than its decision is a defect.

## The stream's `current.md`

In `docs/plans/phase-<p>/current.md`, link the planned package and its live dependencies, another
stream's among them. Edit no other stream's page, nor `docs/plans/current.md` (`.claude/workflow/package.md`'s
*Streams*). The page's word target is in the *Handoff Rules* of `docs/plans/current.md`.

## Finishing

1. A necessary spec amendment goes in the same commit, and the plan says so. A ruling the author makes
   now goes into the package's record, `specification/history/wp<n>-<slug>.md`, as `rulings.md`,
   beside this file, says; a later ruling at the build or the ship joins it as a row. A new
   requirement identifier is born here, with its rows in its tier's table and the traceability
   matrix, so the plan's merge claims its number.
2. Run *The self-check*, `self-check.md` beside this file, on the plan and fix what it finds
   (§8.2.56 BF3).
3. Commit `docs: WP<n> implementation plan`, the identifiers in the body. Gate and push (the core),
   so another session can work from the branch.
4. Open the plan's PR by `.claude/workflow/finish.md`'s *PR contract*, which sets its title. Its In
   brief is the plan's; *What this delivers* says the plan is in and its merge approves it;
   *Verification* ticks the plan's gate and self-check. The author approves by merging, which claims
   the package on `main`; the build opens its own PR from `main` (`package.md`'s *The package's PR and
   branch*).
5. Report the path, the PR, the close calls, what the grounding pass changed, each spec amendment and
   the open questions. Then pause as `SKILL.md`'s *The pause* says; `/np-implement` runs in a later
   turn, after the plan's merge. A `/np-carry` helper instead hands back `DONE` with the manager's
   summary (`summary.md`).
