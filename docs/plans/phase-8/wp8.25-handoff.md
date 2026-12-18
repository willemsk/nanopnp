# WP8.25 hand-off

**Step:** implement; items 1 to 6 built and ticked (item 6, the compaction checkpoint). Item 7 is next.

**Done:**

- `16788c3` feat: the console's process and the console extra (WP8.25 item 5).
- `1a58cf8` docs: tick WP8.25 item 5.
- `b5a7318` docs: tick WP8.25 item 6.

**Measured:**

- `tests/tier1/gui/test_gui_console.py` with `test_gui_selftest.py`, `-n 3 --dist load`: 20 passed in 9.5 s; three
  repeats of the console file alone: 6 passed each time, in 8 to 10 s.
- `tests/gui/frame/` under `NANOPNP_REQUIRE_BROWSER=1`, `-n 4 --dist load`: 94 passed in 117 s.
- The fast static checks (VER-88, VER-61, VER-45), `tests/tier1/architecture/` and the console's and self-test's
  files: 76 passed in 55 s. `-m records`: 6 passed. `uv run just docs`: exit 0.

**Decided:**

- The plan's Outcome under item 5 records the worker's marks in its pipe, the interrupt naming its source's number,
  `nanopnp` bound by a first source (VER-61 refuses `gui` importing the package's root), the line cut at 16,384
  characters, the self-test's `IPython` line outside `PAYLOADS`, and the console plugin standing before its tab.
- `web/plugins/console/index.ts` is a stub `Plugin` whose `activate` registers nothing; item 7 fills it in.
  `tests/gui/frame/test_gui_plugins.py`'s VER-101 set lists `console`.
- The stream message is `{root, lines, state}`, with `state` being `{started, prompt, running}` and `prompt` being
  `"ipython"`, `"python"` or null before the process is ready. Lines are `{n, kind, text}` with the kinds `in`, `out`
  and `note`; `n` counts from 1 over the console's life. `ConsoleSide.lines(after)` answers the same shape, and the
  writes `run`, `interrupt` and `restart` take `root`. `run` answers `{n}`, and the other two answer the state.
- Where `NANOPNP_CHROMIUM` is unset, Playwright's own browser is absent here. Set
  `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.

**Open:** nothing is with the author.

**Next:** start item 7 of `docs/plans/phase-8/wp8.25-python-beside-the-workbench.md`. Its tab goes in
`web/plugins/console/index.ts` with `plugin.json` and `console.css`, and `app:show-bottom` goes in
`web/src/frame/commands.ts`, with `workbench-api.d.ts`'s `BottomTab`. Read `.claude/skills/np-implement/screens.md`
first. Its done-criterion is
`NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/gui/frame/test_gui_console.py` after `uv run just web`.
