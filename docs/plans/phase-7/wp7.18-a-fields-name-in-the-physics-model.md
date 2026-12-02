# WP7.18 — A field's name in the physics model

**Status: a draft, not yet a plan; two decisions, D1 and D6, are with the author.**
Drafted on 2 December 2026 on the code at `2b8f851` by Fable 5.2 at high effort, under `/np-carry`. It inherits
WP7.05's definitions and its one maker of a field's symbol, `post.definitions.symbol`.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## Execution brief

**Scope.** A physics model names its solved fields. The case schema gains one key, `physics.names`, a table from
the name the library gives a field to the name the model gives it; the case file's format becomes
`nanopnp/case/v0.8`. A run carries the table in its own case file, a formula over the run reads each field by the
model's name, and the workbench's Physics suite gains a *Variable names* tool. No stage key reads the table, and
no stored number moves.

**Dependencies.** WP7.05, merged. None on another stream.

**Pointers.** RUL-7.05-1, RUL-7.05-4; RUL-P7.2-1; §3.1's NOTE on a definition over a solved run; §5.3.1's NOTEs
on the case schema's identifier and on `models:`; §8.2.6 F4 as §8.2.7 G6 refined it; IF-03; FR-32; FR-39; QR-13;
VER-47; VER-61; VER-71; VER-92; VER-93, born with this plan; WB-42; WB-58.

### Decisions

D1 and D6 are drafted at their recommendation; each is the author's.

| Decision | Choice | Why/source |
|---|---|---|
| D1. Where the table is written | `physics.names`, a key of the case schema that the physics model owns. A physics model's file holds it among its keys, and a case written as one file in its `physics:` block; a study that sets it replaces its model's table whole and is listed among the overrides | RUL-7.05-4 names the model's file and leaves a case of one file open. A model file holds the keys its kind owns (§5.3.1), so import, the split, `Project.set_value` and the run's `case.yaml` need no new rule. **The author's**: the other option is a header key of the model's file, as `exposes:` is |
| D2. What the table says | A key is the name the library gives a field, WP7.05's symbol: `phi`, `u`, `p`, `c_Na`, `j_Na`; its value is the model's name. A vector's components take the name with `_r` and `_z`, a current density's size the name itself. Fields alone are named: `r`, `z`, the record's numbers and the library's entries keep theirs. The ruling's example reads `names: {phi: V}` | The key is the word a formula reads today, and the rule is closed over whatever a run stores, where a model's own field names have none for a current density. Decided by the plan |
| D3. What is refused, and where | By the schema: a key or a value that is no name, and two keys of one value. At resolution, before any stage runs, over the fields the model will store: a name that is reserved, that `r`, `z` or a library entry has, or that two fields or their components share, naming both and `physics.names`. A key that is no field of the case is unused, never refused, and `Definitions.unused` lists it | One table serves studies with and without flow. A clash found after the solve would leave a run no formula reads. Decided by the plan |
| D4. A name keys nothing | No stage's key reads `physics.names`: the case document's own key leaves it out, and stages 11 and 12 key on that. A renamed study has the seven keys of its twin. It is a `provenance` leaf of VER-71's table. The run carries the table in its `case.yaml`, which `RunData.names()` reads; the run record, the manifest and the fields file keep their layouts | RUL-P7.2-1: "A name changes no stage key". Measured: left in the document's hash, the table moves `qoi` and `report`. Decided by the plan |
| D5. The format's version | `nanopnp/case/v0.8` and `nanopnp/physics-model/v0.8`; the other two models' schemas keep `v0.6`. A document declaring `v0.6` of either reads as its upgrade; `v0.5` stays refused. The identifier moves every case document's own key once, and stages 11 and 12 with it; no solve key | §5.3.1: adding a key moves the version. F4 as G6 refined it: an earlier document reads as its upgrade or is refused naming its migration, and one optional key leaves nothing to migrate. Settled |
| D6. Two runs whose names differ | Fields are matched by their stored keys. A formula or a difference over the pair is written in the first run's names, and the second run is read under them: `RunData.definitions(names=...)`, the run's own by default. Today's comparison matches stored keys and is unchanged | RUL-P7.2-1 leaves the rule here. **The author's**: the other options are a refusal until the names agree, and the library's names over any pair |
| D7. The workbench's table | A fifth tool of the Physics suite, *Variable names*, before *Exposed values*: a row for each field of the model as shown, with what it is, the library's name, the model's name in a text box and a reset. It writes through `Project.set_value`; a clash is the case's own refusal. The Analysis suite's labels stay | RUL-7.05-4: "a *Variable names* table beside the model's settings". A tool of its own, as *Exposed values* is (WB-42); the shell computes no name (QR-13). Decided by the plan |
| D8. The test, VER-93 | Tier 1, exact: a renamed study's keys are its twin's and its run finds every stage stored; each renamed field reads the array its twin reads, and the old name is unknown; D3's clashes are refused at resolution, a swap of two names is not; the keys listed before a run are the keys it stores; a `v0.6` document reads as its `v0.8` twin; the second run of a pair reads under the first's names | The phase's verification row. Decided by the plan |
| D9. What breaks | Nothing a user must change: `changelog.d/wp7.18.md` lists the format's move, an earlier file still reading. A stored run's reported numbers are worked out again from its stored solve on its next run. No name of `nanopnp.PUBLIC` and no extension interface moves | F4. Decided by the plan |

### Grounding

Each fact is read on `2b8f851`.

**D1.**

- `io/case.py:Physics` holds `model`, four switches and `solid_permittivities`, a `dict[str, float]`.
  `io/case_paths.py:case_fields` walks a mapping of plain values as one leaf, so `physics.names` is one leaf, and
  `io/variables.py:_numeric` lists only a mapping of numbers: a string in the table is no expression.
- `io/models.py:OWNERS` gives the physics model every path under `physics`; `owner_of` takes the longest prefix.
  `_merge` merges a mapping key by key only where its path is a block of the schema, so a free mapping replaces
  whole.
- `HEADER_KEYS` are `schema`, `name`, `exposes` and `variant_of`; `_read_model_file` leaves them out of the body
  a study merges, which is why `exposes:` reaches no document.
- `api/case.py:Case.loads` keeps a file's text only for a case that names no model; a study's `source.text` is
  the resolved case dumped. `io/manifest.py` writes that text as `<run>/case.yaml`. The dump writes a default
  too: `names: {}` (measured).
- `api/results.py:RunData.valences` already reads `<run>/case.yaml` through `pipeline.case.loads_case`.
- `api/project.py:Project.set_value(kind, name, path, value)` writes one leaf of a model's file after
  `_checked_write` read it as a study would; `physics.solid_permittivities` is written whole this way.

**D2, D3.**

- `post/definitions.py:symbol(key)` is the key less `unit_of(key).suffix`, each character outside
  `[A-Za-z0-9_]` dropped. Its only callers are `for_fields`, for each field and each number, and `_library`, for
  the space charge's concentrations. `_library` tests `"u_r" in available` for `speed` and writes
  `sqrt(u_r**2 + u_z**2)`; a current density's entry is named by its stem.
- `for_fields`'s `offer` refuses a symbol that is no name and two keys of one symbol; `_checked`'s `_reserved`
  refuses an entry named as a field, a number, a function or `auto`.
- `pipeline/case.py:resolve` builds the model, `build_case_model(...)`, before it returns, and calls
  `pipeline/checks.py`'s checks beside it. `PhysicsModel.fields` are `Field(name, element, order, domain)` and
  `species` the solved species. For `examples/01-quickstart` they are `potential`, `c_Na+`, `c_Cl-`, `velocity`
  (`vector_h1`) and `pressure`, and `("Na+", "Cl-")` (measured).
- `post/export.py:sampled_fields` stores each field whose element is not `number` under
  `attribute_name(field.name)`, an `(n, 2)` array for `vector_h1`; `fields_of` adds
  `current_density_name(species)` for each species `post/qoi.py:current_densities` returns, none where
  `model.species` is empty.
- `io/expressions.py` imports nothing of `nanopnp` but `core.errors`, and exports `NAME` and `FUNCTIONS`;
  `io/case.py` may import it.
- `docs/project/modularity-layering.yaml` holds `pipeline → post`, `api → post` and `gui → post`, each static.

**D4.**

- `io/artefact.py:CaseArtefact` hashes `document.model_dump(by_alias=True, mode="json")` under `CASE_SCHEMA`,
  after deleting `numerics.mesh.sizes` where no size is typed and `numerics.log_variables` where it is off.
- `post/stage.py:QoIStage.key` and `ReportStage.key` take the case artefact's hash. `io/resolved.py`'s
  `SOLVE_IRRELEVANT_PROVENANCE` holds `name`, `outputs` and `schema`; `solve_provenance` reads the `physics`
  block switch by switch, through `model_options`.
- Measured by a spike in a scratch worktree, `names: dict[str, str]` added to `Physics`, on
  `examples/01-quickstart` with and without `names: {phi: V, c_Na: sodium}`, by `pipeline.run.keyed_walk`: the
  stages are `case`, `region`, `mesh`, `materials`, `solve`, `qoi` and `report`; the keys of `case`, `qoi` and
  `report` differ. With `del parameters["physics"]["names"]` in `CaseArtefact`, none of the seven differs, the two
  documents compare unequal, and the case's hash is the unedited tree's, `f4cbe9b9ab0a…`.
- `pipeline/run.py:_run_key` hashes the case's hash and each input file's digest, a model file's among them
  (`input_files`): a renamed file takes a run folder of its own; a renamed case built in memory writes over its
  twin's folder, `case.yaml` included.
- `validation/case_leaves.py:LEAVES` classifies every leaf `case_fields` walks, and
  `tests/tier1/test_case_leaves.py` pins each kind's set; `name` and `models.physics` are `provenance`.

**D5.**

- `io/artefact.py:CASE_SCHEMA` is `nanopnp/case/v0.6`; `io/case.py:SCHEMA` is it, and `RETIRED_SCHEMAS` is
  `("nanopnp/case/v0.5",)`. `validate_mapping` refuses a retired identifier with its migration and any other
  identifier than `SCHEMA`; `io/models.py:read_mapping` resolves `models:` only where `schema` equals `SCHEMA`;
  `_model_mapping` refuses a model file whose `schema` is not `SCHEMAS[kind]`.
- `CaseDocument.schema_id` is in the dump, so in the case's hash. `tests/tier1/test_switches.py` pins
  `DEFAULT_CASE_HASH`; `tests/tier2/test_exclusion_keys.py` pins a region's, a mesh's and a charge's key, which
  no identifier reaches.
- 137 tracked files name `nanopnp/case/v0.6`: 56 under `tests/`, 15 under `examples/`, 6 under `specification/`,
  6 under `docs/guide/`, `docs/reference/` and `docs/sweeps/`, 3 under `src/`, `README.md`, `CLAUDE.md` and one
  concept; the other 48 are records and mockups under `docs/code_reviews/`, `docs/plans/`,
  `docs/user-testing/`, `docs/validation/`, `docs/design/` and `docs/project/`, and `CHANGELOG.md`, which no
  sweep rewrites. Five live files name
  `nanopnp/physics-model/v0.6`: `io/models.py`, `io/case.py`, `cli/reference.py`, `tests/tier1/test_project.py`
  and `tests/tier2/test_named_models.py`, beside `docs/project/physics-models.md` and two files of the
  specification.

**D6.**

- `post/fields.py:field_difference` and a comparison file's `quantity` name a field by its stored key or an alias
  of `FIELD_ALIASES`; no name of `post.definitions` reaches them. No function reads a definition over two runs.

**D7.**

- `gui/web/screens.py:SUITES` gives the Physics suite four tools: `equations`, `electrolyte`, `conditions` and
  `exposed`. `gui/web/tools.py:_Pane` draws a tool's own part by `getattr(self, f"{self.tool.id}_section")`, and
  `BUILDS` holds a row for each tool's identifier.
- `gui/web/physics_tools.py:_PhysicsPane.write(path, value)` writes a value of the model and reopens;
  `gui/web/physics.py:PhysicsModel.resolved()` is the shown case resolved, and `_built_case` turns its refusal
  into the pane's card at `refused_path`, a path the model owns.
- `physics/registry.py:case_model(resolved)` builds the model with no mesh; `physics_tools.py` already calls it.
- `docs/design/workbench.md` lists the suite's tools in two tables and its decisions to WB-63;
  `docs/guide/workbench.md` lists the tools.

**D8.**

- `tests/tier1/test_models.py:split_case` writes a case as model files and a study; `keyed_walk(resolve(case,
  base=case.source.base), store=store, planned=set())` returns each stage's hash.
- `tests/conftest.py:cylindrical_pore_case` is a case file of one mesh, walked by
  `Session(Store(tmp_path / "store")).run(Case.load(case))` in 1.2 s (WP7.05's measure).
- The highest `VER-` identifier is VER-92.

### Implementation details

Drafted for D1 and D6 as recommended.

**The schema.** `io/artefact.py:CASE_SCHEMA` becomes `nanopnp/case/v0.8`, `io/models.py:PHYSICS_SCHEMA`
`nanopnp/physics-model/v0.8`. `io/case.py` gains `EARLIER_SCHEMAS = ("nanopnp/case/v0.6",)` and one function,
`current(declared)`, which returns `SCHEMA` for an earlier identifier and the argument otherwise; `validate_mapping`
validates the mapping with it in place of the declared one, and `read_mapping` tests it. `_model_mapping` takes
`nanopnp/physics-model/v0.6` for a physics model. `Physics.names` is `dict[str, str]`, empty by default, with a
validator: each key and value matches `io.expressions.NAME`, and no two keys share a value.
`CaseArtefact` deletes `parameters["physics"]["names"]`. `LEAVES["physics.names"]` is
`Leaf("provenance", "", "the names a formula reads the solved fields by; no stage reads it")`.

**The names.** In `post/definitions.py`:

```python
def symbol(key: str, names: Mapping[str, str] | None = None) -> str: ...
def field_names(keys: Mapping[str, int], names: Mapping[str, str]) -> dict[str, str]: ...
```

`symbol` looks its result up in `names`, and returns it where it is no key. `field_names` takes each stored key
with its number of components, 1 or 2, and returns each key's name. It raises `DefinitionError` where a name is
no name or reserved, or is offered twice among: a scalar's name; a vector's name with `_r` and `_z`; a current
density's name itself; `r`, `z`, `F`, `speed` and `space_charge`. `for_fields` gains `names`, offers the fields by
`field_names`, and writes the library's expressions from the names it returns; a number of the record keeps
`symbol(key)`. `Definitions.unused` is each key of `names` that no field's library name is, in the table's order.

In `post/export.py`, `field_keys(model)` returns the keys `fields_of` writes with their components:
`attribute_name(field.name)` for each field but a `number`, 2 for `vector_h1`, and
`current_density_name(species)`, 2, for each of `model.species`. In `pipeline/checks.py`,
`check_names(document, model)` calls `field_names(field_keys(model), document.physics.names)` and raises its
refusal as a `CaseValidationError` with `case_paths=("physics.names",)`; `resolve` calls it once the model is
built.

**The run.** `api/results.py:RunData.names()` returns `physics.names` of `<run>/case.yaml`;
`definitions(entries=None, *, names=None)` passes `names`, the run's own where `None`.

**The tool.** `Tool("names", "Variable names", view="page")` before `exposed`; `BUILDS["names"]`;
`_PhysicsPane.names_section`: a row for each key of `field_keys(case_model(resolved))`, its default from
`field_names(keys, {})`, its text box holding the model's `physics.names` entry, empty where none. A change
writes the whole table, less each entry that is empty or the library's name, by `self.write("physics.names",
table)`; an unused key of the file is a row with a remove control.

### Open questions

1. **D1.** Where may a model's names be written: in the physics block of any case file, or only at the head of a
   physics model's own file?
2. **D6.** How are two runs compared when their models name the fields differently?
