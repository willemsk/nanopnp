# WP8.04 hand-off

**Step.** Implement, item 5: the gui-reviewer's findings decided and fixed, rendered again; the `impeccable`
critique (`np-gui/review.md` step 4) handed back as a `WORKER`. Item 5 stays unticked until its digest is published.

**Done.**

- `e070aeb` feat: the boards as the gui-reviewer's findings ask, at 1440 and 2560 (WP8.04 item 5)

**Measured.**

- Render `workbench-r4`: 104 shots (26 boards, light and dark, 1440 × 900 and 2560 × 1440), 0 page errors and 0
  contrast, non-text or target findings. `workbench-r2` had 36 shots with findings (start cards' edges 1.28, the
  disabled primary 1.11, the segments' fill 1.0, the help link 16 px high); fixed.
- `test_gui_frame.py`, `test_gui_plugins.py`, `test_gui_workbench.py`: 16 passed, 32 s.

**Decided.**

- Each finding and doubt is decided in `<r>/decisions.md`, `<r>` =
  `/tmp/claude-0/s/363926503685/scratchpad/gui-render/workbench-r4/` (with `change.diff`, `review-4ceba7e.md`, the
  reviewer's reply as written to `workbench-4ceba7e/review.md`). What the boards cannot settle is REV-8.04-1, item 8's.
- The author's word, relayed by the coordinator: "render the boards at 2560 × 1440 too". `render_workbench.py` shoots
  every board at both sizes (`-2560` after the board's name), and the page the author marks carries both sizes.
- The start shows in the dock's place only while no view is open, else above the dock: VER-101's test reads the
  plugins' view with no project. The not-moved banner sits above the dock and hides nothing until WB-13's per-suite
  dock (REV-8.04-1).
- The render gives its servers `HOME=<r>/home` (two project folders listed as recent, a case file) and a fresh
  configuration per server; `fresh` is the empty state with no recent project.
- The page to try is `/tmp/claude-0/s/363926503685/scratchpad/try/workbench/`, from `workbench-r4`'s render.
- Where the scratchpad is gone, render again:
  `uv run python .claude/scripts/gui/render_workbench.py --try <s>/try/workbench <s>/gui-render/workbench-<sha>`,
  with `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`
  and `/opt/node22/bin` on `PATH`; write `change.diff` with `git diff origin/main...HEAD`.
- Publish steps 6 and 7 need the Artifact tool: the main session publishes, or the helper hands back `BLOCKED` naming
  the gallery folder.

**Open.** None.

**Next.** The critique's reply comes with the prompt: write it unedited to `<r>/critique.md`, decide each finding
(`np-gui/review.md` step 5; WB-21 rules Inter, the design document and `tokens.css` win), fix in this item and render
again where a fix is made. Then `np-gui/publish.md` steps 1 to 5: `uv run python .claude/scripts/gui/digest.py
similar <r>/index.json`; the describers (step 2) handed back as a `WORKER`; at most 20 picks with verdicts `prefer`,
`borrow`, `reject`, each layout's pick `live` to `try/index.html?layout=<a|b|c>`, the 2560 shots picked where the
layout is the question and covered by `stands_for` elsewhere; `digest.py build`.
