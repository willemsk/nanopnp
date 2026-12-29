# WP7.06 — The shell's numbers into the library

**Status: delivered, 3 December 2026.**
The numbers the workbench worked out itself are the library's, each beside the data it reads with a Tier 1 test
that imports no `gui` module (QR-13; RUL-7.06-1; D1, D2): the deployed coefficient and its element means,
`post/deployed.py`; the block means, `charge.stage.StoredLattice.block_means`; the two colour-scale rules and the
cuts, `plot/data.py`; the quality bars, `mesh/quality.py`, one rule, a bar counting what its click fills
(RUL-7.06-2; D5); the axis's angles and the membrane offset, `structure/orient.py`; the data of the two 3D scenes,
`post/scenes.py` (D9). `gui/render.py` imports no backend, and the row `gui → numerics` goes. VER-60:
`tests/tier1/test_deployed.py`, `test_charge_fields.py`, `test_scenes.py`; VER-44: `test_scenes.py`; the axis's
angles in `test_structure_axis.py`. The scales, the cuts and the quality bars are display rules, checked at review:
their tests went after it (`28ed8df`). Live: a view's number is computed in the
library and drawn by the shell; a charge's scale and a field map's keep their two rules until Phase 8's design
round; `gui` stays in VER-65's set through `gui/web/selftest.py`; the render child's 3D scene of the deployed charge,
which no screen asked for, went after the review (REV-7.06-1).

Planned on 3 December 2026 on the code at `078128e`, under `/np-carry`, the draft and the rest by Fable 5.2 at
high effort. It inherits WP7.04's reader of a field, `post.fields.field_at`, and the library's two existing makers
of a view's numbers, `plot/data.py` and `charge.stage.StoredLattice`.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** Almost nothing you can see. Eight kinds of number that the workbench works out itself today
move into the library, each with its own test: the charge of each mesh element and of each block of the charge
map, the colour scales of the maps, the samples of a cut, the counts of the mesh-quality bars, the angles of a
pore's axis, the warning that a pore sits off its membrane, and the data of the 3D pictures of a solved field and
of the deployed charge. The workbench then only draws what the library hands it, so the workbench rebuilt in the
next phase, a notebook and the command line all read the same numbers. One screen can change: a mesh-quality bar
now counts exactly the elements a click on it fills, which moves an element lying exactly on a bar's edge.

**Cost.** One carried session, about three agent hours; your touches are this plan's merge and the package's.

**What could go wrong.** A number could change on its way: each is compared in its test with the stored record
or with a value worked by hand, and the stored runs are compared as after every package. A 3D picture could show
another field than the solved one: its extremes are compared with the solved field's. The charge map and the
field maps keep their two colour-scale rules, as the phase promised.

**Your call.** Nothing is open. You ruled that the 3D pictures' data move too, beyond the recommendation, and
that a quality bar has one rule. *Recommendation:* merge this plan.

## Execution brief

**Scope.** The numbers of the survey's four QR-13 rows and the data of the two 3D scenes leave `gui/` for the
library, each behind one function with a Tier 1 test that imports no `gui` module. The shell calls them and keeps
the drawing, the caches and the process plumbing. No case, record or file format changes; one screen can (D5).

**Dependencies.** WP7.04, WP7.05 and WP7.18, merged.

**Pointers.** QR-13; IF-09; §8.1's Phase 7 gate and its GUI increment; the phase's criterion 5; the
[survey](../../../docs/project/architecture-survey.md)'s *Smells* and *Target* 1; VER-44; VER-60; VER-61; VER-65;
§8.2.13 N1; [the rulings](../../../specification/history/wp7.06-the-shells-numbers-into-the-library.md),
RUL-7.06-1 and RUL-7.06-2. This plan's commit amends §8.1's Phase 7 GUI increment for D5's screen change and §5.1's
row of `post/`. No identifier is born.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. What moves | The survey's four QR-13 rows: the deployed coefficient and its element means; the block means and their integral; the maps' colour scales; cut sampling, the quality histogram, the axis's angles and the membrane-offset warning. With them, the data of the two 3D scenes (D9) | Criterion 5 reads "the survey's list", which holds the warning and no scene; the scenes are the author's addition. Ruled by the author, RUL-7.06-1 |
| D2. Where each lives | Element means in `post/deployed.py`, new; block means on `charge.stage.StoredLattice`; scales and cuts in `plot/data.py`; the histogram in `mesh/quality.py`; the angles and the warning in `structure/orient.py`; the scenes in `post/scenes.py`, new. No name joins `nanopnp.PUBLIC` | Each beside the data it reads, on edges the layering holds; `gui → numerics` goes. Decided by the plan |
| D3. The deployed charge | `deployed_coefficient(resolved, mesh_artefact, charge_artefact, quantity)` and `element_means(deployed)`, whose `ElementMeans` reads and writes `charge.elements.npz` in today's layout. The render child keeps finding the run's artefacts, its refusal of a missing one, and the file's place under `viewer/` | A function of a case and its artefacts serves a run and a walk alike; a file written before reads on. Decided by the plan |
| D4. The colour scales | Both rules stay, side by side in `plot/data.py`: a charge's scale opens on the 99th percentile of its sizes that are not zero (`colour_scale`), a field map's on that of every finite size (`map_scale`). `ColourScale` gains `reach(span)` and `full()`, for the three copies of "the typed span, else the clip, else the largest, else 1" | §8.1's Phase 7 increment lists the screens that change, and no scale is among them. Settled by §8.1; decided by the plan |
| D5. The quality bars | One rule: ten bars with edges `k/10`, each closed below and open above, the last closed above; `quality_histogram` counts `in_band`'s members, where today a quality of exactly 0.6 or 0.7 is counted one bar below its fill | A count that differs from its fill is a defect; §8.1's Phase 7 increment now lists the change. Ruled by the author, RUL-7.06-2 |
| D6. The axis's angles | `axis_of_angles` and `angles_of_axis`, exact: the tilt of the axis's line, 0° to 90°, as `PreparationRecord.tilt_deg`; the azimuth 0 on z. The shell rounds both to three decimals and shows azimuth 0 where the rounded tilt is 0, as today | A typed angle is written to the file a walk reads; rounding is display. Decided by the plan |
| D7. The tests | Each number has a Tier 1 test in a file that imports no `gui` module, so the workbench's rebuild removes none; the three shell tests of VER-60 keep every assertion. The review dropped the display rules' tests as outside the test scope (`28ed8df`) | The phase's verification row; §8.2.13 N1. Decided by the plan |
| D8. What breaks | Nothing a user writes; on a screen, D5's count alone. `gui.render.deployed_coefficient`, `DeployedCoefficient` and `ChargeQuantity`, and `gui.web.analysis.MAP_PERCENTILE` and `CUT_POINTS`, go; `changelog.d/wp7.06.md` lists them and D5's change | No name of `PUBLIC`, schema or extension interface moves. Decided by the plan |
| D9. The 3D scenes | `field_scene(solution, field)` and `coefficient_scene(deployed)` return a `Scene`: `ngsolve.webgui`'s data, the name drawn, the element count and the sampled extremes. The library holds what is drawn: a field's domain, branch, scale and order. The render child keeps the run's state and artefacts, the `restore` call, the fixed colour range, the scene files and their sweep. After the review the author pulled REV-7.06-1 in: the render child's scene of the deployed coefficient, which no screen asked for, goes, and `coefficient_scene` stays for a notebook and Phase 8's views | RUL-7.06-1; a function of a solution, as D3's of a case. `gui/render.py` then imports no backend, and `gui/web/selftest.py` keeps `gui` in VER-65's set. Decided by the plan |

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

**D9**, read after the author's answer, on the same code.

- `gui/render.py:render`, after `solve.state.restore`, keeps the fields of `solution.model.fields` whose `element`
  is not `"number"`, names each by `post.export.attribute_name`, takes `request.field` or the first name, and
  raises `UnknownNameError` where none is drawable and where the name is not carried. It draws
  `solution.component(name)` on `mesh.Materials(declared.domain)`, the whole mesh without a domain, at
  `order=declared.order`. `_element_count(mesh, domain)` counts the domain's elements.
- `render_charge` draws `deployed.coefficient` on the whole mesh at `deployed.measures.element_order`, reads the
  scene's `funcmin` and `funcmax`, and sets a charge's range symmetric about zero and `chi`'s to `CHI_RANGE`, its
  `limit` the sampled maximum. `_worker` calls it for a `ChargeRequest` without `elements`; the shell sends
  `elements=True` alone (`gui/web/meso_tools.py`), so its one caller today is `tests/tier1/test_gui_render.py`
  (REV-7.06-1).
- `Draw(function, region, show=False, order=k).GetData()`, `k` at most 3, samples each triangle on the lattice
  `(i/k, j/k)`, its nodes of order `k`, and sets `funcmin` and `funcmax` to the samples' extremes; a vector's are
  those of its components and a padding 0. It needs no Jupyter stack
  (`knowledge/07-software-stack/05-gui-and-packaging.md`).
- Measured on `tests/tier1/test_field_read.py:_run()`, primitive, logarithmic and at `order=3`: each scalar
  field's extremes equal those of its nodal array in `fields_of(solution)` within 5 × 10⁻¹⁵ of its largest size;
  the velocity's are −0.7087 and 1.2954 m/s, its components' least and greatest; the whole mesh has 124 elements
  and the fluid 85, the cell counts of `fields.whole` and `fields.fluid`.
- `post → solve`, `post → physics` and `post → mesh` are rows, and `post` is in `backend:`. `gui/render.py`'s four
  backend imports are in `render`, `render_charge` and `render_charge_elements`, whose backend calls all move.
  Importing `post.export`, `charge.stage`, `mesh.ingest`, `numerics.measures` and `solve.state` loads no
  `ngsolve` (measured), so the shell imports `post.deployed` and `post.scenes` at module scope and
  `tests/tier1/test_gui_viewmodels.py`'s fresh-process test holds.
- `tests/tier1/test_cli.py` imports a helper of another test file, `from test_structure_axis import ...`.
  `test_field_read.py:_run(**options)` returns a `Run` whose `solution` is a `ModelSolution` holding one
  polynomial per field and whose `fields` is `fields_of(solution)`; `_polynomial(degree, seed)` is a polynomial
  of (r, z) in nm.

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
`MesoModel.charge_scale` read through `ElementMeans.read`. Remove the `gui → numerics` row. The module imports
`ngsolve` and `numpy` inside its functions, as `post/scenes.py` does.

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

**Item 4, `post/scenes.py`.** A frozen dataclass `Scene(data: dict[str, object], name: str, elements: int)` with
the property `sampled -> tuple[float, float]`, `(float(data["funcmin"]), float(data["funcmax"]))`.
`drawable_fields(model) -> tuple[str, ...]`, the attribute names of the fields that are no `"number"`.
`field_scene(solution, field="") -> Scene`: `render`'s body from `model = solution.model` to `_element_count`,
which moves, both `UnknownNameError` texts unchanged; `name` is the attribute drawn. `coefficient_scene(deployed)
-> Scene`: `render_charge`'s `Draw` call, `name` from `deployed.name`, `elements` `int(mesh.ne)`. In the shell,
`render` keeps `_state_path`, `_resolved_run`, the `restore` call, `_fix_range`, the stems, the sweep and the
writes, and fills `Rendered` from `scene.name`, `drawable_fields(solution.model)` and `scene.elements`;
`render_charge` takes its `limit` and range from `scene.sampled` (item 3's `full()`; `CHI_RANGE` stays) and its
materials from `deployed.mesh`. The knowledge page gains D9's third grounding fact, where a scene samples and what
its extremes are, marked `[tested: tests/tier1/test_scenes.py::<the field test>]`.

**Item 6, `mesh/quality.py`.** `QUALITY_BINS = 10`; `in_band(values, low, high)`, `_mesh_layer`'s expression;
`QualityHistogram(edges, counts, at_or_under_floor)`; `quality_histogram(values, *, bins=QUALITY_BINS)` with
`edges = np.arange(bins + 1) / bins` and `counts[i] = in_band(values, edges[i], edges[i + 1]).sum()`.
`show_histogram` and `_mesh_layer` call them; `BINS` goes.

**Item 7, `structure/orient.py`.** `axis_of_angles(tilt_deg, azimuth_deg)`; `angles_of_axis(axis)`, unrounded,
azimuth 0.0 where `x == 0 and y == 0`; `MEMBRANE_OFF_NM = 0.01`;
`PreparationRecord.off_membrane_nm(centre_z_nm) -> float | None`, the signed offset, None without registration
residues or within the tolerance. `tools.py` keeps the rounding and the warning's words.

### Work items

- [x] 1. `src/nanopnp/post/deployed.py`, `gui/render.py`, `gui/charge.py`, `gui/web/plane.py`, `gui/web/meso.py`,
  `docs/project/modularity-layering.yaml`, `tests/tier1/test_deployed.py`, `tests/tier1/test_gui_render.py`,
  `tests/tier1/test_meso_charge.py`: the deployed coefficient and its element means (D2, D3); done when `tests/tier1/test_deployed.py`,
  `tests/tier1/test_gui_render.py`, `tests/tier1/test_meso_charge.py`, `tests/tier1/test_layering.py` and
  `tests/tier1/test_backend_guard.py` pass. **Executor:** main
- [x] 2. `src/nanopnp/charge/stage.py`, `gui/charge.py`, `tests/tier1/test_charge_fields.py`: the block means
  (D2); done when `tests/tier1/test_charge_fields.py` and `tests/tier1/test_gui_charge.py` pass.
  **Executor:** main
- [x] 3. `src/nanopnp/plot/data.py`, `gui/web/analysis.py`, `gui/web/plane.py`, `gui/web/pages.py`,
  `gui/charge.py`, `gui/render.py`, `tests/tier1/test_figures.py`: the scales and the cuts (D4); done when
  `tests/tier1/test_figures.py`, `tests/tier1/test_analysis.py` and `tests/tier1/test_meso_charge.py` pass.
  **Executor:** main
- [x] 4. `src/nanopnp/post/scenes.py`, `gui/render.py`, `tests/tier1/test_scenes.py`,
  `knowledge/07-software-stack/05-gui-and-packaging.md`, a `knowledge/log.d/` note: the 3D scenes (D9); done
  when `tests/tier1/test_scenes.py`, `tests/tier1/test_gui_render.py`, `tests/tier1/test_backend_guard.py` and
  `tests/tier1/test_gui_viewmodels.py` pass. **Executor:** main
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. `src/nanopnp/mesh/quality.py`, `gui/web/continuum_tools.py`, `gui/web/plane.py`,
  `tests/tier1/test_mesh_quality.py`: the quality bars (D5); done when `tests/tier1/test_mesh_quality.py`
  passes. **Executor:** main
- [x] 7. `src/nanopnp/structure/orient.py`, `gui/web/tools.py`, `tests/tier1/test_structure_axis.py`: the angles
  and the membrane warning (D1, D6); done when `tests/tier1/test_structure_axis.py` passes. **Executor:** main
- [x] 8. `changelog.d/wp7.06.md`, this plan's Outcome and `docs/plans/phase-7/current.md` (D5, D8); done when the
  land's push gate passes. **Executor:** main

> **Outcome — built as planned; the sketch's signatures hold, with three additions.** `ElementMeans.read` is a
> classmethod; `MapScale` has `ends`, `(low, high)`, which the shell reads; `render_charge` takes its `limit` and
> range from `colour_scale(scene.sampled)`, `.largest` and `.full()`. `axial_cuts` samples z in nm as the shell's
> `_z_samples` did, so a cut's samples are the shell's to the bit. `angles_of_axis` returns azimuth 0 on z in
> either sense, where `atan2(−0.0, −0.0)` gives −180°. The block means' refusal of a block under one node has no
> test: it is no numerical gate (§8.2.13 N1). `tests/tier1/test_meso_charge.py` imports `_volumes_m3` from
> `test_deployed.py`. Each item's test files passed before its commit; the land runs Tiers 1 and 2. The review
> fixed six findings (the hunt's five and its own, four tests outside the test scope dropped) and left
> none. The author then pulled REV-7.06-1 in ("Delete"): `render_charge`, `RenderedCharge`, `CHI_RANGE` and
> `ChargeRequest`'s `renderer` and `elements` went, with `viewer/charge.*` and `viewer/chi.*`, and
> `test_gui_render.py`'s check of χ's mean over the protein moved to `test_deployed.py` on `deployed_coefficient`. Measured cost: plan 0.5 agent hours, 2 sub-agents; carry 1 session, 7
> sub-agents, 1.6 agent hours, 4 touches, 2.1 agent hours in all, against the estimate of about three; claude-fable-5-2
> 0.16 M out, 24 M cached, claude-opus-5-5 0.14 M out, 29 M cached, claude-sonnet-5-5 0.00 M out, 0 M cached (the
> carry's).

### Verification

Every row is Tier 1, runs with `uv run pytest <file>`, and imports no `gui` module in the tests it adds.

| Test file | Identifiers | Oracle | Tolerance |
|---|---|---|---|
| `tests/tier1/test_deployed.py`, new | VER-60 | On `charged_run`'s walk, read by `open_run`: `2π ∫ ρ r dA` of `deployed_coefficient` equals the record's `q_mesh_e` (the test moved from `test_gui_render.py`); `element_means`' values times `_volumes_m3` sum to `q_mesh_e`; `ElementMeans.read(write(...))` returns equal arrays, names and units; after the review (REV-7.06-1), the derived `χ`'s mean over `protein` equals the record's `material_means` (moved from `test_gui_render.py`) | 10⁻¹² relative, VER-60's; exact |
| `tests/tier1/test_charge_fields.py` | VER-60 | On the 9 × 11 random lattice at `k` = 1 and 4, with partial last blocks: `integral_C` equals `w_z @ values @ w_r`; `areas` sum to `Σw_z Σw_r`; each mean times its area equals the block's sum taken by slices; a volume density's axis column at `k` = 1 holds its plain values | 10⁻¹² relative |
| `tests/tier1/test_figures.py` | none | `map_scale` on hand-built arrays: signed only where values and nodal range both cross zero; `top` the 99th percentile of all finite sizes, zeros included, against `colour_scale`'s without them on the same array; an all-zero and an all-NaN array; a typed range. `reach` and `full` at each fallback. `axial_cuts` on two `_fields` of different z extents and a window: 400 samples over the shared span, each run's values the linear field's, NaN outside | exact; 10⁻¹² for the read |
| `tests/tier1/test_scenes.py`, new | VER-44, VER-60 | On `_run()` and `_run(log_variables=True)` of `test_field_read`: each scalar field's `field_scene(...).sampled` equals the extremes of its nodal array in `run.fields`, on the logarithmic run those of c, not ln c; the velocity's are the least and greatest of its components and 0; `elements` is the cell count of the field's set; `drawable_fields` is the five attribute names in the model's order. `coefficient_scene` of a hand-built `DeployedCoefficient` of `_polynomial(2, 0)`: `sampled` equals its extremes at `run.fields.whole`'s nodes, in nm | 10⁻¹² of the largest size, measured 5 × 10⁻¹⁵; exact counts |
| `tests/tier1/test_mesh_quality.py` | none | Values on every edge `k/10` and between: each count equals `in_band`'s members, the counts sum to the values in [0, 1], 1.0 is in the last bar, `at_or_under_floor` counts 0.3 | exact |
| `tests/tier1/test_structure_axis.py` | none | `angles_of_axis(axis_of_angles(t, a))` returns `(t, a)` over a grid; the reversed axis gives the same pair; `(0, 0, −1)` gives `(0, 0)`; the tilt equals `degrees(arccos(|z|))`. `off_membrane_nm` at the tolerance and beyond | 10⁻⁹ degrees; exact |

`tests/tier1/test_gui_render.py`, `tests/tier1/test_gui_charge.py` and `tests/tier1/test_meso_charge.py` keep
every assertion and now reach the numbers through the library (VER-60); after the review `test_gui_render.py` went
with `render_charge` (REV-7.06-1), its `χ` check moving to `test_deployed.py`. `tests/tier1/test_deployed.py` walks its
own module fixture, written as `test_gui_render.py:charged_run`, and takes `_volumes_m3`, which
`test_meso_charge.py` then imports from it. VER-61 and VER-65 hold in
`tests/tier1/test_layering.py` and `tests/tier1/test_backend_guard.py`, the first with one row fewer.

### Out of scope

- `gui` in VER-65's set, held by `gui/web/selftest.py`, and the renderer's host pages: Phase 8's rebuild.
- One colour-scale rule for a charge and a field: Phase 8's design round.
- The shell's reads of a run's record and store past `api` (`gui/render.py:_resolved_run`,
  `_recorded_artefact`; the survey's §5), and typed layers for the (r, z) view: Phase 8's rebuild.
- The Qt-only halves of `gui/charge.py` and `gui/geometry.py`: WP7.07's sweep (R10).

### Open questions

None. The author ruled D1 and D5 (RUL-7.06-1, RUL-7.06-2).
