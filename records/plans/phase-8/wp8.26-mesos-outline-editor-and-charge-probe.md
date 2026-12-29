# WP8.26 — Meso's outline editor and charge probe

**Status: delivered, 21 December 2026.** Drafted on 21 December 2026 at `4a97857` and finished on 21 December 2026 at
`7ddafe6` by Opus 5.5 at xhigh, to save Fable's quota; its review's fixes ([wp8.26](../../code_reviews/wp8.26.md)) by
Opus 5.5 at high; built by Opus 5.5 at high. Lanes: serial (D13). Inherits the Phase 8 plan's entry,
[the audit's ledger](audit-ledger.md)'s lines 4.2-1, 4.2-3 to 4.2-8 and 4.2-10 to 4.2-13,
[WP8.09](wp8.09-meso.md), [WP8.21](wp8.21-the-shared-views-second-pass.md), [WP8.22](wp8.22-undo-and-redo.md) and
[WP8.23](wp8.23-the-plugin-interface-opened.md).

**Delivered.** Meso's Outline edits long outlines: a selection of vertices held by the server, made by a click,
Shift and a click, Shift+`[` and Shift+`]` or a Shift-drag box and moved by the arrows; *Smooth*
(`geometry.contour.smooth_vertices`, a Taubin pass over the selected vertices alone), *Snap to isolevel* (`isolines`,
`snap_to_lines`), *Align r* and *Align z*, each one step of the history; the vertex tools as icons on the map's strip
and a *Vertices* table beside *Residues* that copies and pastes (`geometry.profile.vertices_from_text`; RUL-8.26-2;
WB-128); *Zoom to*, vertex marks sized to the loop and the isolevel's contour drawn by the server. Charge map's probe
gives the deposit's charge density, and *Residues at the probe* its five largest residues
(`plot.data.ResidueCharges.probe`; RUL-8.26-3; WB-129). The overlay's *Reset*, a probe at negative x, the drawing's
steps with *Cancel drawing*, and four labels are fixed. VER-117 (a) to (o) is new and VER-107 (i) amended; the
ledger's twelve lines are fixed. [The measures](../../design/audit/wp8.26.json) meet K1 to K4, K11 and the cut mark,
and round 2's cards are acted on ([the record](../../design/reviews/2026-12-21-meso.md)). Open: REV-8.26-1 (the map's
column of bar and key, a choice panel for the author), REV-8.26-2 (a label's term on hover) and REV-8.26-3 (labels cut
by their box; its chore folds two pins into the design document and the GUI reviewer's checklist, RUL-p801-5).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.26 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Meso's outline editor becomes a tool for long outlines. Select a run of vertices with Shift
and a click, or box them with Shift and a drag; then smooth them without shrinking the pore, snap them onto the
density's contour, or line them up in r or in z. As you chose, these tools are icons on the map's toolbar, apart
from Save edit and Discard edit. A table of vertices beside Residues takes typed positions, copies its rows and
pastes rows from a spreadsheet. Zoom to goes to the narrowest point or a failed check, vertex marks shrink as you
zoom out, and the map draws an isolevel's contour as you type it. On Charge map a probe gives the charge density
at a point, and Residues lists the five residues adding most of it, as you chose. Four faults are fixed, among them
a cancel for the charge drawn on the mesh, and four labels are reworded.

**Cost.** About 3 sessions, 14 to 22 agent hours, and about 5 more times you act: this plan's merge, the digest's
marks and the package's merge. Nothing new is installed.

**What could go wrong.** Icons without words take learning; each is named when you point at it. Smoothing or a
snap can make an outline cross itself; the editor then says the loop will not load, and one undo restores it. Your
browser may ask once before Paste vertices reads the clipboard. The plan is long, as you ruled.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:*
merge; your three choices are in.

## Execution brief

**Scope.** The entry; the ledger's lines 4.2-1, 4.2-3 to 4.2-8 and 4.2-10 to 4.2-13 (4.2-2 is WP8.21's, fixed, and
4.2-9 WP8.15's); criterion 18's mark for this package's library numbers and criterion 8's for the probe's.
**Depends on** nothing unmerged. **Pointers:** FR-07, FR-08, FR-13; §5.2.1; PHY-16; IF-09; QR-12, QR-13, QR-16;
ADR-004's NOTE on the front end rebuilt; WB-26, WB-49, WB-52, WB-93, WB-95, WB-103, WB-105, WB-107, WB-122, WB-127;
RUL-P8.4-1, RUL-P8.4-7, RUL-P8.4-12; RUL-8.09-1, RUL-8.09-4; RUL-8.22-2. **Amended with the plan:** VER-117, new,
with Appendix A's rows; WB-128 and WB-129, new, and WB-49's pointer;
[the ruling record](../../../specification/history/wp8.26-mesos-outline-editor-and-charge-probe.md)
(RUL-8.26-1 to RUL-8.26-3). **Amended with their items:** VER-107 (i) and QR-16's NOTE on the keyboard (item 8), and the design
document's Outline and Charge map rows (item 13).

### Decisions

Thirteen rows: the entry lists eleven capabilities across two tools and the faults, and each needs its own choice;
the plan is over its word caps by their count, as ruled (D1).

| Decision | Choice | Why/source |
|---|---|---|
| D1. Scope and size | One package, as entered; the plan keeps its thirteen decisions over its word caps, no check left out to meet them. Three of the entry's items are already live: *Move* with a click on empty canvas deselecting (WB-105, WP8.21), *Focus picked* on the molecule's strip (WP8.21's D8), and Ctrl+Z and Ctrl+Shift+Z, which reach the outline's edits from the map because the map leaves chords to the page (WP8.22). A browser check of each in Meso closes the ledger's 4.2-1 and 4.2-7 | RUL-P8.4-1, RUL-P8.4-3, RUL-P8.4-7; ruled by the author (RUL-8.26-1) |
| D2. A selection of vertices | The server holds, by project and model, a selection of the held edit's vertices with one *chosen* among them. It is shown, not edited, so it is no step of the history (WB-107). A write or history step that keeps the vertex count keeps it; one that changes the count leaves the chosen vertex alone selected, or a paste the rows it placed, so no index comes to name another vertex. A click chooses one vertex alone; Shift+click on a vertex selects the run along the loop from the chosen vertex to it, the shorter way round, ties forward; Shift+drag on empty canvas draws a box and selects every vertex inside, the box sent in nm; Shift+`[` and Shift+`]` extend the run by one; Escape and a click on empty canvas clear it; the strip has *Select all*. The arrows step every selected vertex together, one write a press; Delete removes them all where three remain; *Smooth* and the snaps act on them; *Paste vertices* acts on one run, held with "Select one run to paste over." where a box crossing the loop twice selected two; Insert, the typed r and z and *Move* act on the chosen vertex alone. The marks' `vertices.selected`, new, plugin interface version 0, draws them | WCAG 2.2 2.5.7: Shift+click is the box's single-pointer path; WB-105, WB-107; decided by the plan |
| D3. Smoothing | `geometry/contour.py:smooth_vertices(loop, selected)`, new: stage 4's Taubin λ\|μ pass with its own `TAUBIN_LAMBDA`, `TAUBIN_MU` and `TAUBIN_PASSES`, moving the selected vertices alone, every other vertex held. Its umbrella weights a vertex's two neighbours by the inverse lengths of their edges, the scale-dependent umbrella, because the edited loop is simplified, not resampled as stage 4's is: a run unevenly spaced then stays where it stands rather than sliding along itself, and an evenly spaced loop wholly selected gives `taubin(loop)`. A selected vertex on its neighbour refuses. A sparse run rounds at its own spacing; *Insert vertex* refines it first. One press of *Smooth* is one write and one step. Laplacian smoothing is not offered | §5.2.1 step 4 chose Taubin because Laplacian and Chaikin smoothing shrink the area; the weights are Desbrun, Meyer, Schröder and Barr's (1999), *SIGGRAPH '99*, 317–324, doi:10.1145/311535.311576, for irregular meshes; resampling the run instead would renumber the vertices the user placed; criterion 18; decided by the plan |
| D4. Snap to the isolevel | `geometry/contour.py:isolines(mean, r_nm, z_nm, isolevel)`, new: every marching-squares line of a `[z, r]` map at the level, open or closed, placed as `extract_loops` places its points, refusing nothing; `snap_to_lines(points, lines)`, new: each point moved to its nearest point on the lines. *Snap to isolevel* moves each selected vertex onto the lines of the stored stage-3 mean at the model's isolevel; it is held with "Build the density first." where stage 3 is not stored for the model's values, and with "No contour at this isolevel." where `isolines` gives no line, as at a level above the map's largest value | §5.2.1 step 1 (the same `find_contours` call); QR-13; criterion 18; decided by the plan |
| D5. Snap to an axis | *Align r* and *Align z*: every selected vertex takes the chosen vertex's r, making a vertical run, or its z, a horizontal one; one write, one step. A vertex is put at a typed coordinate through its typed r and z | The loop stays clear of the pore's axis by `h_c` (§5.2.1's gate), so the axis here is a direction, r or z; decided by the plan |
| D6. Where the vertex tools and the table stand | The map's marks gain `tools`, plugin interface version 0: each an id, a label, an icon of the map's own set and, where it cannot act, its reason. The map's strip draws them after *Move* as icons alone, each named in its tooltip and to assistive technology, held with its reason; a press sends the write `tool` with the id. Outline's are *Insert vertex*, *Delete vertex*, *Select all*, *Smooth*, *Snap to isolevel*, *Align r*, *Align z*, *Paste vertices*, *Undo* and *Redo*. Outline's form keeps *Edit outline*, *Seed from map*, the chosen vertex's r and z, *Measure* with its answer, the name, *Discard edit* and *Save edit*. A table *Vertices* opens as a tab beside *Residues* while Outline is shown: a row a vertex, its number, r and z as plain decimals to 10⁻⁶ nm, not through `Look.text`, the unit in the header alone, so its copy reads back; r and z typed in their cells, the selection picked; a row picked chooses its vertex | Ledger 4.2-3, 4.2-5; WB-49's "nor a vertex table" ends (RUL-P8.4-1); WB-122's icons alone; ruled by the author (RUL-8.26-2) |
| D7. Copy and paste | The table's *Copy CSV* (WB-26) copies its rows. *Paste vertices* reads the clipboard's text, and Ctrl+V on the focused *Vertices* table sends it through `TableWrites.paste`, new, plugin interface version 0. `geometry/profile.py:vertices_from_text(text)`, new, reads it as `profile_from_csv` reads a line: a comma, a tab or spaces between numbers, `#` a comment, a first line with no number a header, three numbers a vertex's number, r and z, two numbers r and z. The rows replace the selected run where one is selected, else the whole loop, as one step; a line that is not two or three numbers refuses the whole paste, naming its line | `profile_from_csv` is the library's reader of delivered tables; the table's own copy reads back; WB-107; decided by the plan |
| D8. *Zoom to* | The map's scene gains `places`, plugin interface version 0: each a label and a window in nm, which the map's strip lists under *Zoom to*; choosing one fits the camera to it, with no write. Outline's places are *Constriction*, the shown loop's vertex of least r, the window from r = 0 to 2 nm past it and 2 nm either side in z, and each failed check's place from `failed_places`, 1 nm about it; Density's and Charge map's are their failed checks' | Ledger 4.2-3; QR-13 (the server places each window); decided by the plan |
| D9. The charge probe | `plot/data.py:ResidueCharges.probe(r_nm, z_nm, n=5)`, new, gives the deposit's volume charge density at the point in e nm⁻³, summed over every charged atom within `REACH_WIDTHS` as `at` sums, with the n residues adding most by size, each its signed density and its share, and the rest as *Others*; the rows and *Others* sum to the density. A share is a residue's magnitude over the sum of every residue's magnitude, so it lies between 0 and 1 where charges of both signs nearly cancel. Charge map holds its probe apart from Density's point, drawn as a probe mark whose text is that density and whose `value` is None, as Density's point's, since the map draws another quantity, C m⁻² or C m⁻³; placed linked or not; linked, its first residue is picked, as VER-107 (f) asks. While it stands, *Residues*, titled *Residues at the probe*, lists those rows; *Clear probe* returns every charged residue | Ledger 4.2-6; QR-13; criteria 8 and 18; RUL-8.09-1; ruled by the author (RUL-8.26-3) |
| D10. The isolevel's preview | Outline's map draws on stage 3's picture `isolines` of the stored mean at the model's isolevel, a line in a colour of its own named *Isolevel 0.25* in the map's key, before the outline is built and after. Each value written, an undoable write as today, draws it again; nothing is held as a draft | Ledger 4.2-8; RUL-P8.4-12 (the server's line); decided by the plan |
| D11. Vertex marks | A vertex's square has a half-side of 0.35 times the median on-screen length of the loop's edges, from 2 to 5 px, and its hit radius that half-side plus 3 px; the selected vertices are drawn after the rest and the chosen one last | Ledger 4.2-4; decided by the plan |
| D12. The faults and the words | Overlay's level is `changed` once it differs from its opening level, so *Reset* shows. A probe on Density's section at negative x stays where placed, its residues read at \|x\|. The deployed charge's drawing posts its steps (reading the run, placing the charge on the mesh, averaging each element, writing), which its note names, with *Cancel drawing*, which ends the process and leaves the layer on the lattice; it stays off the queue. A drawing that ends without its answer is said stopped and not started again. "stages 2 to 4" becomes "Density and Outline", "Outline, stage 4" "Outline", "Picture" "Map" and "Legs" "Conservation checks" | Ledger 4.2-10 to 4.2-13; §5.3.2 (a drawing is a view, not an artefact); RUL-8.09-4; WB-52, WB-127; decided by the plan |
| D13. Lanes | Serial: the items run in order on the main session | Asked at the plan's start; ruled by the author (RUL-p722-1) |

### Grounding

Facts at `7ddafe6`.

**D1.**

- `web/plugins/views/map/gestures.ts:keyAction` returns null for any chord with Ctrl, Meta or Alt, so the page
  handles it; `web/src/frame/commands.ts` binds `app:undo` to `Accel Z` and `app:redo` to `Accel Shift Z`, both
  `outsideText`, through a capture-phase listener (`web/src/platform/commands.ts:listen`). VER-107 (k) presses
  Ctrl+Z with the focus blurred, not on the map.
- `suites/meso.py:MesoSide.__init__` registers the holder `outline` (`held_edits`, `_hold_outline`), so each served
  write of the edit is one history step; `_MesoForm.editing`'s *Undo* and *Redo* call `MesoSide._step`, which runs
  the project's history.
- `web/plugins/views/molecule/view.ts` draws *Focus picked* (`focusPicked`, `managers.camera.focusLoci`), enabled
  while a residue is picked. `web/plugins/views/map/view.ts` draws *Move* (key M) for a chosen vertex, cut or grip.

**D2, D11.**

- `suites/meso.py:_Held.chosen` is one index; `MesoSide.vertex`, `choose`, `insert` and `remove` are the map's
  writes, `_edited` sets `chosen`, and `_hold_outline` keeps it inside the loop after a history step.
- `gui/workbench/scenes.py:Vertices` holds `points`, `closed`, `layer` and `chosen`; `scenes.marks` builds it;
  `web/src/scenes.d.ts` declares `vertices` alike. `Writes` holds `choose`, `insert` and `remove`.
- `gestures.ts:Gestured.drag` and `click` take no modifier key; a press on the plane pans whatever is held.
  `[` and `]` are read by `event.key`, which Shift turns into `{` and `}` on a US layout.
- `furniture.ts:VERTEX_PX` is 5 (a 10 px square), `view.ts:HIT_VERTEX_PX` 8, both fixed; the chosen square is
  drawn last.
- `gui/geometry.py:ProfileEditor` has `move`, `insert`, `delete`, `undo`, `redo`, `state` and `restore`, each edit
  one push of its own undo; none moves several vertices in one step.

**D3, D4, D10.**

- `geometry/contour.py:taubin(loop, *, lam, mu, passes)` applies the closed umbrella operator to every vertex;
  `TAUBIN_LAMBDA` 0.5, `TAUBIN_MU` −0.53, `TAUBIN_PASSES` 10, cited to Taubin 1995 and the knowledge note;
  `condition` resamples the loop to even spacing before it, and simplifies after.
- `geometry/contour.py:extract_loops` calls `find_contours(values, isolevel, fully_connected="high",
  positive_orientation="high")` and refuses any open line with `ContourGateError`. `plot/data.py:reduced_map`
  reads stage 3's `ReducedMap` (`r_nm`, `z_nm`, `mean`) from its artefact; `gui/assess.py:measure_loop` reads it
  the same way. `tests/tier1/geometry/test_contour.py:test_ver51_pyramid_contour_is_exact` holds the exact case.
- Shapely 2.2.0 and scikit-image 0.26.0 are locked; `shapely.shortest_line` is vectorised from 2.0 (Context7).
- `gui/web/plane.py:_outline_layers` draws stage 3's picture, the built outline as "Outline, stage 4" and the
  probe radius; a typed isolevel is written to the model's file by `MesoSide._write` (`_paths()`), and the map
  reads again on `TOPIC`.

**D5, D6, D7.**

- §5.2.1's loop-topology criterion keeps the loop clear of the axis by `h_c`, so no vertex may go to r = 0.
- `_MesoForm.editing` puts Insert, Delete, Undo, Redo, Measure, *Discard edit* and *Save edit* in one row of
  actions, with the name and the chosen vertex's r and z.
- `view.ts:refreshStrip` builds the strip from `marks.writes` (*Probe*, *Cut*, *Move*, *Clear marks*), then zoom,
  *Fit*, *Link* and *Save PNG*, and `command()` appends the scene's `commands` (WB-122) as icons alone; the strip is
  rebuilt only when `stripKey` changes. Icons are drawn from `web/plugins/views/icons.ts`.
- `web/plugins/meso/index.ts` registers each tool with the same three views (`VIEWS`); `views(item)` is passed per
  tool, so Outline alone can open a fourth. `scenes.table` gives keyed rows, `picked`, `edits` (typed cells sent to
  `writes.edit`) and a filter; `views/table/view.ts`'s strip copies the rows shown with their header through
  `chrome.ts:csv`, CRLF-ended.
- `geometry/profile.py:profile_from_csv` reads comma-separated `r,z` lines, `#` comments, and refuses a line that
  is not two numbers, naming its line. WB-49 says "Outline adds neither an r-versus-z plot nor a vertex table".

**D8.**

- `scenes.MapHead` holds `window_nm` and no other window; `view.ts:fit` fits it and `bringIn` fits a grip's
  segment. `gui/web/meso.py:failed_places` gives each failed check's place for the tool shown.

**D9.**

- `plot/data.py:ResidueCharges.at(r_nm, z_nm, n=5)` sums `q_i` times `charge/kernel.py:volume_density` over the
  charged atoms within `REACH_WIDTHS` (4) widths in r and in z, by residue, and returns the n largest by size in
  e nm⁻³; `volume_density` reads `abs(r_nm)`. `tests/tier1/structure/test_meso.py`'s `_table`, `_resolved` and
  `_charges` build a `ResidueCharges` by hand.
- `MesoSide.probe` on Charge map picks `charges.at(r, z)[0]` when linked and holds no point; `MesoSide.marks` sends
  Charge map no probe, and the write `probe` only when linked. `gui/web/meso.py:_charge_rows` lists
  `charges.residues()` under a filter (`CHARGE_COLUMNS`).
- The lattice layer draws block means of the stored areal density in C m⁻² (`gui/charge.py:charge_image`), the
  deployed layer each element's mean in C m⁻³ (`post/deployed.py:ElementMeans`). `scenes.ProbeMark.value` is
  "the server's value there in the display unit; None outside the field"; Density's point sends None.
- `MesoSide.residues` formats each number cell by `context.look.text`, unit appended, at the user's figures.

**D12.**

- `_MesoForm.overlay` gives each level `resets=True` and no `changed`; `web/src/frame/Form.tsx` draws *Reset*
  only where the field is `changed`. `meso.Overlay.levels` holds each volume's opening level.
- `MesoSide.probe` and `_look` (`point.r`) hold `abs(r)`; `gui/web/meso.py:near` reads `abs(r)` itself.
- `gui/render.py:RenderProcess` runs `render_charge_elements` in a spawned process that posts one event, and has
  `terminate`; `drain` sets `answered` on any event, and `MesoSide._poll_render` reports `RenderFailed` alone; `gui/web/meso.py:start_render` keeps one process per record and quantity in `_RENDERS` and starts
  none while one is unanswered. `_MesoForm.drawing` says "Drawing the deployed charge…" with no step and no
  action. `tests/tier1/gui/test_meso_charge.py`'s `charged` fixture walks a `MesoModel` to its charge.
- "stages 2 to 4" stands in `_MesoForm.built_over` and `plane.py:_outline_layers`'s note; "Picture" is
  `_MesoForm.picture`'s label; "Legs" `_MesoForm.conservation`'s table. "Stage 4's checks" no longer appears.
- `tests/tier1/gui/test_gui_history.py` gives `Bench`, `pore_bench` (a copy of the fixture project `pore`) and
  `_meso(bench)`, a `MesoSide` on it.

### Implementation details

**Item 1.** `smooth_vertices(loop: np.ndarray, selected: Sequence[int]) -> np.ndarray` runs `taubin`'s loop with
the update masked, `points[mask] += factor * umbrella[mask]`, its umbrella `(w₋ p₋ + w₊ p₊)/(w₋ + w₊) − p`, each
`w` one over its edge's length, read again each half-pass; a zero length at a selected vertex raises
`InvalidValueError` naming it. `isolines(mean, r_nm, z_nm, isolevel) ->
list[np.ndarray]` is `extract_loops`' placement with no refusal, a closed line not repeating its first point.
`snap_to_lines(points, lines) -> np.ndarray` takes `shapely.shortest_line(shapely.points(points),
shapely.MultiLineString(lines))` and returns each line's second end; no lines raise `InvalidValueError`. `vertices_from_text(text: str) ->
list[tuple[float, float]]` raises `InvalidValueError` naming the line number. Add each to its module's `__all__`.

> **Outcome — a closed line ends on its first point; numbered rows in their order
> ([the review](../../code_reviews/wp8.26-2.md)).** `isolines` keeps `find_contours`' repeated point, so the closing edge is drawn and snapped to. `vertices_from_text`
> places rows that all carry a vertex's number in its order, since *Copy CSV* copies a sorted table as shown.

**Item 2.** `ChargeProbe` is a frozen dataclass: `r_nm`, `z_nm`, `density_e_nm3`, `rows: tuple[tuple[str, float,
float | None], ...]` (residue key, signed e nm⁻³, share), `others_e_nm3` and `others_share`; a share is a
residue's `abs(density)` over the sum of every residue's, None where that sum is zero. `at` becomes `probe(...)`'s
first n keys and densities.

**Item 4.** `ProfileEditor.replace(vertices)` pushes one undo and sets the loop. `_Held.selected: tuple[int, ...]`
beside `chosen`. Writes: `select` (`{index, span}`, `{extend: 1 | -1}` for Shift+`]` and Shift+`[`,
`{box_nm: [r0, r1, z0, z1]}`, `{all}` or `{}` to clear), `shift` (`{dr_nm, dz_nm}`), `tool` (`{id}`), `paste`
(`{text}`); each takes `root` and `model` as the others do. `scenes.MarkTool`: `id`, `label`, `icon`
(`vertex-insert`, `vertex-delete`, `select-all`, `smooth`, `snap-contour`, `align-r`, `align-z`, `paste`, `undo`,
`redo`), `held: str | None`, and `clipboard: bool`, set on *Paste vertices*, whose press reads the clipboard and sends
`paste`. `Marks.tools`, `Writes.select`, `shift`, `tool`, `paste`; `Vertices.selected`. *Undo* and *Redo* call `_step`. `_edited` and `_hold_outline` set the selection to
`(chosen,)` where the count changed, `paste` to the rows it placed. A tool's `held` is computed with the marks, so
*Snap to isolevel* reads `isolines` there. Mirror each in `web/src/scenes.d.ts`. Each icon is a glyph
of the pinned `lucide-static`, added to `icons.ts`; the digest judges them.

**Item 5.** `_Held.charge_point`; `MesoSide.marks` gives Charge map's probe `{r_nm, z_nm, value, text}`, its value
None and its text "ρ = <density> e nm⁻³" through `context.look.text`; `ProbeMark`'s docstring adds "or where the
probe reads another quantity than the map's, which its text names". `residues` with a charge
probe: columns *Residue*, *Density* (e nm⁻³), *Share* (%), rows keyed for the five, *Others* keyless. *Clear probe*
is a form action of *Residue*. `MapHead.places: list[Place]`, `Place`: `id`, `label`, `window_nm`. The isolevel
layer is a keyed `LinesLayer`, id and role `isolevel`, its colour a new map token.

**Item 6.** `RenderStep(index, count, words)` joins `RenderEvent`; `_worker` posts four before the result.
`drain` sets `answered` only on `RenderedElements` or `RenderFailed`, and `_poll_render`, finding the child ended
unanswered, sets `drawing` to "The drawing stopped before it finished."; the record stays, so `start_render`
starts no other. `_Held.drawing_step`; `cancel-drawing` calls `terminate`, drops `_RENDERS`' entry and sets the
layer to `lattice`.

> **Outcome — a stopped drawing is cancelled too ([the review](../../code_reviews/wp8.26-2.md)).** *Cancel drawing*
> stands beside "The drawing stopped before it finished.", so the record is dropped and the layer chosen again draws
> anew; nothing restarts it unasked.

> **Outcome — each step said as it begins (item 10).** `_poll_render` named no topic while the child lived, so the
> browser's form kept "Drawing the deployed charge…" through every step; it now names `LOOK` on a step drained.
> VER-117 (o)'s browser test holds the drawing at its fourth step with a pipe in place of its partial file, since the
> whole drawing of `pore` takes 0.66 s. The isolevel's colour is the token `--canvas-plot-isolevel`, `#c2185b` light
> and `#ff7ab6` dark, 5.9:1 and 6.8:1 on `--canvas-plot`.

**Item 8.** `Gestured.drag` and `click` take `shift: boolean`. Shift+press on the plane in the select mode draws a
dashed rectangle and sends `select` with its box on release. Read `[` and `]` by `event.code`
(`BracketLeft`, `BracketRight`) so Shift extends. *Outcome ([the review](../../code_reviews/wp8.26-2.md)):* read by
`event.key`, `[` or `{` and `]` or `}`, since German's `BracketRight` types `+`, which zooms. Strip tools are rebuilt when `marks.tools` changes (join it
into `stripKey`). *Paste vertices* calls `navigator.clipboard.readText()`; where refused, the readout says
"Press Ctrl+V on the Vertices table."

**Item 9.** `VIEWS` for `meso:outline` adds `{kind: "views:table", read: "vertices", title: "Vertices", beside:
"tab"}`, opening as a tab of the *Residues* area.

> **Outcome — `beside: "tab"`, new.** `beside: "down"` splits a new area under the first view, or opens a tab of
> the active area, *Structure*'s, so `ViewRef.beside` gains `tab`: a tab of the area of the view named before it,
> which stays in front (`frame/commands.ts:openViews`). The table view listens for `paste` on its element when
`writes.paste` is given and sends `event.clipboardData.getData("text/plain")`. `MesoSide.vertices` writes each
r and z as `f"{value:.6f}"`, columns *Vertex*, *r (nm)*, *z (nm)*.

### Work items

- [x] 1. The outline's library numbers (D3, D4, D7): `geometry/contour.py`, `geometry/profile.py`; done when
  `tests/tier1/geometry/test_contour.py` passes. **Executor:** main
- [x] 2. The probe's library numbers (D9): `plot/data.py`; done when `tests/tier1/structure/test_meso.py` passes.
  **Executor:** main
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. The selection and the vertex tools on the server (D2 to D7): `gui/geometry.py`, `suites/meso.py`,
  `gui/workbench/scenes.py`, `web/src/scenes.d.ts`; done when `tests/tier1/gui/test_gui_meso_side.py`, new, and
  `tests/tier1/gui/test_gui_scenes.py` pass. **Executor:** main
- [x] 5. The charge probe, the preview and the places on the server (D8 to D10): `suites/meso.py`,
  `gui/web/meso.py`, `gui/web/plane.py`, `scenes.py`; done when `tests/tier1/gui/test_gui_meso_side.py` and
  `tests/tier1/gui/test_meso_charge.py` pass. **Executor:** main
- [x] 6. The faults and the words (D12): `gui/render.py`, `gui/web/meso.py`, `suites/meso.py`, `plane.py`; done
  when `tests/tier1/gui/test_gui_meso_side.py` and `tests/tier1/gui/test_meso_charge.py` pass. **Executor:** main
- [x] 7. Compaction checkpoint. **Executor:** main
- [x] 8. The map: selection, keys, marks, the strip's tools and *Zoom to* (D2, D6, D8, D11):
  `views/map/{gestures,furniture,view}.ts`, `views/icons.ts`; Outline's form (`suites/meso.py:_MesoForm.editing`)
  loses its vertex tools; VER-107 (i) amended for the strip's *Undo* and *Redo*, and QR-16's NOTE to say Insert
  and Delete are also controls of the map's strip (WP8.26), no longer of the form; done when `tests/tier1/gui/test_gui_meso_side.py` and, `ci`,
  `tests/gui/views/test_gui_views_map.py` and `tests/gui/suites/test_gui_meso.py` pass. **Executor:** main
- [x] 9. *Vertices* and the table's paste (D6, D7): `web/plugins/meso/index.ts`, `MesoSide.vertices`,
  `views/table/view.ts`; done when, `ci`, `tests/gui/suites/test_gui_meso.py` passes. **Executor:** main
- [x] 10. Charge map's probe, the preview, the faults and the live items in the browser (D1, D9, D10, D12); done
  when, `ci`, `tests/gui/suites/test_gui_meso.py` passes. **Executor:** main
- [x] 11. Compaction checkpoint. **Executor:** main
- [x] 12. The measures: states `outline-selected`, `outline-vertices` and `charge-probed` in `meso.states.json`; a
  `RUN`, a miss fixed or put to the author (RUL-P7.1-8); done when `docs/design/audit/wp8.26.json` holds K1 to K4
  and K11 and the land's push gate passes. **Executor:** main
  > **Outcome — K1 to K4 and K11 met ([the measures](../../design/audit/wp8.26.json), [the
  > walk](../../design/audit/wp8.26-criteria.md)), run by the helper, each run within 6 minutes.** K3's two new
  > actions missed until the states file was mended; the walk's two faults, a tooltip that Escape kept with the focus
  > elsewhere (1.4.13) and a *Vertices* box cut under the text spacing (1.4.12), are fixed, and VER-117 (k)'s Shift and
  > a click, which flaked under four workers, aims each press after the one before settles.
- [x] 13. Records: the ledger's lines; the design document's Outline and Charge map rows; `changelog.d/wp8.26.md`;
  `docs/guide/geometry.md`, `docs/guide/charge.md` and `docs/guide/plugins.md` (`vertices.selected`,
  `marks.tools`, `places`, `TableWrites.paste`); `current.md`; done when the code and review say so.
  **Executor:** main
  > **Outcome — the ledger's twelve lines fixed, the design document's Outline and Charge map rows, the changelog's
  > fragment and four guides written; `current.md` waits for the finish (`finish.md`), as WP8.23's did.** The guides
  > are `geometry.md`, `charge.md`, `plugins.md` and `workbench.md`, whose Meso section named Outline's *Undo* and
  > *Redo* as form buttons.
- [x] 14. The digest (`/np-gui publish`); done when its marks are collected. **Executor:** main
  > **Outcome — round 2's ten cards marked: nine `keep`, `label-cut` `mend it another way`; one note and five pins
  > acted on ([the record](../../design/reviews/2026-12-21-meso.md)).** Outline's *Simplification* reads *Tolerance*;
  > a narrow form's rows of several fields start their boxes at one edge, a layer's among them; REV-8.26-1 (the map's
  > column of bar and key), REV-8.26-2 (a label's term on hover) and REV-8.26-3 (labels cut by their box, and the
  > `cut` mark for labels) are filed. The `cut` mark lists none in 40 runs.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/geometry/test_contour.py` | 1 | VER-117 (a) to (d); criterion 18 | (a) `_ngon` loops: all selected against `taubin`; a run selected, each other vertex; straight runs between held ends, evenly spaced and spaced 0.1, 0.1 and 1.0 nm, each vertex where it stood; one vertex off its held neighbours' midpoint by d, against d·(0.5 × 1.53)¹⁰; a vertex on its neighbour refused. (b), (c) a map linear in r, its line r = c/a over the grid's z, open at both z edges; no lines refused. (d) the CSV `chrome.ts:csv` writes of a loop to six decimals, tab and space lines, a one-number line | (a) 10⁻¹² nm, the others bit for bit; (b), (c) 10⁻¹² nm, z unchanged; (d) 5 × 10⁻⁷ nm, the refusal's line |
| `tests/tier1/structure/test_meso.py` | 1 | VER-117 (e); criteria 8, 18 | `_charges` over `_table`: the rows and *Others* against the density; at a point where a positive and a negative residue nearly cancel, each share within 0 to 1 and the shares summing to 1; the density against a direct sum of `q_i volume_density` over every atom, the bound `Σ_far \|q_i\| π^-1.5 w_i^-3 e^-16`; the first n against `at`; a point at −r against r | 10⁻¹² relative; the bound; exact |
| `tests/tier1/gui/test_gui_meso_side.py` | 1 | VER-117 (f) to (j) | `pore_bench` and `_meso` from `test_gui_history.py`, an edit held: (f) box, span, all and none; `shift`, *Smooth*, *Snap to isolevel*, *Align r*, *Align z*, *Delete* each one step, `History.undo` restoring the loop; after *Insert*, *Delete* and an undo of either, the selection the chosen vertex alone; *Snap to isolevel* held with its reason at an isolevel above the map's largest value. (g) paste over a run and over the loop, the pasted rows selected; a box over two runs holds *Paste vertices*; a bad line leaves the loop; *Vertices*' header and cells joined as `chrome.ts:csv` joins them read back by `vertices_from_text` within 5 × 10⁻⁷ nm. (h) Charge map's probe marks, `value` None and the text, and *Residues* against `charges().probe`; *Clear probe*; Density's probe at −x. (i) the isolevel layer against `isolines` after a written isolevel; *Constriction*'s window. (j) the overlay's `changed`; four `RenderStep`s, then *Cancel drawing*; a child killed after a step said stopped, none started again; the four labels | Exact, the vertices bit for bit; (g)'s read-back 5 × 10⁻⁷ nm; (h) 10⁻¹² |
| `tests/tier1/gui/test_meso_charge.py` | 1 | VER-117 (h), (j) | Its `charged` fixture: the probe on the walked charge; the drawing cancelled leaves no process running; a child killed after its first step leaves `answered` false | 10⁻¹²; exact |
| `tests/gui/suites/test_gui_meso.py` | `gui` | VER-117 (k) to (o); VER-107 (i) | `pore`, by keys alone where it can: (k) Shift+click and Shift+drag select, each strip tool acts, Ctrl+Z and Ctrl+Shift+Z on the focused map undo and redo; (l) *Vertices*' rows, a typed r, *Copy CSV* then Ctrl+V; (m) *Zoom to* › *Constriction* fits its window, D11's half-side; (n) a probe placed by keys, its text and *Residues at the probe*, *Focus picked* moving the camera; (o) *Reset* on a level, *Cancel drawing*, the isolevel line after a typed value | Exact; the loop within 5 × 10⁻⁷ nm |
| `tests/gui/views/test_gui_views_map.py` | `gui` | VER-117 (k) | A map with `tools` and `selected` in its marks: each tool named, held with its reason, pressed by Enter | Exact |

Each test name states its silent failure, and each assertion stands alone (D2's *every* by (f)'s one assertion per
tool). The kept script `render_workbench.py --kit` measures K1 to K4 and K11 on item 12's states.

> **Outcome — the probe tested on `pore` alone ([the review](../../code_reviews/wp8.26-2.md)).** VER-117 (h)'s probe
> is tested by `test_gui_meso_side.py` on `pore`'s walked charge, so `test_meso_charge.py` holds (j)'s drawing alone.

> **Outcome — the review ([wp8.26-2](../../code_reviews/wp8.26-2.md)).** Nine findings, all fixed, none left for the
> author beyond REV-8.26-1 to REV-8.26-3. Measured (claude-happy-hamilton-wtkgig): 1 session, 14 sub-agents, 4.6 agent
> hours, 6 touches; claude-opus-5-5 0.78 M out, 185 M cached.

### Out of scope

- A pick or a probe sending the grid again (ledger 4.2-9): WP8.15.
- REV-8.05-2's constraint solver: Phase 10.

### Open questions

None.
