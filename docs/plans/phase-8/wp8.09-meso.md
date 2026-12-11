# WP8.09 — Meso

**Status: a draft, its decisions put to the author; not started.** Drafted and grounded at `8176eaa` on 11 December
2026 by Fable 5.2 at high effort. Lanes where they pay, by the author. The In brief, the work items, the
verification rows and what is out of scope follow the author's answers on D6, D10 and D11.

Inherits the Phase 8 plan's entry, [WP8.08's molecule and tables](wp8.08-molecular.md), [WP8.07's builds and
grips](wp8.07-continuum.md), [WP8.05's views](wp8.05-the-shared-views.md) and [the design
document](../../design/workbench.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## Execution brief

**Scope.** The Phase 8 plan's WP8.09 entry: Meso's move, Density, Outline and Charge map, with REV-266, REV-274's
points 2 and 4, REV-8.05-2 and REV-8.08-2. **Depends on** WP8.08, pull request 816, unmerged at the draft.
**Pointers:** ADR-004's *Plugins*; IF-09, FR-31, FR-33, FR-34; QR-13, QR-16 and its NOTE; WB-41, WB-43, WB-44, WB-49,
WB-75, WB-89, WB-90; RUL-P8.3-1, RUL-P8.3-4, RUL-P8.3-5; criteria 3, 4, 6, 8 and 11 (K1 to K4, K11, C1 to C3, P1,
P2). **To amend with the plan:** VER-107, new, and Appendix A; QR-16's NOTE; the design document's Meso rows and a
`WB-` row per ruling; REV-8.05-2's placing; the record `specification/history/wp8.09-meso.md`.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. One logic, two shells | What `_MesoPane` and the classic Meso routes decide without NiceGUI moves to `gui/web/meso.py`; both shells call it | RUL-P8.3-1; WP8.08's D1; decided by the plan |
| D2. The tools and their rows | Three served tools of a plugin `meso` under a continuum model: Density, Outline, Charge map, each row its build's state. Where the model draws its own pore, Density and Outline show no state, with the reason, their values held; Outline still edits a supplied outline. Each form holds *Built over* | WB-41, WB-43, WB-75; decided by the plan |
| D3. One pair | Every tool opens the same *Structure* and, to its right, the same *Map*. Both scenes follow the tool shown, which the host tells the server by a served tool's new `shown` write. The molecule's viewer is built once | WB-43, WB-44; mark P1; decided by the plan |
| D4. The cut and *One subunit* | The molecule opens side on, the near half cut away. The cut is repaired for Molecular's View too, and a check holds that no atom is drawn in front of the plane. *One subunit* is a switch in the molecule's strip | WB-44; REV-8.08-2; decided by the plan |
| D5. A residue and a point | A click in the molecule, a list's row or a point probed on the map picks a residue: every copy selected, its atoms ringed on the map. Density's point names the five residues that reach it first; Charge map's the one that adds most charge. Charge map keeps *Unlink* | FR-33; §8.2.44 AT1; decided by the plan |
| D6. The residue lists | **The author's, asked.** Where Charge map's charged residues, Density's nearest and Outline's moved residues stand. Recommended: a table view under the molecule | WB-49, WB-90; REV-266 |
| D7. Outline's editor | The edit is the server's, as today. A vertex is chosen by a click or `[` and `]`, dragged or stepped by the arrows, its r and z typed in the form; inserted and deleted by the form, the Insert and Delete keys, or a double click on an edge. Undo, Redo, *Measure*, *Seed from the map*, *Discard edit…*, asked first, and *Save edit…* are the form's | QR-16's NOTE; REV-266; live link 2; decided by the plan |
| D8. The solver | Not bundled: the editor keeps no rule while a vertex moves, and says the loader's refusal after it. REV-8.05-2 goes to the sketcher's phase | REV-8.05-2, the author's ruling of 8 December 2026; decided by the plan |
| D9. Charge map | Lattice or deployed; the scale opens on the 99th percentile, with *Map range*. The overlay's volumes are one table, each with its level, and a key under the molecule. *Conservation* leads the form: the legs, the three charges, the solid share, the charge per material, the axis guard's deficit and the boundary ring. The digest shows the map at the 99th and the 90th percentile, for the author's verdict on the default | WB-49; §8.2.44 AT2; REV-266; REV-274's point 4; decided by the plan |
| D10. *One subunit*'s overlay | **The author's, asked.** What the overlay draws while one chain is shown. Recommended: none, said in the form | REV-266 |
| D11. A stopped build, a failed measure | **The author's, asked.** Which checks the workbench says in its own words. Recommended: the outline's six. Under every option a failure's place is marked on the map | WB-89, WB-91; REV-266; REV-274's point 2 |
| D12. Work off the queue | *Measure*, *Seed from the map* and the deployed charge's drawing stay spawned processes, polled by `Opened.later`; a delayed call names its topics through `Opened`, and the pump publishes them | Decided by the plan |
| D13. REV-266's other points | A residue is named by its first present copy. The molecule and Density's list read stage 1's atoms where no protonation is built, and the molecule is drawn while a build runs. Three glossary terms | RUL-P8.3-4; decided by the plan |
| D14. Verification, the fixture, the digest | VER-107, new. `pore.py`'s project gains the continuum model `pore` over `pore-prepared`, walked to its charge: residues 100 to 130 for the tests, the whole chains for the measures and the digest; `charged-tube` is the supplied outline. The digest's *before* is today's Meso | Criteria 3, 4, 6, 8; RUL-P8.3-5; decided by the plan |
| D15. Lanes | Judged once the items are drafted | RUL-p722-1 |

Fifteen rows: the suite holds three tools, two views, an editor and four review items.

### Grounding

Facts at `8176eaa`.

**D1.**

- `gui/web/meso_tools.py:_MesoPane`, about 1,050 lines, imports NiceGUI. These touch no element: `representation`,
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

- `web/src/frame/commands.ts:SUITE_KINDS` gives `meso` the kind `continuum`, and `Rail.tsx` lists the shown suite's
  tools under each item of its kind. `suites/__init__.py:SIDES` has no `meso`; `web/plugins/` no `meso/`.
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
  representation's children, and the camera at `target − d · normal`. The vendored Mol* is 5.13.1, whose bundle
  builds a `clip` node. MolViewSpec's `clip` has `point`, `normal`, `invert`, false by default, and `variant`, and
  its parent is a representation, a volume representation or a primitives node; its documentation does not say
  which half a plane keeps.
- `molview.py:side_view` gives `cut_deg`, `chain`, `chain_deg`; `scene` draws one chain alone where
  `SideView.alone`. The molecule's `strip` holds seven camera buttons, and the scene names no switch.
  `view.ts:probe()` gives `loads` and `picked`.

**D5, D6.**

- `MesoModel.charges().at(r, z)` gives the residues that add most charge at a point, `.residues()` each as
  `(key, name, charge_e, copies)`, `.markers(key)` its charged atoms; `density_atoms().nearest(r, z, n)` gives
  `(key, widths)`; `residue_atoms().markers(key)`; `moved()` gives `out` and `in_`, each key with `atoms` and
  `charge_e`.
- The map writes `probe` with `r_nm` and `z_nm`, by a click in its probe mode or by P, the arrows and Enter.
  Density's section spans x from −R to R, its axes `x (nm), section y = 0`; the classic pane takes `abs(r)`.
- `scenes.TableScene` has `keys`, `picked`, `filter` and `writes.pick`; `forms.TableRow` has `pressed`, a toggle
  that runs its first action; `forms.FormTable` folds.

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
- Measured on the fixture's lattice, 564 by 615 cells, 134,505 charged: the 50th, 90th and 99th percentiles of the
  charge's size are 0.019, 16.7 and 75.4 C/m², the largest 951; on the 99th percentile 80 % of the charged cells
  draw under a tenth of the scale, on the 90th 65 %.

**D11.**

- `geometry/contour.py:ContourGateError` is raised with six criteria: *loop topology*, *validity*, *validity and
  simplicity*, *minimum vertex spacing*, *minimum local feature size* and *radius profile*. `measured` and
  `threshold` are text; it passes no `numbers`. `checks.CHECKS` words stages 1, 5 and 6.
- `charge/` raises `ChargeFieldError` at 24 places, none with a `criterion`; `density/union.py` raises
  `DensityGateError` at one.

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

- Measured on `pore.py`'s project of residues 100 to 130 (6.7 s to build), with a continuum model `pore` made by
  `Project.models.new` and paired with `pore-prepared` by `set_built_with`, where `molecular_for` else gives the
  project's first molecular model: the walk of `Project.models.charge_case` runs
  density 1.8 s, symmetry 2.9 s, contour 0.5 s, region 0.2 s, mesh 5.7 s and charge 1.6 s. The outline has 54
  vertices, its narrowest radius 2.81 nm; 14 charged residues, each of 12 copies; the overlay's volumes take 1.0 s,
  73 by 73 by 39; every conservation leg is within its tolerance.
- `tests/tier1/gui_molecular.py:served` serves `pore.py`'s project; `gui_continuum.py:pixel` gives a map point's
  pixel. `.claude/scripts/gui/continuum.states.json` holds `servers`, `macros`, `states`, `keys` and `measures`.

### Implementation details

A draft, to finish on the answers.

**The interface**, version 0, in `workbench-api.d.ts`, its example's copy, `scenes.d.ts`, `forms.py`, `scenes.py`:

```ts
// Tool.served: shown?: string   — a write the host sends {root, item, tool} when the tool's row is selected
// Action: confirm?: string      — the host asks this before it writes
// MoleculeScene: switches?: {id: string; label: string; on: boolean}[]; keys?: {text: string; colour: string}[];
//   writes.switch?: string      — takes {...context, id, on}
// Marks.vertices: chosen?: number
// Writes: choose?, insert?, remove?: string — {index}; insert takes {edge}
// ViewRef.beside: a second `beside` view opens its own area (D6's first option)
```

**The side.** `suites/meso.py:MesoSide(opened)`, in `SIDES`, each read inside `keyed_once`:

```text
reads   tools()  pane(item, tool)  states(item)  scene(model)  file(model, what, v="")  map(model)  marks(model)
        residues(model)
writes  set(root, item, tool, field=None, value=None, reset=False, action=None)  shown(root, item, tool)
        pick(root, model, key=None)  probe(root, model, r_nm, z_nm)  switch(root, model, id, on)
        vertex(root, model, index, r_nm, z_nm)  choose(root, model, index=None)  insert(root, model, edge)
        remove(root, model, index)
```

The map fits again where a scene's window changes while it is fitted. The side holds by project and model: the
tool shown, the residue picked, Density's point and its five, the vertex chosen,
the measure's answer, the picture, the layer, each layer's range, the overlay's levels, *One subunit*, the link.
`file` returns, as `Text`, the structure, the colours by `chain`, `charge` or `moved`, or a volume as OpenDX. `map`
gives `from_plane` a `Grid` of each picture's values, from a new `plane.py:grid_of(image)`.

**The cut.** In a browser, on the fixture's View with the cut on: count the pixels of a 9 by 9 grid whose picked
atom lies on the camera's side of the plane by over 0.1 nm, as `probe().front`. Where every atom drawn is on that
side, set the node's `invert`; where the count equals the uncut view's, the viewer drops the node as written: move
it to where the viewer honours it. The check holds `front` at 0.

**The fixture.** `pore.py:build` adds the continuum model `pore` and walks `charge_case` to the charge with its run
record, as `states.py:_charge_map` does.
