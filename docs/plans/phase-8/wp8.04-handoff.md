# WP8.04 hand-off

**Step.** Implement, item 5: the `impeccable` critique decided and fixed; the render of the fixes, `workbench-r6`,
handed back as a `RUN`. Item 5 stays unticked until its digest is published.

**Done.**

- `e070aeb` feat: the boards as the gui-reviewer's findings ask, at 1440 and 2560 (WP8.04 item 5)
- `fb72712` feat: the boards as the impeccable critique asks (WP8.04 item 5)

**Measured.**

- `test_gui_frame.py`, `test_gui_plugins.py`, `test_gui_workbench.py`: 16 passed, 32 s.
- A render of 104 shots takes about 8 minutes; `workbench-r5`, stopped part way, showed the dialogs', the
  start's, the problems' and the layouts' fixes; the keys list, the tree row's padding and the readout's
  separators changed after it.

**Decided.**

- `<r4>` = `/tmp/claude-0/s/363926503685/scratchpad/gui-render/workbench-r4/`: `critique.md` is the critique's reply,
  unedited; `decisions.md` ends with each critique finding's decision (fixed, carried to REV-8.04-1 points 8 to 11,
  or answered). The detector's side-tab at `frame.css`'s `.np-Row[data-open]` is kept: the reviewer's finding 7's
  accent edge on a square row, not a rounded card.
- Answered on the gallery's cards: F18's softness at 2560 is the 1440 trial render upscaled; F19, the 2560 cards say
  the chrome is fixed, so the layouts differ at 1440. The round's questions gain the critique's first (does a row
  selected drive the form; REV-8.04-1 8) and third (do the layouts need to differ at 2560).
- `workbench-r5` is superseded; publish from `workbench-r6`.
- The page to try is `/tmp/claude-0/s/363926503685/scratchpad/try/workbench/`, rewritten by the `r6` render.
- Where the scratchpad is gone, render again as the `RUN` below does, with `/opt/node22/bin` on `PATH`; write
  `change.diff` with `git diff origin/main...HEAD`.
- Publish steps 6 and 7 need the Artifact tool: the main session publishes, or the helper hands back `BLOCKED` naming
  the gallery folder.

**Open.** None.

**Next.** With the `RUN`'s log: check that it ended with status 0 and look at `workbench-r6`'s `settings-keys-light`,
`layout-a-light` and `open-project-light`; fix anything they show and render again. Copy `<r4>/critique.md` and
`<r4>/decisions.md` into `<r6>`, write `<r6>/change.diff`. Then `np-gui/publish.md` steps 1 to 5:
`uv run python .claude/scripts/gui/digest.py similar <r6>/index.json`; the describers (step 2) handed back as a
`WORKER`; at most 20 picks with verdicts `prefer`, `borrow`, `reject`, each layout's pick `live` to
`try/index.html?layout=<a|b|c>`, the 2560 shots picked where the layout is the question and covered by `stands_for`
elsewhere; `digest.py build`.
