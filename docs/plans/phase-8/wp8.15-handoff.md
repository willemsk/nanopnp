# WP8.15 hand-off, implement: item 15, part 3's records

- **Step:** Implement, part 3 of 3, finished but for item 14. Item 14, the card's run, is unticked, with its first attempt
  under it. Part 3's pull request is written for the main session to open on `claude/optimistic-wright-2ey92v-part2`.
- **Done:** `test: the big project measured on the landed page, against the targets it is held to (WP8.15 item 12)` and
  `docs: the records of the performance package (WP8.15 item 15)`, with this note.
- **Measured:** `big`'s map change is over 1 s at the 95th percentile alone (1,063 ms). A second run of the map alone, read
  by read, not kept, gave 1,012 ms and the cause: the read of the marks had begun first (REV-8.15-2).
- **Decided:** `frames.cjs` holds `big` to RUL-8.15-4's three targets, at the median and the 95th percentile, so the map's
  change is a miss with a review item, which D8 asks for. The audit's `met` was worked out again from the run's times.
- **Open:** The marks of the digest, round 4 of `study`, are not collected. The author's account held one other Colab
  session, not this package's, as the first attempt was refused.
- **Next:** `/np-ship wp 8.15`'s reviews, from part 1 up. Then the card's second and last attempt, once the other session may have ended:
  `.claude/scripts/gui/colab.sh --workbench <git common dir>/wp8.15/t4`, a `RUN` on part 3's head. Its small edit, by outcome:

| Place | It measured | It failed again |
|---|---|---|
| `docs/design/audit/` | Add `wp8.15-t4.json` | Nothing |
| The plan: the status line, *Built*, the In brief's cost and *What could go wrong*, item 14 | The numbers; tick 14, its Outcome with both attempts | "Two attempts failed, so the software marks gate alone (D10)"; tick 14 with that |
| The phase plan: criterion 7's Outcome, WP8.15's entry | The drag, the zoom beside the control, and the redraw, each met or missed | "Not measured: both attempts failed" |
| `docs/project/review/REV-258.md` | *The card* gets the numbers and the renderer; `status: fixed`, as RUL-P8.3-7 closes it on the report | *The card* gets the second failure; `status` stays `deferred` |
| `docs/design/workbench.md`, *not yet measured on a graphics card* | The redraw's number | Stays |
| The two notes in `knowledge/07-software-stack/` | `a-browser-on-a-colab-t4.md`: *has not run on a card yet* and *What it costs*; `arrays-sent-once-…md`: *Mol\* beside a map* | *A session refused* |
| `changelog.d/wp8.15.md`, second sentence on | The speeds | "two attempts failed" |
| `docs/plans/phase-8/current.md` | *What could go wrong*, REV-258 off the open list, *Built*, *Next* | *What could go wrong*, *Built*, *Next* |
| Part 3's pull request | In brief, criterion 7's row, *Measured*, *Deliberately not done* | The same, "both attempts failed" |

  A miss of the drag or of the redraw goes to the author with its cause: for the redraw, Mol*'s refinement of its picture
  (the plan, the Outcome under item 2's marks). A zoom over 33 ms is a miss only where the control's is within 33.
