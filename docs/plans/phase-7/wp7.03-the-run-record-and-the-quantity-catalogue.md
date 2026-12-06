# WP7.03 — The run record and the quantity catalogue

**Status: delivered, 2 December 2026.**
A run's record is one frozen Pydantic type, `io.runs.RunRecord`, under `nanopnp/run/v0.8`, with one reader,
`read_record`, which refuses any other schema and converts nothing, and one writer (§8.2.50 AZ5; D1, D2). The
library's and the workbench's readers read through it (items 2 and 3); an earlier version's run is listed by no
study, kept by no clean-up and copied by no export (RUL-7.03-1; D3, D4); `inspect` still lists it (D5). VER-89
guards the reader and the file's name in Tier 1 (`tests/tier1/test_run_record.py`; item 4's Outcome). The units by
key suffix, the display units and the solved fields' names are one catalogue, `core/quantities.py`, and the five
tables are views of it, no shipped unit, label or row changed (VER-90, `tests/tier1/test_quantities.py`). Live: a
reader of `run.json` goes through `read_record`, or names its reason in `RECORD_USE_EXEMPT`; a change of the
record's keys takes a new schema; a key's unit is a row of `UNITS`. The [change list](../../../CHANGELOG.md#080-alpha3)
names the breaks.

Planned 2 December 2026 on the code at `1c8c6a1`: drafted by Fable 5.2 at high
effort, finished under `/np-carry` by Opus 5.5 at high effort. It inherits WP7.02's error base and nothing else.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** A run's record, the small file that lists a run's stages, results and numbers, gets one
definition and one reader; today a dozen places in the program each parse the file in their own way. The reader
refuses a record that version 0.7 or an earlier one wrote, as you ruled: after the update a project opens with its
models and studies, each study shows no runs, and running it again brings them back, in seconds where the store
still holds its results. As you ruled now, a clean-up of the store and an export also treat those old runs as
absent. The units of every quantity, written today in five separate tables, move into one catalogue that each
screen, figure and check looks up. No number, label or screen changes otherwise.

**Cost.** One carried session, 4 to 7 agent hours, and one touch: the plan's merge, then the package's. A script
that reads a run's record as a plain table must read its named fields instead.

**What could go wrong.** A place that still reads the file by itself would show an old run half-read: a new check
fails on any such place. A wrong factor in the catalogue would show a number a thousand times off: a test compares
each factor with the unit library's own. A clean-up after the update removes an old run's stored results unless its
study is run again first; the change list says so. No stored number can move, and the thirteen stored runs are
compared as after every package.

**Your call.** None now: merge this plan to approve it.

**Outcome.** Reviewed by `np-reviewer` (report `docs/code_reviews/wp7.03.md`): seven hunt findings and one of its
own; six of the hunt's fixed in `4621e7c`, one refuted by measurement, the eighth accepted, none left, no review item.
Measured cost: 1 session, 12 sub-agents, 2.5 agent hours and 4 touches to the review's end; claude-fable-5-2 0.08 M
out, claude-opus-5-5 0.26 M out, claude-sonnet-5-5 0.03 M out.

## Execution brief

**Scope.** A typed run record under a new schema identifier, one reader and one writer, every other reader moved
onto them, and a guard that keeps them the only ones; one catalogue of units and solved-field quantities, the five
suffix tables read from it. No stage key, stored number, label or screen changes; the record's keys on disk stay
but `schema`.

**Dependencies.** WP7.02, merged. None on another stream.

**Pointers.** §8.2.50 AZ5; RUL-P7.1-1; RUL-7.03-1; §8.2.53 BC20; §8.2.6 F4; §5.3.3's NOTE on the run record;
§5.3.2's NOTE on the store's clean-up; §5.3.5; IF-02's NOTE on reading; FR-25; QR-08; VER-61; VER-88; VER-89 and
VER-90, born here; the architecture survey's R1 and R2.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The record's type | `RunRecord`, a frozen Pydantic model with `extra="forbid"`, in a new `io/runs.py`, under `nanopnp/run/v0.8`, its keys on disk today's (item 1's details). `StageRecord` becomes a model there, beside `ArtefactRef` (`schema`, `hash`). `RunResult.record()` returns the model and `RecordedRun.record` holds it; `document()` gives the plain data. No label: Phase 8's | AZ5; the identifier names the release that changes it (BC7); the Pydantic rule of `.claude/rules/python.md`; RUL-P7.1-1. Decided by the plan |
| D2. The one reader | `read_record(directory, *, document=None)` in `io/runs.py`. No file: `MissingFileError`. Not JSON, not an object or not the model: `RunRecordError`, a new `InvalidValueError`. Another schema: `RunRecordError` naming the schema found, the one read and the changelog entry, with the remedy to run the case again. It converts nothing. `held_record(directory)` gives `None` where the reader refuses; `write_record` is the one writer | AZ5: "checks a document's schema identifier and refuses any other; it migrates nothing". Settled; the names and the sentence decided by the plan |
| D3. The readers moved | Each reader of Grounding reads through D2 and takes typed fields. `Project.runs` lists a folder only where its record reads, so an earlier version's study shows no runs in Study and Analysis; a comparison naming such a run is a problem carrying the reader's sentence. A re-run writes its record over the old one, in the same folder | AZ5: "its studies show no runs until they are run again". Settled; the seam decided by the plan |
| D4. What an earlier version's runs leave behind | Treated as absent. `Project.kept_artefacts` reads each record through `held_record` and keeps nothing a refused one names; a sweep member's solve stays kept from its member file. `Project._export_runs` walks `Project.runs`, so only listed runs are copied; a comparison file is copied unchanged. No code removes an old run's folder | Ruled by the author: RUL-7.03-1, "Treat them as absent (Recommended)" |
| D5. `inspect` | `nanopnp inspect` keeps IF-02's reading: it lists a record of another schema key by key, `--json` prints any record as written, and a run directory whose record is of another schema is listed from that record. Comparing two run directories reads each through `Session.read`, so one of another schema meets D2's refusal, exit 3, as every other command does | IF-02's NOTE on reading, amended here. Settled; the comparison's refusal decided by the plan |
| D6. The guard, VER-89 | Tier 1: (a) the reader refuses a record of `nanopnp/run/v0.5`, of no schema and of an unknown key, each with its sentence, and migrates nothing; (b) a written record reads back equal, its floats through the canonical encoding, a NaN among them; (c) from the syntax trees, outside `io/runs.py` the record's file name is used only to test, list, time or name the file, or in a function listed with its reason | The phase's verification row; BQ1; the form of VER-88's guard. Decided by the plan |
| D7. The catalogue | `core/quantities.py`: `UNITS` by key suffix, `DISPLAY` moved from `plot/data.py`, `FIELDS` the solved fields, `unit_of(key)` by the longest suffix, and `quantity(name)` (item 6's details). The five tables of Grounding's D7 become views of it and their functions wrappers. No shipped key's unit, label or row changes | The phase entry; R2. `core`, not the survey's `post`: `io/variables.py` reads it and `io` imports no `post` (VER-61). Decided by the plan |
| D8. Public names | `RunResult.record()` and `Session.read(...).record` give a `RunRecord`: a break, listed in `changelog.d/wp7.03.md` with the refused schema, the clean-up and export of RUL-7.03-1, and the migration, "run the case again". `nanopnp reproduce` on a folder with no record exits 3, as a file a user gave, where it exited 4. `Registrar.API_VERSION` stays | F4; AZ5; RUL-7.02-1's rule for the exit; the clean break of RUL-7.02-2. Decided by the plan |

### Grounding

Each fact is read on `1c8c6a1`.

**D1, the record's type**

- `pipeline/run.py:RunResult.record` builds the record as a `dict` and `RunResult.write` writes it with
  `canonical(...) + b"\n"` through `atomic_write_bytes`. It is the one writer of a run's record but
  `api/project.py:Project._export_runs`, which rewrites `directory`, `files` and `store` in a copy.
- `core/hashing.py:canonical` sorts keys and writes each float as `{"__f__": <hex>}`; `decode_floats` undoes it. A
  reader that skips `decode_floats` holds wrappers, not numbers: `gui/web/study.py:_record`, `gui/render.py`,
  `gui/web/runs.py` and `api/project.py` skip it today, and read no float.
- `io/manifest.py` defines `RUN_SCHEMA = "nanopnp/run/v0.5"` and `RUN_RECORD_FILENAME`; `pipeline/run.py`
  re-exports both. No reader compares the schema but `cli/running.py:_inspect`.
- `pipeline/run.py:StageRecord` is a frozen dataclass (`name`, `number`, `schema`, `hash`, `cached`, `seconds`);
  its `summary()` writes `name` under the key `stage`, and `cli/running.py`, `api/reproduce.py` and
  `RunResult.record` call it. A Pydantic field named `schema` shadows `BaseModel.schema`:
  `io/project.py:ComparisonFile` writes `schema_: str = Field(alias="schema")` with `populate_by_name=True`.
- The record is no stage's input: `pipeline/run.py:_run_key` hashes the case hash, the input files' digests and
  the extensions. No key moves, and a run of the same study lands in the folder of its 0.7 run.
- No door and no hook takes a `StageRecord`: `core/stages.py:ArtefactHook` takes `name, schema, hash, cached`.
- The repository holds no `run.json`: every test's record is written by the run it makes.

**D2 and D3, the reader and the readers**

- `pipeline/run.py:read_run` reads the record through `_json_file`, which raises `MissingFileError` for no file
  and `ManifestHashError` for text that is not a JSON object; it then checks the record's `manifest` against the
  manifest's hash. `RecordedRun.stages` and `.quantities` rebuild typed values from the mapping; `open_run` reads
  `store` and `artefacts`. `api/session.py:Session.read` passes `record=`, a document `_inspect` already parsed.
- `api/project.py`: `Project.runs` lists each folder of `runs/<study>` that holds the file, and is the one list
  behind `gui/web/study.py:StudyModel.records` and `gui/web/analysis.py:AnalysisModel.choices`; `run_state` reads
  `artefacts.solve` and `store` through `_json_object`, which gives `{}` for a file that does not parse;
  `_comparison_problems` asks only whether the file is there; `_report_path` reads `artefacts.report` and `store`.
- `api/reproduce.py:_recorded_run` parses the file itself and raises `ReproductionError`, exit 4, where it is
  missing; `_recorded_stages`, `_compare_artefacts` and `reproduce` read `stages`, `artefacts`, `quantities` and
  `field_norms` from the mapping.
- `validation/runs.py:reopen` and `_solve_entry` read `recorded.record` as a mapping: `store`, `artefacts.solve`,
  `.mesh`, `.charge`.
- `gui/render.py:_state_path` and `_recorded_artefact` parse the file in the render process and read
  `artefacts` and `store`.
- `gui/web/study.py:_record` gives `{}` on any failure; `reached` and `charge_record` read it, and
  `gui/web/meso.py:MesoModel.charge_record` and `gui/web/study_tools.py:_StudyPane.record_row` call them.
  `record_row` parses the file a second time for `quantities` and `threads`.
- `gui/web/runs.py:recorded_convergence` parses the file for `artefacts.solve`, `store` and `stages`.
- `gui/web/analysis.py:_json` gives `{}` on any failure and serves the record and the manifest;
  `AnalysisModel.choices`, `.record`, `.quantity_rows` and `.solve_hash` read the record through it.
- A sweep's member is listed from `members/*.json` by `sweep/collect.py:read_members`, not from its run's
  record; `AnalysisModel.choices` lists it whether or not its record reads.
- The catches: `api/project.py:_REFUSED` and `gui/web/builds.py:REFUSED` hold `NanopnpError`, so D2's classes
  pass VER-88 at each site that catches them.

**D4, what the runs leave behind**

- `api/project.py:Project.kept_artefacts` globs every `run.json` under `runs/` and `sweeps/` and keeps each
  `artefacts.*.hash` it finds, through `_json_object`; `clean_store` evicts the rest. A sweep member's solve is
  kept from `members/*.json` (`solution`), whatever its run's record.
- `gui/web/states.py:cap_store` applies the unused clean-up where a cap is set, after a walk and on opening; it
  reads `kept_artefacts`, so it follows the ruling with no change.
- `Project._export_runs` copies `_RUN_FILES` and each file of `files` for every folder holding the record, and
  writes the copy's record; `_write_export` copies the item files, comparisons among them, and `sweeps/` whole.
- No code removes a run's folder. A stage's key covers no library version, so a study run again in 0.8 takes
  from the store each result its 0.7 run left there, and its new record names them.
- Treated as absent: `kept_artefacts` reads `held_record` and `_export_runs` walks `Project.runs`.

**D5, `inspect`**

- `cli/running.py:_inspect` picks `manifest.json` for a directory, calls the target readable where its `schema`
  equals this build's, and reads a run through `Session.read` where the manifest is readable and `run.json` lies
  beside it. A run of 0.7 has a readable manifest (`nanopnp/manifest/v0.5` stays), so it would meet D2's refusal:
  `is_run` must also ask that the record beside it declares `RUN_SCHEMA`, and a directory that fails it is listed
  from its `run.json`.
- With two targets, `_inspect` asks only that each holds `run.json`, then calls `Session.read` on each.

**D7, the catalogue**

- `post/fields.py`: `_UNITS` (six suffixes to an SI symbol), `field_unit`, `FIELD_ALIASES` (`potential`, `u_r`,
  `u_z`), `_NAMES` and `quantity_name`; `gui/web/analysis.py`, `gui/web/analysis_tools.py` and `plot/panels.py`
  read them.
- `plot/data.py`: `Display` and `DISPLAY` (eleven kinds, each a unit and its factor from SI), `QOI_UNITS` (six
  suffixes to a kind, the first match in its order), `_split_unit`, `qoi_rows` and `field_menu`. `qoi_rows` shows
  `_nm` as written. Every key the shipped outputs write ends in `_V`, `_A`, `_S`, `_N`, `_m3_s` or `_nm`.
- `io/variables.py`: `SUFFIX_UNITS` (seven suffixes to a pint text), `field_unit`, which tries the longest
  suffix first and refuses a numeric field with none, and `_suffix_text`. `io` imports `core` alone at run time.
- `validation/comsol.py`: four unit constants and `field_unit`, which maps a golden's field name to one; the
  archived goldens declare `mol/m^3`, in ASCII.
- `gui/web/study_tools.py:QUANTITY_UNITS` maps the last part of a key (`V`, `A`, `S`) to a pint name for
  `_StudyPane.text`; `record_row` shows only those three.
- `post/export.py:sampled_fields` puts a field on the whole domain or on the fluid by the model's
  `Field.domain`; the catalogue's `domain` is the shipped models', and a run's own is its fields file's (WP7.04).
- `docs/project/modularity-layering.yaml` holds every edge the two modules need: `io`, `post`, `plot`,
  `validation` and `gui` to `core`; `api`, `cli`, `validation` and `gui` to `io`. No row changes.

### Implementation details

**Item 1, `io/runs.py`.** `RUN_SCHEMA = "nanopnp/run/v0.8"` and `RUN_RECORD_FILENAME` move here; `io/manifest.py`
drops them, and `pipeline/run.py` keeps both in `__all__`.

```python
class StageRecord(_Frozen):  # _Frozen: frozen, extra="forbid", populate_by_name
    name: str = Field(alias="stage")
    number: int
    schema_: str = Field(alias="schema")
    hash: str
    cached: bool
    seconds: float


class RunRecord(_Frozen):
    schema_: str = Field(default=RUN_SCHEMA, alias="schema")  # validated equal to RUN_SCHEMA
    case: str
    manifest: str
    directory: str
    store: str | None
    stages: tuple[StageRecord, ...]
    artefacts: dict[str, ArtefactRef]
    quantities: dict[str, Any]
    field_norms: dict[str, Any]
    files: tuple[str, ...]
    threads: int | None
```

`document()` is `model_dump(by_alias=True)`; `StageRecord.summary()` stays, as its `model_dump(by_alias=True)`.
`read_record` reads the text, applies `decode_floats`, compares `schema` before it validates, and passes
`file=str(path)`. The sentence for another schema: `The run record declares schema {found!r}. This version reads
{RUN_SCHEMA!r} and converts no earlier record (CHANGELOG.md, WP7.03). Run the case again.` `write_record(directory,
record)` writes `canonical(record.document()) + b"\n"` through `atomic_write_bytes`.

**Items 2 and 3, the readers.** A reader that refused keeps its own class and sentence for a state of the run
(no solve, no store, a removed artefact) and lets D2's refusal pass for the file. A reader that gave `{}` calls
`held_record` and treats `None` as it treated `{}`. `Project._comparison_problems` keeps its sentence for a
missing file and gives the reader's for a refused one. `Project.runs` keeps a folder where `held_record` is not
`None`. `kept_artefacts` takes `ref.hash` of each `held_record(...).artefacts` value, for every `run.json` its globs
find; `_export_runs` loops over `self.runs(study)` for each study folder and builds the copy with
`record.model_copy(update=...)` and `write_record`. `_inspect`'s `is_run` adds `held_record(target.parent) is not
None`.

**Item 4, the guard.** `validation/modularity.py:record_uses(root)` returns `path:function` for each use of
`RUN_RECORD_FILENAME`, or of its literal, outside `io/runs.py` that is none of: the right operand of `/` whose
result is the receiver of `is_file`, `exists` or `stat`; the argument of `glob` or `rglob`; an operand of a
comparison or a member of a tuple of file names; a part of an f-string; an import or an `__all__` entry.
`RECORD_USE_EXEMPT` maps `cli/running.py:_inspect` to its reason, and a row naming no use fails.

**Item 6, `core/quantities.py`.** `Unit(suffix, symbol, pint, kind)`, `kind` a key of `DISPLAY` or `None`:

| Suffix | Symbol | Pint text | Kind |
|---|---|---|---|
| `_mol_m3` | mol/m³ | `mole / meter ** 3` | concentration |
| `_C_m3` | C/m³ | `coulomb / meter ** 3` | charge_density |
| `_C_m2` | C/m² | `coulomb / meter ** 2` | none |
| `_m3_s` | m³/s | `meter ** 3 / second` | flow |
| `_m_s` | m/s | `meter / second` | velocity |
| `_Pa` | Pa | `pascal` | pressure |
| `_nm` | nm | `nanometer` | length |
| `_ns` | ns | `nanosecond` | none |
| `_V` | V | `volt` | potential |
| `_A` | A | `ampere` | current |
| `_S` | S | `siemens` | conductance |
| `_N` | N | `newton` | force |
| `_M` | M | `molar` | concentration |
| `_K` | K | `kelvin` | none |
| `_e` | e | `elementary_charge` | none |

`shown(unit)` gives `(symbol, 1.0)` where the kind is `None` or its display unit is the symbol, else the kind's
`(unit, per_SI)`. `plain(symbol)` writes `³` as `^3` and `²` as `^2`. `FIELDS`: `phi_V` (potential φ, alias
`potential`, whole); `u_m_s` component 0 (radial velocity u_r, alias `u_r`, fluid) and 1 (axial velocity u_z,
alias `u_z`, fluid); `p_Pa` (pressure p, fluid). `quantity("c_<s>_mol_m3")` is labelled `<s> concentration`, on
the fluid; any other key takes its own name as its label and the domain `run`.

**Item 7, the views.** `post.fields.FIELD_ALIASES`, `plot.data.DISPLAY`, `Display` and `QOI_UNITS`, and
`io.variables.SUFFIX_UNITS` stay as names, each built from the catalogue; `_UNITS`, `_NAMES` and
`QUANTITY_UNITS` go. `qoi_rows` takes `shown(unit_of(key))`. `record_row` keeps its three kinds: potential,
current and conductance. `validation/comsol.py`'s four constants are `plain(...)` of their rows.
`field_menu` keeps its own words for a concentration against the bulk.

**Item 8, the records.** `changelog.d/wp7.03.md` in the form of `wp7.02.md`, under **Changed**: the record's type
and schema, the refusal, RUL-7.03-1's clean-up and export, the exit of `reproduce`. `docs/guide/concepts.md`'s run directory paragraph adds a sentence: the record is read
by its schema, and one an earlier version wrote is refused until its case runs again. `holds-now.yaml`'s AZ5 drops
"WP7.03, the run record, and".

### Work items

- [x] 1. `src/nanopnp/io/runs.py`, `io/manifest.py`, `pipeline/run.py` onto it (D1, D2); done when
  `tests/tier1/test_run_record.py` (a, b) and `tests/tier1/test_run.py` pass. **Executor:** main
- [x] 2. The library's readers: `api/project.py`, `api/reproduce.py`, `api/session.py`, `validation/runs.py`,
  `cli/running.py`, `cli/reading.py` (D3, D4, D5); done when `tests/tier1/test_project.py`,
  `tests/tier1/test_cli.py`, `tests/tier1/test_reproduce_diagnostics.py` and `tests/tier1/test_library_behaviour.py`
  pass. **Executor:** main
- [x] 3. The workbench's readers: `gui/render.py`, `gui/web/study.py`, `study_tools.py`, `runs.py`, `analysis.py`,
  `meso.py`, `pages.py` (D3), by item 2's details; done when `tests/tier1/test_gui_render.py`,
  `tests/tier1/test_gui_screens.py`, `tests/tier1/test_study_runs.py`, `tests/tier1/test_analysis.py` and
  `tests/tier1/test_meso_charge.py` pass. **Executor:** `general-purpose` on Sonnet, high effort; main reads the diff
- [x] 4. The guard (D6): `validation/modularity.py`; done when `tests/tier1/test_run_record.py` passes.
  **Executor:** main

  > **Outcome — the guard lists its own literal.** `RECORD_USE_EXEMPT` holds a second row,
  > `validation/modularity.py:<module>`: importing `RUN_RECORD_FILENAME` would give the measurement an edge of its
  > own, which `tests/tier1/test_layering.py` refuses (VER-61), so the guard writes the literal it looks for.
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. `src/nanopnp/core/quantities.py` (D7); done when `tests/tier1/test_quantities.py` passes. **Executor:** main
- [x] 7. The views (D7): `post/fields.py`, `plot/data.py`, `io/variables.py`, `validation/comsol.py`,
  `gui/web/study_tools.py`; done when `tests/tier1/test_quantities.py`, `tests/tier1/test_variables.py`,
  `tests/tier1/test_figures.py`, `tests/tier1/test_comsol_golden.py` and the land's push gate pass.
  **Executor:** `general-purpose` on Sonnet, high effort
- [x] 8. The records (D8): `changelog.d/wp7.03.md`, `docs/guide/concepts.md`, `holds-now.yaml`'s AZ5; done when
  `uv run just docs` passes. **Executor:** main

### Verification

| Test | Tier | Identifier | Oracle, and how the test gets it | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_run_record.py`, new | 1 | VER-89 (a), (b) | The record of `Session(Store(tmp_path / "store"), workspace=...).run(Case.load(cylindrical_pore_case), upto="mesh")`, as `test_run.py` walks it: read back equal to `RunResult.record()`; rewritten as `nanopnp/run/v0.5`, with `schema` dropped, and with an unknown key, each refused by class with `file` and its bytes unchanged, the first two naming both schemas; a copy with a NaN quantity written and read back NaN | exact |
| `tests/tier1/test_run_record.py`, new | 1 | VER-89 (c) | `record_uses` of `src/nanopnp` empty; on a synthetic package, each forbidden use found at its file and function; a stale exemption fails | exact |
| `tests/tier1/test_quantities.py`, new | 1 | VER-90 | Each row's pint text parses and matches its symbol's dimension; `shown`'s factor against pint's conversion to the display unit; every suffix and field of the five old tables, written out in the test, resolves as before | 10⁻¹² relative |
| `tests/tier1/test_project.py` | 1 | FR-32 | The charged tube's study walked to `mesh` in a project, as the export test imports it, its record naming a stored entry nothing else names, as the export test adds its `report`: kept while the record reads; rewritten to `nanopnp/run/v0.5`, `runs` is empty, `clean_store()` removes the entry, the export holds no folder of the run and its copy has no problem, and a re-run lists the same folder again | exact |

`uv run pytest tests/tier1/test_run_record.py tests/tier1/test_quantities.py tests/tier1/test_project.py`; the land
runs the rest. The readers of items 2 and 3: their tests and review (§8.2.13 N1).

### Out of scope

- Run labels, `io/results.py` and the comparisons' move: Phase 8's tree (RUL-P7.1-1).
- A converter of an earlier record: none before v1.0 (AZ5; BC20).
- A field's order, its branch and the run's own domain: WP7.04.
- `gui/web/tools.py:UNITS`, the pane's symbols for a case value's unit: Phase 8's rebuild; read from the
  catalogue it would show a symbol for each unit it lacks today, a change of a screen.
- The sweep's member record and dataset: unchanged; a member whose run's record is refused stays listed.

### Open questions

None: the author's question is ruled (RUL-7.03-1).
