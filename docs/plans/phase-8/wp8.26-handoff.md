# WP8.26 hand-off, items 4 to 7

- **Step:** Implement, at the second compaction checkpoint: items 1 to 7 are built and ticked; item 8 is next.
- **Done:** `a52c41b` feat: the outline's selection and vertex tools on the server (WP8.26 item 4); `3607b95` docs:
  tick WP8.26 item 4; `2b6acc2` feat: Charge map's probe, the isolevel's preview and the map's places (WP8.26
  item 5); `60f8efa` docs: tick WP8.26 item 5; `ab518b2` fix: the drawing's steps and cancel, the overlay's reset,
  Density's probe and four labels (WP8.26 item 6); `58914a6` docs: tick WP8.26 item 6; `9934d7a` docs: tick
  WP8.26 item 7, compaction checkpoint; `docs: WP8.26 hand-off, items 4 to 7` (this commit).
- **Measured:** `test_gui_meso_side.py` 44 passed in 20 s; `test_meso_charge.py` 11 passed in 5 s; with four
  neighbouring GUI files and the fast static checks, 175 passed in 53 s on 4 workers.
- **Decided:**
  - `select` also takes `{extend: 1 | -1}` (Shift+`]`, Shift+`[`): it adds the vertex past the chosen vertex's run.
    A chosen vertex is always selected and none chosen selects none; a box keeps the chosen vertex where it lies
    inside, else chooses the box's first, and a box holding no vertex clears; *Select all* keeps the chosen vertex,
    else chooses vertex 0. A deleted selection leaves none chosen.
  - Tool ids are `insert`, `delete`, `select-all`, `smooth`, `snap`, `align-r`, `align-z`, `paste`, `undo`, `redo`
    (`OUTLINE_TOOLS` in `suites/meso.py`). `MarkTool.clipboard`, set on *Paste vertices*, tells the page to read the
    clipboard and send `paste`, so the map knows no tool by its id; `Writes.paste` is on the marks; `tool` with
    `paste` refuses. Held reasons: "Choose a vertex on the map first.", "Select more than one vertex." (aligns),
    "A loop keeps three vertices.", "Select one run to paste over.", "Nothing to undo."/"Nothing to redo." (the
    project's history; Outline's marks now also follow the history topic).
  - A paste over a run across vertex 0 places the rows at the loop's end, after the rest; a paste leaving fewer than
    three vertices, or holding no vertex, refuses.
  - A case with no `geometry` block reads the isolevel at `Contour()`'s default, as `pipeline/case.py` does
    (`gui/web/meso.py:isolevel`, `isolevel_lines`, kept by stage 3's hash and the level).
  - The isolevel preview is one `segments` lines layer, id and role `isolevel`, title `Isolevel {level:g}`, over
    the picture and under the outline. Its role colour (a new map token in `view.ts`'s `ROLES`) is item 10's.
  - *Residues at the probe* keeps headers plain (*Residue*, *Density*, *Share*) with units in the cells, as the other
    Residues columns do; *Others* is a keyless row only where its share is above 0. `ResidueCharges.name(key)` is
    new. A charge probe is held only where the model has charges; the probe write places it linked or not.
  - *Zoom to*'s *Constriction* reads the drawn `contour` layer (points rounded to 10⁻⁵ nm), so it follows the edit.
    `gui/web/meso.py:Place`, `scenes.Place` and `MapHead.places` carry the places.
  - `gui/render.py` gains `RenderStep` and `RENDER_STEPS`; `gui/web/meso.py:cancel_render`; *Cancel drawing* is an
    action of Charge map's *View* section while the child runs; `STOPPED` is the stopped drawing's line.
  - Outline's form still holds *Insert vertex*, *Delete vertex*, *Undo* and *Redo*; item 8 removes them.
- **Open:** None.
- **Next:** The main session lands these commits. The next helper (Opus 5.5 at high) starts `/np-implement wp 8.26`
  at item 8: run `uv run just web`, then read `web/plugins/views/map/gestures.ts` (`Gestured`, `keyAction`),
  `web/plugins/views/map/furniture.ts` (`VERTEX_PX`), `web/plugins/views/map/view.ts` (`ROLES`, `refreshStrip`,
  `stripKey`, `HIT_VERTEX_PX`, `fit`), `web/plugins/views/icons.ts`, `web/src/scenes.d.ts` (`MarkTool`, `Place`,
  `MarkWrites.select`) and `src/nanopnp/gui/workbench/suites/meso.py:_MesoForm.editing`; then build the map's
  selection, Shift keys, the strip's tools and *Zoom to*, with `tests/gui/views/test_gui_views_map.py` and
  `tests/gui/suites/test_gui_meso.py` run under `NANOPNP_REQUIRE_BROWSER=1`.
