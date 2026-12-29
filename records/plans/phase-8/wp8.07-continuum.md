# WP8.07 — Continuum

**Status: delivered, 10 December 2026.** Drafted and grounded at `f4f5807` on 9 December 2026 by Fable 5.2 at high
effort; finished on the author's rulings at `488d675` the same day by Opus 5.5 at high effort. Lanes where they pay,
by the author.

**Delivered.** Continuum in the new workbench, the plugin `continuum` over `gui/workbench/suites/continuum.py`:
Region, Mesh and Exposed values as rows under a continuum model, each row's state its build's (`ToolState`); Region's
grips moved by pointer or keys, each move saved and the region rebuilt after a pause (RUL-8.07-1); the domains read
from the region record's faces (`plot.data.region_faces`); Mesh's parts each with its size box (RUL-8.07-2), its
quality's stepped histogram and probe; a build a check stopped said in the workbench's words, its value linked
(RUL-8.07-3) (ADR-004's *Plugins*; IF-09; FR-31, FR-34; QR-13, QR-16; WB-87 to WB-89). VER-105 passes in
`tests/tier1/test_gui_continuum.py`, VER-102 (l) in `test_gui_frame.py`, VER-103 (j), (k) in the views' tests.
Every mark is met ([the record](../../design/audit/wp8.07.json); [the walk](../../design/audit/wp8.07-criteria.md));
the digest's verdicts are in [their record](../../design/reviews/2026-12-10-continuum.md). REV-245 is fixed, REV-262
in part; REV-8.07-1 waits for WP8.16. Live: the interface's `primary`, `held`, `states`, `handles`, `steps`,
`folds`, `Action.field` and `Note.detail`, version 0; a gate's `criterion` and `numbers`; `continuum.states.json` is
the measures' contract.
Inherits the Phase 8 plan's entry, [WP8.06's served form](wp8.06-physics.md), [WP8.05's
views](wp8.05-the-shared-views.md) and [the design document](../../../docs/design/workbench.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** Continuum is the second suite in the new workbench. Select a continuum model in the project tree and
its three tools stand under it: Region, Mesh and Exposed values. Each row shows whether its part is built, building or
blocked, and a build names its stage. In Region you drag a grip on the membrane's face, the reservoir's edge or a
tube's wall, or step it with the arrow keys; the value is saved as if typed and, as you chose, the region rebuilds
itself. The keyboard does all the mouse does. Mesh draws the elements by material or quality, lists its parts each
with its size box, and plots the quality's histogram. The domains are read from the built region, where today's
drawing overshoots the reservoir's edge by five per cent. Today's workbench keeps Continuum, one flag away.

**Cost.** One carried session, 8 to 11 agent hours, and about five times you act: this plan, the cards and the
merges. No new download.

**What could go wrong.** Each grip's move starts a build of about two seconds, which a further move cancels, so
the picture stays plain lines while you keep moving. A value typed in the form still waits for *Build region*,
which may seem uneven. The grips and the rows' states are new and later suites reuse them, so a fault shows in
each. The speed checks run on the trial's pore.

**Your call.** Merge the plan? *Recommendation:* yes; your two answers are recorded.

## Execution brief

**Scope.** The Phase 8 plan's WP8.07 entry: Continuum's move with REV-245, its handles' keyboard path (QR-16's NOTE)
and Continuum's part of REV-262. **Depends on** nothing unmerged. **Pointers:** ADR-004's *Plugins*; IF-09, FR-31,
FR-34; QR-13, QR-16; §5.3.5; WB-64, WB-72, WB-75, WB-78, WB-79; RUL-P8.3-1, RUL-P8.3-4, RUL-P8.3-5; criteria 3, 4, 6
and 8 (K1 to K4, K11, C1 to C3, P2). **Amended with the plan:** VER-105, new, and Appendix A; VER-102 (l); VER-103
(j), (k); ADR-004's *Plugins*; WB-87, WB-88 and the design document's Continuum rows; REV-8.05-2's placement; the
record `specification/history/wp8.07-continuum.md`. QR-16's NOTE and its Appendix A row change with item 10.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Builds in the frame | *Build* and *Cancel* are a served section's actions, `primary` or `held` with a reason. A served tool may name a read `states`; the tree draws each tool's state on its row, glyph and word, with a bar while it builds. A build says "stage k of N", its stage and start | WB-23, WB-40, WB-41; REV-245; decided by the plan |
| D2. One logic, two shells | What `_ContinuumPane` decides without NiceGUI moves to `ContinuumModel`, the build's words and a tool's state to `builds.py`. What of Physics' side is no suite's own moves to `suites/served.py` | RUL-P8.3-1; WP8.06's D5; decided by the plan |
| D3. Region's handles | Grips on the membrane's faces, the reservoir's edge and an idealised pore's wall, dragged, stepped or clicked, each saved as a typed value. Each release, click and 0.5 s pause in a run of steps starts *Build region*; a later move cancels the model's build. The centre and the ion-exclusion offset stay typed | QR-16's NOTE; REV-245; ruled by the author, RUL-8.07-1 |
| D4. A map's handle | A new mark, a segment at `axis = at_nm` over `span_nm`: dragged along its axis, stepped by the arrows once `[` or `]` chose it, or moved by a click. The page sends a position; the server makes the value. A grip chosen out of view is brought in. `[` and `]` choose a region too | QR-16; QR-13; decided by the plan |
| D5. A region not built | Until a build ends, Region draws the outline, the membrane's faces and the reservoir's edge from the values, with a note and grips | D3; decided by the plan |
| D6. Domains from the artefact | `plot.data.region_faces` reads each named face's rings from the region record's shape; `plane.py` draws them, and `domain_shapes` goes | REV-245; §8.2.46 AV2; decided by the plan |
| D7. Mesh's parts | A row per part, its name a toggle that draws the part, its size box in the row | WB-41; WB-79; ruled by the author, RUL-8.07-2 |
| D8. Mesh's views | The map by material, SICN or gamma; a probe says its element's two qualities. The histogram is a `views:plot`, a stepped series with the floor's rule; each band is also a form row, a toggle that outlines its elements. What is shown is the server's, by project and model | WP8.06's D6; decided by the plan |
| D9. Exposed values | As Physics': one box of rows, labels first, and a table | WB-48; ruled by the author, RUL-8.06-2, RUL-8.06-3 |
| D10. REV-245's rest | The names in `DOMAINS`' order; the words by WB-52 and WB-78; SICN and gamma in the glossary; the "Later" notes stay; *Built over* heads each form | REV-245; decided by the plan |
| D11. The solver | Not bundled: Region edits no outline, each grip being one number the server sets exactly; REV-8.05-2 goes to WP8.09 | REV-8.05-2, "else Meso's"; ruled by the author, 8 December 2026 |
| D12. Verification, the digest | The clauses amended above; the digest as WP8.06's D13 | Criteria 3, 4, 6, 8; RUL-P8.3-5; decided by the plan |
| D13. Lanes | Serial: 430 minutes against 400 in lanes of items 2, 3 and 4 to 6, 7 % saved | RUL-p722-2; decided by the plan |

### Grounding

Facts at `f4f5807`.

**D1.**

- `gui/web/builds.py:BuiltModel` imports no NiceGUI: `states()` gives each walked stage `empty`, `building`,
  `built` or `refused`; `build(upto)` enters a child process's walk in the queue, `cancel()` stops it,
  `running_stage()` names its stage. `_Build` and `queue.py:Entry` hold no start time.
- `workbench/opened.py:pump` ticks the queue every 0.25 s, which polls each entry, and publishes `frame:queue`
  when it moved. `frame.py:_problems` already lists `builds.refusals`.
- `tools.py`, which imports NiceGUI, holds `BUILDS`, `STAGE_TITLES`, `STATES` (`refused` worded *blocked*) and
  `_Pane.covering`; `refresh_pane` computes each tool link's glyph and word, with `unbuilt` and "blocked: the
  file forms no case". `STAGE_RUNNING` is `screens.py`'s, which imports none.
- `Rail.tsx` draws a tool's row as its title alone; `frame.py:ItemView` holds `changed` and `refused`.
  `workbench-api.d.ts:Action` is `id`, `label`, `icon`, `run`; `Form.tsx:Actions` draws each as a button, none
  disabled.
- Measured on `states.boot("charged-tube")`: its continuum model supplies `inputs.profile`, walks `region` and
  `mesh`, both built at boot; a value changed turns both `empty`; *Build region* then takes 2.1 s and *Build
  mesh* 2.1 s through the queue.

**D2.**

- `continuum_tools.py:_ContinuumPane`, 664 lines, imports NiceGUI; `meso_tools.py:_MesoPane` subclasses it.
  These touch no element: `domains`, `part_sizes`, `built_table`, `next_table`, `built_wall_nm`, `used`,
  `scale`, `unbuilt`, `build_held`, `readout`'s rows, the verdict's numbers in `quality_verdict`, the `walked`
  and `supplied` that `build_pane` sets, and the held test in `field` (`OUTLINE_STAGES`, `IDEALISED_FIXED`).
  The constants `PART_ROWS`, `IDEALISED_PARTS`, `DOMAIN_FIELDS`, `TOOL_STAGES` and `SUPPLIED` are plain data.
- `continuum.py:ContinuumModel` holds `own_outline`, `molecular`, `pair`, `outline`, and the edit Meso holds.
- `screens.SUITES`' Continuum: `region` with four fields and the conditional `geometry.pore.radius_nm`; `mesh`
  with `backend`, `size_scale` and six `parts`; `exposed`.

**D2, D9.**

- `suites/physics.py` holds `_project`, `_refused`, `_at`, `_asked`, `_typed`, `_default`, `_shown_default`,
  `_file_changed`, `_exposed`, `_none_exposed`, `_value_text`, `_range`, `PhysicsSide._expose` with its `ends`,
  and the form's `_exposed`: each names `"physics"` where it names a kind. `suites/__init__.py:SIDES` has
  `physics` alone.
- `exposable_paths("continuum")` gives 21 paths; `geometry.analyte.*` and
  `numerics.mesh.wall_for_concentration_M` have no row in `fields.FIELDS`, and `label_of` makes their labels.

**D3 to D5.**

- Today's Region has no handle: `plane.py:_labels` writes each value as a label at the view's right edge, and
  the canvas's `plane_value` event sets a typed one. `scenes._plane_layer` turns a `label` layer into text.
- `scenes.py:Marks` holds `probes`, `cuts`, `vertices`, `writes` and `context`. `map/view.ts` drags a cut along
  its axis and steps it by `FINE_NM` or `COARSE_NM`, each write rounded to 0.01 nm; `[` and `]` cycle the cuts,
  the vertices and `pickable()`, which lists `lines` layers alone: a region is picked by a click only. A cut's
  line spans the map and its drag tells the plots through `marks.ts:moving`.
- Stage 5's model frame is `z - centre_z_nm` (`geometry/region.py:to_model_frame`): the membrane is centred on
  z = 0 in every Region drawing, and `centre_z_nm` moves the pore. `IDEALISED_FIXED` holds the centre for an
  idealised pore.
- `plane.py:plane(model, "region")` returns no layer but a note where the store holds no region for the values
  now. `_membrane` draws faces from a membrane's values and an outline; `_arc` the reservoir's edge;
  `ContinuumModel.outline()` gives stage 4's outline, else the supplied one, in the structure's frame.
- `set_value("continuum", …)` validates the whole model and writes nothing when refused.
- At `488d675`, for RUL-8.07-1: `builds.py:BuiltModel.build` returns while the model's build is held; `cancel()`
  drops a waiting build at once and asks a running one to stop, held until `poll` reads its end. `opened.py:pump`
  ticks the queue alone and publishes `frame:queue` when it moved; `app.py` runs each read and write in
  `run_in_threadpool`, the pump on the server's loop. `Opened` holds no timer.

**D6.**

- `plane.py:domain_shapes` cuts the domains with shapely from `RegionDrawing`'s outlines. Measured on the
  charged tube: it draws the membrane as 75.32 nm², the record's `face_areas_nm2` holds 71.37; the slab's
  outline overshoots the reservoir's arc.
- `plot/data.py:region_edges(record)` builds the shape (`build_region`, or `record.shape(name_mouths=True)`)
  and samples each named edge with `geometry/shapes.py:edge_points`, 33 points on a curve; `shapes.edge_lines`
  chains edges into lines within `_CHAIN_TOL_NM`. A face of the shape has `name`, `edges` and `mass`;
  `region.measure` returns the areas, which `region_graph` holds to the record's within `GRAPH_AREA_RTOL`,
  10⁻⁹. An idealised pore's faces are `electrolyte`, the lumen, `membrane`, `cis` and `trans`; `plane.py`
  colours the three of `mesh.ingest.FLUID_MATERIALS` alike.

**D7, D8.**

- `plane(model, "mesh", colour=, band=, pick=)` returns the mesh as a `mesh` layer with `focus` and `outlined`,
  the region's rings unfilled and a picked boundary's lines; `scenes.from_plane` draws each. `mesh_quality`
  gives each element's SICN or gamma; `mesh.quality.quality_histogram` the counts, edges and
  `at_or_under_floor`; `in_band` a band's elements.
- `chart.py:Series` is a curve, one y per x; `Rule` a vertical line with a title. `scenes.plot` writes a table
  of each series' values. No series is drawn in steps.
- `show_part` builds a part's field only while the part is picked; `app:show-field` focuses
  `[data-field="<path>"]`, so it finds no field of a part not picked.
- The form's table lays a row with fields out as a small form, its label a toggle where `pressed` is given
  (WB-79; WP8.06's Outcomes).

**D10 to D12.**

- `glossary.py:GLOSSARY` has no SICN and no gamma. Isolevel and the smoothing are Meso's fields (WB-43).
- `states.py:STATES`' `refused` is a continuum model's file the schema refuses. `tests/tier1/gui_physics.py:served`
  serves a state without the gallery; `test_gui_physics_side.py:booted` boots one with no browser.
- `render_workbench.py --kit <out> --states <file>` measures a states file, `--frames` C1 and C2, `exact.py
  check` C3; `physics.states.json` gives the layout of servers, views, macros, states and keys.
- Context7 returned no page for plotly.js 4.3.1's stepped line; the plan names no attribute, and item 3 reads
  the library's documentation.
- **D13.** WP8.06's commits, 8 December: its lanes took 40 and 50 minutes, its join 20, its browser test 32,
  its measures and walk 110, its records 16. The estimate here: item 1, 40; items 2 and 3, 45; items 4 to 6, 120;
  item 8, 35; item 9, 110; items 10 and 11, 80.

### Implementation details

```text
src/nanopnp/gui/workbench/suites/served.py  suites/continuum.py  opened.py
web/plugins/continuum/plugin.json  index.ts    .claude/scripts/gui/continuum.states.json
tests/tier1/gui_continuum.py  test_gui_continuum.py  test_gui_continuum_side.py  test_region_faces.py
```

**The interface** (item 1). In `workbench-api.d.ts` and the example's copy, `scenes.d.ts`, `forms.py`,
`scenes.py` and `chart.py`:

```ts
interface Action { /* as now, and: */ primary?: boolean; held?: string }
interface ToolState { state: "none" | "empty" | "building" | "built" | "blocked"; word: string }
// Tool.served: { read: string; write: string; states?: string }
// Marks: handles?: { id: string; label: string; axis: "r" | "z"; at_nm: number;
//                    span_nm: [number, number]; text: string }[]
// Marks.writes.handle; MarkWrites.handle: { id: string; at_nm: number }
// a plot's series: steps?: boolean
```

The host calls `states` with `item` and gets a `ToolState` by tool id; it reads again on the tools' `topics`. A
`steps` series is flat from each x to the next; its last x closes the last interval, with y None, and the
table leaves that row out. `served.py` takes D2's helpers, each with the kind as an argument; Physics' side
calls them and behaves as before.

**The host and the views** (items 2, 3). `Rail.tsx` draws, right of a tool's title, the glyph of its state (○ ●
✓ ✕, a dash for `none`), the word in the row's name and tooltip, `data-state`, and while `building` a bar along
the row's foot, which does not move under reduced motion. `Form.tsx` draws a `primary` action in the accent and
a `held` one disabled, its reason under it. The map draws a handle as its segment with a grip at the middle of
its visible part, in the accent once chosen, hit within `HIT_CUT_PX`. A drag moves it along its axis and says
its label and position; the release writes `handle`. An arrow steps a chosen one by `FINE_NM` or `COARSE_NM` and
writes each step; a click moves it. `[` and `]` cycle the cuts, vertices, handles, lines and regions. Choosing a
handle outside the window fits the camera to the window and its span. The map's properties list each handle as a
number field; `probe()` gains `handles`. The gallery gains reads that show handles, a picked region and a
stepped series.

**The faces** (item 4). `plot/data.py:region_faces(record) -> dict[str, list[np.ndarray]]` builds the shape as
`region_edges` does, chains each face's sampled edges into closed rings, unites the faces of `FLUID_MATERIALS`
as `electrolyte`, and returns `(n, 2)` rings in nm, in the model frame, by name in `DOMAINS`' order; the shell
is the face named `exclusion`. `plane.py:_region_layers` draws them, kept by the artefact's hash as
`_REGION_EDGES` is.

**The logic** (item 5). `ContinuumModel` gains what *Grounding* lists, as `supplied()`, `own_walk()`,
`domains()`, `part_sizes()`, `built_table()`, `next_table()`, `built_wall_nm()`, `used()`, `scale()`, `gate()`,
`readout(tool)`, `unbuilt(tool)`, `build_held()`, `held(path)` and `status()`, with their constants.
`builds.py` takes `BUILDS`, `STAGE_TITLES`, `STATES`, `covering`, and
`tool_states(model, tools) -> dict[str, tuple[str, str]]`, what `refresh_pane` computes for the links;
`_Build.began` is set when its process starts, and `BuiltModel.progress()` returns `(k, n, title, began)`.
`plane.py` gains `plane(…, labels=True)`, which the side calls with False; `region_preview(model)`, D5's lines,
the outline shifted into the model frame; `region_handles(model)`; and
`handle_value(model, id, at_nm) -> tuple[str, float]`:

| Handle | Drawn | Value |
|---|---|---|
| `thickness:cis`, `thickness:trans` | axis z at ±t/2, from the outline's outer edge there to the reservoir's radius | t = 2·\|at\| |
| `reservoir` | axis r at R, over z = ±t/2 | R = at |
| `pore`, an idealised pore's | axis r at its radius, over z = ±t/2 | the radius = at |

Each value is rounded to 0.01 nm. A path that is held, and a model that supplies its mesh, get no handle.

> **Outcome — the names item 5 gave.** `supplied()` is `own_outline()`, read once under `keyed_once`; `own_walk()`
> drops stages 2 to 4 for it. `readout(tool)` gives `(name, value, unit)`, the unit None for a count, and `gate()`
> `(least SICN, least gamma, floor)` or None: each shell writes the numbers. `BuiltModel` gains `unbuilt`,
> `build_held` and `progress()`, and keys `resolve` once a read; `tool_states(model, tools, states=None)` maps
> `refused` to `blocked` and a stage the model does not walk to `none` with its reason. `region_handles` returns
> `plane.Handle(id, label, axis, at_nm, span_nm, path)`, the side writing each text; `region_preview` returns a
> `Plane`. Measured on the charged tube: the cis face spans 5.2 to 30 nm, the trans 3.8 to 30; *Build region*
> through the queue reads "stage 2 of 2, Region" and ends in 0.7 s.

**The side** (item 6). `suites/continuum.py:ContinuumSide(opened)`, each read inside `keyed_once`:

```text
reads   tools()  pane(item, tool)  states(item)  region(model)  mesh(model)  quality(model)
        marks(model, tool)  exposed(model)
writes  set(root, item, tool, field=None, value=None, reset=False, action=None)
        pick(root, model, tool, id=None)  handle(root, model, id, at_nm)
        probe(root, model, r_nm, z_nm)  clear(root, model)
```

A view's subject is `{source: "continuum/<read>", item, model, tool, title}`: Region opens `views:map` on
`region`; Mesh `views:map` on `mesh` and `views:plot` on `quality`; Exposed values `views:table`. `marks` gives
Region `handles` with `writes.handle` and `writes.pick`, Mesh `probes` with `probe`, `pick` and `clear`, and
`context: {root, model, tool}`. `handle` writes the value, `dismiss()`es, `cancel()`s the model's build and calls
`opened.later(("continuum", root, name), REBUILD_PAUSE_S, rebuild)`, 0.5 s; `rebuild` takes the model from
`opened.project`, nothing where its root differs or `build_held()`, itself again at 0 s while `building`, else
`build("region")`. `Opened.later(key, delay_s, call)` replaces a key's earlier call; `run_due(now=None)` pops the
due calls under a `threading.Lock` and runs them, each failure logged; `pump` runs it after the tick. Each form opens with `built-over`, a choice of the molecular models, held with
`SUPPLIED`'s sentence where the model draws its own pore; then the notes: the status, a build's progress, the
gate's verdict in Mesh, the file's problem, the last refusal under "<Stage> blocked by <check>"; then *Build
region* or *Build mesh*, `primary`, `held` by `build_held()` or while building, and *Cancel* while building.
Region: `domain`, a choice of *All domains* and `domains()`; its fields, the picked domain's first; the built
areas. Mesh: its two fields; *Mesh parts*, a table per group of `PART_ROWS`, *Domains*, *Boundaries* and
*Global*, a row per part, `pressed` where picked, its action `pick:<part>`, its lines the size and source, its
field by D7, none where `used()` leaves the part out; the salt's note; `colour`; *Elements*, a row per band with
its count, `pressed`, its action `band:<low>,<high>`; the built numbers. The "Later" notes are `info`. `set`
writes through `Project.models`, `pair` for `built-over`, `build` and `cancel` on the model, and names
`continuum:model` and `frame`'s `project`, `changes` and `problems`; the scenes list `continuum:model` and
`frame:queue`. A probe's text is "Element k: SICN s, gamma g" of the element that holds the point. `index.ts`
registers as Physics' does, each tool with `served.states`.

> **Outcome — the side as built.** `ContinuumSide` holds the shown look by project and model (`domain`, `part`,
> `colour`, `band`, `probes`); `marks`, `pick`, `handle`, `probe` and `clear` take the map's context `tool` as
> well. `plane.py` gains `quality_chart(model, colour)`, the stepped histogram with the floor's rule, and
> `mesh_element_at(model, r_nm, z_nm)`, the lowest element holding the point. `handle_value` refuses a grip that
> gives 0 nm or less, `Value > 0.`: no schema bound refuses a radius or a thickness of 0 or below when it is set.
> The form's domain choice writes `all` for *All domains*; a part's row holds its size and source, its field, and
> the membrane's none, as it takes the global size. A first `continuum.states.json` holds Region, Mesh and Exposed
> values: K1 passes in the 6 runs, and item 9 adds the rest.

> **Outcome — VER-105's test, and what it fixed.** `tests/tier1/test_gui_continuum.py`, 11 tests in 41 s, its servers
> on `gui_continuum.py:served`. The probe's value is now the quality the elements are coloured by, SICN by material,
> so that (g) holds both qualities to 10⁻¹² against a third route, 4√3·A/Σℓ² and 2·r_in/R_circ from the element's
> corners; the text keeps three decimals. The map's test hook gives `outlined`, the elements a band outlines. A grip
> chosen out of view was framed with the box on the plot's edge, the reservoir's grip at its last pixel and out of
> the pointer's reach: `bringIn` now frames it with a margin of 24 px.

**The measures and the digest** (items 9, 10). `continuum.states.json`: each tool on `charged-tube`; Region
with a domain picked, with a grip chosen, and not built after a typed value; Mesh by SICN with a band, and
with a part picked; a blocked build; `refused`; one dark; one at 2560. C1 and C2 on the fixture's mesh map as
WP8.06 took them; a grip's drag within 100 ms as P2, by `frames.cjs`. `render_shell.py` shoots the same states
of `--classic`. At most 4 feel and 12 change cards. The records: the design document's Continuum rows; QR-16's
NOTE and its Appendix A row, the handles' gap closed; the guide; the changelog with each break of version 0; a
knowledge note; the glossary's SICN and gamma; REV-245 fixed, REV-262 fixed in part, REV-8.05-2 placed in
WP8.09.

### Work items

- [x] 1. The seam: the interface's additions, `served.py` under Physics' side, `suites/continuum.py`'s names,
  `SIDES` (D1, D2, D4); done when `uv run just web`, `tests/tier1/test_gui_plugins.py`,
  `tests/tier1/test_gui_scenes.py` and `tests/tier1/test_gui_physics_side.py` pass. **Executor:** main
- [x] 2. The tree's tool states, a form's primary and held actions, the guide's page and the example (D1); done
  when `tests/tier1/test_gui_frame.py`, `tests/tier1/test_gui_plugins.py` and `uv run just docs` pass.
  **Executor:** main
- [x] 3. The map's handles, a region chosen by keys, a stepped series, the gallery's reads (D4, D8); done when
  `tests/tier1/test_gui_views_map.py` and `tests/tier1/test_gui_views_others.py` pass. **Executor:** main
- [x] 4. `region_faces`, and the plane drawing it (D6); done when `tests/tier1/test_region_faces.py` and
  `tests/tier1/test_gui_screens.py` pass. **Executor:** main
- [x] 5. The logic moved, the preview, the handles' values (D1, D2, D5); done when
  `tests/tier1/test_gui_viewmodels.py` and `tests/tier1/test_gui_screens.py` pass. **Executor:** main
- [x] 6. Continuum's side and front end, `opened.py`'s timer (D3, D5, D7 to D10); done when
  `tests/tier1/test_gui_continuum_side.py` and `uv run just web` pass. **Executor:** main
- [x] 7. Compaction checkpoint. **Executor:** main
- [x] 8. VER-105's test (D12); done when `tests/tier1/test_gui_continuum.py` passes. **Executor:** main
- [x] 9. The measures over `continuum.states.json`, each fault fixed, K4's walk (D12); done when
  `docs/design/audit/wp8.07.json` holds each mark. **Executor:** main, the walk `np-reviewer`

  > **Outcome — the measures.** `continuum.states.json` holds eleven states and seventeen key actions over the three
  > tools; `frames.cjs` gains `viewsGripP2`, a states file's `measures` naming a `grip` (view, handle, steps), timed
  > to the frame at which the bar is within 1 px of the pointer along z; `shoot.cjs` takes `{focus: <selector>}` and
  > `kit.cjs`'s `frameSnap` gives each tool row's state. K1 0 of 22 runs failing, K2 0 of 44, K3 17 of 17 in each
  > theme and the six regions in 34 presses of Tab and 33 of Shift+Tab, K11 met, C1 0.36 to 1.04 s over 109,694
  > triangles, C2 median 30.3 ms and p95 47.5 ms, P2 (the cis grip, 30 steps) median 31.1 ms and p95 31.5 ms with
  > none missed, C3 VER-105's (g) ([the record](../../design/audit/wp8.07.json)). Fixed: a tool that builds nothing
  > read with an empty word; a blocked build left the problems count at 0; the reservoir's chosen grip wrote its
  > label past the plot, and a membrane face's segment ran over the legend; Mesh's colour bar said `sicn`; a refused
  > colouring listed a Python tuple. K4, `np-reviewer`'s walk of WCAG 2.2 ([the
  > walk](../../design/audit/wp8.07-criteria.md)): 40 pass and 15 not applicable, A 23 and 8, AA 17 and 7, no fail;
  > it fixed eight faults at `57afd91`, K1 to K3, K11 and P2 measured again after them with the same verdicts. For
  > item 10's changelog: *Build region* and *Build mesh* give the focus to *Cancel* while they build and take it
  > back; a domain picked on Mesh's map is drawn picked there; Region's domains and Mesh's materials are named
  > inside their areas, the layers *Domain names* and *Material names*; the cis and trans grips say their labels
  > first; a part's size box is *Size, protein*; the layers are *Pore outline* and *Mesh*; a held choice with no
  > value reads *None*. Left, as the walk passed them: at 320 px the domains' names on Region's small map touch,
  > and the building bar moves unless motion is reduced.
- [x] 10. The records, and the digest published; done when the land's push gate passes. **Executor:** main

  > **Outcome — the records and the digest.** The design document's Continuum rows say what the rebuilt workbench
  > draws; QR-16's NOTE and its Appendix A row close the handles' gap, and record the chord's, which WP8.04
  > closed. The guide's workbench page gains Continuum, its first page names it, and *Plugins* gains the handles
  > and a stepped series. `changelog.d/wp8.07.md` lists the interface's additions: nothing of version 0 breaks.
  > A knowledge concept, *The Continuum suite in the rebuilt workbench*, holds the grips, the faces, the qualities
  > and the browser's faults. SICN and Gamma join the glossary, marked on *Coloured by*. REV-245 is fixed,
  > REV-262 fixed in part (WP8.08 and WP8.10 keep the rest); REV-8.05-2 was placed in WP8.09 by D11. The digest's
  > shots are the kit's 11 states at `4036799` (K1 0 of 22 runs failing there), its *before* today's Continuum on
  > the charged tube, shot by `render_shell.py`'s own code with its states and screens narrowed to the charged
  > tube and the three tools. The digest ([round 1](../../design/continuum/round-1/picks.json)) holds 14 cards:
  > two feel, Region's layout and Mesh at 2560, and twelve details, five with today's screen beside them; the 11
  > dark shots are unjudged. The crops were checked by eye in this session, not by describer agents. Two faults
  > seen while choosing are not cards: Region's key lists the domains as Protein, Membrane, Electrolyte, and
  > Mesh's as Electrolyte, Protein, Membrane, against D10; and Expose's empty choice reads "Select an item".
  > The main session published it as a new page, round 1 with the `db` capability, at
  > <https://claude.ai/artifact/Wq1xGJEjzVk82bSz8VbYVq>.
- [x] 11. The verdicts collected, a fault of the move fixed, a wish a review item for WP8.16; done when each
  card has its verdict. **Executor:** main

  > **Outcome — the verdicts.** Round 1's 14 cards: 7 *keep*, 7 *change*, each recorded with its disposition
  > ([the record](../../design/reviews/2026-12-10-continuum.md)). Fixed at `46ce8cd`, shot again with K1 0 of 14
  > runs failing: a held reason said once a form; a changed value's mark centred on its box's line; a form's table
  > folds (`Table.folds`), Mesh's part tables and its bands among them; a name on the (r, z) map that would overlap
  > moves off with a thin line; *Built over* says once what the model is built over. A colour scale's range of the
  > user's is REV-8.07-1, for WP8.16. The card `blocked` was put to the author, who chose a plain title and remedy
  > written by the workbench (RUL-8.07-3, WB-89): `gui/web/checks.py` words each check of stages 5 and 6, its numbers
  > from the gate errors' new `criterion` and `numbers`, which a build's `Refusal` carries; the note links the value
  > to change (`Action.field`) and folds the library's message under *Details* (`Note.detail`); the region's
  > reservoir check names `geometry.reservoir.radius_nm`. VER-105 (j) and two side tests hold it; the browser tests
  > ran with `NANOPNP_REQUIRE_BROWSER=1` on Chromium 1243, 194 passed over the touched files. `region-blocked` shot
  > again, K1 0 of 2 runs failing. Today's workbench keeps its own title until WP8.13 (RUL-P8.3-4).

  > **Outcome — the review.** PR #810, base `ab14595a`, head `43686d63`; [the report](../../code_reviews/wp8.07.md).
  > Of 12 findings, 10 closed in full, 1 in part and 1 refuted; commits `6161e7a9`, `fad04e95`, `4502a058`. Left to
  > the author: REV-8.07-2, one lock over the queue's polls. Nine of `test_gui_continuum_side.py`'s 11 tests were
  > dropped as outside the test scope; the *Verification* row says what remains. Measured cost,
  > `usage.py --summary`: 1 session, 18 sub-agents, 6.4 agent hours; Opus 5.5 0.81 M out, Fable 5.2 0.12 M out.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_region_faces.py`, new | 1 | None: QR-13's library side | On the charged tube's region record and an idealised pore's: the names are the record's, its fluid faces as `electrolyte`; each ring is closed; each name's even-odd area equals its faces' `face_areas_nm2` less the chord deficit of their curved edges, each R²/2·(θ − 32·sin(θ/32)), θ its length over R | 10⁻⁹ relative, `GRAPH_AREA_RTOL` |
| `tests/tier1/test_gui_continuum_side.py`, new | 1 | None: a core mechanism | On `states.boot("charged-tube", work)`: after `handle`, `run_due` and the ticks give Region `building`, then `built`, and a second `handle` cancels that build, one following; a probe's qualities are its element's of `mesh_quality`. The file's tests of the forms, the writes, the wording and the reads' resolves were dropped at review as outside the test scope (N1); VER-105 holds what the browser shows | Exact |
| `tests/tier1/test_gui_frame.py` | 1 | VER-102 (l), new | As VER-102 (l) states, on the file's fixture plugin | Exact |
| `tests/tier1/test_gui_views_map.py`, `tests/tier1/test_gui_views_others.py` | 1 | VER-103 (j), (k), new | As VER-103 (j) and (k) state, on the gallery's reads | Exact |
| `tests/tier1/test_gui_continuum.py`, new | 1 | VER-105, new | As VER-105 states, on `gui_continuum.py:served`, as `gui_physics.py:served` serves | Exact; 10⁻¹² relative for (g) |

Each runs as `uv run pytest <its file>`. Item 9's kept scripts, not tests (N1), measure K1 to K3, K11, C1, C2 and
P2 as *Implementation details* says, K4 by the walk and C3 by (g); a miss is fixed or put to the author
(RUL-P7.1-8).

### Out of scope

- Molecular's Exposed values and Study setup's list: WP8.08, WP8.10. A constraint solver (REV-8.05-2) and an
  outline's vertex by the keyboard (REV-266): WP8.09.
- CAD tooling and refinement regions (REV-244): Phase 10. The marks on a graphics card: WP8.15. Today's Continuum pane
  removed: WP8.13.

### Open questions

None: D3 and D7 are ruled (RUL-8.07-1, RUL-8.07-2).
