# WP8.27 — Continuum and Physics, a second pass

**Status: delivered, 21 December 2026.** Drafted on 21 December 2026 at `a2c71d6` and finished on 21 December 2026 at
`f326ba4` by Opus 5.5 at xhigh, to save Fable's quota, the drafting helper resumed with the author's answers. Reviewed on 21 December
2026 at `3a74bfa`, its five findings fixed by Opus 5.5 at high ([the review](../../code_reviews/wp8.27.md)); built by
Opus 5.5 at high. Lanes: serial, by the author (D15). Inherits the Phase 8 plan's entry, [the audit's ledger](audit-ledger.md)'s lines 2-4,
4.3-1, 4.3-5, 4.3-6, 4.3-8, 4.3-9 and 4.4-1 to 4.4-10, [WP8.06](wp8.06-physics.md), [WP8.07](wp8.07-continuum.md),
[WP8.21](wp8.21-the-shared-views-second-pass.md), [WP8.22](wp8.22-undo-and-redo.md),
[WP8.23](wp8.23-the-plugin-interface-opened.md) and [WP8.26](wp8.26-mesos-outline-editor-and-charge-probe.md).

**Delivered.** Continuum's *Mesh quality* opens under the mesh, SICN and gamma whatever the colouring, a bar picking
its elements; *Worst elements* lists the ten of least min(SICN, gamma) (`mesh.quality.worst_elements`), each one
*Zoom to* away, and *Edges* hides the cells' edges. Region gains the grip *Membrane centre*, *Zoom to* › *Whole
region* and *Pore*, and a picked domain's values first; *Mesh parts* is one table, and `gmsh` is held where its extra
is absent, unimported (CON-10). Physics' Electrolyte chooses, adds or clones a parameter set and edits the project's
own as text, each save a step of the history (RUL-8.27-2; WB-130); a section the model reads none of folds under one
sentence (RUL-8.27-3; WB-131); the wall factor is drawn alone (PHY-10); a click on Conditions opens its value; and an
untested term is marked unverified (FR-45). A form one of whose labels would be cut beside its box stands them all
above. VER-118 (a) to (p) is new; the ledger's sixteen lines and REV-8.30-2 and REV-8.14-2 are fixed.
[The measures](../../design/audit/wp8.27.json) meet K1 to K4, K11 and the cut mark; round 1's cards are acted on
([the record](../../design/reviews/2026-12-21-continuum-physics.md)). Open: REV-8.26-3's chore (RUL-p801-5).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.27 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Continuum's Mesh shows its quality under the mesh whatever the colouring; a bar picks its
elements, the ten worst elements are each one Zoom to away, and a switch hides the mesh's edges. Region
gains a grip for the membrane's centre, Zoom to the whole region, grips that say what they set, and a picked
domain's values under its name. Mesh's part sizes become one table, and the mesher says whether Gmsh is
installed. In Physics you choose the electrolyte's parameter file, add your
own, or clone one into the project and edit its text there, as you chose, with a summary of its values and two
presets. Controls the model does not read fold away under one sentence, as you chose, and the chart is never blank.
The wall factor is drawn before a concentration is typed; a click on Conditions opens the value it sets; Variable
names survive an unrelated problem; a range may have one end; each tab keeps its own picks; and an untested term is
marked unverified.

**Cost.** About 2 sessions, 6 to 12 agent hours, and about 3 more times you act: this plan's merge, the digest's
marks and the package's merge. Nothing new is installed.

**What could go wrong.** The parameter file is edited by hand in a narrow box; a mistake shows as you leave it,
and the file stays as it was. The form's layout changes as you switch models. The plan is long, as you ruled.

**Your call.** Merge this plan's pull request to approve it, or name the decision to change. *Recommendation:*
merge; your three choices are in.

## Execution brief

**Scope.** The entry; the ledger's lines 2-4, 4.3-1, 4.3-5, 4.3-6, 4.3-8, 4.3-9 and 4.4-1 to 4.4-10 (4.3-2 and
4.3-3 are WP8.15's); REV-8.30-2, owned by Continuum's next change; REV-8.14-2, owned by the next change of
`web/src/frame/Form.tsx` (D8); criteria 8 and 18 for the numbers this package shows and adds. **Depends on** nothing
unmerged. **Pointers:** FR-10, FR-16, FR-39, FR-45; PHY-10; CON-10; QR-12, QR-13, QR-16; §5.3.1's NOTE on a model's
exposed values; ADR-004's NOTE on the front end rebuilt; WB-41, WB-42, WB-87, WB-88, WB-106, WB-107; RUL-P8.4-1,
RUL-P8.4-8, RUL-P8.4-12; RUL-6.17-2; RUL-8.07-1; RUL-8.22-4. **Amended with the plan:** VER-118, new, with Appendix
A's rows; WB-130 and WB-131, new; [the ruling record](../../../specification/history/wp8.27-continuum-and-physics-a-second-pass.md)
(RUL-8.27-1 to RUL-8.27-3) and RUL-8.22-4's pointer. **Amended with their items:** WB-87 and VER-105 (e) (item 2),
WB-107's input files (item 4), §5.3.1's NOTE, VER-111 (b) and WB-107's range (item 5).

### Decisions

Fifteen rows: the entry lists sixteen of the audit's findings across two suites, each needing its own choice; the
plan stands over its word caps by their count, as ruled (D1).

| Decision | Choice | Why/source |
|---|---|---|
| D1. Scope and size | One package, as entered; the plan keeps its fifteen decisions over its word caps, no check left out to meet them | The entry; RUL-P8.4-1, RUL-P8.4-11; ruled by the author (RUL-8.27-1) |
| D2. Mesh quality | *Mesh quality* opens under *Mesh* (`beside: "down"`). Its histogram draws SICN and gamma whatever the colouring, the floor ruled. Each bar is a marker at its centre that picks, keyed `<measure>:<low>,<high>`, through the write `continuum/band`, and outlines that bar's elements on the map in any colouring; the band holds its measure. The form's band rows list the colouring's measure, SICN under *Material*, as the probe reads it | Ledger 4.3-1; a click on a step series reaches its nearest edge, not the bar; decided by the plan |
| D3. Worst elements and the edges | `mesh/quality.py:worst_elements(sicn, gamma, n=10)`, new: the n elements of least min(SICN, gamma), ties by index. Mesh's form lists them under *Worst elements* (element, SICN, gamma, and r and z of its centroid); a row picked outlines that element on the map, and a bar picked clears it. The map's *Zoom to* lists each, its window centred on the centroid with a half-side of three times the element's longest edge, at least 0.5 nm. A check *Edges* on the map's strip draws or hides the cells' edges, held as the colouring is, on by default | Ledger 4.3-1; the gate checks each measure apart (QR-12), so an element is as bad as its lesser one; WP8.26's places; criteria 8 and 18; decided by the plan |
| D4. Region's grips, places and picked domain | A grip *Membrane centre* stands at z = 0, the membrane's mid-plane in the region's frame, spanning the membrane as the faces do; a move by δ writes `centre_z_nm + δ` to 0.01 nm, and the region rebuilt keeps the membrane at z = 0, the outline moved by −δ. An idealised pore holds the value and has no such grip. A grip's text names its place and the value it sets ("Cis face at z = 1.40 nm: thickness 2.80 nm"), the readout while dragging its place alone, the map's *Handles* fields "<grip>, z". Region's *Zoom to* lists *Whole region* and *Pore*. A picked domain's values stand first in a section titled with its name, the rest under *Other values* | Ledger 4.3-5; the entry ends WB-87's "membrane centre … typed-only" (RUL-P8.4-1); stage 5's frame (§5.3.1's NOTE); QR-13; decided by the plan |
| D5. Mesh's parts, the mesher and the words | *Mesh parts* is one table with one header row, *Domains*, *Boundaries* and *Global* its folding groups. The mesher's choice `gmsh` is held with "Not installed. Install the gmsh extra." where `importlib.util.find_spec("gmsh")` finds none, which imports nothing. *Built over* reads *Molecular model*, its help "The molecular model this model is built over outside a study. A study names its own." A Tier 1 test lists each criterion stages 5 and 6 raise, read from their modules, the pore shapes' included, and asserts that `CHECKS` words each and that each of its stage-5 and stage-6 entries names one raised | Ledger 4.3-6, 4.3-8, 4.3-9; RUL-P8.4-8 (WB-106); CON-10, VER-55; REV-8.30-2; decided by the plan |
| D6. The parameter set chosen and cloned | *Parameter set* lists the shipped sets and each `inputs/*.yaml` that loads as a correction file, by its stem. *From this computer…* copies a file into `inputs/` and chooses it; *Clone* copies the chosen set to `inputs/<stem>-copy.yaml` (`-copy-2` and on where taken), its `name:` that stem, and chooses it. A change of set moves each correction whose model names the earlier set to the new one in the same write, so the base values and the fits come from one file; a correction's *Model* lists `none`, the shipped sets and the project's own | Ledger 4.4-2; a correction named by a path reads that file's fits, so a clone with its corrections left on the shipped name would mix two files; decided by the plan |
| D7. The parameter set edited | Where the set is the project's own, its whole text stands in a fixed-width box *Text* under *Parameter set*; leaving the box saves it, as every field is saved: `materials.corrections.parse_corrections` checks the text and it is written whole, or refused with the reader's words and the file left. Each save is one step of the history, which tracks each `inputs/*.yaml` that loads as a correction file, D6's list; every other input, a saved outline edit or a profile, stays untracked (RUL-8.22-4), and a file absent before a write stays through its undo | Ledger 4.4-2; WB-130; RUL-8.22-4 narrowed; ruled by the author (RUL-8.27-2) |
| D8. Muting | A section every field of which the model leaves unread opens folded, a correction's leaf counting as unread where its `model` is, so Steric flux's diameters fold with its model under `pnp-ns` (`FormSection.folds` and `folded`, new, plugin interface version 0), its title a button and its one note shown while folded, "<model> reads none of these values. Choose another model in Equations."; unfolded, its controls stand disabled, each field's reason for a reader alone. A correction's *Bulk* and *Wall* beside `none` are drawn off and held. The chart draws the set's curves of a correction not applied, its model `none` or unread, faded (`chart.Series.muted`, new) and named "<property>, not applied". The change of `Form.tsx` takes REV-8.14-2 | Ledger 2-4, 4.4-4; WB-131; REV-249's mark stays WP8.17's; ruled by the author (RUL-8.27-3) |
| D9. The set summarised, and presets | A folding table *Parameter set* under *Electrolyte* gives, from the chosen file, each species' z, D⁰, μ⁰ and steric diameter; the solvent's η⁰, ρ⁰, ε_r⁰ and water's diameter; the temperature, the fitted range and the set's solid permittivities, each through the user's figures. *All corrections* sets each correction the model reads to the set with both parts on, and steric flux to `borukhov`; *No corrections* sets each to `none`; each is one write and one step, held where the model reads no correction | Ledger 4.4-3; the audit's two presets; decided by the plan |
| D10. The wall factor | The lower graph draws, for each correction with a wall part in force, f^w(d) alone, from the correction built with its concentration part off, whether or not a concentration is typed; curves equal at every sample are drawn once, their names joined; a curve 1 at every sample is left out; its axis is the wall factor. The upper graph keeps each factor against the driver, ruled at the operating value where one is typed. `plot/data.py:CorrectionCurves.wall_factor`, new; stage 8's figure keeps its product | Ledger 4.4-5; PHY-10 writes X = X⁰ f^c f^w, so f^w reads no concentration; criterion 18; settled by RUL-P8.4-12 |
| D11. A click on Conditions | Conditions' domains pick as `solid:<name>`, apart from the boundary `membrane`. A pick of a part that has a value answers `{item, field}`, and the map shows that field (`app:show-field`): cis and trans the bias, the grounded one the ground; the pore wall the wall charge beside an idealised pore, else the walls' ion flux; the membrane's faces the walls' slip; a solid its permittivity, its row pressed; the axis, an interface and the electrolyte none. A map's pick answering `{item, field}` is plugin interface version 0 | Ledger 4.4-6; WB-42; the entry ends the design document's "ignores clicks inside domain interiors" (REV-255; RUL-P8.4-1); decided by the plan |
| D12. Variable names | The fields are read from the shown case resolved; where its names table refuses it, from it resolved without the table, as the form reads them; where it does not resolve, from the model built from its own block at the chart's stand-in salt with its own switches. The view gains *Unit*, and a vector's row names its components `<name>_r, <name>_z`; its note says why the study cannot run, above the rows | Ledger 4.4-7; the audit; decided by the plan |
| D13. Physics' smaller items | "The study uses this model." goes; the preview's and the no-study notes stay. In *Exposing* an end typed alone is written alone, `range: [low, null]` or `[null, high]`, the open end the field's schema bound or none (§5.3.1's NOTE amended), so the range's holder goes; each unit is its field's symbol through `io.variables.unit_symbol` in place of `served.UNITS`. *Shown in*, the pick and *Show mesh* are held per browser tab: the page sends its tab's id, kept in its session storage, with each read and write, and `Context.tab`, plugin interface version 0, carries it | Ledger 4.4-8 to 4.4-10; K5's state per tab (VER-102); decided by the plan |
| D14. Unverified terms | `scenes.EquationBlock.unverified`, new: the names of the block's terms, its host and the parts joined to it, whose `KernelTerm.verified_by` is empty; the equations view draws *Unverified* beside the block's title, its text "No analytic case verifies <names>." A term in force with no display record and no case is listed under *Terms not verified*. Every shipped term states its case, so the tests register a variant | Ledger 4.4-1; FR-45 and §5.5's NOTE ("beside the displayed equations"); `docs/design/kernel.md`; settled by FR-45 (RUL-6.17-2) |
| D15. Lanes | Serial: the items run in order on the main session | Asked at the plan's start; ruled by the author (RUL-p722-1) |

### Grounding

Facts at `a2c71d6`, which `f326ba4` leaves as they were.

**D1.**

- `audit-ledger.md` holds lines 2-4, 4.3-1, 4.3-5, 4.3-6, 4.3-8, 4.3-9 and 4.4-1 to 4.4-10 open for WP8.27; 4.3-2 and
  4.3-3 are WP8.15's. `docs/project/review/REV-8.30-2.md` is owned by "the Continuum suite's next change", and
  `REV-8.14-2.md` by "the package that next changes `web/src/frame/Form.tsx`".

**D2, D3.**

- `web/plugins/continuum/index.ts:VIEWS` opens Mesh's map and the `views:plot` *Mesh quality* with no `beside`, so the
  plot is a tab of the map's area; it is typed `{ kind; read; title? }`, and `views()` builds each `ViewRef` from `kind`
  and `subject` alone, where `meso/index.ts:views` forwards a `beside`; `frame/commands.ts:openViews` splits a view named `beside: "down"` under the first
  where the dock holds one area at least `BESIDE_MIN_PX` (640) wide.
- `gui/web/plane.py:quality_chart(model, colour)` draws an empty panel and a note under `material`; `mesh_quality`
  gives the stored mesh's per-element SICN or gamma; `mesh/quality.py:quality_histogram` counts ten bars of `in_band`
  over [0, 1], the last closed above.
- `ContinuumSide._band` holds `(low, high)` by project and model from the form's action `band:<low>,<high>`, written
  through `set`; `plane.py:_mesh_layer` outlines the band's elements only where the colouring is a quality, from that
  quality. `_Form.elements` lists the colouring's bars; `continuum.py:_probe_mark` reads SICN under *Material*.
- `scenes.plot(chart, picks=, pick=, context=)` sends a clicked point's key to `writes.pick` with `context`
  (`views/plot/view.ts:pickAt`), the plot's `hovermode` `closest`; a step series' points are its bars' edges;
  `chart.Series(joined=False, marks=True)` draws markers alone.
- `plot/data.py:MeshElements` holds `vertices_m`, `triangles`, `sicn` and `gamma`; no function ranks the n worst
  elements (`QualityReport.worst_sicn_element` gives one).
- `scenes.MapHead.places` and `from_plane(places=)` (WP8.26) list *Zoom to*. `MapHead.choosers` with `Chooser.checked`
  draws checks on a map's strip (`views/map/view.ts`, `chooser.draw`), each pressed sent to its `write`;
  `from_plane` takes no choosers.
- `views/map/draw.ts`'s `cells` layer calls `setEdgeVisibility(!layer.outlined)` on its actor; `vtkProperty`'s
  `edgeVisibility` is a plain setter (Context7, `/kitware/vtk-js`).

**D4.**

- `plane.py:region_handles` gives the faces `thickness:cis` and `thickness:trans` at ±t/2, `reservoir` and an idealised
  pore's `pore`, leaving out a held path; `handle_value` rounds to `HANDLE_DECIMALS` (2) and gives 2|z| for a face.
  `gui/web/continuum.py:IDEALISED_FIXED` holds `geometry.membrane.centre_z_nm` beside an idealised pore.
- `plane.py:_model_loop` and `region_preview` draw in the region's frame, the outline moved by −`centre_z_nm`
  (stage 5's `z ← z − centre_z_nm`), so the membrane stands at z = 0.
- `continuum.py:_handle_mark`'s text is the field's label and value, 2|at| for a face; `views/map/view.ts` says
  "<label>: z = <place>" while dragging and labels the *Handles* fields "<label> at z".
- `ContinuumSide.region` passes no places; `plane.py:FRAMED` frames a built region on the pore, so the reservoir's
  grip at r = 250 nm opens out of view.
- `_Form._region` puts `DOMAIN_FIELDS[picked]` first in one untitled section. WB-87 keeps "membrane centre and
  ion-exclusion offset remain typed-only".

**D5.**

- `_Form.parts` builds three `FormTable`s, one per `GROUPS`; `forms.TableRow.group` (WP8.21) draws a folding header
  over each run of rows of one group.
- `_Form.field` builds a choice's `Choice`s from `options_at(path)`, `gmsh` and `netgen` for the mesher, none held;
  `Choice.held` draws a choice disabled with its reason. `mesh/meshers.py:GMSH_EXTRA` is `gmsh`;
  `gui/workbench/notebooks.py` and `gui/web/selftest.py` test an extra by `importlib.util.find_spec`.
- `_Form.head`'s field *Built over* has the help "The molecular model used outside a study."
- `gui/web/checks.py:CHECKS` words a refusal by its class and a `re.fullmatch` of its `criterion` (`said`), in blocks
  by stage: 1 and 4 (`SymmetryGateError`, `ContourGateError`), 5 (`RegionGateError`), 6 (`WallSizeGateError`,
  `MeshQualityError`) and 7. Stage 5's criteria are raised in `geometry/region.py`, `pore.py` and `shapes.py` ("pore
  shape faces", "pore shape outline", edge naming); stage 6's in `mesh/generate.py` by `criterion=` and
  `mesh/quality.py` by `gate=`, one a loop's name ("minimum SICN", "minimum gamma"); six are f-strings (`pore.py:234`,
  `region.py:669`, `882`, `897`, `shapes.py:508`, `517`). `geometry/contour.py` raises stage 4's. At `3a74bfa` each
  matches a pattern of its class.

**D6, D7.**

- `gui/web/screens.py`'s Electrolyte holds `electrolyte.parameters`; `options_at` offers `willems2020_nacl` alone
  (`core/paths.py:available_corrections`); a value ending `.yaml` is a path read beside the model's file
  (`correction_source`) and an input of the case (`io/case_paths.py:_input_leaves`), moved and exported with it.
- `pipeline/case.py:_switches` builds each correction's `CorrectionChoice` from its own `model`, a name or a path, and
  `materials/models.py:_resolve` reads a path's fits afresh; `Electrolyte.from_parameter_file` takes the base values
  from `electrolyte.parameters` alone.
- `core/paths.py:correction_identity` keys a path by its file's name, the content hash carrying the rest, so an
  edited set moves the stages that read it.
- `api/project/inputs.py:ProjectInputs.add` copies into `inputs/`, refusing a different file of the same name;
  `path_for(kind, target)` gives the path a model names it by.
- `materials/corrections.py:load_corrections` checks a file against `nanopnp/corrections/v0.5` through
  `yaml.safe_load`, which keeps no comment; `data/corrections/willems2020_nacl.yaml` is 176 lines, its sources and
  errata in comments.
- `gui/workbench/history.py:History.tracked` reads the results file and each item's, plugin item's and sweep's file,
  not `inputs/` (RUL-8.22-4), where `gui/geometry.py` saves an outline edit as `inputs/hand-edit-<digest>.yaml` and
  `charged-tube` holds `profile.yaml` (`validation/charged_tube.py`). `ProjectModels.set_values` writes several values as one checked write.
- `forms.FormField(kind="code", lines=)` (WP8.23) is a fixed-width box sent on leaving it (`Form.tsx:CodeControl`). A
  served `file` field's write takes `file`, an `Upload` (`MolecularSide.set`); `PhysicsSide.set` takes none.

**D8, D9.**

- `PhysicsModel.held` holds a leaf the declaration leaves `unread` with "<model> does not read this value. Choose
  another model in Equations."; `suites/physics.py:_Form.field` holds a part beside `none` with "The correction is
  none: no part of it applies." and draws its value, `True` by default.
- `declaration("pnp-ns").unread` holds each correction's three leaves, steric flux's `model` but not its diameters
  `a_ion_nm` and `a_water_nm` (`gui/web/physics.py:STERIC` lists all three), the driver and both wall-distance
  leaves; `pnp`'s holds density's and viscosity's and the flow's element orders; `epnp-ns`'s none.
- `Form.tsx:FormView` says a held reason once a form, a later field's for a reader alone, and counts no note;
  `forms.FormSection` has no fold, `FormTable` has `folds` and `folded`.
- `plane.py:electrolyte_chart` draws an empty panel from 0 to 2 with "Each correction is the none model, so each
  factor is 1." where `plot/data.py:correction_curves`, which skips each `none` model, gives no curve.
- `CorrectionDocument` holds `species` (`z`, `diffusivity.D0`, `mobility.mu0`, `steric_diameter_nm`), `solvent`
  (`water_steric_diameter_nm`, `viscosity.eta0`, `density.rho0`, `permittivity.eps_r0`), `temperature_K`,
  `concentration_validity_M` and `dielectrics`.
- `CorrectionSwitches.for_model` sets every correction to one model and steric flux to `borukhov`; every correction's
  model defaults to `none` and both parts to on (`schema_default`).

**D10.**

- `plot/data.py:correction_curves` evaluates `factor_vs_distance` as `model.evaluate(c, d)` at the operating driver,
  f^c(c) f^w(d); `electrolyte_chart` draws it only with a concentration, else a note. `plot/figures.py:materials_figure`
  and `tests/tier1/plot/test_figures.py` read `factor_vs_distance`.
- `materials/electrolyte.py:CorrectionChoice.build` passes `concentration` and `wall` to the registered builder;
  `FittedCorrection.evaluate` applies its wall form only where `use_wall`; `NoCorrection.evaluate` is 1.
- The shipped set's `ion_wall_function` serves both ions' diffusivity and mobility, so four of NaCl's wall curves are
  equal; viscosity has its own `fw`; density and permittivity have none.

**D11.**

- `plane.py:_role_lines` gives each boundary's line its role as its `pick`; `_region_layers` gives each domain its
  name, which `scenes._plane_layer` makes the region's `pick`, so the boundary `membrane` and the solid `membrane`
  share an id.
- `PhysicsSide._pick` drops an id outside `mesh/ingest.py:BOUNDARY_VOCABULARY` (`analyte`, `axis`, `cis`, `interface`,
  `membrane`, `membrane_outer`, `trans`, `wall`).
- `views/map/view.ts`'s `write` ignores a pick's answer. `frame/commands.ts:showField` shows the item's tool whose
  `paths` hold the path or its parent and focuses the field.
- `_Form._conditions` shows `wall_charge_C_m2` beside an idealised pore alone; `pipeline/checks.py:APPLIED_WALLS`
  applies `no_slip` and `no_flux`.

**D12.**

- `PhysicsSide.names` gives no row where `named_fields()`'s case is None, though `named_fields` gives the keys of a
  case its names table refuses; where `shown_case()` is None it gives none. `_Form._names` lists the keys it is given.
- `physics/registry.py:build_case_model(model, electrolyte, concentration_M, options)` builds a model;
  `PhysicsModel.own_electrolyte` resolves the model's own block at 1 M; `pipeline/case.py:_model_options` forms the
  options from a `CaseDocument`, filtered by `declaration(model).options`.
- `post/export.py:field_keys` counts a vector's components; `post/definitions.py:field_names` names them with `_r` and
  `_z`; `core/quantities.py:unit_of(key)` gives a key's unit.

**D13.**

- `PhysicsModel.status` gives "The study uses this model.", "A preview; the study does not change." or "No study:
  shown over its continuum model."
- `served.py:Exposing.write` holds an end typed alone until the other is typed, its `holder` registered as
  `<kind>:ends` by each side; `io/models.py:_range` refuses a range that is not two finite numbers, as §5.3.1's NOTE
  has it; `ExposedValue.low` and `high` may be None, and `served.range_text`, which Study reads too, words either
  missing.
- `served.py:UNITS` names five units, keyed `nanometre`, while `io/variables.py:field_unit` gives pint's `nanometer`,
  so a value in nm shows "nanometer"; `io.variables.unit_symbol` gives `nm` and `C/m²`.
- `PhysicsSide` holds `shown_in`, `picked` and `meshed` by project and model (WP8.06's D6). `gui/workbench/app.py`'s
  `read` and `_write` build `Context(project, look, host)` per request, naming no tab; `platform/state.ts` keeps a
  tab's state in `sessionStorage`; `platform/server.ts` reads with a bare `fetch` and writes with `Content-Type` alone.

**D14.**

- `physics/kernel.py:KernelTerm.verified_by` is empty where no case verifies a term; every shipped model's terms state
  one (`pipeline/checks.py:registered_terms`).
- `ModelDeclaration.terms` are the `display` records of `kernel_terms`; `physics/terms.py:written` gives each block's
  `declared` host and `joined` parts.
- `scenes.EquationBlock` holds `id`, `title`, `latex`, `defines` and `notes`; `suites/physics.py:_equations` reads no
  `verified_by`.
- `tests/tier1/pipeline/test_extensions.py`'s `isolated` fixture, `_declared()` and `_added(name, case)` register a
  variant whose added term states the case given.

**The tests' objects.**

- `tests/tier1/gui/test_gui_continuum_side.py` boots `charged-tube` (`booted`) and drives `ContinuumSide` through its
  `Bench`, whose `run` moves the queue to a build's end; `test_gui_physics_side.py` has its own `Bench`;
  `test_gui_history.py` gives `pore_bench`. The shared views' browser tests read the gallery plugin's scenes
  (`.claude/scripts/gui/gallery/gallery.py`). The suites' browser tests are `tests/gui/suites/test_gui_continuum.py`
  and `test_gui_physics.py`; the measures' states are `.claude/scripts/gui/continuum.states.json` and
  `physics.states.json`.

### Implementation details

**Item 1.** `worst_elements(sicn: np.ndarray, gamma: np.ndarray, n: int = 10) -> np.ndarray` returns
`np.lexsort((np.arange(m), np.minimum(sicn, gamma)))[:n]`. `CorrectionCurves.wall_factor: np.ndarray`, at
`distance_m`; `correction_curves(..., walls: Mapping[str, CorrectionModel] | None = None)` evaluates
`walls[name].evaluate(concentration_M, d_nm)`, and ones where `walls` is None. `case_curves` builds `walls` from
`electrolyte.switches`: for `viscosity`, `density` and `permittivity`, `replace(choice, concentration=False).build(kind)`;
for `diffusivity:<ion>` and `mobility:<ion>`, the same with the ion. `muted_curves(electrolyte, properties)`, new,
gives the curves of `CorrectionSwitches.for_model(electrolyte.parameter_file)` for the named properties.

**Item 2.** Band: `look["band"]` is `(measure, low, high)`; the form's action is `band:<measure>:<low>,<high>`; the
write `band(context, root, model, key, tool="mesh")` takes the plot's key; `look["element"]`, set by the action
`element:<index>`, outlines one element; each clears the other. `plane(..., band=, element=, edges=)`;
`_mesh_layer` outlines from the band's own measure and gives `"edges": edges`. `quality_chart(model)` draws two step
series and two marker series `bars-sicn` and `bars-gamma` at the bars' centres, with `picks` keyed as above.
`ContinuumSide.edges` and the write `edges` toggle; `mesh` passes `choosers` (`from_plane(choosers=)`, new) with
`{id: "edges", label: "Edges", value: "edges", choices: [{value: "edges", label: "Edges"}], write: "continuum/edges",
context: {root, model}, key: "key", checked: ["edges"] or []}`. Places: `worst-<k>`, labelled "Worst element <k>:
<element>", window `(r − h, r + h, z − h, z + h)` with `h = max(3 × longest edge, 0.5)` nm, r clipped at 0.
`region_handles` adds `Handle("centre", "Membrane centre", "z", 0.0, (edge(0.0), radius), CENTRE)`; `handle_value`
gives `round(centre + at_nm, 2)` for it, any sign. Labels: "Cis face", "Trans face", "Reservoir edge", "Pore wall".
Text: `f"{label} at {axis} = {look.text(at_nm, 'nm')}: {field label lower} {look.text(value, 'nm')}"`. Region's places:
`whole`, `(0, R, −R, R)`, and `pore`, the plane's `extent_nm`. `_Form._region`: the picked domain's
`DOMAIN_FIELDS` in a section titled `DOMAINS[picked]`, the rest in *Other values*. `_Form.parts`: one `FormTable`
`parts`, each row's `group` its `GROUPS` entry, `folds=True`. The `gmsh` choice's `held` when
`importlib.util.find_spec(GMSH_EXTRA) is None`. The REV-8.30-2 test reads by `ast` each call of `RegionGateError`,
`WallSizeGateError` or `MeshQualityError` in `geometry/*.py` and `mesh/*.py`, its `criterion=` or, for
`MeshQualityError`, `gate=`; an f-string stands with each placeholder `x`; `quality.py`'s `gate=name`, listed by hand as
"minimum SICN" and "minimum gamma", is asserted the one not written in place. Each criterion fullmatches a pattern of
`CHECKS`' entries of its class, and each entry of those three classes fullmatches one criterion; stages 1, 4 and 7
stay out.

**Item 4.** `parse_corrections(text: str, source: str) -> CorrectionDocument`, `load_corrections`' body over a
text. Electrolyte's first section, *Parameter set*: the choice (`electrolyte.parameters`, its choices the shipped
names and each own set's `path_for` path, labelled by stem), the file field `parameters-file` (`accepts=[".yaml"]`),
the action `clone`, and for an own set the field `parameters-text` (`kind="code"`, `lines=24`). `PhysicsSide.set`
gains `file`. A write of `electrolyte.parameters`, a file or `clone` calls `set_values` with the set and each
correction model equal to the earlier set's name or path. The clone replaces the first line matching `^name: ` with
`name: <stem>` and writes `inputs/<stem>.yaml` by `io.store.atomic_write_bytes`. `materials.corrections.own_sets(folder) -> list[Path]`,
new: each `*.yaml` there that `load_corrections` reads, sorted; the choice lists them and `History.tracked` adds them
alone, so an outline edit or a profile stays untracked; `step_of` leaves out a file under `inputs/` absent before the write. Summary: a `FormTable`
`parameter-set`, `folds=True`, `folded=True`, rows per species and one each for the solvent, the temperature, the
range and the solids. Presets: actions `preset:all` and `preset:none` on the Corrections section. Muting:
`FormSection.folds`, `folded`; `PhysicsModel.unread(path) -> bool`, true where the declaration leaves `path` unread or, under
`electrolyte.corrections.<p>.`, its `model`, which `held` and `unread_section(paths) -> bool` read (the declaration
unchanged, as the pipeline's checks read it); `chart.Series.muted: bool`, drawn at
0.35 opacity, its key's label as named; `electrolyte_chart(electrolyte, concentration_M, *, unread=frozenset())`.

**Item 5.** Pick ids: Conditions' domains carry `"pick": f"solid:{name}"`, which `scenes._plane_layer` prefers over
`domain`. `PhysicsSide._pick` keeps `solid:<name>` where `name` is a solid of `model.solids()`, and returns
`{"item": f"physics/{name}", "field": <path>}` or None. Names: the fallback builds
`build_case_model(name, own_electrolyte, STAND_IN_M, {record.name: bool(model.shown(record.path)) for record in
SWITCHES if record.name in declaration(name).options})`. Ranges: `_range` takes `[number, null]` and `[null, number]`;
`set_exposed(span=(low, None))` writes `[low, null]`; `Exposing` writes each end at once and drops `ends` and
`holder`, and the three sides their `<kind>:ends` holds. `Context.tab: str = ""`; `app.py` reads the header
`X-Nanopnp-Tab`. `EquationBlock.unverified: list[str] = []`; `scenes.equations(..., unverified=)` by block id.

**Item 7.** `platform/server.ts` adds `X-Nanopnp-Tab` to every request, its id `crypto.randomUUID()` kept in
`sessionStorage` under `nanopnp/workbench/tab`. `Form.tsx`: a folding section draws its title as a button with
`aria-expanded`, its notes always, the rest unfolded only; a reason a note of the section says is for a reader alone.
REV-8.14-2: keep a field's refusal until its `value` differs from the value it was refused at. Map: a pick's answer
with `item` and `field` runs `app:show-field`; `cells` layers read `edges`. Plot: `muted` series at 0.35 opacity.
Equations view: a span *Unverified*, tone `warning`, its `title` and accessible name the sentence.

> **Outcome — REV-8.14-2's cause.** Traced in the page, the late read was not of the same value: VER-104 (b) typed
> `-2` while the form still showed the protein's earlier 20 (already marked changed), so the read bringing the 4 just
> written reset the box and the refusal, and in a few runs it landed between the fill and Enter, so nothing was sent.
> `FieldRow` keeps a refusal until the value's JSON text differs from the one it was refused at, and also over the
> read of the field's own last write taken before it; `TypedControl` keeps its text while the text is unsent, while
> its commit is out, and while that commit's refusal stands. VER-104 (b) drops `quiet(page)` here, in item 7, and
> asserts that the refusal and `-2` still stand once the reads settle: 24 of 24 runs passed, against 6 of 8 failing
> before.

**Item 8.** `VIEWS`' element type gains `beside?: "right" | "down" | "tab"`, `VIEWS.mesh[1]` takes `beside: "down"`,
and `views()` spreads `...(view.beside ? { beside: view.beside } : {})` into each `ViewRef`, as `meso/index.ts` does.

> **Outcome — two faults the browser found.** The centre's grip stands at z = 0 whatever the centre, yet the map
> stepped a grip from its last step's place, so two arrow presses wrote the centre plus 0.03 nm: `HandleMark.relative`,
> new (plugin interface version 0), marks the centre's grip, and the map steps a relative grip from its drawn place.
> *Zoom to* fitted the window to the plot as it stood, and the readout's new line then shrank the plot under the
> half-height mesh map, cropping 6 % of the window: the map keeps the place's window while the camera is its fit, and
> a resize fits it again. VER-105 (d) and (e) press and click clear of the centre's grip, which ends on the
> reservoir's edge at z = 0 and spans the membrane's middle.

### Work items

- [x] 1. The library's numbers (D3, D10): `mesh/quality.py`, `plot/data.py`; done when
  `tests/tier1/mesh/test_mesh_quality.py` and `tests/tier1/plot/test_figures.py` pass. **Executor:** main
- [x] 2. Continuum on the server (D2 to D5): `suites/continuum.py`, `gui/web/plane.py`, `gui/workbench/scenes.py`
  (`from_plane(choosers=)`, the cells layer's `edges`), `web/src/scenes.d.ts`; WB-87 amended for the centre's grip,
  VER-105 (e) to say the picked domain's own section; done when `tests/tier1/gui/test_gui_continuum_side.py` passes.
  **Executor:** main
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. Electrolyte on the server (D6 to D10): `materials/corrections.py`, `suites/physics.py`,
  `gui/web/physics.py`, `gui/web/plane.py:electrolyte_chart`, `gui/web/chart.py`, `gui/workbench/forms.py`,
  `gui/workbench/history.py`; WB-107's sentence on input files; done when `tests/tier1/gui/test_gui_physics_side.py`
  and `tests/tier1/gui/test_gui_history.py` pass. **Executor:** main
- [x] 5. Physics' rest on the server (D11 to D14): `suites/physics.py`, `gui/web/plane.py`, `suites/served.py`,
  `suites/continuum.py` and `suites/molecular.py` (their holders), `io/models.py`, `api/project/models.py`,
  `gui/workbench/interface.py`, `gui/workbench/app.py`, `scenes.py`; §5.3.1's NOTE for a range with one end, VER-111
  (b) and WB-107 without the range's held end; done when `tests/tier1/gui/test_gui_physics_side.py`,
  `tests/tier1/gui/test_gui_plugin_side.py`, `tests/tier1/api/test_models.py` and `tests/tier1/gui/test_gui_history.py` pass. **Executor:** main
- [x] 6. Compaction checkpoint. **Executor:** main
- [x] 7. The host and the shared views (D3, D8, D10, D11, D13, D14; REV-8.14-2): `web/src/frame/Form.tsx`,
  `web/src/platform/server.ts`, `web/src/workbench-api.d.ts`, `web/plugins/views/{map/view,map/draw,plot/view,equations/view}.ts`,
  `.claude/scripts/gui/gallery/gallery.py`'s muted series, picking field and unverified block; done when, `ci`,
  `tests/gui/views/test_gui_views_map.py` and `tests/gui/views/test_gui_views_others.py` pass. **Executor:** main
- [x] 8. The two suites in the browser (D2 to D14): `web/plugins/continuum/index.ts`; VER-104 (b) drops its
  `quiet(page)` (REV-8.14-2); done when, `ci`, `tests/gui/suites/test_gui_continuum.py` and
  `tests/gui/suites/test_gui_physics.py` pass. **Executor:** main
- [x] 9. Compaction checkpoint. **Executor:** main
- [x] 10. The measures: states `mesh-quality`, `region-places`, `electrolyte-own`, `electrolyte-folded` and
  `conditions-solid` in `.claude/scripts/gui/continuum.states.json` and `physics.states.json`; a `RUN`, a miss fixed or put to the author (RUL-P7.1-8); done when
  `docs/design/audit/wp8.27.json` holds K1 to K4 and K11 and the land's push gate passes. **Executor:** main
- [x] 11. Records: the ledger's lines; the design document's Region, Mesh, Electrolyte, Conditions and Variable names
  rows; `changelog.d/wp8.27.md`; `docs/guide/workbench.md` and `docs/guide/plugins.md` (`FormSection.folds`, a pick's
  `{item, field}`, `Context.tab`, `EquationBlock.unverified`, `Series.muted`, `from_plane(choosers=)`); `knowledge/07-software-stack/the-continuum-suite-in-the-rebuilt-workbench.md` (REV-8.30-2's tag) and
  `the-physics-suite-served-to-the-rebuilt-workbench.md`; REV-8.30-2 and REV-8.14-2 fixed; `current.md`; done when the code and
  review say so. **Executor:** main
  > **Outcome — the ledger's sixteen lines fixed; the design document's Region, Mesh, Equations, Electrolyte,
  > Conditions and Variable names rows; the changelog's fragment, the two knowledge notes and their log note; the
  > workbench and plugins guides; REV-8.30-2 and REV-8.14-2 fixed; `current.md` moved to the digest.** The
  > workbench guide's undo section no longer lists a range typed at one end among held values, which item 5 made a
  > write; the plugins guide and the changelog also name `HandleMark.relative`, item 8's; `np-gui/render.md` names
  > `shoot.cjs`'s `{select, value}` step and the tab its `{write}` sends, item 10's.
- [x] 12. The digest (`/np-gui publish`); done when its marks are collected. **Executor:** main
  > **Outcome — round 1 collected and acted on ([the record](../../design/reviews/2026-12-21-continuum-physics.md)).**
  > Asked how a form makes room for a label longer than its column, the author chose "Labels above their boxes
  > (Recommended)": a form one of whose labels would be cut beside its box stands them all above (`useLabelsAbove`).
  > REV-8.26-3 holds the rule's chore after the merge (RUL-p801-5).

> **Outcome — the package's review ([the report](../../code_reviews/wp8.27-2.md)).** The hunt's two leads were real
> and are fixed: a parameter set added or cloned from a missing or non-UTF-8 file is refused at the field (it was an
> HTTP 500), and a range with one open end is refused where the filled-in ends are not increasing (§5.3.1's note says
> so). Three smaller faults were fixed, and three tests outside the test scope were dropped. Two doubts are left to the
> author: REV-8.27-1 (a duplicated tab shares its original's state) and REV-8.27-2 (the own sets are read at every
> snapshot). Measured cost: not measured, the worktree kept no log.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/mesh/test_mesh_quality.py` | 1 | VER-118 (a); criterion 18 | Made-up arrays with a tie at the least quality, against `np.argsort` of the least of each pair with indices as the tie-break; n above the count | Exact |
| `tests/tier1/plot/test_figures.py` | 1 | VER-118 (b); criterion 18 | `Electrolyte.from_parameter_file("willems2020_nacl")`: each wall factor against the closed forms, at 0.15 and 2 M; a choice with `wall=False` gives 1; `factor_vs_driver` as `test_correction_curve_follows_the_declared_driver` has it | 10⁻¹² relative; bit for bit between drivers |
| `tests/tier1/gui/test_gui_continuum_side.py` | 1 | VER-118 (c) to (f); VER-105 (e); criterion 8 | `Bench` on `charged-tube` built to its mesh: (c) both series against `quality_histogram` under each of the three colourings, a bar's key outlining `in_band`'s elements, rows and places against `worst_elements`, a row's element outlined alone until a bar is picked; (d) the centre's grip by `Bench.handle`, the file and the rebuilt region's faces, each text, the two places, the picked section; (e) the parts table's groups, `find_spec` patched to None, and `gmsh` absent from `sys.modules` after `pane`, dropped from it first by `monkeypatch.delitem(sys.modules, "gmsh", raising=False)` so a test the worker ran before leaves no trace; (f) the criteria read from the modules as item 2 says against `CHECKS`' patterns of their class, and each stage-5 and stage-6 entry against them | Exact; 10⁻¹² for the qualities |
| `tests/tier1/gui/test_gui_physics_side.py` | 1 | VER-118 (g) to (m) | Its `Bench`: (g) a clone's file against its source but its `name:` line, the model's and the corrections' values, one step undone, the copy left; a text written then undone byte for byte; a refused text leaving the file; (h) the summary's cells against the document through `look.text`, each preset's values and its hold under `pnp`; (i) under `pnp-ns` exactly *Corrections*, *Steric flux* and *Wall distance* folded, each with its one note, *Parameter set* and *Electrolyte* open, and the diameters held; Equations' partly read section open under `pnp`, a part beside `none` off and held, the chart's muted series, the wall graph's one ion curve and no density or permittivity curve; (j) each pick's answer and pressed row, `solid:membrane` against `membrane`; (k) names where the shown study's file holds a value the schema refuses at a continuum path; (l) a range written with one end and read back, each unit, two `Context.tab`s holding two picks, studies and meshes; (m) a variant from `test_extensions.py`'s `_declared` and `_added(..., case="")` under `isolated`, its block's `unverified`, and none on the shipped models | Exact; the files byte for byte |
| `tests/tier1/gui/test_gui_plugin_side.py` | 1 | VER-118 (l) | Its `served` probe plugin gains a read and a write answering `context.tab`: a read, a JSON write and a multipart write (as `take`'s), each sent with `X-Nanopnp-Tab`, answer that id; one sent without answers the empty tab | Exact |
| `tests/tier1/api/test_models.py` | 1 | VER-118 (l) | A model file with `range: [0.1, null]` read back: `low` 0.1, `high` the field's schema bound | Exact |
| `tests/tier1/gui/test_gui_history.py` | 1 | VER-111 (a), (b) | `bench` (the pore's project holds no physics model, item 4 found): an own set's text written then undone and redone byte for byte; a cloned copy staying through its undo; a saved outline edit's file in `inputs/` left out of `tracked`, its change no step; the range's held end gone from (b) | Byte for byte |
| `tests/gui/views/test_gui_views_others.py`, `test_gui_views_map.py` | `gui` | VER-118 (p) | The gallery's plot with a muted series, its trace's opacity and key; a map pick answering a field focused; an equations block's mark and its accessible name | Exact |
| `tests/gui/suites/test_gui_continuum.py`, `test_gui_physics.py` | `gui` | VER-118 (n), (o); VER-104 (b); VER-105 (e) | `charged-tube`, by keys alone where they reach: (n) and (o) as VER-118 states them; VER-104 (b) without `quiet(page)`; VER-105 (e)'s picked domain in its own section | Exact |

Each test name states its silent failure, and each assertion stands alone. The kept script
`render_workbench.py --kit` measures K1 to K4 and K11 on item 10's states.

### Out of scope

- A mark on the mesh sending every triangle again, and vtk.js objects left undeleted (ledger 4.3-2, 4.3-3): WP8.15.
- Chips that switch a term on Equations: WP8.18. REV-249's mark of a new model: WP8.17.
- Continuum's and Meso's shown state per browser tab: the author's, should it be wanted; the ledger names Physics' alone.
- Stage 8's figure drawing the wall factor alone: not asked.

### Open questions

None.
