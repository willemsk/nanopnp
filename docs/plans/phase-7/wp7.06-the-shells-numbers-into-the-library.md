# WP7.06 — The shell's numbers into the library

**Status: draft; two decisions are with the author (D1, D5).** Drafted on 3 December 2026 on the code at
`078128e`, under `/np-carry`, by Fable 5.2 at high effort. It inherits WP7.04's reader of a field,
`post.fields.field_at`, and the library's two existing makers of a view's numbers, `plot/data.py` and
`charge.stage.StoredLattice`.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** Nothing you can see. Seven kinds of number that the workbench works out itself today move
into the library, each with its own test: the charge of each mesh element and of each block of the charge
map, the colour scales of the maps, the samples of a cut, the counts of the mesh-quality bars, the angles of a
pore's axis, and the warning that a pore sits off its membrane. The workbench then only draws what the library
hands it, so the workbench rebuilt in the next phase, a notebook and the command line all read the same numbers.

**Cost.** One carried session, about two to three agent hours; your touches are two answers now, this plan's
merge and the package's.

**What could go wrong.** A number could change on its way: each is compared in its test with the stored record
or with a value worked by hand, and the stored runs are compared as after every package. The charge map and the
field maps keep their two different colour-scale rules, because the phase promised no screen changes.

**Your call.** First, what moves: the survey's list, which adds the membrane warning to the six kinds the
phase names and leaves the drawing of the 3D scenes in the workbench? *Recommendation:* yes; the phase's own
completion check reads the survey's list. Second, a mesh-quality bar counts an element whose quality lies
exactly on its edge under one bar and fills it under the next: one rule for both?
*Recommendation:* yes; a bar's count then always equals what a click fills, and a count can move only for such
an element.

## Execution brief

**Scope.** The numbers of the survey's four QR-13 rows leave `gui/` for the library, each behind one function
with a Tier 1 test that imports no `gui` module. The shell calls them and keeps the drawing, the caches and the
process plumbing. No screen, case, record or file format changes.

**Dependencies.** WP7.04, WP7.05 and WP7.18, merged.

**Pointers.** QR-13; IF-09; §8.1's Phase 7 gate and its GUI increment ("the numbers it computed are read from the
library"); the phase's criterion 5; the [survey](../../project/architecture-survey.md)'s *Smells* and *Target* 1;
VER-60; VER-61; VER-65; §8.2.13 N1. This draft amends no clause and bears no new identifier.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What moves | The survey's four QR-13 rows: the deployed coefficient and its element means; the block means and their integral; the maps' colour scales; cut sampling, the quality histogram, the axis's angles and the membrane-offset warning. The 3D scenes of `gui/render.py`, `render` and `render_charge`, stay: `ngsolve.webgui` draws them from the library's coefficient | Criterion 5 reads "the survey's list", which holds the warning that the entry's sentence leaves out, and no scene. **The author's: asked** |
| D2. Where each lives | Element means in `post/deployed.py`, new; block means on `charge.stage.StoredLattice`; scales and cuts in `plot/data.py`; the histogram in `mesh/quality.py`; the angles and the warning in `structure/orient.py`. No name joins `nanopnp.PUBLIC` | Each beside the data it reads, on edges the layering holds; `gui → numerics` goes. Decided by the plan |
| D3. The deployed charge | `deployed_coefficient(resolved, mesh_artefact, charge_artefact, quantity)` and `element_means(deployed)`, whose `ElementMeans` reads and writes `charge.elements.npz` in today's layout. The render child keeps finding the run's artefacts, its refusal of a missing one, and the file's place under `viewer/` | A function of a case and its artefacts serves a run and a walk alike; a file written before reads on. Decided by the plan |
| D4. The colour scales | Both rules stay, side by side in `plot/data.py`: a charge's scale opens on the 99th percentile of its sizes that are not zero (`colour_scale`), a field map's on that of every finite size (`map_scale`). `ColourScale` gains `reach(span)` and `full()`, for the three copies of "the typed span, else the clip, else the largest, else 1" | §8.1's Phase 7 increment lists the screens that change, and no scale is among them. Settled |
| D5. The quality bars | One rule: ten bars with edges `k/10`, each closed below and open above, the last closed above; `quality_histogram` counts `in_band`'s members. Today `np.histogram` counts a quality of exactly 0.6 or 0.7 one bar below the bar that fills it | A count that differs from its fill is a defect, and §8.1 lists no such screen change. **The author's: asked** |
| D6. The axis's angles | `axis_of_angles` and `angles_of_axis`, exact: the tilt of the axis's line, 0° to 90°, as `PreparationRecord.tilt_deg`; the azimuth 0 on z. The shell rounds both to three decimals and shows azimuth 0 where the rounded tilt is 0, as today | A typed angle is written to the file a walk reads; rounding is display. Decided by the plan |
| D7. The tests | Each number has a Tier 1 test in a file that imports no `gui` module, so the workbench's rebuild removes none; the three shell tests of VER-60 keep every assertion | The phase's verification row; §8.2.13 N1. Decided by the plan |
| D8. What breaks | Nothing a user sees or writes. `gui.render.deployed_coefficient`, `DeployedCoefficient` and `ChargeQuantity`, and `gui.web.analysis.MAP_PERCENTILE` and `CUT_POINTS`, go; `changelog.d/wp7.06.md` lists them | No name of `PUBLIC`, schema or extension interface moves. Decided by the plan |

### Grounding

Each fact is read on `078128e`.

**D1.**

- The survey's *Smells* table tags four rows QR-13: the solve's coefficient assembled and `ngs.Integrate`
  element means (`gui/render.py`); block-weighted charge means and `integral_C` (`gui/charge.py`); a colour scale
  that duplicates `plot/data.py:colour_scale` with a different zero rule (`gui/web/analysis.py`); and "cut
  sampling, histogram counts, axis↔angle conversion written to the case, the membrane-offset gate". The phase
  entry names the first six kinds; its criterion 5 reads "of the survey's list".
- `gui/web/tools.py:membrane_warning` subtracts `membrane.centre_z_nm` from `record.centroid_z_nm` and warns
  beyond `MEMBRANE_OFF_NM = 0.01`, where `record.registration_residues` is set. The membrane comes from
  `gui/web/molecular.py:membrane`, the first study naming the model: a project lookup, which stays.
- `gui/render.py:render` restores a run's state and draws `solution.component(name)`, exponentiated for a name in
  `post.export.logarithmic_fields` and scaled by `post.export.field_scale`, through `ngsolve.webgui.Draw`;
  `render_charge` draws the deployed coefficient the same way. `gui/web/selftest.py:_exercise_mesh` imports
  `netgen` and `ngsolve`, so `gui` stays in `modularity-layering.yaml`'s `backend:` whatever this package moves.

**D2, D3.**

- `gui/render.py:deployed_coefficient(run, quantity)` resolves the run's case (`_resolved_run`), reads its mesh
  and charge artefacts (`_recorded_artefact`, which raises `MissingFileError` for one the store lost), refuses
  twice more where the record lists none, and then builds: `mesh.ingest.deployed_mesh(resolved, artefact).mesh`,
  `numerics.measures.AXISYMMETRIC.at_order(order)` with `order` from `resolved.model_options`,
  `charge.stage.read_fields` and `case_fields`, and for `"charge"` `fields.charge.fixed_charge_C_m3()`, whose
  `density` and `rule_order` it keeps, for `"chi"` `fields.eps_r.chi()`. `charge.stage.case_fields` is the seam
  a solve, a restore and an export share.
- `gui/render.py:render_charge_elements` divides `ngs.Integrate(coefficient * ngs.x, mesh, order, element_wise)`
  by `ngs.Integrate(ngs.x, ...)` at `DeployedCoefficient.order`, and writes `viewer/charge.elements.npz` with the
  keys `vertices_nm` (n, 2), `triangles` (m, 3), `values` (m), `material` (m), `materials`, `name`, `units`,
  through `<name>.partial.npz`. Two readers parse it by key: `gui/web/plane.py:deployed_layer` and
  `gui/web/meso.py:MesoModel.charge_scale`.
- `post/export.py` holds `FIXED_CHARGE_ATTRIBUTE`, the name `deployed_layer` tells a charge by; `post` is above
  `charge` in `LAYER_ORDER`, so `charge/` cannot read it. The edges `post → charge`, `post → mesh`,
  `post → numerics` and `post → io` are rows of `modularity-layering.yaml`, and `post` is in `backend:`.
- `gui/` imports `nanopnp.numerics` in `gui/render.py` alone, twice: `Measures` under `TYPE_CHECKING` and
  `AXISYMMETRIC` in `deployed_coefficient`. Both go, so the row `{from: gui, to: numerics, relation: static}`
  goes with them; `gui → mesh` and `gui → charge` keep other importers (`gui/web/plane.py`, `gui/charge.py`).
- `gui.render.ChargeQuantity` is imported by `gui/charge.py` alone; `deployed_coefficient` by
  `tests/tier1/test_gui_render.py` alone, twice.
- `gui/charge.py:charge_image` takes `StoredLattice.weights_m()`, sums `values * w_z * w_r` over `k × k` blocks
  with `np.add.reduceat` (`_block_sums`), divides by each block's weight, gives a zero-weight block its plain mean
  (`_plain_means`; the axis column of a volume density), and sets `integral_C` to the sums' total and the blocks'
  centres to `origin + 0.5 (k − 1) step + k step i`. Its `limit`, the largest finite size, equals
  `colour_scale(means).largest`, and its `clip` is `colour_scale(finite).clip`. `block_size` is a pixel limit.

**D4.**

- `plot/data.py:colour_scale` returns `ColourScale(largest, clip)` over the finite sizes that are not zero, `clip`
  their `CLIP_PERCENTILE` (99), and `(0, 0)` where none is.
- `gui/web/analysis.py:_scale(values, colour_range, nodal)` returns `(scale, clipped, signed)`: a typed range as
  given, signed where it crosses zero; no finite value, `(0, 1)`; values and the nodal range both crossing zero,
  `(−top, top)` with `top` the `MAP_PERCENTILE` (99) of every finite size, the largest where that is 0, and
  `clipped = top < largest`; otherwise `(low, high)`, widened by 0.5 each side where they are equal. `field_map`
  and `pair_maps` call it.
- The symmetric full scale, `(−top, top)` with `top` the largest finite size and `(−1, 1)` where it is 0, is
  written in `analysis.py:difference_map`, `gui/charge.py:charge_image` and `gui/render.py:render_charge`. The
  typed-span rule is `gui/web/plane.py:_span`, called twice, and inline in
  `gui/web/pages.py:meso_charge_image`.
- `analysis.py:_z_samples` spans `CUT_POINTS = 400` points over the z that every run's whole domain
  (`fields.whole[0][:, 1]`) and the window share; `cut_chart` reads `field_at` there at one `r`.
  `plot/data.py:axial_cutline(fields, quantity, r_nm=, z_nm=)` reads the same line; `CUTLINE_POINTS` is 400.
  `cut_chart` is called from `gui/web/analysis_tools.py`, twice, and `gui/web/pages.py`.

**D5.**

- `gui/web/continuum_tools.py:show_histogram` calls `np.histogram(quality, bins=BINS, range=(0.0, 1.0))` and
  counts `quality <= QUALITY_FLOOR`; a bar's band is the text `f"{low:.1f},{high:.1f}"`, which
  `gui/web/pages.py` parses to two floats for `gui/web/plane.py:_mesh_layer`, whose members are
  `(q >= low) & ((q < high) | (high >= 1.0) & (q <= high))`.
- Measured: `np.histogram`'s edges are `0.30000000000000004`, `0.6000000000000001` and `0.7000000000000001`
  where the band's are `0.3`, `0.6` and `0.7`; `np.arange(11) / 10` equals the band's eleven floats. A quality
  of exactly 0.3, 0.6 or 0.7 is counted one bar below its fill.
- `mesh/quality.py:_gate` refuses a measure not above `QUALITY_FLOOR` (0.3), so a stored mesh holds no 0.3.

**D6.**

- `gui/web/tools.py:_axis_of(tilt_deg, azimuth_deg)` returns `(sin t cos a, sin t sin a, cos t)`;
  `_angles_of(axis)` flips an axis with `z < 0`, takes `acos(z / |axis|)` clamped, rounds the tilt to three
  decimals, and returns azimuth 0 where the rounded tilt is 0, else `atan2(y, x)` rounded. Callers:
  `prepare_section`, `choices` and `estimate`.
- A flipped `(0, 0, −1)` holds `−0.0` twice, and `atan2(−0.0, −0.0)` is −π: the exact function must return
  azimuth 0 where `x` and `y` are both 0.
- `structure/orient.py:orient_pore` records `axis`, signed to point to *cis*, and
  `tilt_deg = degrees(arccos(min(1, |axis_z|)))`.

**D7.**

- `tests/tier1/test_gui_render.py:charged_run` walks `charged_tube` to `charge` with
  `charge_block=DELTA_AND_SHELL` and returns the run's directory; `pipeline.run.open_run(directory)` returns its
  `resolved` and `artefacts`. `tests/tier1/test_meso_charge.py:_volumes_m3` is the straight triangle's volume of
  revolution, the route of its own that carries the element means to `q_mesh_e`.
- `tests/tier1/test_charge_fields.py` builds `RadialGrid(origin_nm=(0.5, 1.0), spacing_nm=(0.4, 0.7),
  values=rng.random((9, 11)))`; `tests/tier1/test_figures.py:_fields` builds a `SolutionFields` on two P2
  triangles (`_p2_square`).
- No test names `field_map`, `difference_map`, `pair_maps`, `cut_chart`, `_angles_of` or `show_histogram`.

### Implementation details

**Item 1, `post/deployed.py`.** `ChargeQuantity = Literal["charge", "chi"]`; `DeployedCoefficient`, moved whole
with its `order`; `deployed_coefficient(resolved, mesh_artefact, charge_artefact, quantity)`, the body of today's
function from `deployed_mesh` on, its two `UnknownNameError` texts unchanged. A frozen dataclass
`ElementMeans(vertices_nm, triangles, values, material, materials: tuple[str, ...], name, units)` with `largest`
(`float(np.abs(values).max())`, 0.0 when empty), `write(path) -> Path` (today's `np.savez` keys, through
`path.with_suffix(".partial.npz")`, then `replace`) and `read(path)`; `element_means(deployed)`, today's two
`ngs.Integrate` lines and mesh arrays. In `gui/render.py` a private `_deployed(run, quantity)` keeps
`_resolved_run`, the two `_recorded_artefact` reads and the two "records no stage" refusals, then calls the
library; `render_charge_elements` makes the directory, calls `element_means(...).write(...)` and fills
`RenderedElements` from `name`, `units`, `largest` and `len(values)`. `deployed_layer` and
`MesoModel.charge_scale` read through `ElementMeans.read`. Remove the `gui → numerics` row.

**Item 2, `charge/stage.py`.** `StoredLattice.block_means(block: int) -> BlockMeans`, a frozen dataclass
`(means, areas, integral_C, r_nm, z_nm, block)`: `_block_sums`, `_plain_means` and the centres of `charge_image`,
moved; `InvalidValueError` for `block < 1`, moved. `charge_image` keeps `block_size`, the picture and its title.

**Item 3, `plot/data.py`.** `MAP_PERCENTILE = 99.0`; `MapScale(low, high, clipped, signed)`;
`map_scale(values, nodal, *, typed=None)`, `_scale`'s body; `ColourScale.reach(span: float | None = None)`, the
first of `span`, `clip`, `largest` above 0, else 1.0; `ColourScale.full()`, `(−largest, largest)`, or `(−1, 1)`
at 0; `axial_cuts(runs: Sequence[SolutionFields], quantity, *, r_nm, window_nm=None) -> (z_nm, tuple of
values)`, `_z_samples` at `CUTLINE_POINTS` and `axial_cutline` per run. The shell: `field_map` and `pair_maps`
call `map_scale`; `difference_map`, `charge_image` and `render_charge` take `colour_scale(...).full()` and
`.largest`; `_span` and the inline rule become `ColourScale(limit, clip).reach(span)`; `cut_chart` calls
`axial_cuts`.

**Item 4, `mesh/quality.py`.** `QUALITY_BINS = 10`; `in_band(values, low, high)`, `_mesh_layer`'s expression;
`QualityHistogram(edges, counts, at_or_under_floor)`; `quality_histogram(values, *, bins=QUALITY_BINS)` with
`edges = np.arange(bins + 1) / bins` and `counts[i] = in_band(values, edges[i], edges[i + 1]).sum()`.
`show_histogram` and `_mesh_layer` call them; `BINS` goes.

**Item 5, `structure/orient.py`.** `axis_of_angles(tilt_deg, azimuth_deg)`; `angles_of_axis(axis)`, unrounded,
azimuth 0.0 where `x == 0 and y == 0`; `MEMBRANE_OFF_NM = 0.01`;
`PreparationRecord.off_membrane_nm(centre_z_nm) -> float | None`, the signed offset, None without registration
residues or within the tolerance. `tools.py` keeps the rounding and the warning's words.

### Work items

- [ ] 1. `src/nanopnp/post/deployed.py`, `gui/render.py`, `gui/charge.py`, `gui/web/plane.py`, `gui/web/meso.py`,
  `docs/project/modularity-layering.yaml`, `tests/tier1/test_deployed.py`, `tests/tier1/test_gui_render.py`: the
  deployed coefficient and its element means (D2, D3); done when `tests/tier1/test_deployed.py`,
  `tests/tier1/test_gui_render.py`, `tests/tier1/test_meso_charge.py`, `tests/tier1/test_layering.py` and
  `tests/tier1/test_backend_guard.py` pass. **Executor:** main
- [ ] 2. `src/nanopnp/charge/stage.py`, `gui/charge.py`, `tests/tier1/test_charge_fields.py`: the block means
  (D2); done when `tests/tier1/test_charge_fields.py` and `tests/tier1/test_gui_charge.py` pass.
  **Executor:** main
- [ ] 3. `src/nanopnp/plot/data.py`, `gui/web/analysis.py`, `gui/web/plane.py`, `gui/web/pages.py`,
  `gui/charge.py`, `gui/render.py`, `tests/tier1/test_figures.py`: the scales and the cuts (D4); done when
  `tests/tier1/test_figures.py`, `tests/tier1/test_analysis.py` and `tests/tier1/test_meso_charge.py` pass.
  **Executor:** main
- [ ] 4. Compaction checkpoint. **Executor:** main
- [ ] 5. `src/nanopnp/mesh/quality.py`, `gui/web/continuum_tools.py`, `gui/web/plane.py`,
  `tests/tier1/test_mesh_quality.py`: the quality bars (D5); done when `tests/tier1/test_mesh_quality.py`
  passes. **Executor:** main
- [ ] 6. `src/nanopnp/structure/orient.py`, `gui/web/tools.py`, `tests/tier1/test_structure_axis.py`: the angles
  and the membrane warning (D1, D6); done when `tests/tier1/test_structure_axis.py` passes. **Executor:** main
- [ ] 7. `changelog.d/wp7.06.md`, this plan's Outcome and `docs/plans/phase-7/current.md` (D8); done when the
  land's push gate passes. **Executor:** main

### Verification

Every row is Tier 1, runs with `uv run pytest <file>`, and imports no `gui` module in the tests it adds.

| Test file | Identifiers | Oracle | Tolerance |
|---|---|---|---|
| `tests/tier1/test_deployed.py`, new | VER-60 | On `charged_run`'s walk, read by `open_run`: `2π ∫ ρ r dA` of `deployed_coefficient` equals the record's `q_mesh_e` (the test moved from `test_gui_render.py`); `element_means`' values times `_volumes_m3` sum to `q_mesh_e`; `ElementMeans.read(write(...))` returns equal arrays, names and units | 10⁻¹² relative, VER-60's; exact |
| `tests/tier1/test_charge_fields.py` | VER-60 | On the 9 × 11 random lattice at `k` = 1 and 4, with partial last blocks: `integral_C` equals `w_z @ values @ w_r`; `areas` sum to `Σw_z Σw_r`; each mean times its area equals the block's sum taken by slices; a volume density's axis column at `k` = 1 holds its plain values | 10⁻¹² relative |
| `tests/tier1/test_figures.py` | none | `map_scale` on hand-built arrays: signed only where values and nodal range both cross zero; `top` the 99th percentile of all finite sizes, zeros included, against `colour_scale`'s without them on the same array; an all-zero and an all-NaN array; a typed range. `reach` and `full` at each fallback. `axial_cuts` on two `_fields` of different z extents and a window: 400 samples over the shared span, each run's values the linear field's, NaN outside | exact; 10⁻¹² for the read |
| `tests/tier1/test_mesh_quality.py` | none | Values on every edge `k/10` and between: each count equals `in_band`'s members, the counts sum to the values in [0, 1], 1.0 is in the last bar, `at_or_under_floor` counts 0.3 | exact |
| `tests/tier1/test_structure_axis.py` | none | `angles_of_axis(axis_of_angles(t, a))` returns `(t, a)` over a grid; the reversed axis gives the same pair; `(0, 0, −1)` gives `(0, 0)`; the tilt equals `degrees(arccos(|z|))`. `off_membrane_nm` at the tolerance and beyond | 10⁻⁹ degrees; exact |

`tests/tier1/test_gui_render.py`, `tests/tier1/test_gui_charge.py` and `tests/tier1/test_meso_charge.py` keep
every assertion and now reach the numbers through the library (VER-60). VER-61 and VER-65 hold in
`tests/tier1/test_layering.py` and `tests/tier1/test_backend_guard.py`, the first with one row fewer.

### Out of scope

- The drawing of the 3D scenes, and `gui` in VER-65's set: Phase 8's rebuild of the views.
- One colour-scale rule for a charge and a field: Phase 8's design round.
- The shell's reads of a run's record and store past `api` (`gui/render.py:_resolved_run`,
  `_recorded_artefact`; the survey's §5), and typed layers for the (r, z) view: Phase 8's rebuild.
- The Qt-only halves of `gui/charge.py` and `gui/geometry.py`: WP7.07's sweep (R10).

### Open questions

Both are asked before this draft becomes the plan: D1, what moves, and D5, the quality bars' one rule.
