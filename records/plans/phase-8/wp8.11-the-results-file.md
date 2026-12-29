# WP8.11 — The results file

**Status: delivered, 13 December 2026.** Drafted and grounded at `4b3976d` on 13 December 2026 by Fable 5.2 at high
effort; finished on the author's answer at `815cc23` the same day by the same helper, resumed; built the same day by
an Opus 5.5 helper at high effort. Lanes where they pay, by the author: serial (D8).

**Delivered.** `io/results.py` types `results.yaml` under `nanopnp/results/v0.9` (D1); `Project.results`
(`ProjectResults`) reads, writes, resolves each entry's runs, lists the results' own problems and evaluates the file's
definitions over a run, one a run refuses named while the others evaluate (D2, D5, D6). A project's comparisons move
into the file at the first read of its results, never at its opening (D3, D4; RUL-8.11-1); a new project has no
`comparisons/` folder. `ProjectRuns.newest_first` is the one rule of a study's newest run, called by both shells.
VER-109 (a) to (d) pass in `tests/tier1/test_project_results.py`; the export test of `tests/tier1/test_project.py`
holds the copy's `results.yaml` byte-equal. Records: §5.3.5 and §3.1's NOTE; the guide's *A project's results file*;
`changelog.d/wp8.11.md`; REV-268 built in part. Live: WP8.12 adds the tree's other plot types to the file, each new
key with a default; WP8.13 removes the comparison item.

Inherits the Phase 8 plan's entry, [WP7.05's definitions over a run](../phase-7/wp7.05-the-definitions.md),
[WP7.03's run record](../phase-7/wp7.03-the-run-record-and-the-quantity-catalogue.md) and
[the tree's design round](../../design/reviews/2026-11-21-tree.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** The library learns to keep a project's results in one readable file beside the project file:
which runs you look at, two runs compared, the constants and formulas you define, probes, cuts, the quantities
listed and the plots drawn. Nothing shows on screen yet: the tree of results, the next step, is the screen that
reads it. A formula saved in the file is worked out by the library at any points of a run, and one a run cannot
work out is reported by name while the others still work. As you ruled, your saved comparisons move into the file
only when a project's results are first opened, so today's workbench keeps its Comparison screen as it is.

**Cost.** One carried session, about three agent hours; your touches are this plan's merge and the package's. No
run slows and no number moves.

**What could go wrong.** The tree's design round may reshape how the file lists runs; the file holds only what is
already ruled, and the next step adds to it, so a rewrite is unlikely but possible. Once the new results have
opened a project, today's Comparison screen shows that project with none: they have moved. A move is one way: the
old comparison files are deleted once their content is saved, and a file that cannot be read is left untouched and
reported.

**Your call.** Nothing is open: you ruled when the comparisons move. *Recommendation:* merge this plan; it is
the ground the tree of results stands on.

## Execution brief

**Scope.** The Phase 8 plan's WP8.11 entry, a library package with no screen: the project's results file,
`results.yaml` under `nanopnp/results/v0.9`; its facade, `Project.results`; a project's `comparisons/` read once
into it; and a definition of the file evaluated by the library at sampled points of a run. **Depends on** nothing
unmerged. **Pointers:** FR-32; §5.3.5; §3.1's NOTE on a definition over a solved run; QR-13; WB-54, WB-58, WB-60,
WB-63; REV-268; RUL-P7.1-1, RUL-P8.3-4, RUL-7.18-2; the Phase 8 plan's criterion 9. **Amended with the plan:**
VER-109, new, and Appendix A's FR-32 row; §5.3.5 for RUL-8.11-1; the Phase 8 plan's WP8.13 entry; the record
`specification/history/wp8.11-the-results-file.md`. **To amend with the build:** the records of item 5.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The file | `io/results.py` holds `ResultsFile`: the five branches §5.3.5 names, each typed as far as a ruling fixes it. A plot group is a map alone, holding what a comparison's file holds today; WP8.12 adds the other plot types after its design round, each new key with a default, so a file this package writes still reads | §5.3.5; WB-54, WB-60; a format drawn ahead of its round is the rewrite RUL-P7.1-1 avoided; decided by the plan |
| D2. The facade | `api/project/results.py:ProjectResults`, reached as `Project.results`; `api/results.py` keeps `RunData`. Each write is read back before it replaces the file. A file its reader refuses is never written over: the facade raises, naming the file, and the project still opens. The results' problems are a list of their own; `Project.problems()` is unchanged. An export copies `results.yaml` as it is | The survey's step R5; §5.3.5's rule that a refused value leaves the file's bytes; decided by the plan |
| D3. When the comparisons move | At the first read of a project's results, and at each later read that finds a comparison file; never at the project's opening. This package changes no screen: the comparison item, its file and `Project.runs`' three methods stay for today's workbench until WP8.13. A new project gets no `comparisons/` folder | §5.3.5; RUL-P8.3-1; ruled by the author (RUL-8.11-1) |
| D4. What a comparison becomes | A comparison entry of Data whose id is the file's stem, with its two runs, and a map group of the same id with its quantity, colour map and range. Its view stays, `maps` as `side_by_side`, and `mesh` is `mirrored` with the mesh layer on. A file is removed only once the results file holding it is written; one its reader refuses stays an item with its problem; the folder goes when empty. A comparison already held, equal, is removed and not added twice | WB-54, WB-57, WB-60, WB-63; a crash between the two writes must not double an entry; decided by the plan |
| D5. A definition of the file | `definitions` holds the user's constants and expressions by name and the library's names shown. A write checks the name, the grammar and the unit, with no run. Over a run each definition is checked with those it reads: one the run refuses, and each that reads it, is a problem naming it, and the rest are evaluated. `values` returns a definition at points, one array per run of the entry; over two runs compared the second is read under the first's names | WB-58; §3.1's NOTE; RUL-7.18-2; one list serves runs of several physics models; decided by the plan |
| D6. An entry's runs | A run entry names a run's folder or follows its study's newest; a sweep gives its members' runs; a comparison two; a revolution its run entry's. The newest is by the run record's time, the rule both shells apply, moved to `ProjectRuns.newest_first`, which both call. An entry whose run holds no record this version reads is a problem at the entry, never a refusal | §5.3.5; WB-61; RUL-7.03-1; decided by the plan |
| D7. Verification | VER-109, new, Tier 1, on the cylindrical pore's case imported into a project and solved at two biases | Criterion 9; §8.2.13 N1, a core mechanism; decided by the plan |
| D8. Lanes | Serial. Estimated 165 minutes serial against 145 in lanes, a gain of 20 where *Does it pay* asks 30; and both lanes would write the facade's module and the one test file (*Can it be split*, point 2) | Ruled by the author (RUL-p722-1) and decided by the plan |

Eight rows against a guideline of six: the file, its facade, the move and the definitions each decide what a
user's project keeps.

### Grounding

Facts at `4b3976d`, read again at `815cc23`, which changes no code.

**D1.**

- `src/nanopnp/io/` holds no `results.py`. `io/project.py` holds the pattern: `_Strict` (`extra="forbid"`),
  `read_project` (YAML `safe_load`, the schema checked before `model_validate`, `ProjectFormatError` with the first
  error's path through `io.case.said`) and `write_project` (`yaml.safe_dump(model_dump(by_alias=True, mode="json"),
  sort_keys=False)` through `io.store.atomic_write_bytes`); `valid_name` checks `ITEM_NAME`.
- `io.variables.Variable` is frozen and strict: exactly one of `value` and `expression`, and `unit`, by default
  `dimensionless`. It is the type `RunData.definitions` takes.
- `gui/workbench/scenes.py:ProbeMark` holds `r_nm` and `z_nm`; `CutMark` holds `id`, `axis` (`r` or `z`) and
  `at_nm`. The same module's `Annotated[... | ..., Field(discriminator="kind")]` is the tagged union, as pydantic's
  documentation has it (the project pins 2.14.4).
- `io` imports `core` and `io` alone at module scope. `docs/project/modularity-layering.yaml` holds `api → io`,
  `api → post`, `api → sweep` and the string edge `core → api`: this package adds no edge.

**D2.**

- `api/results.py` holds `RunData` alone: a run's folder, `fields(write=)`, `definitions(entries, names=)`,
  `names()`, `variables()`. `tests/tier1/test_results.py` holds its VER-92 tests.
- `api/project/__init__.py:Project.__init__` builds each part over one `ProjectFolder`. `core/public.py:PUBLIC` and
  the `TYPE_CHECKING` block of `nanopnp/__init__.py` list each part; `validation/modularity.py` compares the two, and
  `cli/reference.py` writes the reference from `PUBLIC`.
- `api/project/runs.py:ProjectRuns._write_comparison` validates the text it will write before
  `atomic_write_bytes`: the pattern of a write read back.
- `api/project/problems.py:Problem.item` is `<kind>/<name>`. `gui/web/frame.py` and `gui/workbench/frame.py` pass
  it to `io.project.split_reference`, which refuses a kind outside `ITEM_KINDS`.
- `api/project/transfer.py:_write_export` copies the project file with `shutil.copyfile`, each run to
  `runs/<study>/<run>` and `sweeps/` whole: a run's path relative to the project holds in the copy.

**D3.**

- Today's workbench reads and writes comparisons as items: `gui/web/analysis.py:AnalysisModel.comparisons` and
  `comparison`; `gui/web/analysis_tools.py` calls `Project.runs.new_comparison` and `set_comparison`;
  `gui/web/pages.py` serves three routes that check `project.items("comparison")`; `gui/web/frame.py` opens
  `comparison/<name>`; `gui/web/changes.py:KINDS` lists the kind. `gui/web/states.py:_solve` and
  `.claude/scripts/gui/render_shell.py` each make `tube-bias`, which
  `tests/tier1/test_gui_screens.py::test_ver78_o_the_comparison_draws_its_difference_and_its_cuts_two_series`, a
  `ci` test, reads.
- The rebuilt workbench has no Analysis: `web/plugins/` and `gui/workbench/suites/` hold none, and
  `web/src/frame/Rail.tsx` lists no comparison.
- `Project.create` makes each folder of `io.project.FOLDERS`, `comparisons/` among them. `ProjectFolder.index`
  skips a folder that is absent, and `_write_comparison` makes its own.
- `ProjectFile.library.comparisons` indexes the names; `open` and `current` may hold `comparison/<name>`
  (`ProjectWindow.open_item`).
- `api/project/problems.py:_comparison_problems` lists a comparison file its reader refuses as that item's
  problem, and `ProjectFolder.index` appends a `comparisons/*.yaml` the index lacks at each `Project.open`.

**D4.**

- Measured, a comparison as `new_comparison` writes it: `schema: nanopnp/comparison/v0.6`, `name`, `runs` (two
  POSIX paths relative to the project, `runs/<study>/<12 hex digits>`), `quantity: potential`,
  `view: difference`, `colour_map: null`, `range: null`.
- `io/project.py:ComparisonFile` refuses a run that is absolute or holds `..`, and a range that is not
  `low < high`; `ComparisonView` is `difference`, `maps`, `mirrored` or `mesh`.
- `quantity` is a name `post.fields.field_difference` takes: a stored key or an alias.

**D5.**

- `RunData.definitions` calls `post.definitions.for_fields`, which checks every entry in one pass and raises
  `DefinitionError` at the first it refuses, returning none. The error holds `message`, `case_paths` and `file`:
  the definition is named in the message alone. An entry that takes a library name is refused.
- `io.expressions.parse(text, site).names` gives the names an expression reads. `post/definitions.py` keeps `_Site`,
  `_reserved` and `_unit_text` private; `io.expressions.NAME` is a definition's name rule.
- Measured on the fixture of D7: the fields hold `phi_V` over the whole domain and `c_Cl-_mol_m3`,
  `c_Na+_mol_m3`, `j_Cl-_A_m2`, `j_Na+_A_m2`, `p_Pa` and `u_m_s` over the fluid; the library's names are `F`,
  `speed`, `space_charge`, `j_Cl` and `j_Na`; `RunData.write_fields` takes 0.13 s. The definition `k*r**2 + z`,
  with `k` of 2 nm⁻¹ and the result in nm, equals `2r² + z` within 9.0 × 10⁻¹⁴ relative at 1,000 points, none
  NaN.

**D6.**

- `ProjectRuns.of` returns a study's runs sorted by folder name, a hash. `gui/web/study.py:StudyModel.records`
  and `gui/web/analysis.py:AnalysisModel.choices` each sort them by `run.json`'s `st_mtime`, the newest first.
  `tests/tier1/test_gui_study_side.py` reads the first; `tests/tier1/test_gui_screens.py`, a `ci` browser file,
  the second.
- `sweep.collect.read_members(sweep)` gives each member's `directory`, absolute or relative to the sweep, and
  None where it did not run. `ProjectRuns.sweeps(study)` gives a study's sweep folders.
- `ProjectRuns._run_name` gives a run's POSIX path relative to the project and refuses a folder outside it.

**D7.**

- `tests/conftest.py:cylindrical_pore_case` is a session fixture: a supplied mesh, `epnp-ns`, a bias of 0.02 V.
  Measured: imported into a project with `Project.import_case` and solved at 0.02 V, then at −0.02 V after
  `Project.studies.set_value(study, "boundary_conditions.bias_V", -0.02)`, it takes 1.2 s for both, the study
  `run-probe`, with no problem listed.
- `tests/tier1/test_project.py::test_fr32_an_exported_project_reads_back` compares the items of the five kinds,
  `comparison` among them. `transfer._RUN_FILES` copies a run's `case.yaml`, `manifest.json` and
  `run.json`, and no fields file.

### Implementation details

**Item 1, `io/results.py`.** `RESULTS_SCHEMA = "nanopnp/results/v0.9"`, `RESULTS_FILENAME = "results.yaml"`. Each
model forbids extra keys. Every id matches `ITEM_NAME` and is unique in its list; a `label` is text or null.

```yaml
schema: nanopnp/results/v0.9
data:
  - {id: shown, kind: run, label: null, study: run-probe, run: null}   # null follows the newest
  - {id: bias, kind: sweep, label: null, sweep: sweeps/<folder>}
  - {id: tube-bias, kind: comparison, label: null, runs: [runs/a/<key>, runs/a/<key>]}
  - {id: turned, kind: revolution, label: null, of: shown}             # a run entry's id
definitions:
  shown: [space_charge]                                                 # the library's names listed
  own:
    k: {value: 2.0, expression: null, unit: 1/nm}
    bowl: {value: null, expression: k*r**2 + z, unit: nm}
probes: [{id: p1, label: null, r_nm: 0.0, z_nm: 0.0}]
cuts: [{id: c1, label: null, axis: r, at_nm: 0.0}]
quantities: [current_A, conductance_S]                                  # record keys, in the order shown
plot_groups:
  - {id: tube-bias, kind: map, label: null, data: tube-bias, quantity: potential,
     view: difference, colour_map: null, range: null, mesh: false}
```

- The classes: `RunNode`, `SweepNode`, `ComparisonNode`, `RevolutionNode`, joined as `DataNode` by
  `Field(discriminator="kind")`; `FileDefinitions` (`own` a mapping of `io.variables.Variable`); `Probe`; `Cut`;
  `MapGroup`; `ResultsFile`, each list empty by default.
- `ResultsFile` refuses: another `schema`; an id taken or no item name; a run or sweep path that is absolute or
  holds `..`; an `of` that names no run entry; a `data` that names no entry; a `view` that is null on a
  comparison's group or set on another's (`mirrored`, `side_by_side` or `difference`); a range not `low < high`;
  a name of `own` that `io.expressions.NAME` does not match; a name twice in `shown`.
- `read_results(folder) -> ResultsFile | None`, None where the folder holds no file; `ResultsFormatError`, as
  `ProjectFormatError`, on a file that is no YAML mapping or is refused. `write_results(folder, file) -> Path`
  dumps as `write_project` does, validates the text it will write, requires it equal to `file`, then
  `atomic_write_bytes`.

**Item 2, `api/project/results.py`.** `ResultsProblem` is a frozen dataclass, `where` (an entry's id or a
definition's name) and `message`. `ProjectResults(folder: ProjectFolder, runs: ProjectRuns)`:

- `read() -> ResultsFile`: the move of item 3, then `read_results`, the empty `ResultsFile()` where it gives
  None; a `ResultsFormatError` is raised as `ProjectError` with its `file`. Nothing is written by a read that
  moves nothing.
- `write(file: ResultsFile) -> Path`: `read()` first, so a refused file raises before anything is written.

> **Outcome — a write checks and does not move.** `write` reads the file held without the move of item 3: a file
> built whole and written after a comparison was made would otherwise take the comparison in and drop it, its file
> removed. A comparison waiting is read in at the next `read`; VER-109 (d) holds either way. §5.3.5 says so.
- `runs_of(id) -> tuple[Path, ...]`, absolute: a run entry's `root / run`, or the first of
  `runs.newest_first(study)`, none where the study has no run; a sweep's members that hold a `directory`, joined
  to the sweep's folder where relative; a comparison's two; a revolution's `runs_of(of)`. An id the file lacks
  raises `ProjectError`.
- `problems() -> tuple[ResultsProblem, ...]`, after `read()`: each entry with a run for which
  `io.runs.held_record` gives None, and each sweep entry whose folder holds no `sweep.plan.PLAN_FILENAME`.
- `ProjectRuns.newest_first(study)`: `of(study)` sorted by `run.json`'s `st_mtime`, the newest first;
  `StudyModel.records` and `AnalysisModel.choices` call it. `Project.__init__` sets `self.results`;
  `ProjectResults` joins `api/project/__init__.py:__all__`, `core/public.py:PUBLIC` and the mirror in
  `nanopnp/__init__.py`. `transfer._write_export` copies `results.yaml` where it is a file, after the project file.

**Item 3, the move**, `_move_comparisons` in the same module, the first step of `read()`:

1. List `sorted((root / "comparisons").glob("*.yaml"))`; with none, return.
2. Read the results file, a refused one raising before any file is touched.
3. For each file, `ComparisonFile.model_validate(_body(path))`; one that raises `ProjectError`,
   `ValidationError`, `ValueError`, `OSError` or `yaml.YAMLError`, or whose stem is no item name, stays.
4. Build a `ComparisonNode` and a `MapGroup`, each with the stem as its id, `mesh` true for the view `mesh`.
   Where the file holds that entry and that group, equal, add nothing; where the id is taken by another, take
   `<stem>-2`, then `-3`.
5. `write_results` once; then unlink each file read; remove the folder where empty; remove each moved name from
   `folder.names("comparison")` and `comparison/<stem>` from `file.open`, set `file.current` to None where it
   named one, and `folder.write()`.

`Project.create` makes each folder of `FOLDERS` except `comparisons`.

**Item 4, the definitions.** `post/definitions.py` gains two public functions: `check_written(name, variable)`,
which refuses, as `DefinitionError`, a name off the rule or reserved, a unit the units library does not know and
an expression off the grammar; and `reads(entries) -> dict[str, frozenset[str]]`, each entry's names among the
entries, an expression off the grammar giving none.

- `set_definition(name, variable: Variable | None)`: `check_written`, then `write`; None removes the name.
- `definitions(run: Path, *, names=None) -> tuple[Definitions, tuple[ResultsProblem, ...]]`:
  `RunData.open(run)`, its fields written where they are not (`fields(write=True)`); for each name of `own`, in
  order, `RunData.definitions` over that entry and every entry it reads, directly or through another, with
  `names`; a `DefinitionError` is that name's problem, with the error's message; the definitions returned are one
  `RunData.definitions` over the names not refused.
- `values(id, name, r_nm, z_nm) -> tuple[ndarray, ...]`: for each run of `runs_of(id)`, `definitions(run)`, the
  second run of a comparison with `names=RunData.open(first).names()`; `fields.locate(r_nm, z_nm)` and
  `Definitions.at(name, located)`. A name the run's definitions lack raises `ProjectError` with its problem's
  message; an entry with no run raises `ProjectError`. NumPy is imported inside the function.

**Item 5, the records.** §5.3.5: the file's branches as item 1 types them, the facade's reads and writes, a
refused file, the results' own problems, the export. §3.1's NOTE: a definition of the results file that a run
refuses is a problem for that run alone. `docs/guide/python.md`: a section on a project's results file, written
by `.claude/rules/user-docs.md`. `changelog.d/wp8.11.md`. `specification/history/`: AZ5's line of
`holds-now.yaml`, RUL-P7.1-1's and RUL-8.11-1's lines, each to its clause. REV-268: built in part. The Phase 8
plan's entry, the stream's page and this plan's Outcome.

### Work items

- [x] 1. `src/nanopnp/io/results.py`, new: the models, `read_results`, `write_results` (D1); done when
  `tests/tier1/test_project_results.py`, new, part (a)'s round trip and part (d)'s refused read, and
  `tests/tier1/test_layering.py` pass. **Executor:** main
- [x] 2. `src/nanopnp/api/project/results.py`, new: `ResultsProblem`, `ProjectResults.read`, `write`, `runs_of`
  and `problems`; `ProjectRuns.newest_first` in `src/nanopnp/api/project/runs.py`, called by
  `src/nanopnp/gui/web/study.py` and `src/nanopnp/gui/web/analysis.py`; `Project.results`, `PUBLIC` and its
  mirror; the export's copy in `src/nanopnp/api/project/transfer.py` (D2, D6); done when
  `tests/tier1/test_project_results.py`, parts (a) and (d) whole, `tests/tier1/test_project.py` with its export
  test asserting the copy's `results.yaml` byte-equal, `tests/tier1/test_public_api.py`,
  `tests/tier1/test_layering.py` and `tests/tier1/test_gui_study_side.py` pass, and the `ci` file
  `tests/tier1/test_gui_screens.py` with `NANOPNP_REQUIRE_BROWSER=1`. **Executor:** main
- [x] 3. The move in `src/nanopnp/api/project/results.py`, and `Project.create` in
  `src/nanopnp/api/project/__init__.py` (D3, D4); done when `tests/tier1/test_project_results.py`, part (b), and
  `tests/tier1/test_project.py` pass. **Executor:** main
- [x] 4. `check_written` and `reads` in `src/nanopnp/post/definitions.py`; `set_definition`, `definitions` and
  `values` in the facade (D5); done when `tests/tier1/test_project_results.py`, part (c),
  `tests/tier1/test_definitions.py` and `tests/tier1/test_results.py` pass. **Executor:** main
- [x] 5. The records of *Implementation details*, item 5; done when `uv run just docs`,
  `uv run .claude/scripts/decisions.py --check` and the land's push gate pass. **Executor:** main
- [x] 6. Compaction checkpoint. **Executor:** main

### Verification

| Test file | Tier | Identifiers | Oracle, and how the test gets it | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_project_results.py`, new | 1 | VER-109 (a), (d) | A module fixture: `Project.create`, `import_case(Case.load(cylindrical_pore_case))`, the study run by `project.session().run(project.studies.case(study))`, then again after `set_value(study, "boundary_conditions.bias_V", -0.02)`. (a): a `ResultsFile` built in the test, written and read through `Project.results`; its sweep entry names an absent folder, one problem. (d): in `Project.open(project.export(tmp_path / "copy"))`, a `results.yaml` under `nanopnp/results/v0.1` and one comparison; `write`, `set_definition` and `read` each raise | Equality of the model and of the bytes; in (d) one assertion per call, on the file's bytes and the comparison's file |
| The same file | 1 | VER-109 (b) | The exported copy of (d)'s kind: two `Project.runs.new_comparison`, one `set_comparison(view="maps", range=[-0.1, 0.1])`; `Project.open` moves nothing; `results.read()` once, then again; a third comparison file holding a YAML list | Exact, one assertion per value carried: runs, quantity, view, colour map, range |
| The same file | 1 | VER-109 (c) | The fixture's project; 1,000 points of a seeded generator in the box of `fields.whole[0]`; `bowl` against `2r² + z`; `c_Na*k*r` against `Located.read("c_Na+_mol_m3")`; a comparison entry of the two runs, its second array against the second run's own reads; `Variable(expression="c_K", unit="mol/m^3")` as the refused one | 10⁻¹² relative, VER-92's; measured 9.0 × 10⁻¹⁴; the NaN pattern exact |
| `tests/tier1/test_project.py` | 1 | FR-32 | Its export test, with a `results.yaml` written first; a project made by `Project.create` holds no `comparisons` | Exact |

`uv run pytest tests/tier1/test_project_results.py`; the land runs the rest. The shells' call of `newest_first`,
the guide's section and the records: the code and review (§8.2.13 N1).

### Out of scope

- The default tree (WB-62), a run named by what differs (WB-63), the links (WB-61), the other plot types and
  their samplings (WB-56), the default quantities (WB-59), every run in Data (REV-273's point 1) and any screen:
  WP8.12.
- The comparison item, `ComparisonFile` and `Project.runs`' three comparison methods leaving: WP8.13
  (RUL-8.11-1).
- A converter of the results file between versions: v1.0's (BC20).

### Open questions

None: D3 is ruled (RUL-8.11-1).
