# Phase 7: where the stream stands

**Status: in progress, from 1 December 2026; WP7.01 merged, WP7.02 built and waiting for its review.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 7's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The second package is built. Every refusal the program makes now belongs to one family of errors
and is no longer one of Python's general kinds, as you ruled: a script catches the family. Each error carries the
values of the case file it is about and the file it read as data, and the workbench finds the field to correct from
that data, no longer from the sentence. Some 330 refusals that exited as unexpected failures now exit as a refused
case or a failed check. No sentence is reworded yet; a later package does that.

**Cost.** The review and the continuous checks remain, then your merge.

**What could go wrong.** A catch inside the program that was not moved could let a handled refusal stop a command
or a screen; every catch was read in eight groups, and the tests that provoke refusals passed after the change. No
stored number can move.

**Your call.** None now: merge the package's pull request once its review is done.

## Position

- **Phase 7 in flight** ([the plan](phase-7-library-foundations.md);
  [the rulings](../../../specification/history/phase-7.1-phase-6-exit-and-phase-7-decisions.md), RUL-P7.1-1 to
  RUL-P7.1-9), `v0.8`: WP7.01 to WP7.16 and the close, WP7.17, each carried.
- **WP7.01 is merged** ([its plan](wp7.01-python-312-ci-and-dependencies.md)), `v0.8.0-alpha.1`. Its macOS and
  Windows legs run nightly after the merge (RUL-7.01-6); WP7.02's ship reads the first night's result.
- **WP7.02, the error base, is built** ([its plan](wp7.02-the-error-base.md);
  [the rulings](../../../specification/history/wp7.02-the-error-base.md), RUL-7.02-1 and RUL-7.02-2), its pull
  request open; IF-02's exit-code NOTE, VER-32 and VER-70 amended, VER-88 born; REV-254 and REV-242 fixed in part.
- **Next:** `/np-ship wp 7.02` on Sonnet 5.5 at medium effort, which under `/np-carry` is its ship step; it reads
  the first night's macOS and Windows legs of WP7.01. **By scope after it:** `/np-plan wp 7.03`, the run record and
  the quantity catalogue.
- **Waiting on the author, later:** the boundary conditions of unequal reservoirs (WP7.10's plan); AM2's meaning
  (WP7.09's plan); a pore shape's interface (WP7.08's plan); the paper's figure data (the close).
