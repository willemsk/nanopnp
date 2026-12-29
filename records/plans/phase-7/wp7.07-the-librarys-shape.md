# WP7.07 — The library's shape

**Status: delivered, 3 December 2026.**
`Project` keeps twelve members and reaches six parts, `models`, `studies`, `runs`, `inputs`, `storage` and
`window`, in `api/project/`; the old calls went with no alias, listed old to new in `changelog.d/wp7.07.md`
(RUL-7.07-1; D1, D2). No stage builds its upstream: a stage handed less refuses naming the artefact, and
`Session.inputs` hands one stage what the walk hands it (FR-27; VER-64: `tests/tier1/test_stage_conformance.py`).
Ten registries share `core.registry.Registry` (QR-14; MOD-08 fixed: `tests/tier1/test_registry.py`), and
`pipeline.checks.REGISTRIES` feeds the case check and the manifest's extensions (FR-25:
`tests/tier1/test_extensions.py`). The dead code went. Live: a new registry is a `Registry` with its door and case
paths, and one a case names joins `REGISTRIES`; WP7.08's three doors take this shape. A stage reads only its
inputs. A script calls a part of the project. An output states the record keys it writes, and resolution refuses a
field named as a number of the record (RUL-7.07-2; REV-7.18-2 fixed; VER-93 (c): `tests/tier1/test_names.py`). The
extension interface is 0 until v1.0, and a stage of one's own writes `nanopnp/stage/<name>/v0.8` (RUL-7.07-3,
RUL-7.07-4).

Planned on 3 December 2026 on the code at `b75f975`, under `/np-carry`: the draft by Fable 5.2 at high effort, the
rest by Opus 5.5 at high effort; item 10 added the same day by Opus 5.5 at high effort, on `494d7d52`, and its version revised by Opus 5.5 at high
effort on `622424d6` (RUL-7.07-3) and the old tags on `bf7d409b` (RUL-7.07-4). It inherits
WP7.02's error classes, with which the registries and stages refuse.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** Four tidy-ups inside the library, before the workbench is rebuilt on it. The project
interface, one class with forty-nine operations, becomes a small project with six named parts: models, studies,
runs, inputs, storage and the window's state. A script then asks the models part to set a value. Each step of the
pipeline takes what it needs from the walk and no longer rebuilds an earlier step. The ten lists of things a case
can name get one shape, so the next package adds three more without new plumbing. Code that nothing reads goes.
No number or screen changes. A field renamed as a number of the run's record, such as bias, is refused before the
run.

**Cost.** One or two carried sessions, six to ten agent hours; your touch is the package's merge. A script
written against the old project calls needs the renames, which the release notes list.

**What could go wrong.** A restructure could move a number: the stored runs are compared as after every package.
A renamed call fails at once and by name. An installed extension could go unrecorded if one list were missed: a
test checks each list. An extension written for the interface's old number, 1, is refused by name: the number
becomes 0, as every version stays below 1 until the first stable release. A stage of one's own's saved results are
made again once, as its format label becomes 0.8.

**Your call.** Nothing is open here. You ruled the project's split, the fix of a renamed field, every version
below 1, a stage of one's own's label renumbered here and the cache's internal labels kept. *Recommendation:* merge the package.

## Execution brief

**Scope.** The survey's steps R6, R7, R8 and R10: `Project` split; no stage builds its upstream stages; one
registry shape, each registry naming the case paths it serves; the dead code swept. No case, key, record, door
or screen changes; a script's calls on `Project` do (D1). Pulled in before the ship: REV-7.18-2, which refuses a
case and changes the output door (D9).

**Dependencies.** WP7.02 and WP7.06, merged.

**Pointers.** FR-25; FR-27; IF-01's NOTE; QR-14; §5.5; §5.3.5; VER-56; VER-61; VER-62; VER-64; the
[survey](../../../docs/project/architecture-survey.md)'s *The library core*; MOD-08 (§8.2.8 H5; §8.2.50 AZ4; §8.2.53
BC7); §8.2.62 BL1, BL8; §8.2.51 BA7; §8.2.6 F4; §8.2.47 AW11 with REV-274; §8.2.13 N1; RUL-7.07-1, D1's
ruling; REV-7.18-2 with RUL-7.07-2, D9's, which amended §5.3.1's NOTE on `physics.names`, §5.5 and VER-93 with
item 10, RUL-7.07-3, which amended §2.7's Versioning NOTE and §5.5's version, and RUL-7.07-4, which amended them for a stage of
one's own's schema. The plan bears no identifier; the build moves the specification's pointers to a
renamed name (D7).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. `Project`'s split | Six parts reached from the project: `models`, `studies`, `runs`, `inputs`, `storage`, `window`. `Project` keeps `create`, `open`, `root`, `name`, `items`, `path`, `session`, `import_case`, `export`, `problems`, `changes` and `reset`. A part's method drops the word its part says (`studies.new`), and the old names go at once. `nanopnp.PUBLIC` gains the six classes, `ProjectModels` to `ProjectWindow` | 49 members on one class (the survey's §1, high); BL1; F4; Phase 8 rewrites the shell's 120 calls anyway. Ruled by the author, RUL-7.07-1 |
| D2. Its modules | `api/project/`: `Project` in its `__init__`, the folder's state in `folder.py`, a module per part, `transfer.py` for import and export, `problems.py`. No part imports the package | VER-61's module graph gives an importer no edge to its own ancestors. Decided by the plan |
| D3. A stage's upstream | A stage reads a declared input with `inputs.require`, an optional one with `upstream.get`, and constructs no other stage; handed less, it refuses naming the artefact. `Session.inputs(case, stage)` walks what the stage reads and returns its `StageInputs` (FR-27). `MeshStage` moves to `mesh/stage.py` | The phase entry (R7); a second route to an artefact can key apart from the walk's. Decided by the plan |
| D4. One registry shape | `core.registry.Registry[T]`: `register`, `names`, `get`, `find`, `options`, `scoped`. It states its noun, its door (the registrar's kind, or none) and its case paths; with a door it loads the extensions on every read; it writes the duplicate and the unknown-name refusal once. Ten registries move onto it, and each home's `registered_*` and plain `register_*` go. The registrar's doors and `API_VERSION` stay | MOD-08, brought forward (AZ4; BC7); BL8; AZ3. Decided by the plan |
| D5. The registries a case names | `pipeline.checks.REGISTRIES`: `registry_options`, `check_document` and `pipeline.case._extensions` read each registry's paths and door from it, where three maps are written by hand | A registry `_extensions` misses leaves an extension out of the manifest and the keys (FR-25). Decided by the plan |
| D6. The dead code | A name no module, test, script or page reads goes, with what it alone reads, by the list in *Implementation details*; `post.qoi.summarise`, read by one test, with it. Held: `gui.charge`'s `ProtonationView` and `ChargeView` with their loaders, and `QualityReport`'s two worst-element indices (AW11; REV-274); `post.forces.surface_force` (WP7.09); `gui.web.builds.ToolModel` (the survey's seam) | The phase entry (R10). Decided by the plan |
| D7. What breaks | D1's calls, listed old to new in `changelog.d/wp7.07.md`; the specification's 35 pointers to a renamed name move in the commit that renames it. `Session.inputs` is added. VER-62's walks hold 10⁻⁸ | F4; IF-01's NOTE. Decided by the plan |
| D8. The tests | New: the registry's mechanism, D5's guard, each stage's refusal of a missing input, `Session.inputs` against the walk's key. A test that reached a stage's own build takes `pipeline.run.stage_inputs` and keeps every assertion; two tests of the removed builds go | §8.2.13 N1. Decided by the plan |
| D9. A name a number of the record holds | `Output.keys`: the record keys an output's extractor writes, required where it extracts; stage 11 refuses a key outside them. `check_names` reserves the symbols of the keys stage 11 always writes and of each selected output's, refusing with `physics.names`. `Registrar.output` takes `keys`, a break listed in the changelog; `API_VERSION` becomes 0, not 2, and stays 0 through every break until v1.0, so an extension declaring 1 is refused. A stage of one's own writes `nanopnp/stage/<name>/v0.8`; the hash's prefix and the charge stage's three tags keep `v1` | REV-7.18-2; §5.3.1's NOTE; §5.5; §2.7's Versioning NOTE. Ruled by the author, RUL-7.07-2 to RUL-7.07-4 |

### Grounding

Each fact is read on `b75f975`.

**D1, D2.**

- `api/project.py` is 1,931 lines; `Project` holds 49 public members and 30 private methods under ten section
  comments: items, comparisons, the store, inputs, import, models, studies, the changed list and the problems,
  export, the index. Its state is `_root`, `_file` (an `io.project.ProjectFile`) and `_built`, a cache that
  `_built_stages` alone reads.
- Callers: 120 calls of a `Project` method in 19 modules of `gui/` and `cli/`, 137 in seven test files;
  no page of `docs/guide/`, example or notebook calls one. The module's importers take `Project` (23),
  `ProjectError` (6), `BUILD_UPTO` (3), `own_outline` (2), `Problem` (2), `StudyValue` and `RunState`.
  `tests/tier1/test_project.py` patches `nanopnp.api.project.shutil.copytree`.
- `Project.open_items` has no reader in `src/` or `tests/`.
- The specification names a `Project` method 31 times: 26 as `Project.<method>`, in
  `05-software-design/03-1-case-file.md` (7), `03-2-artefacts.md` (1), `03-5-project-folder.md` (17) and VER-60
  (`Project.charge_case`), and five bare in `03-1-case-file.md`, beside one; `docs/design/workbench.md` once.
- `core/public.py:PUBLIC` maps a name to its defining module; `nanopnp/__init__.py` mirrors it under
  `TYPE_CHECKING`; `cli/reference.py:render_api_reference` writes `::: <module>.<name>` under
  `API_SECTIONS[module]`, a `KeyError` for a module without a row.
- `validation/modularity.py:module_graph(packages=True)` adds an edge to each package on the way to a target
  unless the importer is that package or inside it. Every `__init__.py` of a subpackage is one docstring today
  but `structure`, `plot` and `cli`.
- Cross-part calls: `kept_artefacts` calls `build_case` and `charge_case`; the import calls `add_input` and
  `input_path`; `_problems_of`, `changes` and `reset` call `study`; `_checked_write` calls `_build_case`.

**D3.**

- Four places build an upstream artefact a caller did not hand in. `solve/stage.py:SolveStage._prepare`:
  `MeshStage().artefact(ingested)`, `MaterialsStage().run(...)` and `FieldStage().artefact(...)`.
  `charge/stage.py:FieldStage._prepare`: `MeshStage().artefact(ingested)`. `post/stage.py:_solution`, called by
  `QoIStage._prepare` and `ReportStage._hashes`: `SolveStage(...).run` or `.key`. Both of those take the case's
  hash from `CaseArtefact(inputs.resolved.document)` where `upstream` holds no `case`.
- The walk never reaches them: `pipeline/run.py:_Walk.inputs` hands `offered(name, artefacts)`, each declared
  input the walk built, and `selected_stages` keeps `charge` wherever a case supplies or deposits a field.
- Measured with each build replaced by a raise: 64 tests of the default selection reach one, in
  `tests/tier1/test_charge_stage.py`, `test_qoi_stage.py`, `test_solution_state.py`, `test_solve_hook.py`,
  `test_stage_workspace.py` and `tests/tier2/test_artefact_cache.py`, most through a module fixture; 2,001 pass.
  Two test the builds themselves: `test_ver26_the_key_is_the_same_whether_or_not_stage_8_was_supplied` and
  `test_ver25_the_report_stage_hands_its_workspace_to_the_solve_it_runs`; neither clause states the build.
- `io/artefact.py:StageInputs.require` raises `UnknownNameError` naming the artefact and what the inputs carry.
- `pipeline/run.py:stored_upstream` returns the artefacts a walk hands `feeding` from the store alone, over
  `selected_stages(resolved, feeding)[:-1]`; `_walk` builds each stage in its loop through `_resolve_stage`.
  `api/sweep.py` keys a parent's solve on `stored_upstream`, which stays.
- `mesh/ingest.py` (787 lines) holds `MeshStage` from its line 592 on, with two imports of `mesh.generate`
  inside methods; `mesh/generate.py` imports `mesh.ingest` at module scope. `MeshStage` is imported by
  `charge/stage.py`, `solve/stage.py` and seven test files, and registered as `"nanopnp.mesh.ingest:MeshStage"`.
  `deployed_mesh` reads a supplied file whatever artefact it is handed.
- No page of `docs/guide/` constructs `StageInputs`. `tests/conftest.py:cylindrical_pore_case` is a case on a
  supplied mesh; `Case.cylinder` generates its own.

**D4, D5.**

- Ten registries, eight shapes of entry: `core/stages.py:_REGISTRY` (`StageEntry`, in walk order);
  `physics/registry.py` (`_Registration`); `materials/models.py` (a builder, `none` among them, beside
  `core.paths.available_corrections()` and a name ending `.yaml`, read as a path); `physics/steric.py` (a form;
  `none` refused); `physics/stabilisation.py`; `numerics/linear.py` (`sparsecholesky` refused);
  `mesh/meshers.py`; `post/outputs.py` (`Output`); `charge/fields.py:_FORMS` with `_CHARGE_PARAMETERS`;
  `materials/forms.py:FORMS` with `FORM_PARAMETERS`, closed mappings.
- The first seven but the stages call `core.extensions.load()` in each reader; the stages and the two kinds of
  form do not, and no door reaches them (WP7.08 adds a stage's and a charge form's).
- The map from a case path to its registry is written three times: `pipeline/checks.py:registry_options`,
  `check_document`'s six blocks, and `pipeline/case.py:_extensions`' set of `(kind, name)` pairs.
  `check_document` does not check a correction model's name: `io.case.CaseDocument._check_installed` does.
  `mesh/generate.py` and `io/case.py` call `extensions.used` with a kind written as a literal.
- `Registrar`'s seven doors record the kinds `model`, `correction_model`, `steric_model`, `stabilisation`,
  `solver`, `mesher` and `output`; `variant` records `model`.
- Tests copy or edit a registry's dict in 17 places (`monkeypatch.setattr(module, "_REGISTRY", dict(...))`,
  `del`, `pop`) and read one in two.
- `validation/modularity.py:_called` returns a call's attribute name; `_registered_stages` reads calls named
  `register` whose first argument is a `StageDescription(...)` call and second a string; `EXTENSION_POINTS`
  reads each home's members by `call:<function>` or `assign:FORMS`.
- `physics/steric.py:OFF` and `materials.electrolyte.NO_STERIC_MODEL` are the same `"none"`.
- The specification names a registry's function four times: `core.stages.register` in §5.5, `register` in
  VER-64, `register_solver("sparsecholesky", …)` and `registered_meshers()` in VER-66. No page of `docs/guide/`
  and no concept names one.

**D6.**

- A fixpoint over the syntax trees, tests and scripts counted as readers, leaves the names listed in
  *Implementation details* unread; none is named in `specification/`, `knowledge/` or `docs/guide/`.
- `post.qoi.summarise` is read by `tests/tier1/test_qoi.py` alone. `post.fields.joint_range`, which the survey
  lists, is read by `gui/web/analysis.py`.
- AW11: "`ProtonationView` and `ChargeView` stay in `gui/charge.py`", for REV-274's details, placed in Phase 8.

**D9**, read on `494d7d52`.

- `post/outputs.py:Output` has no keys; `register_output` went with item 3, and an output registers by
  `OUTPUTS.register` or `Registrar.output`. The extractors: `current` writes `current_A`, `currents_A`,
  `conductance_S`; `transport_numbers` `transport_number`, `currents_A`; `eof_rate` `eof_m3_s`; `analyte_force`
  `analyte_force`, `extension_shell_nm`. `rectification`, `fields`, `test_model_interface.py`'s `probe`
  and `test_extensions.py`'s door call extract nothing.
- `post/stage.py:_ALWAYS` holds `bias_V`, `clamp_activations`, `route_agreement`, `routes_checked`,
  `stabilisation_currents_A`, `two_pi_included`; `QoIStage.run` adds `indicator_band_nm`, then each output's
  extraction, refusing one that overwrites those.
- `RunData._numbers` hands the record's finite numbers to `for_fields(numbers=)`, which refuses, after `field_names`,
  a number whose symbol (`bias`, `current`, `eof`, …) a field holds, with no hint. Read in another run's names
  (RUL-7.18-2), a number the first case did not select is refused so, naming both.
- `pipeline/checks.py:check_names` calls `field_names(field_keys(model), document.physics.names)`, after
  `check_document` refuses an unregistered output. `field_names`' `owners` start with `r`, `z` and the library's
  names, and a clash gets the hint "Give another name in physics.names.".
- `Registrar.API_VERSION` is 1; `written_for(1)` is in `tests/conftest.py`, `tests/tier2/test_installed_package.py`
  and twice in `docs/guide/extensions.md`, whose door table lists `output`'s arguments, whose "It is 1" and rise
  rule restate §5.5, and whose refusal example reads `interface 2; this nanopnp provides 1`. The class's docstring
  states the rise; `.claude/rules/python.md`'s restructuring line raises it with a break. `test_extensions.py`
  declares `API_VERSION + 1`, which at 0 is 1, the refusal RUL-7.07-3 names.
- `pipeline/extension.py:FunctionStage.schema` is `nanopnp/stage/{name}/v1`, which `core/hashing.py:content_hash`
  hashes into the stage's key. `io/store.py:_SCHEMA_PATTERN` matches a one-word family alone, so no `nanopnp/stage/`
  entry is stale at any version. `tests/tier1/test_store.py` writes `nanopnp/stage/x/v1` four times; no other test,
  guide page or example names the schema.
- `cylindrical_pore_case` selects `[current, transport_numbers, eof_rate]`; `test_names.py`'s VER-93 (c) test is
  parametrised on `(table, clash)`; `test_qoi_stage.py`'s MOD-09 test registers `probe` in `OUTPUTS.scoped()`.

### Implementation details

**Item 1, the stages.** In `pipeline/run.py`, move the body of `_walk`'s loop that builds one stage into a
helper, and add `stage_inputs(document, stage, *, store=None, base=None, stages=None, resolved=None,
cancel=None) -> StageInputs`: a `_Walk` as `run_document` makes it, the helper over
`selected_stages(resolved, stage, stages=own)[:-1]`, then `walk.inputs(stage)`; it writes no run directory and
removes its scratch as `run_document` does. `Session.inputs(case, stage)` calls it with the session's store and
own stages. In the stages: `SolveStage._prepare` takes `mesh` and `materials` by `require`, `charge` by
`upstream.get`, and builds none; `FieldStage._prepare` requires `mesh`; `post/stage.py:_solution` goes, its
callers requiring `solve`; `QoIStage._prepare` and `ReportStage._hashes` require `case`. `mesh/stage.py`, new,
takes `MeshStage` whole and imports `mesh.generate` at module scope; `MESH_PAYLOAD` and `deployed_mesh` stay in
`mesh/ingest.py`; the registry's target becomes `"nanopnp.mesh.stage:MeshStage"`.

**Item 2, `core/registry.py`.**

```python
class Registry(Generic[T]):
    def __init__(
        self,
        noun: str,
        *,
        door: str | None = None,
        case_paths: tuple[str, ...] = (),
        first: str | None = None,
        admit: Callable[[str, T], None] | None = None,
        found: Callable[[], Iterable[str]] | None = None,
    ) -> None: ...
```

`register` calls `admit`, which raises to refuse, then refuses a taken name with
`InvalidValueError(f"{noun} {name!r} is already registered")`. `names()` is the sorted union of the registered
names and `found()`; `order()` the registered names as registered. `find` returns the entry or None; `get`
raises `UnknownNameError(f"unknown {noun} {name!r}; the registered ones are {…}", case_paths=case_paths)`.
`options()` is `names()` with `first` moved to the front, added where it is no member. `used(name)` is
`extensions.used(door, name)`, None without a door. `scoped()` is a context manager that restores the entries
on exit. Every reader calls `extensions.load()` first where `door` is set.

**Items 3 and 4, the registries.**

| Constant, home | Entry | Door | Case paths | Notes |
|---|---|---|---|---|
| `MODELS`, `physics/registry.py` | `Model(builder, declaration)` | `model` | `physics.model` | `admit`: `register_model`'s three checks |
| `CORRECTION_MODELS`, `materials/models.py` | builder | `correction_model` | `electrolyte.corrections.<p>.model`, each `p` of `CORRECTION_PROPERTIES` | `first="none"`; `found=available_corrections`; `_resolve` keeps the file routes on `find` |
| `STERIC_MODELS`, `physics/steric.py` | form | `steric_model` | `electrolyte.corrections.steric.model` | `first=NO_STERIC_MODEL`; `admit` refuses it; `OFF` goes |
| `STABILISATIONS`, `physics/stabilisation.py` | builder | `stabilisation` | `numerics.stabilisation` | |
| `SOLVERS`, `numerics/linear.py` | builder | `solver` | `numerics.linear.solver` | `admit` refuses `sparsecholesky` |
| `MESHERS`, `mesh/meshers.py` | builder | `mesher` | `numerics.mesh.backend` | |
| `OUTPUTS`, `post/outputs.py` | `Output` | `output` | `outputs` | `admit`: `register_output`'s two checks |
| `CHARGE_FORMS`, `charge/fields.py` | `Form(builder, charge_parameter)` | none | none | |
| `CORRECTION_FORMS`, `materials/forms.py` | `Form(function, parameters)` | none | none | `FORMS` and `FORM_PARAMETERS` go |
| `STAGES`, `core/stages.py` | `StageEntry` | none | none | `admit`: `register`'s input, optional-input and weight checks; `walk_order` is `order()` |

A caller writes `X.names()` for `registered_x()`, `X.get(name)` for a bare lookup and `X.register(name, entry)`.
The functions that build stay: `physics.registry.create`, `declaration`, `coupled_variant` and
`register_variant`, `materials.models.create`, `stabilisation.create`, `create_solver`, `check_solver`,
`rejection`, `create_mesher`, `create_form`, `provided`, `core.stages.create` and `describe`. `Registrar`'s
doors build the entry and keep their signatures. `pipeline/checks.py`: `REGISTRIES = (MODELS, MESHERS,
STABILISATIONS, SOLVERS, STERIC_MODELS, CORRECTION_MODELS, OUTPUTS)`; `registry_options(path)` returns
`registry.options()` of the registry naming `path`, and keeps its line for `electrolyte.parameters`;
`check_document` loops over `REGISTRIES` but `CORRECTION_MODELS`, reading each path with
`io.case_paths.value_at`, a list's members one by one: a value outside `options()` is the problem
`f"{path} {value!r} is not a registered {noun}. Use one of: {…}."`, and a solver `rejection` names
`f"{path} {value!r} is not usable: {reason}."`, as today. `_extensions` takes `registry.used(value)` of the
same values over all seven. `mesh/generate.py` reads `MESHERS.used(backend)`; `io/case.py`, below `materials`,
keeps its literal kind. A test replaces its dict edits by `with X.scoped():`. `validation/modularity.py`:
`EXTENSION_POINTS` reads `call:register` in each home, and `_registered_stages` the new call. The
specification's four pointers become `SOLVERS.register("sparsecholesky", …)` and `MESHERS.names()` (VER-66) in
item 3, `core.stages.STAGES.register` (§5.5) and `STAGES.register` (VER-64) in item 4.

**Item 6, `api/project/`.** `folder.py`: `ProjectFolder(root, file)` with `path`, `names`, `store`, `write`
(`write_project`), and today's `_index`, `_bodies`, `_put_item`, `_write_item`, `_resolved` and `_free_name`.
Each part is a class over the folder, `Project<Part>` (`ProjectModels`, `ProjectStudies`, `ProjectRuns`,
`ProjectInputs`, `ProjectStorage`, `ProjectWindow`), built once in `Project.__init__` and read as an attribute.

| Part | Module | Methods, old name where it changes |
|---|---|---|
| `models` | `models.py` | `new` (`new_model`), `derive` (`derive_model`), `set_value`, `set_exposed`, `save_variant`, `build_case`, `charge_case`, `physics_case`, `molecular_for`, `choose_physics`, `set_built_with` |
| `studies` | `studies.py` | `case` (`study`), `new` (`new_study`), `set_value` (`set_study_value`), `set_variable`, `values` (`study_values`) |
| `runs` | `runs.py` | `of` (`runs`), `sweeps`, `state` (`run_state`), `rebuild`, `new_comparison`, `comparison`, `set_comparison` |
| `inputs` | `inputs.py` | `add` (`add_input`), `linked`, `embed`, `path_for` (`input_path`) |
| `storage` | `storage.py` | `kept` (`kept_artefacts`), `usage` (`store_usage`), `clean` (`clean_store`); takes `models` |
| `window` | `window.py` | `current`, `layout`, `settings`, `save_setting`, `open_item`, `save_layout`; `open_items` goes |

`transfer.py` holds `import_case` and `export` as functions of the folder and the parts they call, and
`problems.py` `changes`, `reset` and `problems`; `Project`'s twelve methods call them. The package's `__all__`
is `Problem`, `Project`, `ProjectError`, `RunState`, `StudyValue`, `BUILD_UPTO`, `own_outline` and the six
classes. `PUBLIC` maps each class to its module, `API_SECTIONS` gives each module "Projects", and
`nanopnp/__init__.py` mirrors them. Item 6 leaves each old method on `Project` as a one-line call of its part,
so its commit passes with no caller changed; item 7 moves the callers and deletes them.

**Item 7, the callers.** By the table above, `project.<old>(` becomes `project.<part>.<new>(` in
`src/nanopnp/gui/`, `src/nanopnp/cli/workbench.py` and `tests/`; `test_project.py`'s patch names the module
that calls `shutil.copytree`. The specification's 31 pointers and the one of `docs/design/workbench.md` become
`Project.<part>.<new>`. Then the one-line methods go.

**Item 8, the sweep.** Delete, with its `__all__` row: `core.paths.PACKAGE_ROOT`; `density.radii.RADII_SCHEMA`;
`geometry.outlines.RegionOutlines.chord_nm`; `geometry.profile.PoreProfile.require_reference`;
`io.case_paths.field_bounds`; `io.manifest.deviations_group`; `mesh.defaults.DEFAULT_WALL_H_NM`;
`numerics.linear.mesh_size_report`; `plot.data.default_potential_range_mV`; `post.qoi.summarise` and its test;
`validation.attribution.DELTA_LABELS` and `read_report`; `validation.comsol.PROBE_FIELDS`;
`validation.costs.A16_IO`; `validation.modularity`'s `StageConformance.has_run`, `Surface.module_differs`,
`stale_release_literals`, `requirement_releases` and `release_pairing_mismatches`;
`gui.charge.ChargeMap.plane_row`; `gui.geometry.ImageModel.pixel_centre` and `pixel_of`. After each, delete a
private name or constant of the same module that nothing then reads; `uv run ruff check .` and
`uv run mypy src/` find a reader that was missed.

**Item 10, the record's numbers.** `post/outputs.py`: `ALWAYS_KEYS`, `_ALWAYS` with `indicator_band_nm`, which
`post/stage.py` imports; `Output.keys: frozenset[str] = frozenset()`, which `_admit` refuses empty beside `extract`
or holding a key of `ALWAYS_KEYS`; the four extractors state their keys, `_picking` reading the same tuple; and
`record_keys(words)`, `ALWAYS_KEYS` with each word's `OUTPUTS.get(word).keys`. `QoIStage.run` refuses
`set(extracted) - output(word).keys` with `ComputedValueError` naming the output and the keys.
`post/definitions.py:field_names(keys, names, *, numbers: Iterable[str] = ())` first adds
`owners[symbol(key)] = f"the record's number {key!r}"`; `for_fields` passes its numbers' keys and `check_names`
`record_keys(document.outputs)`. `Registrar.output` takes `keys`; `API_VERSION = 0`, docstring as §5.5;
`written_for(0)` in four places and the guide's text and refusal (`interface 1; this nanopnp provides 0`)
follow, as do `FunctionStage.schema`, `nanopnp/stage/{self.name}/v0.8`, and `test_store.py`'s four entries.
`changelog.d/wp7.07.md` drops "case file" and the registry line's last sentence, and gains **Changed** lines for
RUL-7.07-2 to RUL-7.07-4. REV-7.18-2 takes `status: fixed` and a `ruling:` as REV-p660-1's.

### Work items

- [x] 1. `src/nanopnp/pipeline/run.py`, `api/session.py`, `solve/stage.py`, `charge/stage.py`, `post/stage.py`,
  `mesh/stage.py`, `mesh/ingest.py`, `core/stages.py`, the six test files of D3's third fact, the seven that
  import `MeshStage`, and `tests/tier1/test_stage_conformance.py`: no stage builds its upstream (D3); done when
  those test files and `tests/tier1/test_layering.py` pass. **Executor:** main
- [x] 2. `src/nanopnp/core/registry.py`, `tests/tier1/test_registry.py`: the registry (D4); done when
  `tests/tier1/test_registry.py` passes. **Executor:** main
- [x] 3. The seven registries with a door, `pipeline/registrar.py`, `pipeline/checks.py`, `pipeline/case.py`,
  `mesh/generate.py`, their callers and tests (D4, D5); done when `tests/tier1/test_extensions.py`,
  `test_backend_registries.py`, `test_model_interface.py`, `test_physics_models.py`, `test_corrections.py`,
  `test_linear_solver.py`, `test_qoi_stage.py`, `test_case_leaves.py` and `test_nernst_planck.py` pass.
  **Executor:** main
- [x] 4. `charge/fields.py`, `materials/forms.py`, `materials/corrections.py`, `core/stages.py`,
  `validation/modularity.py` and their tests (D4); done when `tests/tier1/test_stages.py`,
  `test_stage_conformance.py`, `test_run.py`, `test_stage_workspace.py`, `test_library_behaviour.py`,
  `test_corrections.py` and `test_field_frame.py` pass. **Executor:** main
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. `src/nanopnp/api/project/`, `core/public.py`, `nanopnp/__init__.py`, `cli/reference.py`: the package
  and its parts (D1, D2); done when `tests/tier1/test_project.py`, `test_models.py`, `test_study.py`,
  `test_store.py`, `test_public_api.py` and `test_layering.py` pass. **Executor:** main
- [x] 7. The callers and the pointers (D1, D7); done when the files of item 6, `tests/tier1/test_gui_screens.py`,
  `test_gui_settings.py`, `test_meso_charge.py`, `test_analysis.py` and `test_physics_model.py` pass, and
  `uv run just docs` builds. **Executor:** `general-purpose` on Sonnet, high effort
- [x] 8. The sweep (D6); done when the code and review say so. **Executor:** `general-purpose` on Sonnet, high
  effort
- [x] 9. `changelog.d/wp7.07.md`, MOD-08's row of `docs/project/modularity-findings.md` and its Outcome in
  `docs/project/modularity.md`, `docs/guide/python.md` (`Session.inputs`), this plan's Outcome and
  `docs/plans/phase-7/current.md` (D7); done when the land's push gate passes. **Executor:** main

> **Outcome — built as planned, with four additions.** `core.stages.descriptions` lists the stages by number where
> `registered_stages` did; `pipeline.checks.selected_values` reads a registry's values from a case, for
> `check_document` and `_extensions` alike; `charge.fields.Form` is the charge registry's entry. The sweep also
> took what it left unread: `validation.modularity.tagged_releases`, its `MILESTONE`, `FR_ID`, `REQUIREMENT_ROW`,
> `Surface`'s two module fields and four unused imports. `docs/design/kernel.md`'s mention of `register_model` stays, a
> record of WP6.17. Item 7's done-criterion ran the eleven test files with a browser on 8 workers: 247 passed in
> 407 s; item 8's, 281 passed. Each item's test files passed before its commit; the land runs Tiers 1 and 2 and
> VER-62's walks at 10⁻⁸.

- [x] 10. The files of item 10's details, `tests/tier1/test_names.py`, `test_qoi_stage.py` and this plan's Outcome:
  a name a number of the record holds (D9); done when `tests/tier1/test_names.py`, `test_qoi_stage.py`,
  `test_extensions.py`, `test_model_interface.py` and `test_store.py` pass and the land's push gate, with
  `tests/tier2/test_installed_package.py`, passes. **Executor:** main

> **Outcome — built as planned, with three additions.** `_admit` also refuses an output stating a key of
> `ALWAYS_KEYS`, so stage 11's refusal of a key beyond an output's own replaces its check of an overwrite.
> `docs/guide/case-files.md` lists a number of the record among the refused names. `test_extensions.py` declares the
> literal 1 and reads the literal 0, so it asserts the version. `docs/design/kernel.md`'s `API_VERSION`, 1, stays, a
> record of WP6.17. The five test files of the done-criterion: 108 passed in 15.5 s on 8 workers;
> `tests/tier2/test_installed_package.py`, 4 passed.

> **Outcome of the review.** Five findings, all confirmed and fixed by `np-reviewer` in `96d1c28d`, none left to the
> author: the first resolution of one correction file from two threads registered it twice (now under a lock), an
> unknown correction model's error named five case paths, WP7.06's release note and plan claimed tests of the
> display rules that `28ed8df` dropped, a lost comment on the protonation stage, and a stage named `field` in this
> package's note. Report: `docs/code_reviews/wp7.07.md`. Measured cost, against the estimate of six to ten agent
> hours: carry 1 session, 15 sub-agents, 3.4 agent hours, 13 touches; claude-fable-5-2 0.12 M out, 21 M cached,
> claude-opus-5-5 0.47 M out, 110 M cached, claude-sonnet-5-5 0.04 M out, 7 M cached.

### Verification

Tier 1 but the last row; each runs with `uv run pytest <file>`.

| Test file | Identifiers | Oracle | Tolerance |
|---|---|---|---|
| `tests/tier1/test_registry.py`, new | QR-14 | On a registry built in the test over a stub `ExtensionState`: a taken name is refused and its entry stays; `admit`'s refusal leaves the registry unchanged; an unknown name is refused with the registry's case paths; `names()` holds `found()`'s, and `find` of one is None; `options()` puts `first` first, a member or not; `order()` is the order registered; with a door each of `names`, `get`, `find`, `options` and `used` loads the extensions, without one none does; `scoped()` restores an added and a removed entry | exact |
| `tests/tier1/test_extensions.py` | FR-25; QR-14 | Every registry built with a door is in `REGISTRIES`; each door is a kind `Registrar` records; each case path is a field of the schema (`io.case_paths.field_at`). For each of the seven doors, a registration through an isolated registrar, selected by a case at the registry's path, is in `pipeline.case._extensions`' result. `Registrar.API_VERSION` is 0, and an extension declaring 1 is refused naming 1 and 0 (RUL-7.07-3) | exact |
| `tests/tier1/test_stage_conformance.py` | VER-64 | `key` raises `UnknownNameError` naming the artefact for the solve without `mesh` and without `materials`, the charge stage without `mesh`, the QoI stage without `solve` and without `case`, the report without `solve` and without `case`. On a case that supplies its mesh and on one that generates it, the solve's key from `Session.inputs(case, "solve")` has the hash of `Session.run(case, upto="solve")`'s artefact, and no run directory is written | exact |
| `tests/tier1/test_model_interface.py` | VER-56 | Unchanged, the names read from `MODELS` | as written |
| `tests/tier1/test_layering.py`, `test_backend_guard.py` | VER-61; VER-65 | The measured relation equals `modularity-layering.yaml`, the module graph acyclic with `api/project/` in it; a row that moves is edited in its commit | exact |
| `tests/tier1/test_stability_golden.py` | VER-62 | The push gate's two walks, on every land | 10⁻⁸ |
| `tests/tier1/test_names.py` | VER-93 (c) | Resolution refuses, naming the key and `physics.names` alone: `{phi: bias}` (`'bias_V'`, always written), `{c_Na: current}` and `{phi: eof}` (selected outputs), and `{phi: probe}` with an output `probe` stating `probe_A`, selected, in `OUTPUTS.scoped()` | exact |
| `tests/tier1/test_qoi_stage.py` | VER-93 (c); MOD-09 | The MOD-09 test's `probe` states `probe_A`; an output stating `probe_A` that also writes `stray_A` is refused by `QoIStage.run`, naming it and `stray_A` | exact |
| `tests/tier1/test_store.py` | FR-27 | Every assertion kept, its stage entries written at `nanopnp/stage/x/v0.8`: such an entry is not stale (RUL-7.07-4) | exact |
| `tests/tier2/test_artefact_cache.py` | VER-26; VER-27 | Every assertion kept on inputs from `stage_inputs`; `…whether_or_not_stage_8_was_supplied` goes with the build it tested | as written |

The five Tier 1 files of D3's third fact keep every assertion on inputs from `stage_inputs`;
`test_ver25_the_report_stage_hands_its_workspace_to_the_solve_it_runs` goes with the report's own solve. The
project's tests follow D1's names and keep every assertion.

### Out of scope

- A pore shape's, a charge form's and a stage's door: WP7.08, on D4's shape.
- The window's state in the project file and the comparisons' move to the results file: Phase 8.
- The deferred import between `api/session.py` and `api/sweep.py`: no step of the phase entry.
- `ProtonationView`, `ChargeView` and REV-274's five details: Phase 8's layers and polish pass.

### Open questions

None. The author ruled D1 (RUL-7.07-1) and D9 (RUL-7.07-2 to RUL-7.07-4).
