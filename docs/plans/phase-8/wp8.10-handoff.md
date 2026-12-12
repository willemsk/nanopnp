# WP8.10 hand-off

**Step**: implement, the author's answers to the medium review of the pulled-in REVs' fix
([wp8.10-2](../../code_reviews/wp8.10-2.md)) carried out; its own review at medium effort next (§8.2.56 BF8).

**Done**

- `5ff7999e` fix: list a sweep's points in Runs apart, and keep the queue's places (findings 1 and 2; RUL-8.10-7
  with a pointer in RUL-8.10-6; WB-98, WB-102, VER-108's rulings, D8, the knowledge base, the changelog fragment).
- The commit with this note: docs: WP8.10 hand-off, the review's answers carried out (the review report's outcomes
  for findings 1, 2 and 6; the plan's Outcome).
- PR #835's body updated by the REST API.

**Measured**

- `tests/tier1/test_gui_study_side.py`: 12 passed in 14 s, two new.
- With `NANOPNP_REQUIRE_BROWSER=1` and Chromium 1243 (`NANOPNP_CHROMIUM`): `test_gui_study.py` 17 passed in 55 s;
  `test_gui_frame.py` and `test_gui_screens.py` `-k "queue or study or ver102_p"` 12 passed in 18 s.
- `test_layering.py` and `test_written_architecture.py`: 33 passed.

**Decided**

- The author's "Pick the most long term stale solution" is read as "stable" and recorded as RUL-8.10-7: *Runs*
  lists each sweep point the queue holds as a row of its own, under the header *The sweep's points*, after the
  study's runs, named by its label, uncounted, with its record (in the sweep's folder) once it wrote one; its queue
  line picks that row. A rebuild and a build stay unlisted. The tree's row of Runs keeps the newest of the study's
  own runs.
- A long sweep is not a cost the plan did not foresee: the base listed waiting points flat among the runs, and the
  points now stand in a group of their own.
- VER-108's text is unchanged but its rulings (RUL-8.10-1 to RUL-8.10-7): (j) never said the study's runs alone, and
  no browser step queues a sweep, which would add two solves to the file and points to (h) and (k)'s rows. The side
  test covers the mechanism.
- Finding 6 accepted as is, per the reviewer.

**Open**

None.

**Next**

The main session lands, then starts `np-reviewer` at `effort: medium` with the REVIEW hand-back's prompt, on
`git diff fa55226d..5ff7999e` alone. A ship helper then records that review (`np-ship/wp.md` §4), deletes this note
and waits on CI.
