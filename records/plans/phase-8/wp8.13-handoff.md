# WP8.13 hand-off

- **Step:** ship, §5 (drive to green), PR #886. CI on 759cfcc6 was red on `tests (tier1)` only.
- **Done:** `c43a1848` fix: close the review gaps in the footer verdict test's wait (np-builder, VER-102), landed with
  `9e19a02b`. `_verdict` in `tests/tier1/test_gui_frame.py` now waits for the footer note's `data-tone`, because the
  module-scoped `tight` server keeps the previous test's `ok` note and the refused-verdict test could read it before the
  redraw. No assertion weakened, nothing skipped, no sleep.
- **Measured:** the builder reports 81 passed for the whole file under `-n auto --dist loadfile` with the thread
  variables at 1, and 2 passed for the two verdict tests in order.
- **Decided:** The failure was a test race, not a front-end defect, so no rerun was needed. The fix is a small finding
  that gets an `np-reviewer` diff-only review at medium effort and no `REV` row (§8.2.58 BH1).
- **Open:** None for the author.
- **Next:** After the `REVIEW` of `c43a1848`'s diff returns clean (or its fix is landed), hand back `WAIT` for PR #886's
  checks with `land: yes` first, and stop until the author says CI has run.
