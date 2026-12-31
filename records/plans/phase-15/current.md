# Phase 15: where the stream stands

**Status: WP15.05, the assistant's screens, is planned, 31 December 2026, and its plan waits for the author's merge.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The next package gives you the assistant in the workbench. A button in the title bar opens a column
beside the views, where you ask about the project. It is off until you name a model service and switch it on for the
project. It reads runs, compares them and changes studies. Undo takes back each edit, and a deletion or a solve waits for
your press. A run's number leads to its run, and every other number is marked.

**Cost.** About 2 sessions, 5 to 7 agent hours and 10 times you act. Nothing new is installed, and your model service may
bill you.

**What could go wrong.** No real model service has been asked yet, so the assistant is called a preview until its trial
has passed. An older version of the program cannot open a project that was saved with the column open. A number spelled
out in another language than English carries no mark.

**Your call.** Will you merge the plan? *Recommendation:* yes, because you mark a picture of every screen before the
package ships. Which model service will the trial after it use? *Recommendation:* the one that you would use yourself.

## Position

- **Phase 15** ([the plan](phase-15-the-agent-interface.md);
  [RUL-P15.1-1 to RUL-P15.1-12](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), `v0.11`.
- **Merged:** [WP15.01](wp15.01-the-project-from-the-command-line.md) (VER-135 to VER-137), as #1195 and #1196, tagged
  `v0.10.0-alpha.4`. [WP15.02](wp15.02-the-skill-and-the-server-that-reads-and-edits.md) (VER-139 to VER-141), as the
  stack #1204 and #1207, tagged `v0.10.0-alpha.5`. [WP15.03](wp15.03-the-servers-solves.md)
  ([RUL-15.03-1 to RUL-15.03-5](../../../specification/history/wp15.03-the-servers-solves.md); VER-143 to VER-146), as
  the stack #1213 and #1223, tagged `v0.10.0-alpha.7`. [WP15.04](wp15.04-the-assistants-design-round-and-its-workings.md)
  (VER-147 to VER-152), as the stack of its plan #1229, #1241 and #1243, tagged `v0.10.0-alpha.10`.
- **Open items:** [REV-15.03-1](../../project/review/REV-15.03-1.md), the budget judged again after some use,
  [REV-15.04-1](../../project/review/REV-15.04-1.md), number words of other languages,
  [REV-15.04-2](../../project/review/REV-15.04-2.md), a folder's words in a sentence, and
  [REV-p1211-1](../../project/review/REV-p1211-1.md), a docstring of the browser tests, all for the phase's close.
- **Next:** `/np-implement wp 15.05`, once [the plan](wp15.05-the-assistants-screens.md) (VER-153;
  [RUL-15.05-1 to RUL-15.05-6](../../../specification/history/wp15.05-the-assistants-screens.md)) has merged. It has had
  its review ([the report](../../code_reviews/wp15.05.md)).
- **From another stream:** nothing is waited for. The class of a run (FR-49) is Phase 12's.
- **Waiting on the author:** the merge of WP15.05's plan, and marks on its built screens; later a model service with its
  key, before WP15.06.
