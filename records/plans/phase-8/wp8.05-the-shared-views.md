# WP8.05 — The shared views

**Status: delivered, 8 December 2026.** Written on 7 December 2026 by Fable 5.2 at high effort, on the code at
`331dc64`; reviewed by Opus 5.5 at xhigh.

**Delivered.** The workbench's own plugin `views` and its four kinds, `views:map`, `views:plot`, `views:molecule`
and `views:equations`, each opened by any plugin over a read that returns a scene of `gui/workbench/scenes.py`,
typed in `scenes.d.ts` (ADR-004's *Plugins* and *Renderers*; IF-09; QR-13, QR-16; CON-07, CON-09; WB-26, WB-57,
WB-65, WB-74; RUL-8.05-1, RUL-8.05-2). VER-103 passes in `tests/tier1/test_gui_views_map.py`,
`test_gui_views_others.py` and `test_gui_views_linked.py`; the scenes in `test_gui_scenes.py`. Every mark is met
([the record](../../design/audit/wp8.05.json); [the walk](../../design/audit/wp8.05-criteria.md)). The digest's
verdicts are in [its record](../../design/reviews/2026-12-08-views.md): the edges follow a dragged corner, the
strips are Lucide's icons with tooltips, one *Pan* mode. REV-8.05-1, REV-267 and REV-275's point 4 are fixed;
REV-8.05-2 (a constraint solver, WP8.07) and REV-8.05-3 (the frame's icons) stay open. Live: the scene types and
`Marks` are the plugin interface, version 0; `views.states.json` is the measures' contract.
Inherits the Phase 8 plan's entry and criteria 4, 6 and 8, [WP8.03's ground](wp8.03-the-ground.md),
[WP8.04's frame](wp8.04-the-frame.md), [the map's report](../../design/trial/map-report.md) and
[the design document](../../../docs/design/workbench.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** This step builds the four views every suite will open: the map of the pore's radial
plane, a plot of one quantity against another, the molecule and the equations. No suite uses them yet, so
the workbench looks the same after this step; Physics, the next step, first shows them. The map draws every
picture today's screens draw there, and a field's values straight from the solve's own points. You drag a
cut's line across a map and its plot follows as you drag, as you ruled. The colour bar is drawn by the
workbench itself, outlined, with nothing over its ends. Every value shown comes from the library, in your
number and colour settings. Other people's plugins can open the views too.

**Cost.** One carried session, 11 to 15 agent hours, and about seven times you act: two questions, this
plan, the digest and the merges. The package to download grows by about 3.5 MB.

**What could go wrong.** On a large solve the plot can trail a dragged cut by a tenth of a second or more;
the speed checks report it. A field map's opening colour range is taken from the solve's points, so it can
differ a little from today's map. A suite may need a layer this step did not foresee; its own step adds
it. The moving pictures show one scripted gesture, not your own hand.

**Your call.** None open: you ruled the cut's drag and the digest's form. *Recommendation:* merge this plan.

## Execution brief

**Scope.** The Phase 8 plan's WP8.05 entry. **Depends on** nothing unmerged. **Pointers:** ADR-004's NOTE on the front end rebuilt, its
*Plugins* and *Renderers*; IF-09; QR-13, QR-16; CON-07, CON-09; WB-21, WB-23, WB-24, WB-26, WB-44, WB-57, WB-65;
RUL-8.02-3, RUL-P8.3-4 to RUL-P8.3-7; REV-267, REV-275; criteria 4, 6 and 8 (K1 to K4, K7, K11, C1 to C3, P1
to P3). **Rulings:** [RUL-8.05-1 and RUL-8.05-2](../../../specification/history/wp8.05-the-shared-views.md).
**Amended with the plan:** VER-103, new, and Appendix A; §7.6's NOTE on the front end's build; ADR-004's
*Plugins* and *Renderers*; §2.6's NOTE; the design document's live link 3 and WB-74.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One plugin | `views`, the project's own, registers `views:map`, `views:plot`, `views:molecule` and `views:equations`. Each renderer is a chunk imported at a kind's first mount | ADR-004's *Renderers*; measured, *Grounding*; decided by the plan |
| D2. The contract | A view's subject names `source`, a read `<plugin>/<name>`; its other keys are that read's parameters. The read returns a scene, built by `gui/workbench/scenes.py` and typed in `web/src/scenes.d.ts`, both of the plugin interface, version 0 | ADR-004's *Plugins*; RUL-P8.3-6; decided by the plan |
| D3. The numbers | The page draws float32 arrays in display units and shows only the server's text, in the user's figures and number style. A probe's and a table's value, the colour tables, the ranges and the contour levels are the server's. The page computes positions and axis ticks alone | QR-13; criterion 8; decided by the plan |
| D4. The map's layers | Every kind `plane.Plane` holds, and a field's nodal surface with its contours: `surface`, `cells`, `grid`, `lines`, `regions`, `points`, `labels`. A raster is a `grid` of values, never a PNG. A field's range is `map_scale` over its nodes; a signed one's map follows the user's charge colours | ADR-004: every (r, z) view; RUL-8.04-1; decided by the plan |
| D5. The marks | Probes, cuts, an outline's vertices and a pick are the opener's: a light read lists them, a named write moves one, a topic redraws. A click places a probe or a cut, as the strip says; the write rounds to 0.01 nm | The design's live link 3; K5; decided by the plan |
| D6. The cut's drag | The line follows the pointer. While it moves, a plot that follows the cut reads again at the pointer's place, one read in flight; the release writes. Arrow keys and a typed value write each step | Ruled by the author, RUL-8.05-1; REV-267 |
| D7. A view's chrome | Each view draws its tools' strip and readout line; a map draws its axes and colour bar as HTML over the canvas, the bar outlined at 3:1. What is saved stands in `properties()`. Every pointer action has a key | WB-65; WB-26; REV-275's point 4; QR-16; decided by the plan |
| D8. Plot, molecule, equations | Plotly draws `chart.Chart` as it is, toolbar and hover label off, with a table of its values. Mol* draws a MolViewSpec document whose files arrive in the scene. KaTeX draws the LaTeX of `physics/terms.py` with MathML | WB-57; WB-44; decided by the plan |
| D9. The build | vtk.js 38.2.13 and plotly.js-dist-min 4.3.1 pinned in `web/`. Mol* and KaTeX are the vendored files, copied unmodified. The licence guard reads what a build bundled, not what npm installed | CON-09; §2.6; decided by the plan |
| D10. Verification | VER-103, a kept browser test on the state `solved`; a Tier 1 test of the scenes; kept scripts measure the marks; `np-reviewer` walks K4 | Criteria 4, 6, 8; §8.2.13 N1; decided by the plan |
| D11. The digest | About eight cards: a still of each view, one dark, and four moving pictures, each card one plain question | Ruled by the author, RUL-8.05-2 |
| D12. Lanes | Lanes A (items 2, 3) and B (items 4 to 6), joined A then B: serial 762 minutes, lanes 551 | RUL-p722-1, RUL-p722-2; decided by the plan |

### Grounding

Facts at `331dc64`.

**D1, D9.**

- `web/build.mjs` builds each folder of `web/plugins/` with `lib: { formats: ["es"], fileName: () => "index.js" }`
  and writes `plugin.json` with `styles: []`; only `about` exists. Its `licences()` lists
  `npm ls --omit=dev --all`, the installed packages.
- Measured on a scratch package with Vite 8.4.1: a lib build with three dynamic imports writes `index.js`, 226
  bytes, and a hashed chunk each; with `rolldownOptions.output.minify` the vtk.js chunk is 0.84 MB (0.24 MB
  gzip), Plotly's 4.63 MB (1.57 MB gzip); `build.minify: true` alone leaves Plotly at 6.45 MB.
- `@kitware/vtk.js` 38.2.13 installs over 60 packages, among them `argparse` (Python-2.0) and `caniuse-lite`
  (CC-BY-4.0), which no build bundles. The trial's seven imports bundle `@kitware/vtk.js`, `d3-array`,
  `d3-color`, `d3-format`, `d3-interpolate`, `d3-scale` (ISC), `fast-deep-equal`, `gl-matrix`, `seedrandom`
  (MIT) and `spark-md5` (`(WTFPL OR MIT)`). `web/licences/index.json` allows neither an `OR` nor WTFPL.
- `src/nanopnp/gui/web/assets/molstar/` holds `molstar.js` (5.27 MB), `molstar.css`, `LICENSE.molstar`;
  `assets/katex/` holds `katex.min.js`, `katex.min.css`, `LICENSE.katex` and `fonts/`, 20 `.woff2` the sheet
  names as `url(fonts/…)`. Each `NOTICE.md` records their SHA-256, which
  `test_gui_screens.py:test_con09_the_vendored_libraries_are_unmodified` checks. Importing KaTeX's CSS through
  Vite inlines 60 fonts, 1.46 MB.
- `gui/workbench/app.py:plugin_file` serves any file of a plugin's folder, its type by its extension; no
  content-security header is set. `loader.ts` links a listed plugin's `styles`.

**D2, D3.**

- `workbench-api.d.ts`: `server.read` and `server.arrays` take `<plugin>/<name>`; `views.open(kind, subject)`
  makes the id `kind?key=value…`, which the workspace saves and restores.
- `gui/workbench/interface.py:Arrays` sends named arrays and a JSON head that refuses NaN; `Context` holds
  `project` and `topics`, no setting; `app.py:install`'s read and write make it. `frame.py:_style` reads
  `significant_figures` and `number_style` from `opened.settings`, the two that
  `gui/web/numbers.py:shown(value, unit, figures=, style=)` writes a number with.
- `post/fields.py`: `field_values(fields, quantity)` returns `(points_m, cells, values)`, six or ten nodes a
  cell; `subdivided(cells)` returns linear triangles over the same points; `field_at` returns float64, NaN
  outside. `field_unit` gives a field's SI unit, `core/quantities.py:shown` its display unit and factor.
- `plot/data.py`: `map_scale(values, nodal)`, `fluid_outline_nm`, `axial_cutline` (400 points),
  `fields_lumen_nm`; `gui/web/analysis.py:pore_window`. `gui/geometry.py:lookup_table(palette)` returns uint8
  RGBA rows, 256, or 255 for the diverging maps. `analysis.py:field_map` picks a map by `_palette`, a signed
  scale's by `positive`, which `tools.py:charge_colours` reads from the user's `charge_colours`;
  `dark_palette` gives its dark pair.

**D4, D5.**

- `gui/web/plane.py:Plane` is `frame`, `axes`, `extent_nm`, `layers`, `notes`, `point_pick`; a layer is a dict
  of kind `line`, `polygon`, `domain`, `image`, `mesh`, `points` or `label`, its points flat lists in nm. It
  imports no NiceGUI. `physics_plane(case, store, "conditions")` returns lines by role and the domains, or with
  `mesh=True` the stored mesh in their place.
- Today a click is rounded in `analysis_tools.py:on_point`, `round(abs(r), 2)`; the cut is `cut_r_nm`, a line
  at one r.
- The trial's map (`093fcad4:spikes/wp8.02/plugins/fields/src/`, a reference, not code to copy): `vtk-route.ts`
  builds one `vtkPolyData` with point scalars, a 256-entry `vtkLookupTable`, line actors for mesh, isolines
  and outline, a parallel camera set from the window, its interactor unbound; `furniture.ts` draws axes,
  ticks and the bar as HTML and SVG, in margins of 64, 16, 12 and 48 px beside a 120 px column for the bar;
  `gestures.ts` pans from the first move and zooms about the pointer. Its cut had no handler.

**D7, D8.**

- `workspace.ts:ViewWidget` mounts a kind once and calls `resize` when shown; `main.tsx`'s
  `__nanopnp.state()` gives `mounts`, `revs`, `probes` and `properties`. The frame draws no strip.
- `gui/web/chart.py:Chart.json()` gives `panels`, `series`, `bands`, `rules`, `notes`, `omitted`, `label`; an
  axis is `linear`, `log` or `sqrt`. `plane.py:electrolyte_chart` has two panels, a `sqrt` axis, a band and a
  rule; `analysis.py:iv_chart` and `cut_chart` build the others.
- `gui/web/molview.py:scene(model, structure_url=, annotation_url=, …)` returns a MolViewSpec document;
  `assets/bridge.js` calls `molstar.Viewer.create` with nine panels off and `viewer.loadMvsData(text, "mvsj")`.
  `settings.py` declares `viewer_background`.
- `physics/terms.py:written(terms, in_force)` returns `Written` records with `equation`, `defines`, `notes`.

**D10.**

- `states.py:boot("solved", work)` solves the charged tube, sweeps its bias and compares two runs: 26.9 s
  here on one thread. `test_gui_screens.py` has `_start`, `_launch`, `_stop`, `CLI` and `BROWSER_ARGS`, which
  draws WebGL in software; `test_gui_frame.py:_serve` starts a state with a fixture distribution written by
  `tests/conftest.py:write_extension_distribution`. `test_analysis.py:_populated` fills a model's state on a
  meshed pore with no solve.
- A state's project lies in a temporary folder the server makes.
  `analysis.py:AnalysisModel(project).choices(study)` lists a study's runs, newest first.
- `kit.cjs --phase frame --states <file>` measures K1 to K3 and K11 over a states file, its checks naming
  `boards:` commands; `frames.cjs` (C1, C2, K7, P2) and `kit.cjs`'s P1, P3 and C3 name the trial's commands
  and view ids. `exact.py check` compares a page's probes with `field_at` at 10⁻¹².
- `fixture.sh` fetches or solves 2WCD's `trial` run, 110,000 triangles, into `<git common dir>/wp8.01/fixture`;
  the solve takes 36 minutes. `digest.py build` copies each pick's PNG.

### Implementation details

```text
web/plugins/views/plugin.json  index.ts  source.ts  marks.ts  chrome.ts  views.css
web/plugins/views/map/view.ts  scene.ts  draw.ts  furniture.ts  gestures.ts  map.css
web/plugins/views/plot/view.ts  plot.css   molecule/view.ts   equations/view.ts
web/src/scenes.d.ts            src/nanopnp/gui/workbench/scenes.py
.claude/scripts/gui/gallery/gallery.py  index.js    views.states.json  clips.py
tests/tier1/gui_views.py
```

| Lane | Items | Writes | Its tests |
|---|---|---|---|
| A | 2, 3 | `web/plugins/views/map/` | `test_gui_views_map.py` |
| B | 4 to 6 | `web/plugins/views/plot/`, `molecule/`, `equations/`; `docs/guide/plugins.md`; `examples/plugin/` | `test_gui_views_others.py`, `test_gui_plugins.py` |

Every other file is item 1's or the join's.

**The build** (item 1). `web/plugins/<name>/plugin.json` may hold `styles` and `copy`, a list of `{from, to}`
from the repository's root; `build.mjs` copies each, refuses a missing one, and writes the built
`plugin.json` with `styles`; `views`' are `views.css`, `map/map.css` and `plot/plot.css`. Plugin builds set
`rolldownOptions.output.minify`. `licences()` takes the packages whose modules a build rendered
(`renderedLength > 0`, by the last `node_modules/<package>` of each id) and takes an SPDX `OR` when one side is
allowed. `views` copies the two Mol* files, KaTeX's two to `katex/` and its fonts to `katex/fonts/`, and both
licences to `static/licences/`.

**The scenes** (item 1). `scenes.py` holds Pydantic heads that mirror `scenes.d.ts`, and:

```python
def field(fields, quantity, *, look, window_nm=None, typed=None, palette=None, marks="", topics=()) -> Arrays
def from_plane(plane, *, look, grids=None, marks="", topics=()) -> Arrays
def marks(*, probes=(), cuts=(), vertices=None, writes) -> dict
def plot(chart, *, look, topics=(), follows=None) -> dict
def molecule(document, files, *, background, topics=()) -> dict
def equations(written, *, topics=()) -> dict
```

A map's head:

```ts
interface MapHead { title: string; axes: [string, string]; window_nm: [number, number, number, number];
  layers: Layer[]; bars: Record<string, Bar>; marks?: string; topics: string[]; notes: string[] }
interface Bar { quantity: string; unit: string; low: number; high: number; low_text: string;
  high_text: string; clipped: boolean; light: string; dark: string }   // names of uint8 [n, 4] arrays
type Layer = { id: string; title: string; shown: boolean } & (
  | { kind: "surface"; points: string; triangles: string; values: string; bar: string;
      contours: { levels: number[]; texts: string[] } }
  | { kind: "cells"; points: string; triangles: string; values: string; bar?: string; palette?: string[];
      legend?: string[] }
  | { kind: "grid"; r: string; z: string; values: string; bar: string }
  | { kind: "lines"; points: string; segments: boolean; role: string }
  | { kind: "regions"; rings: string[]; role: string; pick?: string }
  | { kind: "points"; points: string; role: string; colours?: string[] }
  | { kind: "labels"; labels: { text: string; at_nm: [number, number] }[] })
interface Marks { probes: { r_nm: number; z_nm: number; value: number | null; text: string }[];
  cuts: { id: string; axis: "r" | "z"; at_nm: number; text: string }[];
  vertices?: { points: [number, number][] };
  writes: { probe?: string; cut?: string; vertex?: string; pick?: string; clear?: string };
  topics: string[] }
```

> **Outcome — the seam's contract, item 1.** A map reads its `marks` with its own parameters and again on the
> marks' own `topics`; `scenes.d.ts`'s `MarkWrites` gives each write's values (`probe {r_nm, z_nm}`, `cut {id?,
> axis, at_nm}`, `vertex {index, r_nm, z_nm}`, `pick {id}`, `clear {}`). `source.ts`'s `Source` reads a view's
> scene, shows a refusal, listens on the scene's topics and keeps one read in flight, the newest waiting (D6);
> each kind's `mount(element, context, workbench)` is its chunk's export. `from_plane` takes a `title`, and a
> `Grid`'s `r_nm` and `z_nm` are the quads' edges. The gallery's reads write a run's fields file where it is
> missing, and its cut's plot is in the display unit, as the map is.

> **Outcome — the lanes, items 2 to 7.** A field's map sends a `surface` bar's colour map and typed range as its
> read's parameters `palette`, `low` and `high` (`scenes.d.ts`, the guide). A dragged cut calls `marks.moving(id,
> at)` at 0.01 nm, and `moving(id, null)` once the release's write has returned and the marks are read again;
> the plot reads with `follows.parameter` set meanwhile. The map's `probe()` adds to the plan's names `shown`,
> `chosen`, `pending`, `tool`, `theme`, `camera`, `plot` (a page box) and `frames`; its element is `.np-map`, role
> `application`; its SVG marks carry `data-cut`, `data-probe`, `data-vertex`; its form's ids are `layer:<id>`,
> `bar:<bar>:palette|low|high` and `cut:<id>`, for item 8's `views.states.json`. The plot's `probe()` is `{draws,
> series, points, follows, table}`. The map draws every line solid, roles told apart by colour and width: vtk.js
> lines have no dash. The molecule and the equations add their rules in a `<style data-np-views=…>` at their
> first mount, not in `views.css`. The gallery keeps one set of marks for every map, so the potential's map
> lists the outline's vertices once the outline's map has read them. VER-103 (h) is split: the map's half in
> `test_gui_views_map.py`, the molecule's in `test_gui_views_others.py`; (d)'s following plot is in
> `test_gui_views_linked.py`. The example plugin gains the read `debye` and the command `example:plot`, for
> item 9's changelog; it imports `nanopnp.core.scaling.debye_length_nm` and `nanopnp.gui.web.chart`, which are
> not public: the ship's review judges whether an outside plugin should. The lanes joined with no conflict.

Points are float32 pairs (r, z) in nm, triangles uint32, values float32 in the display unit, NaN drawn clear.
`field` takes `field_values` and `subdivided` as they are, the window from `pore_window`, twelve levels at
`low + (i + 0.5)(high − low)/12`, the outline from `fluid_outline_nm`, the mesh's edges as a `lines` layer not
shown, and both tables from `lookup_table`: `palette`, else as `field_map` picks for `look`.
`from_plane` maps `line` and `polygon` to `lines`, `domain` to `regions`, `mesh` to `cells`, `points` and
`label` to theirs, and an `image` to the `grid` its id names in `grids`, or refuses. A plot's scene is
`Chart.json()` with `topics`, `follows: { cut, parameter } | null` and `table: { columns, rows }`, each cell
`{ value, text }`. `Context` gains `look`, the user's figures, number style and charge colours, filled by
`app.py:install` from `opened.settings`; each text is `numbers.shown`'s in it.

**The plugin** (item 1). `index.ts` registers the four kinds; each `mount` awaits `import("./<kind>/view")`,
a stub in item 1. A view reads its `source` (D2), shows a refusal through `views.refused`, listens on the
scene's `topics`, and calls `workbench.drawn` after each draw. `marks.ts` is one store for the plugin:
`moving(cutId, at_nm | null)` and `onMoving`. `chrome.ts` builds the strip, a `toolbar` of the view's
commands, and the readout, a polite live line.

**The map** (items 2, 3). `draw.ts` holds vtk.js: one poly data and mapper per coloured layer through one
lookup table per bar, point scalars interpolated before mapping for a `surface`, cell scalars
(`ScalarMode.USE_CELL_DATA`) for `cells` and a `grid`'s quads; line actors for `lines`, contours and
regions' rings; a parallel camera set from the window, one nm equal on both axes; no interactor of vtk's.
The theme picks the table and `tokens.css`'s colours. Marks, labels, axes and the bar are `furniture.ts`'s;
under 320 px wide the bar stands below the map. Keys, on the map's `application` element: arrows pan a tenth
of the window, `+` and `-` zoom, `0` fits, `p` and `c` start a probe or a cut at the centre, arrows then move
it by 0.01 nm (Shift, 0.1), Enter places it, Escape leaves; `[` and `]` choose a vertex or a cut, arrows move
it. `properties()` gives each layer's toggle, each bar's map and typed range, and each cut's position; the tab
keeps them by view.
`probe()` reports `{ layers, triangles, range, probes, cuts, vertices, pixels, frames, canvasCreated,
contextLost }`.

**The others** (items 4, 5). The plot: one Plotly subplot per panel, `displayModeBar: false`,
`hoverinfo: "none"`; a `sqrt` axis plots the root with `tickvals` at the roots and `ticktext` in the axis's
units; bands and rules are layout shapes; the readout names the hovered or key-chosen point; *Table* shows the
scene's `table`. While `marks.onMoving` names its cut it reads `source` again with `parameter` set (D6). The
molecule: `molstar.js` by one script element from `plugin.asset`, the viewer with `bridge.js`'s options, each
`files` name in the document swapped for a blob address, then `loadMvsData`, its background the scene's;
arrows turn 10°, Shift pans, `+` and `-` zoom; `probe()` reports `{ builds, canvases, canvasCreated,
contextLost, draws }`. The equations: `katex.min.js` and its sheet from `katex/`, each block
rendered with `output: "htmlAndMathml"`, `throwOnError: false`.

**The gallery** (item 1). A fixture distribution in plain JavaScript, installed by `gui_views.py` and
`render_workbench.py`. Its commands open each view; its reads are `run`, the run's folder, `field`, `marks`,
`cut`, `plane` (`physics_plane`), `outline`, `chart` (`electrolyte`, `iv`), `molecule` and `equations`; its
writes `place`, `move-cut`, `move-vertex` and `clear` keep the marks in memory and name `gallery:marks`. A
run is the open project's newest, or under `NANOPNP_GALLERY_FIXTURE` the fixture's `run`, outline and prepared
structure.

**The measures** (item 8). `kit.cjs` and `frames.cjs` take their commands, view ids and probe names from
`views.states.json`; `exact.py check` also compares a cut's and a table's values with `axial_cutline`.
`clips.py` plays a state's gesture in Playwright, shoots a frame each 100 ms and writes an animated PNG with
Pillow. Start `fixture.sh` first.

> **Outcome — the measures, item 8.** `render_workbench.py --kit <out> --states gallery/views.states.json`
> measures K1 to K3, K11, C3, P1 and P3, and `--frames` C1, C2, K7 and P2, on the fixture's map of 438,776 linear
> triangles; a server marked `fixture` has the gallery read the trial's run. The states file names its key
> actions' checks itself, and its four clips are `clips.py`'s. Every mark is met
> ([the record](../../design/audit/wp8.05.json)), measured again after the walk's fixes: C1 1.1 to 2.3 s, C2
> median 29.4 ms and p95 46.8 ms, K7 94 and 124 ms, P2 30 and 30 ms, C3 a difference of 0 at 20 probes and along
> three cuts, each table row the server's text, the six regions in 16 presses of Tab and 18 of Shift+Tab. K4's
> walk ([wp8.05-criteria.md](../../design/audit/wp8.05-criteria.md)) passes 40 of WCAG 2.2's 55 A and AA
> criteria and finds 15 not applicable. It failed 1.4.1, the mesh map's materials told apart by colour alone
> ([REV-8.05-1](../../project/review/REV-8.05-1.md)), which went to the author (RUL-P7.1-8): the map now writes
> each material's name inside it, a layer its toggle hides. It fixed eleven other faults. C2 first missed,
> median 110 ms and p95 141 ms: a full drawing of that map takes about 87 ms in software. While the pointer pans or zooms a map whose full frame takes over 34 ms, each frame moves the last
> drawing by CSS, the furniture drawn at the new camera, and the map is drawn again 150 ms after the gesture
> rests. Three faults of K1 to K3 were fixed: the table's scroll region, the strip's 21 px buttons, and the
> kit's reading of a ring drawn on `::after`.

> **Outcome — the records and the digest, item 9.** RUL-8.05-2's fourth moving picture, a view moved between panes,
> was not among item 8's clips: `clips.py` now moves the pointer to a fraction of an element's box, and the clip
> `view-moved` drags the plot's tab to a pane of its own. The five clips were shot again at the head, with no page
> error. The digest ([round 1](../../design/views/round-1/picks.json)) holds ten cards: the four clips, and stills
> of the map with its marks, the plot along a cut, the materials' names, the molecule, the equations and the dark
> map; the probe's clip stands under the map's card. REV-267 and REV-275 record their parts fixed here. The digest
> is published as one private page, topic `views`, round 1: `https://claude.ai/artifact/NTbr4tA5KFtyiVPGhUjtmw`.

### Work items

- [x] 1. The seam: the pins and licence texts, `build.mjs`, `scenes.py` with `Context.look`, `scenes.d.ts`,
  the plugin's shell with four stubs, the gallery, `gui_views.py` (D1 to D5, D9); done when `uv run just web`
  and `tests/tier1/test_gui_scenes.py` pass. **Executor:** main
- [x] 2. The map drawn, in `map/`: every layer kind, the bars, the furniture, the theme, the resize (D3, D4,
  D7); done when VER-103 (a), (b) and (i) pass in `tests/tier1/test_gui_views_map.py`. **Executor:**
  np-builder, lane A
- [x] 3. The map's actions, in `map/`: gestures, keys, marks, the cut's drag, vertices, the strip and the form
  (D5 to D7); done when `tests/tier1/test_gui_views_map.py` passes. **Executor:** np-builder, lane A
- [x] 4. The plot, `plot/`, with its table and the cut it follows (D6, D8); done when VER-103 (f) passes in
  `tests/tier1/test_gui_views_others.py`. **Executor:** np-builder, lane B
- [x] 5. The molecule and the equations, `molecule/` and `equations/` (D8); done when
  `tests/tier1/test_gui_views_others.py` passes. **Executor:** np-builder, lane B
- [x] 6. The guide: `docs/guide/plugins.md`'s section on the shared views, and `examples/plugin/` opening
  `views:plot` over a read of its own (D2); done when `tests/tier1/test_gui_plugins.py` and `uv run just
  docs` pass. **Executor:** np-builder, lane B
- [x] 7. Join lanes A and B (D12); done when both lanes' commits are on the branch,
  `tests/tier1/test_gui_views_linked.py` passes and it lands. **Executor:** main
- [x] 8. Compaction checkpoint; then the measures over `views.states.json`, each fault fixed, K4's walk
  (D10); done when `docs/design/audit/wp8.05.json` holds each mark. **Executor:** main, the walk `np-reviewer`
- [x] 9. The records: the design document's renderer rows, the changelog with the interface's additions, a
  knowledge note, REV-267, REV-275, and D11's digest published; done when the land's push gate passes.
  **Executor:** main
- [x] 10. The digest's verdicts collected; done when each card has its verdict. **Executor:** main

> **Outcome — the verdicts, item 10.** Nine cards `keep` and one `change`, `clip-vertex`, whose three asks the
> author answered in the round's first call ([the record](../../design/reviews/2026-12-08-views.md)). Built: the
> marks' `vertices` carry `closed` and the outline's `layer`, and while a corner is dragged the map hides that layer
> and draws the outline from the marks, its two edges at the pointer, until the scene is read again; the strips'
> tools are Lucide's icons (`lucide-static` 1.89.0, ISC, `chrome.ts`, `icons.ts`), each with a tooltip on hover
> and focus; the map's four pan buttons are one *Pan* mode, a click centring the map there. K1 to K3 pass again
> over `views.states.json` (24, 48 and 19 of 19 runs); `vertex-dragged` and `map-panned` were shot again with no
> page error. The constraint solver is REV-8.05-2, the frame's hand-drawn icons REV-8.05-3.

> **Outcome — the review.** [The report](../../code_reviews/wp8.05-2.md): 16 findings, 14 fixed (the hunt's 13 and a
> square-root axis's given tick), 3 in part, 2 dropped tests. The map no longer moves a mark on the click after a
> drag, the plot reads again where a cut stands when its drag is cancelled, one refused Plotly draw no longer freezes
> the plot, a refused licence leaves no bundle in `static/`, and a lines layer carries its own colour. Left to the
> author: [REV-8.05-4](../../project/review/REV-8.05-4.md) (what `from_plane` still drops, WP8.06) and
> [REV-8.05-5](../../project/review/REV-8.05-5.md) (the plugin's import names for a plot). Measured cost, the
> carried session so far: 1 session, 16 sub-agents, 6.1 agent hours; claude-opus-5-5 0.84 M out, 182 M cached,
> claude-sonnet-5-5 0.01 M out.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance | Command |
|---|---|---|---|---|---|
| `tests/tier1/test_gui_scenes.py`, new | 1 | None: QR-13's page, a core mechanism | On fields made without a solve, as `test_analysis.py:runs` makes them (`_populated`, then `post.export.fields_of`): `field`'s points, triangles and values equal `field_values` and `subdivided` in nm and the display unit, as float32; its range equals `map_scale` over the nodes; a signed field's tables follow `look`'s charge colours; a head with NaN is refused; `from_plane` on a `Plane` with one layer of each kind keeps each layer's points, and refuses an `image` with no grid given | Exact | `uv run pytest tests/tier1/test_gui_scenes.py` |
| `tests/tier1/test_gui_views_map.py`, `test_gui_views_others.py` and `test_gui_views_linked.py`, new | 1 | VER-103, new | As VER-103 states, (a) to (i), each a separate assertion, (d)'s following plot in the linked file, on `gui_views.py:served`, which starts `--state solved` by `test_gui_screens.py:_start` with the gallery installed, and `_launch`'s browser; the library's values by `RunData.open(<run>).fields()`, `<run>` the gallery's read `run` | Exact; 10⁻¹² relative for (c) and (f), C3's | `uv run pytest tests/tier1/test_gui_views_map.py tests/tier1/test_gui_views_others.py tests/tier1/test_gui_views_linked.py` |

The kept scripts, not tests (N1), measure the marks into `docs/design/audit/wp8.05.json`: C1 within 5 s, C2
within 100 ms, K7 within 200 ms, P2 within 100 ms, P1 and P3 built once, C3 at 20 points, a cut and a table
within 10⁻¹², K1 to K4 and K11 on each state of `views.states.json`. A miss is fixed or put to the author
(RUL-P7.1-8).

### Out of scope

- A suite's use of the views, and mathematics inside the host's form: its move, from WP8.06. A handle or a
  vertex picked by the keyboard on a suite's screen: WP8.07, WP8.09.
- Arrows, the 3D view, two runs in one view and the cut and probes as nodes of the tree: WP8.12.
- The marks on a graphics card and the server's cold reads: WP8.15.
- Where the vendored Mol* and KaTeX stand once today's shell leaves: WP8.13.
- The digest's procedure (REV-8.04-9) and REV-8.04-6 to REV-8.04-8: a chore, on the author's word.

### Open questions

None: the author ruled D6 and D11.
