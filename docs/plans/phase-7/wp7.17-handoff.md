# WP7.17 hand-off

**Step.** Ship (`/np-ship phase 7`, Sonnet 5.5 at medium): the review is recorded; `phase.md` step 3's remainder
and step 4 are left. PR [757](https://github.com/willemsk/nanopnp/pull/757), a draft.

**Done.**

- `9cf37f49` test: drop tests outside the test scope; `7578e18b` fix: close the review gaps in the comparison with
  the paper and the range check; `1dea3872` docs: code review wp7.17 (reviewer's, pushed; reviewed base `30f05203`,
  head `f7a30a2e`, which matches the PR's Verification plus the land's own commits).
- `docs: WP7.17 review recorded`: the plan's Outcome (cost whole: 4.8 agent hours, 11 touches, 13 sub-agents),
  `phase-7/current.md`'s Next. Report: `docs/code_reviews/wp7.17.md`; 9 of 10 findings fixed.

**Measured.** None new.

**Decided.** Finding 10 (the report's numbers ran on `3b8ca49a`, not the landed tree; the land adds `main`'s keying
change and no solver code) is no row: its check is this ship's run on the head. The drift walk, ledger and VER-91
of the report are rerun there (`phase.md` step 3, "numbers run again on this tree"), and any move beyond the
report's goes in its tables. The author's view of the comparison ("~1% difference is excellent") is in the report.

**Open.** REV-7.17-1 (the histidine, recommendation: Phase 12's VAL-16 reads the trajectory's bonds) and REV-7.17-2
(two speed-up costs over their limit on 24 cores, recommendation: wait for the next package that touches stage 3),
both `open`, for one `ASK` (RUL-P7.1-8).

**Next.** Edit the PR's Verification (the review: report path, 9 fixed and 1 left, base `30f05203`, head
`f7a30a2e`, commits above) and its Deliberately not done. Then `phase.md` step 3's remainder: REV-7.17-1 and -2 as
one `ASK`; `uv run .github/scripts/fold_notes.py 0.8.0`, `CITATION.cff`, `docs/plans/current.md` and
`phase-7/current.md` closed, the package's and the phase plan's Status; the three platforms' `ci.yml` dispatch; QR-07's
whole solve as a `RUN` (and the drift, ledger and VER-91 rerun, by node id, on the head). Delete this note in the
last commit before the PR is marked ready.
