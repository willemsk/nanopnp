# WP8.12 hand-off, item 17 checkpoint

- **Step:** Implement. Items 1 to 17 are done and ticked; item 18 (the records) is next, then item 19 (the
  verdicts). Opus 5.5 at high.
- **Done:**
  - `cdb733f` test: the moved project's test restores its own fields, whatever ran first (WP8.12 item 14).
  - `9e8b493` docs: tick WP8.12 item 17.
  - this note's commit.
- **Measured:** `tests/tier1/test_project_results.py` in its own order with the reader's fix reverted: 1 failed
  (the moved project's test), 23 passed; with the fix, it and `test_project.py` 38 passed under
  `OMP_NUM_THREADS=1`. VER-88, VER-61 and VER-45's static checks, 38 passed.
- **Decided:**
  - The moved project's test passed without its fix in the module's order because `post/export.py` keeps the last
    two restored fields in `_RESTORED_FIELDS` by the solve's hash, and an earlier test restored the same solve. The
    `copied_in` fixture now sets that store empty (`monkeypatch`) after the move. A small finding, fixed; no REV.
  - `test_project.py::test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record` fails on this host
    without `OMP_NUM_THREADS=1` (drift 9.1e-6 relative); that is REV-p855-1, open and owned elsewhere. The gate sets
    one thread and it passes there.
  - Carried from items 13 to 16 for item 18's records: a refused table write logs the browser's own
    "Failed to load resource ... 422" console line, as every refused write does; VER-112 (i)'s no-console-error check
    does not reach it. No separate render was taken for items 15 and 16; item 13's Probes tab was rendered.
  - The author said not to wait for their verdicts on the digest before the review and the PR: the review and the
    PR go ahead, and the verdicts (item 19) are served afterwards.
- **Open:** None.
- **Next:** The main session lands these commits, then the next helper runs item 18, the records, starting from
  `grep -n "Item 18" docs/plans/phase-8/wp8.12-the-tree-of-results.md`: `changelog.d/wp8.12.md`,
  `docs/guide/workbench.md`, REV-267, REV-268, REV-275 and REV-7.18-1, the ledger, Appendix A and the digest, each
  over items 13 to 16 too; and update the stale position page `docs/plans/phase-8/current.md` (it still says the
  plan awaits its merge) as `.claude/skills/np-implement/finish.md`, *Keeping the record straight*, says. Then the
  PR (`np-pr-title` and `np-pr.md` under `$(git rev-parse --git-common-dir)`) and the review, before item 19.
