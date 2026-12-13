# WP8.11 hand-off

**Step.** Implement, done: items 1 to 6 are ticked, and the build is complete. The pull request's title and body are
written to `np-pr-title` and `np-pr.md` under the git common directory, for the main session to open after the land.
Built by an Opus 5.5 helper at high effort.

**Done.**

- `133732dd` feat: the project's results file, its models, reader and writer (item 1); `b6f47ca3` tick.
- `e84f4b68` feat: Project.results reads and writes the results file (item 2); `9d4b53e0` tick.
- `03d858d0` feat: a project's comparisons move into its results at their first read (item 3); `c7ffeaf8` tick.
- `8394b65c` feat: the results file's definitions, checked and evaluated over a run (item 4); `ce89cb3c` tick.
- `0b6125ee` docs: the results file's records (item 5); `a4423c89` tick; then the checkpoint's tick and this note.

**Measured.**

- `tests/tier1/test_project_results.py`: 6 tests pass in about 2 s, including the fixture's two solves.
- `tests/tier1/test_gui_screens.py` (`ci`, `NANOPNP_REQUIRE_BROWSER=1`,
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`): 153 passed in 213 s with `-n 4 --dist load`.
- `tests/tier1/test_project.py::test_fr32_qr08_a_run_cleaned_from_the_store_is_rebuilt_to_its_record` fails with
  threaded BLAS (a drift of 2.0 × 10⁻⁵ to 3.5 × 10⁻⁵ relative in `route_agreement.relative_difference`, about
  2 × 10⁻¹⁰) on the base `5f6fb777` as well, and passes with `OMP_NUM_THREADS=1`, which the gate and CI set.

**Decided.** What no record holds beyond the plan, its Outcome and §5.3.5:

- `write` checks the file held without moving the comparisons (the plan's Outcome on item 2).
- `set_definition` raises `ProjectError`, not `DefinitionError`, carrying the refusal's words.
- In `definitions(run)`, a definition whose reads include a refused one is a problem at its own name, with the refused
  definition's message.
- A comparison's stem that would exceed the item names' 64 characters as `<stem>-2` stays a file, as a refused one.
- `cli/reference.py` lists `nanopnp.api.project.results` under *Projects*; `uv run just docs` needs it.
- The refusal tests for dangling references in `io/results.py` were left out: they guard no numerical or physical
  gate (`.claude/rules/tests.md`).

**Open.** Nothing.

**Next.** The main session lands the branch with `uv run just land <log> --lease b4a12fd21f4eea858edd39c4f942422a693d880e`,
then opens the pull request from `np-pr-title` and `np-pr.md` in `$(git rev-parse --git-common-dir)`. Then
`/np-ship wp 8.11` starts the review on Sonnet 5.5 at medium effort.
