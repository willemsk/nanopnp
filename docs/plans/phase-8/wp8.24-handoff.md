# WP8.24 hand-off, plan

- **Step:** Plan, reviewed. The main session's fresh-context review on `4387067` reported six findings; this helper
  wrote [the report](../../code_reviews/wp8.24.md) and fixed all six in the plan and VER-114. The PR body is
  updated; its *Fresh-context review* box stays unticked for the main session.
- **Done:** `4f70131` docs: WP8.24 plan draft; `2490a36` docs: WP8.24 implementation plan; this commit,
  `docs: WP8.24 implementation plan, review fixes`.
- **Measured:** The plan after the fixes: 4,733 words against 3,850 at most; 2,492 outside Grounding and
  Implementation details against 1,650; Implementation details 1,305 against 1,100; the In brief 268. The fixes add
  about 460 words, kept under RUL-8.24-1.
- **Decided:** D2's map grips are the ends of the file's last two-point cut (the server keeps no selection), not
  "the one last selected or added"; the others' ends are typed in their forms. A two-point cut is a scene layer
  `cut/<id>`, never a `CutMark`. `plot/data.py` gains `cut_samples` (item 3) and `sweep_lines` and takes
  `pore_window` and `difference_grid` (item 8), so the export imports nothing of `gui`. `_check_group` refuses only
  the new kinds; a line group over a revolution reads as before.
- **Open:** None.
- **Next:** The main session lands this commit, ticks PR #902's *Fresh-context review* box once it has landed, and
  presents the manager's summary for the author's merge of the plan.
