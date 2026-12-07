# WP8.04 hand-off

**Step.** Implement: items 12 and 13 are done and ticked. Item 14, the records, is next, then `finish.md`.

**Done.**

- 5b79543 feat: stack the frame below 960 px, as the author ruled (WP8.04 item 12)
- 39a7f62 docs: tick WP8.04 item 12
- 04295dae docs: the install pages, the frame and the background server in the guide (WP8.04 item 13)
- b9af4bc6 docs: tick WP8.04 item 13
- docs: WP8.04 hand-off, items 12 and 13 (this commit)

**Measured.**

- Reflow walk in Playwright on `@open-split` (`/tmp/claude-0/s/363926503685/scratchpad/reflow.py`, which may be gone):
  at 320 × 256 the document is 320 px wide and 1479 px tall, 0 frame texts past the viewport, folded or not, bottom
  panel shown or not; 959 × 600 the same; at 960 × 600 and 1280 × 800 layout A's six columns, no scroll. No page error.
- After 5b79543 by `render_workbench.py --kit .git/wp8.04/kit --json`, over 24 states, no page error: K1 0 of 48
  runs failing; K2 0 of 96; K3 19 of 19 actions in each theme, six regions in 22 Tab and 23 Shift+Tab presses; K11 met.
  K4: 40 pass, 0 fail, 15 not applicable, met.
- `test_gui_frame.py` and `test_gui_plugins.py` with `NANOPNP_CHROMIUM`: 20 passed in 51 s. `uv run just docs`: passes,
  18 s.

**Decided.**

- RUL-8.04-5 is recorded (record, holds file, WB-73). The question is quoted as the prompt gave it, "How should the
  workbench lay out in a narrow window? …", as the full text was not kept.
- Beyond the trial's media query: the dock's tabs shrink to an ellipsis (`web/src/host.css`, `.lm-DockPanel-tabBar`), and
  the boards fixture's tool strip wraps (`.claude/scripts/gui/boards/index.js`). Without them a split at 320 px cut a tab
  title and the fixture's tools.
- The install pages name `v0.9.0-alpha.2` and `nanopnp-0.9.0a2-py3-none-any.whl`. `origin/main` has no package merged
  since `v0.9.0-alpha.1`, only the NUM-07 chore, which closed REV-p752-1, and the plan. The ship runs
  `next_tag.sh HEAD` again after its last rebase.
- The branch is behind `origin/main` (the NUM-07 chore's four commits), so this hand-back asks for `land: onto-main`.

**Open.** None.

**Next.**

1. Read `.claude/skills/np-implement/finish.md` and the plan's item 14 in `docs/plans/phase-8/wp8.04-the-frame.md`.
2. Write `changelog.d/wp8.04.md` with each break: the plugin interface's `Form`/`Field` replacing `ViewProperty`,
   `tools`, `notify`, `term`, the reserved names `frame`/`app`/`workspace` (D7), the `--classic` default and
   `--detach`/`--stop`. Then confirm the tag with `.github/scripts/next_tag.sh HEAD`. If it does not print
   `v0.9.0-alpha.2`, correct `README.md`, `docs/getting-started.md` and `docs/guide/workbench.md`.
3. Write the knowledge note and the `knowledge/log.d/` line, check that REV-8.04-1 to -5 are settled, and render the
   final digest. Then follow `finish.md`.
