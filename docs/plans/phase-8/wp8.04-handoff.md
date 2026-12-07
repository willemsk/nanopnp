# WP8.04 hand-off

**Step.** Implement: item 8 done and ticked; item 9 not started.

**Done.**

- a9c95b4 feat: each suite keeps its own dock (WB-13) (WP8.04 item 8)
- 451c2e9 feat: the changed filter, the queue's causes and times, the help's height (WP8.04 item 8)
- 054e541 test: VER-102 (d) to (g), the refusal listed, theme and chords kept, the server's contract (WP8.04 item 8)
- 3c92ac2 feat: an empty properties pane folds away, Analysis's own glyph; REV-8.04-1 fixed (WP8.04 item 8)
- 87eedf0 docs: tick WP8.04 item 8
- docs: WP8.04 hand-off, item 8 done (this commit)

**Measured.**

- `NANOPNP_REQUIRE_BROWSER=1 NANOPNP_CHROMIUM=/usr/bin/google-chrome uv run pytest tests/tier1/test_gui_frame.py
  tests/tier1/test_gui_plugins.py -n 4`: 20 passed in 24 s; `test_gui_frame.py` alone, (a) to (h): 11 passed in 25 s.
- `test_study_runs.py`, `test_project.py`, `test_gui_workbench.py`: 15 passed in 45 s with `-n 4`.
- `render_workbench.py --only layouts`: 17 s, no finding. `--only boards`: about 3 min 40 s, 84 shots, run in the
  background; its only findings are target sizes of the glossary's markers (`button.np-Term`, 16 to 18 px tall, inside
  sentences), from a6fa27a: `shoot.cjs` takes only an `<a>` as inline, so it reports them `inline: false`. WCAG 2.5.8
  excepts a target in a sentence; item 12's audit decides them.

**Decided.**

- The project file's `Workspace` is `{frame, suite, dock}`, `dock` a tree per suite id (§5.3.5's clause amended, the
  plan's Outcome under *The project file*). The workspace keeps one dock and swaps the suites' trees in it; a view is
  never mounted again on a switch, and one opened in a second suite joins that suite's tree too.
- The changed filter is `store.changedOnly`, set by the changed list's toggle or `app:changed-only`; each filtered
  pane opens with a line and *Show all*.
- A failed queue entry carries `cause`: `refused` (exit 3 or 4) is *Blocked*, any other failure (convergence
  included) *Failed*, a dropped or stopped one *Dropped*. The folded status line leaves blocked entries to the
  problems' count. An entry's row shows when the log last spoke of it, links to its item and names a finished run's
  folder; there is no results view to link yet.
- A properties pane with nothing to set gets `data-empty` and its grid column goes to 0 (`:has`); the region stays
  in the page, so VER-102 (a) holds.
- REV-8.04-1 is `fixed`; its point 3 is carried on WP8.06's line of the phase plan.

**Open.** None.

**Next.** Item 9 (`docs/plans/phase-8/wp8.04-the-frame.md`, *Work items*; D8 under *Decisions*): make the rebuilt
workbench `nanopnp gui`'s default and today's `--classic`, in `src/nanopnp/cli/workbench.py` and
`src/nanopnp/gui/web/server.py`; add `--classic` to today's tests and kept scripts (`grep -rn '"--state"\|"gui"'
tests .claude/scripts`); drop `--next` from `tests/tier1/test_gui_frame.py` (`_serve` and VER-102 (g)),
`test_gui_plugins.py` and `test_gui_workbench.py`, and from `.claude/scripts/gui/render_workbench.py`. Then run
`NANOPNP_REQUIRE_BROWSER=1 NANOPNP_CHROMIUM=/usr/bin/google-chrome uv run pytest tests/tier1/test_gui_screens.py
tests/tier1/test_gui_workbench.py tests/tier1/test_gui_plugins.py -n 4` (the screens file may near 4 minutes: split
it by file if so), commit, tick item 9 in its own commit, and go on to item 10.
