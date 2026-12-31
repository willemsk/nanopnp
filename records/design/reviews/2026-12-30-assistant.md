# The assistant in the workbench: the session's verdicts

The eight boards of WP15.04's item 1 ([drawn, not built](../concepts/assistant/index.html)), published as eight `feel`
cards ([the round](../assistant/round-1/picks.json)) as round 1 of the digest `assistant`, on a private page with the
`verdicts` collection, at `https://claude.ai/artifact/SBrc96v7M6CaD1RdtUQo3Q`.

**Whose verdicts these are.** The author wrote in the main session on 30 December 2026: "Work fully autonomously on this
workpackage, including implementation. Hold the final merge for me." Each verdict below is **the session's own under that
delegation**, after the `gui-reviewer`'s report, and is no ruling and no mark of the author's. The author can overturn any
of them on the page or before the merge. No `WB-` row rests on them yet: WP15.05 adds the rows and builds the screens.

## The verdicts

| Card | Verdict | Reason | What would change it |
|---|---|---|---|
| `place-column`, the column | prefer | A linked number, an edit and the view that they talk about are in sight together, and the assistant stays through a change of suite | A trial in which the views are too narrow to work in beside it |
| `place-view`, a view | reject | It hides the case or the map that it talks about, and it has to be opened again in each suite, because a layout belongs to a suite (WB-13) | A wish for long texts more than for the view beside them |
| `place-tab`, a tab of the panel | reject | About 175 px of height are left for the talk, so the question and most numbers scroll away, and the queue is hidden just after a solve is approved | A panel that takes most of the window |
| `column-plot`, over a plot | keep | At 1280 px the views keep about 712 px with the properties folded, and at 1440 px about 642 px with them open | As for the column |
| `conversation` | keep | What is done says *Changed*, what waits says *Waits for you*, and a linked and a marked number differ without colour | The first users who take a marked number for a result |
| `switch` | keep | It names the whole address, where the key comes from, what is sent, what is kept and that the service may bill | A user who is surprised by what was sent |
| `sent` | keep | Each message is there in order and whole, and *Copy* gives the exact text | Nobody reading the raw text: a plainer reading would then come first |
| `stopped` | keep | Each case says what happened and gives the next step | A case that the build finds and the board lacks |

## The author's marks

Read on 31 December 2026, at the end of WP15.04's build: the page held no mark of the author's, so no card was marked
by then.

**Read again on 31 December 2026, at WP15.05's plan: the author has marked all eight cards,** between 06:29 and 06:33
UTC. Each mark agrees with the session's verdict above, and none has a note or a pin. The page has no comment.

| Card | The author's mark |
|---|---|
| `place-column` | prefer |
| `place-tab` | reject |
| `place-view` | reject |
| `column-plot` | keep |
| `conversation` | keep |
| `switch` | keep |
| `sent` | keep |
| `stopped` | keep |

So the `WB-` rows that WP15.05 adds rest on the author's marks, and no longer on the delegation.

## What WP15.05 builds from it

- **The column.** It is folded until the user opens it with the button *Assistant* in the title bar, by the menu *View* or
  by a command, and its state and its width are saved. It opens at 328 px (316 px since the author's
  RUL-15.05-6, at WP15.05's plan). The dock puts two views side by side only from
  640 px (`web/src/frame/selecting.ts`, `BESIDE_MIN_PX`), which this width keeps at 1280 and 1440 px. Under about 1360 px,
  it folds the properties as it opens and leaves the tree at 188 px. Measure all of this in the built frame.
- **Folded.** A dot on the button and *1 request* in the status line say that something waits. While the card of a request
  is in sight, its notice is held back, so that one request is not told of four times.
- **The words.** The view of what was sent is *Sent data* and its link *Sent data (5)*, because *Requests* already names
  the solves that wait (WB-164). An action has its plain name, with the raw one after it in *Sent data* alone. A key is
  *Held until the workbench stops*, everywhere.
- **Before the switch.** The page says all that the board says, with the bill beside the button, where it stays in sight.
  The board's 32,000 tokens for a model's context are the session's estimate: the instructions and forms take about 6,000,
  and the longest answer, of 60,000 characters, up to about 20,000. The twelve tasks of WP15.06 test it.
- **The boxes** of the service have no reset button, because no default stands behind them, as for the budget's (WB-164).
- **While an answer is awaited,** the next question can be written, and *Stop* stands in the place of *Send*.
- **Left open:** whether *Compared the runs of …* links to that comparison in Analysis.

## The review of the drawings

The `gui-reviewer` read the first drawing (`9923c608a`): 2 blocking findings, 13 major, 14 minor and 8 doubts. Each was
checked against the code, and all were taken, these in another form:

- **A changed number** (finding 11) carries *changed since* and no present value, as proposed.
- **The missing states** (3, 7 and 15) stand on a board of their own, and not in a fourth column, which would be narrower
  than the assistant's. The columns of each board now have its true width.
- **The deletion** (4) and the solve are drawn one after the other, because a deletion holds the turn.
- **A reset button** (23) is recorded above as an exception.

The check found two faults that the report had not. The first drawing refused a reservoir of 0 nm, while the program
writes such a value and lists a problem, so the card says *1 problem* and keeps *Undo*. And it showed a time for a run at
80 mV that would solve nothing, because the project holds that solve already, so the boards now use 75 mV.

The doubts, where they are not answered above:

- **A forecast after *Undo*:** the workbench works a waiting request out again when its study changes, and refuses a yes
  to an older forecast (`Requests.approve`).
- ***Delete*** is drawn outlined in red, as `.np-Danger` is. The built question before a deletion fills its button.
- **The empty list of target sizes** covers the drawn links, some of which were too low in the second drawing and were
  enlarged. The drawn buttons are not measured; their style makes them 26 px high and at least 24 px wide.

What the round changed in the server's side stands in [the plan](../../plans/phase-15/wp15.04-the-assistants-design-round-and-its-workings.md)
at its items, marked *(round)*.
