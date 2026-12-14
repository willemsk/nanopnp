# WP8.21 hand-off

**Step:** plan, reviewed: the main session's fresh-context review of the plan at `484ffef` reported fourteen findings
(eight important, six nits); a fresh `np-planner` on Opus 5.5 at high, the author's choice, fixed all fourteen. The
pull request is #862; its body is updated, and its *Fresh-context review* box is left for the main session to tick
once the fixes land.

**Done:**
- `docs: WP8.21 implementation plan, review fixes`: the report `docs/code_reviews/wp8.21.md`; the plan's fixes;
  VER-103 (j), (u), (v) and (x) amended; WB-85, WB-87, WB-111 and WB-112 amended; the Phase 8 entry's empty strip
  reworded; `current.md`; this note.

**Measured:**
- The plan: 3,702 words (cap 3,850); 1,648 outside the Grounding and Implementation details (cap 1,650); the
  Implementation details 1,098 (cap 1,100); the In brief 242 (cap 275).
- `current.md`: 381 words.

**Decided:**
- No finding changed an author's ruling. WB-87's "moved by clicking" now reads "by a click under *Move*", following
  RUL-P8.4-7 (WB-105), which already ruled that a click on empty canvas deselects; RUL-8.07-1 is otherwise unchanged.
- The scales' coordinates and ticks moved from item 1 into WB-111, both to make them normative and to fit the caps.
- The twelve decisions stand. The package spans five views and fifteen ledger lines, and each row settles a different
  view's behaviour (D1 to D10) or the package's verification and lanes (D11, D12); merging rows would hide a choice
  the implementer must not re-decide (§8.2.15 Q1; `np-plan/wp.md`, *The caps*).
- A test's saved file is received through `page.expect_download()`; the gallery gains the read `scales` (a cells
  layer with a bar and a grid layer) and a table cell `a, "b" _^~\{}` for the CSV and LaTeX checks.

**Open:** none.

**Next:** the main session lands, ticks #862's *Fresh-context review* box with the landed head, and puts the plan to
the author for merge; after the merge, `/np-implement wp 8.21` starts at item 1 of
`docs/plans/phase-8/wp8.21-the-shared-views-second-pass.md`.
