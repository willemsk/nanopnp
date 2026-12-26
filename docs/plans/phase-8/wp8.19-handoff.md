# WP8.19 hand-off, plan

- **Step:** Plan, reviewed and fixed. The plan: [`wp8.19-the-close.md`](wp8.19-the-close.md); its rulings:
  [RUL-8.19-1 to RUL-8.19-8](../../../specification/history/wp8.19-the-close.md); its review:
  [`wp8.19.md`](../../code_reviews/wp8.19.md).
- **Done:** `a1b3f1e` docs: WP8.19 implementation plan; this commit, docs: WP8.19 implementation plan, review fixes.
- **Measured:** 23 findings, 16 important and 7 nits, all confirmed and all fixed; none opened a review item or a
  question. The plan is about 13,700 words against a target of 3,500; the review's report gives the reason. Part 1's
  lanes: serial 1,120 min, in lanes 745 min.
- **Decided:** Every answer of the author's is in the ruling record, their later word on OPM's interface among them
  (RUL-8.19-8). Two things no record holds:
  - Two of the rounds' questions said "you ruled" of a choice that an earlier plan decided and told the author
    (the fetch of the entry as deposited, WP8.14; the history's 1,000 steps, WP8.22). The record says so.
  - Coverage and the frame's definition of OPM rest on a researcher's quoted passages alone; the grounding of D11
    marks which facts were read.
- **Open:** Nothing blocks the build. It asks the author three things, each drafted in the plan's *Implementation
  details*: Prepare's default for a file from OPM (item 24), the verdict on three drawn screens (item 38), and word
  that their other Colab session has ended (item 50). A fourth arises only if force runs on four threads drift past
  `1e-6` (item 27).
- **Next:** The main session lands this commit, ticks the pull request's *Fresh-context review* box and marks it
  ready; the author merges it. After the merge, `/np-implement` starts at item 1 on part 1's branch
  (`.claude/workflow/stack.md`, rule 2). What the builder should know first:
  - Not run: VER-121 (j) on Lumino's patch. It was made and applied on the published package in a folder outside the
    checkout; item 29 keeps the repair in `dock.ts` where the test fails on the patch alone.
  - REV-p973-1's leads 3 to 15 are grounded by two surveys' reports and the item's own lines, not by the
    planner's reading of each; every one is first shown by a test or a run before it is fixed, and one that does
    not show is recorded and left.
  - Part 1 holds 28 items, 20 fixes among them. If its review proves too large, `stack.md` lets a further part be
    proposed.
  - `.claude/scripts/` has no tests, so items 43 to 46 are done "when the code and review say so".
