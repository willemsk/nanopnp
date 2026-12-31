# Phase 15: where the stream stands

**Status: WP15.04, the assistant's design round and its workings, is built, 31 December 2026. Its three pull requests
wait for the author's merge, and WP15.05, the assistant's screens, comes next.**
Navigation; `SPECIFICATION.md` governs; an unmerged branch is not shipped. Only Phase 15's packages edit this page
(§8.4.4); its word target is in the *Handoff Rules* of [the streams' page](../current.md).

## In brief

**What changes.** The workings of an assistant inside the workbench are built, and you cannot see them yet. Once the
screens exist and you switch it on for a project, it reads runs, compares them and changes studies. Undo takes back each
edit, and a deletion or a solve waits for your yes. A run's number is written by nanopnp and linked to that run, and every
other number is marked. Drawn pages of how it could look are published for you.

**Cost.** Nothing new is installed. The next package needs your verdicts on its screens.

**What could go wrong.** No real model service has been tried, so the first one may show a difference that the tests
could not. A number spelled out in another language than English carries no mark. The last words of a folder's name can be
sent where you type its path without quotation marks.

**Your call.** The sessions made every choice of this package for you, and the pull requests list them. Do you agree?
*Recommendation:* yes, and look first at two: edits take effect at once, and conversations stay on your computer until you
delete them. Will you look at the drawn pages before the merge? *Recommendation:* yes, because the next package builds
them.

## Position

- **Phase 15** ([the plan](phase-15-the-agent-interface.md);
  [RUL-P15.1-1 to RUL-P15.1-12](../../../specification/history/phase-15.1-the-agent-interface-planned.md)), `v0.11`.
- **Merged:** [WP15.01](wp15.01-the-project-from-the-command-line.md) (VER-135 to VER-137), as #1195 and #1196, tagged
  `v0.10.0-alpha.4`. [WP15.02](wp15.02-the-skill-and-the-server-that-reads-and-edits.md) (VER-139 to VER-141), as the
  stack #1204 and #1207, tagged `v0.10.0-alpha.5`. [WP15.03](wp15.03-the-servers-solves.md)
  ([RUL-15.03-1 to RUL-15.03-5](../../../specification/history/wp15.03-the-servers-solves.md); VER-143 to VER-146), as
  the stack #1213 and #1223, tagged `v0.10.0-alpha.7`.
- **Built, not merged:** [WP15.04](wp15.04-the-assistants-design-round-and-its-workings.md) (VER-147 to VER-152), as the
  stack of its plan #1229, #1241 and part 2.
- **Open items:** [REV-15.03-1](../../project/review/REV-15.03-1.md), the budget judged again after some use,
  [REV-15.04-1](../../project/review/REV-15.04-1.md), number words of other languages,
  [REV-15.04-2](../../project/review/REV-15.04-2.md), a folder's words in a sentence, and
  [REV-p1211-1](../../project/review/REV-p1211-1.md), a docstring of the browser tests, all for the phase's close.
- **Next:** `/np-plan wp 15.05` once the stack has merged. Its entry in the phase plan and the
  [design round's record](../../design/reviews/2026-12-30-assistant.md) say what it starts from.
- **From another stream:** nothing is waited for. The class of a run (FR-49) is Phase 12's.
- **Waiting on the author:** the merge of WP15.04's stack, and a look at its design round's page before it; later a model
  service with its key before WP15.06.
