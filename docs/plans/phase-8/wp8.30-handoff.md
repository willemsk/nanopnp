# WP8.30 hand-off, implement finished

- **Step:** Implement, finished. All 23 items are ticked, the records are written, and PR #899's body is brought up
  to date. The package is ready for `/np-ship`.
- **Done:**
  - `89aead1 docs: five steady runs pass, the slowest leg's median 639 s (WP8.30 item 23)`
  - `7cc4a20 docs: tick WP8.30 item 23`
  - `5d11921 docs: WP8.30 delivered, the records and position updated`
- **Measured:**
  - Run 50172301117 on `9b8870d`, attempt 5, test step / whole job in seconds: `tests (tier1)` 224/261,
    `tests (tier2)` 204/221, `tests (gui-suites)` 556/630, `tests (gui-frame)` 433/479. Attempts 1 to 4 and the
    medians are in item 23's Outcome.
  - Every attempt passed 2,277, 239, 113 and 169 tests on the four legs.
- **Decided:**
  - `.github/scripts/prose-only.sh` passes `specification/history/*.holds.yaml`, so the hold edit is prose. RUL-P8.5-3's
    hold was set to `the Phase 8 plan's criterion 21` in `89aead1`, and the five runs stand.
  - Every commit after `9e13f44` changes prose alone, so the five runs of `9b8870d` hold for the head this land pushes.
  - The Measured cost line (`usage.py --summary`) is left for `/np-ship` (`np-ship/wp.md` step 5).
- **Open:** None.
- **Next:** The main session lands these commits and starts `/np-ship wp 8.30` on PR #899 (Sonnet 5.5 at medium,
  §8.2.56 BF1). The review must check the two unticked Verification boxes in the PR body: test scope and names (N1),
  and that no test was skipped or loosened. A review fix that changes more than prose restarts the five runs (D10).
