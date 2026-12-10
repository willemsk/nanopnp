# Checkpoints and finishing a work package

`wp.md` beside this file sends a session here at each compaction checkpoint, or when the last
item is done.

## The compaction checkpoint

A compaction checkpoint is a work item (§8.2.16 R11):

1. Tick it in its own commit, and land it (the core). A helper of `/np-carry` commits and hands back
   `DONE` with `land: yes` instead: the main session lands (§8.2.56 BF11).
2. Write a prompt. It holds `/compact`, the package, the number of the next item, the values that later
   items need and that the plan and `git log` do not hold, the model of the next step (the core's
   *Models and executors*), and "resume with `/np-implement wp <n>`". Print it in a `text` block.
3. End the turn. The author compacts and resumes. The next item starts from the plan and `git log`.

## Keeping the record straight

The core's *Records* table says what each record gets.

- The delivered summary (target 150 words) goes under the WP plan's **Status** line: scope,
  identifiers, live inherited constraints and links to evidence. The phase plan's `### WP<n>` section
  becomes one line: *Delivered <date>.*, the link to the plan, and `Live:` the constraints for later
  packages (§8.4.4).
- Update the stream's position page, `docs/plans/phase-<p>/current.md`, in place, within the word
  target of the *Handoff Rules* of `docs/plans/current.md`. Edit no other stream's page, nor
  `docs/plans/current.md` itself (`package.md`'s *Streams*).
- Change both plans' **Status** lines with the summary. The WP plan's line becomes
  `**Status: delivered, <date>.**`. The phase plan's roll-up moves `WP<n>` to the delivered list.

## Finishing

Confirm these yourself:

- Each work item is done and ticked, or deferred with a reason in the plan and a review item.
- Each in-scope `VER-`/`VAL-` that the plan claims has a passing test (N3). Check each other claimed
  identifier against the code, and say so in the PR.
- The specification, the knowledge base and the Outcome annotations are committed.
- Both **Status** lines and the stream's `current.md` are updated.
- The package's changelog note, `changelog.d/wp<n>.md`, holds its entry, and each knowledge-log line is a
  note, `knowledge/log.d/<date>-wp<n>.md`; neither `CHANGELOG.md` nor `knowledge/log.md` changes
  (`changelog.d/README.md`, `knowledge/log.d/README.md`).
- The branch is landed (the core). Run directly, the session lands now; a helper of `/np-carry`
  lands nothing, and its `DONE` carries `land: yes`.

Then read `.claude/workflow/finish.md`, and open or reuse the PR by its *PR contract*, its In brief as
`.claude/workflow/in-brief.md` says. A new PR states under **Verification** that the review waits for
`/np-ship`. A helper of `/np-carry` writes a new PR for the main session to open, as `helper.md` says.

Report the PR link, the identifiers discharged, the tag the repository gives the merge, counted in
merge order from the last version tag, so that a package merged first takes it (or that it gets none;
§8.4.1), and that the package is ready for `/np-ship`. Do not start the review or
monitor CI in this turn. Then pause (§8.2.33 AI4):

1. Write a prompt. It holds `/compact`, the package, the PR, its head, each decision this session took
   that the plan does not hold, the values the review needs that the plan and `git log` do not hold,
   the ship's model, Sonnet 5.5 at medium effort (§8.2.56 BF1), and "resume with `/np-ship wp <n>`". Print it in a `text`
   block.
2. End the turn: the ship never chains (RUL-p821-5). The author compacts and resumes here, or starts
   `/np-ship` in a fresh session; where this session runs on another model than the ship's, the
   author switches the model first.
