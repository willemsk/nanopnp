# WP8.12 hand-off, item 12 done

- **Step:** Implement. Item 12 is done and ticked, and every mark in `docs/design/audit/wp8.12.json` is met. Item 13
  is next. Opus 5.5 at high.
- **Done:**
  - `de8c3a2` to `c7f1254`: np-reviewer's K4 walk, its six fixes and `wp8.12-criteria.md`, taken onto the branch.
  - `3e608e4` test: VER-112 (j)'s comparison waits for its drawing's views (WP8.12 item 12). The commit also adds
    `marks.K4`, K4's six `faults_fixed` and the walk to `about`, and the plan's item 12 outcome.
  - `4c8e9ca` docs: tick WP8.12 item 12, the measures
  - this note's commit.
- **Measured:**
  - K4: 55 criteria, with 38 passing, 0 failing and 17 not applicable. Level A has 21, 0 and 10, and level AA has
    17, 0 and 7. Six faults were fixed, the last at `93fc812`.
  - K1 and K2 were run again at `c7f1254` over all 12 states, because the fixes reach every state. K1 had 0 of 24
    runs failing, K2 had 0 of 48, and there were no page errors.
  - VER-112 (j), run with `test_gui_plugins.py`: the walk saw 2 of 5 runs fail. A first attempt that only waited for
    the drawing's views still failed in 3 of 6 runs. The committed fix passed in 6 of 6.
- **Decided:**
  - The flaky test was a race in the test, not a criterion fault. The test saw the written `draws` in the file, then
    reset the layout and selected the group again before the plugin's topic-driven read of the tree held the new
    choice, so the old drawing's views opened. Because of WB-117, the open view is not corrected afterwards. The test
    now loops (`_reopened`): it resets the layout, selects the group and checks that the chosen drawing's views are
    open, waiting up to 5 s for side by side's second view. The product behaviour is left as it is, because WB-117's
    redraw is the author's call.
  - The walk's other three findings go to the author with item 13's digest: WB-117's missing redraw, a picked point
    that shows its run with no feedback, and the single undo-step name "Change of the results". The recommendations
    are in `wp8.12-criteria.md`.
  - K3, K11, C1 to C3 and P3 stand at `52616e6` and were not measured again.
- **Open:** None.
- **Next:** A fresh helper starts item 13 of `docs/plans/phase-8/wp8.12-the-tree-of-results.md`: `changelog.d/wp8.12.md`,
  `docs/guide/workbench.md`, `docs/project/review/` (REV-267, REV-268, REV-275 and REV-7.18-1 set by what was
  built), the ledger's lines in `docs/plans/phase-8/audit-ledger.md`, Appendix A, and the digest through
  `/np-gui publish` (hand back `PUBLISH` at its steps 7 and 8). Its first action is to read the plan's D12 and D13
  and the item 13 paragraph (`grep -n "Item 13" docs/plans/phase-8/wp8.12-the-tree-of-results.md`).
