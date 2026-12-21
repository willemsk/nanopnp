# WP8.27 — Continuum and Physics, a second pass

**Status: drafted, not started; awaiting the author's three rulings (D1, D7, D8).** Drafted on 21 December 2026 at
`a2c71d6` by Opus 5.5 at xhigh, to save Fable's quota. Lanes: serial, by the author. Inherits the Phase 8 plan's
entry, [the audit's ledger](audit-ledger.md)'s lines 2-4, 4.3-1, 4.3-5, 4.3-6, 4.3-8, 4.3-9 and 4.4-1 to 4.4-10,
[WP8.06](wp8.06-physics.md), [WP8.07](wp8.07-continuum.md), [WP8.21](wp8.21-the-shared-views-second-pass.md),
[WP8.22](wp8.22-undo-and-redo.md), [WP8.23](wp8.23-the-plugin-interface-opened.md) and
[WP8.26](wp8.26-mesos-outline-editor-and-charge-probe.md).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.27 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

> The draft holds the scope, the decisions and the grounding. The In brief, the work items, the verification, the
> out-of-scope list and the open questions are written once the author has ruled D1, D7 and D8
> ([the hand-off](wp8.27-handoff.md)).

## Execution brief

**Scope.** The entry; the ledger's lines 2-4, 4.3-1, 4.3-5, 4.3-6, 4.3-8, 4.3-9 and 4.4-1 to 4.4-10 (4.3-2 and
4.3-3 are WP8.15's); REV-8.30-2, owned by Continuum's next change; REV-8.14-2, owned by the next change of
`web/src/frame/Form.tsx` (D8); criteria 8 and 18 for the numbers this package shows and adds. **Depends on** nothing
unmerged. **Pointers:** FR-45; PHY-10; CON-10; QR-12, QR-13, QR-16; §5.3.1's NOTE on a model's exposed values; ADR-004's
NOTE on the front end rebuilt; WB-41, WB-42, WB-87, WB-88, WB-106; RUL-P8.4-1, RUL-P8.4-8, RUL-P8.4-12; RUL-6.17-2;
RUL-8.07-1; RUL-8.22-4. **Amended with their items:** WB-87 (D4), §5.3.1's NOTE (D13), VER-104 and VER-105 where an
item changes what they check, and the design document's Continuum and Physics rows.

### Decisions

Fifteen rows: the entry lists sixteen of the audit's findings across two suites, each needing its own choice; D1 asks whether the
plan may stand over its word caps.

| Decision | Choice | Why/source |
|---|---|---|
| D1. Scope and size | *Recommended:* one package, as entered, the plan over its word caps with no check left out. *Offered:* Physics' half as a package of its own | The entry; RUL-P8.4-1, RUL-P8.4-11; RUL-8.26-1's precedent; the author's, asked as question 1 |
| D2. Mesh quality | *Mesh quality* opens under *Mesh* (`beside: "down"`). Its histogram draws SICN and gamma whatever the colouring, the floor ruled. Each bar is a marker at its centre that picks, keyed `<measure>:<low>,<high>`, through the write `continuum/band`, and outlines that bar's elements on the map in any colouring; the band holds its measure. The form's band rows list the colouring's measure, SICN under *Material*, as the probe reads it | Ledger 4.3-1; a click on a step series reaches its nearest edge, not the bar; decided by the plan |
| D3. Worst elements and the edges | `mesh/quality.py:worst_elements(sicn, gamma, n=10)`, new: the n elements of least min(SICN, gamma), ties by index. Mesh's form lists them under *Worst elements* (element, SICN, gamma, and r and z of its centroid); a row picked outlines that element on the map, and a bar picked clears it. The map's *Zoom to* lists each, its window centred on the centroid with a half-side of three times the element's longest edge, at least 0.5 nm. A check *Edges* on the map's strip draws or hides the cells' edges, held as the colouring is, on by default | Ledger 4.3-1; the gate checks each measure apart (QR-12), so an element is as bad as its lesser one; WP8.26's places; criteria 8 and 18; decided by the plan |
| D4. Region's grips, places and picked domain | A grip *Membrane centre* stands at z = 0, the membrane's mid-plane in the region's frame, spanning the membrane as the faces do; a move by δ writes `centre_z_nm + δ` to 0.01 nm, and the region rebuilt keeps the membrane at z = 0, the outline moved by −δ. An idealised pore holds the value and has no such grip. A grip's text names its place and the value it sets ("Cis face at z = 1.40 nm: thickness 2.80 nm"), the readout while dragging its place alone, the map's *Handles* fields "<grip>, z". Region's *Zoom to* lists *Whole region* and *Pore*. A picked domain's values stand first in a section titled with its name, the rest under *Other values* | Ledger 4.3-5; the entry ends WB-87's "membrane centre … typed-only" (RUL-P8.4-1); stage 5's frame (§5.3.1's NOTE); QR-13; decided by the plan |
| D5. Mesh's parts, the mesher and the words | *Mesh parts* is one table with one header row, *Domains*, *Boundaries* and *Global* its folding groups. The mesher's choice `gmsh` is held with "Not installed. Install the gmsh extra." where `importlib.util.find_spec("gmsh")` finds none, which imports nothing. *Built over* reads *Molecular model*, its help "The molecular model this model is built over outside a study. A study names its own." A Tier 1 test lists each criterion stages 5 and 6 raise, read from their modules, and asserts that `checks.said` words each and that each entry of `CHECKS` names one raised | Ledger 4.3-6, 4.3-8, 4.3-9; RUL-P8.4-8 (WB-106); CON-10, VER-55; REV-8.30-2; decided by the plan |
| D6. The parameter set chosen and cloned | *Parameter set* lists the shipped sets and each `inputs/*.yaml` that loads as a correction file, by its stem. *From this computer…* copies a file into `inputs/` and chooses it; *Clone* copies the chosen set to `inputs/<stem>-copy.yaml` (`-copy-2` and on where taken), its `name:` that stem, and chooses it. A change of set moves each correction whose model names the earlier set to the new one in the same write, so the base values and the fits come from one file; a correction's *Model* lists `none`, the shipped sets and the project's own | Ledger 4.4-2; a correction named by a path reads that file's fits, so a clone with its corrections left on the shipped name would mix two files; decided by the plan |
| D7. The parameter set edited | *Recommended:* the project's own set's whole text in a fixed-width box under *Parameter set*; *Save* checks it with the library's reader and writes it whole, refusing with the reader's words and the file unchanged; each save is one step of the history, which tracks the project's own sets in `inputs/` and still leaves a file a write added in place through its undo. *Offered:* its numbers typed in a table; or clone only, the text edited outside | Ledger 4.4-2; the shipped file's comments carry each number's source, which a text edit keeps; RUL-8.22-4 narrowed; the author's, asked as question 2 |
| D8. Muting | *Recommended:* muted in place: a control the model does not read stays where it stands, disabled; a section or table of which the model reads nothing says why once, at its head, and its fields' reasons are for a reader alone; a correction's *Bulk* and *Wall* beside `none` are drawn off; the chart draws the set's curves of a correction not applied faded and named "not applied", so no chart is a blank grid. *Offered:* such sections folded away; or hidden. The change of `Form.tsx` takes REV-8.14-2 | Ledger 2-4, 4.4-4; REV-249's mark stays WP8.17's; the author's, asked as question 3 |
| D9. The set summarised, and presets | A folding table *Parameter set* under *Electrolyte* gives, from the chosen file, each species' z, D⁰, μ⁰ and steric diameter; the solvent's η⁰, ρ⁰, ε_r⁰ and water's diameter; the temperature, the fitted range and the set's solid permittivities, each through the user's figures. *All corrections* sets each correction the model reads to the set with both parts on, and steric flux to `borukhov`; *No corrections* sets each to `none`; each is one write and one step, held where the model reads no correction | Ledger 4.4-3; the audit's two presets; decided by the plan |
| D10. The wall factor | The lower graph draws, for each correction with a wall part in force, f^w(d) alone, from the correction built with its concentration part off, whether or not a concentration is typed; curves equal at every sample are drawn once, their names joined; its axis is the wall factor. The upper graph keeps each factor against the driver, ruled at the operating value where one is typed. `plot/data.py:CorrectionCurves.wall_factor`, new; stage 8's figure keeps its product | Ledger 4.4-5; PHY-10 writes X = X⁰ f^c f^w, so f^w reads no concentration; criterion 18; settled by RUL-P8.4-12 |
| D11. A click on Conditions | Conditions' domains pick as `solid:<name>`, apart from the boundary `membrane`. A pick of a part that has a value answers `{item, field}`, and the map shows that field (`app:show-field`): cis and trans the bias, the grounded one the ground; the pore wall the wall charge beside an idealised pore, else the walls' ion flux; the membrane's faces the walls' slip; a solid its permittivity, its row pressed; the axis, an interface and the electrolyte none. A map's pick answering `{item, field}` is plugin interface version 0 | Ledger 4.4-6; WB-42; the entry ends the design document's "ignores clicks inside domain interiors" (REV-255; RUL-P8.4-1); decided by the plan |
| D12. Variable names | The fields are read from the shown case resolved; where its names table refuses it, from it resolved without the table, as the form reads them; where it does not resolve, from the model built from its own block at the chart's stand-in salt with its own options. The view gains *Unit*, and a vector's row names its components `<name>_r, <name>_z`; its note says why the study cannot run, above the rows | Ledger 4.4-7; the audit; decided by the plan |
| D13. Physics' smaller items | "The study uses this model." goes; the preview's and the no-study notes stay. In *Exposing* an end typed alone is written alone, `range: [low, null]` or `[null, high]`, the open end no limit (§5.3.1's NOTE amended); each unit is its field's symbol through `io.variables.unit_symbol` in place of `served.UNITS`. *Shown in*, the pick and *Show mesh* are held per browser tab: the page sends its tab's id, kept in its session storage, with each read and write, and `Context.tab`, plugin interface version 0, carries it | Ledger 4.4-8 to 4.4-10; K5's state per tab (VER-102); decided by the plan |
| D14. Unverified terms | `scenes.EquationBlock.unverified`, new: the names of the block's terms, its host and the parts joined to it, whose `KernelTerm.verified_by` is empty; the equations view draws *Unverified* beside the block's title, its text "No analytic case verifies <names>." A term in force with no display record and no case is listed under *Terms not verified*. Every shipped term states its case, so the tests register a variant | Ledger 4.4-1; FR-45 and §5.5's NOTE ("beside the displayed equations"); `docs/design/kernel.md`; settled by FR-45 (RUL-6.17-2) |
| D15. Lanes | Serial: the items run in order on the main session | Asked at the plan's start; ruled by the author (RUL-p722-1) |

### Grounding

Facts at `a2c71d6`.

**D1.**

- `audit-ledger.md` holds lines 2-4, 4.3-1, 4.3-5, 4.3-6, 4.3-8, 4.3-9 and 4.4-1 to 4.4-10 open for WP8.27; 4.3-2 and
  4.3-3 are WP8.15's. `docs/project/review/REV-8.30-2.md` is owned by "the Continuum suite's next change", and
  `REV-8.14-2.md` by "the package that next changes `web/src/frame/Form.tsx`".

**D2, D3.**

- `web/plugins/continuum/index.ts:VIEWS` opens Mesh's map and the `views:plot` *Mesh quality* with no `beside`, so the
  plot is a tab of the map's area; `frame/commands.ts:openViews` splits a view named `beside: "down"` under the first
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
- `plot/data.py:MeshElements` holds `vertices_m`, `triangles`, `sicn` and `gamma`; no function ranks the n worst elements
  (`QualityReport.worst_sicn_element` gives one).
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
- `gui/web/checks.py:CHECKS` words a refusal by its class and a pattern of its `criterion` (`said`);
  `geometry/region.py`, `geometry/contour.py`, `geometry/pore.py` and the mesh gates raise criteria as literals, one an
  f-string.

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
  not `inputs/` (RUL-8.22-4). `ProjectModels.set_values` writes several values as one checked write.
- `forms.FormField(kind="code", lines=)` (WP8.23) is a fixed-width box sent on leaving it (`Form.tsx:CodeControl`). A
  served `file` field's write takes `file`, an `Upload` (`MolecularSide.set`); `PhysicsSide.set` takes none.

**D8, D9.**

- `PhysicsModel.held` holds a leaf the declaration leaves `unread` with "<model> does not read this value. Choose
  another model in Equations."; `suites/physics.py:_Form.field` holds a part beside `none` with "The correction is
  none: no part of it applies." and draws its value, `True` by default.
- `declaration("pnp-ns").unread` holds each correction's three leaves, steric flux, the driver and both wall-distance
  leaves; `pnp`'s holds density's and viscosity's and the flow's element orders; `epnp-ns`'s none.
- `Form.tsx:FormView` says a held reason once a form, a later field's for a reader alone, and counts no note.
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
- `served.py:Exposing.write` holds an end typed alone until the other is typed; `io/models.py:_range` refuses a range
  that is not two finite numbers, as §5.3.1's NOTE has it; `ExposedValue.low` and `high` may be None, and
  `served.range_text` words either missing.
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
  `test_gui_history.py` gives `pore_bench`. The browser tests are `tests/gui/suites/test_gui_continuum.py` and
  `test_gui_physics.py`; the measures' states are `.claude/scripts/gui/continuum.states.json` and
  `physics.states.json`.
