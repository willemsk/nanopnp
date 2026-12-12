# WP8.10 hand-off

**Step**: implement, the two review items the author pulled in after the review (REV-8.10-3, REV-8.10-4), fixed and
recorded; their review at medium effort next (§8.2.56 BF8).

**Done**

- `e6393e47` fix: one count names a run, and a run ended with no record is listed.
- The commit with this note: docs: WP8.10 hand-off, the pulled-in REVs fixed (REV-8.10-3 and REV-8.10-4 `fixed`, the
  plan's Outcome, the review report's dispositions, the phase plan and `phase-8/current.md`).
- PR #835's body (In brief, Identifiers, Specification changes, Deliberately not done, Verification) updated by the
  REST API.

**Measured**

- `tests/tier1/test_gui_study_side.py`: 10 passed in 11 s, two new.
- With `NANOPNP_REQUIRE_BROWSER=1` and Chromium 1243: `test_gui_study.py` 17 passed in 52 s (VER-108 (j) extended);
  `test_gui_frame.py` and `test_gui_screens.py` `-k "queue or study or ver102_p"` 12 passed.
- `test_layering.py` and `test_written_architecture.py`: 33 passed.

**Decided**

- The author's words, "Let's pull in the two open REVs now.", are recorded as RUL-8.10-6, a new row of the package's
  ruling record, with pointers in RUL-8.10-1's and RUL-8.10-5's first cells (`np-plan/rulings.md`: a ruling's text
  stays).
- A run's place orders a run of the queue by when it was queued, its record too once written, so that its number
  does not move when it ends; a record no entry of the queue wrote by its write time.
- A `done` entry whose record is gone is listed as *no record*; one ended `failed` as *failed* with its cause, or
  *stopped* where its cause is `dropped`.

**Open**

None.

**Next**

The main session lands, then starts `np-reviewer` at `effort: medium` with the REVIEW hand-back's prompt, on
`git diff 365be71d..e6393e47` alone. A ship helper then records the review (`np-ship/wp.md` §4), deletes this note
and waits on CI.
