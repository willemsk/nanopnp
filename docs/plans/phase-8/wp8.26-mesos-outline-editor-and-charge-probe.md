# WP8.26 — Meso's outline editor and charge probe

**Status: draft, not yet a plan: three decisions wait for the author (D1, D6, D9).** Drafted on 21 December 2026 at
`4a97857` by Opus 5.5 at xhigh, to save Fable's quota. Lanes: serial, by the author (D13). Inherits the Phase 8
plan's entry, [the audit's ledger](audit-ledger.md)'s lines 4.2-1, 4.2-3 to 4.2-8 and 4.2-10 to 4.2-13,
[WP8.09](wp8.09-meso.md), [WP8.21](wp8.21-the-shared-views-second-pass.md), [WP8.22](wp8.22-undo-and-redo.md) and
[WP8.23](wp8.23-the-plugin-interface-opened.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.26 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## Execution brief

**Scope.** The entry; the ledger's lines 4.2-1, 4.2-3 to 4.2-8 and 4.2-10 to 4.2-13 (4.2-2 is WP8.21's, fixed, and
4.2-9 WP8.15's); criterion 18's mark for this package's library numbers and criterion 8's for the probe's.
REV-8.05-2's constraint solver stays Phase 10's. **Depends on** nothing unmerged. **Pointers:** FR-07, FR-08, FR-13,
FR-32; §5.2.1; PHY-16; QR-12, QR-13, QR-16; ADR-004's NOTE on the front end rebuilt; WB-26, WB-49, WB-52, WB-93,
WB-95, WB-103, WB-105, WB-107, WB-112, WB-127; RUL-P8.4-1, RUL-P8.4-7, RUL-P8.4-12; RUL-8.09-1, RUL-8.09-4;
RUL-8.22-2. **Amended with the plan:** WB-49's "nor a vertex table" and the design document's Outline and Charge
map rows (to be written once D1, D6 and D9 are ruled).

### Decisions

Thirteen rows: the entry lists eleven capabilities across two tools and the faults, and each needs its own choice
(D1). A row marked **the author's** is drafted as its recommendation and is ruled in this plan's round; every other
row is decided.

| Decision | Choice | Why/source |
|---|---|---|
| D1. Scope and size | **The author's**, the size. Drafted: one package, as entered; the plan keeps its thirteen decisions and runs past its word caps by their count, no check left out to meet them. Offered too: two packages, the outline editor here and the charge probe with the faults in a package of its own. Settled either way: three of the entry's items are already live, *Move* with a click on empty canvas deselecting (WB-105, WP8.21), *Focus picked* on the molecule's strip, which frames the picked residue (WP8.21's D8), and Ctrl+Z and Ctrl+Shift+Z, which reach the outline's edits from the map because the map leaves chords to the page (WP8.22). This package builds nothing more for them: a browser check of each in Meso closes the ledger's 4.2-1 and 4.2-7. The form keeps *Undo* and *Redo*, which run the project's history | RUL-P8.4-1, RUL-P8.4-3, RUL-P8.4-7; `np-plan/wp.md`'s caps; Grounding; ruled by the author (pending) for the size |
| D2. A selection of vertices | The server holds, by project and model, a selection of the held edit's vertices with one *chosen* among them; it is shown, not edited, so it is no step of the history (WB-107), and a step that changes the loop keeps the indices still inside it. A click chooses one vertex alone; Shift+click on a vertex selects the run along the loop from the chosen vertex to it, the shorter way round; Shift+drag on empty canvas draws a box and selects every vertex inside, the box sent in nm; Shift+`[` and Shift+`]` extend the run by one; Escape and a click on empty canvas clear it; the form has *Select all*. The arrows step every selected vertex together, Delete removes them all where three remain, and *Smooth* and the snaps act on them; Insert, the typed r and z and *Move* act on the chosen vertex alone. The marks' `vertices.selected`, new, plugin interface version 0, draws them | WCAG 2.2 2.5.7: the box's drag has Shift+click as its single-pointer path; WB-105, WB-107; decided by the plan |
| D3. Smoothing | `geometry/contour.py:smooth_vertices(loop, selected)`, new: stage 4's Taubin λ\|μ pass with its own `TAUBIN_LAMBDA`, `TAUBIN_MU` and `TAUBIN_PASSES`, moving the selected vertices alone, every other vertex held. Selecting the whole loop gives `taubin(loop)`. One press of *Smooth* is one write and one step. Laplacian smoothing is not offered | §5.2.1 step 4 chose Taubin because Laplacian and Chaikin smoothing shrink the area; criterion 18; decided by the plan |
| D4. Snap to the isolevel | `geometry/contour.py:isolines(mean, r_nm, z_nm, isolevel)`, new: every marching-squares line of a `[z, r]` map at the level, open or closed, placed as `extract_loops` places its points, refusing nothing; and `snap_to_lines(points, lines)`, new: each point moved to its nearest point on the lines. *Snap to isolevel* moves each selected vertex onto the lines of the stored stage-3 mean at the model's isolevel. It is held with "Build the density first." where stage 3 is not stored for the model's values | §5.2.1 step 1 (the same `find_contours` call); QR-13; criterion 18; decided by the plan |
| D5. Snap to an axis | *Align r* and *Align z*: every selected vertex takes the chosen vertex's r, making a vertical run, or its z, a horizontal one; one write, one step. A vertex is put at a typed coordinate through its typed r and z (D6) | The loop stays clear of the pore's axis by `h_c` (§5.2.1's gate), so the axis here is a direction, r or z; decided by the plan |
| D6. Where the vertex tools and the table stand | **The author's.** Drafted: *Edit outline* splits. A section *Vertices* holds Insert, Delete, *Smooth*, *Snap to isolevel*, D5's snaps, *Select all*, *Undo* and *Redo*; *Measure* and its answer follow; *Save edit*, *Discard edit* and the name stand in the properties pane's footer, where *Build* stands. A table *Vertices* opens as a tab beside *Residues* while Outline is shown: a row a vertex, its number, r and z in nm, r and z typed in their cells, the rows picked the selection. Offered too: the vertex tools as icons on the map's strip; or the table in the form under the tools | Ledger 4.2-3, 4.2-5; WB-49's "nor a vertex table" ends (RUL-P8.4-1); WB-103; ruled by the author (pending) |
| D7. Copy and paste | The table's *Copy CSV* (WB-26) copies `r,z` rows in nm. Ctrl+V on the focused table, or *Paste vertices* in *Vertices*, sends the clipboard's text; `geometry/profile.py:vertices_from_text(text)`, new, reads one `r,z` pair a line by `profile_from_csv`'s rule, a tab or spaces also separating, `#` starting a comment. The rows replace the selected run where one is selected, else the whole loop, as one step; a line that is not two numbers refuses the whole paste, naming its line | `profile_from_csv` is the library's reader of delivered tables; WB-107; decided by the plan |
| D8. *Zoom to* | The map's scene gains `places`, plugin interface version 0: each a label and a window in nm, which the map's strip lists under *Zoom to*; choosing one fits the camera to it, with no write. Outline's places are *Constriction*, the loop's vertex of least r with 2 nm about it out to the axis, and each failed check's place from `failed_places`, 1 nm about it; Density's and Charge map's places are their failed checks' | Ledger 4.2-3; QR-13 (the server places each window); decided by the plan |
| D9. The charge probe | **The author's**, where the ranked residues show. Drafted: while a probe stands on Charge map, *Residues* lists the five residues adding most charge density at the point, each with its density and its share, the rest as one row *Others*; *Clear probe* returns every charged residue. Offered too: every charged residue kept with a column *At the probe*, sorted by it; or a section *Probe* in the form. Decided either way: `plot/data.py:ResidueCharges.probe(r_nm, z_nm, n=5)`, new, gives the deposit's volume charge density at the point in e nm⁻³ from every charged atom within `REACH_WIDTHS`, the n largest residues' shares and the rest, which sum to it. The probe is held apart from Density's point, drawn as a probe mark whose text is that density, and placed whether linked or not; linked, its first residue is picked, as VER-107 (f) asks | Ledger 4.2-6; QR-13; criteria 8 and 18; RUL-8.09-1; ruled by the author (pending) for the readout, decided by the plan for the number |
| D10. The isolevel's preview | Outline's map draws, on stage 3's picture, `isolines` of the stored mean at the model's isolevel as a dashed line *Isolevel 0.25*, before the outline is built and after. Each value of the isolevel written, an undoable write as today, draws it again; nothing is held as a draft | Ledger 4.2-8; RUL-P8.4-12 (the server's line); decided by the plan |
| D11. Vertex marks | A vertex's square has a half-side of 0.35 times the median on-screen length of the loop's edges, from 2 to 5 px, and its hit radius that half-side plus 3 px; the chosen and selected vertices are drawn last, ringed | Ledger 4.2-4; decided by the plan |
| D12. The faults and the words | Overlay's level shows *Reset* once it differs from its opening level. A probe on Density's section at negative x stays where placed, its residues read at \|x\|. The deployed charge's drawing posts its steps (reading the run, placing the charge on the mesh, averaging each element, writing), which the drawing's note names, with *Cancel drawing*, which ends the process and leaves the layer on the lattice; it stays off the queue. "stages 2 to 4" becomes "Density and Outline", "Outline, stage 4" "Outline", "Picture" "Map" and "Legs" "Conservation checks" | Ledger 4.2-10 to 4.2-13; §5.3.2 (a drawing is a view, not an artefact); RUL-8.09-4; WB-52, WB-127; decided by the plan |
| D13. Lanes | Serial | Ruled by the author at the plan's start |

### Grounding

Facts at `4a97857`.

**D1.**

- `web/plugins/views/map/gestures.ts:keyAction` returns null for any chord with Ctrl, Meta or Alt, so the page
  handles it; `web/src/frame/commands.ts` binds `app:undo` to `Accel Z` and `app:redo` to `Accel Shift Z`, both
  `outsideText`, through a capture-phase listener (`web/src/platform/commands.ts:listen`). VER-107 (k) presses
  Ctrl+Z with the focus blurred, not on the map.
- `suites/meso.py:MesoSide.__init__` registers the holder `outline` (`held_edits`, `_hold_outline`), so each served
  write of the edit is one history step; `_MesoForm.editing`'s *Undo* and *Redo* call `_step`, which runs the
  project's history.
- `web/plugins/views/molecule/view.ts` draws *Focus picked* (`focusPicked`, `managers.camera.focusLoci`), enabled
  while a residue is picked. `web/plugins/views/map/view.ts` draws *Move* (key M) for a chosen vertex, cut or grip.

**D2, D11.**

- `suites/meso.py:_Held.chosen` is one index; `MesoSide.vertex`, `choose`, `insert` and `remove` are the map's
  writes, `_edited` sets `chosen` and `_hold_outline` keeps it inside the loop after a history step.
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
  `TAUBIN_LAMBDA` 0.5, `TAUBIN_MU` −0.53, `TAUBIN_PASSES` 10, cited to Taubin 1995 and the knowledge note.
- `geometry/contour.py:extract_loops` calls `find_contours(values, isolevel, fully_connected="high",
  positive_orientation="high")` and refuses any open line with `ContourGateError`. `plot/data.py:reduced_map`
  reads stage 3's `ReducedMap` (`r_nm`, `z_nm`, `mean`) from its artefact; `gui/assess.py:measure_loop` reads it
  the same way.
- Shapely 2.2.0 and scikit-image 0.26.0 are locked; `shapely.shortest_line` is vectorised from 2.0 (Context7).
- `gui/web/plane.py:_outline_layers` draws stage 3's picture, the built outline as "Outline, stage 4" and the
  probe radius; a typed isolevel is written to the model's file by `MesoSide._write` (`_paths()`), and the map
  reads again on `TOPIC`.

**D5, D6, D7.**

- §5.2.1's loop-topology criterion keeps the loop clear of the axis by `h_c`, so no vertex may be snapped onto
  r = 0.
- `_MesoForm.editing` puts Insert, Delete, Undo, Redo, Measure, *Discard edit* and *Save edit* in one row of
  actions, with the name field and the chosen vertex's r and z.
- `web/plugins/meso/index.ts` registers each tool with the same three views (`VIEWS`); `views(item)` is passed per
  tool, so Outline alone can open a fourth. `scenes.table` gives keyed rows, `picked`, `edits` (typed cells sent to
  `writes.edit`) and a filter; the table's strip has *Copy CSV* and *Copy LaTeX* (WB-26, WB-112).
- `geometry/profile.py:profile_from_csv` reads `r,z` lines, `#` comments, and refuses a line that is not two
  numbers, naming its line.
- WB-49 says "Outline adds neither an r-versus-z plot nor a vertex table".

**D8.**

- `scenes.MapHead` has no place or window but `window_nm`; `view.ts:fit` fits it and `bringIn` fits a grip's
  segment. `gui/web/meso.py:failed_places` gives each failed check's place for the tool shown. The contour's
  record holds `constriction` (`r_nm`, `z_nm`) at stage 3's mid-planes (`geometry/contour.py:measure`).

**D9.**

- `plot/data.py:ResidueCharges.at(r_nm, z_nm, n=5)` sums `q_i` times `charge/kernel.py:volume_density` over the
  charged atoms within `REACH_WIDTHS` (4) widths in r and in z, by residue, and returns the n largest by size in
  e nm⁻³; the atoms are `source_atoms` of the protonation table in the model frame.
- `MesoSide.probe` on Charge map picks `charges.at(r, z)[0]` when linked and holds no point; `MesoSide.marks` sends
  Charge map no probe, and the write `probe` only when linked. `gui/web/meso.py:_charge_rows` lists
  `charges.residues()` under a filter (`CHARGE_COLUMNS`).
- The lattice layer draws the stored areal density, C m⁻², in block means (`gui/charge.py:charge_image`); the
  deployed layer each element's mean in C m⁻³ (`post/deployed.py:ElementMeans`). `MesoSide.value` answers "No
  value here." on the deployed layer.

**D12.**

- `_MesoForm.overlay` gives each level `resets=True` and no `changed`; `web/src/frame/Form.tsx` draws *Reset*
  only where the field is `changed`. `meso.Overlay.levels` holds each volume's opening level.
- `MesoSide.probe` and `_look` (`point.r`) hold `abs(r)`; `gui/web/meso.py:near` reads `abs(r)` itself.
- `gui/render.py:RenderProcess` runs `render_charge_elements` in a spawned process that posts one event, and has
  `terminate`; `gui/web/meso.py:start_render` keeps one process per record and quantity in `_RENDERS`, and starts
  none while one is unanswered. `_MesoForm.drawing` says "Drawing the deployed charge…" with no step and no
  action.
- "stages 2 to 4" stands in `_MesoForm.built_over` and `plane.py:_outline_layers`'s note; "Picture" is
  `_MesoForm.picture`'s label; "Legs" `_MesoForm.conservation`'s table. "Stage 4's checks" no longer appears.
