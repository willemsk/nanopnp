# WP8.16: hand-off

**Step:** Implement, part 4. Items 23 to 25 and 29 to 32 are done, and the measures on their code are read: two marks and
one CI test failed, and each is settled. Study's and Meso's keys are to be measured again. Item 26 comes next.

**Done:**

- `0dc74e3` fix: a button that leaves with its dialog leaves no nameless announcement (K1, Molecular's `new-model`)
- `248e533` fix: Tab goes through a wide table's heads once (K3, Molecular's `prepared-row`)
- `921ad1b` test: the start's request test reads the table's chunk once it is drawn (VER-103 (a), CI's `gui-2`)
- `docs: WP8.16 hand-off, the measures`: the record, the plan's Outcome and this note

**Measured** (at `921ad1b`):

- Molecular's five states of `molecular-2`: K1, K2, cut and words, no failure. Keys: Molecular 22 of 22, the shared views,
  Analysis and the Library met in both themes, K11 too.
- Molecular's first two key actions, in a shorter walk: missed once in the dark theme before the fix, met in both runs
  after it.
- Both component tests failed on the old code. Browser tests: `test_gui_frame`, `test_gui_frame_robust`, `views/`,
  `test_gui_molecular` and `test_gui_library`, 27 passed.

**Decided:** The `latex` chunk is a legitimate request: Study's *Case* table is open at the start, and its chunk imports
that module. The test now holds the requests to the table's chunk and its imports exactly.

**Open:** Facts of the carrying session's, no ruling:

- `pdflatex` is not installed, so no table copied as LaTeX was compiled. The author knows, and the pull request is to say
  it.
- *Save prepared structure* sits under *Build* at the pane's usual width and beside it in a wider one. The preview the
  author chose had them side by side; they were told and have not answered. The digest shows both widths, for a mark.
- REV-p1058-1's comparison of cost and findings is the ship's.
- REV-8.16-2 (Phase 8's) and REV-8.16-3 (a later chore's) stay open.

**Next:**

1. Read the RUN's log, `.git/wp8.16/audit26.log`. A miss names the stops Tab met. If Study's and Meso's keys are met, run
   `uv run --no-project python "$(git rev-parse --git-common-dir)/wp8.16/write26.py"` from the worktree's root: it
   writes both into `docs/design/audit/wp8.16.json`, and `measured_again` then lists none as waiting. Study's walk
   of the regions took 82 presses in the light theme and 67 in the dark on `8b26c8c`; read whether they now agree.
2. Item 26, the checkpoint: its static Tier 1 checks passed on `921ad1b`, so tick it and go on.
3. Item 27, the records; `changelog.d/wp8.16.md` holds the two fixes already.
4. Item 28, the digest, then `PUBLISH`. The record's `looks` are for it, with the two widths above.

A later fix is measured by `bash "$(git rev-parse --git-common-dir)/wp8.16/audit26.sh" <chunks>`, such as
`molecular-2,study-keys`, on a clean tree; the results' folder is named by the trees of `web` and `src`, so set `NEW` in
`write26.py` to a new one.

Part 4's pull request is not opened: its base is `claude/happy-thompson-86we2s-part3`, which `np-pr-base` names when
the part closes. Run `tests/tier1/architecture/test_written_architecture.py` whenever a test file is added.

How to work, learned here:

- The browser: set `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell` for `tests/gui/`, with
  `NANOPNP_REQUIRE_BROWSER=1`, or a run that skips all reads as a pass. For the kit set `/opt/pw-browsers/chromium` with
  `NODE_PATH=$(npm root -g)`, after `npm ci` in `.claude/scripts/gui/` and `uv run just web`.
- The answers: record with `OMP_NUM_THREADS` and its like unset, and put back each file whose words did not change; but
  keep `gallery/solved` and `analysis/solved` whole or not at all.
- Commit in a call of its own, after `uv run ruff check .`: the hook refuses the whole call.
