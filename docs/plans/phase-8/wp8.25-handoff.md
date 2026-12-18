# WP8.25 hand-off

**Step:** implement, finished. Items 1 to 13 are built and ticked, both **Status** lines and `current.md` say
delivered, and the package's PR is written for the main session to open (`np-pr-title` and `np-pr.md` in
`$(git rev-parse --git-common-dir)`). The build's review (`/np-ship wp 8.25`) is next.

**Done:**

- `41c9266` docs: the python digest's round 2 collected, all four kept (WP8.25 item 13).
- The finish commit with this note: the delivered summaries in the WP plan and the phase plan, and `current.md`.

**Measured:**

- VER-115's Tier 1 files (`test_project_scripts.py`, `test_gui_follow.py`, `test_gui_console.py`,
  `test_gui_notebooks.py`): 54 passed in 48 s under `-n 4`, after `uv run just web`.
- Round 2: four cards, four `keep`, one note, no pin.

**Decided:**

- Round 2's record is its own file, `docs/design/reviews/2026-12-18-python-2.md`, after `2026-12-10-molecular-2.md`'s
  convention, with round 1's record linked.
- The note on `copy-python` ("I meant to made them into toolbar icons, not just add an icon next to the text. We can
  reopen this when we rework the export tool.") joins REV-8.24-3, *Export*'s expansion, rather than a new item, as
  that item is the rework the author names. WB-122's row records the note. The form stands as built.
- No rule beyond the screen: the note names *Export*'s buttons alone.

**Open:** none.

**Environment:** `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
Run `uv run just web` before a test that loads the workbench.

**Next:** the main session lands this branch, opens the PR from `np-pr-title` and `np-pr.md`, and starts
`/np-ship wp 8.25` (Sonnet 5.5 at medium effort, §8.2.56 BF1): the build's review from the PR, whose base is `main`
at `a83e4bd`.
