# WP8.09 — Meso

**Status: delivered, 12 December 2026.** Drafted and grounded at `8176eaa` on 11 December 2026 by Fable 5.2 at high
effort; finished on the author's answers at `96c6111` the same day by Fable 5.2 at high effort. Lanes where they
pay, by the author: serial (D15).

**Delivered.** Meso in the new workbench, the plugin `meso` over `gui/workbench/suites/meso.py` and `gui/web/meso.py`,
the logic both shells call: Density, Outline and Charge map under a continuum model, sharing *Structure*, cut at the
axis, *Map* and *Residues* (RUL-8.09-1); *One subunit*'s wedge of the overlay (RUL-8.09-2); the outline's and the
charge's checks worded, their places marked (RUL-8.09-3); WCAG 2.2's three AA fails fixed (RUL-8.09-4); the charge
map opening on the 90th percentile (RUL-8.09-5) (ADR-004's *Plugins*; IF-09; FR-31, FR-33, FR-34; QR-13, QR-16; WB-93
to WB-97). VER-107 passes in `tests/tier1/test_gui_meso.py`, VER-102 (n), (o), VER-103 (n) to (p) and VER-106 (m)
in their files. Every mark is met ([the record](../../design/audit/wp8.09.json); [the
walk](../../design/audit/wp8.09-criteria.md)); the verdicts are in [their
record](../../design/reviews/2026-12-12-meso.md). REV-266, REV-8.08-2, REV-8.09-2 and REV-8.09-3 are fixed, REV-274 in
part; REV-8.09-1 waits for WP8.12. Live: a served tool's `shown`, an action's `confirm`, a third `beside` view, a
map's chosen vertices, a scene's `switches`, version 0; `meso.states.json` is the measures' contract, `pore.py`'s
continuum model `pore` its project.

Inherits the Phase 8 plan's entry, [WP8.08](wp8.08-molecular.md), [WP8.07](wp8.07-continuum.md),
[WP8.05](wp8.05-the-shared-views.md) and [the design document](../../../docs/design/workbench.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** Meso is the fourth suite in the new workbench. Select a continuum model and three tools stand
under it: Density, Outline and Charge map. Each shows the molecule, side on with its near half cut away, beside the
map, and both stay drawn as you move between the tools. As you ruled, the residues stand in a table under the
molecule: pick a row, a residue or a point of the map, and the other two follow. An outline's vertices are chosen,
moved, added and deleted by the keyboard as by the mouse. One subunit cuts the charge overlay to that subunit's
wedge of the ring, as you chose. When a check of the outline or of the charge stops a build, or an edited outline
fails its measure, the workbench says it in plain words and marks the place on the map. Cut away the front half,
which cut nothing you could see, is repaired.

**Cost.** One carried session, 13 to 18 agent hours, and about five times you act: the three questions, this
plan's merge, the digest's cards and the package's merge.

**What could go wrong.** Where subunits interlock, a wedge holds some of a neighbour's charge; the form says what
is drawn. The charge map may still look pale as it opens; two cards show two ranges for your
verdict. Wording the checks, about two dozen cases, is the largest item; one left unworded keeps the library's
message.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change.

## Execution brief

**Scope.** The Phase 8 plan's WP8.09 entry: Meso's move, with REV-266, REV-274's points 2 and 4, REV-8.05-2 and
REV-8.08-2. **Depends on** nothing unmerged. **Pointers:** ADR-004's *Plugins*; IF-09, FR-31, FR-33, FR-34; QR-13,
QR-16 and its NOTE; WB-41, WB-43, WB-44, WB-49, WB-75, WB-89; RUL-P8.3-1, RUL-P8.3-4, RUL-P8.3-5; the marks K1 to K4,
K11, C1 to C3, P1 and P2. **Amended with the plan:** VER-107, new, and Appendix A; VER-102 (n);
VER-103 (n), (o); VER-106 (m); ADR-004's *Plugins*; QR-16's NOTE; WB-93 to WB-95; REV-8.05-2; the record
`specification/history/wp8.09-meso.md`.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One logic, two shells | What `_MesoPane` and the classic Meso routes decide without NiceGUI moves to `gui/web/meso.py`, which both shells call | RUL-P8.3-1; decided by the plan |
| D2. The tools | Three served tools of a plugin `meso` under a continuum model, each row its build's state. A model that draws its own pore holds Density's and Outline's values; Outline still edits a supplied outline | WB-43, WB-75; decided by the plan |
| D3. One set of views | Every tool opens the same *Structure*, *Map* at its right and *Residues* under it; each follows the tool shown, told by a served tool's new `shown` write | WB-43; decided by the plan |
| D4. The cut, *One subunit* | The molecule opens side on, its near half cut away: the cut is repaired, for Molecular's View too. *One subunit* is a switch in its strip | WB-44; REV-8.08-2; decided by the plan |
| D5. Picking | A click in the molecule, a row of *Residues* or a point of the map picks a residue: every copy, its atoms ringed on the map. Charge map keeps *Unlink* | FR-33; decided by the plan |
| D6. *Residues* | *Residues* is one table under the molecule: Charge map's charged residues, filtered; Density's five nearest the point; Outline's moved. The form holds no list | WB-93; ruled by the author, RUL-8.09-1 |
| D7. Outline's editor | A vertex is chosen by a click or `[` and `]`, dragged, stepped by the arrows or typed; inserted and deleted by the form, Insert and Delete, or a double click on an edge. *Discard edit…* asks first | QR-16's NOTE; decided by the plan |
| D8. The solver | Not bundled: no rule binds two vertices. REV-8.05-2 goes to Phase 10 | The author's ruling of 8 December 2026; decided by the plan |
| D9. Charge map | The scale opens on the 99th percentile, with *Map range*; the overlay has a key; *Conservation* leads the form, with every figure of its record. Two cards put the 99th percentile against the 90th | WB-49; REV-274's point 4; decided by the plan |
| D10. One subunit's overlay | Each surface is cut to the subunit's wedge, by two planes through the axis half a subunit's angle each side of the chain's centre; the form says so | WB-94; ruled by the author, RUL-8.09-2 |
| D11. The checks' words | The outline's six checks, at a build and at *Measure*, and the twelve on a charge map's build are said in the workbench's words, a place marked on the map. Others keep the library's message | WB-95; ruled by the author, RUL-8.09-3 |
| D12. Work off the queue | *Measure*, *Seed from the map* and the deployed charge's drawing stay spawned processes, polled by `Opened.later`, whose call names its topics | Decided by the plan |
| D13. REV-266's rest | A residue is named by its first present copy. The molecule and Density's list read stage 1's atoms where no protonation is built; the molecule stays drawn through a build. Three glossary terms | RUL-P8.3-4; decided by the plan |
| D14. The fixture | `pore.py`'s project gains the continuum model `pore` over `pore-prepared`, walked to its charge: residues 100 to 130 for the tests, the whole chains for the measures | RUL-P8.3-5; decided by the plan |
| D15. Lanes | Serial | 970 minutes, against 810 with lanes A (items 5, 6) and B (items 2, 3): under a quarter saved; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Facts at `8176eaa`; the clip's shader and D11 read again at `96c6111`.

**D1.**

- `gui/web/meso_tools.py:_MesoPane` imports NiceGUI. These touch no element: `representation`,
  `measurable`, `held_overlay`, `group`, `scene_key`, `plane_note`, the rows of `show_near`, `show_moved`,
  `conservation_rows` and `view_rows`, the module's `_science`, `_power`, `_figures`, `IMAGE_TITLES`, `PORE_TOOLS`,
  `NEAR_LISTED` (5), `MOVED_LISTED` (12), `OVERLAY_TITLES` and `_RENDERS`.
- `gui/web/pages.py:install`'s ten routes under `/api/meso/` compose the drawings: `meso_plane` (`plane.plane` with
  a residue's `markers`), `meso_charge` (`plane.charge_plane`), `meso_scene` (`molview.scene` with `clip` and
  `side_on`, then `overlaid` with `Isosurfaces`), `meso_annotation` (`chain_rows`, `charge_rows`, `moved_rows`),
  `meso_structure` (`first_frame_pdb`, else `pqr_pdb`), `meso_volume` (`MesoModel.volume_text`).
- `gui/web/meso.py:MesoModel(ContinuumModel)` holds `molecular`, `charge_record`, `elements`, `charge_scale`,
  `charge_map`, `conservation`, `charges`, `residue_atoms`, `moved`, `density_atoms`, `volumes`, `volume_text`,
  `pqr` and `table`; `gui/web/continuum.py:ContinuumModel` the edit: `outline`, `editor`, `start_edit`,
  `hold_edit`, `drop_edit`, `save_edit`, kept in `_EDITS` for the server's life.

**D2, D3.**

- `web/src/frame/commands.ts:SUITE_KINDS` gives `meso` the kind `continuum`. `suites/__init__.py:SIDES` has no
  `meso`; `web/plugins/` no `meso/`.
- `screens.SUITES`' Meso: `density` with `geometry.density.grid_spacing_nm`, `.sharpness` and `.atoms`; `outline`
  with `geometry.contour.isolevel`, `.smoothing`, `.simplify_tol_nm` and the conditional `inputs.profile`;
  `charge` with no field. `builds.BUILDS` builds them to `symmetry`, `contour` and `charge`.
- Measured: on `states.boot("charged-tube")`, whose continuum model supplies `inputs.profile`, `tool_states` gives
  Density and Outline `none`, *outline supplied*, and Charge map `built`; each of the six values is `held`;
  `start_edit` opens the supplied loop of 4 vertices.
- `workbench-api.d.ts:Tool.served` is `read`, `write` and `states`. `MolecularSide.pane` notes the tool shown in its
  look, a read that names no topic. `commands.ts:openViews` opens a tool's views as tabs of the active area and
  splits for a `beside` view only where the dock has one area.
- `views/map/view.ts` fits a scene's `window_nm` at its first draw, and on a resize while fitted; a later scene of
  another window keeps the camera. `views/molecule/view.ts` loads a document only where it or its files' names
  changed.

**D4.**

- `molview.py:scene` puts the `clip` node, a plane through the origin with normal `(−sin φ, cos φ, 0)`, among the
  representation's children, and the camera at `target − d · normal`. The vendored Mol* is 5.13.1.
  MolViewSpec's `clip` has `point`, `normal`, `invert`, false by default, and `variant`, under a representation, a
  volume representation or a primitives node.
- `molview.py:side_view` gives `cut_deg`, `chain`, `chain_deg`; `scene` draws one chain alone where
  `SideView.alone`. The molecule's `strip` holds camera buttons alone.
  `view.ts:probe()` gives `loads` and `picked`.

**D5, D6.**

- `MesoModel.charges().at(r, z)` gives the residues that add most charge at a point, `.residues()` each as
  `(key, name, charge_e, copies)`, `.markers(key)` its charged atoms; `density_atoms().nearest(r, z, n)` gives
  `(key, widths)`; `residue_atoms().markers(key)`; `moved()` gives `out` and `in_`, each key with `atoms` and
  `charge_e`.
- The map writes `probe` with `r_nm` and `z_nm`, by a click in its probe mode or by P, the arrows and Enter.
  Density's section spans x from −R to R, its axes `x (nm), section y = 0`; the classic pane takes `abs(r)`.
- `scenes.TableScene` has `keys`, `picked`, `filter`, `notes` and `writes.pick`.

**D7, D8.**

- `gui/geometry.py:ProfileEditor` holds free vertices: `move`, `insert(edge)`, which adds the midpoint, `delete`,
  refused where three are left, `undo`, `redo`, `changed`, and `problem`, the loader's refusal of the loop as it
  stands. `geometry/profile.py:PoreProfile._check_polygon` asks for finite numbers, r ≥ 0 and an enclosed area. No
  rule binds two vertices.
- `scenes.Marks.vertices` holds `points`, `closed` and `layer`; `Writes` has `vertex`, and no insert, delete or
  choice. `view.ts` chooses a vertex by `[` and `]`, steps it by 0.01 nm, by 0.1 nm with Shift, and writes
  `{index, r_nm, z_nm}` at each step and at a drag's release; the chosen vertex is the page's alone.
- `plane.py:_edited` draws the held edit as the layer `contour`, `editable`, over `original`.
  `ContinuumModel.build_held` gives `EDIT_HELD` while an edit is held.
- `gui/assess.py:AssessProcess` measures a loop, or seeds one from the map, in a spawned process;
  `Assessment.failures` are `Refusal`s with `criterion`, `measured`, `threshold`, `where`, `message` and
  `location_nm`. Measured on the fixture: `assess` takes 0.2 s; a vertex dragged to r = 0.05 nm fails *validity and
  simplicity* and *radius profile*, each with a place, and moves 9 residues into the water.
- `Dialogs.tsx:Confirm` asks before a reset alone. `forms.Action` has no confirmation.

**D9, D10.**

- `plane.py:charge_plane` draws the lattice as an `image` layer by its address, or `deployed_layer`, a `mesh`
  layer, with the worst planes as lines. `scenes.from_plane` draws an `image` layer only from a `Grid` of its
  values, and no code builds one from `plane.py:_picture`'s `ImageModel` or `ChargeMap.image`.
- `gui/charge.py:ConservationView.figures` holds `q_net_e`, `q_grid_e`, `q_mesh_e`, `axis_guard_deficit_e`,
  `boundary_ring`, `material_charge_e` and `solid_share`; the classic pane shows the first three.
- `MesoModel.elements()` is None until `gui/render.py:RenderProcess(ChargeRequest(run=…))` has written the
  record's file; `charge_record()` needs the walk's run record, which `MesoModel.request` asks for.
- `molview.py:overlaid` adds each volume as two isosurfaces under the structure's `clip` node; a scene of one
  subunit has none. `MoleculeScene.bar` is one bar; the scene has no key.
- Measured on the fixture's lattice: on the 99th percentile of the charge's size, 75.4 C/m², 80 % of the 134,505
  charged cells draw under a tenth of the scale; on the 90th, 16.7 C/m², 65 %.
- The bundle's loader gives a representation every `clip` child as a clip object; its shader's `clipTest` drops a
  point where any object's `planeSD`, −n·(c − p), is at most 0. Read, not measured: a plane cuts the half its
  normal points into, two planes leave the wedge between them, and `scene`'s camera stands in the half kept.
  `SideView.cut_deg` is `chain_deg` less half a subunit's angle.

**D11.**

- `geometry/contour.py` builds `ContourGateError` at 13 places, `measured` and `threshold` text, no `numbers`:
  *loop topology* at six (`extract_loops` two, `close_and_open` two, `condition`, `measure`'s axis clearance),
  *validity* in `simplify`, and in `measure` *validity and simplicity*, *minimum vertex spacing*, *minimum local
  feature size* and, at three, *radius profile*. `gui/assess.py:_refusal` copies no numbers; `checks.CHECKS` words
  stages 1, 5 and 6. Measured on the fixture: an isolevel of 0.99 stops the build at *loop topology*, 0.02 at
  *radius profile*, with a place.
- `ChargeFieldError` holds `gate`, `quantity` and `location` as text, at 24 places. A charge map's build,
  `ChargeStage.run` through `_produce`, reaches 14, twelve checks: `kernel.check_charged`;
  `deposit.check_solid_share`; `kernel.check_spacing`, three; `deposit.deposit`;
  `fields.check_deposit_conservation`, six; `stage.check_water_facing`, two. The rest are a supplied field's or a
  later read's.
- No form holds `charge.smearing.grid_spacing_nm`.
  `test_contour.py`'s `test_ver51_gate_criteria_fire` and `test_ver51_topology` raise the outline's checks;
  `test_charge_deposit.py`, `test_charge_kernel.py` and `test_derived_dielectric.py` eight of the charge's twelve.

**D12.**

- `opened.py:Opened.later(key, delay_s, call)` runs a call from `pump`, in a worker thread; the call has no
  `Context`, and `pump` publishes `QUEUE_TOPICS` alone, when the queue moved.

**D13.**

- `plot/data.py:ResidueCopies.group` names a residue by its first unit's chain; `ResidueCharges._present` and
  `ResidueAtoms._present` hold the copies present. `tests/tier1/test_meso.py` and `test_meso_charge.py` test them.
- `MesoModel.table()` reads the protonation alone, and `pages.py:meso_structure` falls back to the PQR;
  `molview.py:structure_text` falls back to stage 1's frames for a molecular model.
- `glossary.py:GLOSSARY` has no term for a kernel width, the kernel's sharpness or the deployed charge.

**D14.**

- Measured on `pore.py`'s project of residues 100 to 130 with a continuum model `pore` made by
  `Project.models.new` and paired with `pore-prepared` by `set_built_with`, where `molecular_for` else gives the
  project's first molecular model: the walk of `Project.models.charge_case` takes 12.7 s, the mesh 5.7 s of it.
  The outline has 54 vertices, its narrowest radius 2.81 nm; 14 charged residues, each of 12 copies; the overlay's
  volumes take 1.0 s; every conservation leg is within its tolerance.
- `tests/tier1/gui_molecular.py:served` serves `pore.py`'s project; `gui_continuum.py:pixel` gives a map point's
  pixel. `.claude/scripts/gui/continuum.states.json` holds `servers`, `macros`, `states`, `keys` and `measures`.

### Implementation details

**The interface** (item 1), version 0, in `workbench-api.d.ts`, its example's copy, `scenes.d.ts`, `forms.py`,
`scenes.py`:

```ts
// Tool.served: shown?: string   — a write the host sends {root, item, tool} when the tool's row is selected
// Action: confirm?: string      — the host asks this before it writes
// MoleculeScene: switches?: {id: string; label: string; on: boolean}[]; keys?: {text: string; colour: string}[];
//   writes.switch?: string      — takes {...context, id, on}
// Marks.vertices: chosen?: number
// Writes: choose?, insert?, remove?: string — {index}; insert takes {edge}
```

**The host** (item 2). `selectItem` sends `shown`. `Form.tsx` asks an action's `confirm` through
`Dialogs.tsx:Confirm`. Where the dock held one area before `openViews` ran, each fresh `beside` view after the
first is opened from the first view's area and splits it: *Structure*, *Map* `right`, *Residues* `down`.

**The views** (item 3), as VER-103 (n) and (o) state. The map's keys and its double click write `choose`, `insert`
and `remove`. The molecule's `switches` are toggle buttons of its strip, its `keys` a legend beside `bar`;
`probe()` gains `front`, as VER-106 (m) counts it.

**The cut and the wedge** (item 4). `molview.py:_cut(kept)` builds every `clip` node: a plane through the axis
that keeps the half `kept` points into. *Grounding* expects `invert` to mend the cut; where `front` equals the
uncut view's, the viewer drops the node: move it to where the viewer honours it. `overlaid(document, volumes,
wedge=None)` gives each surface, for `wedge=(cut_deg, 2 · chain_deg − cut_deg)`, a `_cut` plane at each azimuth,
keeping the chain's side.

**The library** (item 5). `ContourGateError` and `ChargeFieldError` take `numbers`, the second `criterion` too, as
`SymmetryGateError` does; `assess.Refusal` gains `numbers`. Each of D11's 27 places passes every number its
message states, named with its unit's suffix, its place as `r_nm` and `z_nm`. `checks.CHECKS` gains a `_Check` a
criterion, worded as `_say` words the region's, a case told by a number it alone carries. The outline's link
`geometry.contour.isolevel`, *validity*'s `geometry.contour.simplify_tol_nm`; the charge's link no field.

| Criterion | Titles, a case each |
|---|---|
| `loop topology` | *The outline closes on the axis*; *The outline runs off the map*; *Nothing of the map reaches the isolevel*; *The outline is in pieces*; *The outline comes too close to the axis* |
| `validity`; `validity and simplicity` | *Simplifying broke the outline*; *The outline crosses itself* |
| `minimum vertex spacing`; `minimum local feature size` | *Two vertices are too close together*; *The outline pinches too thin* |
| `radius profile` | *The outline spans no plane of the map*; *The outline cuts into the atoms*; *The outline stands off the atoms* |
| `charged atoms`; `net charge`; `kernel width` | *The structure carries no charge*; *The structure carries no net charge*; *A charged atom has no radius* |
| `solid share`; `mesh coverage` | *The structure's charge lies outside the pore's solid*; *Charge falls outside the mesh* |
| `lattice spacing` | *The charge's lattice is too coarse*, naming `charge.smearing.grid_spacing_nm` in the model's file |
| `lattice extent`; `quadrature`; `producer leg`; `consumer leg`; `cumulative charge (lattice\|mesh)`; `water-facing boundary` | *The charge map could not be made*, the check named, a report asked |

**The logic** (item 6). `gui/web/meso.py` gains *Grounding*'s D1 list and the routes' compositions: `scene(model,
look)`, `plane(model, look)`, `annotation(model, by)`, `structure(model)`, stage 1's first frame where no
protonation is built, and `residues(model, look)`, *Residues*' rows. `plane.plane` and `charge_plane` take
`failed`, each place a point of a layer `failed` with its title; `plane.py:grid_of(image)` gives `from_plane` a
`Grid` of a picture's values. The glossary gains *Kernel width*, *Kernel sharpness* and *Deployed charge*.

**The side** (item 8). `gui/workbench/suites/meso.py:MesoSide(opened)`, each read inside `keyed_once`:

```text
reads   tools()  pane(item, tool)  states(item)  scene(model)  file(model, what, v="")  map(model)  marks(model)
        residues(model)
writes  set(root, item, tool, field=None, value=None, reset=False, action=None)  shown(root, item, tool)
        pick(root, model, key=None)  probe(root, model, r_nm, z_nm)  switch(root, model, id, on)
        vertex(root, model, index, r_nm, z_nm)  choose(root, model, index=None)  insert(root, model, edge)
        remove(root, model, index)
```

It holds, by project and model, what no file holds. `file` returns, as `Text`, the structure, the colours by
`chain`, `charge` or `moved`, or a volume as OpenDX. A call given to `Opened.later` returns its topics, which
`pump` publishes.

| Tool | Its form, after the notes and the build |
|---|---|
| Density | *Built over*; its three fields; the point group, held, linked to Prepare; *Picture*; *Structure*; *Point*, an r and a z, which a probe sets, r as `abs(r)` |
| Outline | *Built over*; its three fields, or the supplied file; stage 4's verdict; *Picture*; *Structure*; *Edit outline*, *Seed from the map*. While an edit is held: *Vertex*, k of n, its r and z; *Insert vertex*, *Delete vertex*, *Undo*, *Redo*; *Measure* and its answer, each failed check's title and first line, then "Move the outline at the mark."; *Discard edit…*; *Save edit*, a name, the write answering `select` |
| Charge map | *Conservation*, a row a leg, then each of `figures`; *Built over*; *Layer*, the deployed held until its drawing ends; *Map range*; *Structure*; *Overlay*, a row a volume with its toggle and level, then the wedge's line; the residue picked, *Unlink* |

*Residues* is `views:table` on `residues`, a note where it has no row: Density's *Residue* and *Distance (kernel
widths)*; Outline's *Residue*, *Moved*, *Copies*, *Atoms* and *Charge per copy*; Charge map's *Residue*, *Charge
per copy* and *Copies*, with `filter`.

**The fixture** (item 8). `pore.py:build` adds the continuum model `pore` and walks `charge_case` to the charge
with its run record, as `states.py:_charge_map` does.

**The measures and the digest** (items 10 to 12). `meso.states.json`, the whole pore: each tool; a point probed;
an edit held, a failed measure, a blocked build; the charge map at each percentile, deployed, the overlay whole
and as a wedge; `charged-tube`; one dark; one at 2560. P1 on *Structure* through the tools, P2 on a vertex
dragged, C1 and C2 on *Map*. At most 4 feel and 12 change cards, the *before* today's Meso.

### Work items

- [x] 1. The seam: the interface's additions, `suites/meso.py`'s names, `SIDES`, `web/plugins/meso/plugin.json`
  (D2, D3, D5 to D7, D9); done when `uv run just web`, `tests/tier1/test_gui_plugins.py` and
  `tests/tier1/test_gui_scenes.py` pass. **Executor:** main
- [x] 2. The host, `web/src/frame/`: `shown`, `confirm`, `beside`; `docs/guide/plugins.md`, the example (D3, D6,
  D7); done when `tests/tier1/test_gui_frame.py`, `tests/tier1/test_gui_plugins.py` and `uv run just docs` pass.
  **Executor:** main
- [x] 3. The views, `web/plugins/views/map/` and `molecule/view.ts`, and `.claude/scripts/gui/gallery/gallery.py`
  (D3 to D5, D7, D9); done when `tests/tier1/test_gui_views_map.py` and
  `tests/tier1/test_gui_views_others.py` pass. **Executor:** main
- [x] 4. The cut repaired and the wedge, in `gui/web/molview.py` (D4, D10); done when
  `tests/tier1/test_gui_molecular.py`, `tests/tier1/test_meso.py` and `tests/tier1/test_gui_screens.py` pass.
  **Executor:** main
  > **Outcome — the cut repaired; *Grounding*'s reading of the clip held, the viewer's normal did not.** A clip plane
  > drops the half its normal points into, but Mol*'s loader turns its own plane, normal +y, onto the normal given
  > about their cross product, which a normal along −y lacks: the plane kept +y. The cut of a view along +y, normal
  > −y, so cut the far half: on `pore-prepared`, 5 of a 9 by 9 grid's picks lay over 1 Å in front, the same for
  > either sign. `_cut` gives that plane +y with `invert`, and the grid picks 4 atoms, none in front
  > ([the knowledge note](../../../knowledge/07-software-stack/the-molecular-suite-in-the-rebuilt-workbench.md)).
- [x] 5. The library: a residue's name in `plot/data.py`; the checks' numbers in `geometry/contour.py`,
  `charge/fields.py`, `kernel.py`, `deposit.py`, `stage.py` and `gui/assess.py`, their words in
  `gui/web/checks.py` (D11, D13); done when `tests/tier1/test_contour.py`, `tests/tier1/test_charge_deposit.py`,
  `tests/tier1/test_charge_kernel.py`, `tests/tier1/test_derived_dielectric.py`, `tests/tier1/test_meso.py` and
  `tests/tier1/test_gui_assess.py` pass. **Executor:** main
  > **Outcome — each of the 27 places numbered and worded.** A `_Check` that shares its criterion with another names
  > the number only its case `carries`. Two places the table gives one title read wrong under it, so each has its
  > own: *lattice spacing* not positive is *The charge's lattice spacing is not positive*, told from the coarse
  > lattice by `width_nm`; the outline's places on the axis or the map's edge carry `r_nm` and `z_nm`, and the
  > cumulative charge's plane `z_nm` alone, for item 6 to mark. `close_and_open`'s radius is `closing_nm`, stage
  > 4's closing and not `geometry.contour.smoothing`, a choice of filter; the outline's remedies name the isolevel
  > alone. `assess.Refusal.refusal()` gives a failed measure to `checks.said`. `ResidueCopies.among(present)`
  > names a residue by its first present copy, in `ResidueCharges`, `ResidueAtoms` and `DensityAtoms`.
- [x] 6. The logic moved to `gui/web/meso.py`, `meso_tools.py` and `pages.py` calling it; `plane.py`; the glossary
  (D1, D9, D11 to D13); done when `tests/tier1/test_meso.py`, `tests/tier1/test_meso_charge.py` and
  `tests/tier1/test_gui_screens.py` pass. **Executor:** main
  > **Outcome — one logic, `MesoLook` its input; `grid_of` in `scenes.py`.** `meso.py` takes a `MesoLook` (tool,
  > picture, residue, colours, representation, subunit, overlay, layer, span, Density's point, the measure's
  > failures) and gives `scene(model, look, address)`, whose `address` names each file a shell serves, `plane`,
  > `residues`, `annotation`, `structure`, `map_range`, `conservation_rows`, `conservation_figures`, `Overlay`
  > and `start_render`. A failed place is a `plane.Failed`: a `points` layer `failed` and a `names` layer
  > `failed-names`; a height alone sits on the axis. `grid_of` lives in `gui/workbench/scenes.py`: `plane.py`
  > importing `scenes` closes a cycle through `analysis.py`. On `charged-tube`, the grid's quads carry the
  > lattice's charge to 10⁻⁹. `test_gui_screens.py` loads the classic Charge map; no screen was rendered.
- [x] 7. Compaction checkpoint. **Executor:** main
- [x] 8. Meso's side, `web/plugins/meso/index.ts` and the fixture (D2 to D14); done when `uv run just web` and
  `tests/tier1/test_gui_plugins.py` pass. **Executor:** main
  > **Outcome — the side served; three faults found on the way.** `Opened.later`'s call returns the topics it
  > changed and the pump names them, so a measure, a seed or the deployed charge's drawing reaches the views as
  > it ends. `BuiltModel.loads()` says a file loads though it holds no value: the fixture's bare continuum model
  > read as *does not load* in every Continuum and Meso form. Mol* reads the structure at `&frame=0`, which
  > `meso.Scene.files` now names. A form links no field of another item, so the point group is held with
  > where to set it. On residues 100 to 130 the fixture takes 15 s, each form reads in 0.1 s to 0.2 s, a map in
  > 0.4 s at most and the deployed charge draws in 1.8 s; a browser walk of the three tools, the deployed layer
  > and an edit held logged no page error.
- [x] 9. VER-107's test, with `tests/tier1/gui_meso.py` (D14); done when `tests/tier1/test_gui_meso.py` passes.
  **Executor:** main
  > **Outcome — 15 tests pass in 312 s, browser required; one fault of item 8 fixed.** The pane read held the
  > tool its form showed and published nothing, so a `shown` write that came after it found no change and the
  > views kept the tool before: the write alone moves it now. On residues 100 to 130 an isolevel of 0.9 lies
  > above the map's 0.847 and one of 0.01 puts the lumen 0.12 nm inside the probe radius at z = −0.375 nm;
  > the last vertex, chosen by `[`, moved to the axis puts two residues out of the protein, the first none.
  > A typed vertex snaps to the field's 0.01 nm step. Restoring the model over HTTP with the page closed takes
  > 1 s, against 13 s through the page.
- [x] 10. The measures over `meso.states.json`, each fault fixed, K4's walk, REV-266's points checked (D13, D14);
  done when `docs/design/audit/wp8.09.json` holds each mark. **Executor:** main, the walk `np-reviewer`
  > **Outcome — every mark met but K4, whose three AA fails go to the author; fourteen faults of the screens and one of
  > the measures fixed, one deferred.** [The marks](../../design/audit/wp8.09.json): K1 0 of 28 runs failing, K2 0 of
  > 56, K3 24 of 24 actions in each theme, K11 met, P1 met, Residues' first draw 4,666 ms; C1 2.5 s at most, C2 63.5 ms
  > at the 95th percentile, P2 0 of 30 steps missed; C3 by VER-107 (e) to (g). [K4's
  > walk](../../design/audit/wp8.09-criteria.md): 37 pass, 3 fail, 15 not applicable, seven faults fixed. The fails:
  > 1.4.10 and 1.4.12, the map's bar losing its ends' texts in Meso's narrow areas, under the text spacing and on the
  > deployed charge ([REV-8.09-3](../../project/review/REV-8.09-3.md)); 4.1.3, *Measure*, *Seed from the map* and the
  > deployed drawing said by a form's note alone ([REV-8.09-2](../../project/review/REV-8.09-2.md)); fix or defer is the
  > author's (RUL-P8.1-8). REV-266's ten points: met, the map's share by item 12's cards. Analysis's drawings of a moved
  > project are REV-8.09-1, WP8.12's. After the walk's fixes `test_gui_views_map.py` and `test_gui_frame.py` pass, 41 in
  > 185 s, and `test_gui_meso.py` and `test_meso_charge.py` pass, 20 in 160 s, the browser required; the walk saw
  > `test_ver103_e` or `test_ver103_j`'s drag fail in 7 of 10 runs of the map's file, 1 of 7 at its base, undiagnosed.
- [x] 10b. K4's three AA fails fixed, as the author chose ("Fix all three here", RUL-8.09-4; WB-96): 4.1.3 by the
  properties pane's one polite status, which says a note that appears or changes after the form's first draw, and a
  note at the deployed charge's drawing's end; 1.4.12 by the map's bar's ends wrapping within its column and its row;
  1.4.10 by a tool's `beside` views opening as tabs of one area in a view area under 640 px; done when
  `tests/tier1/test_gui_frame.py`, `tests/tier1/test_gui_views_map.py` and `tests/tier1/test_gui_meso.py`'s (h) and
  (j) pass with the browser required, and `np-reviewer` walks the rows 1.4.10, 1.4.12 and 4.1.3 of
  `docs/design/audit/wp8.09-criteria.md` again and they read pass. **Executor:** main, the walk `np-reviewer`
  > **Outcome — the three fixed and walked again: 1.4.10, 1.4.12 and 4.1.3 pass, K4 met.** `Properties.tsx` keeps one `status` region and `useNotesSaid`
  > says each note that a form read again adds or changes, "Error: The outline fails 3 checks. …"; `meso.py` adds
  > "The deployed charge is drawn.". The bar's ends stand in the flow of its body beside the strip, centred on its
  > ends by their first or last line, and break between the number and its unit, the unit whole; under a narrow map
  > the high end stands under the low where the two do not fit, and the room under it is 144 px, from 128.
  > `openViews` opens `beside` views as tabs where `workspace.width()` is under `BESIDE_MIN_PX`, 640, Molecular's
  > as Meso's. VER-102 (o) and VER-103 (p) fail on the base and pass, with VER-107 (h) and (j) amended; the frame's
  > file 29 pass in 99 s, the map's 16 in 52 s in each of four runs, Meso's (a), (h) and (j) in 46 s, the browser
  > required. `test_ver102_n_a_tools_shown_write_hears_its_row_selected` failed alone at the base, the tool rows
  > standing only once Study's suite shows: it now shows it first. `np-reviewer`'s walk at `def65c20`, on the pore's
  > whole project in the light theme, fixed one fault: at 320 × 256 a measured edit's failed checks' names, on points
  > 4 px apart, stood one over another past the plot's edge; `furniture.ts:spread` now moves a name to the nearest
  > free place a pixel at a time and stacks them down the plot where none is left. [K4](../../design/audit/wp8.09.json):
  > 40 pass, 0 fail, 15 not applicable, eight faults fixed. After the fix the map's file 16 pass in 76 s and Meso's 15
  > in 189 s, the browser required. Left to the author: Meso opened wide and then zoomed to 400 % keeps its three
  > areas, WB-96 acting when views open, and its bar's row of 54 px cuts the high end by 15 px; *Reset layout* mends it.
- [x] 11. The records, and the digest published; done when the land's push gate passes. **Executor:** main
  > **Outcome — the records and the digest.** The guide's workbench page gains Meso, its known gaps closed in the
  > rebuilt workbench, and its first page names it; QR-16's Appendix A row records Meso's vertex chosen by keys and its
  > walk, and its keyboard NOTE says all three gaps closed. `changelog.d/wp8.09.md` lists the interface's additions:
  > nothing of version 0 breaks. A knowledge concept, *The Meso suite in the rebuilt workbench*, holds the shared
  > views, work off the queue, a read's cost and what the browser and the map did. REV-266 and REV-274 are fixed in
  > part (the map's share waits for item 12; REV-274's points 1, 3 and 5 for WP8.14 and WP8.16), REV-8.08-2 fixed. The
  > digest's shots are the kit's 14 states at `342f979c`, shot in four batches of `meso.states.json` (K1 0 of 30 runs
  > failing); its *before* today's Meso on a copy of the pore's project, 7 of 8 shots, *One subunit* not loaded
  > (`.git/wp8.09/classic/`). The deployed state's wait ended while the drawing still ran, the map saying "Build the
  > charge map to write one."; the state now waits for the form's "The deployed charge is drawn.". The digest
  > ([round 1](../../design/meso/round-1/picks.json)) holds 14 cards: two feel, Charge map and Charge map at 2560, and
  > twelve details, five with today's screen beside them, two of them the map at the 99th and the 90th percentile (D9).
  > One card puts a fault seen to the author, the molecule drawn small in its view. The dark shots and the charged
  > tube's supplied outline are unjudged. The main session published it, round 1 with the `db` capability, at
  > <https://claude.ai/artifact/EftxXFLz5j4YLxEZmUNyku>.
- [x] 12. The verdicts collected, the map's range among them, a fault fixed, a wish a review item for WP8.16;
  done when each card has its verdict. **Executor:** main
  > **Outcome — the verdicts.** All 14 cards marked on 12 December 2026 ([the record](../../design/reviews/2026-12-12-meso.md)):
  > twelve `keep`, `range-90` `prefer` and `range-99` `reject`, no note and no pin. The charge map, the lattice and
  > the deployed charge, opens on the 90th percentile of the charge's size in both shells, 30.74 C m⁻² on the pore's
  > lattice, shot again with no page error and K1 0 of 4 runs failing (RUL-8.09-5, WB-97, VER-107 (h); REV-266
  > fixed). The `molecule` card's question, whether the molecule should open larger, was kept as it is. The fault
  > fixed: while the deployed charge drew, the map asked for a build though the record existed, over the lattice's
  > bar, which a scene with no layer left shown; it now says the drawing runs, the column hides and the note stands
  > in the plot's frame. No note asked for anything, so no wish goes to WP8.16.

  > **Outcome — the review.** [The report](../../code_reviews/wp8.09.md): nine findings, eight fixed, one refuted (a
  > hand-off note's commit subject names the package, as the workflow gives it). Fixed: the classic Charge map's *One
  > subunit* button, which the scene's address no longer carried; a measure still running when the edit changed marked
  > the old loop's failures, now answered "The outline changed while it was measured. Measure it again."; a residue
  > named alike by Density's rows, the pick and the map's rings in both shells; the nearest residues read off the
  > event loop; a writes' value that is not finite refused; a loop's several closed spans counted; a negative shift
  > worded up; six private docstrings dropped. Nothing left to the author. Measured: 2 sessions, 23 sub-agents, 11.6
  > agent hours, 14 touches.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_contour.py`; `test_charge_deposit.py`, `test_charge_kernel.py`, `test_derived_dielectric.py` | 1 | VER-51; VER-01, VER-02, VER-58, VER-59 | Each of the outline's 13 places and of the 14 on a charge map's build, built to fail as the files' gate tests build theirs, carries its criterion and numbers, the measured one the record's or the report's, and `checks.said` words it: an assertion a place | Exact |
| `tests/tier1/test_meso.py` | 1 | VER-60 | A residue its first unit lacks, in a table built as the file's hetero-unit test builds its own, is named by its first present copy in `ResidueCharges`, `ResidueAtoms` and `DensityAtoms` | Exact |
| `tests/tier1/test_gui_frame.py`; `test_gui_views_map.py`, `test_gui_views_others.py`; `test_gui_molecular.py` | 1 | VER-102 (n); VER-103 (n), (o); VER-106 (m): new | As each states: on the file's fixture plugin; the gallery's reads; `gui_molecular.py:served`'s `pore-prepared` | Exact |
| `tests/tier1/test_gui_meso.py`, new | 1 | VER-107, new | As it states, on `gui_meso.py:served`, which serves `pore.py`'s project as `gui_molecular.py:served` does, and `charged-tube`; (d)'s planes from the side's `scene` | Exact, each number the text `Look.text` gives; (d) to 10⁻⁹ |

Item 10's kept scripts, not tests (N1), measure the marks, K4 by the walk; a miss is fixed or put to the author
(RUL-P7.1-8).

### Out of scope

- A constraint solver for an outline (REV-8.05-2): Phase 10. The structure's layers, Protonation's frames and the
  dielectric on the mesh (REV-265; REV-274's points 1 and 3): WP8.14.
- The other checks' words (REV-8.06-1) and a stage's record (REV-274's point 5): WP8.16. Study's graph opening
  Charge map: WP8.10. The marks on a graphics card: WP8.15. Today's Meso pane removed: WP8.13.

### Open questions

None: D6, D10 and D11 are ruled (RUL-8.09-1 to RUL-8.09-3).
