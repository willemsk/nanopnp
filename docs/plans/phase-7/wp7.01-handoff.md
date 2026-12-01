# WP7.01 hand-off

**Step.** Plan, third helper of three: the plan is finished, its self-check run, and its pull request, #682, is
open and waits for the author's merge.

**Done.**

- `e1b8aab` docs: WP7.01 implementation plan: [the plan](wp7.01-python-312-ci-and-dependencies.md);
  RUL-7.01-4 in [the record](../../../specification/history/wp7.01-python-312-ci-and-dependencies.md); VER-62,
  VER-80, §8.1, §2.7 and §8.4.4 amended; the Phase 7 plan's WP7.01 entry, with a new `phase-7-record.md`.
- This commit, `docs: WP7.01 hand-off, plan`.

**Measured.**

- The plan: 3,818 words; 1,650 outside its Grounding and Implementation details; 870 in Implementation details;
  an In brief of 275.
- `uv run just docs` on this tree: 22 s, passes.
- `tests/tier2/test_examples_01_quickstart.py` with `-rP --log-level=INFO -n 2`: 20 s, 10 passed, `example-01`
  at a drift of 1.650 × 10⁻¹³.

**Decided.**

- The author's answer to the question asked again: "Re-record within 0.1 % (Recommended)". It is RUL-7.01-4.
- The self-check moved three points of the draft, each now in the plan: `nearest_solid_permittivity` reads `np`
  for its triangles-only guard alone; the benchmarks of D5's third condition are twelve files, all in the push
  gate; the fold as it stands refuses two meshes over 10⁻⁴ apart, so the fold gains `--update` (item 5).
- The draft's nine items are ten: Pint, the tools and the runtime are one item of three commits, and the fold is
  an item of its own.
- The pull request's body has no cost line: a helper runs no `usage.py`.

**Open.** None.

**Next.** The author merges #682. Then `/np-implement wp 7.01`: read `.claude/workflow/helper.md` and
`.claude/skills/np-implement/SKILL.md`. This branch then holds the merged plan's commits, so restart it,
`git fetch origin main && git checkout -B ccr-3f423304-8mjwu2 origin/main`, and hand its first commit back with
`land: lease <the sha last pushed>` (`.claude/workflow/core.md`, *The package's PR and branch*). Start at item 1
of the plan.
