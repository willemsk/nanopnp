# WP8.11 — The results file

**Status: a draft, one decision put to the author; not started.** Drafted and grounded at `4b3976d` on 13 December
2026 by Fable 5.2 at high effort. Lanes where they pay, by the author. The In brief, the implementation details, the
work items, the verification rows and what is out of scope follow the author's answer on D3.

Inherits the Phase 8 plan's entry, [WP7.05's definitions over a run](../phase-7/wp7.05-the-definitions.md),
[WP7.03's run record](../phase-7/wp7.03-the-run-record-and-the-quantity-catalogue.md) and
[the tree's design round](../../design/reviews/2026-11-21-tree.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## Execution brief

**Scope.** The Phase 8 plan's WP8.11 entry, a library package with no screen: the project's results file,
`results.yaml` under `nanopnp/results/v0.9`; its facade, `Project.results`; a project's `comparisons/` read once
into it; and a definition of the file evaluated by the library at sampled points of a run. **Depends on** nothing
unmerged. **Pointers:** FR-32; §5.3.5; §3.1's NOTE on a definition over a solved run; QR-13; WB-54, WB-58, WB-60,
WB-63; REV-268; RUL-P7.1-1, RUL-P8.3-4, RUL-7.18-2; the Phase 8 plan's criterion 9. **To amend with the plan:**
VER-109, new, and Appendix A's FR-32 row; §5.3.5 for the author's ruling on D3; the record
`specification/history/wp8.11-the-results-file.md`. **To amend with the build:** §5.3.5's sentences on the file,
the facade and the move; §3.1's NOTE for a definition one run refuses; `holds-now.yaml`'s AZ5 and RUL-P7.1-1's
line; REV-268's placing.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The file | `io/results.py` holds `ResultsFile`: the five branches §5.3.5 names, each typed as far as a ruling fixes it. A plot group is a map alone, holding what a comparison's file holds today; WP8.12 adds the other plot types after its design round, each new key with a default, so a file this package writes still reads | §5.3.5; WB-54, WB-60; the round's open point is REV-273's point 1, and a format drawn ahead of its round is the rewrite RUL-P7.1-1 avoided; decided by the plan |
| D2. The facade | `api/project/results.py:ProjectResults`, reached as `Project.results` and public as `ProjectResults`; `api/results.py` keeps `RunData`. Each write is read back before it replaces the file. A file its reader refuses is never written over: the facade raises, naming the file, and the project still opens. The results' problems are a list of their own, `Project.results.problems()`; `Project.problems()` is unchanged. An export copies `results.yaml` as it is | The survey's step R5, "not more methods on `Project`"; §5.3.5's rule that a refused value leaves the file's bytes; decided by the plan |
| D3. When the comparisons move | **The author's, asked.** Whether a project's comparisons move into the file when its results are first opened, so that this package changes nothing a user sees, or when the project is opened, with today's Comparison screen rewired or removed. Recommended: when the results are first opened | §5.3.5 says the folder goes "from that package" and not at which moment; RUL-P8.3-1 keeps today's workbench until WP8.13 |
| D4. What a comparison becomes | A comparison node of Data whose id is the comparison's name, with its two runs, and a map group naming it with its quantity, colour map and range. Its view `difference` stays, `maps` is `side_by_side`, `mirrored` stays, and `mesh` is `mirrored` with the mesh layer on. A file is removed only once the results file holding it is written; one its reader refuses stays and is a problem; the folder goes when it is empty. A comparison already held, equal, is removed and not added twice | WB-54, WB-57, WB-60, WB-63; a crash between the two writes must not double a node; decided by the plan |
| D5. A definition of the file | `definitions` holds the user's constants and expressions by name and the library's names shown. A write checks the name, the grammar and the unit, with no run. Over a run each definition is checked with those it reads: one the run refuses, and each that reads it, is a problem naming it, and the rest are evaluated. `values` returns a definition at points for a run node, and for a comparison node both runs', the second read under the first's names | WB-58; §3.1's NOTE; RUL-7.18-2; one list serves runs of several physics models, so a name one run lacks must not hide the others; decided by the plan |
| D6. A node's runs | A run node names a run's folder or follows its study's newest; a sweep node gives its members' runs; a comparison two; a revolution its run node's. The newest is by the run record's time, the rule both shells apply, moved to `ProjectRuns.newest_first`, which both then call. A node whose run holds no record this version reads is a problem at the node, never a refusal | §5.3.5; WB-61; RUL-7.03-1; decided by the plan |
| D7. Verification | VER-109, new, Tier 1, on the cylindrical pore's case imported into a project and solved at two biases: the file read back equal; two comparisons read once; a definition equal to its closed form at sampled points; a refused file left as it is | Criterion 9; §8.2.13 N1, a core mechanism; decided by the plan |
| D8. Lanes | Serial, expected: about 165 minutes serial against 145 in lanes, a gain of 20 where 30 are asked, and both lanes would write the facade's module. Confirmed once the items are drafted | RUL-p722-1, RUL-p722-2 |

Eight rows against a guideline of six: the file, its facade, the move and the definitions each hold a choice that
decides what a user's project keeps.

### Grounding

Facts at `4b3976d`.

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
- `io.expressions.parse(text, site).names` gives the names an expression reads.
- Measured on the fixture of D7: the fields hold `phi_V` over the whole domain and `c_Cl-_mol_m3`,
  `c_Na+_mol_m3`, `j_Cl-_A_m2`, `j_Na+_A_m2`, `p_Pa` and `u_m_s` over the fluid; the library's names are `F`,
  `speed`, `space_charge`, `j_Cl` and `j_Na`; `RunData.write_fields` takes 0.13 s. The definition `k*r**2 + z`,
  with `k` of 2 nm⁻¹ and the result in nm, equals `2r² + z` within 9.0 × 10⁻¹⁴ relative at 1,000 points, none
  NaN.

**D6.**

- `ProjectRuns.of` returns a study's runs sorted by folder name, a hash. `gui/web/study.py:StudyModel.records`
  and `gui/web/analysis.py:AnalysisModel.choices` each sort them by `run.json`'s `st_mtime`, the newest first.
- `sweep.collect.read_members(sweep)` gives each member's `directory`, absolute or relative to the sweep, and
  None where it did not run. `ProjectRuns.sweeps(study)` gives a study's sweep folders.
- `ProjectRuns._run_name` gives a run's POSIX path relative to the project and refuses a folder outside it.

**D7.**

- `tests/conftest.py:cylindrical_pore_case` is a session fixture: a supplied mesh, `epnp-ns`, a bias of 0.02 V.
  Measured: imported into a project with `Project.import_case` and solved at 0.02 V, then at −0.02 V after
  `Project.studies.set_value(study, "boundary_conditions.bias_V", -0.02)`, it takes 1.2 s for both, the study
  `run-probe`, with no problem listed.
- `tests/tier1/test_project.py::test_fr32_an_exported_project_reads_back` compares the items of the five kinds,
  `comparison` among them.

### Drafted for the finish

The second helper moves this section into *Implementation details*, the work items, the verification rows and the
specification, and deletes it.

**The file's layout.** Every id matches `ITEM_NAME` and is unique in its list; a `label` is text or null.

```yaml
schema: nanopnp/results/v0.9
data:
  - {id: shown, kind: run, label: null, study: run-probe, run: null}   # null follows the newest
  - {id: bias, kind: sweep, label: null, sweep: sweeps/<folder>}
  - {id: tube-bias, kind: comparison, label: null, runs: [runs/a/<key>, runs/a/<key>]}
  - {id: turned, kind: revolution, label: null, of: shown}             # a run node's id
definitions:
  shown: [space_charge]                                                 # the library's names listed
  own:
    k: {value: 2.0, unit: 1/nm}
    bowl: {expression: k*r**2 + z, unit: nm}
probes: [{id: p1, label: null, r_nm: 0.0, z_nm: 0.0}]
cuts: [{id: c1, label: null, axis: r, at_nm: 0.0}]
quantities: [current_A, conductance_S]                                  # record keys, in the order shown
plot_groups:
  - {id: tube-bias, kind: map, label: null, data: tube-bias, quantity: potential,
     view: difference, colour_map: null, range: null, mesh: false}
```

A run's path is relative to the project, by `ComparisonFile`'s rule. The model refuses a `data`, an `of` or a
second id that names nothing or is taken, and a `view` on a group whose data is no comparison. A file with no
`results.yaml` reads as the empty tree, and nothing is written until a write.

**The facade.** `ProjectResults(folder, runs)`: `read() -> ResultsFile`; `write(file)`; `set_definition(name,
variable | None)`; `runs_of(id) -> tuple[Path, ...]`; `definitions(run) -> (Definitions, problems)`;
`values(id, name, r_nm, z_nm) -> tuple[ndarray, ...]`, one array per run, written fields first with
`RunData.fields(write=True)`; `problems() -> tuple[ResultsProblem, ...]`, each `where` (a node's id or a
definition's name) and `message`; and the move of D4, called as D3 rules.

**The items, in order.** 1, `io/results.py` and its read and write. 2, the facade, `ProjectRuns.newest_first`
and its two callers, `PUBLIC` and its mirror, the export. 3, the move. 4, the definitions and `values`. 5, the
specification's sentences, `changelog.d/wp8.11.md`, the records. Each is `main`'s; estimated at 30, 40, 35, 35
and 25 minutes.

**VER-109.** *The project's results file (FR-32; §5.3.5; WB-58, WB-60; criterion 9).* In
`tests/tier1/test_project_results.py`, on the cylindrical pore's case imported into a project and solved at
0.02 V and −0.02 V: (a) a file holding a node of each kind, two definitions, a probe, a cut, two quantities and a
map group is written, reads back equal, and a second write gives the same bytes; (b) two comparisons written by
`Project.runs.new_comparison`, one set to `view: maps` with a range, are read once: each is a comparison node and
a map group holding its runs, quantity, view, colour map and range, the two files and the folder are gone, the
index holds neither name, a second move changes no byte, and a comparison file that is no YAML mapping stays and
is one problem; (c) the file's `bowl` over `k` equals `2r² + z` at 1,000 points drawn in the mesh's box within
10⁻¹² relative, VER-92's tolerance, measured 9.0 × 10⁻¹⁴, and `phi*k*r` equals the same arithmetic on the located
reads; over a comparison node the second run's values are read under the first's names; a definition naming a
field the run lacks is one problem and leaves `bowl` evaluated; (d) a `results.yaml` of another schema is refused,
and no write changes its bytes.

### Open questions

One, handed to the author: D3.
