# WP8.27 hand-off

**Step.** Implement: items 1 and 2 built and the checkpoint, item 3, ticked; next is item 4 of
[the plan](wp8.27-continuum-and-physics-a-second-pass.md), Electrolyte on the server.

**Done.**

- `03813536` feat: the worst elements and the wall factor alone (WP8.27 item 1); `d5681b34` its tick.
- `343c875c` feat: Continuum's quality, grips, parts and mesher on the server (WP8.27 item 2); `6aefbc4a` its tick.
- `dcda7335` docs: tick WP8.27 item 3, the compaction checkpoint.

**Measured.**

- `tests/tier1/gui/test_gui_continuum_side.py`: 17 passed in 4.1 s; `tests/tier1/gui -m "not ci"` under
  `-n auto --dist loadfile`: 404 passed, 28 skipped in 78 s; the static VER-88, VER-61 and VER-45 files with
  `tests/tier1/plot` and `test_mesh_quality.py`: 85 passed.
- On `charged-tube` (size scale 5) the worst element is 1020, SICN 0.725, gamma 0.634.

**Decided.**

- `plot.data.muted_curves(electrolyte, properties, concentration_M)` takes the concentration the plan's signature
  left out; it rebuilds the electrolyte with `CorrectionSwitches.for_model(electrolyte.parameter_file)` (a resolved
  path for a project's own set) and filters `case_curves` by property, `diffusivity:Na+` counting as `diffusivity`.
- `ContinuumSide` holds the band as `bands` and the hidden edges as `edgeless` (a set of keys), because the writes
  `band` and `edges` take those names; `element` holds the row picked. A change of colouring keeps the band.
- The quality chart's series are `counts-sicn`, `counts-gamma` (steps) and `bars-sicn`, `bars-gamma` (markers,
  labelled "<measure>, a bar to pick"); `plane.quality_picks(model)` gives their keys and `parse_band` reads one.
  The read `quality` sends its picks to `continuum/band` with `{root, model, tool}`.
- The bands' form table lists the colouring's measure, SICN under Material; its rows' ids and actions are the
  plot's keys (`band:sicn:0.0,0.1`). *Worst elements* is the table `worst`, rows `element-<k>`, actions
  `element:<k>`.
- A grip's text names what it sets in a word (`SETS` in `suites/continuum.py`): "Cis face at z = 1.40 nm:
  thickness 2.80 nm", "Membrane centre at z = 0 nm: centre 0 nm", "Reservoir edge at r = 30 nm: radius 30 nm".
- A picked domain's section titled by `DOMAINS[picked]` stands only where it has values in the tool; else one
  untitled section, as before.
- The parts table is `parts`, no title of its own under the section *Mesh parts*.

**Open.** None.

**Next.** The main session lands these commits with `--lease 7187fabf69c7927074c8fff2d3bdfcf2482f58ea`. The next
helper, on Opus 5.5 at high, reads the plan's D6 to D10 and item 4's details, then starts item 4 at
`src/nanopnp/materials/corrections.py` (`parse_corrections`, `own_sets`). Items 7 and 8 must update the browser
tests that name the old ids: `tests/gui/suites/test_gui_continuum.py` lines 462 (`parts-boundaries` is now
`parts`) and 486 (the bands' rows' ids now carry the measure), and item 10 the state `band:0.7,0.8` and
`parts-boundaries` in `.claude/scripts/gui/continuum.states.json` (lines 309 and 562). The map's *Handles* fields
"<grip>, z" and the cells' `edges` are drawn by item 7 (`web/plugins/views/map/`); `scenes.d.ts` already types
`edges`.
