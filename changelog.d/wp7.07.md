WP7.07: the library's shape (QR-14; FR-25; FR-27; VER-61; VER-64; VER-66; VER-93; MOD-08; RUL-7.07-1 to
RUL-7.07-4). The [plan](../docs/plans/phase-7/wp7.07-the-librarys-shape.md) records the work. No number, run record
or screen changes.

- **Changed** (RUL-7.07-1): `Project` keeps `create`, `open`, `root`, `name`, `items`, `path`, `session`,
  `import_case`, `export`, `problems`, `changes` and `reset`; the rest of its operations moved to six parts it
  reaches as attributes, and the old calls go with no alias. `nanopnp` exports the parts' classes,
  `ProjectModels`, `ProjectStudies`, `ProjectRuns`, `ProjectInputs`, `ProjectStorage` and `ProjectWindow`.
  Old call to new:
  - `models`: `new_model` → `models.new`, `derive_model` → `models.derive`; `set_value`, `set_exposed`,
    `save_variant`, `build_case`, `charge_case`, `physics_case`, `molecular_for`, `choose_physics` and
    `set_built_with` keep their names under `models`.
  - `studies`: `study` → `studies.case`, `new_study` → `studies.new`, `set_study_value` → `studies.set_value`,
    `study_values` → `studies.values`; `set_variable` → `studies.set_variable`.
  - `runs`: `runs` → `runs.of`, `run_state` → `runs.state`; `sweeps`, `rebuild`, `new_comparison`, `comparison`
    and `set_comparison` keep their names under `runs`.
  - `inputs`: `add_input` → `inputs.add`, `input_path` → `inputs.path_for`; `linked` and `embed` keep their
    names under `inputs`.
  - `storage`: `kept_artefacts` → `storage.kept`, `store_usage` → `storage.usage`, `clean_store` →
    `storage.clean`.
  - `window`: `current`, `layout`, `settings`, `save_setting`, `open_item` and `save_layout` keep their names
    under `window`; `open_items`, which nothing read, goes.
- **Added** (FR-27; VER-64): `Session.inputs(case, stage)` and `nanopnp.pipeline.run.stage_inputs` hand one stage
  what a run hands it, writing no run directory. A stage reads only what it is handed and builds no upstream stage:
  the solve, charge, field, QoI and report stages handed less refuse with `UnknownNameError` naming the artefact.
  `MeshStage` moves from `nanopnp.mesh.ingest` to `nanopnp.mesh.stage`.
- **Changed** (QR-14; MOD-08): one registry shape, `nanopnp.core.registry.Registry`, with `register`, `names`,
  `get`, `find`, `options` and `scoped`; it names its extension door and the case paths it serves, and refuses a
  duplicate or an unknown name in one wording. The registries are `physics.registry.MODELS`,
  `materials.models.CORRECTION_MODELS`, `physics.steric.STERIC_MODELS`, `physics.stabilisation.STABILISATIONS`,
  `numerics.linear.SOLVERS`, `mesh.meshers.MESHERS`, `post.outputs.OUTPUTS`, `charge.fields.CHARGE_FORMS`,
  `materials.forms.CORRECTION_FORMS` and `core.stages.STAGES`. `pipeline.checks.REGISTRIES` lists those a case
  names, which the case check and the manifest's extensions read (FR-25).
- **Changed** (VER-93; RUL-7.07-2): a case whose `physics.names` gives a field the name of a number of the run's
  record is refused at resolution, naming the number's key and `physics.names`: the numbers every run writes, such
  as `bias` (`bias_V`) and `clamp_activations`, and those of each output in `outputs`, such as `current` where
  `outputs` selects `current`. Such a case used to solve, and every read of its run's definitions then refused.
  An output states the record keys it writes, `Output.keys`: one that extracts and states none, or states a key
  stage 11 writes for every run, is refused at registration, and stage 11 refuses a key an output writes beyond
  them, naming the output. `Registrar.output` takes `keys`; an extension registering an extracting output adds
  `keys={...}` to its call.
- **Changed** (RUL-7.07-3): `Registrar.API_VERSION` is 0, and stays 0 through every change before v1.0, each break
  listed here with its migration. An extension declares `registrar.written_for(0)`; one declaring 1 is refused.
- **Changed** (RUL-7.07-4): a stage of one's own emits an artefact of schema `nanopnp/stage/<name>/v0.8`, where it
  emitted `nanopnp/stage/<name>/v1`, so each such stage misses the store once and runs again. An entry stored at
  `v1` is kept until a clean-up removes it.
- **Removed** (code; QR-14): each registry's `registered_*` and plain `register*`: `physics.registry.register_model`
  and `registered_models`, `materials.models.register` and `registered_models`, `physics.steric.register_steric_model`,
  `registered_steric_models` and `OFF`, `physics.stabilisation.register` and `registered_stabilisations`,
  `numerics.linear.register_solver` and `registered_solvers`, `mesh.meshers.register_mesher` and
  `registered_meshers`, `post.outputs.register_output` and `registered_outputs`, `charge.fields.register_form`,
  `form_charge_parameter` and `registered_forms`, `materials.forms.FORMS` and `FORM_PARAMETERS`, and
  `core.stages.register` and `registered_stages`, which `core.stages.descriptions` replaces. `X.names()`,
  `X.get(name)` and `X.register(name, entry)` take their place.
- **Removed** (code): the names nothing read. `core.paths.PACKAGE_ROOT`, `density.radii.RADII_SCHEMA`,
  `geometry.outlines.RegionOutlines.chord_nm`, `geometry.profile.PoreProfile.require_reference`,
  `io.case_paths.field_bounds`, `io.manifest.deviations_group`, `mesh.defaults.DEFAULT_WALL_H_NM`,
  `numerics.linear.mesh_size_report`, `plot.data.default_potential_range_mV`, `post.qoi.summarise`,
  `validation.attribution.DELTA_LABELS` and `read_report`, `validation.comsol.PROBE_FIELDS`,
  `validation.costs.A16_IO`, `validation.modularity`'s `StageConformance.has_run`, `Surface.module_differs`,
  `stale_release_literals`, `requirement_releases`, `release_pairing_mismatches` and `tagged_releases`,
  `gui.charge.ChargeMap.plane_row`, and `gui.geometry.ImageModel.pixel_centre` and `pixel_of`.
