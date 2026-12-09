# WP8.07 — Continuum

**Status: draft, not started.** Drafted and grounded at `f4f5807` on 9 December 2026 by Fable 5.2 at high effort;
D3 and D7 wait for the author, the rest drafted on their recommended options. Lanes where they pay, by the
author. Inherits the Phase 8 plan's entry and criteria 3, 4, 6 and 8, [WP8.06's served form](wp8.06-physics.md),
[WP8.05's views](wp8.05-the-shared-views.md) and [the design document](../../design/workbench.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** Continuum is the second suite in the new workbench. Select a continuum model in the project tree
and its three tools stand under it: Region, Mesh and Exposed values. Each row shows whether its part is built,
building or blocked, and a build names its stage. Region draws the membrane, the pore and the water. You drag a
grip on the membrane's face, the reservoir's edge or a tube's wall, or step it with the arrow keys, and the value
is saved as if typed: here the keyboard now does all the mouse does. Mesh draws the elements by material or
quality, lists its parts with their sizes, and plots the quality's histogram. The domains are read from the built
region itself; today's drawing lets the membrane run five per cent past the reservoir's edge on the test pore.
Today's workbench keeps Continuum, one flag away. Cards for your verdict end the step.

**Cost.** One carried session, 7 to 10 agent hours, and about seven times you act: two questions, this plan, the
cards and the merges. No new download.

**What could go wrong.** A dragged value makes the region out of date, so its picture turns to plain lines until
you build again; that may surprise. The grips and the rows' states are new and later suites reuse them, so a
fault shows in each. The speed checks run on the trial's pore.

**Your call.** How should Region's grips behave? *Recommendation:* drag, save on release, and draw the outline
until you build: no build starts unasked. Where does a mesh part's size box stand? *Recommendation:* in its row,
all in sight.

## Execution brief

**Scope.** The Phase 8 plan's WP8.07 entry: Continuum's move, REV-245, its handles' keyboard path (QR-16's
NOTE), and Continuum's part of REV-262. **Depends on** nothing unmerged. **Pointers:** ADR-004's *Plugins*;
IF-09, FR-31, FR-34; QR-13, QR-16; §5.3.5; WB-64, WB-72, WB-75, WB-78, WB-79; RUL-P8.3-1, RUL-P8.3-4,
RUL-P8.3-5; criteria 3, 4, 6 and 8 (K1 to K4, K11, C1 to C3, P2). **To amend with the plan:** VER-105, new, and
Appendix A; VER-102's (l); VER-103's (j) and (k); ADR-004's *Plugins*; the design document's rows for D3 and
D7; REV-8.05-2's placement; the record `specification/history/wp8.07-continuum.md`. QR-16's NOTE and its
Appendix A row change with item 10.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Builds in the frame | *Build* and *Cancel* are a served section's actions, `primary` or `held` with a reason. A served tool may name a read `states`; the tree draws each tool's state on its row, glyph and word, with a bar while it builds. A build says "stage k of N", the stage and its start | WB-23, WB-40, WB-41; REV-245; decided by the plan |
| D2. One logic, two shells | What `_ContinuumPane` decides without NiceGUI moves to `ContinuumModel`, the build's words and a tool's state to `builds.py`. What of Physics' side is no suite's own moves to `suites/served.py` | RUL-P8.3-1; WP8.06's D5; decided by the plan |
| D3. Region's handles | **The author's.** Drafted: grips on the membrane's faces, the reservoir's edge and an idealised pore's wall follow the pointer and are saved on release, as a typed value; no build starts. The centre and the ion-exclusion offset stay typed | QR-16's NOTE; REV-245; to be ruled |
| D4. A map's handle | A new mark, a segment at `axis = at_nm` over `span_nm`: dragged along its axis, stepped by the arrows once `[` or `]` chose it, or moved by a click. The page sends a position; the server makes the value. A grip chosen out of view is brought in. `[` and `]` choose a region too | QR-16; QR-13; decided by the plan |
| D5. A region not built | Region draws the outline, the membrane's faces and the reservoir's edge from the values, with a note and the grips | D3; decided by the plan |
| D6. Domains from the artefact | `plot.data.region_faces` reads each named face's rings from the region record's shape; `plane.py` draws them, and `domain_shapes` goes | REV-245; §8.2.46 AV2; decided by the plan |
| D7. Mesh's parts | **The author's.** Drafted: a row per part, its name a toggle that draws the part, its size box in the row | WB-41; WB-79; to be ruled |
| D8. Mesh's views | The map by material, SICN or gamma; a probe says its element's two qualities. The histogram is a `views:plot`, a stepped series with the floor's rule; each band is also a form row, a toggle that outlines its elements. What is shown is the server's, by project and model | WP8.06's D6; decided by the plan |
| D9. Exposed values | As Physics': one box of rows, the field's label first, and a table | WB-48; ruled by the author, RUL-8.06-2, RUL-8.06-3 |
| D10. REV-245's rest | The names in `DOMAINS`' order; the words by WB-52 and WB-78; SICN and gamma in the glossary; the "Later" notes stay; *Built over* heads each form | REV-245; decided by the plan |
| D11. The solver | Not bundled: Region edits no outline, and each grip is one number the server sets exactly. REV-8.05-2 goes to WP8.09 | REV-8.05-2, "else Meso's"; ruled by the author, 8 December 2026 |
| D12. Verification, the digest | VER-105, new; VER-102 (l); VER-103 (j), (k). The digest as WP8.06's D13 | Criteria 3, 4, 6, 8; RUL-P8.3-5; decided by the plan |
| D13. Lanes | Serial: 370 minutes against 340 in lanes of items 2, 3 and 4 to 6, 8 % saved, under a quarter | RUL-p722-2; decided by the plan |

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
  its measures and walk 110, its records 16. The estimate here: item 1, 40; items 2 and 3, 45; items 4 to 6, 60;
  item 8, 35; item 9, 110; items 10 and 11, 80.

### Implementation details

```text
src/nanopnp/gui/workbench/suites/served.py  suites/continuum.py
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
`context: {root, model, tool}`. Each form opens with `built-over`, a choice of the molecular models, held with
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

**The measures and the digest** (items 9, 10). `continuum.states.json`: each tool on `charged-tube`; Region
with a domain picked, with a grip chosen, and not built after a typed value; Mesh by SICN with a band, and
with a part picked; a blocked build; `refused`; one dark; one at 2560. C1 and C2 on the fixture's mesh map as
WP8.06 took them; a grip's drag within 100 ms as P2, by `frames.cjs`. `render_shell.py` shoots the same states
of `--classic`. At most 4 feel and 12 change cards. The records: the design document's Continuum rows; QR-16's
NOTE and its Appendix A row, the handles' gap closed; the guide; the changelog with each break of version 0; a
knowledge note; the glossary's SICN and gamma; REV-245 fixed, REV-262 fixed in part, REV-8.05-2 placed in
WP8.09.

### Work items

- [ ] 1. The seam: the interface's additions, `served.py` under Physics' side, `suites/continuum.py`'s names,
  `SIDES` (D1, D2, D4); done when `uv run just web`, `tests/tier1/test_gui_plugins.py`,
  `tests/tier1/test_gui_scenes.py` and `tests/tier1/test_gui_physics_side.py` pass. **Executor:** main
- [ ] 2. The tree's tool states, a form's primary and held actions, the guide's page and the example (D1); done
  when `tests/tier1/test_gui_frame.py`, `tests/tier1/test_gui_plugins.py` and `uv run just docs` pass.
  **Executor:** main
- [ ] 3. The map's handles, a region chosen by keys, a stepped series, the gallery's reads (D4, D8); done when
  `tests/tier1/test_gui_views_map.py` and `tests/tier1/test_gui_views_others.py` pass. **Executor:** main
- [ ] 4. `region_faces`, and the plane drawing it (D6); done when `tests/tier1/test_region_faces.py` and
  `tests/tier1/test_gui_screens.py` pass. **Executor:** main
- [ ] 5. The logic moved, the preview, the handles' values (D1, D2, D5); done when
  `tests/tier1/test_gui_viewmodels.py` and `tests/tier1/test_gui_screens.py` pass. **Executor:** main
- [ ] 6. Continuum's side and front end (D3, D5, D7 to D10); done when
  `tests/tier1/test_gui_continuum_side.py` and `uv run just web` pass. **Executor:** main
- [ ] 7. Compaction checkpoint. **Executor:** main
- [ ] 8. VER-105's test (D12); done when `tests/tier1/test_gui_continuum.py` passes. **Executor:** main
- [ ] 9. The measures over `continuum.states.json`, each fault fixed, K4's walk (D12); done when
  `docs/design/audit/wp8.07.json` holds each mark. **Executor:** main, the walk `np-reviewer`
- [ ] 10. The records, and the digest published; done when the land's push gate passes. **Executor:** main
- [ ] 11. The verdicts collected, a fault of the move fixed, a wish a review item for WP8.16; done when each
  card has its verdict. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_region_faces.py`, new | 1 | None: QR-13's library side | On the charged tube's region record and an idealised pore's: the names are the record's, its fluid faces as `electrolyte`; each ring is closed; each name's even-odd area equals its faces' `face_areas_nm2` less the chord deficit of their curved edges, each R²/2·(θ − 32·sin(θ/32)), θ its length over R | 10⁻⁹ relative, `GRAPH_AREA_RTOL` |
| `tests/tier1/test_gui_continuum_side.py`, new | 1 | None: a core mechanism | On `states.boot("charged-tube", work)`, no browser: each path of Continuum's tools is a field of `pane`, once, with the model's value; `set` leaves the value in the file and both states `empty`, a reset removes it; `handle` writes t = 2·\|at\| and R = at, multiples of 0.01 nm, and a refused position leaves the file; `build` and the queue's ticks give `building`, then `built`; `region` holds D5's lines and no region, then a region per face; a probe's qualities are its element's of `mesh_quality`; a band outlines `in_band`'s elements; `quality` holds `quality_histogram`'s counts; `pipeline.case.resolve` runs once a read | Exact |
| `tests/tier1/test_gui_frame.py` | 1 | VER-102 (l), new | As VER-102 (l) states, on the file's fixture plugin | Exact |
| `tests/tier1/test_gui_views_map.py`, `tests/tier1/test_gui_views_others.py` | 1 | VER-103 (j), (k), new | As VER-103 (j) and (k) state, on the gallery's reads | Exact |
| `tests/tier1/test_gui_continuum.py`, new | 1 | VER-105, new | As VER-105 states, on `gui_continuum.py:served`, as `gui_physics.py:served` serves | Exact; 10⁻¹² relative for (g) |

Each runs as `uv run pytest <its file>`. The kept scripts, not tests (N1), measure into
`docs/design/audit/wp8.07.json`: K1 to K3 and K11 on each state of `continuum.states.json`, K4 by the walk, C3
by (g), C1 and C2 on the fixture's mesh map, P2 on a grip's drag. A miss is fixed or put to the author
(RUL-P7.1-8).

### Out of scope

- Molecular's Exposed values and Study setup's list: WP8.08, WP8.10. A constraint solver (REV-8.05-2) and an
  outline's vertex by the keyboard (REV-266): WP8.09.
- CAD tooling and refinement regions (REV-244): Phase 10. The marks on a graphics card: WP8.15. The removal of
  today's Continuum pane: WP8.13.

### Open questions

D3 and D7, put to the author before the plan is finished.

### Drafted clauses

*Draft only: the plan's finish moves these into `specification/07-verification/02-tier-1.md` and Appendix A,
adjusted to the rulings, and removes this section.*

- **VER-102 (l)**, on the file's fixture plugin: a tool whose `served` names `states` shows on its row each
  state's glyph and word, and the bar while building; a `held` action is disabled with its reason, and a
  `primary` one is drawn as the form's main action.
- **VER-103 (j)**: a handle moved by an arrow key, by a click and by a drag is written along its axis alone, a
  multiple of 0.01 nm, and the map shows the stored position; a region chosen by keys is picked. **(k)**: a
  stepped series is drawn flat over each interval, and its table has a row per interval.
- **VER-105.** Continuum in the rebuilt workbench builds a continuum model's region and mesh through served
  tools, its handles moved by keys alone, and every value it shows is the library's (ADR-004's *Plugins*;
  QR-13; QR-16; K1 to K3, C3). In a headless Chromium, in `charged-tube`, `uncharged` and `refused`, as
  VER-104 boots them: (a) each state loads Continuum with no banner, each tool's row shows its form and draws
  its views, with no console error, no page error and no request off the origin; in `charged-tube`, (b) a
  typed value stands in the model's file, both rows read *not built*, and Region draws D5's lines and no
  domain; (c) *Build region* then *Build mesh* run through the queue, the rows end *built*, and the maps draw
  a region per face of the record and as many triangles as the stored mesh holds; (d) a grip stepped by keys
  alone, and one dragged, each write the value the form then shows, a multiple of 0.01 nm; (e) a domain
  picked by keys and by a click is drawn picked, its values first in the form; (f) a part's row pressed draws
  the part, a band's row outlines as many elements as `mesh.quality.in_band` gives, and the plot's table
  holds `quality_histogram`'s counts; (g) a probe placed by keys shows its element's SICN and gamma, equal to
  the stored mesh's within 10⁻¹² relative; (h) a value exposed stands in the file's `exposes:` under its
  leaf, and in the form and the table under its field's label; in `refused`, (i) both rows read *blocked*,
  and the problem's link shows Continuum and selects Region's row. Each assertion is separate; the skip rule
  is VER-104's.
