# Phase 15: where the stream stands

**Status: WP15.01 built, 30 December 2026, as a stack of two pull requests; its second part awaits its review.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The first package of Phase 15 is built. A terminal has five commands on a project folder: they list
what it holds, read a value, change one, say what a run would build, and run one study, its sweep or its mesh check,
under a time limit that counts everything from the command's start. A run at its limit is stopped within 15 seconds and
keeps no result, and a sweep keeps its finished points. Every command that prints a run's numbers ends with seven lines
on how far to trust it, read from the run's own record. A new check fails if nanopnp reaches another computer unasked.
The workbench behaves as before.

**Cost.** The plan expects 2 to 3 sessions, 10 agent hours and 13 times you act, as two linked pull requests.

**What could go wrong.** A value changed from a terminal is written at once, outside the workbench's undo. Everyone
who runs a case from a terminal sees seven more lines. The new check sees what Python sends, and not what a compiled
library might send by itself.

A deleted study keeps its mesh check, as it keeps its runs, until you ask for the clean-up of deleted studies.

**Your call.** The merge of the two pull requests, once both are reviewed. *Recommendation:* merge the top one, which
brings in both.

## Position

- **Phase 15** ([the plan](phase-15-the-agent-interface.md);
  [RUL-P15.1-1 to RUL-P15.1-12](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), `v0.11`.
- **Merged:** none.
- **Built:** [WP15.01](wp15.01-the-project-from-the-command-line.md), the project from the command line
  ([RUL-15.01-1 to RUL-15.01-3](../../../specification/history/wp15.01-the-project-from-the-command-line.md);
  VER-135 to VER-137), its items 1 to 16. The review of part 1 (#1195) is closed: 13 of its findings were fixed there, and
  the two that it left open are items 15 and 16 of part 2 (#1196). The author delegated its remaining decisions on 29 December 2026, as the plan's status records;
  the merge of its own pull requests stays the author's.
- **Next:** `/np-ship wp 15.01`. Once the author has merged the stack, `/np-plan wp 15.02`, the skill and the server
  that reads and edits.
- **From another stream:** nothing is waited for. The class of a run (FR-49) is Phase 12's, and the trust summary
  shows it once it exists.
- **Waiting on the author:** later, verdicts at two design rounds (WP15.03, WP15.04), and a model service with its key
  before WP15.06.
