# WP8.23 hand-off, implement

- **Step:** implement; items 12 and 13 are built and ticked. Item 14, the digest, remains, then the finish. No PR is
  open for the package yet. The author asked for the branch to be rebased onto `main` (WP8.30's amendment and the new
  test rules) after item 13, so this hand-back lands with `--onto-main` before item 14.
- **Done:**
  - `e1e1327` fix: a focused field scrolled clear of a footer that grows under it (WP8.23 item 12), holding the test
    and the changelog's line only; `23bef8e` holds its code (`Properties.tsx`), which the gate's refusal left unstaged
  - `66fa279` fix: a slider's track and thumbs take the pointer over 24 px (WP8.23 item 12)
  - `532fb11` fix: the changed values scroll sideways in their own box at 320 px (WP8.23 item 12)
  - `818c2de` fix: Cancel passes its focus to the upload's button, not the page (WP8.23 item 12)
  - `8cdbd9d` docs: the measures and the criteria's walk recorded (WP8.23 item 12); `71aaed9` its tick
  - `206d34b` docs: the plugin interface's records (WP8.23 item 13); `19e0e3d` its tick
  - this note, in `docs: WP8.23 hand-off, items 12 and 13`
- **Measured** (in this container, after the fixes):
  - Meso's K3: 22 of 22 key actions in each theme (the `RUN` found 21, `edit` covered by the footer).
  - The frame's K3: 28 of 28 in each theme, the six regions reached in 23 Tab and 25 Shift+Tab presses.
  - K1 and K2 over `changes`, `changes-table`, `stack-700` and the three plugin states: 0 of 12 and 0 of 24 runs failing.
  - Browser tests: `test_gui_meso.py` with `test_gui_frame.py`, 99 passed in 143 s; `test_gui_frame.py` with
    `test_gui_plugins.py`, 97 passed in 95 s; `test_gui_frame.py` with VER-106 (i), 84 passed in 99 s (`-n 4 --dist
    load`, `NANOPNP_REQUIRE_BROWSER=1`, `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`).
  - The three fast static files: 38 passed in 26 s; `-m records`: 3 passed; `uv run just docs` exit 0.
- **Decided:**
  - K4 met: 39 pass, 16 not applicable, none fails (`docs/design/audit/wp8.23-criteria.md`, `wp8.23.json`).
  - `current.md` is written at the finish on `main`'s text, not in item 13 (the plan's item 13 Outcome).
  - The walk's scripts are not kept; they lived in the scratchpad.
  - Looks for the digest: in Gallery the tree lists every kind and a molecular model selected there shows
    Molecular's tool; the colour's box writes `#2A78D6` in capitals; the range's and slider's rows are now 32 px tall.
- **Open:** none.
- **Next:**
  1. After the land's `--onto-main` rebase, run `uv sync --all-extras --frozen` and `uv run just web`, and read
     `main`'s new test rules (`.claude/rules/tests.md`) before touching a test.
  2. Item 14: follow `/np-gui publish` steps 1 to 6 and 9 for the gallery's suite, kind, tab, row menu and the five
     fields (states `plugin-suite`, `plugin-tab`, `plugin-menu` of `.claude/scripts/gui/frame.states.json`), commit,
     and hand back `PUBLISH` (`handbacks.md`).
