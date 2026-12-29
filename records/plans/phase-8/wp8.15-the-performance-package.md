# WP8.15 — The performance package

**Status: delivered, 24 December 2026. Item 14, the graphics card's run, is left for a chore after one refused attempt
(RUL-8.15-5).** The author
merged the plan's pull request, #1047, on 23 December 2026. Written by Fable 5.2 at high, for the package's signals: its entry in the
phase plan left more than three decisions open. One helper drafted it and, resumed with the author's answers,
finished it; a fresh helper, Fable 5.2 at high by the author's choice, applied the 17 findings of
[the plan's review](../../code_reviews/wp8.15.md). Inherits the Phase 8 plan's entry, its criteria 6, 7, 14 and 16, the audit ledger's lines 3-8,
4.1-8, 4.2-9, 4.3-2, 4.3-3, 4.6-6 and 4.6-7, [REV-258](../../project/review/REV-258.md),
[REV-8.28-3](../../project/review/REV-8.28-3.md) and RUL-P8.3-7, and the speeds that WP8.28, WP8.29 and WP8.32 left it
to measure.

**Built.** A map's arrays carry keys and travel once (criterion 16), and Continuum's marks have a topic of their own; the
drawing keeps what is unchanged, deletes what it replaces and draws a grid as an image; past eight graphics views the
hidden one shown longest ago rests (WB-146); a molecule's text is built once; and the workbench follows a store cleaned
by another program (WB-147; §5.3.2's NOTE). The big project's slow causes are fixed (RUL-8.15-4), and *Points* shows a
sweep's rows before its plan (REV-8.15-1, kept by the author on the digest). VER-124 (a) to (r) hold in the files under *Verification*; the ledger's seven
lines and REV-8.28-3 are fixed. In software every view meets criterion 6. Criterion 7 is not measured, and REV-258 stays
open, for a chore. Live: what the [phase plan](phase-8-the-workbench-rebuilt.md)'s entry lists. Open: REV-8.15-2, WP8.16's. Evidence:
[the audit](../../design/audit/wp8.15.json) and
[the concept](../../../knowledge/07-software-stack/arrays-sent-once-and-graphics-memory-bounded.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.15 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** A map no longer sends its whole mesh at every click: a probe on 100,000 triangles moves about 1,200
bytes where it moved 2 megabytes. With more than eight maps, 3D views and molecules open, the hidden one looked at longest
ago gives up its graphics memory and is drawn again on return. A store cleaned from a terminal is noticed within a second,
and a new setting also notices files deleted by hand. A project of 1,000 solved points and 50 studies starts within 6
seconds, where it took two to three minutes, and its screens open within 2. One screen changes: a large sweep shows its
points at once, and fills in what each builds when it is known.

**Cost.** No dependency, and no stored result changes. The graphics card's run costs about 0.05 of your Colab compute
units, in a later chore; none is spent so far.

**What could go wrong.** A view might fail to take its graphics memory back, and you would see a blank map; tests take one
away on purpose. How fast the maps are on a graphics card is not known: Google refused the first attempt before it
started. The one attempt left is for a chore, later. In software every map meets its lines, but one click in four on the charge map
takes over a second, because the molecule beside it is drawn at the same time.

**Your call.** None: merging the plan confirmed your answer on the store, a mark always on, and a setting,
off until you turn it on, that also looks through the store's folders.

## Execution brief

The package makes the rebuilt workbench send less, hold less and prove its speed. The server keys every array of a
binary read, so that a map's points and triangles travel once (criterion 16), and Continuum's probe moves on a topic
of its own. The page deletes the vtk.js objects it replaces, draws a grid as a texture, and keeps at most eight
graphics views alive (RUL-8.15-2). The molecule's text is built once, and the workbench follows a store cleaned by
another program (RUL-8.15-3; REV-8.28-3). The kept scripts then measure criterion 6 on every (r, z) view, criterion
7 on a Colab T4 by RUL-P8.3-7's rule, and, gating nothing, the first read after start-up and a big project
(RUL-8.15-1), whose clear slow causes the package fixes (RUL-8.15-4). The package claims VER-124 and fixes the ledger's seven lines (criterion 14).

It builds on WP8.05's and WP8.21's shared views, WP8.03's arrays answer, WP8.25's follower and WP8.01's Colab route.
It adds no dependency, no layering row and no public name of the library; the plugin interface, version 0, gains an
optional argument and two optional calls, and the store gains one file. *Points* and Sweep's form gain a waiting
state (item 6h), which part 1 shows the author in a digest; no other screen changes.
The trial's fixture and the big project each need a run longer than a helper may wait for, which items 1 and 12 hand
back.

Amended in this plan's commit: VER-124, new, with the traceability matrix's rows of FR-27 and FR-31; WB-146 and
WB-147; the phase plan's WP8.15 entry and its verification row; and the ruling record,
[RUL-8.15-1 to RUL-8.15-3](../../../specification/history/wp8.15-the-performance-package.md). RUL-8.15-4 was added
during the build, with D13 and items 6a and after, and RUL-8.15-5 after it, which takes item 14 out of the package. Item 6 amends §5.3.2's
NOTE on the store's clean-up with the mark it builds.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. How a map's arrays are sent once | Every array of a binary read carries a key, a digest of its dtype, shape and bytes. A read names the keys its caller holds, and the server leaves those arrays' bytes out; the page fills them from the answer it holds. The server may always send an array whole. It is built in the arrays answer itself, so every plugin's read gets it and no suite's Python changes. `mesh_held`, which no caller passes, leaves `plane.py` | The phase entry, "the mesh sent once" (criterion 16; ledger 4.3-2, 4.2-9). One mechanism serves Continuum's pick, Meso's pick and probe, a colour bar restyled and Analysis's maps, where a held hash per suite would serve one; decided by the plan |
| D2. A map's marks on a topic of their own | Continuum's `probe` and `clear` name `continuum:marks`, which its marks read alone listens on. Its `pick`, `band`, element and `edges` change the drawing, so they keep the scene's topic and D1 keeps their reads small. Analysis's marks stay in the results file, whose topic its maps read on, and D1 alone keeps their reads small | The phase entry (criterion 16); the audit's name for the topic; decided by the plan |
| D3. What the drawing makes and deletes | A scene read again keeps the vtk.js objects of each layer whose description, height and arrays are unchanged, and deletes those of every other layer: actor, mapper, poly data, lookup table and texture. A kept layer takes its bar's range and its visibility anew at each read, since neither is in its description. A view closed deletes all of them. The loops over triangles, grid cells and band cells make no array per element | Ledger 4.3-3, 4.6-6, 4.6-7; vtk.js releases a mapper's graphics memory in its `delete`; decided by the plan |
| D4. A grid as an image | A grid layer is one rectangle with a texture of one texel per cell, sampled nearest, so a cell stays a crisp square as today. The page colours the texels through the bar's table over its span, as it colours a mesh's cells, and again when the theme, the bar's table or its span changes. A grid wider or taller than the card's largest texture is cut into tiles | Ledger 4.6-6; every grid the server sends has uniform cells (`grid_of`, `_edges_of`); the picture does not change, so no screen is judged again; decided by the plan |
| D5. When a hidden view gives up its graphics memory | Under pressure alone. The page keeps at most 8 graphics views alive. A view that is shown is never released. Past 8, the hidden view shown longest ago releases its WebGL context and is drawn again when shown, by its tab or by a return to its suite, from what the page holds, with no read and its camera kept. While released it touches no graphics object: a scene, a look or a theme that arrives is held, the newest of each, and drawn at the return. A view whose context the browser took is drawn again the same way. A map and a revolution build their drawing anew; a molecule asks Mol* for its context back, and is built anew where that fails within 2 s | Ledger 3-8; WB-146; P1 and P3 hold a hidden tab to its context, which a budget keeps; ruled by the author (RUL-8.15-2) |
| D6. The molecule's text | `structure_text` keeps each frame's text, its format and its stamp by the artefact's hash and the frame, or by a file's path, time and size, for the 16 texts read last, which an overlay of 10 frames fits. The source file that Prepare previews under a typed placement is such a file, with a stamp of its own | Ledger 4.1-8; the text is a pure function of those; decided by the plan |
| D7. A store cleaned by another program | The store says when it was cleaned: each clean-up by nanopnp that removes an entry writes the file `cleaned` in the store, also where it then fails, the follower reads it each second, and every screen that says what is built reads again on `frame:store`: the six suites' tools and views, Analysis's and Sweep's kept forecast among them. The setting `watch_store_folders`, *Notice files deleted from the store by hand*, off by default and a project's or the user's, also looks through the store's folders every 5 s and treats an entry gone, or a folder of entries gone whole, as a clean-up; a clean-up that the mark already named is not named again by the folders | REV-8.28-3; WB-147; the author's words, "A, with a toggle for B in options.", read as the record says; ruled by the author (RUL-8.15-3) |
| D8. The first read and a big project | Measured and reported, gating nothing. On a freshly started server each view's first draw is timed. On the project `big`, a sweep of 1,000 solved points, 50 studies and a planned sample of 5,000 points, *Runs*, the project map and *Points* are timed to open and to answer a change. The solved sweep is the first study's and the sample the fiftieth's, and the project is served where it was built. A first read over 5 s, or a screen of `big` over one of D13's targets after its fixes, becomes a review item owned by WP8.16 | The phase entry names no line; WP8.28, WP8.29 and WP8.32 left the speeds with no size; ruled by the author (RUL-8.15-1, amended by RUL-8.15-4) |
| D9. The measures in software | `frames.cjs` gains five marks: `bytes` (criterion 16), `redraw` (the charge map's), `control`, and D8's `cold` and `big`. Every states file with measures is run for C1, C2, K7 and P2, and `kit.cjs` for P1 and P3, into `docs/design/audit/wp8.15.json`. Item 2 records them before any fix. A states file's second set of measures, on a server of its own, is an entry of its `named_measures`, which `render_workbench.py --measures <name>` runs. Criterion 16's state is Continuum's Mesh on a charged tube meshed to at least 100,000 triangles | Criteria 6 and 16; "the kept scripts, not tests, measure the audit and speed marks" (the phase plan's *Verification*); decided by the plan |
| D10. The measures on the card | The Colab route runs the real server on the VM, from the wheel built here, in an environment that also holds what the kept script imports, and two projects uploaded built, because a frozen page answers no write and the redraw is a write. In order: the control, then C2 on the mesh of 100,000 triangles, then the charge map's redraw. The drag gates at 33 ms, the zoom at 33 ms where the control's zoom is within it, and the redraw at 200 ms, each at the 95th percentile. With no valid login, or a route that fails twice, the software marks gate alone and REV-258 stays open. The second attempt is a chore's (RUL-8.15-5) | RUL-P8.3-7; RUL-P8.1-5; RUL-8.15-5; criterion 7; *What the author supplies*; the route, decided by the plan |
| D11. Delivery | A stack of three parts, bottom to top: part 1 (items 1 to 7: the measures and what the server sends), part 2 (items 8 to 11: what the page draws and holds), part 3 (items 12 to 15: the marks measured whole in software and on the card, and the records) | Each part passes the gate alone, and the author reads the server's change, the drawing's and the numbers apart; ruled by the author (RUL-p986-1) |
| D12. Lanes | Serial | Serial about 825 min, 145 of them the review's fixes. The one split inside a part, items 3 and 4 beside items 5 and 6, saves at most 130 min, a sixth, under the quarter RUL-p722-2 asks; and both sides record `web/tests/answers/` again, which fails *Disjoint files*. Ruled by the author (RUL-p722-1) and decided by the plan |
| D13. The big project's slow causes | Fixed in this package where a profile shows the cause: a file read, hashed or parsed again while it stands, work done per point or per study that one pass can do, and rows or points drawn that are not in sight. The targets on `big`: ready within 10 s of a fresh start, each of *Runs*, Sweep, the project map and *Points* open within 3 s, a change answered within 1 s. No number, content hash, stored result, schema or dependency changes, and a test holds that each answer kept is dropped when what it depends on changes. Item 6a profiled the causes, their shares and the fixes, in *Grounding* under *D13* | The author's words during the build (RUL-8.15-4); the targets are the carrying session's, under the author's delegation; they gate nothing |

### Grounding

Checked at `774b45c`, D7's settings and topics at `0f92500`, and the facts that the review's fixes rest on at
`0a6d391`, with the sources of Lumino 2.11.0 and vtk.js 38.2.13. The numbers were measured in the session's container
on a charged tube meshed at `numerics.mesh.size_scale` 0.16, 97,374 triangles, by `nanopnp gui <project>
--no-browser` and `curl`.

**D1, the arrays sent once.**

- `src/nanopnp/gui/workbench/interface.py:Arrays.encode` writes a uint32 length, a JSON head
  `{"head", "arrays": [{name, dtype, shape, offset}]}`, padding to 8 bytes, then every array's bytes. It takes no
  argument, so each answer carries every array. The change gives it `held: frozenset[str]`, adds `key` to each
  descriptor, and writes `offset: null` and no bytes for an array whose key is held.
- `src/nanopnp/gui/workbench/app.py:_call` returns `Response(value.encode(), media_type=ARRAYS_MEDIA_TYPE)` for a
  handler's `Arrays`; `install`'s `read` route builds the parameters from the query alone. The held keys therefore
  travel in a request header, which `read` hands to `_call`, and no handler's signature changes. A query parameter
  would reach the handler, and `_unbound` refuses one that a handler does not take.
- `web/src/platform/server.ts:server.arrays` fetches and calls `decodeArrays`, which builds each typed array as a view
  on the answer's buffer. `web/src/workbench-api.d.ts` declares `arrays(name, parameters?)` on `WorkbenchApi.server`.
  The change adds an optional third argument, the answer held; `decodeArrays` takes a held array's `NamedArray` from
  it, the same object, so `===` says that an array is unchanged.
- A plugin's `workbench.server` is not `server.ts`'s object but the wrapper that `web/src/platform/workbench.ts`
  builds for each plugin, `arrays: (name, parameters) => server.arrays(owner, name, parameters)`, which would drop a
  third argument. The wrapper passes the answer held on.
- `web/plugins/views/source.ts:Source.once` makes every view's read; a `Source` of kind `arrays` keeps no answer
  today. It is the one caller that passes the answer held, so the map and the revolved view get D1 with no change of
  their own.
- Continuum's Mesh scene is 2,025,688 bytes: `mesh.points` float32 `[49090, 2]`, `mesh.triangles` uint32
  `[97374, 3]`, `mesh.values` float32 `[97374]` and eight small arrays, under a head of 4,704 bytes. Its first read on
  a fresh server took 1.43 s and later ones 63 to 86 ms. The marks read is 430 bytes in 3 ms. The answer is not
  compressed.
- `src/nanopnp/gui/web/plane.py:_mesh_layer` turns the mesh's arrays into lists (`.tolist()`), and
  `src/nanopnp/gui/workbench/scenes.py:_plane_layer` turns them back with `np.asarray`. Its `mesh_held` parameter
  leaves the geometry out, and `plane`, `_conditions_plane`, `_supplied_conditions`, `physics_plane` and
  `gui/web/physics.py`'s `plane` pass it on, but no suite passes a value and no test names it. `_plane_layer` refuses
  a mesh layer without `vertices_nm`. The suites turn a `Plane` into a scene through `scenes.from_plane` alone
  (Continuum, Meso and Physics), and Meso's `_grids` reads only the image layers' ids, so the mesh's arrays can pass
  through as arrays.
- `src/nanopnp/gui/workbench/suites/meso.py` puts `LOOK` among `SCENE_TOPICS`, and `MesoSide.pick` and `probe` name
  `LOOK`, so each reads the map's scene, its grid included, again. Its section's conversion is kept by the artefact's
  hash. D1 leaves the grid's bytes out, and the suite does not change.
- `web/tests/answers/` holds recorded arrays answers, which VER-122 compares with the server's. Each gains its keys,
  so the folders that hold an arrays answer are recorded again with `uv run just web-answers all`. The component tests' two
  stand-ins (`web/tests/answers.ts:encoded`) leave a held array out as the server does, with a key they make anew from
  its bytes, so an array that a test changed is sent.
- `docs/guide/plugins.md` describes `arrays(name, params)` and `interface.Arrays(head, arrays)`; the interface stays
  version 0 (`app.py:INTERFACE`), and the argument and the key are additions.

**D2, the marks' topic.**

- `src/nanopnp/gui/workbench/suites/continuum.py:ContinuumSide.probe` and `clear` call `context.changed(TOPIC)`.
  `mesh` and `region` give their scenes `SCENE_TOPICS`, `(TOPIC, "frame:queue")`, and `marks` gives `[TOPIC]`, so a
  probe reads the 2 MB scene again beside the 430-byte marks.
- `_pick`, `_band`, `_element` and `edges` change what `plane` draws (`pick`, `band`, `element`, `edges`), so their
  scene read stays. After D1 a pick sends the head and the `focus` indices, and no point or triangle.
- `web/plugins/views/map/view.ts:mount` listens on the marks' own `topics` (`listenMarks`, `readMarks`) apart from the
  scene's `Source`, so it needs no change.
- Analysis keeps its probes and cuts in the results file: `AnalysisSide._write` names `TOPIC`, `analysis:results`,
  which `MAP_TOPICS` hold, so a mark moved reads the map's scene again, and a cut's plot must read again too.
  Continuum's Mesh map has no cut, so criterion 16's cut is measured on Analysis's map in the `solved` state, by the
  same rule: no array the page holds is sent again.
- `tests/tier1/gui/test_gui_continuum_side.py` holds the suite's `…_names_the_topics_…` test, which
  `tests/gui/gui_heard.py:redrawn` backs. `web/tests/writes.json` admits each write's arguments, which do not change.

**D3, the objects and the arrays.**

- `web/plugins/views/map/draw.ts:Drawing.setScene` removes every actor from the renderer, drops its list and builds
  each layer again through `Drawing.layer`. Nothing calls `delete()` on an actor, a mapper, a poly data or a lookup
  table; `Drawing.dispose` deletes the window, the renderer and the OpenGL window alone.
  `web/plugins/views/revolved/view.ts`'s `Drawing` does the same.
- In vtk.js 38.2.13, `Rendering/OpenGL/PolyDataMapper.js` chains `releaseGraphicsResources` into `delete`, and
  `OpenGL/RenderWindow.js:unregisterGraphicsResourceUser` releases a shared resource when its last user goes.
- `Drawing.layer` reads each array through `MapScene.points`, `triangles`, `values`, `indices` and `table`
  (`map/scene.ts:sceneOf`), which return the `NamedArray`'s `values`. With D1 those are the same objects across reads
  where unchanged, so a layer is kept when its JSON description and each array it names are identical.
- Three things that a layer draws by are in neither. `coloured` sets the mapper's scalar range from
  `head.bars[bar].span`, and `restyle` refills the table and never sets the range, so a typed limit of a bar changes
  only the head. `setScene` gives each layer the height `(index + 1) * STEP_Z`, which `lifted` writes into its points,
  so a layer inserted before a kept one would leave both at one height. And `setScene` alone applies
  `shown(layer.id)` to the actors it makes.
- Arrays made per element today: `isolines` builds a three-element array per triangle and a nested array per level
  and pushes onto a `number[]`; the grid's loops call `corners.set([…])` per corner and `quads.set([…])` per cell; the
  band's outline runs `Array.from(…).filter(…)` and `flatMap` with a spread per cell.
- `web/tests/views/map.test.ts` mounts the map over recorded answers (`mountView`) and reads the drawing through the
  handle's `probe()` and `measures`.

**D4, the grid.**

- `Drawing.layer`'s `grid` case builds `(nr + 1)(nz + 1)` corners and `nr · nz` quads with one scalar a cell,
  coloured through `coloured`'s lookup table. `mapped(values, table, low, high, blank)` in the same file already turns
  values into RGBA through a bar's table for `cellColours`.
- A grid's edges are uniform wherever one is made: `scenes.py:grid_of` spaces them by the picture's `spacing_nm`, and
  `_edges_of` by the centres' first step. The texture's rectangle spans the first edge to the last.
- vtk.js 38.2.13 has `Rendering/Core/Texture` with `setInterpolate`, `setJsImageData`, `setEdgeClamp` and
  `setRepeat`, and `Prop.addTexture`; texture coordinates are the point data's `TCoords`. Its
  `Rendering/OpenGL/Texture.js` samples nearest where `getInterpolate()` is false, and uploads `jsImageData` through
  `create2DFromRaw` with `flip: true`, which sets `UNPACK_FLIP_Y_WEBGL`: the image's first row lands at t = 1.
- `mapped` returns a `Uint8Array`, which the `ImageData` constructor refuses: it takes a `Uint8ClampedArray`. The
  grid's values lie row by row from the first z edge, `values[j * nr + i]`.
- `Drawing.restyle` refills each bar's lookup table on a theme change; a grid's texels are coloured again there.
- The value under the pointer and a probe on a grid are the server's (`scenes.Grid.at`), so no number moves to the
  page (QR-13).

**D5, the hidden views.**

- `web/src/platform/workspace.ts` keeps each hidden suite's arrangement in `kept`, "their views unparented but
  alive"; `workspace.show` swaps arrangements through `lay`, and a view is disposed only when no arrangement names it.
- `ViewWidget.onAfterShow` calls the handle's `resize`, but a return to a suite never reaches it. Lumino 2.11.0's
  `DockLayout.restoreLayout` builds the tab bars, whose `currentChanged` calls `show()` on the current widget, before
  `attachWidget`, and `Widget.show()` sends `after-show` only to an attached widget. The returning view gets
  `after-attach`, where `onAfterAttach` returns at once for a mounted widget, and then the layout's resize, so
  `ViewWidget.resize()`, which answers only while `isVisible`, is the one path that every way of showing a view ends
  in. A tab chosen in an area does send `after-show`. `isVisible` is true after either and false after a hide or a
  detach, and `dock.layoutModified` calls `layoutChanged` after a tab change, a view opened or closed and a suite
  change.
- A hidden view stays subscribed: its `Source` reads on its topics and calls the view's draw, which reaches
  `Drawing.setScene`, and the theme's listener calls `Drawing.restyle`. The molecule's `show` awaits
  `canvas3d.didDraw` inside the `loading` chain, which a canvas without a context may never send. The workspace's
  `drawings()` asks shown views alone. A view mounted by `workspace.embed`, a dialog's or a bottom tab's, is no
  `ViewWidget` and stays outside the budget.
- `ViewHandle` (`web/src/workbench-api.d.ts`) has `resize`, `probe`, `measures`, `properties`, `drawings` and
  `dispose`, and nothing that says a view is hidden.
- Each of `map/draw.ts`, `revolved/view.ts` and `molecule/view.ts` counts `webglcontextlost` in `contextLost` and
  does nothing more. vtk.js's OpenGL window prevents the event's default and listens for `webglcontextrestored`
  (`restoreContext`), after which it builds its resources again at the next render. The vendored Mol* 5.13.1 handles
  both events itself.
- `kit.cjs`'s P1 and P3 hide a tab, not a suite, and fail on any `contextLost`; they count the WebGL contexts made
  through a wrapped `HTMLCanvasElement.prototype.getContext`.
- `map/view.ts:mount` and the revolved view's `mount` each hold their `Drawing` in a `const`, with the scene, the
  look and the camera beside it, so a drawing made anew needs no read.
- Headless Chrome allows 16 contexts, takes the oldest and restores none it took (item 10). D5 relies on neither: a
  lost context is answered by a new drawing.

**D6, the molecule's text.**

- `src/nanopnp/gui/workbench/suites/molecular.py:MolecularSide.scene` calls `structure_text(shown)` and hashes the
  text with SHA-256 for the address's stamp at every read; `MolecularSide.file` calls it again for each file. While
  Prepare previews a typed placement (`placed` is not None) the scene draws and hashes `source_text(placed[0])`
  instead, under the address `source`, which `file` answers from `source_text(shown.raw_source())`.
- `src/nanopnp/gui/web/molview.py:structure_text` reads the protonation table (`_table`) or the aligned ensemble
  (`_ensemble`) from the store each time and formats every atom in `_pdb_text`; `pqr_frame` already keeps a PQR's
  frame by path and time, and `source_text` reads the source file whole.
- `plane.py:_kept` is the bounded cache the mesh uses, which the text's cache follows.

**D7, the store.**

- `src/nanopnp/gui/web/study.py:preflight` keeps its answer by a signature that ends in `cleaned`, and
  `StudySide._preflight` passes `Opened.cleaned`, which `FrameSide.clean_store` and `Opened.switch` alone raise.
  `clean_store` names `frame:store`, which Study's `MAP_TOPICS` hold.
- `study.py:planned` keeps the sweep's plan with its forecast of the store under `(_texts, linked, ended)`, with no
  `cleaned`. Its five callers in `suites/study.py` (`points`, `estimated`, `script`, `_sweep_held` and the form's
  `_sweep`) draw Sweep's *Points*, estimate and form from it, so a read on `frame:store` alone would get the forecast
  kept.
- Analysis says what is built too: its form shows *Solve removed* and offers *Solve again* where
  `AnalysisModel.state(run)` is `removed`. Its `SCENE_TOPICS`, which `MAP_TOPICS` extend, hold no `frame:store`.
- Every removal goes through `src/nanopnp/io/store.py:Store._remove`, which `Store.remove` and `Store.evict` call
  under `Store.cleaning`, whichever program runs it. It raises `StoreError` at a path outside the store, after the
  entries before it are gone, and `FrameSide.clean_store` turns a `StoreError` or an `OSError` into a refusal. An entry lies at `artefacts/<slug>/<two characters>/<digest>`,
  so watching for a removal by folder times would read up to 256 folders a schema.
- `src/nanopnp/gui/workbench/follow.py:_read` stats each followed path at every catch-up, each `FOLLOW_S` of 1 s,
  and twice around each served read (`Follow.reading`); `TOPICS_OF` gives each kind of path its topics. The store is
  not among them.
- `Follow.settle` takes a path a served write changed where the write's topics hold every topic of the path's kind,
  so a kind whose one topic is `frame:store` is settled by `clean_store`. `Opened.switch`, `states.boot_project` and
  `gui/web/server.py` cap the store outside a served write (`states.cap_store`), and the follower names those at
  its next catch-up. Each reaches `Store.evict` through `api/project/storage.py`'s `clean`.
- `frame:store` is listened on by the frame's store view and Study's `MAP_TOPICS` alone; no suite's `SCENE_TOPICS`
  or tool topics hold it, so a clean-up by the window itself leaves their built marks as they were.
- `src/nanopnp/gui/web/settings.py:register` declares a `Setting` (`id`, section, title, description, keywords,
  scope, default, adapter); `store_cap_gb` is the model, in `runs` with scope `both`. `Opened.settings.value(id)`
  reads one. `tests/tier1/gui/test_gui_settings.py` lists a value for every setting, and each folder of
  `web/tests/answers/` records `settings.json`.
- §5.3.2's NOTE on the store's clean-up is the clause the mark amends.

**D8, the first read and the big project.**

- No fixture holds a big project: `gui/web/states.py:SOLVED` has a sweep of two points and `SHARED` three studies.
  `states._solve` runs its sweep with `api.sweep.run_plan`, `Project.studies.clone` copies a study, and
  `docs/guide/sweeps.md` gives the `generate:` and `sample:` axes that WP8.29 built.
- A study has one sweep file, `sweeps/<study>.sweep.yaml`, and `clone` copies it with the study. `_solve` writes the
  first study's, of two points.
- A solved project cannot be copied: `solved.py` says that its records and its sweep's plan "name their folders
  whole", so `render_workbench.py:BUILT_IN_PLACE` builds `solved` afresh for each server. `build_project` stages a
  cached project under another name and renames it, which moves it as a copy does.
- `ProjectRuns.sweep_points`, `gui/web/runs.py`, `gui/web/map.py:ProjectMap` and Sweep's *Points* are what the three
  screens read. `follow.py:_read` globs `runs/*/*/run.json` on every read, which grows with the runs.
- `frames.cjs`'s C1 runs five fresh pages on one server, so only its first page meets a cold server: 1,042 ms against
  361 to 371 ms on WP8.07's mesh, and 2,562 ms against 1,161 to 1,276 ms on WP8.21's map.

**D9, the measures in software.**

- `.claude/scripts/gui/frames.cjs` measures C1, C2, K7 and P2 over a states file's `measures` (`viewsC1`, `viewsC2`,
  `viewsK7`, `viewsP2`, `viewsGripP2`), with its lines in `LINES`; `render_workbench.py --frames` resolves the file
  and starts its servers. `kit.cjs --phase frame` measures P1 and P3.
- `render_workbench.py:measure` starts, with `--frames`, the one server `spec["measures"]["server"]`, and `resolve`
  gives a `url` and expanded `steps` to the top-level `measures` alone (`placed`), which `frames.cjs` reads as
  `spec.measures`. `continuum.states.json`'s is the server `fixture`, and `study.states.json` has no `measures`. An
  entry nested in `measures` would therefore get no server, no `url` and no `steps`.
- The states files with `measures` are `gallery/views.states.json`, `physics.states.json`, `continuum.states.json`,
  `meso.states.json`, `molecular.states.json` and `analysis.states.json`. The first three read the trial's fixture
  (`fixture.sh`), which is fetched with `gh` or solved in about 36 minutes.
- `continuum.states.json`'s `measures` open the gallery's map of the fixture, not Continuum's own Mesh. The charged
  tube writes `numerics.mesh.size_scale: 5.0`. At 0.2 it meshes to 68,355 triangles in 19 s and at 0.16 to 97,374, so
  0.15 gives 108,052; the script asserts at least 100,000.
- `render_workbench.py:PROJECTS` names the projects a states file's server may open, each built by a kept script of
  the folder (`pore.py`, `solved.py`, `empty.py`) and cached under `<git common dir>/wp8.08/` by the script's digest.
- `meso.states.json`'s `measures.map` is the charge map of `pore`, which `pore.py` walks to its charge.
- Earlier measures, for the prediction, each at the 95th percentile: C2's drag 25 to 46 ms and its zoom 42 to 80 ms,
  K7 91 to 124 ms, P2 30 to 35 ms (`docs/design/audit/wp8.05.json` to `wp8.21.json`).

**D10, the card.**

- `.claude/scripts/gui/colab.sh` uploads a static build with `frames.cjs` in 3 MB parts and runs `colab_t4.py`, which
  serves it with `python3 -m http.server`. The rebuilt workbench has no static build that answers a write:
  `render_workbench.py --try` freezes a walk's reads and "treats every write as a no-op".
- `fixture_folder` asks `git` for the common folder with `check=True`, and the VM has none. `project_folder` calls
  it for the projects' cache, and `resolve` for every states file with `measures`, so the variable that names the
  cache is read in `fixture_folder` itself.
- `render_workbench.py` imports `playwright.sync_api` and `PIL` at its top. `playwright` is a development dependency
  and Pillow comes with the `structure` extra's packages, so the wheel alone brings neither; `colab_t4.py` installs
  the npm `playwright` only. `measure` calls `install_boards(site, spec.get("boards", True))`, and neither
  `continuum.states.json` nor `meso.states.json` sets `boards` false, so it crops the two pictures
  `docs/design/trial/map-renders/canvas-map-and-cut-in-two-groups-{light,dark}.png`, outside the scripts' folder.
- `NANOPNP_COLAB_ADC` is set in the session's environment. Whether the login is still valid is known only at the run.
- WP8.01's run took about 5 minutes and 0.03 compute units
  (`knowledge/07-software-stack/a-browser-on-a-colab-t4.md`). A run of that length is the main session's `RUN`.
- REV-258's protocol clicked a residue's charged atoms 20 times and timed the markers' paint and Mol*'s second frame.
  On the rebuilt workbench the click is `MesoSide.probe` on Charge map, which picks the residue while linked.

**D13, what the profile of `big` found (item 6a).** Served in place, profiled on 23 December 2026 with one read at a
time and with the page's own reads. The page was ready 109 to 281 s after its first request.

| # | Cause | Its cost | The fix |
|---|---|---|---|
| 1 | `Follow.reading` stats every followed file, 1,000 runs among them, before and after each read, though it takes only the project file, the results file and the comparisons | 55 ms of every read, about 60 reads at a start | It stats those alone (6b) |
| 2 | `frame/marks` reads and checks each of 1,000 runs twice, for `impacts` and for `stale`: its YAML case, its manifest's hash and the three model files again for each run. A start asks for it three times at once, and waits for it | 25 to 32 s alone, 92 to 114 s of a start | One pass gives both; a run's own files are read once while their stamps stand; a model file once a pass; reads at once share one answer (6c) |
| 3 | `Outdated` asks for one run's staleness at a time, and each finds its study by reading all 1,000 member files and 50 plans | 138 ms a run, 138 s of work behind the page once a sweep is listed | One listing for all the runs asked for (6c) |
| 4 | `_plan` of a sample of 5,000 points: each point parses the mesh, the region and the profile, checks its whole case, and hashes 46 times. *Points* open in the saved layout ask for it at every start, three reads at once | 85 s, 57 of them the forecast; 17 ms a point | Shared files read once a plan, reads at once share one plan (6f) |
| 5 | `load_yaml` parses one text again and again in Python: 2,705 times for about 160 files in one read of the project map; `Case.source` writes its YAML again at each call | 3.2 to 4.2 s of the project map | A text's reading kept (6d) |
| 6 | `analysis/tree` reads each plan once a study and once a run entry, each run's record four times, and each manifest for its deviations | 4.6 s a read | Each kept while its file stands (6e) |
| 7 | Reads at once hand the interpreter's lock to each other at each file they open: found once causes 1 to 6 were fixed | Seven reads of a selection take 7.2 s and 9 s of processor together, 2.2 s one after another; 37 s for the map beside a plan | A read waits its turn, for at most 2 s, and a plan makes way before each point (6g) |

After items 6b to 6g, on the same project and machine (no solve runs and no stabilisation applies): the page is ready
4.7 s after a fresh start, where it took 110 to 209 s; *Runs* opens in 1.0 s (5.4), its sweep in 0.4 s (7.2) and
answers in 0.4 s (10.9), and the project map opens in 0.6 s (4.8) and answers in 0.8 s (25.1), each a median. *Points*
opens in 27 to 28 s where its plan is not kept, and in 0.2 s where it is; before, it did not open within 300 s. A
typed seed is answered in 27 s. What is left of *Points* is the plan and its forecast, 21 s with nothing beside them,
which check, resolve and hash each of 5,000 new points: no kept answer shortens a new sample. Its targets need the
rows shown before the forecast is known, which was put to the author.

> **Outcome — *Points* answers before its plan is known (item 6h).** "Rows first, the forecast after (Recommended)" was
> taken by the carrying session under the author's delegation, not picked by the author
> ([REV-8.15-1](../../project/review/REV-8.15-1.md)). Listing 5,000 points takes 0.13 to 0.18 s. *Points* now opens in
> 0.6 s (27) and answers a typed seed in 0.6 s (27), each a median, 1.2 s at the worst of 20; what each point builds
> is drawn 30 to 32 s after, where the table was empty for 27. Beside a plan being worked out the project map answers a
> change in 1.2 s, and in 0.7 s once it is. The work beside the page showed cause 8: the look at the
> project's files each second, 0.2 s of its own, took 2.8 s beside a plan, since it hands the interpreter's lock over
> at each of 1,000 files, and a write waited for it. A plan now makes way for it and for a write too.

> **Outcome — the big project meets every target but one, at the 95th percentile (item 12).** Measured whole on the
> landed page ([the audit](../../design/audit/wp8.15.json), `after.study.big`), median and 95th percentile: *Runs* opens
> in 468 and 1,580 ms; Sweep opens in 365 and 623 ms and answers in 329 and 592; the project map opens in 535 and 545 ms
> and answers in 895 and 1,063; *Points* opens in 396 and 665 ms and answers in 596 and 810. The page is ready in 1.7 to
> 5.6 s. The map's change is over 1 s where the read of the marks had begun before the map's
> ([REV-8.15-2](../../project/review/REV-8.15-2.md), WP8.16's). `frames.cjs` now holds `big` to RUL-8.15-4's targets, at
> both the median and the 95th percentile; it held it to RUL-8.15-1's two numbers until then.

### Implementation details

**Item 1, the projects and the states.** `fine.py` and `big.py` each hold `build(folder) -> Path`, as `pore.py` does.

- `fine.build` writes the charged tube with `validation.charged_tube.write_charged_tube`, sets
  `numerics.mesh.size_scale` to 0.15 in the case file, imports it into `Project.create(folder, "fine")`, and runs
  `project.session().run(project.models.build_case("continuum", "charged-tube"), upto="mesh")`. It raises where the
  mesh holds under 100,000 triangles.
- `big.build` makes the `solved` state's project as `solved.py` does, named `big`, in this order. It clones the
  study 49 times with `Project.studies.clone`, as `study-02` to `study-50`, each clone taking `_solve`'s sweep of two
  points, planned and not run. It then writes the first study's sweep file anew, a sweep of
  `boundary_conditions.bias_V` by `generate: {kind: linear, start: -0.05, stop: 0.05, count: 1000}`, and runs it with
  `api.sweep.run_plan`, as `gui/web/states.py:_solve` runs its sweep. Last it writes `study-50`'s sweep file anew,
  its one axis a `sample:` of `method: latin_hypercube`, `count: 5000`, `seed: 7` and the range −0.05 to 0.05 of the
  bias, planned and not run, and then the file `built` in the project's folder. *Runs* is measured on the first
  study and *Points* on `study-50`.
- `render_workbench.py:PROJECTS` gains `fine` and `big`. `fine` is cached and copied as `pore` is: it holds no run.
  `big` is served where it was built, since its runs' records name their folders whole: `SERVED_IN_PLACE = ("big",)`,
  for which `project_folder` builds straight into `<cache>/big-<digest>`, with no staging and no rename, where that
  folder lacks `built` (emptying it first), and returns that folder. Its build is one `RUN`. The `big` mark types
  the seed 7 back at its end, so the cached sweep file stands as built.
- Where `NANOPNP_GUI_CACHE` is set, `fixture_folder` returns `<its value>/wp8.01/fixture` and calls no `git`, so
  `project_folder` reads `<its value>/wp8.08/` and `resolve` runs on a machine with no repository.
- `--measures <name>` is `render_workbench.py`'s: `measure` takes it out of the arguments and puts
  `spec["named_measures"][name]` in place of `spec["measures"]` before it chooses the server and resolves, so that
  entry's server starts, `placed` gives it its `url` and `steps`, and `frames.cjs` reads `spec.measures` as before.
  Each entry of `named_measures` is whole: it has its own `server` and `steps`. `resolve` expands the lists of steps
  at any depth of the measures, and `--kit` starts only the servers that its `--state-ids` and `--only` ask for, so
  `mesh-100k` is drawn without the trial's fixture.
- `continuum.states.json` gains the server `fine` (`"project": "fine"`), the state `mesh-100k` (Mesh's tool shown) and
  `named_measures.fine`: `{server: "fine", steps: [<reset the layout, show Continuum>], map: {view, row, layers:
  ["mesh"]}, bytes: [<steps>]}`. `meso.states.json`'s `measures` gain `redraw: {view, points}`, and
  `study.states.json` gains the server `big` and `named_measures.big`: `{server: "big", steps, screens}`, each
  screen with its `open` and `change` steps.

**Item 2, the marks.** Each is a function of `frames.cjs` beside `viewsC1`, chosen by `--marks`.

| Mark | Protocol | Met when |
|---|---|---|
| `bytes` | Open the map; keep every `/api/read/` answer's name, length and, for arrays, its descriptors. After each step of the measures' `bytes` (a probe placed, a part picked, a band picked, the probe cleared), once the page's state hook counts no request in flight, list the reads made. On `analysis.states.json`, the same after a cut typed | No read after a step carries bytes of an array the page held, and the probe's steps read no scene |
| `redraw` | On Meso's Charge map of `pore`, 23 clicks at `measures.redraw.points`, each from the click to the frame after the map's next draw; beside it `whole`, to the map's last draw, its marks and its scene both read, and the molecule's next frame; the first three dropped | Median and 95th percentile within 200 ms; in software it is reported |
| `cold` | Per states file, on a freshly started server: the page's start, then each entry of `measures.cold` on a fresh page, a tool or a node opened and the time to the frame after each of its views' first draw, and each read's duration | Reported (D8) |
| `control` | On `about:blank` with a `div` whose text each `pointermove` and `wheel` rewrites: C2's 60 moves and 40 wheel steps, each from the event to the next frame | Reported; it sets whether the zoom gates (D10) |
| `big` | For each screen of the measures' `screens` (*Runs*, its long sweep unfolded, the project map, *Points*): five opens on fresh pages, then 20 changes (a point's row picked, a study of the map selected, the sample's seed typed), each to the frame after the view's next draw. A screen makes fewer once its opens, or its changes, have gone on for 5 minutes, and stops at a draw that takes longer, which it reports | Reported beside D13's targets (D8) |

`docs/design/audit/wp8.15.json` holds `about`, `before` (item 2), `after` (item 12), each a map from the states
file's name to its marks, `big`, `cold` and `faults_fixed`. `wp8.15-t4.json` holds the card's `renderer`, `control`,
`c2` and `redraw`.

> **Outcome — in software, a slow redraw is the molecule's drawing (item 12).** At item 12, after item 10, Charge map's
> redraw had a median of 105 ms and a 95th percentile of 1,184 ms: 7 clicks of 20 waited for the molecule. A profile of
> those clicks shows five frames of about 255 ms in a row, spent in the renderer and not in the page's code, as Mol*
> refines its picture (its temporal multisampling); the map's answer, there after 0.15 s, is taken up between them. With
> the refinement switched off in the built page alone, the slow clicks took 415 ms, one such frame. SwiftShader draws
> them, so the card's run decides (item 14), and no code changed. The figures of item 10 blamed Mol*'s loading.

> **Outcome — the marks taken again after the reviews (24 December 2026).** On ab6d5f457, the head that holds every
> part's review fixes, the marks but the big project's were taken again on an idle machine and replace item 12's under
> the audit's `after`. Every line of criteria 6 and 16 is met again. The charge map's redraw has a median of 122 ms and
> a 95th percentile of 1,548 ms, 5 clicks of 20 taking more than 1 s; to the map's last draw 1,379 / 1,911 ms, and the
> molecule beside it 437 / 604 ms. The profile and the trial without refinement were not repeated. The `big` mark's
> numbers are those of 31458b587, before the reviews' fixes to part 1. The pack's dry run passed on the same head with
> the review's stricter check (item 13).

**Item 3, the arrays.** The key is `hashlib.blake2b(digest_size=8)` over the dtype's name, the shape as text and the
bytes sent, in hexadecimal. A descriptor is `{name, dtype, shape, key, offset}`, `offset` null for a held array. The
request header is `X-Nanopnp-Held`, the keys joined by commas; `read` passes it to `_call` as `held`, and `_call` to
`Arrays.encode(held)`. On the page, `server.arrays(owner, name, parameters, held?)` sends the header from `held`'s
descriptors and `decodeArrays(buffer, held?)` fills a null offset by key, refusing a key that `held` lacks ("The read
left out an array the page does not hold"). `NamedArray` gains `key`. `web/src/platform/workbench.ts`'s wrapper
becomes `arrays: (name, parameters, held) => server.arrays(owner, name, parameters, held)`. `Source` keeps its last
arrays answer and passes it. Record `web/tests/answers/` again (`uv run just web-answers all`; a `RUN` where it
takes over 4 minutes).

**Item 4.** `MARKS_TOPIC = "continuum:marks"`; Mesh's `marks` gives
`topics=[TOPIC, MARKS_TOPIC]`, since a file's change moves a probe's values; Region's, which hold no probe, stay on
`TOPIC`. `_mesh_layer` returns `vertices_nm`, `triangles`, `material`, `values` and `outlined` as arrays, rounded
as today, and `_plane_layer` reads them with `np.asarray`.

**Item 5.** `molview.py` gains `_TEXTS` with `_kept`'s rule and `TEXTS_HELD = 16`; a key is the artefact's hash, or
the file's path, time and size, with the frame; the kept value is `(text, form, stamp)`, and `structure_text` returns
the first two as today. `source_text` keeps its text the same way, by the source file's path, time and size.
`MolecularSide.scene` takes the stamp from `molview.structure_stamp(model, frame)` where `placed` is None and from
`molview.source_stamp(placed[0])` where Prepare previews a placement, so each address is stamped by the text it
serves.

**Item 6.** `Store._remove` writes the mark in a `finally`, wherever its list of removed entries is not empty:
`atomic_write_bytes(root / "cleaned", f"{time.time_ns()}\n".encode())`. A clean-up that removes an entry and then
raises therefore still writes it. An `OSError` of that write is logged as a warning and not raised: the entries are
gone, and the clean-up answers as it did. `follow._read` stamps the file as kind `store`, with `TOPICS_OF["store"] =
("frame:store",)`, and `Follow._named` adds one to `Opened.cleaned` for it. `FrameSide.clean_store` already names
`frame:store`, so `Follow.settle` takes the workbench's own. `SCENE_TOPICS` and each tool's topics in Continuum,
Meso, Molecular, Physics, Study and Analysis gain `frame:store`, and `study.py:planned` takes `cleaned` into its
signature as `preflight` does, each of its five callers passing `Opened.cleaned`.

`follow.StoreFolders` keeps, per store, each folder `artefacts/*/*`'s time and its entries' names without a leading
dot. `removed()` lists each folder whose time moved and answers true where a name it held is gone, or where a folder
that held a name is itself gone, which also covers a schema's folder or `artefacts/` deleted whole; an empty folder
gone is no removal. `take()` reads the listing and answers nothing. `Follow.catch_up` asks `removed()` every
`STORE_FOLLOW_S`, 5 s by an injected clock, while the setting is on, and treats a removal as the mark. It calls
`take()` instead at the first pass after the setting turns on and whenever it names the mark, and `Follow.settle`
calls it where it takes the mark, so no clean-up by nanopnp, the workbench's own included, is named again by the
folders. The setting is registered in `settings.py` under `runs`, scope `both`, default false, with
`terms=("store",)` and the description "Looks through the store's folders every 5 seconds. Slow on a network
drive."

**Item 8.** `Drawn` gains `signature`, the layer's JSON with its height, and `arrays`, the typed arrays it read;
`setScene` keeps a `Drawn` whose two match and calls `delete()` on every object of the rest, so a layer whose place
in the list moved is built anew at its new height. It sets `shown(layer.id)` on every layer's actors, kept or made,
and `restyle`, which it calls at every read, sets each mapper's scalar range from `spanOf(bar)` beside refilling its
table. The handle's `measures` gain `objects`, the live count, and `kept`, the ids kept at the last read. `isolines`
writes into a `Float32Array` that doubles when full.

As built: a layer holds the arrays its build read, so a pick that changes only a layer's focus colours its cells again
and keeps the objects. A part of the revolution is kept by its arrays alone and takes its opacity and colour anew.
vtk.js frees a replaced actor's buffers only at the next render, which a hidden view never makes, so `stage.ts`'s `Stage.drop`
removes the actor's OpenGL node at once. Where several held arrays have equal bytes, `decodeArrays` takes the one of
the array's own name: the protein's and the membrane's points are equal, and one part was built anew for nothing.

**Item 9.** A tile is a poly data built by hand: four points, one polygon and `TCoords`, a `vtkTexture` with
`setInterpolate(false)`, `setEdgeClamp(true)` and `setJsImageData(new ImageData(new Uint8ClampedArray(bytes.buffer),
nr, nz))`, `bytes` being `mapped(…)`'s, added with `actor.addTexture`. Since vtk.js flips the image at upload, the
points at the first z edge take t = 1 and those at the last t = 0, with s from 0 at the first r edge to 1 at the
last; the test's grid holds six different values, so a mirrored map fails it. `restyle` colours the texels again
where the theme, the bar's table or its span changed. The largest side is `gl.getParameter(gl.MAX_TEXTURE_SIZE)`.
The texture is made `resizable`: vtk.js gives any other one fixed storage, which takes no second image.

As built: D4's one rectangle holds where the cells are of one size, as every grid the server sends is. A plugin's own
grid may have uneven cells: along an axis with an edge more than a hundredth of a cell from its even place, the
rectangle is cut at every edge, each piece with its own texture coordinate (VER-124 (h)).

**Item 10.** `ViewHandle` gains `rest?(): void` and `wake?(): void`; a view with `rest` is a graphics view.
`ViewWidget.resize()` calls `wake` before the handle's `resize`, whenever the widget is visible: it is the one path
that a tab chosen, a mount and a return to a suite all end in, and `onAfterAttach` calls it for a widget already
mounted, so the wake does not wait for the layout's resize. `wake` on a view that is awake does nothing. The
budget's pass runs in `layoutChanged`: it stamps every visible graphics view with the pass's count, so a hidden
view's stamp says when it was last seen, and rests hidden ones, lowest stamp first, while more than `GRAPHICS_KEPT`,
8, are awake.

Both vtk.js views give their `Drawing` `rest()`, which calls `WEBGL_lose_context.loseContext()` and deletes the
window, the renderer, the OpenGL window, the canvas and every drawn object, and `wake()`, which makes them anew and
sets the held scene, look and camera. While it rests, `setScene`, `restyle`, `look`, `show` and the render the view
schedules keep their newest arguments in the `Drawing` and touch no vtk.js object, so a topic or a theme heard while
hidden costs no drawing and raises nothing, and the view's own furniture is drawn as ever. A `webglcontextlost` not
caused by `rest` rests the drawing too, and wakes it at once where its container is connected and has a size; a
hidden one waits for its show. The molecule's `rest` joins the `loading` chain, so no `show` is in flight when the
context goes, and while it rests the `Source`'s callback keeps the newest scene and starts no `show`. Its `wake`
calls `restoreContext()` and then shows the kept scene through `loading`; where the canvas's context is still lost
2 s later, the view loads its scene again by its own load, with the camera's snapshot. The item's first step
measures how many contexts the test browser allows and writes the number into `docs/design/audit/wp8.15.json`.

As built: the browser allows 16, takes the oldest away and gives none back (`contexts` in the audit), so a molecule
whose context it took is built anew after the 2 s. The map's and the revolution's `Drawing` share `stage.ts`'s `Staged`,
which holds `rest`, `wake` and the lost context. A drawing whose context is taken within 2 s of the last one made for it
so waits until those 2 s have passed, or a page that shows more views than the browser allows would take each one's
context from the next for ever. The budget's pass also runs once a view is mounted, which `layoutChanged` does not hear,
and wakes each view it finds shown, so that its count is right.

**Item 13.** `colab.sh --workbench` packs the wheel (`uv run just web`, then `uv build --wheel`), the folder
`.claude/scripts/gui/`, the two pictures of `docs/design/trial/map-renders/` that `install_boards` crops, each at
its path from the repository's root, the lock's versions as constraints, so that the projects' artefacts keep their
keys, and the cache's `wp8.08/fine-*` and `wp8.08/pore-*` folders: 85 MB in 29 parts. `colab_t4.py`
installs `uv`, makes a Python 3.12 environment, installs the wheel with its `gui` and `structure` extras and the
Python `playwright`, and runs `render_workbench.py --frames` twice with `NANOPNP_GUI_CACHE`,
`NANOPNP_CHROMIUM` and the card's flags: `continuum.states.json --measures fine --marks control,c2`, then
`meso.states.json --marks redraw`. A renderer string without `NVIDIA`, or with `SwiftShader`, is no measure. The dry
run, `NANOPNP_COLAB_DRY=1`, unpacks the archive into an empty folder outside the repository, makes the same
environment there, and runs both commands in software, so a module, a file, a built project or a `git` call that the
pack lacks fails here and not on the card. It takes about 2 minutes. `frames.cjs` exits 0 where a mark raised, so in both
runs a mark that timed nothing fails the step `marks`, and what the others measured is kept.

### Work items

Part 1, the measures and what the server sends.

- [x] 1. `.claude/scripts/gui/fine.py`, `big.py`, `render_workbench.py` (the two projects, `SERVED_IN_PLACE`,
  `--measures` and `NANOPNP_GUI_CACHE`), `continuum.states.json`, `meso.states.json`, `study.states.json` (D8, D9);
  hand back `RUN` for `big`'s build; done when the code and review say so, and
  `render_workbench.py --kit <out> --states continuum.states.json --state-ids mesh-100k --only k1` draws the state.
  **Executor:** main
- [x] 2. `.claude/scripts/gui/frames.cjs`: the marks `bytes`, `redraw`, `cold`, `control` and `big`;
  `docs/design/audit/wp8.15.json` with `before` (D8, D9); `.claude/skills/np-gui/render.md` names the
  marks; done when the code and review say so and `before` holds each mark on `continuum`, `meso`, `analysis` and
  `big`. **Executor:** main
- [x] 3. `interface.py`, `app.py`, `web/src/platform/server.ts`, `web/src/platform/workbench.ts`,
  `web/src/workbench-api.d.ts`, `web/plugins/views/source.ts`, `docs/guide/plugins.md`, `web/tests/answers/` recorded again (D1); the fixture
  plugin of `tests/tier1/gui/test_gui_workbench.py` gains a read that answers arrays; done when
  `tests/tier1/gui/test_gui_scenes.py`, `tests/tier1/gui/test_gui_workbench.py`, `tests/tier1/gui/test_gui_answers.py`
  and `web/tests/views/map.test.ts` pass. **Executor:** main
- [x] 4. `suites/continuum.py`, `gui/web/plane.py`, `gui/web/physics.py`, `scenes.py` (D1, D2); done when
  `tests/tier1/gui/test_gui_continuum_side.py`, `tests/tier1/gui/test_gui_physics_side.py`,
  `tests/tier1/gui/test_gui_meso_side.py`, `web/tests/suites/continuum.test.ts` and
  `tests/gui/suites/test_gui_continuum.py` pass. **Executor:** main
- [x] 5. `gui/web/molview.py`, `suites/molecular.py` (D6); done when `tests/tier1/gui/test_gui_molecular_side.py`
  passes. **Executor:** main
- [x] 6. `io/store.py`, `follow.py`, `gui/web/settings.py`, the six suites' topics, `gui/web/study.py` and
  `suites/study.py` (`planned`), §5.3.2's NOTE,
  `docs/guide/workbench.md`, `docs/project/review/REV-8.28-3.md` set `fixed`, `web/tests/answers/` recorded again
  (D7); done when `tests/tier1/api/test_store.py`, `tests/tier1/gui/test_gui_follow.py`,
  `tests/tier1/gui/test_gui_settings.py`, each suite's
  `tests/tier1/gui/test_gui_<suite>_side.py` and `tests/tier1/gui/test_gui_answers.py` pass. **Executor:** main
- [x] 6a. The profile of `big` (D13): the page's start, a study selected on the project map, a value typed in Sweep and
  *Points* opened, on the built project, which is left as it was found, its seed 7; the causes, their shares and the
  chosen fixes written into D13, and an item for each fix after this one, 6b onwards, with its files, its tests and
  its part (a fix of the browser's drawing goes in part 2); done when the code and review say so. Where the fixes
  look like more than about 4 agent hours together, or one needs a redesign, the cheap ones are built and the rest is
  put to the author. **Executor:** main
- [x] 6b. `gui/workbench/follow.py` (D13, cause 1): a read looks at the files it may write alone, and the look at every
  file lists each folder once; done when `tests/tier1/gui/test_gui_follow.py` passes. **Executor:** main
- [x] 6c. `api/project/runs.py`, `api/project/models.py`, `gui/web/tree.py`, `gui/workbench/outdated.py`,
  `gui/workbench/frame.py`, `pipeline/run.py` (D13, causes 2 and 3): the runs of a project compared in one pass, and what a run
  recorded kept while its files stand; done when `tests/tier1/api/test_project_stale.py`,
  `tests/tier1/api/test_project_forks.py`, `tests/tier1/gui/test_gui_frame_side.py` and
  `tests/tier1/gui/test_gui_study_side.py` pass. **Executor:** main
- [x] 6d. `core/documents.py`, `core/paths.py`, `api/case.py`, `io/case_paths.py` (D13, cause 5): a YAML text read once;
  done when their Tier 1 files and `tests/tier1/gui/test_gui_study_side.py` pass. **Executor:** main
- [x] 6e. `gui/workbench/suites/analysis.py`, `gui/web/analysis.py` (D13, cause 6): a sweep's plan and a run's
  deviations read once for the results tree; done when `tests/tier1/gui/test_gui_analysis_side.py` passes.
  **Executor:** main
- [x] 6f. `sweep/forecast.py`, `pipeline/run.py`, `mesh/ingest.py`, `io/artefact.py`, `gui/web/study.py` (D13, cause 4): a plan and its
  forecast read each shared file once, and three reads of one plan work it out once; done when
  `tests/tier1/sweep/` and `tests/tier1/gui/test_gui_study_side.py` pass. What *Points* then still misses of D13's
  targets is put to the author. **Executor:** main
- [x] 6g. `gui/web/turn.py`, new, `gui/workbench/app.py`, `gui/workbench/outdated.py`, `gui/web/study.py`,
  `sweep/plan.py`, `sweep/forecast.py`, `suites/study.py`, `gui/workbench/frame.py` (D13, cause 7): served reads work one at a time and a long plan makes
  way for them; done when `tests/tier1/gui/test_gui_turn.py`, new, `tests/tier1/gui/test_gui_study_side.py` and
  `tests/tier1/sweep/test_forecast.py` pass. **Executor:** main
- [x] 6h. `sweep/plan.py`, `gui/web/behind.py`, new, `gui/web/study.py`, `gui/web/turn.py`, `gui/workbench/app.py`,
  `gui/workbench/opened.py`, `suites/study.py`, `docs/guide/workbench.md`, `web/tests/answers/` recorded again (D13, what
  6f left): *Points* and Sweep's form answer with the sweep's outline, and the check and the forecast are worked out
  behind them and named on `study:plan`; a write and a script wait for the whole check. Done when
  `tests/tier1/gui/test_gui_behind.py`, new, `tests/tier1/gui/test_gui_turn.py`,
  `tests/tier1/gui/test_gui_study_side.py`, `tests/tier1/gui/test_gui_answers.py` and `web/tests/suites/study.test.ts`
  pass and both states are rendered in each theme. **Executor:** main
- [x] 7. Close part 1 (D11): `frames.cjs --marks bytes` run again and written under `after`; done when it lands and
  its pull request is open. **Executor:** main

Part 2, what the page draws and holds.

- [x] 8. `web/plugins/views/map/draw.ts`, `web/plugins/views/map/view.ts`, `web/plugins/views/revolved/view.ts`,
  `web/plugins/views/stage.ts`, new, and `web/src/platform/server.ts` (D3); done when `web/tests/views/map.test.ts`, `web/tests/views/revolved.test.ts` and
  `tests/gui/views/test_gui_views_map.py` pass. **Executor:** main
- [x] 9. `web/plugins/views/map/draw.ts`: the grid's texture (D4); done when `web/tests/views/map.test.ts`,
  `web/tests/suites/meso.test.ts` and `tests/gui/suites/test_gui_meso.py` pass. **Executor:** main
- [x] 10. `web/src/platform/workspace.ts`, `web/src/workbench-api.d.ts`, `web/plugins/views/stage.ts`, `map/draw.ts`, `map/view.ts`,
  `revolved/view.ts`, `molecule/view.ts`, `docs/guide/plugins.md` (D5); done when `web/tests/frame/graphics.test.ts`,
  new, `web/tests/views/map.test.ts`, `web/tests/views/revolved.test.ts`, `web/tests/views/molecule.test.ts`,
  `tests/gui/frame/test_gui_frame.py`, `tests/gui/views/test_gui_views_map.py` and
  `tests/gui/views/test_gui_views_others.py` pass. **Executor:** main
- [x] 11. Close part 2 (D11); done when it lands and its pull request is open. **Executor:** main

Part 3, the marks whole, the card and the records.

- [x] 12. The marks in software (D8, D9): `render_workbench.py --frames` over the six states files, `--kit --only
  p1,p3` over those that name the two marks, and `bytes`, `redraw`, `cold` and `big`, into
  `docs/design/audit/wp8.15.json`'s `after`; hand back `RUN` for `fixture.sh` where no fixture lies; a miss of criterion 6 or 16 is fixed here or put to the author; a first
  read over D8's 5 s, or a screen of `big` over one of D13's targets, gets its `docs/project/review/REV-8.15-<k>.md`, owned by WP8.16; done when the code and
  review say so and `after` holds every mark. **Executor:** main
- [x] 13. `.claude/scripts/gui/colab.sh`, `colab_t4.py`, `render_workbench.py` (D10); done when the code and review
  say so, `NANOPNP_COLAB_DRY=1 colab.sh --workbench <out>` packs and its run of the packed script from an empty
  folder writes the `control` mark (a `RUN` where it takes over 4 minutes), and the packed wheel holds
  `nanopnp/gui/workbench/static/index.html`. **Executor:** main
- [ ] 14. The card's run (D10): hand back `RUN` for `colab.sh --workbench docs/design/audit`; then
  `docs/design/audit/wp8.15-t4.json`, criterion 7's Outcome in the phase plan, REV-258 set `fixed` on the report or
  left open as D10 says, and `knowledge/07-software-stack/a-browser-on-a-colab-t4.md`; done when the code and review
  say so. **Executor:** main

  > **Outcome — the first attempt was refused before it began (24 December 2026).** Colab answered `colab new` with
  > "Allocation refused (precondition failed)", which can mean too many active sessions, or a temporary usage or capacity
  > limit; the account held one other session, not this package's. Nothing was uploaded or measured, and the balance did
  > not move. It is the first of D10's two attempts; the second waits until that session may have ended, after the
  > reviews. Criterion 7, [REV-258](../../project/review/REV-258.md) and the knowledge note say so until then.

  > **Outcome — item 14 has left the package (24 December 2026, RUL-8.15-5).** The author wrote: "L4 won't be available for a while, log it as a follow-up item for a chore". The item stays
  > unticked here; [REV-258](../../project/review/REV-258.md) says what the chore does and when.

  **What the second attempt needs.** [REV-258](../../project/review/REV-258.md) gives the steps before it and the
  command. Its records change by outcome:

  | Place | It measured | It failed again |
  |---|---|---|
  | `docs/design/audit/` | Add `wp8.15-t4.json` | Nothing |
  | The plan: the status line, *Built*, the In brief's cost and *What could go wrong*, item 14 | The numbers; tick 14, its Outcome with both attempts | "Two attempts failed, so the software marks gate alone (D10)"; tick 14 with that |
  | The phase plan: criterion 7's Outcome, WP8.15's entry | The drag, the zoom beside the control, and the redraw, each met or missed | "Not measured: both attempts failed" |
  | `docs/project/review/REV-258.md` | *The card* gets the numbers and the renderer; `status: fixed`, as RUL-P8.3-7 closes it on the report | *The card* gets the second failure; `status` stays `deferred` |
  | `docs/design/workbench.md`, *not yet measured on a graphics card* | The redraw's number | Stays |
  | The two notes in `knowledge/07-software-stack/` | `a-browser-on-a-colab-t4.md`: *has not run on a card yet* and *What it costs*; `arrays-sent-once-…md`: *Mol\* beside a map* | *A session refused* |
  | `changelog.d/wp8.15.md`, second sentence on | The speeds | "two attempts failed" |
  | `docs/plans/phase-8/current.md` | *What could go wrong*, REV-258 off the open list, *Merged*, *Next* | *What could go wrong*, *Merged*, *Next* |
  | The chore's pull request | In brief, criterion 7's row, *Measured*, *Deliberately not done* | The same, "both attempts failed" |

  A miss of the drag or of the redraw goes to the author with its cause: for the redraw, Mol*'s refinement of its picture
  (the Outcome under item 2's marks). A zoom over 33 ms is a miss only where the control's is within 33.

- [x] 15. The records: the ledger's seven lines, criteria 6 and 16's Outcomes, `changelog.d/wp8.15.md`, a knowledge
  note on the arrays' keys and the graphics budget with its log entry, the phase plan's delivered summary,
  `current.md`; done when the land's push gate passes. **Executor:** main

> **Outcome — the cost against the estimate.** D12 put the serial work at about 825 minutes, 13.75 hours, with the
> plan review's fixes. After the three parts' reviews, the branch's measured line reads:
>
> Measured (claude/optimistic-wright-2ey92v-part3): 1 session, 24 sub-agents, 11.7 agent hours, 8 touches; claude-fable-5-2 0.24 M out, 46 M cached, claude-haiku-5-5 0.00 M out, 0 M cached, claude-opus-5-6 1.01 M out, 186 M cached, claude-sonnet-5-6 0.03 M out, 2 M cached

### Verification

Each Tier 1 test takes its project from the fixtures its file already uses (`bench`, `looked`), and each component
test draws over `web/tests/answers/` with `mountView` or `openPage`. Every oracle is exact.

| Test file | Tier | Identifier | Oracle and how it obtains its object |
|---|---|---|---|
| `tests/tier1/gui/test_gui_scenes.py` | 1 | VER-124 (a) | Two `Arrays` built in the test from NumPy arrays: equal arrays share a key, a changed dtype, shape or byte each changes it; `encode(held)` leaves out exactly the held arrays, the others' bytes equal `encode()`'s |
| `tests/tier1/gui/test_gui_workbench.py` | 1 | VER-124 (b) | The file's `served` workbench over HTTP, its fixture plugin answering two arrays: read, then read again with one key in `X-Nanopnp-Held`; that array has no bytes and the answer is shorter by them, and an unknown key changes nothing |
| `tests/tier1/gui/test_gui_continuum_side.py` | 1 | VER-124 (c) | `test_ver105_each_write_names_the_topics_of_every_view_it_changes`, extended: `probe` and `clear` name `continuum:marks` and not the scene's topic; `pick`, `band`, the element and `edges` name the scene's; `tests/gui/gui_heard.py:redrawn` holds the marks read to it |
| `web/tests/suites/continuum.test.ts` | component | VER-124 (c) | The page over `continuum/charged-tube`: after a probe's write and `changed` on `continuum:marks`, the marks are read and no scene |
| `tests/tier1/gui/test_gui_molecular_side.py` | 1 | VER-124 (d) | `pore`'s built model with `_pdb_text` counted by `monkeypatch`: one call for two scene reads and a file read, one more for another frame, one more after a rebuild under a new hash; the stamp equals `sha256(text)[:12]`; with a placement typed, the `source` address's stamp is the source text's, and it changes where the file is written anew, its time moved 2 s with `os.utime`, while the structure's stands |
| `tests/tier1/api/test_store.py` | 1 | VER-124 (e) | A store in `tmp_path` with two entries put by the file's helper: `evict` and `remove` that remove one each rewrite `cleaned`; each that removes none leaves its bytes; `remove` given an entry and then a path outside the store raises `StoreError` and has rewritten it; with `atomic_write_bytes` made to raise `OSError` by `monkeypatch`, `evict` returns the entry it removed |
| `tests/tier1/gui/test_gui_follow.py` | 1 | VER-124 (f) | The file's `bench`: another `Store` on the project's store evicts, and the next `catch_up` names `frame:store` and raises `Opened.cleaned`; `clean_store` is named by no later catch-up, with the setting off, and with it on and the clock moved 5 s; with the setting on and the clock moved 5 s, an entry's folder removed by `shutil.rmtree`, its parent's time moved 2 s with `os.utime`, is named, as are a two-character folder that held an entry and `artefacts/` itself, each removed whole, and an entry added is not; with it off none is |
| `tests/tier1/gui/test_gui_follow.py`, on a copy of the solved project | 1 | VER-124 (f) | Another store object evicts, and after one catch-up the study's preflight builds a stage it reused and `planned`'s forecast counts it to build; Analysis's form says *Solve removed*; each of the six suites' tools and scenes hold `frame:store` among their topics |
| `tests/tier1/gui/test_gui_follow.py` | 1 | VER-124 (k) | The look at every file refused, a served read runs to its end |
| `tests/tier1/api/test_project_stale.py`, `tests/tier1/gui/test_gui_frame_side.py` | 1 | VER-124 (l), (q) | The solved project's eight runs, one model edited: `each_staleness` gives what `staleness` gives each alone, the readers counted by `monkeypatch`; three threads read the marks at once and one works them out; an item opened leaves the kept answers' key and a changed name does not |
| `tests/tier1/core/test_documents.py`, `tests/tier1/core/test_paths.py`, `tests/tier1/api/test_case.py` | 1 | VER-124 (m) | `yaml.safe_load` of the same text, the parser counted; files added to and removed from a folder of corrections; `dumps` counted |
| `tests/tier1/sweep/test_forecast.py`, `tests/tier1/gui/test_gui_study_side.py` | 1 | VER-124 (n), (p), (q) | The forecast of three points against `keyed_walk` of each alone, reads of the store and of the mesh counted; three threads ask for one plan; a followed model edited gives a plan of another hash |
| `tests/tier1/gui/test_gui_analysis_side.py` | 1 | VER-124 (o) | A second tree equals the first with no manifest read; a manifest given 97 deviations is counted again |
| `tests/tier1/gui/test_gui_turn.py` | 1 | VER-124 (p) | Two threads and an event each hold and wait for a turn of a chosen bound; the order they work in |
| `tests/tier1/gui/test_gui_study_side.py`, `tests/tier1/gui/test_gui_behind.py`, `tests/tier1/gui/test_gui_turn.py` | 1 | VER-124 (r) | The solved project's sweep with its check, or its forecast, held on an event: the rows against `build_plan`'s, *not known yet* in each, both actions held, and the whole table once let go; a write in a thread while the check is held adds no queue entry and no file; three checks held for two seeds and an edited model, and the last table's plan against `build_plan` of the files as they stand; work of a chosen basis and stamp, dropped, superseded and failed |
| `web/tests/suites/study.test.ts` | component | VER-124 (r) | The page over `study/solved`, its table and form written as they wait: `study:plan` changed, both are drawn whole and a seed being typed stays |
| `web/tests/views/map.test.ts` | component | VER-124 (g), (h), (j) | `mountView` over the gallery's answers: a second read sends the first's keys, and a stand-in answer without points and triangles draws every triangle; `measures.kept` and `objects` after one read and after twenty; an answer whose bar's span alone changed keeps the layer, and `probe()` gives the new range; a layer inserted before a kept one leaves that one out of `kept`, and a kept layer that the view hides is invisible; `isDeleted()` of the actor, mapper, poly data, lookup table and texture of a changed layer, and of all at close; a grid of 3 by 2 with six different values has no cell polygon and `drawings()`' pixel at each centre is the bar's colour for that cell in each theme, a NaN cell the canvas's; a context lost by the test is drawn again |
| `web/tests/views/revolved.test.ts`, `web/tests/views/molecule.test.ts` | component | VER-124 (g), (j) | The revolution deletes a replaced part's objects; each view, its context lost by the test, draws again; a molecule given a scene while rested shows it on waking, and the scene after it is shown too |
| `web/tests/frame/graphics.test.ts` | component | VER-124 (i) | `openPage`, then a kind the test registers through `workspace`, whose handle counts `rest` and `wake`: nine views over two suites, eight awake, the one hidden longest rested, none shown rested; the rested one woken by `workspace.show` of its suite, and another by its tab; a map rested and woken draws its scene with its camera and makes no read; and a map that hears its topic and a theme change while rested logs no error, draws nothing, and on waking draws the newest scene in the new theme |
| `.claude/scripts/gui/frames.cjs`, `kit.cjs` | kept scripts | Criteria 6, 16; D8 | `uv run python .claude/scripts/gui/render_workbench.py --frames <out> --states <file>`: C1 5 s, C2 100 ms, K7 200 ms and P2 100 ms at the 95th percentile, P1 and P3 built once; `bytes` as item 2 says; `cold` and `big` reported |
| `.claude/scripts/gui/colab.sh --workbench` | kept script | Criterion 7 | The T4's drag within 33 ms, its zoom within 33 ms where the control's is, the redraw within 200 ms, each at the 95th percentile; the renderer string names the card |

Commands: `uv run pytest <file>` for each Tier 1 file, `uv run just web-test <file>` for each component test, and
`NANOPNP_REQUIRE_BROWSER=1 uv run pytest <file>` for a file of `tests/gui/`.

### Out of scope

- What a big project's screens still miss of D13's targets after the fixes: WP8.16, by the review items of item 12
  (RUL-8.15-4).
- A setting for how many graphics views stay alive: the author's, at a later package, if 8 proves wrong.
- Analysis's marks on a topic of their own: the next change of the results file's topics.
- An arrays answer compressed in transit: the project's re-plan after Phase 8's close.
- The card's measure: left for a chore (RUL-8.15-5), and carried by REV-258, also where the login fails.
- The audit marks and the wording of the new setting on the whole workbench: WP8.16.

### Open questions

None blocks the build. The reading of RUL-8.15-3 is put to the author in the plan's summary and approved or changed
at the merge.
