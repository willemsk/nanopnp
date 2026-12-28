# WP0.1151 hand-off

- **Step:** Plan. It is finished, and its fresh-context review is applied: 44 items in eight parts, none started.
- **Done:** One commit, `docs: plan WP0.1151: Tidy the code base before the next phases, review fixes`. The report is
  `docs/code_reviews/wp0.1151.md`: thirteen findings, all fixed.
- **Measured:** `src/nanopnp_dev/` keeps three files over 1,000 lines (1,759, 1,487 and 1,008), and 14 test files are over it.
  Nine of the 31 modules to split log under their own name.
- **Decided:** By the session, under the author's instruction of 28 December 2026 to run autonomously (the ruling record's NOTE):
  the seven TypeScript files are not split in this package, and the user's own library is refused with the lines to edit rather
  than converted. By the plan: the checks of a source file read `src/nanopnp_dev/` too, and the workbench starts with no project
  where the last one is refused.
- **Open:** Nothing blocks. The author may add a part for the seven TypeScript files, which shares no file with parts 2 to 8.
- **Next:** The main session lands this, ticks the pull request's *Fresh-context review* box, makes pull request 1151 ready and
  merges it, as the author allowed. Then `/np-carry wp 0.1151` starts an `np-builder` at item 1:
  1. Read `.claude/skills/np-implement/SKILL.md` and `.claude/workflow/stack.md`, then the plan, with *The checks' settings*.
  2. Set `filterwarnings` in `pyproject.toml` as that section gives it, and run the test files that item 1 names.
  3. Check *The refusals* before items 8 and 9, and *The tools under the checks* before item 12.
