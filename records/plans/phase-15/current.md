# Phase 15: where the stream stands

**Status: WP15.03, the server's solves, is delivered and merged, 30 December 2026, as a stack of two pull requests.
WP15.04 is next and is not yet planned.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The third package of Phase 15 is delivered. An assistant connected to nanopnp's server can ask for a
solve: a study, its sweep, its mesh check, or a cleaned run solved again. It starts only after your own yes, in the
assistant's program or in the workbench, where a request waits until you answer it, in a dialog or in a tab of the bottom
panel. You first set a total time and a number of solves, and what is spent is remembered. The assistant can also write
a notebook that opens chosen runs.

**Cost.** It took 2 sessions, 6.8 agent hours and 12 times you acted, up to the review. The plan expected about 2
sessions, 6 to 8 agent hours and 14 times. Nothing new is installed.

**What could go wrong.** Old requests can gather, and you may approve one whose reason you forgot. An assistant with a
terminal of its own can still run a study without the question, as before. A program can be set to answer the question
for you, which nanopnp cannot see. No real assistant program has been tried with the server yet; the twelve tasks at the
phase's close do that. An assistant can still delete studies and stored results for good: keep projects in git or a
backup.

**Your call.** Shall the fourth package, the assistant's design round and its workings, be planned now?
*Recommendation:* yes, because it is next in the phase and nothing else holds it up.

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
- **Next:** `/np-plan wp 15.04`, the assistant's design round and its workings.
- **From another stream:** nothing is waited for. The class of a run (FR-49) is Phase 12's.
- **Waiting on the author:** verdicts at WP15.04's design round, and later a model service with its key before WP15.06.
