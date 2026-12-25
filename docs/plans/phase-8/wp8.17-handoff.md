# WP8.17 hand-off

**Step.** Implement: part 3 is built up to its checkpoint, item 19. Items 20 and 21 are left. Part 2 is under review.

**Done.**

- `9d8590b`, item 22 (RUL-8.17-7): `held.py:forget_project`, called where the workbench makes a project; §5.3.5 and
  VER-126 (p).
- `be54677`, item 17: a page for each suite and one for Python under `docs/guide/workbench/`; every old anchor of
  `docs/guide/workbench.md` stands.
- `a1e817f`, item 18: `docs/guide/workbench/route.md`, eight pictures, the README's alternative texts and second caption,
  `docs/getting-started.md`.

**Measured.**

- VER-126 (p), two tests, passes. The frame's fails with `forget_project` left out.
- These Tier 1 files pass: the seven suites' sides, the frame's, `test_gui_history.py`, `test_gui_follow.py`,
  `test_gui_console.py`, and the three static checks. `tests/gui/frame/test_gui_first_study.py` passes. No other browser
  file was run.
- `uv run just docs` passes.
- K1 over `route-structure`, `route-salt` and `route-bias`: 0 of 6 runs with a violation.

**Decided.** The plan's details of item 22 and its Outcome on the pictures hold it.

**Open.**

- Read, not run: where the open project's own folder is emptied and a new project is made in it, the page compares the
  folder alone (`web/src/main.tsx`, `now.project?.root`), so an open tab may keep the earlier project's views until it is
  reloaded. RUL-8.17-7 covers what the server holds.
- The K2 check of `new-model` in `molecular.states.json` marks one hovered fold button's fill at 1.07:1. The state was
  not rendered at the base, so whether it failed there is not known.
- `tests/ci_tests.txt` gained two lines by hand in part 2. `just ci-tests` records the whole list on four idle cores.

**Next.**

1. The main session lands these commits on `claude/gracious-clarke-cz4b39-part3`, and then carries part 2's review fixes up.
   Item 22 touches `frame.py`, `opened.py`, `held.py` and the suites, where such a fix may conflict.
2. Item 20: set `NANOPNP_CHROMIUM` to the `chrome-headless-shell` under `/opt/pw-browsers/`, run `uv run just web`, run
   `npm ci` in `.claude/scripts/gui/`, set `NODE_PATH` to `web/node_modules`, and start with
   `uv run python .claude/scripts/gui/render_workbench.py --kit <out> --states .claude/scripts/gui/frame.states.json
   --state-ids <the route's and the first study's> --shots <dir>`. Measure K3 and K11, and the two states never measured
   whole: `route-charges` and `route-salt` (K1 alone was run on the second).
3. Item 20's records: `docs/design/audit/wp8.17.json`, the review items of the status line, `changelog.d/wp8.17.md`
   (with `ToolState.held`, the scenes' `next`, `Project.first_study` and the forgotten folder), the knowledge log, the
   phase plan's entry, and the plan's status.
4. Item 21, the digest: `/np-gui publish`, then `PUBLISH`.
