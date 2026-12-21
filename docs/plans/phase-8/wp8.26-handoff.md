# WP8.26 hand-off, items 8 and 9

- **Step:** Implement: items 1 to 9 are built and ticked; item 10 is next, then the checkpoint, item 11.
- **Done:** `b614a44` feat: the map's selection, the strip's vertex tools and Zoom to (WP8.26 item 8); `1ef75f7`
  docs: tick WP8.26 item 8; `87deaad` feat: Outline's Vertices table, its typed cells and its paste (WP8.26 item 9);
  `e550aff` docs: tick WP8.26 item 9; `docs: WP8.26 hand-off, items 8 and 9` (this commit).
- **Measured:** `test_gui_views_map.py` 28 passed in 55 s on 4 workers; `test_gui_meso.py` 21 of 22 passed in 97 s on
  4 workers (VER-117's five new tests from 6 to 14 s each); `test_gui_views_others.py` with
  `test_gui_frame_layout.py` 59 passed in 96 s; the Tier 1 GUI files with the fast static checks 164 passed in 27 s.
- **Decided:**
  - A Shift press is read at the press: `Gestured.hit(x, y, shift)` gives `{kind: "span"}` on a vertex and
    `{kind: "box"}` on the plane where the marks take `select`; a Shift+click on empty canvas does nothing. A press
    picks the nearest vertex within reach, not the last drawn: on `pore`'s 54-vertex loop fitted, vertex 53 lies
    4.9 px from vertex 0.
  - The arrows send `shift` where more than one vertex is selected, else `vertex` as before; Delete presses the
    marks' `delete` tool where the marks have one, else `remove`.
  - Strip tools carry the id `marks:<id>`, a rule before the first. A held tool is `aria-disabled`, not disabled, so
    it keeps the toolbar's focus order; its reason is its `aria-description` and its tooltip "<label>: <reason>",
    and a press says that in the readout. `Strip.hold(id, reason)` updates it in place; the strip is rebuilt only when
    the tools' ids, labels or icons change, and keeps the focused tool.
  - Icons (Lucide): `SquarePlus`, `SquareMinus`, `VectorSquare`, `Spline`, `Magnet`, `AlignCenterVertical` (Align
    r), `AlignCenterHorizontal` (Align z), `ClipboardPaste`, `Undo2`, `Redo2`.
  - *Zoom to* is a labelled `<select data-places>` in the strip's row, hidden with no place; its prompt "Choose a
    place" returns after each choice; the readout says "Zoomed to <label>."
  - A refused clipboard read says "The browser did not let the page read the clipboard. Press Ctrl+V on the Vertices
    table."
  - The form's `steps` and the `HISTORY` topic of Outline's form are gone with its Undo and Redo;
    `test_ver111_b_meso_undo_runs_the_projects_history` presses the strip's `tool` write.
  - *Vertices* stays open, with a note, when another tool is shown. Its writes are `meso/pick-vertex` and
    `meso/edit-vertex`; its paste is `meso/paste`; a successful paste says "The pasted rows are placed."
  - The gallery fixture gains `select-vertices`, `vertex-tool` and two tools, *Select all* and a held *Smooth*.
- **Open:** None.
- **Next:** The main session lands these commits. The next helper (Opus 5.5 at high) starts `/np-implement wp 8.26`
  at item 10: run `uv run just web`, set `NANOPNP_CHROMIUM` to
  `/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell` where
  Playwright's own browser is absent, then run `NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n 4 --dist load
  tests/gui/suites/test_gui_meso.py`: `test_ver107_f_…` fails at "the map's probe unlinked", since item 5's probe
  write stays while unlinked (D9). Item 10 rewrites that test's end for VER-117 (n), adds the isolevel role's colour
  to `view.ts:ROLES` (the line is black today), and writes (n) and (o).
