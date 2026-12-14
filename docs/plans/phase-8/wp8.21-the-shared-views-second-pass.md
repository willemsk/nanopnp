# WP8.21 — The shared views' second pass

**Status: planned, not started; a draft awaiting the author's three answers.** Drafted on 14 December 2026 by
Opus 5.5 at `xhigh`, the author's choice at the plan's start, with lanes where they pay. Inherits the Phase 8 plan's
entry, [the audit's ledger](audit-ledger.md), [WP8.05](wp8.05-the-shared-views.md),
[WP8.20](wp8.20-the-frame-tightened-and-made-robust.md) and [the design document](../../design/workbench.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.21 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## Execution brief

**Scope.** The entry's shared views: ledger lines 2-7, 4.2-2, 4.3-4, 4.6-1 to 4.6-5, 4.6-8 to 4.6-14 and 5-7;
REV-8.06-2 and REV-8.07-1; WB-106's sub-header rows for every table, which WP8.27's *Mesh parts* uses. **Depends on**
nothing unmerged. **Pointers:** ADR-004's NOTE on the front end rebuilt (*Plugins*; *Renderers*, where a view
shows the server's texts and colours by its table and range); QR-16; VER-103; WB-06, WB-24, WB-26, WB-67, WB-85, WB-105, WB-106; RUL-P8.4-7, RUL-P8.4-8,
RUL-P8.4-12; criteria 4, 6, 8 and 16; the marks K1 to K4, C1 to C3, P1 and P3.

### Decisions

Twelve decisions, as the entry holds eighteen features over five views; D3, D6 and D10 are **the author's**.

| Decision | Choice | Why/source |
|---|---|---|
| D1. The value under the pointer | A map whose head names a `values` read reads it at the pointer (`r_nm`, `z_nm` and its own parameters), one read in flight and the newest waiting; the readout adds the answer's `text` after r and z. Continuum's *Mesh*, Meso's pictures and lattice and the gallery's field name one; a map that colours no value names none | RUL-P8.4-12; ADR-004's *Renderers*; decided by the plan |
| D2. The ruler | *Ruler* (key R) on every map: two clicks, or R, the arrows and Enter, set its ends; Δr, Δz and the distance come from `views/ruler`, a read of a new Python side of the plugin `views`. Escape clears it; it is not saved | RUL-P8.4-12; decided by the plan |
| D3. Colour scales | Every bar, a surface's, cells' or a grid's, takes a colour map, a scale (linear, log, or symmetric log with its linear width) and a range, as the read's parameters per bar, applied in `scenes.py:field` and `from_plane`. `plot/data.py:map_scale` gains the two scales: log starts at the least value above zero, lower values taking its colour; the width defaults to a thousandth of the larger end. The server sends values in the bar's coordinate, with its ticks' texts. Where the user sets them, drafted: a section per bar in the view's properties, the bar's ends buttons that focus their boxes | REV-8.07-1; ledger 4.6-3, 5-7; BC11; **the author's** (question 2) |
| D4. Pointer and column | The middle button pans in every mode; the bars' column fits its content, 96 px to a third of the map | Ledger 4.6-4, 4.6-5; decided by the plan |
| D5. Move and clear | A click on empty canvas deselects; *Move* (key M) moves the chosen vertex, cut or grip to the next click; *Clear marks* sends the marks' `clear` | WB-105; ruled by the author (RUL-P8.4-7); ledger 4.3-4; decided by the plan |
| D6. A plot's zoom and pan | Drafted: a drag draws a zoom box, *Pan* or Shift and a drag moves, the wheel zooms, *Zoom in*, *Zoom out* and *Fit* as on the map, a double click fits; each panel's range kept for the tab until *Fit*, and typed in the properties. A legend entry hides or isolates its series, each also a toggle in the properties. A kept test pins the redraw on a theme change | WB-85; REV-8.06-2; ledger 2-7, 4.6-10; RUL-P8.4-12; **the author's** (question 1) |
| D7. Tables | A column's head sorts within each group, by the scene's new `values` where a caller gives them, else by text in natural order; a valued column is right-aligned in tabular figures; the scroll is kept over a read; a group's header folds its rows. A form's table gains `Row.group`, drawn as the same foldable rows | WB-106 (RUL-P8.4-8); ledger 4.6-11; decided by the plan |
| D8. The molecule | The camera is kept while the scene's new `framing`, the structure's content, is unchanged. One strip: the moves, *Front*, *Top (cis)*, *Bottom (trans)*, *Orthographic* and *Focus picked*, then the scene's switches; the directions from the scene's new `axis`, disabled without one. A scene's new `empty` sentence stands in for the canvas | Criterion 16; ledger 4.6-8, 4.6-9; decided by the plan |
| D9. Every view | A strip with no tool is hidden. *Link* on a map's and a molecule's strip pins the view: pinned views of a kind share the camera last moved, kept for the tab | WB-06 (other pairings pinned by the user); ledger 4.6-12, 4.6-13; decided by the plan |
| D10. Copy and save | Drafted: each view the actions it has content for. A plot: *Copy CSV*, *Copy LaTeX*, *Save PNG*, *Save SVG*; a table: CSV and LaTeX; the equations: LaTeX; a map and a molecule: PNG. A map and a plot save on white at twice the view's pixels, with their axes, bars and key | WB-26; ledger 4.6-14; **the author's** (question 3) |
| D11. Verification | VER-103 gains a letter per view's claims; C3 extends to the hover by `exact.py`; criterion 16 a kept test; the scales a Tier 1 test of the scenes; K1 to K4, C1 and C2 over the states files; the digest | Criteria 4, 6, 8, 16; §8.2.13 N1; decided by the plan |
| D12. Lanes | Lanes A (the map) and B (the plot, table and molecule), after the serial items of the scenes and the reads, joined A then B: about 780 minutes serial, 585 in lanes | Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `783f39a`.

**D1.**
- `web/plugins/views/map/view.ts:mount`'s gesture `hover` says `r = …, z = …`, or a probe's text within 8 px,
  and reads nothing; `scenes.py:MapHead` and `web/src/scenes.d.ts:MapHead` name `marks`, no other read.
- `suites/continuum.py:_probe_mark` gives an element's SICN or gamma through `gui/web/plane.py:mesh_element_at`,
  which builds every element's corners at each call, and the cached `mesh_quality`. `suites/meso.py:_grids` keeps
  each grid by `meso.kept`, keyed by the artefact's hash; `scenes.Grid` holds the edges `r_nm`, `z_nm` and
  `values [nz, nr]`. The gallery's `marks` evaluates `post.fields.field_at` at each probe.
- The maps' reads, each taking `**_view`: `ContinuumSide.region` and `mesh`, `MesoSide.map`,
  `PhysicsSide.conditions`, and the gallery's `field`, `plane`, `outline` and `regions`
  (`.claude/scripts/gui/gallery/gallery.py`).

**D2.** `gui/workbench/suites/__init__.py:SIDES` maps a plugin folder's name to its Python side, which
`app.py:register_own` registers; `views` has none. `interface.Look.text(value, unit)` writes a number in the user's
figures and style.

**D3.**
- `map/view.ts:properties` offers *Colour map*, *Colours from* and *Colours to* for `surface` layers alone; they are
  kept as `Kept.read` and sent by `MapSource.over` as `palette`, `low` and `high`. `PALETTES` lists six maps.
- `scenes.py:field(…, typed=, palette=)`; `_plane_layer` builds a cells bar from `layer["scale"]` and
  `_stops_table(layer["palette"])`, a grid's from `lookup_table(grid.palette)`; `from_plane` takes no colour.
  No suite calls `field`; the gallery's `field` does.
- `plot/data.py:map_scale(values, nodal, typed=)` returns `MapScale(low, high, clipped, signed)`, linear alone;
  `gui/web/analysis.py:map_palette` and `dark_palette` choose the tables.
- `map/draw.ts` maps a surface through `mapper.setScalarRange(bar.low, bar.high)` and cells by
  `mapped(values, table, bar.low, bar.high, …)`; `furniture.ts:bar` places each contour level at
  `(level − low) / (high − low)` and writes the ends' texts.

**D4.** `map/gestures.ts:gestures`'s `down` returns where `event.button !== 0`. `furniture.ts:layout` reserves
`COLUMN = 120` px right of the plot, and below it under 320 px.

**D5.** `map/view.ts`'s `click`, with no mode and a vertex, cut or grip chosen, writes it at the clicked point.
`scenes.d.ts:Marks.writes.clear` is declared; Continuum's *Mesh* (`ContinuumSide.clear`, its probe) and the gallery
name it; `refreshStrip` lists *Pan*, *Probe*, *Cut*, the zooms and *Fit*, and nothing sends `clear`.

**D6.**
- `plot/view.ts:figure` sets `dragmode: false`, `fixedrange: true` on each axis, and each legend `itemclick` and
  `itemdoubleclick` false; `Plotly.react` runs with `doubleClick`, `scrollZoom` and `displayModeBar` off. The strip
  holds *Table* alone. `axisLayout` gives a log axis its `range` in log10 and a square-root axis its roots.
- `stopTheme` redraws on `theme`; `probe()` gives `draws`. `colours()` reads `--canvas-plot` and its ink.
- Plotly 4.3's layout `dragmode` takes `zoom` and `pan`, a legend's `itemclick` `toggle` and `toggleothers`;
  `Plotly.relayout` and `Plotly.toImage({format, width, height, scale})` exist (Context7).

**D7.**
- `scenes.py:TableScene` and `scenes.table` hold each cell as text, with `groups` and no number; twelve callers:
  Molecular one, Study six, Meso one, Physics three, `served.py` one.
- `table/view.ts:drawn` stands a group's header `tr.np-views-group` in its own `tbody`; the source's draw calls
  `body.replaceChildren`, which loses the scroll.
- `forms.py:TableRow` and `workbench-api.d.ts:Row` hold no group; `frame/FormTable.tsx` draws rows as `li` items, a
  folding table's title a button whose hidden rows a field's link unfolds.

**D8.**
- `molecule/view.ts:show` loads where the document or its files' names changed; `load` passes
  `keepCamera: key === shownKey`, always false there.
- `suites/molecular.py:MolecularSide.scene` names the structure `…&v=<stamp>&frame=<k>` and its colours
  `by=<colour>&v=<stamp>-<tint>`, so a colour changes a file's name; with no structure it returns `_empty()` and no
  file. `gui/web/molview.py:scene` aligns the axis to z, the cis leaflet at the membrane's centre plus half its
  thickness, and sets a `camera` node for a side view alone.
- The tools' strip holds the turns, zooms and *Fit*; `showSwitches` appends a second strip, *Molecule switches*.
- Mol* 5.13.1, vendored: `canvas3d.setProps({camera: {mode: "orthographic"}})` and
  `plugin.managers.camera.focusLoci(loci)` (Context7); `helpers.viewportScreenshot` is in the bundle.

**D9.** `chrome.ts:frame` always makes `.np-views-top`; the equations view adds nothing to it, the table only its
filter where asked. `marks.ts` is the plugin's one store of a moving cut. `workbench.state.get` and `set` keep a
plugin's value for the browser tab.

**D10.** `chrome.ts:copyButton` copies a text and says *Copied*, or the browser's refusal. A map's axes, bars and
key are HTML and SVG over the vtk.js canvas, and `renderWindow.captureImages()` returns the canvas alone, as
promises of data URLs (Context7). A plot's `table` cells hold `value` and `text`; an `EquationBlock` holds `latex`.

**D11.** VER-103 (a) to (p) run in `tests/tier1/test_gui_views_map.py`, `test_gui_views_others.py` and
`test_gui_views_linked.py` over the gallery (`gui_views.py:served`), each marked `ci` by `tests/tier1/conftest.py`;
`test_gui_scenes.py` tests the builders with no browser. `exact.py check` compares a page's probes with `field_at`
at 10⁻¹². `views.states.json` is the measures' contract.
