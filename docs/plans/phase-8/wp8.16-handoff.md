# WP8.16: hand-off

**Step:** Implement, finished. Every item is ticked. Part 4's pull request is written and waits to be opened, and the
review awaits `/np-ship`.

**Done:**

- `3a098a6` fix: a difference of two runs is always centred on zero (item 28)
- `docs: WP8.16 delivered` (item 28's tick): the plan's summary, the phase plan's entry, the position page, the measures and
  this note

**Measured:**

- On `3a098a6`: Analysis's ten states of the chunks `analysis-0` and `analysis-2`, *comparison* and *relative* among them:
  K1 20 runs, K2 and `cut` 40 each, `words` 10, none failing, no page error. The keys were not measured again.
- Tests on `3a098a6`'s code: 202 passed in `test_gui_scenes.py`, `test_gui_analysis_side.py` and `test_project_exports.py`.
  The static Tier 1 checks: 38 passed. The `records` tests: 14 passed. `just docs` passed.
- The digest's example, the charged tube's difference of potential over two biases, runs from −98.67 to 98.67 mV.

**Decided:**

- The author's mark is RUL-8.16-16, and the digest's record is `docs/design/reviews/2026-12-24-polish.md`. No round 2 was
  built, because the card's hint said what the mark would do.
- A typed range that does not cross zero is drawn in viridis in a saved figure too, as the map draws it. The figure drew it
  in the diverging colours before.
- No recorded answer draws a difference, so none was recorded again.

**Open:** Facts, no ruling:

- **A sign's colour.** On every map a positive value is blue by default in the workbench and red in a saved figure, and so in
  *Copy Python*'s and the notebook's. It is older than this package. REV-p973-1 says that it needs the author's choice, so
  it was left; WB-39 records the author's "Everywhere, and choosable" for blue as positive.
- REV-8.15-2 (WP8.19's), REV-8.16-2 (Phase 8's), REV-8.16-3 (a chore's) and REV-8.16-4, on customising plots (the author's,
  with no package).
- `pdflatex` is not installed, so no table copied as LaTeX was compiled.
- REV-p1058-1's comparison of cost and findings is the ship's.
- Part 4 lies behind `main`, as the whole stack does. `stack.md` (*Updating the stack*) says how it is brought up.

**Next:**

1. The main session lands, opens part 4 as a draft from `np-pr-title`, `np-pr.md` and `np-pr-base` in the common git
   directory, links it to #1062, #1064 and #1067, puts its number in the four chains and runs the link check
   (`.claude/workflow/stack.md`).
2. `/np-ship wp 8.16` takes part 4's review: the hunt's findings on `01d988c` go to `np-reviewer` with the commits after it,
   against the head of `claude/happy-thompson-86we2s-part3`.

A later fix of the page or the server is measured by `bash "$(git rev-parse --git-common-dir)/wp8.16/audit26.sh"
<chunks>`, such as `molecular-2,study-keys`, on a clean tree.

How to work, learned here:

- For `tests/gui/` set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell` and `NANOPNP_REQUIRE_BROWSER=1`, or a
  run that skips all reads as a pass. For the kit set `/opt/pw-browsers/chromium` with `NODE_PATH=$(npm root -g)`.
- Record answers with `OMP_NUM_THREADS` and its like unset, and put back each file whose words did not change; but keep
  `gallery/solved` and `analysis/solved` whole or not at all.
- Commit in a call of its own, after `uv run ruff check .`: the hook refuses the whole call.
