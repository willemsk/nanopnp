# Phase 15: where the stream stands

**Status: WP15.01 planned, 29 December 2026; its plan is reviewed and waits for its merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The first package of Phase 15 is planned. It gives a terminal five commands on a project folder:
they list what it holds, read a value, change one, say what a run would build, and run one study, its sweep or its
mesh check, under a time limit that counts everything from the command's start. A run at its limit is stopped within
15 seconds and keeps no result, and a sweep keeps its finished points. Every command that prints a run's numbers ends
with seven lines on how far to trust it, read from the run's own record. A new check fails if nanopnp reaches another
computer unasked. The workbench behaves as before.

**Cost.** About 2 to 3 sessions, 10 agent hours and 13 times you act, as two linked pull requests.

**What could go wrong.** A value changed from a terminal is written at once, outside the workbench's undo. Everyone
who runs a case from a terminal sees seven more lines. The new check sees what Python sends, and not what a compiled
library might send by itself.

**Your call.** The merge of the plan, which you gave to the session that carries the package. *Recommendation:* merge
it, since your three answers are in it.

## Position

- **Phase 15** ([the plan](phase-15-the-agent-interface.md);
  [RUL-P15.1-1 to RUL-P15.1-12](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), `v0.11`.
- **Merged:** none.
- **Planned:** [WP15.01](wp15.01-the-project-from-the-command-line.md), the project from the command line
  ([RUL-15.01-1 to RUL-15.01-3](../../../specification/history/wp15.01-the-project-from-the-command-line.md);
  VER-135 to VER-137). The author delegated its remaining decisions and the merge of its plan on 29 December 2026,
  as the plan's status records.
- **Next:** once the plan's pull request has merged, `/np-implement wp 15.01`, part 1 of 2. The plan's review
  ([the report](../../code_reviews/wp15.01.md)) is fixed.
- **From another stream:** nothing is waited for. The class of a run (FR-49) is Phase 12's, and the trust summary
  shows it once it exists.
- **Waiting on the author:** later, verdicts at two design rounds (WP15.03, WP15.04), and a model service with its key
  before WP15.06.
