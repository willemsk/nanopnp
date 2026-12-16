# WP8.13 hand-off

- **Step:** ship, §5 (drive to green), PR #886 at head 759cfcc6.
- **Done:** No commits this step. CI read on 759cfcc6: `lint`, `documentation (strict build)`, `tests (tier2)`, `protected paths` and `changes` passed; `tests (tier1)` failed, so `CI result` failed.
- **Measured:** `tests (tier1)`: 1 failed, 2522 passed in 1046.78 s (job 153802321658).
- **Decided:** The failure is a browser test assertion, not formatting or lint, so it goes to `np-builder` (§8.2.56 BF1). It is not a flaky-runner rerun candidate until the builder has judged whether it is a race.
- **Open:** None for the author.
- **Next:** Serve the `WORKER` hand-back for `np-builder`: `tests/tier1/test_gui_frame.py::test_ver102_q_a_refused_verdict_in_the_footer_keeps_its_actions` (line 1707) asserts `tone == "error"` but got `"ok"`. Then land the fix, hand back `WAIT` for PR #886's checks with `land: yes` first, and stop until the author says CI has run.
