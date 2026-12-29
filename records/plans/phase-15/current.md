# Phase 15: where the stream stands

**Status: planned, 29 December 2026; no package started.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** Phase 15 lets an assistant such as Claude Code work on a nanopnp project, and later puts an assistant
inside the workbench. It is planned in six packages: new commands on a project; the skill and a server that reads and
edits; the server's solves; the assistant's design and workings; its screens; and the close.

**Cost.** About 13 sessions, 70 agent hours and 86 times you act.

**What could go wrong.** An outside assistant can delete work, as you chose, and nanopnp cannot bring it back. A solve
always waits for your own yes and stays within a time and a number that you set. Twelve tasks on real models must pass
before the release.

**Your call.** The merge of the plan. Then the plan of the first package, the project from the command line.

## Position

- **Phase 15** ([the plan](phase-15-the-agent-interface.md);
  [RUL-P15.1-1 to RUL-P15.1-12](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), `v0.11`.
- **Merged:** none.
- **Next:** `/np-plan phase 15 review` on the plan's pull request; then, once the author has merged it, `/np-plan wp 15.01`.
- **From another stream:** nothing is waited for. The class of a run (FR-49) is Phase 12's, and the trust summary shows
  it once it exists.
- **Waiting on the author:** later, verdicts at two design rounds (WP15.03, WP15.04), and a model service with its key
  before WP15.06.
