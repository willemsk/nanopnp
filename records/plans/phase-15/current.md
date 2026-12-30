# Phase 15: where the stream stands

**Status: WP15.01 and WP15.02 are merged, and WP15.03, the server's solves, is planned, 30 December 2026.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The third package of Phase 15 is planned. An assistant connected to nanopnp's server will be able to
ask for a solve: a study, its sweep, its mesh check, or a cleaned run solved again. It starts only after your own yes,
in the assistant's program or in the workbench, where a request waits until you answer it. You first set a total time
and a number of solves, and what is spent is remembered. The assistant can also write a notebook that opens chosen runs.
Until this is built, the server reads and changes a project and solves nothing.

**Cost.** About 2 sessions, 6 to 8 agent hours and 14 times you act, with a small design round, against the 3.8 agent
hours that the second package took. Nothing new is installed.

**What could go wrong.** Old requests can gather, and you may approve one whose reason you forgot. An assistant with a
terminal of its own can still run a study without the question, as today. A program can be set to answer the question
for you, which nanopnp cannot see. As before, an assistant can delete studies and stored results, and nothing in nanopnp
brings them back: keep projects in git or a backup.

**Your call.** Will you merge the plan? *Recommendation:* yes, because your three answers stand in it as you gave them.

## Position

- **Phase 15** ([the plan](phase-15-the-agent-interface.md);
  [RUL-P15.1-1 to RUL-P15.1-12](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), `v0.11`.
- **Merged:** [WP15.01](wp15.01-the-project-from-the-command-line.md) (VER-135 to VER-137), as #1195 and #1196, tagged
  `v0.10.0-alpha.4`. [WP15.02](wp15.02-the-skill-and-the-server-that-reads-and-edits.md) (VER-139 to VER-141), as the
  stack #1204 and #1207, tagged `v0.10.0-alpha.5`. [REV-15.02-1](../../project/review/REV-15.02-1.md), a point of older
  code, is open for the phase's close.
- **Planned:** [WP15.03](wp15.03-the-servers-solves.md), the server's solves
  ([RUL-15.03-1 to RUL-15.03-3](../../../specification/history/wp15.03-the-servers-solves.md); VER-143 to VER-146), a
  stack of two parts.
- **Next:** the author's merge of the plan, which its review has corrected, then `/np-implement wp 15.03`.
- **From another stream:** nothing is waited for. Part 2 shares files of the workbench's frame with WP0.1201 and
  WP0.1202, and the later merge rebases. The class of a run (FR-49) is Phase 12's.
- **Waiting on the author:** later, verdicts at two design rounds (WP15.03, WP15.04), and a model service with its key
  before WP15.06.
