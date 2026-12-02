# WP7.03 — The run record and the quantity catalogue

**Status: draft, not yet a plan.** Drafted 2 December 2026 by Fable 5.2 at high effort on the code at `1c8c6a1`.
D4 waits for the author's ruling; the In brief, the details, the items and the verification rows are drafted for
the helper that finishes the plan. It inherits WP7.02's error base and nothing else.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** A run's record, the small file that lists a run's stages, results and numbers, gets one
definition and one reader; today a dozen places in the program each parse the file in their own way. The reader
refuses a record that version 0.7 or an earlier one wrote, as you ruled: after the update a project opens with its
models and studies, each study shows no runs, and running it again brings them back, in seconds where the store
still holds its results. The units of every quantity, written today in four separate tables, move into one
catalogue that each screen, figure and check looks up. No number, label or screen changes otherwise.

**Cost.** One carried session, 4 to 7 agent hours, and three times you act: this answer and two merges. A script
that reads a run's record as a plain table must read its named fields instead.

**What could go wrong.** A place that still reads the file by itself would show an old run half-read: a new check
fails on any such place. A wrong factor in the catalogue would show a number a thousand times off: a test compares
each factor with the unit library's own. No stored number can move, and the thirteen stored runs are compared as
after every package.

**Your call.** What should a clean-up of the store and an export of a project do with the runs an earlier version
left in the folder? *Recommendation:* treat them as absent: one rule everywhere, and a study run again before a
clean-up keeps its results.

## Execution brief

**Scope.** A typed run record under a new schema identifier, one reader and one writer, every other reader moved
onto them, and a guard that keeps them the only ones; one catalogue of units and solved-field quantities, the four
suffix tables read from it. No stage key, stored number, label or screen changes; the record's keys on disk stay
but `schema`.

**Dependencies.** WP7.02, merged. None on another stream.

**Pointers.** §8.2.50 AZ5; RUL-P7.1-1; §8.2.53 BC20; §8.2.6 F4; §5.3.3; §5.3.2's NOTE on QR-08; IF-02's NOTE on
reading; FR-25; QR-08; VER-61; VER-88; VER-89 and VER-90, born here; the architecture survey's R1 and R2; the phase's
verification row.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The record's type | `RunRecord`, a frozen Pydantic model with `extra="forbid"`, in a new `io/runs.py`, under `nanopnp/run/v0.8`. Its keys on disk are today's: `schema`, `case`, `manifest`, `directory`, `store`, `stages`, `artefacts`, `quantities`, `field_norms`, `files`, `threads`. `StageRecord` becomes a Pydantic model there, and `ArtefactRef` (`schema`, `hash`) joins it. `RunResult.record()` returns the model and `RecordedRun.record` holds it; `document()` gives the plain data. No label: that is Phase 8's | AZ5; the identifier names the release that changes it, as §5.3.5's does (BC7); the Pydantic rule of `.claude/rules/python.md`; RUL-P7.1-1. Decided by the plan |
| D2. The one reader | `read_record(directory, *, document=None)` in `io/runs.py`. No file: `MissingFileError`. Not JSON, not an object or not the model: `RunRecordError`, a new `InvalidValueError`. Another schema: `RunRecordError` naming the schema found, the one read and the changelog entry, with the remedy to run the case again. It converts nothing. `held_record(directory)` gives `None` where the reader refuses; `write_record` is the one writer | AZ5: "checks a document's schema identifier and refuses any other; it migrates nothing". Settled; the names and the sentence decided by the plan |
| D3. The readers moved | Each reader of Grounding reads through D2 and takes typed fields. `Project.runs` lists a folder only where its record reads, so a study of an earlier version shows no runs in Study and in Analysis; a comparison that names such a run is a problem carrying the reader's sentence. A re-run writes its record over the old one, in the same folder | AZ5: "its studies show no runs until they are run again". Settled; the seam decided by the plan |
| D4. What an earlier version's runs leave behind | **The author's.** *Recommended: treated as absent.* A store clean-up keeps only what a readable record names, so the stored results of a run of 0.7 go at the next clean-up unless its study is run again first; an export copies only the runs the project lists. The other option keeps them: the clean-up still reads their digests and the export copies their folders as they are | AZ5 says the runs are not shown and not converted; it does not say what a clean-up and an export do with them, and a clean-up removes data. Waits for the ruling |
| D5. `inspect` | `nanopnp inspect` keeps IF-02's reading: it lists a record of another schema key by key, `--json` prints any record as written, and a run directory whose record is of another schema is read as that record. Every other command meets D2's refusal, exit 3 | IF-02's NOTE on reading. Settled |
| D6. The guard, VER-89 | Tier 1: (a) the reader refuses a record of `nanopnp/run/v0.5`, of no schema and of an unknown key, each with its sentence, and migrates nothing; (b) a written record reads back equal, its floats through the canonical encoding, a NaN among them; (c) from the syntax trees, outside `io/runs.py` the record's file name is used only to test, list, time or name the file, or in a function listed with its reason | The phase's verification row; BQ1; the form of VER-88's guard. Decided by the plan |
| D7. The catalogue | `core/quantities.py`: `UNITS`, one row per key suffix (suffix, symbol, pint text, display kind); `DISPLAY`, moved from `plot/data.py`; `FIELDS`, the solved fields (key, label, alias, component, domain `whole` or `fluid`); `unit_of(key)`, by the longest suffix; `quantity(name)`, which resolves an alias, a field key, a species' concentration or any suffixed key, a scalar's domain being `run`. The tables of `post/fields.py`, `plot/data.py`, `io/variables.py`, `validation/comsol.py` and `gui/web/study_tools.py` become views of it and their functions wrappers. No shipped key's unit, label or row changes | The phase entry; R2. `core`, not the survey's `post`: `io/variables.py` reads it and `io` imports no `post` (VER-61). Decided by the plan |
| D8. Public names | `RunResult.record()` and `Session.read(...).record` give a `RunRecord`: a break, listed in `changelog.d/wp7.03.md` with the refused schema and its migration, "run the case again". `nanopnp reproduce` on a folder with no record exits 3, as a file a user gave, where it exited 4. `Registrar.API_VERSION` stays | F4; AZ5; RUL-7.02-1's rule for the exit; the clean break of RUL-7.02-2. Decided by the plan |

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
- `Project._export_runs` copies `_RUN_FILES` and each file of `files` for every folder holding the record, and
  writes the copy's record.
- No code removes a run's folder. A stage's key covers no library version, so a study run again in 0.8 takes
  from the store each result its 0.7 run left there, and its new record names them.
- Treated as absent: `kept_artefacts` reads `held_record` and `_export_runs` walks `Project.runs`. Kept:
  `io/runs.py` gains `named_digests(path)`, which reads `artefacts.*.hash` of any JSON object with no schema
  check, and `_export_runs` copies an unread run's files and `results/` byte for byte.

**D5, `inspect`**

- `cli/running.py:_inspect` picks `manifest.json` for a directory, calls the target readable where its `schema`
  equals this build's, and reads a run through `Session.read` where the manifest is readable and `run.json` lies
  beside it. A run of 0.7 has a readable manifest (`nanopnp/manifest/v0.5` stays), so it would meet D2's refusal:
  `is_run` must also ask that the record beside it declares `RUN_SCHEMA`, and a directory that fails it is listed
  from its `run.json`.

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
missing file and gives the reader's for a refused one.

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

### Work items

Drafted; the finishing helper sets the executors and the checkpoints.

- [ ] 1. `src/nanopnp/io/runs.py` and `pipeline/run.py` onto it (D1, D2).
- [ ] 2. The library's readers: `api/project.py`, `api/reproduce.py`, `api/session.py`, `validation/runs.py`,
  `cli/running.py`, `cli/reading.py` (D3, D4, D5).
- [ ] 3. The workbench's readers: `gui/render.py`, `gui/web/study.py`, `study_tools.py`, `runs.py`,
  `analysis.py`, `meso.py`, `pages.py` (D3).
- [ ] 4. The guard (D6).
- [ ] 5. `src/nanopnp/core/quantities.py` (D7).
- [ ] 6. The views (D7).
- [ ] 7. The records: `changelog.d/wp7.03.md`, `docs/guide/concepts.md`, `holds-now.yaml`'s AZ5 (D8).

### Verification

Drafted rows.

| Test file | Tier | Identifiers | Oracle | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_run_record.py` | 1 | VER-89 (a), (b) | D6's three refusals by class, `file` and schema named; the record a walk to `mesh` of `cylindrical_pore_case` writes, read back equal, and one built with a NaN quantity | Exact |
| `tests/tier1/test_run_record.py` | 1 | VER-89 (c) | No finding on the tree; each forbidden use found on a synthetic package; a stale exemption fails | Exact |
| `tests/tier1/test_quantities.py` | 1 | VER-90, proposed | Each row's pint text parses; `shown`'s factor equals pint's conversion to the display unit; every suffix of the five old tables resolves to its old unit | 10⁻¹² relative |
| `tests/tier1/test_project.py` | 1 | FR-32 | A study whose one record declares `nanopnp/run/v0.5` lists no run; D4's clean-up and export, as ruled | Exact |

### Out of scope

- Run labels, `io/results.py` and the comparisons' move: Phase 8's tree (RUL-P7.1-1).
- A converter of an earlier record: none before v1.0 (AZ5; BC20).
- A field's order, its branch and the run's own domain: WP7.04.
- `gui/web/tools.py:UNITS`, the pane's symbols for a case value's unit: Phase 8's rebuild; read from the
  catalogue it would show a symbol for each unit it lacks today, a change of a screen.
- The sweep's member record and dataset: unchanged; a member whose run's record is refused stays listed.

### Open questions

- D4, for the author: the question of the hand-off note.
