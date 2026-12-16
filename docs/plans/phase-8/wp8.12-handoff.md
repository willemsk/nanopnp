# WP8.12 hand-off

- **Step:** implement. The plan is amended in flight a second time at the ship: items 20 to 26 open, items 1 to 19
  built and ticked. PR 876 stays open; its CI at `accbe84` reflects the head before this amendment.
- **Done:** this commit, `docs: amend the WP8.12 plan — four review items pulled in at the ship` (the plan's D19 to
  D23 and items 20 to 26; RUL-8.12-12 to RUL-8.12-16 with their holds, RUL-8.12-11 superseded; the Phase 8 plan's
  entry and its record; `current.md` back in flight).
- **Measured:** the plan is 8,708 words against the cap's 3,850, inherited from items 1 to 19 and the first
  amendment; the position page is 481 words of its 500.
- **Decided:** the author's answers, verbatim: REV-8.12-5 "Pull it into this PR"; REV-8.12-6 "Pull it into this PR";
  REV-8.12-3 "Pull it into this PR"; REV-8.12-4's rest "Pull REV-8.12-4's minus and labels in now"; REV-8.12-7 not
  pulled in. Decided by the plan: the reader prefers the project's own run of a member's place (D19); a file's held
  entry `shown` is renamed too (D20); the step names' table (D21); the host sends U+2212 as U+002D (D22); a record's
  keys in *Quantities* stay WP8.16's (D23); no digest for items 20 to 23.
- **Open:** none.
- **Next:** `np-builder` builds item 20 of `docs/plans/phase-8/wp8.12-the-tree-of-results.md` (D19, *Item 20* in
  *Implementation details*), then items 21 to 23, each with its tests, then the checkpoint (item 24), the records
  (item 25) and the pull-ins' review (item 26); after them, the ship's records step runs again (`/np-ship wp 8.12`),
  marking the plan, the Phase 8 plan and `current.md` delivered.
