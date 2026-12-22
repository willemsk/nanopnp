# Checkpoints and finishing a work package

`wp.md` beside this file directs the session here at each compaction checkpoint or when the final work item is complete.

## The compaction checkpoint

A compaction checkpoint is a work item (§8.2.16 R11):

1. Tick the checkpoint in its own commit and land it per `.claude/workflow/core.md`. Where it closes a part of a stack, follow *`/np-implement`* in `.claude/workflow/stack.md` as well. Under `/np-carry`, a helper commits the tick and hands back `DONE` with `land: yes` so that the main session lands it (§8.2.56 BF11).
2. Write a resumption prompt inside a `text` block. Include `/compact`, the package, the number of the next item, any values needed by later items that are absent from the plan and `git log`, the model required for the next step (per *Models and executors* in `.claude/workflow/core.md`), and "resume with `/np-implement wp <n>`".
3. End the turn so that the author can compact and resume. The next item starts from the plan and `git log`.

## Keeping the record straight

The *Records* table in `.claude/workflow/core.md` specifies what goes into each record:

- Write a delivered summary (targeting 150 words) beneath the WP plan's **Status** line, covering scope, identifiers, live inherited constraints, and links to evidence. Replace the `### WP<n>` section of the phase plan with a single line containing *Delivered <date>.*, the link to the WP plan, and `Live:` followed by the constraints for later packages (§8.4.4).
- Update the stream's position page, `docs/plans/phase-<p>/current.md`, in place, keeping within the word target in the *Handoff Rules* of `docs/plans/current.md`. Do not edit `docs/plans/current.md` itself or any other stream's page (*Streams* in `package.md`).
- Update the **Status** lines in both plans alongside the summary. Set the WP plan's line to `**Status: delivered, <date>.**`, and move `WP<n>` to the delivered list in the phase plan's roll-up.

## Finishing

Where the package arrives as a stack, this section runs on the top part, and the pull request it
opens is that part's (`.claude/workflow/stack.md`).

Confirm each of the following yourself:

- Every work item is complete and ticked, or deferred with a reason in the plan and a review item.
- Every in-scope `VER-` or `VAL-` identifier claimed by the plan has a passing test (N3). Verify every other claimed identifier against the code and report that in the PR.
- All changes to the specification (`SPECIFICATION.md` and `specification/`), the knowledge base, and the Outcome annotations are committed.
- Both **Status** lines and the stream's `current.md` are updated.
- The package's changelog note, `changelog.d/wp<n>.md`, holds its entry, and every knowledge-log line is written as a note in `knowledge/log.d/<date>-wp<n>.md`; neither `CHANGELOG.md` nor `knowledge/log.md` is modified (`changelog.d/README.md`, `knowledge/log.d/README.md`).
- The branch is landed per `.claude/workflow/core.md`. If run directly, land the branch now; if run as a `/np-carry` helper, do not land it and return `DONE` with `land: yes`.

Next, read `.claude/workflow/finish.md`, and open or reuse the PR according to its *PR contract*, writing its *In brief* as `.claude/workflow/in-brief.md` specifies. Under **Verification**, a new PR states that the review awaits `/np-ship`. A `/np-carry` helper writes a new PR for the main session to open, as `helper.md` specifies.

Report the PR link, the identifiers discharged, and the tag the repository assigns on merge—counted in merge order from the last version tag, so a package merged earlier takes it (or note that it gets none; §8.4.1)—and state that the package is ready for `/np-ship`. Do not start the review or monitor CI in this turn. Then pause (§8.2.33 AI4):

1. Write a resumption prompt inside a `text` block. Include `/compact`, the package, the PR, its head, every decision this session took that the plan does not hold, any values the review needs that are absent from the plan and `git log`, the ship's model (Opus 5.6 at high effort; RUL-p927-6), and "resume with `/np-ship wp <n>`".
2. End the turn, because `/np-ship` never chains automatically (RUL-p821-5). The author compacts and resumes here or starts `/np-ship` in a fresh session; if this session runs on a different model from the ship's model, the author switches models first.
