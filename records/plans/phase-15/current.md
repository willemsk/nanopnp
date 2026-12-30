# Phase 15: where the stream stands

**Status: WP15.04, the assistant's design round and its workings, is planned and reviewed, 30 December 2026. The build
goes on from the plan's branch, which waits for the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The fourth package of Phase 15 is planned. It builds the workings of an assistant inside the workbench,
off until you switch it on for a project. It reads runs, compares them and changes studies. Undo takes back each edit,
and a deletion or a solve waits for your yes. A run's number is written by nanopnp and linked to that run, and every
other number is marked. The screens come with the fifth package. Drawn pages of how they could look are published for you.

**Cost.** About 2 sessions, 6 to 8 agent hours and 5 times you act. Nothing new is installed.

**What could go wrong.** What you ask in a switched-on project goes to the service that you named, and a list shows all
of it. A small model on your own computer may lose the start of a long conversation. A number spelled out in another
language than English carries no mark.

**Your call.** You asked the sessions to work on their own and to hold the final merge for you. Do you agree with the
seven choices made for you, which the plan lists? *Recommendation:* yes, and look first at two: edits take effect at once,
and conversations stay on your computer until you delete them.

## Position

- **Phase 15** ([the plan](phase-15-the-agent-interface.md);
  [RUL-P15.1-1 to RUL-P15.1-12](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), `v0.11`.
- **Merged:** [WP15.01](wp15.01-the-project-from-the-command-line.md) (VER-135 to VER-137), as #1195 and #1196, tagged
  `v0.10.0-alpha.4`. [WP15.02](wp15.02-the-skill-and-the-server-that-reads-and-edits.md) (VER-139 to VER-141), as the
  stack #1204 and #1207, tagged `v0.10.0-alpha.5`. [WP15.03](wp15.03-the-servers-solves.md)
  ([RUL-15.03-1 to RUL-15.03-5](../../../specification/history/wp15.03-the-servers-solves.md); VER-143 to VER-146), as
  the stack #1213 and #1223, tagged `v0.10.0-alpha.7`.
- **Open items:** [REV-15.03-1](../../project/review/REV-15.03-1.md), the budget judged again after some use, and
  [REV-p1211-1](../../project/review/REV-p1211-1.md), a docstring of the browser tests, both for the phase's close.
  [REV-15.02-1](../../project/review/REV-15.02-1.md) is fixed, by #1211.
- **Planned:** [WP15.04](wp15.04-the-assistants-design-round-and-its-workings.md) (VER-147 to VER-152), a stack of two pull
  requests that stands on the plan's branch until the author merges.
- **Next:** `/np-implement wp 15.04`. The build rebases over pull requests 1222 and 1226.
- **From another stream:** nothing is waited for. The class of a run (FR-49) is Phase 12's.
- **Waiting on the author:** the merges of WP15.04, and a look at its design round's page before them; later a model
  service with its key before WP15.06.
