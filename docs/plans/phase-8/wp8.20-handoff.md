# WP8.20 hand-off

**Step:** implement. Items 1 to 12 are built and ticked; item 12, the compaction checkpoint, is ticked. Item 13, the
measures, comes next.

**Done:**
- `bf11bfd` feat: a number typed with its power or unit, the form's and the chrome's faults fixed (WP8.20 item 10)
- `33dc6a2` docs: tick WP8.20 item 10, the form's and the chrome's faults
- `a8ce41f` feat: the bottom panel's progress bars, clearing, cancelling, retrying and a searchable log (WP8.20
  item 11)
- `cba1b75` docs: tick WP8.20 item 11, the bottom panel
- `328d646` docs: tick WP8.20 item 12, the compaction checkpoint

**Measured:**
- `test_gui_frame.py` with `test_gui_frame_side.py`, after item 11: 69 passed in 73 s (`-n 4 --dist load`,
  `NANOPNP_REQUIRE_BROWSER=1`). Of these, 65 are frame tests, 8 of them new (r) tests from items 10 and 11.
- After item 10: `test_gui_physics.py` with `test_gui_continuum.py`, 23 passed in 62 s; `test_gui_meso.py` with
  `test_gui_study.py`, 32 passed in 176 s; `test_gui_molecular.py` with `test_gui_plugins.py`, 23 passed in 96 s;
  `test_gui_views_map.py`, `test_gui_views_linked.py` and `test_gui_frame_side.py`, 21 passed in 68 s.
- After item 11: `test_gui_study.py` with `test_gui_molecular.py`, 31 passed in 153 s.
- `test_error_base.py`, `test_layering.py` and `test_public_api.py`: 38 passed in 28 s.
- `uv run just web` and `biome ci`: no warning.

**Decided:**
- Interface: `Field.set` now takes `Value | null`, in both `workbench-api.d.ts`. A number's value is the text
  typed, and an emptied box is null. Item 14's `changelog.d/` entry must name this break together with
  `Command.hidden`, the states' shape, tone `ok` and `verdict`. The example plugin's `set_value` now reads the text
  with `typed_number`, and `docs/guide/plugins.md` must say so.
- The palette lists settings under *Settings* when a typed word matches. VER-102 (r)'s "finds a setting by a
  keyword" is read literally, so no clause changed. The settings' own search uses the keywords too, and a test
  covers each.
- The fixture plugin gains *Salt* (`panes.salt`, in M, read as `electrolyte.concentration_M`). (l) now finds the
  held reason by the id named in `aria-describedby` (`<useId>-cancel-held`).
- `FrameSide.setting` reads a number setting's text as a plain number.
- The rest is recorded in the plan's Outcomes for items 10 and 11 (under D6 and D12).

**Open:** none.

**Next:** the main session lands these commits and prints the checkpoint's resumption prompt:

```text
/compact
WP8.20: items 1 to 12 are done; resume at item 13, the measures (D13), on Opus 5.5 at high.
Resume with `/np-implement wp 8.20`.
```

The next helper starts item 13. It first reads the plan's *Item 13* details, D13 and its Grounding, and runs
`uv run .claude/scripts/clause.py VER-102` for the marks K1 to K4 and K11. It then reads
`.claude/scripts/gui/frame.states.json`, `kit.cjs`'s `frameLooks`, and `render_workbench.py --kit`'s usage
(`.claude/scripts/gui/render_workbench.py`, its docstring). It adds the four states `frame-1280`, `focus-1280`,
`drawer-900` and `stack-700`, records `[data-region="views"]`'s width in `frameLooks`, and hands back `RUN` for the
kit over `frame.states.json`, `gallery/views.states.json` and the five suites' files. On a fresh worktree, run
`uv run just web` first (it runs `npm ci`). Run browser tests with `NANOPNP_REQUIRE_BROWSER=1` and
`NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`.
