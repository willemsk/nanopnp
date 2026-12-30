# Phase 15: where the stream stands

**Status: WP15.02 is planned and its plan reviewed, 30 December 2026, and the plan waits for your merge; WP15.01 is merged.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The second package of Phase 15 is planned. An assistant gets two ways into a project. A skill
teaches it nanopnp's terminal commands, and one command copies that skill to where your assistant program looks. A new
server, started for one project folder, lets a program such as Claude Code read the project, compare runs, say what a
run would build, and change it through about sixty actions, deletions and exports to any folder among them. It
starts no solve and downloads nothing. Every action leaves a line in a record inside the project, which an exported
copy carries.

**Cost.** About 3 sessions, 15 to 17 agent hours and 12 times you act, as two linked pull requests. The server needs
one optional package, which installs about 28 others. WP15.01 took 1 session, 5.0 agent hours and 4 times you acted.

**What could go wrong.** An assistant can delete studies, models and stored results, and nothing in nanopnp brings
them back: keep projects in git or a backup. Through an export it can overwrite any file that you can write, and it
can change the library that all your projects share. A long list of actions makes a wrong choice more likely.
Whoever receives an exported project reads what the assistant did.

**Your call.** Will you merge the plan of the second package? *Recommendation:* yes, because your three answers stand
in it as you gave them. Six project calls are left out, each for a stated reason.

## Position

- **Phase 15** ([the plan](phase-15-the-agent-interface.md);
  [RUL-P15.1-1 to RUL-P15.1-12](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), `v0.11`.
- **Merged:** [WP15.01](wp15.01-the-project-from-the-command-line.md), the project from the command line
  (VER-135 to VER-137), as #1195 and #1196, tagged `v0.10.0-alpha.4`, with nothing left open.
- **Planned:** [WP15.02](wp15.02-the-skill-and-the-server-that-reads-and-edits.md), the skill and the server that
  reads and edits
  ([RUL-15.02-1 to RUL-15.02-3](../../../specification/history/wp15.02-the-skill-and-the-server-that-reads-and-edits.md);
  VER-139 to VER-141), a stack of two parts, built serially. Its review is [wp15.02](../../code_reviews/wp15.02.md),
  which leaves [REV-15.02-1](../../project/review/REV-15.02-1.md) open, a point of older code.
- **Next:** your merge of the plan's pull request, then `/np-implement wp 15.02`.
- **From another stream:** nothing is waited for. Phase 12's packages number their VER items from the same count:
  WP12.01's open plan claims VER-138, so this plan starts at VER-139, and a later clash is renumbered at the merge.
  The class of a run (FR-49) is Phase 12's, and the trust summary shows it once it exists.
- **Waiting on the author:** the merge of WP15.02's plan; later, verdicts at two design rounds (WP15.03, WP15.04), and
  a model service with its key before WP15.06.
