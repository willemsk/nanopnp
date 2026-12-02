# WP7.18 — A field's name in the physics model

**Status: delivered, 2 December 2026.**
A physics model names its solved fields in `physics.names`, from the library's name to its own, in a model file or
any case's `physics:` block, under `nanopnp/case/v0.8` and `nanopnp/physics-model/v0.8`; a `v0.6` file reads as its
upgrade (RUL-7.18-1; D1, D5). Every formula reads a field by the model's name through `post.definitions.field_names`,
and a clash is refused at resolution naming `physics.names` (D2, D3). The table keys no stage, and a run folder's key
adds a table not empty (D4). `RunData.names()` and `RunData.definitions(names=...)` read a run in its own names or
another's (RUL-7.18-2; D6). The Physics suite's *Variable names* tool writes the table (D7). VER-93:
`tests/tier1/test_names.py`; FR-39: `tests/tier1/test_physics_model.py`. Live: no stage key reads the table; a
map's labels by the names are Phase 8's (REV-7.18-1). Left open by the review: a renamed field that takes a record number's symbol (REV-7.18-2) and two schema-refusal tests the test scope rules out (REV-7.18-3).

**Measured cost** (the implement and ship sessions so far, under `/np-carry`; the plan estimated about two agent hours): 1 carried session, 11 sub-agents, 3.0 agent hours, 4 touches; claude-fable-5-2 0.09 M out, 14 M cached; claude-opus-5-5 0.31 M out, 66 M cached; claude-sonnet-5-5 0.01 M out, 1 M cached.
Planned on 2 December 2026 on the code at `2b8f851`, under `/np-carry`: the draft by Fable 5.2 at high effort, the
rest by Opus 5.5 at high effort. It inherits WP7.05's definitions and its one maker of a field's symbol,
`post.definitions.symbol`.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** A physics model can give its solved fields names of your own: the potential called V, or
sodium's concentration called sodium. You write them in the physics part of a case or of a model file, or in a
new Variable names table in the workbench's Physics settings, and every formula over that model's runs reads
them. Renaming solves nothing again: a renamed model reuses every stored result of its twin. The case file's
format takes a new version; current files still read. Where two runs name a field
differently, a formula over both is written in the first run's names.

**Cost.** One carried session, about two agent hours; your touches are this plan's merge and the package's. A
stored run works out its reported numbers again on its next run, in seconds.

**What could go wrong.** A name that clashes, such as two fields given one name or a field called r, is refused
before anything is solved, naming the table. Maps and plot labels keep the program's own names until the
workbench's rebuild: a map of the field you called sodium is still labelled c_Na. Once released, the table is a
file format you write, kept from then on.

**Your call.** Nothing is open: you ruled both questions as recommended. *Recommendation:* merge this plan.

## Execution brief

**Scope.** The case schema gains `physics.names`, a table from the library's name of a solved field to the
model's, under `nanopnp/case/v0.8`. A run carries it in its case file, a formula reads each field by the model's
name, and the Physics suite gains a *Variable names* tool. No stage key reads it.

**Dependencies.** WP7.05, merged.

**Pointers.** RUL-7.18-1, RUL-7.18-2 ([the record](../../../specification/history/wp7.18-a-fields-name-in-the-physics-model.md));
RUL-7.05-1; RUL-7.05-4; RUL-P7.2-1; F4 as G6 refined it; IF-03; FR-32; FR-39; QR-13; VER-47; VER-71; VER-92;
VER-93, born here; WB-42; WB-58. This commit amends §3.1's NOTE on a definition over a solved run, §5.3.1 (a NOTE
on `physics.names`, new), §5.2's stage-9 row, §5.3's formats, IF-03, VER-47, VER-93 and Appendix A's IF-03 and FR-39.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Where the table is written | `physics.names`, a key of the case schema the physics model owns: in a physics model's file, or in any case file's `physics:` block. A study's value replaces its model's table whole and is an override | Ruled by the author, RUL-7.18-1: "In the physics block, any case" |
| D2. What the table says | A key is the library's name of a field, WP7.05's symbol (`phi`, `u`, `p`, `c_Na`, `j_Na`); its value the model's. A vector's components take the name with `_r` and `_z`, a current density's size the name itself. Only fields are renamed. The ruling's example reads `names: {phi: V}` | The key is the word a formula reads today, closed over whatever a run stores. Decided by the plan |
| D3. What is refused, and where | The schema: a key or value that is no name, two keys of one value. Resolution, before any stage, over the fields the model stores: a name reserved, held by `r`, `z` or a library entry, or shared by two fields or components, naming both and `physics.names`. A key that is no field is unused, listed by `Definitions.unused` | One table serves studies with and without flow; a clash after the solve leaves a run no formula reads. Decided by the plan |
| D4. A name keys nothing | `CaseArtefact` leaves the table out, and stages 11 and 12 key on that artefact: a renamed case has its twin's seven keys. A `provenance` leaf (VER-71). The run's `case.yaml` carries it, `RunData.names()` reads it; the run record, manifest and fields file keep their layouts. A run folder's key adds a table not empty, as it adds extensions, so a renamed case built in memory keeps off its twin's folder | RUL-P7.2-1: "A name changes no stage key". Measured: kept in the hash, the table moves `qoi` and `report`. Decided by the plan |
| D5. The format's version | `nanopnp/case/v0.8` and `nanopnp/physics-model/v0.8`; the other two models stay at `v0.6`. A `v0.6` document of either reads as its upgrade; `v0.5` stays refused. Every case's own key moves once, stages 11 and 12 with it; no solve key | §5.3.1: an added key moves the version; G6: an earlier document reads or is refused naming its migration. Settled |
| D6. Two runs whose names differ | A formula over two runs is written in the first run's names, the second read under them: `RunData.definitions(names=...)`, the run's own by default. Today's comparison matches stored keys, unchanged | Ruled by the author, RUL-7.18-2: "First run's names" |
| D7. The workbench's table | *Variable names*, a fifth Physics tool before *Exposed values*: a row per field, with what it is, its library name, a text box for the model's name and a reset, written through `Project.set_value`; a clash is the case's refusal. The Analysis suite's labels stay (REV-7.18-1) | RUL-7.05-4: "a *Variable names* table beside the model's settings"; a tool of its own, as *Exposed values* (WB-42); the shell computes no name (QR-13). Decided by the plan |
| D8. The test | VER-93, Tier 1, exact, parts (a) to (g) | The phase's verification row. Decided by the plan |
| D9. What breaks | Nothing a user must change; `changelog.d/wp7.18.md` lists the format's move. A stored run's reported numbers are worked out again from its stored solve. No public name or extension interface moves | F4. Decided by the plan |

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
- `pipeline/run.py:input_files` gives a case read from a file the role `case`, so its run folder is keyed by its
  text. `_run_key` adds `extensions` only where a run has one; `_walk`, its one caller, holds the case's `document`.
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

**1. The schema.** `io/artefact.py:CASE_SCHEMA` becomes `nanopnp/case/v0.8`, `io/models.py:PHYSICS_SCHEMA`
`nanopnp/physics-model/v0.8`. `io/case.py` gains `EARLIER_SCHEMAS = ("nanopnp/case/v0.6",)` and one function,
`current(declared)`, which returns `SCHEMA` for an earlier identifier and the argument otherwise; `validate_mapping`
validates the mapping with `schema` set to it, and `read_mapping` tests it. `_model_mapping` takes
`nanopnp/physics-model/v0.6` for a physics model. `Physics.names` is `dict[str, str]`, empty by default, with a
validator: each key and value matches `io.expressions.NAME`, and no two keys share a value.
`CaseArtefact` deletes `parameters["physics"]["names"]`. `LEAVES["physics.names"]` is
`Leaf("provenance", "", "the names a formula reads the solved fields by; no stage reads it")`. The docstrings and
descriptions naming `v0.6` in `io/case.py` and `cli/reference.py`, and `core/stages.py`'s `artefact_schema`, take
`v0.8`. `tests/tier1/test_switches.py:DEFAULT_CASE_HASH` is recorded again, once.

**2. The sweep.** In every tracked file that `git grep -l 'nanopnp/case/v0.6\|nanopnp/physics-model/v0.6'` lists,
replace `nanopnp/case/v0.6` by `nanopnp/case/v0.8` and `nanopnp/physics-model/v0.6` by
`nanopnp/physics-model/v0.8`, and nothing else; `molecular-model/v0.6` and `continuum-model/v0.6` stay. Skip
`specification/`, `knowledge/`, `CHANGELOG.md`, `docs/code_reviews/`, `docs/plans/`, `docs/user-testing/`,
`docs/validation/`, `docs/design/`, and `docs/project/` but `docs/project/physics-models.md`. Skip a test line that
asserts a refusal or a migration message: list it in the report, unedited. Then run each edited test file.

**3. The names.** In `post/definitions.py`:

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

**5. The run.** `api/results.py:RunData.names()` returns `physics.names` of `<run>/case.yaml`, read as `valences`
reads it; `definitions(entries=None, *, names=None)` passes `names`, the run's own where `None`.
`pipeline/run.py:_run_key(manifest, names)` adds `keyed["names"] = dict(names)` only where `names` is not empty;
`_walk` passes `document.physics.names`.

**6. The tool.** `Tool("names", "Variable names", view="page")` before `exposed`; `BUILDS["names"]`;
`_PhysicsPane.names_section`: a row for each key of `field_keys(case_model(resolved))`, its default from
`field_names(keys, {})`, its text box holding the model's `physics.names` entry, empty where none. A change
writes the whole table, less each entry that is empty or the library's name, by `self.write("physics.names",
table)`; an unused key of the file is a row with a remove control.

### Work items

Paths under `src/nanopnp/` are written from there.

- [x] 1. The schema: `io/artefact.py`, `io/case.py`, `io/models.py`, `validation/case_leaves.py`,
  `core/stages.py`, `cli/reference.py`, `DEFAULT_CASE_HASH` (D1, D4, D5); done when
  `tests/tier1/test_case_schema.py`, `tests/tier1/test_case_schema_v05.py`, `tests/tier1/test_case_leaves.py`,
  `tests/tier1/test_switches.py`, `tests/tier1/test_models.py` and `tests/tier1/test_names.py`, new, parts (a) and
  (e), pass. **Executor:** main
- [x] 2. The sweep, *Implementation details* 2 (D5); done when the edited test files and
  `tests/tier1/test_case_schema.py` pass. **Executor:** `general-purpose` on Sonnet, high effort
- [x] 3. The names: `post/definitions.py`, `post/export.py`, `pipeline/checks.py`, `pipeline/case.py` (D2, D3);
  done when `tests/tier1/test_definitions.py`, `tests/tier1/test_names.py` parts (b) to (d) and
  `tests/tier1/test_layering.py` pass. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. The run: `api/results.py`, `pipeline/run.py` (D4, D6); done when `tests/tier1/test_results.py`,
  `tests/tier1/test_run.py` and `tests/tier1/test_names.py` parts (f) and (g) pass. **Executor:** main
- [x] 6. The tool: `gui/web/screens.py`, `gui/web/tools.py`, `gui/web/physics_tools.py`; the suite's tables in
  `docs/design/workbench.md` and `docs/guide/workbench.md` (D7); done when `tests/tier1/test_physics_model.py`
  passes, with one test more, and the code and review say so. **Executor:** main

  > **Outcome — a model file's leaf honours its constraints.** `Project.set_value` checks a physics model's leaf by
  > its type alone (`case_paths.field_at`), which pydantic gives without a field's constraints, so `{phi: V, p: V}`
  > was written. The table's check moved onto its type, and `FieldReference.constraints` carries a field's declared
  > bounds and validators into the leaf's check; Tier 1 passes whole. A clash at resolution, `{p: r}`, is still
  > written and shown as the study's problem, the rows listed from the case resolved without the table
  > (`tests/tier1/test_physics_model.py`; the `physics` render group's `names-renamed`, `names-clash` and
  > `names-cleared` shots).
- [x] 7. The records: `changelog.d/wp7.18.md`; `physics.names` in `docs/guide/case-files.md`, and `names=` in
  `docs/guide/python.md`; `open: WP7.18` dropped from RUL-7.05-4's and this package's `.holds.yaml` lines; this
  plan's Outcome, the Phase 7 plan's entry, the stream's page. Done when the code and review say so, and
  `uv run just docs` passes. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle, and how the test gets it | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_names.py`, new | 1 | VER-93 | (a) `cylindrical_pore_case` with `names: {phi: V, u: w, c_Na: sodium, j_Cl: J}` added to its text, and its `split_case` study: `keyed_walk` gives each stage its twin's hash; `Session(Store(tmp_path / "store")).run` after the twin's finds all seven stored. (e) The fixture's text under `v0.6`, and a physics model file under `v0.6`, resolve to their `v0.8` twins' documents and case hashes; `v0.5` is refused | exact |
| The same file | 1 | VER-93 | (b) (a)'s renamed run, by `RunData.open` after `write_fields()`: `V`, `w_r`, `w_z`, `sodium`, `J` and `J_r` equal the twin's `phi`, `u_r`, `u_z`, `c_Na`, `j_Cl` and `j_Cl_r`, and `phi` is unknown. (c) One assertion each: `{phi: exp}`, `{phi: r}`, `{phi: speed}`, `{phi: p}` and `{u: w, c_Na: w_r}` refused by `resolve`, and `{phi: 1x}` and `{phi: V, p: V}` by the schema, each naming `physics.names`; a swap `{c_Na: c_Cl, c_Cl: c_Na}` reads the arrays swapped; a key `c_K` is in `Definitions.unused`. (d) `field_keys(case_model(resolved))` equals the keys and component counts of the run's fields file, with flow and with `flow: false` | exact |
| The same file | 1 | VER-93 | (f) `renamed.definitions(names=twin.names())` reads under `phi` the array the twin's own read does, and its default read under `V`. (g) The renamed case built in memory by `Case.loads` takes a run folder other than its twin's, and the twin's `case.yaml` keeps its empty table; a case with no table keeps its folder | exact |
| `tests/tier1/test_case_schema.py` | 1 | VER-47 | `v0.8` validates, `v0.6` reads as its upgrade, any other identifier is refused naming both | exact |
| `tests/tier1/test_case_leaves.py` | 1 | VER-71 | `physics.names` is in the `provenance` set | exact |
| `tests/tier1/test_physics_model.py` | 1 | FR-39 | A name typed in the tool is the study's resolved `physics.names` (the `EDITS` entry `("physics.names", {"phi": "V"})`) | exact |

Each item runs its own files; the land runs the rest. The tool's render and the records: the code and review (N1).

### Out of scope

- A map's, a cut's and a plot's labels, and the Analysis suite's lists, by the model's names: Phase 8's rebuild
  (REV-7.18-1).
- Two stored keys of one library name: refused, as now (RUL-7.05-1); no package.
- The XDMF export's attribute names: the stored keys; WP7.11's plan decides.
- A formula over a sweep, or over two runs in the tree: Phase 8.

### Open questions

None. The author ruled D1 and D6 (RUL-7.18-1, RUL-7.18-2).
