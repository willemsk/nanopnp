# Re-plan the project

`/np-plan project` re-plans the phases following the phase currently in flight, updating their order,
scope, gates, estimates, and releases. Use `/np-plan amend <n>` to amend the phase in flight, and
`/np-plan phase <n>` to break a phase into packages. This level decides only what spans multiple
phases (§8.2.16 R5), unless a ruling opens broader scope (*A rescoping round*).

This workflow uses the same two turns as `phase.md`: first the ruling round, then the write-up.

## Turn 1 — the ruling round

Do not commit anything during this turn.

1. Read all of the following sources:
   - `records/plans/current.md`, every row of §8.1, §2.7 and its Versioning NOTE, §3's Release column,
     §8.3, and §8.4;
   - `specification/history/holds-now.yaml` along with the history index for the records, reading
     individual records only where a ruling bears on a later phase;
   - §10's open `OPN-` items and §9's `RSK-` register;
   - the phase plan in flight (especially its *Open decisions*) and the end-of-phase report of the
     last closed phase;
   - every later phase plan or input note under `records/plans/`.
2. Confirm that all version references agree (*Versions agree* in `rulings.md`).
3. Draft the decisions and put them to the author as `rulings.md` says. Ensure each decision
   names the phases it affects, along with each affected phase's deliverable, gate, estimate, and
   release.

## A rescoping round

A round becomes a rescoping round when a ruling opens the project's scope, as §8.2.50 AZ7 does. It
retains the two-turn structure, with three additions in Turn 1:

1. **Read additional sources:** Also read §3's requirements in full, every tool and phase in §8.1,
   OPN-08, the Outcome of the last cleanup package, `docs/project/architecture-survey.md`, and the
   measured cost recorded in the last closed phase's end-of-phase report.
2. **Open scope items:** You may reopen any requirement, tool, phase, or earlier ruling named by the
   opening ruling. Whenever a decision opens one of these, state what is kept, cut, or added, and
   why.
3. **Handle the phase in flight via amendment:** Update the phase in flight only by naming
   `/np-plan amend <n>` as the next step; the project round rules on what remains of the phase, and
   the subsequent amendment plans it.

In Turn 2, also update §3's requirements and §8.1's tools wherever the rulings change them.

## Turn 2 — the write-up

In a single commit titled `docs: re-plan the project (p<number>)`, update all of the following:

- the ruling record, as described in `rulings.md`;
- §8.1's rows, §3's Release column, §2.7's Versioning NOTE, and §8.3 wherever the rulings change
  them;
- every later phase plan or input note affected by the rulings (update the phase in flight only
  through `/np-plan amend`, named as the next step);
- `records/plans/current.md`, updating its stream lines, its "not to be re-decided" entries, and its
  other sections within its *Handoff Rules* (noting which phases run concurrently, up to three at
  most per §8.4.4).

Run the gate, push the branch, and open its PR as described under *Finishing a round* in `rulings.md`, listing
the re-planned phases in the PR body.

Report the updated file paths, the PR, the rulings, the current phase plan, the open decisions and
their owners, and the next step. Then pause as described under *The pause* in `SKILL.md`.
