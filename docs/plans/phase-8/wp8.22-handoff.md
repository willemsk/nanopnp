# WP8.22 hand-off, ship

- **Step:** Ship, at section 5 (drive to green). The review is recorded; the author reported "CI has failed".
- **Done:** No new commits this step. The PR is #869, head f9bb1998.
- **Measured:** CI at f9bb1998: `lint`, `documentation`, `tests (tier2)` pass; `tests (tier1)` fails with 1 failed, 2497 passed in 1107.77 s; `CI result` fails because of it.
- **Decided:** The failure is an assertion, not formatting or lint, and is not reran as a flake; it goes to `np-builder` (section 5; BF1).
- **Open:** None.
- **Next:** After `np-builder`'s fix lands, hand back `WAIT` for `pr: 869` on `tests (tier1)` and `CI result`. Resume at `np-ship/wp.md` section 5 when the author says CI has run.

The failing test is `tests/tier1/test_gui_views_map.py` line 647 (the Move-tool click test, the one with `execute(page, "gallery:handles")`): `assert clicked == pytest.approx(_plane(probe, x, y)[1], abs=HUNDREDTH)` gives `-0.73 == -1.0 ± 0.01`.
