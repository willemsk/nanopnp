# WP7.11 — The tolerances argued and the exports

**Status: delivered, 4 December 2026.**
`nanopnp export RUN` and `RunData.export` write a finished run's fields, restored from the store, under
`nanopnp/export/v0.8`, with each ion's current density and each field's order, and its `case.yaml` byte for byte;
a third-order run writes VTK's cubic triangles (FR-28; IF-07; RUL-7.11-1; VER-96: `tests/tier1/test_run_export.py`,
`tests/tier1/test_field_read.py`, `tests/tier1/test_field_export.py`). Each run records `wall_current_A`: 9.5% of
Na⁺'s current on example 02, falling 4.25 times at `wall_h_nm` 0.1 (RUL-7.11-2; VER-97:
`tests/tier2/test_wall_current.py`). `stage region` and `stage charge --field solid_fraction` export. NUM-16's floor
and cap and NUM-08's 10⁻¹² are argued (`tests/tier2/test_ladder.py`); VER-03 holds published digits. The polar
hydrogens add 0.0110 nm to 2WCD's profile against 0.02 nm (VER-49: `tests/tier2/test_density_2wcd.py`, `slow`). No
stored key moves. REV-285 is `fixed` on a headless ParaView 5.13.3's reading of the exports (RUL-7.11-4; D8).

Planned on 4 December 2026, on `453fa23`, under `/np-carry`: drafted by Fable 5.2 at high
effort, finished on the author's rulings by Opus 5.5 at high effort. It inherits WP7.04's fields file and WP7.05's
current density.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** A finished run can be exported: one command writes its solved fields, in a format other
programs open, and the case file it was run from. The fields now include each ion's current density, and the
files say how each field is read between its points. The region the program meshes and the map of the pore's
solid can be exported too. Each run also states how much of each ion's current its map shows entering the
pore's wall, where the model has none: a measure of how far to trust that map. Three numerical limits and three
doubted statements get their written reasons, and one question about the density grid is measured.

**Cost.** One carried session, three to four agent hours; your touches were three answers and two merges. No stored number moves.

**What could go wrong.** An exported file could differ from what the program reads: a test reads every exported
field back, value for value. ParaView could not be run while planning; the library it reads files with could,
and reads each field as solved. A measurement could miss the mark set here: that stops the package and comes to
you.

**Your call.** You chose each recommendation: a third-order run exports a second file format that holds it
exactly; each run states, as a measured share, how much current its map shows entering the wall, a tenth on the
charged example; and you open three files in ParaView after the build. Now: the plan's merge.

## Execution brief

**Scope.** FR-28: a completed run's fields and case file exported, with the region's and χ's exports (REV-41,
REV-45), a third-order field's export (REV-7.04-1), each ion's current density and its error at a wall
(REV-7.05-1) and ParaView's reading (REV-285); three tolerances' derivations (REV-225), three doubted statements
(REV-232) and the polar hydrogens on a finer grid (REV-182). No stored key or number moves.

**Dependencies.** WP7.10, merged at `453fa23`. No other stream is open.

**Pointers.** FR-28; IF-07's NOTE; §3.1's NOTE on a definition over a solved run; §5.3.3's NOTE on the
solved-fields file; NUM-08; NUM-16; NUM-23; NUM-30; §6.4.1; VER-03; VER-33; VER-49; RUL-7.04-1; RUL-7.05-5;
RUL-P7.1-8; RUL-7.11-1 to RUL-7.11-4. The plan's commit claims VER-96 and VER-97 and amends IF-07, the three NOTEs
and two Appendix A rows; the build writes §6's derivations.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. A finished run's export | `nanopnp export RUN [--out DIR]` and `RunData.export` write the fields as stage 12 writes them and the run folder's `case.yaml`, byte for byte, by default into `RUN/export`. One writer restores the solve from the store for both; `outputs: [fields]` stays | FR-28; RUL-P7.1-1. Four exported fields are in no fields file (Grounding). Decided by the plan |
| D2. What an export holds | Every key of the run's fields file, each ion's `j_<species>_A_m2` among them, by the functions that write that file, and today's four other fields. An attribute `fields` states each field's order and branch. The schema is `nanopnp/export/v0.8`, and a report that exports keys on it | REV-7.04-1; REV-7.05-1. A stored report would serve the old files. Decided by the plan |
| D3. A third-order field | A node set on ten-node cells is written as `<stem>.vtu`, cubic Lagrange triangles in VTK's node order, its attributes in `<stem>.json`; a six-node set stays XDMF | IF-07 and its NOTE; REV-7.04-1. Ruled by the author (RUL-7.11-1) |
| D4. The region and χ | `stage region --export x.yaml` copies the stored region record. `stage charge --export x --field solid_fraction` writes stage 7's χ: a `solid_fraction` field document with its `.npz`, or `.dx`, `.mrc`, `.ccp4`; a derived χ's document names the solids held at 1 | REV-41; REV-45; §8.2.18 T3. Decided by the plan |
| D5. The density's error at a wall | Sampling a run's fields also integrates each ion's current into the boundary `wall`, `2π∫|j_i·n| r ds`, zero in the model. The fields file and the export hold it as `wall_current_A`; `RunData` and `nanopnp export` give it over the ion's recorded current. It gates nothing | §3.1's NOTE; §5.3.3's NOTE; REV-7.05-1; RUL-7.05-5 turned down a caution, not a measurement. Ruled by the author (RUL-7.11-2) |
| D6. Three tolerances | NUM-16's floor accepts a state at its residual's round-off, sparing the step a warm start onto a converged state takes. Mark: a ladder with the floor at zero converges with no forced step, each field within NUM-16's update measure of the shipped ladder's. Its cap: an increment of `V_T` changes a Boltzmann factor e-fold; measured, no mark. NUM-08 names its test's 10⁻¹², round-off on an exactly integrated polynomial | REV-225; AM2. RUL-P7.1-8: the marks are set here. Decided by the plan |
| D7. Three doubted statements | §6.4.1 reads `h̃ = λ̃_D/5` as the coarser of NUM-30's two targets. VER-03's row gives each value to its published digits, and its tests hold half a unit of the last, or today's tolerance where tighter. The knowledge note's two measurements are made again and sourced, or go | REV-232. Every value holds the tighter test (Grounding). Decided by the plan |
| D8. ParaView | The build records VTK 9.7.2's reading; the author was to open item 7's three files in ParaView after it (RUL-7.11-3). At the ship the main session ran ParaView 5.13.3 headless on the exports, and the author closed REV-285 on that reading, so no file is opened by hand. REV-285 is `fixed` | The plan could not run a headless ParaView. Ruled by the author (RUL-7.11-3, replaced by RUL-7.11-4) |
| D9. The polar hydrogens | 2WCD through stage 4 at `grid_spacing_nm` 0.05 and 0.025, `protonated` and `as_loaded`. Mark: the protonated pair's largest profile distance exceeds the hydrogen-free pair's by at most 0.02 nm, `simplify_tol_nm`'s default. One `slow` test, run once | REV-182; AV5. 0.025 nm is the finest grid the default tolerance admits. Decided by the plan |
| D10. Lanes | Lanes A (items 1 to 4) and B (items 5 to 7), joined A then B | Serial 255 minutes, lanes 190. Ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Each fact is read on `453fa23`; the spikes ran there, in scratch, and are not kept.

**D1.**

- `post/stage.py:ReportStage._export` restores the solve (`post.export.restored`) and calls `export_fields` with
  `model.relative_permittivity(state)` and `charge.stage.fixed_charge_density(...)`, into the stage's scratch
  directory; the files are the report artefact's payload, in the store. A run folder holds `case.yaml`,
  `manifest.json`, `run.json` and, on demand, `fields.npz`: no command exports from it.
- `pipeline/run.py:open_run(directory, *, store=None)` returns a `RunResult`; `RunResult.fields` builds the
  `StageInputs` that `restored` takes, `offered("solve", artefacts, own=False)`. `write_fields` is the pattern.
  `pipeline/run.py` imports `post.export` already: no `modularity-layering.yaml` row moves.
- `api/results.py:RunData.write_fields` imports `pipeline.run` inside the method; `io.manifest.CASE_FILENAME`
  names the case file, and `RunData._held_file` refuses a missing one.
- `cli/running.py:register` adds `run`, `stage`, `inspect`, `plot` and `reproduce`; a handler ends in
  `_emit(payload, lines, as_json=args.json)`.
- The fields file holds neither `rho_fixed_C_m3`, `wall_distance_nm`, `material_id` nor `eps_r`, and
  `post.export.field_keys`, which `pipeline/checks.py:check_names` reads, lists the solved fields and the
  densities alone: an export from the file alone would drop four fields.

**D2.**

- `export_fields` calls `sampled_fields(solution, scales, fluid=fluid)`: the P2 nodes, no density, `info`
  unread. `fields_of` calls it with `own_nodes=True` and adds each entry of `qoi.current_densities(state)` by
  `sample_at`, at its concentration's order on the fluid's nodes, with `FieldInfo(order, False)`.
- `_write_pair` writes `("triangle6", cells)` by `meshio.xdmf.write(..., data_format="HDF",
  compression="gzip")`, then the HDF5 root attributes `schema`, `coordinate_units`, `two_pi_applied`, `scales`,
  `materials`, `model`, `domain` and `domain_materials`. `_as_vector` pads a vector to three components.
- `io/artefact.py:ReportArtefact` keys on `parameters={"exports": [...]}` and the case's, the quantities' and
  the solution's hashes. VER-62's file pins quantities and a mesh's hash, no report's; example 04's case alone
  among the examples asks for `fields`.
- `tests/tier1/test_field_export.py` (VER-33) calls `export_fields(solution, directory, scales=...)` on
  `_populated` states and reads back with `_read`.

**D3.**

- A ten-node cell of `SolutionFields` holds its corners, the two third-points of edges (0, 1), (1, 2) and
  (2, 0), the one nearer the edge's first corner first, and its centroid: VTK's order for a cubic Lagrange
  triangle. `post/export.py:p3_nodes` makes it.
- Tried with VTK 9.7.2 from PyPI, in a throwaway environment: meshio 5.3.5 writes `("VTK_LAGRANGE_TRIANGLE",
  cells)` to `.vtu`, compressed; VTK reads cell type 69 with ten points; a probe at 40 interior points returns
  a cubic within 9 × 10⁻⁸ of its largest magnitude; the surface filter at subdivision level 1 draws nine flat
  triangles a cell. `meshio.xdmf.write` refuses the cell type with a `KeyError`. meshio's VTU writer writes no
  `FieldData` and warns on two-column points.
- `tests/tier1/test_field_read.py:_run(order=3)`, its `cubic` fixture, holds a third-order state of known
  polynomials.

**D4.**

- `cli/export.py:EXPORTS` and `_PAYLOAD` hold no `region`; `export_artefact`'s last branch copies a payload
  through `_staged`. `geometry/region.py:RegionStage` writes `payload={"region": <yaml>}`, which `read_region`
  reads. The walk refuses `upto="region"` on a case with `inputs.mesh`.
- `charge/stage.py` writes χ as `payload["eps_r"]`, `eps_r.npz`, supplied or derived; `export_charge` refuses
  an artefact without `payload["charge"]`. `charge/fields.py` admits `quantity: solid_fraction` in units `"1"`,
  and `charge/stage.py:_document_text` dumps a `FieldDocument`. A derived χ's key entry,
  `parameters["fields"]["eps_r"]` from `derived_parameters`, names `held_at_one`, the solids it holds at 1
  outside its lattice, where a supplied χ reads 0.
- `cli/running.py:_stage` calls `refusal(args.name, args.export)` before the walk and `export_artefact` after.

**D5.**

- `qoi.current_densities(state)` returns each species' density as an expression in A/m² on the fluid. Spike on
  example 02: `ngs.BoundaryFromVolumeCF(j)·n`, integrated over `wall` at order 6 with the `r` weight, over the
  recorded `currents_A`: Na⁺ 9.5%, 2.2% and 0.86% at `wall_h_nm` 0.35 (as shipped), 0.1 and 0.05; Cl⁻ 5.1%,
  1.7% and 0.72%.
- `FieldsHeader.trans_bulk_mol_m3` entered with a default and no new schema;
  `api/results.py:_densities_held` makes `RunData._written` read an older file as not written.
- `mesh/sizing.py:WallSize` records a generated mesh's wall size; a supplied mesh records none, so only a
  measurement covers it. `post/export.py:wall_extent_nm` returns None where a mesh names no `wall`.
- `geometry/pore.py:CylinderPore.shape` names the lumen's edge `wall` and the membrane's faces `membrane`;
  `tests/tier1/test_field_export.py:_populated` sets polynomial fields on `mesh_cylinder_pore`'s mesh.

**D6.**

- `numerics/newton.py:damped_newton` converges where the residual is at most `settings.absolute_tolerance`, at
  entry or after a step, or an unforced step passes the update test. `NewtonSettings.absolute_tolerance` is
  10⁻¹² and unvalidated; `tests/tier1/test_newton_per_field.py` sets 10⁻¹⁸.
- Spike on examples 01 and 02, the push gate's two VER-62 walks: converged residuals 0 to 3.4 × 10⁻¹³ and 0 to
  2.5 × 10⁻¹³; `3-equilibrium-pnp` is accepted at entry at 1.0 × 10⁻¹³. With the floor at zero: 71 iterations
  against 64, and 111 against 110, no forced step, `current_A` equal to one unit in the last place.
- `numerics/gates.py:PotentialIncrementGate` raises where the damped `|δφ̃|` exceeds 1. The same spike: example
  01, 64 checks, the largest 0.148, none cut; example 02, 118 checks, 8 cut, the largest cut 1.49, the largest
  passed 0.929.
- `tests/tier2/test_axis_quadrature.py:test_ver07_singular_integral_is_correct_at_the_guaranteed_order` holds
  `∫ r dr dz = 0.5` on 34 elements within 10⁻¹² relative; measured, 1.4 × 10⁻¹⁴.
- `solve/continuation.py:Rung.solve_kwargs` carries `settings`; `run_ladder(rungs).solution` is the top's
  `ModelSolution`; `tests/tier2/test_ladder.py`'s `stabilised` fixture builds a ladder by `default_ladder`.

**D7.**

- §6.4.1 says "(`h̃ = λ̃_D/5`, NUM-30)"; NUM-30's first layer is `min(0.05 nm, λ_D/5)`.
- `tests/tier1/test_corrections.py` holds `REL_TOL = 5e-4` on the four wall values and `rel=1e-3` on the five
  bulk ones. Computed: 0.060117, 0.99101, 0.37897, 0.98761, 1.75227 × 10⁻³, 1193.63, 42.6695, 8.11337 × 10⁻¹⁰
  and 1.07093 × 10⁻⁹, each within half a unit of its last published digit; `ϱ` is the closest, 0.37 of 0.5.
- `knowledge/06-numerics-fem/02-axisymmetric-weak-forms.md` states "3.4e-2 `V_T`" and "exact at the default"
  under `[verified][^wp26]`, on the capacitor of `tests/tier2/test_poisson_layers.py`.

**D8.**

- VTK 9.7.2's `vtkXdmfReader` reads example 01's `fields_omega.xdmf` as 392 cells of type 22, the quadratic
  triangle, on 821 points, `phi_V` on points and `material_id` and `eps_r` on cells. A probe inside a cell
  returns the quadratic interpolant within 4 × 10⁻¹⁰; the surface filter draws four flat triangles a cell at
  subdivision level 1, and the corners alone at 0. ParaView is built on VTK; which of its XDMF readers a user
  picks, and what its window shows, are not tried.
- ParaView 5.13.3's headless build downloads from paraview.org, 593 MB; the session's permissions refused to
  run it.

**D9.**

- `io/case.py:Density` defaults to `grid_spacing_nm` 0.05, `sharpness` 0.93 and `atoms: protonated`;
  `Contour.simplify_tol_nm` is 0.02, and `pipeline/case.py` refuses it at or above the spacing.
- `tests/tier2/test_contour_2wcd.py` walks 2WCD to `contour` from `prepared_2wcd` and `seeded_2wcd`, `nightly`;
  `geometry.profile.load_profile` reads a profile, and `geometry/region.py:distance_to_loop` gives points'
  distances to a polyline. Example 06 walks 2WCD through its mesh in about a minute; a grid of 0.025 nm holds
  eight times the nodes.

### Implementation details

**Lanes.**

| Lane | Items | Writes | Tests |
|---|---|---|---|
| A | 1 to 4 | `src/nanopnp/post/`, `io/artefact.py`, `pipeline/run.py`, `api/results.py`, `cli/`, `charge/stage.py` | `tests/tier1/test_field_export.py`, `test_field_read.py`, `test_run_export.py`, `test_cli.py`; `tests/tier2/test_wall_current.py` |
| B | 5 to 7 | `specification/06-numerics.md`, `specification/07-verification/02-tier-1.md`, `knowledge/`, `docs/guide/`, `examples/04-python-api/README.md` | `tests/tier2/test_ladder.py`, `tests/tier1/test_corrections.py` |

The traceability matrix, `changelog.d/`, `knowledge/log.d/`, the review items and this plan are the join's and
item 10's.

**Item 1.** In `post/export.py`:

- `export_solution(inputs, solution, directory) -> FieldExport` takes the body of `ReportStage._export` up to
  its `export_fields` call; `_export` calls it.
- `export_fields` samples with `own_nodes=True` and adds the densities by one helper that `fields_of` shares.
- `_write_pair` writes a six-node set as today. A ten-node set goes to `<stem>.vtu`:
  `meshio.Mesh(points with a zero third column, [("VTK_LAGRANGE_TRIANGLE", cells)], point_data, cell_data)`,
  and its metadata to `<stem>.json`, as canonical JSON. `FieldExport`'s pairs are then `(vtu, json)`.
- The metadata gain `fields`: a JSON object by attribute name, `{"order": k, "logarithmic": b}`, of the set's
  own sampled fields. `EXPORT_SCHEMA = "nanopnp/export/v0.8"`.
- `ReportArtefact` takes `export_schema: str | None = None` and adds `"export_schema"` to its parameters only
  where `exports` is not empty; `ReportStage.key` and `run` pass `EXPORT_SCHEMA`.

**Item 2.**

- `pipeline/run.py:export_run(directory, out=None, *, store=None) -> tuple[Path, ...]`: `open_run`; a refusal
  where the store holds no `solve` artefact, naming the stages the record reached and the store;
  `export_solution` into `out`, by default `directory / "export"`; then `shutil.copyfile` of
  `directory / CASE_FILENAME`. It returns the files written.
- `RunData.export(directory=None, *, store=None)` calls it.
- `cli/running.py`: `export`, with `run`, `--out` and `--store`; one line `export <path>` a file and, with
  item 3, `wall <species> <share>`; the same under `--json`.

**Item 3.**

- `post/export.py:wall_currents(state, densities) -> dict[str, float]`, by species: `{}` where the mesh names
  no `wall`; else `2π × 10⁻¹⁸ × ∫_wall |BoundaryFromVolumeCF(j)·n| r ds` at order 6, with
  `ngs.specialcf.normal(2)`.
- `SolutionFields` and `FieldsHeader` gain `wall_current_A: dict[str, float] | None = None`, None for a file
  written before; `fields_of` fills it, and the export's metadata hold it as JSON.
- `_densities_held` also asks a transport model's file for a `wall_current_A` that is not None.
- `RunData.wall_current_shares()` returns each species' value over `|currents_A|`, for the species whose
  recorded current is not zero.

**Item 4.**

- `cli/export.py`: `EXPORTS["region"] = (".yaml",)`, `_PAYLOAD["region"] = "region"`; `refusal` and
  `export_artefact` take `field="charge"`, refused away from `charge` on another stage.
- `charge/stage.py:export_solid_fraction(artefact, path)`: refuses an artefact without `payload["eps_r"]`,
  naming `inputs.eps_r` and `charge.dielectric_transition_nm`; a lattice suffix by `write_grid`; `.yaml` as
  `export_charge` writes its pair, the document's `provenance.notes` naming `transition_nm` and `held_at_one`
  from `artefact.parameters["fields"]["eps_r"]` where χ is derived.
- `cli/running.py`: `--field {charge,solid_fraction}` on `stage`.

**Item 5.**

- `tests/tier2/test_ladder.py`: one ladder as the `stabilised` fixture builds it, at the default stabilisation,
  run twice, the second with `settings=NewtonSettings(absolute_tolerance=0.0)` in each rung's `solve_kwargs`.
  It asserts D6's mark: no forced step, and for each field `‖u − u₀‖ ≤ rtol · max(‖u₀‖, 10⁻⁶ · max(‖u‖, 1))`.
- NUM-16 gains two NOTEs, on the floor and on the cap, and NUM-08 its tolerance, each with D6's numbers as
  measured at the plan; the NOTE that names REV-225 goes.

**Item 6.** VER-03's absolute tolerances, half a unit of the last digit: 5 × 10⁻⁵ on `0.9910`, `0.3790` and
`0.9876`; 5 × 10⁻⁷ Pa s; 0.5 kg m⁻³; 5 × 10⁻³ on `42.67`; 5 × 10⁻¹⁴ and 5 × 10⁻¹³ m² s⁻¹. `0.0601` keeps
`REL_TOL`, which is tighter. The capacitor's two numbers are measured with a bare `BilinearForm` and
`LinearForm`, as the note describes, and footnoted to this plan's Outcome.

**Item 7.** `docs/guide/outputs.md` (the export, the density and its limits, the wall share),
`docs/guide/python.md`, `docs/guide/geometry.md` and `docs/guide/charge.md` (the two stage exports), example
04's README, and a concept `knowledge/07-software-stack/exported-fields-in-vtk-and-paraview.md` with D3's and
D8's readings and the three files read: example 01's `fields_omega.xdmf` and
`fields_omega_w.xdmf`, and a third-order run's `fields_omega_w.vtu`.

**Item 9.** In `tests/tier2/test_density_2wcd.py`, `slow` and `nightly`: four walks to `contour`, as
`test_contour_2wcd.py` walks, the protonated pair with example 07's `charge:` block; each pair's distance is the
largest of `distance_to_loop` taken both ways. It logs both distances and asserts D9's mark.

### Work items

- [x] 1. `post/export.py`, `post/stage.py`, `io/artefact.py`: one writer, the densities, the `fields`
  attribute, the schema and the ten-node file (D1 to D3); done when
  `tests/tier1/test_field_export.py` and `tests/tier1/test_field_read.py` pass. **Executor:** np-builder, lane A

  > **Outcome — the export holds the fields file's keys under `nanopnp/export/v0.8`, and a cubic is VTK's.** A
  > ten-node set is `<stem>.vtu` (`VTK_LAGRANGE_TRIANGLE`, zlib) with `<stem>.json`, so `FieldExport`'s pairs can
  > be `(vtu, json)`. The `.json` is canonical JSON, its floats `{"__f__": <hex>}`, read by
  > `post.export.read_export_metadata`. In the `.h5`, `scales`, `materials`, `domain_materials`, `fields` and
  > `wall_current_A` are JSON text. `ReportArtefact.export_schema` keys a report that exports, so a stored one is
  > written again. VER-96 (d) passes. Closes REV-7.04-1.
- [x] 2. `pipeline/run.py`, `api/results.py`, `cli/running.py`: a finished run's export (D1); done when
  `tests/tier1/test_run_export.py` passes. **Executor:** np-builder, lane A

  > **Outcome — `nanopnp export RUN [--out DIR] [--store S]` and `RunData.export`.** It prints `export   <path>`
  > a file and `wall     <species> <share>` a species, to 3 significant figures; under `--json` the keys are
  > `export` and `wall_current_share`. A store without the solve is refused with `StoreError`, naming the store
  > and the stages the record reached; a record that never reached the solve, with `UnknownNameError`. VER-96 (a)
  > to (c) pass.
- [x] 3. `post/export.py`, `post/fields.py`, `api/results.py`: each ion's current into the wall (D5); done when
  `tests/tier1/test_field_export.py` and `tests/tier2/test_wall_current.py` pass. **Executor:** np-builder,
  lane A

  > **Outcome — VER-97's shares fall 4.25 and 2.93 times, against the mark of 2.** On example 02, Na⁺ 0.0954 and
  > Cl⁻ 0.0508 at `wall_h_nm` 0.35, and 0.0224 and 0.0173 at 0.1 (20 s); VER-96 (e)'s closed form holds within
  > 10⁻¹⁴ relative. Two departures from the details above. `wall_currents` integrates `|j·n| r` over the fluid
  > cells' element boundaries, with an order-0 `FacetFESpace` marker set on `wall`, in place of
  > `BoundaryFromVolumeCF`: each wall edge is read from its fluid side, where across an interface either
  > neighbour can be the boundary's and the solid's reads no current. Both gave the same values on the test mesh.
  > Its order is `WALL_CURRENT_ORDER` = 6, reached as a bonus over NGSolve's element-boundary default of 5. And
  > `RunData.wall_current_shares(*, export=None)` reads the fields file, or an export's folder: a `cli -> post`
  > import is not in `modularity-layering.yaml` (VER-61). `wall_current_A` is `{}` where the mesh names no
  > `wall`, and absent from the export where the model solves no transport. Closes REV-7.05-1.
- [x] 4. `cli/export.py`, `cli/running.py`, `charge/stage.py`: the region's and χ's exports (D4); done when
  `tests/tier1/test_cli.py` passes. **Executor:** np-builder, lane A

  > **Outcome — as planned.** `--field` defaults to `charge`, and is refused on any stage but `charge` and
  > without `--export`. Closes REV-41 and REV-45.
- [x] 5. `specification/06-numerics.md`, `tests/tier2/test_ladder.py`: the three tolerances (D6); done when
  `tests/tier2/test_ladder.py` passes. **Executor:** np-builder, lane B

  > **Outcome — D6's mark holds.** On `test_ladder.py`'s pore at the default stabilisation `none`: 40 iterations
  > with the floor at 10⁻¹² and 41 at 0, no forced step; `3-equilibrium-pnp` accepted on entry at 1.06 × 10⁻¹³
  > with the floor, one iteration without; converged residuals at most 1.97 × 10⁻¹³; each field moved at most
  > 1.0 × 10⁻¹⁵ relative between the runs (`velocity`), the others 1.7 × 10⁻¹⁶ to 2.9 × 10⁻¹⁶. NUM-08's test
  > gives 1.4 × 10⁻¹⁴ on 34 elements at quadrature order 8. Closes REV-225.
- [x] 6. §6.4.1, VER-03's row, `tests/tier1/test_corrections.py`, the knowledge note (D7); done when
  `tests/tier1/test_corrections.py` passes. **Executor:** np-builder, lane B

  > **Outcome — both doubted numbers hold, now sourced.** The capacitor of `knowledge/06-numerics-fem/02`,
  > measured again with bare forms on NGSolve 6.2.2608, maximum error in `V_T`:
  >
  > | Forms | Permittivity | Source | Order | Max error |
  > |---|---|---|---|---|
  > | `r`-weighted | layered | yes | default | 0.38 (3.0%) |
  > | `r`-weighted | layered | yes | `bonus_intorder=1` | 1.2 × 10⁻¹³ |
  > | planar | layered | yes | default | 1.5 × 10⁻¹³ |
  > | `r`-weighted | uniform | none | default | 2.4 × 10⁻¹⁵ |
  > | `r`-weighted | layered | none | default | 1.6 × 10⁻¹⁵ |
  > | `r`-weighted | uniform | yes | default | 3.4 × 10⁻² |
  > | `r`-weighted | uniform | yes | `bonus_intorder=1` | 2.7 × 10⁻¹⁴ |
  >
  > VER-03's row adds `ε_r(5.3 M) = 42.67` and holds each value to half a unit of its last digit, or 5 × 10⁻⁴
  > relative where tighter (0.0601). Closes REV-232.
- [x] 7. The guides and the knowledge concept (D1 to D5, D8); done when the code and review say so.
  **Executor:** np-builder, lane B

  > **Outcome — VTK reads each file as solved.** VTK 9.7.2 and meshio 5.3.5 from PyPI, in a throwaway
  > environment, on the base's example 01 exports: `fields_omega.xdmf`, 392 cells of type 22 on 821 points;
  > `fields_omega_w.xdmf`, 256 on 577; a probe at 40 interior points within 2.2 × 10⁻⁸ of the largest magnitude
  > (`phi_V`) and 1.4 × 10⁻⁹ (`c_Na+`), where the quadratic and the corners' mean differ by 3 × 10⁻³ at the
  > centroids. A cubic `.vtu` reads as type 69 with ten points a cell, its probe within 9.3 × 10⁻⁸. The surface
  > filter draws a quadratic cell as 1 and 4 triangles at subdivision levels 0 and 1, a cubic as 1, 9 and 36 at
  > 0, 1 and 2. Example 01 at `elements: {phi: P3, c: P3}` runs in 7 s. REV-285 closed on ParaView's own reading at the ship (RUL-7.11-4; D8).
- [x] 8. Join lanes A and B (D10); done when both lanes' commits are on the branch and it lands.
  **Executor:** main

  > **Outcome — no conflict; one test neither lane owned moved.** `tests/tier2/test_examples_04_python_api.py`
  > (`nightly`) asserts the exact set of exported point-data names, so it and example 04's README gain each
  > species' current density. The guides now say `RunData.wall_current_shares` reads the fields file or, with
  > `export=`, an export's folder, and how the `.json` sidecar encodes its floats. The lanes' test files and
  > example 04's passed together: 93 tests in 26 s.
- [x] 9. `tests/tier2/test_density_2wcd.py`: the polar hydrogens (D9), a `RUN` of
  `uv run pytest --slow tests/tier2/test_density_2wcd.py -k polar`; done when it passes, its numbers in the
  knowledge note on the protonated density. **Executor:** main

  > **Outcome — D9's mark holds: an excess of 0.0110 nm against 0.02 nm.** Between 0.05 and 0.025 nm the 2WCD
  > profile moves at most 0.0408 nm protonated and 0.0297 nm as loaded. The test passed in 952 s; at 0.025 nm the
  > protonated density took 231 s and its reduction 222 s, on 630 × 545 × 545 nodes. The numbers are in
  > [the knowledge note](../../../knowledge/04-clya-geometry-and-charge/14-pdb2pqrs-residue-and-hydrogen-names-and-the-protonated-density.md).
  > Closes REV-182.
- [x] 10. REV-41, REV-45, REV-182, REV-225, REV-232, REV-7.04-1 and REV-7.05-1 set `fixed`, REV-285 closed
  on ParaView's reading (D8; RUL-7.11-4); Appendix A, `changelog.d/wp7.11.md`, the log notes; done when the land's push gate passes. **Executor:** main

  > **Outcome — eight items `fixed`; REV-285 closed on ParaView's own reading (RUL-7.11-4).** ParaView 5.13.3, headless, read the exports as cells of type 22 and 69, with the four readers within 1.1e-7 of each field's largest value over 54,628 points; the desktop window, a logarithmic-branch field and another mesh were not tried. At the item's join seven items were `fixed`.  The join closed six, item 9 REV-182. Appendix A's rows,
  > amended by the plan's commit, needed no edit.

  > **Outcome — the review fixed six of eight findings and refuted two.** The reviewer closed the stale-export and
  > `--out RUN` faults, the sidecar's model and three small ones ([report](../../code_reviews/wp7.11.md)). Measured cost: plan
  > 0.6 agent hours, implement 0.8, review and ship 2.4 for the carry, against the estimate of three to four.

### Verification

Each row runs as `uv run pytest <file>`; item 9's as its `RUN`.

| Test file | Tier | Identifiers | Oracle | Tolerance and its source |
|---|---|---|---|---|
| `tests/tier1/test_run_export.py` | 1 | VER-96 (a) to (c); FR-28 | On a run as `tests/tier1/test_results.py:walked` makes it: each exported nodal array against its fields file's; `fields` against its `info`; `case.yaml` against the run folder's; the refusal with an empty `store` | Equal: one sampling path, a byte copy (D1, D2) |
| `tests/tier1/test_field_read.py` | 1 | VER-96 (d) | The `cubic` fixture's state exported; its ten nodal values a cell read back by `meshio.read` | Equal (D3) |
| `tests/tier1/test_field_export.py` | 1 | VER-33; VER-96 (e) | `_populated`'s pattern on `create("pnp", classical=True)`, uniform `c`, `φ̃ = αr`: `2πRL · z_i² F D_i⁰ c₀ α/L₀` into the wall | 10⁻¹⁰ relative: P2 holds the state |
| `tests/tier2/test_wall_current.py` | 2 | VER-97 | Example 02's `epnpns.case.yaml`, loaded as `tests/tier2/test_guard_numbers.py` loads it, at `wall_h_nm` 0.35 and 0.1: each ion's share positive and at least halved | Measured 4.3 and 2.9 times (Grounding) |
| `tests/tier2/test_ladder.py` | 2 | NUM-16 | D6's mark | NUM-16's update measure, 10⁻⁶ |
| `tests/tier1/test_corrections.py` | 1 | VER-03 | The published values | Item 6's |
| `tests/tier2/test_density_2wcd.py` | 2, `slow` | VER-49 | D9's mark | 0.02 nm, `simplify_tol_nm` |

`test_run_export.py` holds the command's smoke test. A miss of D6's or D9's mark goes to the author before the
merge (RUL-P7.1-8).

### Out of scope

- A view's list of fields and an export from the workbench: Phase 8's rebuild.
- The results file, and VTKHDF as its layout: Phase 8's design round (RUL-P7.1-1).
- A mesh ladder's error bar: WP7.13 (FR-46).

### Open questions

None: D3, D5 and D8 are ruled (RUL-7.11-1 to RUL-7.11-4).
