# Write a work package's plan: the items and the finish

*What to write* in `wp.md` sends the plan's writer to this file once all decisions are ruled. Under
`/np-carry`, the second plan helper begins here, whereas the first helper (`np-planner`) stops before
this step.

## Work items

Leave every checklist box unticked, as `/np-implement` ticks them during execution. **Each item
must name its executor** (§8.2.16 R6, R11)—either `main`, or a sub-agent type and model such as
`general-purpose` on Sonnet at high effort:

- Assign a sub-agent only to an independent, mechanical item whose checks it can run itself, such as
  a sweep, slice, rename, or fixed list of edits. Use Sonnet at high effort by default; use Haiku
  only where *Models* in `CLAUDE.md` allows, and only when *Implementation details* specifies the
  item completely so the sub-agent makes no choices.
- Keep any work requiring judgement on normative text, physics, or numerics on `main`.

**Amendments go with their behaviour** (REV-8.11-3). When an item builds behaviour that changes a
clause of `SPECIFICATION.md` (its text, a NOTE, or a `VER-` row), list that clause's amendment in
the same item, so that the commit building the behaviour also amends its specification, as
`CLAUDE.md` requires. Never defer such an amendment to a later records item. A records item may
still carry the changelog fragment, the user guide, and the hand-off, which describe the behaviour
without specifying it.

**Delivery.** Add the `Delivery` row to `### Decisions` with the author's answer and, for a stack,
each part's closing item, as *What the plan writes* in `.claude/workflow/stack.md` says.

**Lanes** (RUL-p722-1 to RUL-p722-3). If the author selected "Lanes where they pay", read
`.claude/workflow/lanes.md` and, once the work items are drafted, evaluate the split against *Can it
be split* and *Does it pay*. In either outcome, add the `Lanes` row to `### Decisions`; if splitting
into lanes, also write the lane executors, the join item, and the lanes table as described under
*What the plan writes* in `lanes.md`. If the author selected "Serial", state so in the `Lanes` row
and leave everything else unchanged.

Do not commit test code with the plan: the implementer writes each test alongside its work item
based on the *Verification* rows. Ensure any decision containing *never*, *always*, or *every* has a
verification row listing each point of failure with one assertion per point. An oracle looser than
its governing decision is a defect.

## The stream's `current.md`

In `docs/plans/phase-<p>/current.md`, add links to the planned package and all of its live
dependencies, including any dependencies in other streams. Do not edit any other stream's position
page or `docs/plans/current.md` (see *Streams* in `.claude/workflow/package.md`). Keep the page
within the word target defined under *Handoff Rules* in `docs/plans/current.md`.

## Finishing

1. Include any required specification amendment in the same commit and note it in the plan. Record
   any ruling the author makes during this step in the package's ruling record,
   `specification/history/wp<n>-<slug>.md`, as described in `rulings.md` in this directory (any later
   rulings made during implementation or shipping will be appended as new rows). Define any newly
   introduced requirement identifier here—complete with its row in its tier's table and in the
   traceability matrix—so that merging the plan claims its number.
2. Run *The self-check* (`self-check.md` in this directory) against the plan and fix everything it
   flags (§8.2.56 BF3).
3. Commit the changes with the subject `docs: WP<n> implementation plan`, listing the identifiers in
   the commit body. Run the gate and push the branch (as described in the core) so a subsequent
   session can work from it.
4. Open the plan's PR following *The PR contract* in `.claude/workflow/finish.md`, which sets the PR
   title. Copy the plan's In brief into the PR body, state under *What this delivers* that the plan
   is ready and that merging approves it, and tick the plan's gate and self-check under
   *Verification*. Add the unticked box
   ``- [ ] Fresh-context review: `code-review` at medium on the plan's head, before the author approves it (RUL-p855-1).``
   under *Verification*, which the review ticks (`review.md`). Merging the PR approves the plan and
   claims the package on `main`, after which implementation opens its own PR, or its stack, from
   `main` (see *The package's PR and branch* in `package.md`).
5. Report the plan's path, the PR, any close calls, what the grounding pass changed, every
   specification amendment, and any open questions. Then pause as described under *The pause* in
   `SKILL.md`; `/np-implement` will run in a later turn after the plan is merged. Under
   `/np-carry`, a helper instead returns `DONE` together with the manager's summary (`summary.md`),
   and its note's **Next** names the main session's review of the plan (`review.md`; RUL-p855-1).
