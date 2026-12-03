WP7.06: the shell's numbers into the library (QR-13; VER-44; VER-60; RUL-7.06-1, RUL-7.06-2). The
[plan](../docs/plans/phase-7/wp7.06-the-shells-numbers-into-the-library.md) records the work.

- **Changed** (RUL-7.06-2): a mesh-quality bar counts exactly the elements a click on it fills. The ten bars' edges
  are `k/10`, each bar closed below and open above and the last closed above; a quality of exactly 0.6 or 0.7,
  counted one bar below its fill before, now counts in its own bar. No other screen changes.
- **Added** (RUL-7.06-1): the numbers the workbench worked out in its own code, each beside the data it reads. The
  deployed coefficient, its element means, the block means, the scenes and the axis's angles have a Tier 1 test that
  imports no `gui` module; the two colour scales, the cuts and the quality bars are display rules, checked at review
  and tested by none. `nanopnp.post.deployed`: `deployed_coefficient` of a case and
  its mesh and charge artefacts, `DeployedCoefficient`, `ChargeQuantity`, and `element_means` with `ElementMeans`,
  which reads and writes `charge.elements.npz` in its layout. `charge.stage.StoredLattice.block_means` and
  `BlockMeans`, the charge map's block means and their integral. In `nanopnp.plot.data`: `map_scale`, `MapScale`
  and `MAP_PERCENTILE`, a field map's colour scale beside a charge's `colour_scale`, each keeping its rule;
  `ColourScale.reach` and `ColourScale.full`; `axial_cuts`, the samples of a cut over the z that every run shares.
  `nanopnp.mesh.quality`: `quality_histogram`, `QualityHistogram`, `in_band` and `QUALITY_BINS`.
  `nanopnp.structure.orient`: `axis_of_angles`, `angles_of_axis`, `MEMBRANE_OFF_NM` and
  `PreparationRecord.off_membrane_nm`. `nanopnp.post.scenes`: `field_scene`, `coefficient_scene`, `Scene` and
  `drawable_fields`, the data of a 3D scene of a solved field and of the deployed coefficient. No name joins
  `nanopnp`.
- **Changed** (code): `gui/render.py` keeps the render child's plumbing and imports no backend; `gui` imports no
  `nanopnp.numerics`, and the row `gui → numerics` leaves `docs/project/modularity-layering.yaml`.
- **Removed** (code): `nanopnp.gui.render.deployed_coefficient`, `DeployedCoefficient` and `ChargeQuantity`, now in
  `nanopnp.post.deployed`; `nanopnp.gui.web.analysis.MAP_PERCENTILE`, now in `nanopnp.plot.data`, and `CUT_POINTS`,
  which `plot.data.CUTLINE_POINTS` replaces; `nanopnp.gui.web.continuum_tools.BINS`, which `QUALITY_BINS` replaces;
  `nanopnp.gui.web.tools.MEMBRANE_OFF_NM`, now in `nanopnp.structure.orient`.
- **Removed** (code; REV-7.06-1): the render child's 3D scene of the deployed charge or χ, which no screen asked
  for: `nanopnp.gui.render.render_charge`, `RenderedCharge`, `CHI_RANGE`, and `ChargeRequest`'s `renderer` and
  `elements`; the render child writes no `viewer/charge.*` or `viewer/chi.*`. A `ChargeRequest` asks for each
  element's mean, which the meso suite draws; `nanopnp.post.scenes.coefficient_scene` stays.
