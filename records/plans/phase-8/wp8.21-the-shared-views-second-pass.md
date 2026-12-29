# WP8.21 — The shared views' second pass

**Status: delivered, 14 December 2026.** Drafted at `06fab9c` and finished on 14 December 2026 by Opus 5.5 at `xhigh`, review
fixes at high, each the author's choice; lanes where they pay. Inherits the Phase 8 plan's entry, [the audit's
ledger](audit-ledger.md), [WP8.05](wp8.05-the-shared-views.md), [WP8.20](wp8.20-the-frame-tightened-and-made-robust.md)
and [the design document](../../../docs/design/workbench.md).

**Delivered.** The shared views' second pass (WB-26, WB-85, WB-105, WB-106, WB-111, WB-112; RUL-P8.4-7, RUL-P8.4-8,
RUL-P8.4-12; RUL-8.21-1 to RUL-8.21-3): a map reads the value under the pointer from its opener's `values` read and
measures with a *Ruler* through `views/ruler`, pans with the middle button, moves a chosen mark by *Move* and sends
`clear`; every colour bar takes its colour map, a linear, log or symmetric-log scale and a range in the properties,
served in the bar's coordinate, a range typed from its greater end reversing the colours (REV-8.07-1). Plots zoom, pan
and fit (REV-8.06-2); tables sort, fold their groups and keep their scroll; the molecule keeps its camera by `framing`
and looks along its `axis`; maps and molecules link; copies as CSV and LaTeX, pictures as PNG and SVG. VER-103 (j), (q)
to (x) and VER-102 (s) pass; K1 to K4, C1 to C3 and P1 to P3 met ([the walk](../../design/audit/wp8.21-criteria.md));
the digest's marks in [the review](../../design/reviews/2026-12-14-views.md), REV-8.21-1 and REV-8.21-2 waiting for
WP8.16. Plugin interface still version 0, its breaks in the changelog.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.21 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Five shared views gain the tools the audit found missing. On a map the pointer reads out the value
under it, a ruler measures distances, every colour bar takes its colours, range and a log scale in the settings pane,
and a Move button moves the chosen point by clicks. A plot zooms to a box you drag, pans and fits back; a legend entry
hides or isolates its curve. Tables sort by a column, keep their place while they refresh and fold their groups. The
molecule keeps its camera when you change its look, and gains front, top, bottom, orthographic and focus buttons. Two
maps or two molecules can move together. Plots, tables and equations copy as CSV or LaTeX; maps, plots and molecules
save as pictures, plots also as SVG.

**Cost.** About one to two carried sessions and 8 to 14 agent hours, partly in parallel, and three more
touches: this plan's merge, the digest's marks and the package's merge. No new dependency.

**What could go wrong.** The value under the pointer is asked of the server many times a second; on a large mesh the
readout may trail the pointer. A saved map picture is drawn by the workbench's own code and may differ slightly from
the screen; the digest shows one.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:*
merge: your three answers are built as chosen.

## Execution brief

**Scope.** Ledger lines 2-7, 4.2-2, 4.3-4, 4.6-1 to 4.6-5, 4.6-8 to 4.6-14 and 5-7; REV-8.06-2, REV-8.07-1; WB-106's
sub-header rows for every table. **Depends on** nothing unmerged. **Pointers:** ADR-004's NOTE on the front end rebuilt
(*Plugins*, *Renderers*); QR-16; VER-102, VER-103; WB-06, WB-24, WB-26, WB-67, WB-85, WB-105, WB-106; RUL-P8.4-7,
RUL-P8.4-8, RUL-P8.4-12; criteria 4, 6, 8 and 16; the marks K1 to K4, C1 to C3, P1 and P3. **Amended with the plan:**
WB-85, WB-87; WB-111 and WB-112, new; VER-103 (j), (q) to (x) and its line in Appendix A; VER-102 (s); the Phase 8
plan's entry and criterion 8; the ruling record (RUL-8.21-1 to RUL-8.21-3).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The value under the pointer | A map whose head names a `values` read reads it at the pointer, one read in flight, the newest waiting; the readout adds its `text` after r and z. Continuum's *Mesh*, Meso's maps and the gallery's field name one | RUL-P8.4-12; ADR-004's *Renderers*; decided by the plan |
| D2. The ruler | *Ruler* (key R) on every map: two clicks, or the keys, set its ends; Δr, Δz and the distance come from `views/ruler`; not saved | RUL-P8.4-12; decided by the plan |
| D3. Colour scales | Every bar takes a colour map, a scale (linear, log or symmetric log) and a range as its read's parameters. The server sends values, ends and ticks in the bar's coordinate, as WB-111 defines it. A section per bar in the properties; the bar's ends are buttons that focus their boxes | REV-8.07-1; ledger 4.6-3, 5-7; BC11; WB-111; ruled by the author (RUL-8.21-2) |
| D4. Pointer and column | The middle button pans in every mode; the bars' column fits its content, 96 px to a third of the map | Ledger 4.6-4, 4.6-5; decided by the plan |
| D5. Move and clear | A click on empty canvas deselects; *Move* (key M) moves the chosen vertex, cut or grip to the next click; *Clear marks* sends the marks' `clear` | WB-105; ruled by the author (RUL-P8.4-7); ledger 4.3-4; decided by the plan |
| D6. A plot's zoom and pan | A drag draws a zoom box; *Pan* or Shift and a drag moves; the wheel zooms; *Zoom in*, *Zoom out* and *Fit* as on the map. Each panel's range is kept until *Fit* or a double click, and typed in the properties. A legend entry hides or isolates its series, kept over a read | WB-85; REV-8.06-2; ledger 2-7, 4.6-10; RUL-P8.4-12; ruled by the author (RUL-8.21-1) |
| D7. Tables | A column's head sorts within each group (ascending, descending, as read) by the scene's new `values`, else by text; a valued column takes tabular figures; a group's header folds its rows; sort, folds and scroll survive a read and the filter. A form's table gains `Row.group`, the same foldable rows | WB-106 (RUL-P8.4-8); ledger 4.6-11; decided by the plan |
| D8. The molecule | The camera is kept while the scene's new `framing` is unchanged. One strip: the moves, *Front*, *Top (cis)*, *Bottom (trans)*, *Orthographic*, *Focus picked*, then the switches; the directions from the scene's new `axis`. A scene's new `empty` sentence replaces the canvas | Criterion 16; ledger 4.6-8, 4.6-9; decided by the plan |
| D9. Every view | Every strip holds a tool, none empty. *Link* on a map's and a molecule's strip pins the view: pinned views of a kind share the camera last moved | WB-06 (other pairings pinned by the user); ledger 4.6-12, 4.6-13; decided by the plan |
| D10. Copy and save | A plot: *Copy CSV*, *Copy LaTeX*, *Save PNG*, *Save SVG*; a table: CSV and LaTeX; the equations: LaTeX; a map and a molecule: PNG. A map and a plot save on white at twice the view's pixels, with axes, bars and key. CSV quoted per RFC 4180; LaTeX escaped | WB-26, WB-112; ledger 4.6-14; ruled by the author (RUL-8.21-3) |
| D11. Verification | VER-103 (q) to (x), VER-102 (s); C3 extended to the hover; criterion 16 is VER-103 (w); a Tier 1 test of the scales; K1 to K4, C1, C2; the digest | Criteria 4, 6, 8, 16; §8.2.13 N1; decided by the plan |
| D12. Lanes | Lanes A (items 5 and 6) and B (items 7 to 9), joined A then B | 780 minutes serial, 585 in lanes: 195 saved, a quarter; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `783f39a`; the review's corrections at `484ffef`.

**D1.**
- `web/plugins/views/map/view.ts:mount`'s gesture `hover` says `r = …, z = …`, or a probe's text within 8 px,
  and reads nothing; `scenes.py:MapHead` and `web/src/scenes.d.ts:MapHead` name `marks`, no other read.
- `suites/continuum.py:_probe_mark` gives an element's SICN or gamma through `gui/web/plane.py:mesh_element_at`,
  which builds every element's corners at each call, and the cached `mesh_quality`. `suites/meso.py:_grids` keeps
  each grid by `meso.kept`, keyed by the artefact's hash; `scenes.Grid` holds the edges `r_nm`, `z_nm` and
  `values [nz, nr]`. The gallery's `marks` evaluates `post.fields.field_at` at each probe.
- The suites' map reads take `**_view`: `ContinuumSide.region` and `mesh`, `MesoSide.map`, `PhysicsSide.conditions`.
  The gallery's (`.claude/scripts/gui/gallery/gallery.py`) do not: `field` takes `quantity`, `palette`, `low` and
  `high`, `plane` `mesh`, and `outline` and `regions` nothing, as do their registered functions; `app.py:_unbound`
  answers 422 to a parameter a handler cannot bind. `GET /api/read` passes `dict(request.query_params)`: every
  parameter arrives as a string, so the gallery's `field` calls `float(low)`.

**D2.** `gui/workbench/suites/__init__.py:SIDES` maps a plugin folder's name to its Python side, which
`app.py:register_own` registers; `views` has none. `interface.Look.text(value, unit)` writes a number in the user's
figures and style.

**D3.**
- `map/view.ts:properties` offers *Colour map*, *Colours from* and *Colours to* for `surface` layers alone; they are
  kept as `Kept.read` and sent by `MapSource.over` as `palette`, `low` and `high`. `PALETTES` lists six maps.
- `scenes.py:field(…, typed=, palette=)`, which
  `test_gui_scenes.py:test_scenes_a_head_that_holds_no_finite_number_is_refused` calls with `typed=`; `_plane_layer`
  builds a cells bar from `layer["scale"]` and `_stops_table(layer["palette"])`, a grid's from
  `lookup_table(grid.palette)`; `from_plane` takes no colour.
  No suite calls `field`; the gallery's `field` does. No gallery map holds a cells layer with a bar or an `image`
  layer: `field` draws a surface, `outline` and `regions` lines and domains, and `plane` the Conditions view, its
  mesh by material (`categorical`), with no `grids`.
- `plot/data.py:map_scale(values, nodal, typed=)` returns `MapScale(low, high, clipped, signed)`, linear alone;
  `gui/web/analysis.py:map_palette` and `dark_palette` choose the tables.
- `web/src/frame/commands.ts:focusField(path)` focuses `[data-region="properties"] [data-field=…]`, unfolding a
  folded table; only `app:show-field`, for a tool's case path, reaches it. A plugin runs a host command through
  `WorkbenchApi.commands.execute`.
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
  `Plotly.relayout` and `Plotly.toImage({format, width, height, scale})` exist, and the config's `doubleClick` takes
  false, `reset`, `autosize` or `reset+autosize` (Context7).

**D7.**
- `scenes.py:TableScene` and `scenes.table` hold each cell as text, with `groups` and no number; twelve callers:
  Molecular one, Study six, Meso one, Physics three, `served.py` one.
- `table/view.ts:drawn` stands a group's header `tr.np-views-group` in its own `tbody`; the source's draw calls
  `body.replaceChildren`, which loses the scroll. `keep()` runs after each read and keystroke: it sets every row's
  `hidden` from the filter's words, then hides a group's header whose rows are all hidden.
- `forms.py:TableRow` and `workbench-api.d.ts:Row` hold no group; `frame/FormTable.tsx` draws rows as `li` items, a
  folding table's title a button whose hidden rows a field's link unfolds. `test_gui_frame.py`'s fixture form holds one
  `FormTable`, `rows`, of two rows.

**D8.**
- `molecule/view.ts:show` loads where the document or its files' names changed; `load` passes
  `keepCamera: key === shownKey`, always false there.
- `suites/molecular.py:MolecularSide.scene` names the structure `…&v=<stamp>&frame=<k>` and its colours
  `by=<colour>&v=<stamp>-<tint>`, so a colour changes a file's name; with no structure it returns `_empty()` and no
  file. `gui/web/molview.py:scene` aligns the axis to z, the cis leaflet at the membrane's centre plus half its
  thickness, and sets a `camera` node for a side view alone.
- `MesoSide.scene` builds from `gui/web/meso.py:scene`, which names its files by `scene_stamp` (the atoms' key
  `scene_key`, the charge's hash and the held edit), takes the side view from `molview.study_side_view` (its
  `extent_a`) and returns `Scene(document, files, ring)`; no `MolecularModel` is at hand.
- The tools' strip holds the turns, zooms and *Fit*; `showSwitches` appends a second strip, *Molecule switches*.
- Mol* 5.13.1, vendored: `canvas3d.setProps({camera: {mode: "orthographic"}})` and
  `plugin.managers.camera.focusLoci(loci)` (Context7); `helpers.viewportScreenshot` is in the bundle.

**D9.** `chrome.ts:frame` always makes `.np-views-top`; the equations view adds nothing to it, and the table always
appends its filter's `label`, hidden where no filter is asked. `marks.ts` is the plugin's one store of a moving cut.
`workbench.state.get` and `set` keep a plugin's value for the browser tab.

**D10.** `chrome.ts:copyButton` copies a text and says *Copied*, or the browser's refusal. A map's axes, bars and
key are HTML and SVG over the vtk.js canvas, and `renderWindow.captureImages()` returns the canvas alone, as
promises of data URLs (Context7). A plot's `table` cells hold `value` and `text`; an `EquationBlock` holds `latex`.

**D11.** VER-103 (a) to (p) run in `tests/tier1/test_gui_views_map.py`, `test_gui_views_others.py` and
`test_gui_views_linked.py` over the gallery (`gui_views.py:served`), each marked `ci` by `tests/tier1/conftest.py`;
`test_gui_scenes.py` tests the builders with no browser. `test_gui_plugins.py:test_ver101_h_…` holds
`examples/plugin/src/workbench-api.d.ts` byte for byte the workbench's. `test_ver103_j_…` moves a chosen handle by a
click with no mode. Meso's browser tests, in `test_gui_meso.py`, serve `pore_served`, walked to its charge, and read
a map's scene from the page. `exact.py check` compares a page's probes with `field_at` at 10⁻¹². `views.states.json`
is the measures' contract.

### Implementation details

**Item 1.** `plot/data.py:MapScale` gains `kind` (`linear`, `log`, `symlog`) and `width`, with `coordinate(values)`,
`value_of(c)` its inverse and `ticks()`, as WB-111 defines them, NaN kept and linear ticks none. `map_scale(values,
nodal, *, typed=None, kind="linear", width=None)` takes WB-111's ends, `clipped` where a value lies below log's low;
with none above zero the scale stays linear and the scene notes "No value is above zero: the colours are linear.".
`scenes.py`: `BarColours(palette, kind, low, high, width)`; `colours_of(parameters)` maps each bar to one from
`<bar>.palette`, `.scale`, `.low` with `.high`, `.width`, numbers by `float()`, refusing another scale or a number not
finite in words. `Bar` gains `scale`, `span` (the coordinate's ends the table spans) and `ticks` (`{at, text}`, `at` a
coordinate). `field(…, colours=None)` replaces `typed` and `palette`, the NaN test passing `colours` a NaN end;
`from_plane(…, colours=None, values="")`; every drawn array, contour level and bar is in the coordinate, levels evenly
spaced in it and texted by `value_of`; a user's palette takes `lookup_table(name)` and
`lookup_table(dark_palette(name))`. `Grid.at(r_nm, z_nm)` by `searchsorted`, None outside or NaN. `MapHead.values`;
`hovered(value, text)` through a model. `TableScene.values`, `table(…, values=)` checked per row.
`MoleculeScene.framing`, `axis` (the z ends in Å, cis the high), `empty`. `forms.py:TableRow.group`. Both `.d.ts` files,
and the example's copy, mirror them.

**Item 2.** `suites/views.py:ViewsSide(opened)`, reads `{"ruler": ruler}`: `ruler(context, r0_nm, z0_nm, r1_nm, z1_nm)`
answers `{dr, dz, distance}`, each `context.look.text(…, "nm")`; `SIDES["views"]`. Coordinates, here and in `value`, go
through `float()`, refused in words where not finite. Every map read passes `colours=scenes.colours_of(view)`.
`ContinuumSide.value(context, model, r_nm, z_nm, tool="mesh", **view)`: the element by `mesh_element_at`; by SICN or
gamma `"SICN 0.82"` through `look.text`; by material its legend's name, value null; none, "No element here."; `mesh`
names it. `MesoSide.value` reads the shown tool's grid as `_grids` keeps it, split into `_grid(model, look,
identifier)`, building no plane, answering `"<quantity> <look.text(value, unit)>"`, else "No value here."; `map` names
it. Molecular's scene passes `framing` (its structure's stamp) and `axis` (`molview._extent_a`, made public, where
aligned); Meso's `framing` is `meso.scene_key(model)`, `-alone` added for one subunit, its `axis` `meso.Scene`'s new
`extent_a`, the side view's; both, with no structure, `empty` "No structure yet: choose its file in Prepare structure.".
A `scenes.table` caller that writes a cell from a number passes it in `values`. The gallery: `field`, `plane`,
`outline`, `regions` and their functions take `**view`, `field` losing `palette`, `low` and `high`; a new read `scales`,
opened by `gallery:scales`, a `Plane` of a mesh layer `cells` (`categorical: False`, a bar, eight triangles valued 10⁻³
to 10²) and an `image` layer `grid`, its `Grid` 8 × 8 of r·z; `value` by `field_at`, as `marks`; `molecule` takes
`representation` and `empty`, its `framing` bumped by a new write `refile`, `axis` `(-20.0, 20.0)`; `table` gives
`values`, two groups and a cell `a, "b" _^~\{}`.

**Item 3.** `chrome.ts`: `copyText(text)`, `saveFile(blob, name)` (an `<a download>` on a blob address), a tool's
`disabled`; `csv(rows)`, a field holding a comma, a quote or a line break quoted, its quotes doubled (RFC 4180);
`tabular(head, rows)`, escaping outside `$…$` `\` as `\textbackslash{}`, `^` and `~` as `\textasciicircum{}` and
`\textasciitilde{}`, and `{ } & % # _` by a backslash. `icons.ts`: Lucide's ruler, move, eraser, link,
square-dashed, sheet, sigma, image-down and file-code, each checked against `lucide-static` 1.89.0 (else the nearest
it holds). `cameras.ts`: `pin(kind, id, apply)`, `moved(kind, id, camera)`, `unpin(id)`, as `marks.ts`. The host's
hidden `app:show-property {field}` unfolds the properties pane and calls `focusField(field)`.

**Item 5.** `gestures.ts:down` takes `button === 1` as a pan from any hit. `view.ts`: the hover read, one in flight,
the newest waiting, its value in `probe()` as `hovered`; tools *Ruler* (R), *Move* (M, disabled with nothing
chosen), *Clear marks* where `writes.clear`; a ruler is two points drawn by `drawMarks`; with no mode, a click on
nothing deselects, writing `choose` null for a vertex. `layout` takes the column's measured width. (j)'s test
presses M before its click.

**Item 6.** `properties` gives each bar a section: *Colour map*, *Scale*, *Colours from*, *Colours to*, *Linear
within ±* (symlog), each with its reset; `Kept.bars[bar]`, sent by `MapSource.over`. `draw.ts` maps over `bar.span`;
`furniture.ts:bar` places ticks at `(at − span[0]) / (span[1] − span[0])`, each end a `button` running
`app:show-property`. *Link* pins through `cameras.ts`. *Save PNG*: the drawing at twice its size in the light look,
captured by `captureImages()`, then `Furniture.paint(context, …)` draws the axes, bars, key, labels and marks on a 2D
canvas, `toBlob` saved as `<title>.png`; the look restored.

**Item 7.** `dragmode: "zoom"`, `fixedrange` false, the wheel on, `doubleClick: "reset"` with `plotly_doubleclick`
running *Fit*, legends `itemclick: "toggle"`, `itemdoubleclick: "toggleothers"`; strip *Zoom box* and *Pan*
(modes), *Zoom in*, *Zoom out*, *Fit*; `plotly_relayout` keeps each panel's range and `plotly_restyle` its hidden
series in `workbench.state`, given as `range` and `visible: "legendonly"`; + and − zoom about the chosen point, 0
fits. Properties: *Series*, a toggle each; *Axes*, each axis's from and to. *Copy CSV* by `csv`, the table's columns
and each `Cell.value`, else its text; *Copy LaTeX* by `tabular`; *Save PNG* and *Save SVG* by `Plotly.toImage` of a
figure in the light colours, `scale: 2`.

**Item 8.** A head's `button` cycles ascending, descending and as read (`aria-sort`), by `values`, else
`localeCompare(…, {numeric: true})`, within each `tbody`; a valued column `.np-views-num` (end-aligned,
`tabular-nums`). A group's header is a `button` with `aria-expanded`; a folded group's rows
carry `data-folded`, hidden by the sheet's style, which `keep()` neither sets nor counts. The sort, the folds (in
`workbench.state`), `scrollTop` and `scrollLeft` are applied again after `replaceChildren`. *Copy CSV* (`csv`, `$`
dropped) and *Copy LaTeX* (`tabular`) of the texts. `FormTable.tsx`: a run of one `group` under an `li` header, its
button folding; `focusField` unfolds it as a folded table. The equations' *Copy LaTeX* joins each block's `latex`.

**Item 9.** `show` keys the camera by `framing` (else the files' names): `keepCamera` while unchanged. The strip:
turns, zooms, *Fit*, *Front*, *Top (cis)*, *Bottom (trans)* (from `axis`, the target its middle on the axis, the
distance kept), *Orthographic* (`camera.mode`), *Focus picked* (`focusLoci` of the selection), *Link*, *Save PNG*
(`helpers.viewportScreenshot`), then the switches after a `separator`; no second strip. `empty` stands over the
canvas. *Link* by `cameras.ts` on `didDraw`, a snapshot compared.

**Item 12.** `views.states.json`: a hover, a ruler, a log bar, a zoomed plot, a sorted table, *Top (cis)*;
`exact.py check` compares `hovered` with `field_at`. `render_workbench.py --kit` over it and the suites' states
files, handed back as `RUN`.

**The lanes.**

| Lane | Items | Writes | Tests |
|---|---|---|---|
| A | 5, 6 | `web/plugins/views/map/*`, `test_gui_views_map.py` | `test_gui_views_map.py` |
| B | 7 to 9 | `plot/*`, `table/*`, `equations/*`, `molecule/*`, `FormTable.tsx`, `frame.css`, `test_gui_views_others.py`, `test_gui_frame.py` | `test_gui_views_others.py`; `test_gui_frame.py`'s VER-102 (s) |

No lane edits `chrome.ts`, `icons.ts`, `cameras.ts`, `views.css`, `commands.ts`, a `.d.ts`, `gui_views.py` or the
gallery; each lane's helpers stay in its own test file.

### Work items

- [x] 1. `plot/data.py`, `scenes.py`, `forms.py`, the `.d.ts` files and the example's copy (D1, D3, D7, D8); done
  when `tests/tier1/test_gui_scenes.py` and `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
- [x] 2. `suites/*.py`, `suites/views.py` new, the gallery (D1 to D3, D7, D8); done when `test_gui_scenes.py`,
  `tests/tier1/test_gui_continuum_side.py`, the land's push gate and, `ci`, `test_gui_views_map.py`,
  `test_gui_views_others.py` and `tests/tier1/test_gui_meso.py` pass. **Executor:** main
- [x] 3. `chrome.ts`, `icons.ts`, `cameras.ts` new, `commands.ts` (D3, D9, D10); done when
  `uv run just web` builds with no warning and `test_gui_views_map.py`'s (a) passes. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. `map/gestures.ts`, `map/view.ts`, `map/furniture.ts` (D1, D2, D4, D5); done when
  `tests/tier1/test_gui_views_map.py` passes. **Executor:** np-builder, lane A

  > **Outcome — as planned, with the readout and the ruler settled.** The readout says `r = … nm, z = … nm,
  > <server text>`; a probe within 8 px still wins, and a value shows only while it names the point last read. The
  > ruler's clicks take the raw pointer point; its keys start at the centre rounded to 0.01 nm and step 0.01 nm
  > (0.1 nm with Shift); Escape drops a half-set ruler, and in no mode a set one; *Clear marks* drops it too. *Move*
  > is disabled until a cut, vertex or grip is chosen, and the mark stays chosen after its move. A middle press
  > alone is never a click. The column is its one-line width, ticks included, held between 96 px and a third of the
  > map, so the potential's map at 1440 px is about 300 px wide. For item 13's changelog: a click on empty canvas
  > with a mark chosen now lets it go instead of moving it there; *Move* (M) moves it (WB-105).
- [x] 6. `map/view.ts`, `map/furniture.ts`, `map/draw.ts`, `map/map.css` (D3, D9, D10); done when
  `test_gui_views_map.py` passes. **Executor:** np-builder, lane A

  > **Outcome — as planned.** Each bar's fields are `bar:<bar>:{palette,scale,low,high,width}`, an end's button
  > runs `app:show-property` on `bar:<bar>:low` or `:high`, and resetting *Scale* drops the width. A log tick's text
  > that crosses another is hidden but kept in the page. *Save PNG* reads the light look by setting
  > `data-theme="light"` on the root and restoring it in the same task; vtk.js's capture is asynchronous, so a dark
  > map shows its light drawing for about one frame. *Link* passes a camera on a pan, zoom, fit, centre or a handle
  > brought into view, not on a resize; the tab keeps the pin as `kept.linked`, dropped when the view closes.
  > `probe()` gains `hovered`, `ruler`, `readout`, `bars`, `coloured` and `linked`.
- [x] 7. `plot/view.ts`, `plot/plot.css` (D6, D10); done when `tests/tier1/test_gui_views_others.py` passes.
  **Executor:** np-builder, lane B

  > **Outcome — as planned.** A double click fits every panel; each panel's range is kept in the axis's own values
  > under `plot:<view id>`. Plotly 4.3.1, checked by (u) and (x): with `dragmode: "zoom"`, Shift and a drag pans
  > unaided, and `toImage` at `scale: 2` gives an SVG twice the plot's size. The gallery holds no plot of two
  > series, so the legend tests reroute the I-V chart's read (`page.route`) to add one; a gallery chart of two
  > series would let a later package drop the reroute.
- [x] 8. `table/view.ts`, `equations/view.ts`, `FormTable.tsx`, `frame.css`, the frame test's fixture (D7, D10);
  done when `test_gui_views_others.py` and `tests/tier1/test_gui_frame.py`'s VER-102 (s) pass. **Executor:**
  np-builder, lane B

  > **Outcome — as planned.** *Copy CSV* and *Copy LaTeX* copy the rows shown, sorted and filtered, the CSV
  > without `$`; the equations' *Copy LaTeX* joins blocks with a blank line. The frame test's fixture gains a
  > table `parts` with groups, served by `panes:served` at `panes.parts`.
- [x] 9. `molecule/view.ts` (D8 to D10); done when `test_gui_views_others.py` passes. **Executor:** np-builder, lane B

  > **Outcome — the document's own `camera` node counts as framing.** Taken literally, D8 broke Molecular's
  > VER-106 (m): its clip adds a side-view `camera` node without changing `framing`, so the camera stayed in front
  > of the cut. The view keys its framing on both, and `scenes.d.ts` and `scenes.py` say so. *Front* looks from the
  > side a cut opens, else across the axis; *Top (cis)* and *Bottom (trans)* aim at the axis's middle, keep the
  > distance and take (0, 1, 0) as up. A pinned view passes its camera on once it moves by more than 10⁻⁶ Å, and
  > the empty view disables its strip. For item 13's knowledge note, Mol* 5.13.1 as vendored
  > (`src/nanopnp/gui/web/assets/molstar/molstar.js`, Canvas3D's commit and reset): a reset asked by
  > `requestCameraReset`, or by Mol* when a scene is drawn anew, runs only at the next `Canvas3D.commit`, and
  > `commit(true)` runs it at once; `props.camera.manualReset` stops Mol*'s own resets and its `radiusMax`
  > updates, so each load holds it on, commits at once and sets the reach as `boundingSphere.radius ×
  > sceneRadiusFactor`; Mol*'s fit keeps the camera's direction. Tested by (w)'s two camera tests. The taller
  > strip moved Meso's canvas by about 3.5 px, so VER-107 (f)'s first click picked the uncharged `A:117`; the
  > join made `_click_a_residue` take only a pick with a row in the residues table.
- [x] 10. Join lanes A and B (D12); done when both lanes' commits are on the branch and it lands. **Executor:** main

  > **Outcome — no conflict.** From the fan-out to each lane's last commit: lane A 27 minutes, lane B 61, against
  > D12's 780 minutes serial and 585 in lanes.
- [x] 11. Compaction checkpoint. **Executor:** main
- [x] 12. The measures (D11): `views.states.json`, `exact.py`, a `RUN`, K4's walk, a miss fixed or put to the author
  (RUL-P7.1-8); done when `docs/design/audit/wp8.21.json` holds them and the land's push gate and
  `test_gui_views_linked.py` pass. **Executor:** main

  > **Outcome — every mark met, two faults fixed and one measure corrected.** The `RUN` at `07a1eedc` met K1, K2,
  > C1 to C3, K7 and P1 to P3; C3's hover compares the map's value at each of 20 points with `field_at`, relative
  > error 0. K3 missed in Molecular and Study, a sorting head's button left half outside its scrolled table by
  > Chromium, and K4's walk found a copy's *Copied* said only in the hidden tooltip; both fixed at `2cedc60c`. K11
  > counted a strip's separators as the dock's, which the kit no longer does. One look, an inverted colour range
  > taken as typed, goes to the digest ([the walk](../../design/audit/wp8.21-criteria.md)).
- [x] 13. Records: the ledger, REV-8.06-2 and REV-8.07-1 fixed, `changelog.d/` (the interface's breaks),
  `docs/guide/plugins.md`, a knowledge note, `current.md`; done when the code and review say so. **Executor:** main

  > **Outcome — VER-106 (m)'s whole-file failure was its probe's.** After (e), (f) or (h) the restored dock mounts six
  > molecule views, and the clipped scene took 2.2 s to draw, longer than `still`'s 1 s; `front` took its cut from the
  > scene being loaded and picked the unclipped drawing still on the canvas, 7 atoms in front of the plane. It now takes
  > the cut from the scene last shown, and the whole file passed three runs in a row. The knowledge note records Mol*'s
  > part: the old scene stands while `loadMvsData` builds, and `didDraw` replays its last frame.
- [x] 14. The digest (`/np-gui publish`); done when its marks are collected. **Executor:** main

  > **Outcome — twelve cards kept, the inverted range reversed.** Round 2 of the topic `views` ([its cards](../../design/views/round-2/picks.json)),
  > against WP8.05's round 1: one feel card and twelve change cards, the D-rows on screen and item 12's inverted
  > range, which asks keep, refuse or swap. Shot at `ef93a910` by `render_workbench.py --kit <r> --states
  > views.states.json --only k1 --shots <r>/shots` (K1 0 of 40 runs failing), the states file gaining
  > `map-inverted`. The saved map's card sets the screen's map (its `.np-map`, 932 × 709 px) beside the picture
  > *Save PNG* wrote, scaled to the same size; the two agree but for thinner contours.
  > [The record](../../design/reviews/2026-12-14-views.md): twelve of 13 cards `keep`, `range-inverted` `change`.
  > A range typed from its greater end now reverses the colour map, the bar keeping its lesser end at its foot
  > (`Bar.reversed`; WB-111 and VER-103 (t) amended), and `map-inverted` types 50 to −50 mV so that the shot shows
  > it. Two notes on kept cards are review items for WP8.16: REV-8.21-1, *One subunit* as an icon, and REV-8.21-2,
  > one *Export* button.

  > **Outcome — the review found three faults and fixed them.** [The report](../../code_reviews/wp8.21-2.md): a map
  > mounted already linked lost the shared camera to its first fit; a log scale's tick loop overflowed for a typed high
  > end of 1e308 or more; a log bar marked both ends clipped (`Bar.clipped_ends` now says which); *Copy CSV* and
  > *Copy LaTeX* copied rows a fold hides; hidden ticks widened the bar's column. One test outside the scope was
  > dropped. Open: none. Measured (`usage.py --summary`): 6.8 agent hours, 7 touches, 20 sub-agents, against the
  > planned 8 to 14 agent hours.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_gui_scenes.py` | 1 | VER-103's scenes | Its `fields` fixture; the scales' ends, coordinates and ticks' texts against numpy and `Look.text`; `Grid.at` on a hand grid | Exact |
| `tests/tier1/test_gui_continuum_side.py` | 1 | C3 | Its `bench` fixture, the charged tube's mesh built; `value`'s value against the probe's at one point | Exact |
| `tests/tier1/test_gui_meso.py` | 1, `ci` | C3 | `pore_served`; `meso/value` inside the density's grid against the map scene's `image` value at that cell, and outside | 10⁻⁶ relative (float32) |
| `tests/tier1/test_gui_views_map.py` | 1, `ci` | VER-103 (j), (q) to (t); (x) for maps | `gui_views.served`, the gallery over `solved`, (t) on `scales`; the map's `probe()`; `field_at` at the point sent; writes by `page.on("request")`; `page.expect_download()` | (q) 10⁻¹² of the largest nodal size, as (c); else exact |
| `tests/tier1/test_gui_views_others.py` | 1, `ci` | VER-103 (u) to (w); (x) but maps | The same gallery; Plotly's laid-out ranges; the rows' order; Mol*'s camera snapshot; the clipboard, granted; `page.expect_download()` | Exact; a kept camera's position within 10⁻⁶ Å |
| `tests/tier1/test_gui_frame.py` | 1, `ci` | VER-102 (s) | The module's fixture plugin, a second table with groups | Exact |

Run with `uv run pytest <file>`, the browser's with `NANOPNP_REQUIRE_BROWSER=1`; the marks by kept scripts.

### Out of scope

- *Mesh parts* in one table: WP8.27. The grid sent again, vtk.js's objects deleted: WP8.15. Charge map's probe:
  WP8.26. The results tree's views: WP8.12.

### Open questions

None.
