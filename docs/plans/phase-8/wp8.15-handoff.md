# WP8.15 hand-off, ship: part 3's review

- **Step:** Ship, `np-ship/SKILL.md` §4. Parts 1 (#1049) and 2 (#1050) are reviewed, with their records written and early
  runs green. Part 3 (#1052) waits for its hunt and `np-reviewer`'s pass. Item 14, the card's run, is unticked.
- **Done:** `747b6ff22` `docs: the records of parts 1 and 2's reviews (WP8.15)`, and this note. The bodies of #1049,
  #1050 and #1052 are up to date.
- **Measured:** `uv run pytest -m records` on `747b6ff22`: 14 passed. Early runs: 51521112863 on `bfa0446c5` and
  51522806193 on `8ecfe1705`, green.
- **Decided:** Part 3's marks were taken before the fixes of parts 1 and 2's reviews and not measured again; #1052's
  body says so. Part 3's early run is on `f683d0e66`, which does not hold these records.
- **Open:** The card's second attempt, and the author's marks on the digest (round 4 of `study`). Neither holds the
  reviews.
- **Next:** When `np-reviewer` returns `docs/code_reviews/wp8.15-4.md`, follow `np-ship/SKILL.md` §4's steps 1 to 6,
  starting at any small finding it left. Before step 3 deletes this note, carry what item 14 still needs, the table below,
  into the plan under item 14.

The card's run: `.claude/scripts/gui/colab.sh --workbench <git common dir>/wp8.15/t4`, a `RUN` on part 3's head. Its
small edit, by outcome:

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
