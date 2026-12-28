# WP0.1151 hand-off

- **Step:** Plan. It is finished and self-checked: `docs/plans/standalone/wp0.1151-tidy-codebase.md`, 44 items in eight parts.
- **Done:** The author's three answers are RUL-0.1151-1 to RUL-0.1151-3, and the main session's three earlier ones
  RUL-0.1151-4 to RUL-0.1151-6 (`specification/history/wp0.1151-tidy-codebase.md`). VER-134 is defined, with its entry in
  Appendix A, and §8.1's NOTE on the order and §8.3's estimate name the package.
- **Measured:** With the four `ignore` entries, about 2,900 tests of 13 Tier 1 folders leave five failures, each a leak of this
  repository's own. Each lane's tests take 28 to 66 s together, `test_gui_answers.py` 33 s more once `uv run just web` has run
  (7 s with `web/node_modules` installed). Every split in *The parts* was checked on the syntax tree for size and circles.
- **Decided:** By the plan: D2, D7, D8 and the lanes. An old case is refused with the lines to change, and an old project with the
  release that opens it.
- **Open:** One question to the author, in the plan's *Your call*: whether the seven TypeScript files over 1,000 lines are split
  too. The question that the author answered had counted Python files alone, while its option said "no file over 1,000 lines
  anywhere". It does not block the build. A yes adds one part, which shares no file with parts 2 to 8.
- **Next:** The main session's fresh-context review of the plan: `code-review` at medium on the head of pull request 1151. A
  reviewer's best use of time is *The parts* (does a range name what its part should hold?), *How each split is made* and the
  items' test files. If it reports findings, a review fixer starts here:
  1. Read `.claude/skills/np-plan/review.md`, then the plan and the ruling record.
  2. Apply the findings, keep the In brief within 275 words, and run *The self-check* of `np-plan/wp.md` on what changed.
  3. Leave the pull request's *Fresh-context review* box to the main session.

  Then the author answers *Your call* and merges, and `/np-carry wp 0.1151` starts at item 1.
