WP8.27: Continuum and Physics, a second pass (FR-10, FR-16, FR-39, FR-45; PHY-10; CON-10; §5.3.1's NOTE on a model's
exposed values; VER-118, new; WB-130, WB-131; the Phase 8 plan's criteria 8 and 18; RUL-8.27-1 to RUL-8.27-3). The
[plan](../docs/plans/phase-8/wp8.27-continuum-and-physics-a-second-pass.md) records the work, and
[the audit's ledger](../docs/plans/phase-8/audit-ledger.md) the findings it fixes.

- **Added**: `mesh.quality.worst_elements`, the n elements of least min(SICN, gamma), ties by the lower index;
  `plot.data.CorrectionCurves.wall_factor`, each correction's wall factor alone, which reads no concentration; and
  `materials.corrections.parse_corrections`, which reads a parameter set from its text, and `own_sets`, the parameter
  sets a folder holds.
- **Added**: in `nanopnp gui`, Continuum's *Mesh quality* opens under the mesh and plots SICN and gamma whatever the
  colouring, each bar picking and outlining its elements; *Worst elements* lists the ten worst, each one *Zoom to*
  away; and *Edges* on the map's toolbar hides the elements' edges. Region gains the grip *Membrane centre*, *Zoom to*
  › *Whole region* and *Pore*, grips whose text names their place and the value they set, and a picked domain's values
  first, under its name.
- **Added**: in `nanopnp gui`, Physics' Electrolyte chooses its parameter set among the shipped sets and the
  project's own, adds one *From this computer…*, and copies the chosen one into the project by *Clone*; a set of the
  project's own is edited as text in *Text*, saved as the box is left, each save a step of the history. A folding
  table summarises the set's values, and *All corrections* and *No corrections* set every correction the model reads.
- **Added**: in `nanopnp gui`, Equations marks *Unverified* beside a block holding a term no analytic case verifies,
  and lists a term in force with no display record under *Terms not verified*.
- **Added**: to the plugin interface, still version 0, a form section's `folds` and `folded`; a map pick's answer
  `{item, field}`, which opens and focuses that field; `Context.tab`, the browser tab that sent a call; a handle's
  `relative`, stepped from its drawn place (`HandleMark.relative`); a plot series' `muted`, drawn faded;
  `EquationBlock.unverified` and `scenes.equations(..., unverified=)`; and `scenes.from_plane(..., choosers=)`.
- **Changed**: in `nanopnp gui`, a section of a form the chosen physics model reads none of opens folded under one
  sentence, and its controls stand disabled when unfolded; a correction's *Bulk* and *Wall* beside `none` are off and
  held; and Electrolyte's chart draws a correction not applied faded and named "not applied", so it is never blank.
- **Changed**: in `nanopnp gui`, Electrolyte's lower graph draws each wall factor alone, with or without a typed
  concentration, equal curves once and none that is 1 throughout.
- **Changed**: in `nanopnp gui`, *Mesh parts* is one table whose groups fold; the mesher `gmsh` is held with "Not
  installed. Install the gmsh extra." where its extra is absent, and asking imports nothing; *Built over* reads
  *Molecular model*.
- **Changed**: in `nanopnp gui`, a click on a part of Physics' Conditions map opens the value it sets, a solid its
  permittivity; *Variable names* gains *Unit*, names a vector's components and lists the model's fields where the
  shown study does not resolve; an end of an exposed range typed alone is written alone, its other end open, and each
  unit is its field's symbol; and *Shown in*, the pick and *Show mesh* are held per browser tab.
- **Changed**: in `nanopnp gui`, a form one of whose labels would run past its column beside its box stands every
  label above its box, as a narrow pane does, so no label runs under its box.
- **Changed**: the history tracks each parameter set of the project's own in `inputs/`; every other input stays
  untracked.
- **Changed**: for contributors, a pull request's browser suites and states run in three CI legs, `tests
  (gui-suites-1)` to `tests (gui-suites-3)`, split by file and balanced by each file's measured time, where one
  leg took about 16 minutes; a file no leg names runs in the third.
- **Removed**: Physics' note "The study uses this model."
- **Fixed**: a field's refusal no longer vanishes when the reads of an earlier write land after it.
