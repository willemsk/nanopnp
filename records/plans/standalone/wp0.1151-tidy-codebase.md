# WP0.1151 — Tidy the code base before the next phases

**Status: delivered, 29 December 2026; its merge takes `v0.10.0-alpha.2`.** Written by Opus 5.6 at `xhigh`, for speed, the author's choice against the
recommended Fable, and built as a stack of ten pull requests (#1153, #1154, #1156 to #1162 and part 10's above them), of which
the author added parts 9 and 10 on 29 December 2026 (RUL-0.1151-7 to RUL-0.1151-15).

The library's 31 Python files over 1,000 lines are packages of the same name, and the front end's seven are 28 files. Files of
earlier releases are refused with the lines to edit. 18 development tools are in `src/nanopnp_dev/`, which is not installed.
Part 10 settled the open items: maps are read with gemmi, `nanopnp model updates` names what it could not read, and a computed
number keeps its zeros. The package discharges VER-134, amends VER-29, VER-47, VER-49, VER-93, VER-109, VER-112, VER-115 and
VER-133, and keeps every stored number: the walks of VER-62 and VER-80 passed with a largest drift of 1.8 × 10⁻¹⁵ (item 26).

Live constraints for later packages: a source file holds at most 1,000 lines, and the list of longer ones may only shrink; a
warning that no filter names fails its test; `gui/web/` imports nothing of `gui/workbench/`; nothing installed imports
`nanopnp_dev`; a split follows *Splitting a module* or *Splitting a TypeScript module* in `.claude/rules/python.md`; a number
that the workbench shows is `exact` only where nothing computed or recorded it; and the explainers' three modules wait for
Phase 16.

Evidence: the Outcomes under *Work items* and the reviews of [the plan](../../code_reviews/wp0.1151.md) and of parts
[1](../../code_reviews/wp0.1151-2.md), [2](../../code_reviews/wp0.1151-3.md), [3](../../code_reviews/wp0.1151-4.md),
[4](../../code_reviews/wp0.1151-5.md), [5](../../code_reviews/wp0.1151-6.md), [6](../../code_reviews/wp0.1151-7.md),
[7](../../code_reviews/wp0.1151-8.md), [8](../../code_reviews/wp0.1151-9.md) and [9](../../code_reviews/wp0.1151-10.md). Open
under `docs/project/review/`: REV-0.1151-2, which the package for the screen items takes, and REV-0.1151-8, on the zeros of a
run's bias, which the author has been asked about.

This plan has no phase plan above it: the author's request and rulings set its scope
([RUL-0.1151-1 to RUL-0.1151-15](../../../specification/history/wp0.1151-tidy-codebase.md)). `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Your results stay as they are. The long files of the library and of the browser's code are split. New checks
stop a change that adds a warning, unused front-end code or an oversized file. Tools that only this repository uses are no
longer installed. Cases, models and projects made with version 0.9.0 or earlier no longer open, and neither do projects made
with 0.10.0-alpha.1, your saved model library included. The program names the lines to edit. Runs solved in them open only in
the version that solved them. The last part fixes the five open items you chose and two faults of the map. You will see
48.00 pA beside 47.99 pA, a clearer glossary entry, and a model library that cannot be read named when you ask for updates.
Six rare kinds of density map no longer open, each with its reason.

**Cost.** The work took 14.5 agent hours and 18 of your touches. The plan estimated 21 to 31 hours and 25 touches for the
first eight parts, and the two you added were expected to take 2 to 3 hours. One free development tool is added.

**What could go wrong.** Moved code could behave differently: a wrong button, map or form would show it. A script compared
every moved piece with its original. Density maps are read by another library, which could place one wrongly. The new reader was
checked against the old one on every kind of file that it reads.

**Your call.** You settled the seven open items and the two faults on 29 December 2026: seven are fixed here, one stays as it
is, and the times of runs change later, with the other screen items. One small question is open, and it holds nothing up: should
a run's bias, which you typed, read 50 mV where it now reads 50.00 mV? *Recommendation:* keep 50.00 mV, so that it stands at
the precision of the current beside it.

## Scope

*Ruled by the author (RUL-0.1151-1, RUL-0.1151-7 to RUL-0.1151-15).* Results and every stored number stay as they are, and
behaviour too but for part 2's refusals and part 10's fixes. Each gain is held by an automatic check.

**It delivers**, as one stack of ten linked pull requests, from the bottom up:

1. **Checks, and what they find.** New checks fail on a new problem (D4), a size limit stops files growing (D3), and dead
   code goes.
2. **The old formats go.** A file of an earlier release is refused with what to do about it, and no longer converted (D5).
3. **The development tools leave the library** (D6).
4. **The library's formats, pipeline and project folder split**: eight modules of `io/`, `pipeline/`, `sweep/` and
   `api/project/` (D8).
5. **The library's charge, geometry, figures and explainers split**: eight modules (D8).
6. **The workbench's layers.** `gui/web/` imports nothing of `gui/workbench/` (D7), and the scenes' module is split.
7. **Analysis and Study split**, each with its view-model (D8).
8. **The other suites, the frame and their view-models split**, then the records of parts 1 to 8.
9. **The seven long TypeScript files split**, with no change in what the screens do (D11).
10. **Five open items fixed**: maps read with gemmi, a refused library named by `nanopnp model updates`, the zeros of computed
    values and the glossary's *Changed setting*, and two repairs of the repository's own tools; and two faults of the map that
    the review of part 9 found (D12).

**It leaves out** what *Out of scope* lists with its owner.

**It is complete when:**

1. No Python file under `src/nanopnp/` is over 1,000 lines, and the size test names no exception among them (VER-134 (a)).
2. A warning that no filter names fails a test run, and unused front-end code fails the front end's build (code and review;
   the gate and CI run both). No TypeScript file is over 1,000 lines, and the size test's list names the three of
   `src/nanopnp_dev/` alone (VER-134 (a)).
3. No code under `src/nanopnp/` converts, moves or looks for a file of an earlier release (VER-47, VER-109; code and review).
4. No installed module serves only this repository's own tests, scripts or documentation, the explainers' two packages and
   `explainer_index.py` apart, which wait for Phase 16 (VER-134 (c); code and review).
5. No module of `gui/web/` imports `gui/workbench/` (VER-134 (b)).
6. The recorded answers of the component tests are unchanged by parts 3 to 9, the stored walks of VER-62 and VER-80 pass with no
   number recorded again, and each moved definition is its original but for the differences its pull request lists (D2).
7. A CCP4 or MRC map reads with gemmi as it read before, on every origin and axis layout (VER-49), and REV-0.1151-1, -3, -5,
   -6 and -7 are closed.

**Why it is neither a chore nor a phase's work.** It held decisions for the author and takes several sessions, so it is more
than a chore. No phase needs it, and it changes no phase's scope and no completion criterion, only when the builds of Phases
12 and 15 may start.

**What it overlaps.** No other pull request is open and no stream is open (28 December 2026). The re-plan (pull request
1150) placed work that touches the same files:

| Work | What it shares with this package | Order |
|---|---|---|
| Phase 12, validation | `validation/`, `docs/validation/cases/`, the solver's modules | Its build starts after part 5. |
| Phase 13, the electrolyte | `io/case`, `io/models`, `charge/`: a new case format | After part 5, so that it converts nothing old and edits files that are already split. |
| Phase 15, the agent interface | `api/project/`, the workbench's plugins | Its build starts after part 6. |
| Phase 16, figures and explainers | `validation/explainer*`, `plot/data`, the views | After this package. It takes the explainers' code up (D6). |
| Phase 17, the conversions of v1.0 | None: they start from v1.0's own formats (IF-01; RUL-p1150-17) | None. |
| The screen items (RUL-p1150-18) | `gui/workbench/suites/`, `web/src/frame/` | After this package. It also writes a run's time in one form on both screens (RUL-0.1151-10). |
| The development records (RUL-p1150-19; REV-p1132-1) | `justfile`, `pyproject.toml`'s source-archive lists, `docs/scripts/` | Either order, and the later one rebases. This package moves Python tools and no record. |
| The trial of Dockview (RUL-p1150-22) | `web/src/platform/`, in part 1 alone | After part 1. |

The next phases may be planned while this package is built. Their plans name symbols as `path:symbol`, so a plan written before
the part that moves a file is checked against the moved file before its build.

## Execution brief

The package depends on no other and discharges no new requirement. It keeps QR-13, QR-14 and §5.1's table of modules, IF-03 and
FR-32 as part 2 amends them, and every result (VER-62, VER-80). Its own check is VER-134. This plan's commit defines VER-134,
with its entry in Appendix A, and adds the package to §8.1's NOTE on the order of the phases and to §8.3's estimate.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Scope and how far the split goes | The *Scope* above: all 31 Python modules over the limit are split, 15 of the workbench and 16 of the library | The author's answer, against the recommendation, which held the library's 16 at their size; ruled by the author (RUL-0.1151-1) |
| D2. No visible change | A split changes no statement but imports, `self` references, the methods that hand a call on (D8) and a merged duplicate, and a log line names the module it named before (*How each split is made*, step 7). `.claude/scripts/same_tree.py` gains `--moved`, which compares each moved definition, and every other statement of the module, with its original and lists every difference, and the pull request gives that list | VER-122 (c) compares an answer's outline and not its values, so the recorded answers alone would miss a changed number. The script already compares syntax trees; decided by the plan |
| D3. The size limit | 1,000 lines a file, for the `.py` files of `src/nanopnp/` and `src/nanopnp_dev/` and the `.ts` and `.tsx` files of `web/src/` and `web/plugins/`. A test names each file over it with its count: the file may shrink, which its count follows, and may not grow, and one now within the limit leaves the list. A file that moves is listed at its new path with the count that the move leaves. Each split shortens the list. Part 8 leaves ten files on it, and part 9 three: `modularity.py`, `apbs.py` and `errors.py` of `src/nanopnp_dev/`. The tests' files are outside the limit | 1,000 is pylint's default (`max-module-lines`), the practice the author asked for; ruled by the author (RUL-0.1151-2, RUL-0.1151-6) |
| D4. The checks that join | A warning that no filter names fails a test; `knip`, a development dependency, fails on unused front-end code; ruff gains `C4`, `DTZ`, `FLY`, `FURB`, `G`, `LOG`, `PERF`, `PGH`, `PIE`, `PLE`, `PLW`, `PTH`, `RSE` and `SLOT`; mypy gains `redundant-expr`, `truthy-bool`, `ignore-without-code` and `deprecated`; and D3's limit | "Stop on new problems". Left out, because they report noise here: `TRY`, `TC`, `FBT`, `ARG`, `SLF`, `PT018`, `S`, `ERA`, `PLC0415` (VER-72 holds it) and mypy's `possibly-undefined`; ruled by the author (RUL-0.1151-2) |
| D5. Old formats | Remove what converts, moves or looks for a file of an earlier release. The project file loses its `comparisons` key and becomes `nanopnp/project/v0.10`. A case, a physics model or a project under an earlier identifier is refused with the lines to change (*The refusals*), as `nanopnp/case/v0.5` is today, and no byte of it changes. The user's own library is such a project, and is refused in the same words, not converted. A run solved under an earlier identifier is refused for the case it records, and no longer stands for its study. A last project that the workbench would reopen at its start, and that is refused, is said in the log, and the workbench starts with none. Tracked files under an old identifier, the shipped models' project file among them, are rewritten to the present one | "No", to whether such files must still open. A removed key moves an identifier (§5.3.1's NOTE on the case schema). The identifier `v0.9` was also written by builds after 0.9.0, so no one release opens every such file, and the refusal says what to edit; ruled by the author (RUL-0.1151-5), the refusals' words and the library's decided by the session (the ruling record's NOTE) |
| D6. The development tools | 17 modules of `validation/` and `cli/reference.py`, 10,320 lines, move to `src/nanopnp_dev/`, which no wheel or source distribution carries; the explainers' three stay until Phase 16. The checks of a source file read the new folder too: the size limit, the import guard, the error base, the NaN gates, the run record's guard and the search for import cycles. The layering record and the backend's list describe the installed library alone | No installed command, public name or screen reaches them, but for `dx_text`, which stays. A move must not take 10,320 lines out of the checks they pass today, while a folder that nothing installed may import (VER-134 (c)) needs no place in the layer order; ruled by the author (RUL-0.1151-3), the checks decided by the plan |
| D7. The workbench's layers | `server.py`, `background.py`, `selftest.py` and `states.py` move to `gui/workbench/`; `forms.py` and `jobs.py` move to `gui/web/`, and `Look` to `gui/web/look.py`, while `gui/workbench/{forms,interface}.py` still export every name that a plugin imports; `to_field` and `to_study` move to `gui/web/blocked.py`. `gui/web/` keeps its name | §5.1's row already puts the server in `gui/workbench/`. A rename would touch 172 files for no gain; decided by the plan |
| D8. How a module is split | It becomes a package of the same name, and every name that another module, test, guide or registry imports stays importable from it. A class over the limit keeps its name, its state and each method that other code calls, and hands its work to parts, each a class given one shared reader. No mixins | No importer, `PUBLIC` entry, registry string or installed plugin changes, and two lanes can move files side by side. Composition keeps each part testable alone, where a mixin would leave one class of 94 methods in more files; decided by the plan |
| D9. Delivery | A stack: part 1 (items 1 to 7: the checks and the dead code), part 2 (items 8 to 11: the old formats), part 3 (items 12 to 14: the development tools), part 4 (items 15 to 20: the library's formats, pipeline and project), part 5 (items 45 and 21 to 27: its charge, geometry, figures and explainers), part 6 (items 28 to 31: the workbench's layers), part 7 (items 32 to 37: Analysis and Study), part 8 (items 38 to 44: the other screens and the records), part 9 (items 46 to 52: the front end's seven long files), part 10 (items 53 to 59: the open items, with the records' item 58 last), bottom to top | Each part passes the gate alone and is reviewed alone. The library comes before the workbench, so that Phase 12 can start building sooner. Part 9 comes before part 10, which changes what a screen shows, so that part 9 is held to the answers recorded before it; ruled by the author (RUL-p986-1, RUL-0.1151-4; parts 9 and 10 RUL-0.1151-7, RUL-0.1151-9 and RUL-0.1151-11 to RUL-0.1151-15), the order decided by the session |
| D10. Lanes | Serial in parts 1 to 3, 6 and 10. Lanes A and B in part 4 (items 15 and 16; 17 and 18), part 5 (21 and 22; 23 and 24), part 7 (32 and 33; 34 and 35), part 8 (38 and 39; 40 and 41) and part 9 (47 and 48; 49 and 50), each joined A then B | By the plan's estimates each split saves 30 to 41% of its part, 80 to 200 minutes (*The lanes*). Parts 1 to 3 and 6 fail *Disjoint files*: their items edit the same files. Part 10 is five small fixes, a part of a kind that took 0.6 to 0.7 agent hours, so lanes cannot save 30 minutes; ruled by the author (RUL-p722-1), decided by the plan, and for parts 9 and 10 by the session |
| D11. How a TypeScript module is split | Its parts are files beside it, and the file keeps its path and what gives it its name: `mount`, `Furniture`, `FormView` and `registerHostCommands`. Every importer names the part that now holds the name, and no file re-exports one. The map's `mount`, one function of 1,777 lines, hands its variables to a class `MapState` and its functions to parts that take that class. `.claude/scripts/same_tree.mjs`, beside the script for Python, compares each moved declaration with its original | The compiler resolves every import and `just web` fails on a missed one, so the reasons that a Python package exports its old names (D8) do not hold here: no string, patch or plugin names these files, but for `map/view` and its like in `plugins/views/index.ts`, which keep their address. `same_tree.py` reads Python alone. Decided by the session within the author's "with no change in what the screens do" (RUL-0.1151-7) |
| D12. The open items | Maps are read with gemmi and still written through GridDataFormats, with no bound on NumPy. `nanopnp model updates` names a refused library as `nanopnp model list` does. A computed or recorded value keeps its trailing zeros, and a value that the user typed stays as typed. The glossary's *Switch* becomes *Changed setting*. `kit.cjs` loses its three unused phases. The test of a worker's early end ends the worker inside the test it is about. A renamed model and an embedded input still write into a refused file. The map's probe gives the box of a Shift-drag, and a late refusal of its marks is passed over | Ruled by the author: RUL-0.1151-8, RUL-0.1151-9 and RUL-0.1151-11 to RUL-0.1151-15 |

### Grounding

Read and measured at `2bc7764`, and again for the wider scope at `66ac68d`, which adds only this plan's draft.

**D1, D3 (sizes)**

- `src/nanopnp` holds 146,671 lines in 303 modules, 49,697 of them in `gui/`. 34 modules are over 1,000 lines: 15 in
  `gui/`, three that D6 moves (`validation/{modularity,apbs,errors}.py`), and 16 others: `plot/data.py` (2,390),
  `pipeline/{run,checks}.py`, `api/project/{models,runs,results}.py`, `charge/{protonation,stage,fields}.py`,
  `geometry/{region,contour}.py`, `io/{models,case}.py`, `sweep/plan.py` and `validation/{explainers,explainer_export}.py`.
- The 15 of `gui/`: `workbench/suites/{analysis,study,molecular,meso,physics,continuum,library}.py` (4,642, 3,241, 2,429,
  2,265, 1,712, 1,183, 1,025), `workbench/{scenes,frame}.py` (2,540, 1,594) and
  `web/{plane,study,meso,molview,analysis,physics}.py` (2,161, 1,906, 1,481, 1,239, 1,232, 1,133).
- The largest classes: `AnalysisSide` (2,931 lines, 94 methods), `StudySide` (1,337), `api/project/models.py:ProjectModels`
  (1,273), `MesoSide` (1,240), `MolecularSide` (1,140), `FrameSide` (942) and Study's `_Form` (910).
- Seven TypeScript files are over the limit: `web/plugins/views/map/{view,furniture}.ts` (2,109, 1,381),
  `web/plugins/views/{table,molecule,plot}/view.ts` (1,384, 1,213, 1,146), `web/src/frame/Form.tsx` (1,264) and
  `web/src/frame/commands.ts` (1,114).
- `tests/tier1/architecture/test_layering.py:test_mod13_no_module_of_the_io_split_exceeds_the_bound` is the only bound on
  size today, 1,266 lines for six named files. pylint 4.2.1's generated defaults hold `max-module-lines=1000`. Ruff has no
  rule on a module's length.

**D2, D8 (how a split keeps its behaviour)**

- `modularity.py:module_graph`, which VER-61 holds free of cycles, does not count a package's own `__init__` against its
  parts, so a package that exports its parts passes while each part imports its siblings directly. `api/project/` is built
  so today.
- Strings that name a module to be split, all of which a package of the same name answers: `core/stages.py` (`charge.stage`,
  `charge.protonation`, `geometry.contour`, `geometry.region`), `core/public.py` (`pipeline.run`, `io.models`,
  `api.project.{models,runs,results}`), the recorded answers' `index.json` (`gui.workbench.{scenes,frame}`,
  `suites.study`), `docs/guide/charge.md` (`plot.data`) and `examples/plugin` (`gui.workbench.scenes`). None of the 31 is run
  with `python -m`, and nothing stored holds a class's module.
- Files keyed by a path that a split changes: `modularity.py` (`pipeline/run.py`, the default of `stage_sets` and
  `function_literals`; `charge/fields.py`, a registry point), `errors.py`'s lists of allowed raises (`io/case.py`,
  `charge/protonation.py`, `gui/web/study.py`), `tests/tier1/physics/test_model_interface.py` (`io/case.py`) and `test_stage_conformance.py` (`charge/stage.py`).
  `costs.py:instrument` replaces a name in every module that holds it, so an export suffices for its own lists and for
  `speedup.py:REV171`, which names `enforce_spacing` at `geometry.contour`. `stage_sets` reads one file, and
  `test_stage_conformance.py` asserts that it finds nothing, so after the split it must read every part of `pipeline/run/`, or
  the test passes without looking at the others.
- `explainer_index.py:solver_digest` takes the explainers' own files by `glob("explainer*.py")`, which misses a package's
  parts. It must also read `explainer*/`, or the digest stops noticing a change of the exporter.
- 54 lines of 20 test files replace a name of these modules with `monkeypatch`. On a package such a line would replace the
  exported name alone, which no part reads, and the test would pass without testing. Each must name the part that uses it.
  *The patches of part 5* gives those of its modules.
- Every split under *The parts* was checked on the syntax tree: each part is under 1,000 lines and the parts of a module
  import each other in one direction. `ProjectModels` holds no state but its folder. Checked again for part 4's eight modules
  at `539b6d1`, after parts 1 to 3: `study_layer` of `io/models.py` takes a `ModelRecord` and moved to that part. Checked
  again for part 5's eight modules at `e257c43`, and no row changed.
- `suites/__init__.py:SIDES` maps a plugin's folder to its class, and `app.py` calls a handler by its key in `reads()` or
  `writes()`, so a method's class and module are free to change. `web/tests/writes.json` holds each write's name and arguments.
- `AnalysisSide` holds five attributes: `opened`, `lock`, `unfolded`, `scrubbed` and `columns`. Its methods meet in a small core of
  reads and in `_write`. The module's other 91 definitions are 1,250 lines of wording and geometry that take no side.
- `cli/common.py:_configure_logging` prints `%(name)s`, and nine of the 31 modules log under `__name__`: `pipeline/run.py`,
  `sweep/plan.py`, `api/project/{runs,results}.py`, `charge/{protonation,stage}.py`, `geometry/{region,contour}.py` and
  `validation/explainer_export.py`. In a part, `__package__` is that same name. D7 moves three more: `server.py`, `states.py` and
  `jobs.py`.
- Statements that define nothing by name: `charge/fields.py` registers its three forms at module scope, and `api/project/{runs,
  models}.py`, `plot/data.py` and `suites/analysis.py` hold `type` aliases. `io/case.py`, `api/project/models.py` and
  `suites/library.py` assign two names at once.
- Tests of one suite call another's side: `test_gui_follow.py` and `test_gui_notebooks.py` call `AnalysisSide`,
  `test_gui_{history,molecular_side}.py` and `test_meso_charge.py` `MesoSide`, `test_gui_library_side.py` `MolecularSide`, and
  `test_gui_{continuum,physics,study}_side.py` `FrameSide`. The methods they call stay on the class, so no lane edits the
  other's tests.
- `tests/gui/gui_named.py:Named` asserts each side's dictionaries and sets by name from `vars(side)`. A part that kept a
  dictionary of its own would escape it.
- `VER-122 (c)` compares an answer's outline. The values are held by the suites' own Tier 1 tests, the component tests and
  D2's comparison.

**D4 (checks)**

- CI run 52332454004 printed 22 warnings in Tier 1, two in each of its two browser legs and none in Tier 2, each raised in a
  third party's code: MDAnalysis's `UserWarning` on a placeholder `CRYST1` record (11); NumPy 2.5's `DeprecationWarning` on
  setting an array's `dtype`, from mrcfile 1.5.4, through which `density/map.py` reads and writes CCP4 maps (9); the
  `PytestUnraisableExceptionWarning` of MDAnalysis's `ReaderBase.__del__` on a file it refuses (2); and
  `PytestRemovedIn10Warning` from pytest-playwright's own `_BaseUrlFallback.base_url` (4).
- The mrcfile warning is the one that matters. `pyproject.toml` sets no upper bound on NumPy, so a NumPy that drops the
  setting would break every CCP4 map. mrcfile 1.5.4 is its latest release.
- With `error` and the four entries under *The checks' settings*, about 2,900 tests of 13 Tier 1 folders were run, and five
  failed, each on a leak of this repository's own that no run had shown. `structure/fetch.py` leaves the `HTTPError` of a
  refused download open (four tests), and `tests/tier1/api/test_store.py:test_fr27_a_walk_in_another_program_stops_a_clean_up`
  a file. Tier 1's other seven folders (`architecture`, `materials`, `numerics`, `physics`, `plot`, `solve`, `validation`), its
  `ci` tests, Tier 2 and the browser suite are not measured.
- knip 6.59.0 (ISC, Node 20.19 or later) reads `web/` in 3.5 s. With the settings below it reports no unused file, one
  unlisted package (`@lumino/disposable`, `src/platform/commands.ts`), 27 unused exports and five unused types, and no hint on
  its own configuration. It exits 1 on any finding. `just web` runs Biome first, in the push gate and in CI's `tier1` and
  browser legs. `web/package-lock.json` holds `@lumino/disposable` 2.1.6, and `web/licences/index.json` covers `@lumino/`.
- The 14 ruff families report 109 places in the whole repository, 58 of them in `src/`; 39 of the 109 are `PERF401`. One shows
  on a screen: `gui/web/study.py:_when` words a run's time in the server's local zone, where `suites/analysis.py:_time_of`
  writes UTC. D2 keeps both as they are, so `_when` names the local zone in its code.
- mypy's `redundant-expr` reports five conditions that are always true or always false, and the other three codes none.

**Dead code (part 1)**

- Nothing in `src/`, the tests, the scripts or the documentation refers to: `gui/web/analysis.py:{field_map, difference_map,
  mirrored_map, map_drawing, scene_field}` and `AnalysisModel.run_path`; `gui/web/plane.py:image_png`;
  `gui/web/study.py:{value_label, picked_run}`; `gui/web/builds.py:ToolModel`; `gui/web/meso.py:{PORE_TOOLS, MOVED_LISTED}`;
  `gui/geometry.py:ProfileEditor.{can_undo, can_redo}`; `gui/workbench/console_worker.py:PROMPTS`;
  `mesh/quality.py:QualityReport.{worst_sicn_element, worst_gamma_element}`; `post/fields.py:joint_size_range`; and
  `post/forces.py:surface_force`. `pair_maps` is named only by `mirrored_map`'s docstring.
- About 40 names are referred to by tests alone. They check physics, numerics or a guard, or stand in for a caller, and stay.
- `suites/study.py:_Form._overview`, `suites/molecular.py:_Form.{_edit, _protonation}` and their like look unused and are
  not: each form calls `getattr(self, f"_{self.tool.id}")`.
- `.claude/scripts/gui/kit.sh` needs the five trial plugins, `server/server.py` and `env.sh` of WP8.01, which the repository
  no longer holds, and `colab.sh`'s first mode a build by `npm run static`, a script that `web/package.json` lacks. `kit.cjs`,
  `frames.cjs`, `fixture.sh`, `trial.case.yaml` and the `trial-fixture` workflow stay, because `render_workbench.py` and
  `gallery.py` use them.
- pylint's duplicate check at ten lines finds six blocks, all in `gui/`: between the sides and forms of Continuum and
  Molecular (three), Molecular and Study, and Continuum and Meso, and between `assess.py` and `render.py`.

**D5 (old formats)**

- `io/case.py`: `EARLIER_SCHEMAS`, `current` and `upgraded` convert `nanopnp/case/v0.6` and `v0.8`, and `RETIRED_SCHEMAS`
  words the refusal of `v0.5`. `validate_mapping` already refuses any other identifier, naming both.
- `io/models.py`: `EARLIER_MODEL_SCHEMAS` and `upgraded_model` do the same for `nanopnp/physics-model/v0.6` and `v0.8`.
- `io/project.py`: `UPGRADED_SCHEMAS` reads `nanopnp/project/v0.6`, and `RETIRED_KEYS` drops `layout`, as
  `gui/workbench/history.py:_keys` does. v0.9.0 writes `nanopnp/project/v0.9`, so every project it made is refused under
  `v0.10`, and none that opens can hold what an earlier release left behind. Builds after v0.9.0 also write
  `nanopnp/project/v0.9`, over cases and physics models under `v0.10`, which 0.9.0 refuses. Every file written under `v0.9` holds
  `library.comparisons`, an empty list as a rule, and none holds `layout`.
- The importers of what goes: `upgraded` in `api/project/{studies,transfer}.py`, `upgraded_model` in
  `api/project/{library,models}.py`, `EARLIER_SCHEMAS` in `api/project/runs.py`, `current` in `io/models.py` and
  `RETIRED_KEYS` in `gui/workbench/history.py`.
- `data/library/nanopnp-project.yaml`, the shipped models' project file and the only one tracked, declares
  `nanopnp/project/v0.9`. `api/project/first.py` and `library.py:_opened` read it through `open_folder`, so a refusal of it would
  stop every first study and every model taken from the presets.
- The user's own library is a project folder under the configuration folder (`core/paths.py:library_root`), which `write_project`
  writes. `_opened` refuses it before a save writes anything, and the Library suite then shows the project's models and the
  presets, with the refusal (`test_gui_library_side.py:test_ver120_e_a_refused_library_leaves_the_project_and_the_shipped_models`).
- `pipeline/run.py:read_run` validates the case that a run's manifest embeds, so a run solved under `v0.6` or `v0.8` is refused
  once those do not read. Its `case.yaml` cannot be edited, because `check_run` compares it with the manifest's.
- `cli/workbench.py:_project_to_open` gives the last project where none is named, by a setting that is on, and
  `gui/web/server.py:_boot` opens it unguarded. After an upgrade that project is refused, and the workbench would not start.
- `api/project/results.py`: `_move_comparisons` and `_move_waiting` read `comparisons/*.yaml` into the results file on every
  read. `io/project.py:ComparisonFile`, the `comparison` item kind and `problems.py:_comparison_problems` serve them alone. The
  kind is also read in `api/project/folder.py` (`free_name`, `create_folder`), `api/project/transfer.py:_export_plan`,
  `gui/workbench/history.py:_words` and `gui/workbench/follow.py` (`TOPICS_OF`, `_read_own` and `reading`).
- Other uses of the word stay: the data node `comparison` of a results file (`io/results.py:ComparisonNode`), which
  `suites/analysis.py` makes and draws, and `cli/reading.py:comparison`, which compares two runs. `results.py:_reserve_shown` stays
  too: it renames an entry of a results file of the present schema, which any caller of `Project.results.write` can still make.
- `api/project/runs.py`: `adopt`, `strays`, `AdoptedRuns` and their helpers, about 270 lines, move what a parallel sweep of an
  earlier release left in `store/runs/`. `nanopnp project adopt-runs` (`cli/workbench.py`), `Project.open`'s warning,
  `Project.problems` and `storage.py:kept` use them. `_hash_as_read_now` compares a run recorded under an earlier identifier.
- `core/paths.py:_recorded` falls back to the file `last-project`.
- `gui/web/states.py:legacy_comparison` writes an old comparison for the fixture state `solved`, whose recorded answers under
  `web/tests/answers/` name its entry `tube-bias`. The state must write the same entry and plot group through
  `Project.results`, so that no answer moves.
- 14 tracked cases declare `nanopnp/case/v0.6`: five in `docs/validation/cases/` and nine in `docs/user-testing/sessions/`.
  Rewriting the identifier leaves each case's hash as it is: all 14 were loaded both ways and compared. The archived reference
  data are keyed by that hash, so they still open.
- Kept: `api/reproduce.py:moved_counter`, which explains a drift after a counter moves; the refusal of a run record of another
  version; `Store.stale` and `nanopnp store prune`; and `io/keying.py:KEYED_WHEN_SET`, whose removal would move stored keys.

**D6 (development tools)**

- `nanopnp validate` reaches `attribution`, `comsol`, `compare`, `probe` and `runs`; `nanopnp gui --state` reaches
  `charged_tube`. These stay, with the three `explainer*` modules.
- To move: `apbs`, `case_leaves`, `charge`, `costs`, `errors`, `examples`, `findings`, `geometry`, `ledger`, `logs`, `mms`,
  `modularity`, `okf`, `paper`, `speedup`, `stability` and `terms`, with `cli/reference.py`, which `docs/scripts/generate.py` alone
  imports. No module that stays imports one that moves, but for `gui/web/meso.py`, which takes `apbs.py:dx_text`. That function
  goes to `density/grid.py`, beside the other grid writers.
- The editable install puts `src/` on the path, so `src/nanopnp_dev/` imports in a checkout with no further packaging, and mypy's
  `files = ["src"]` covers it. The wheel's `packages = ["src/nanopnp"]` leaves it out; the source archive's `only-include` names
  `src`, so it needs an `exclude`. Ruff's docstring rules hold in `src/nanopnp/**` alone and must follow the files.
- Paths taken from the file's own place change by one level: `modularity.py:PACKAGE`, `REPOSITORY` in `findings.py` and `okf.py`,
  and the `parents[3]` of `costs.py`, `paper.py` and `speedup.py`. `.github/scripts/mirror_items.py` loads `findings.py` by its
  path, and `mirror-items.yml` watches it.
- What reads `src/nanopnp` as a folder and would lose the moved files: `modularity.py:parse_package`, by which VER-61, VER-65,
  VER-72, VER-88 and the run record's guard (`record_uses`) work, and `nan_permissive_gates` (VER-70), which lists the files
  itself. `BUILTIN_RAISES` names ten raises of the moved files and `RECORD_USE_EXEMPT` one. The layering record loses the static
  row `validation` to `materials` and the six string rows from `cli` to `api`, `core`, `io`, `physics`, `pipeline` and `structure`.
  The backend's list keeps `validation`, through `probe.py`.
- 50 test files import the modules, and VER-61, VER-64, VER-65, VER-88, VER-89, §3's NOTE on QR-07, §7.6 and Appendix A name them.
- `solver_digest` reads every folder of the package but `gui`, `cli`, `plot` and `validation`, and the explainers' own files.
  Parts 2 to 5 therefore show the notice that the explainers' data are not confirmed since their version. It fails nothing, and
  a phase's close confirms them.

**D7 (layers)**

- `gui/web/` imports `gui/workbench/` at run time in `layers.py` and `route.py` (`forms`, and `served.to_field` and `to_study`)
  and in `server.py` and `selftest.py`, and for types alone in 14 modules (`interface.Look`, and `jobs.Job` in `queue.py`).
- `forms.py` imports only `core` and `gui/web/`, `Look` uses only `core` and `gui/web/numbers.py`, and `jobs.py` only `core` and
  `gui/web/queue.py`, so all three can move down with no cycle.
- `docs/guide/plugins-api.md`, `examples/plugin` and `tools/comment-mode` import `gui.workbench.forms` and
  `gui.workbench.interface`, and 389 entries of the recorded answers name `gui.workbench.forms`, so both keep their address.
- Strings that name a moved module: `cli/workbench.py`, `selftest.py:SERVER_MODULE`, `server.py`'s `dev_app`, five entries of
  `errors.py`, `tests/gui/gui_server.py`, `tools/qa-agent/qa.py`, `.claude/scripts/gui/render_workbench.py`, `CONTRIBUTING.md` and
  seven rows of §7.2. `server.py`'s two paths from its own place stay right, `gui/workbench/` being as deep as `gui/web/`.

**D11 (the TypeScript files, read at `1e37677`)**

- `web/` installs TypeScript 7.0.2, whose package holds no `ts.createSourceFile`. Its interface to programs is
  `typescript/unstable/sync`, which starts the compiler and gives syntax trees and resolved names. "Unstable" is its own word:
  an update of TypeScript may ask for a change of the script.
- Six of the seven files are split by moving whole declarations. `mount` stays whole in `table/view.ts` (813 lines),
  `molecule/view.ts` (907) and `plot/view.ts` (535), and so does the class `Furniture` (755).
- `map/view.ts` cannot be: its `mount` sets 36 variables of its own, which its 61 functions share. The compiler's names
  give the parts of *The TypeScript parts* one direction, but for `reread`, which reads the source that `mount` makes last.
- With `target` ES2022, a class field with a value is set before the constructor's parameters are. A field that needs a
  parameter is declared with its type and given its value in the constructor, which the script reads as one declaration.
- A variable of `mount` moved to a file's top level would be shared by every open map. The script names such a move.
- `commands.ts` sets `aimed`, `opening` and `layingOut` again after their declaration, or fills them. No other module can set
  an imported variable, so each stays in the part with every function that sets it.
- No test reads one of the seven files as text. `web/tests/frame/robust.test.ts` imports `FieldRow` from `Form`.

**D12 (the open items, read at `1e37677`)**

- Only reading warns: mrcfile sets an array's `dtype` as it parses a header, and not as it writes. Maps are read at
  `density/map.py:_read_interchange` and `density/grid.py:_read_griddata`, both through gridData, which also reads OpenDX.
- gridData's origin is the header's ORIGIN words plus NSTART times the voxel size. NSTART stands in the file's order (column,
  row, section), and `mapc`, `mapr` and `maps` say which axis each is. gridData returns `[x, y, z]` whatever the file's order,
  and `gemmi.read_ccp4_map` the file's order until it is reordered. gridData refuses a map that is no volume and a cell that is
  not orthorhombic, which the new reader must still do.
- **gemmi 0.7.5 misreads some big-endian files.** Tried on 48 headers for each data mode (six axis orders, with and without
  NSTART and ORIGIN, both byte orders), it gave gridData's values, origin and spacing for every little-endian file of modes 0,
  1, 2, 6 and 12, and for big-endian files of mode 2. For big-endian files of modes 0, 1, 6 and 12 its values are wrong, with no
  error. It refuses mode 4, complex numbers, whose imaginary part the present reader drops. Found while building: it also misreads,
  without an error, any file whose extended header is no multiple of four bytes long.
- `tests/` read maps through gridData as a second opinion, in `test_density.py`, `test_library_behaviour.py` and
  `test_examples_06_pdb_to_mesh.py`.
- `api/project/library.py:_listed` passes over any refusal of a model's source, so `cli/models.py:_model_updates` cannot say it.
  `_model_list` names a refused library under `refused`.
- `gui/web/numbers.py:shown` words every number. `gui/web/look.py:Look.text` (52 calls) hands it computed and recorded values, and
  `Look.words` (4 calls) any value, a case's among them. `_figures` and `_power` both drop the zeros.
- A glossary term's id is its name's slug, and `suites/physics/form.py` and `suites/analysis/forms.py` name the id `switch`.
- `kit.cjs` is 1,620 lines long. `render_workbench.py --kit` runs its phase `frame` alone.

### Implementation details

**The checks' settings (items 1 and 3).** The filters were run as written, and so was `web/knip.json`:

```toml
filterwarnings = [
    "error",
    # tests/conftest.py's own notice that a named file's slow tests were left out, which stays a warning.
    'default:\d+ slow test\(s\) of the named files deselected:pytest.PytestWarning',
    # MDAnalysis: a placeholder CRYST1 record of a file with no unit cell.
    'ignore:1 A\^3 CRYST1 record:UserWarning:MDAnalysis\.coordinates\.PDB',
    # mrcfile 1.5.4 sets an array's dtype, which NumPy 2.5 deprecates (REV-0.1151-1).
    'ignore:Setting the dtype on a NumPy array:DeprecationWarning:numpy\._core\.records',
    # MDAnalysis: a reader deleted after its file was refused.
    'ignore:Exception ignored while calling deallocator <function ReaderBase:pytest.PytestUnraisableExceptionWarning',
    # pytest-playwright's own base_url fixture.
    'ignore:Session-scoped fixtures defined as instance methods:pytest.PytestRemovedIn10Warning',
]
```

```json
{
  "entry": ["plugins/*/index.ts", "tests/**/*.test.ts"],
  "project": ["src/**/*.{ts,tsx}", "plugins/**/*.{ts,tsx}", "tests/**/*.{ts,tsx}"],
  "ignoreDependencies": ["@biomejs/biome"]
}
```

`knip` 6.59.0 is a development dependency of `web/package.json`, and `just web` runs `npx knip --treat-config-hints-as-errors`
after Biome. A test or CI leg that shows a warning not listed here gets a fix where the cause is this repository's, and otherwise
a further entry with its reason and library. An export that only its own file uses loses its `export`; one that nothing uses goes.

**The refusals (items 8 and 9).** Each names the file, the identifier that it declares and the present one, then what to
edit, and says that the file is unchanged:

| File | What to edit |
|---|---|
| A case | Declare the present identifier. Where `physics.terms` names Nernst–Planck and not Migration, add Migration after it. A `v0.5` case keeps the words of its refusal today |
| A physics model | The same, and the same in `origin.values.physics.terms` where the file holds that list |
| A project, the user's library among them | Copy the folder first. Declare `nanopnp/project/v0.10`, and delete each of `library.comparisons` and `layout` that the file holds. The message also says that a case or model in it under an earlier identifier is refused with its own edits, and that a run solved under one opens only in the version that solved it |
| A project whose `library.comparisons` names any | The same, after one more sentence: to keep those comparisons, first open the project's results once in version 0.9.0, which reads both identifiers and moves them. The files in `comparisons/` stay where they are, unread |

**The tools under the checks (item 12).** `parse_package` takes `tools`, false by default, by which it also parses
`src/nanopnp_dev/`: each module is named `nanopnp_dev.<module>`, its path is `nanopnp_dev/<file>`, imports of either package are
followed, and a finding is printed at `src/nanopnp_dev/<file>`. `import_edges`, `record_uses` and the functions of `errors.py`
pass it on. The tests of VER-72, VER-88, the run record's guard and VER-61's search for cycles set it. `nan_permissive_gates` is
run on each folder, with the gates' names from both. `BUILTIN_RAISES` and `RECORD_USE_EXEMPT` take the new paths. The relation
between subpackages, the layer order, the backend's list and the architecture page are read without it.

**The comparison (item 6).** `same_tree.py <ref> --moved <old file> <new folder>` parses the old file at `<ref>` and every
`.py` file of the folder. It pairs each function, class, method, module constant and `type` alias by name, an assignment
of several names by all of them, and every other top-level statement but an import, a `TYPE_CHECKING` block, a docstring
and `__all__` by its text, so that a lost registration is found. It compares their trees as the script does today, after
it has read `self.<part>.<name>` and `<Part>.<name>` as `self.<name>`, and a part's `__package__` as the old module's
`__name__`. It prints each statement that is missing, new, held twice or different, with the difference as a unified diff
of `ast.unparse`, then a count, and exits 1 on any. Where a class is cut up, its methods are looked for in the parts'
classes.

**How each split is made (items 15 to 18, 21 to 24, 29, 32 to 35 and 38 to 41).**

1. `<module>.py` becomes the folder `<module>/`, moved with `git mv` to its largest part so that the history follows. A part's
   name is that of no definition the package exports.
2. `__init__.py` holds the module's docstring and exports with `__all__`, by explicit imports from the parts, every name that
   a file outside the package takes from it. A private name is exported as `_name as _name` and keeps its name. A constant or
   a `type` alias goes to the lowest part that uses it, and any other statement to the part that the table names.
3. A part imports its siblings as `nanopnp.<package>.<part>` and never the package itself.
4. A test's `monkeypatch` names the part that reads the name. No test replaces a name on a split package.
5. A class that is cut up keeps `__init__`, its attributes, `reads()` and `writes()`, whose handlers name the parts' methods.
   A part's class takes the opened project, the class that holds the state (imported for types alone) and the lower parts it
   calls, and holds no dictionary, set or list of its own. A method that another module, or another suite's test, calls stays
   on the class as one line that hands the call on. The suite's own test file calls the part.
6. `same_tree.py --moved` runs before the commit, and the commit's body gives its differences. It sees no call that reaches the
   wrong part, which mypy finds where that part has no such method.
7. A part that logs uses `logging.getLogger(__package__)`, which is the module's old name, so that no log line changes and the
   tests that name a logger stand.

**The parts,** lowest first; each imports only those before it. `a..b` is the definitions from `a` to `b` in the file's present
order, less any that another part names.

| Module | Parts |
|---|---|
| `io/case.py` | **build** `UnsupportedCaseSection, _Strict..Charge`; **solve** `Species..Models`; **document** `CaseValidationError..refuse_earlier, CaseDocument.._frozen` |
| `io/models.py` | **exposed** `owner_of.._holder, _child`; **layers** `leaves.._put`; **records** `refuse_earlier_model, ModelRecord, VariableRecord, _expanded.._variant_of, study_layer` |
| `pipeline/run.py` | **result** `MissingUpstreamError..RunResult, offered, _solve_inputs`; **reopen** `RecordedRun..open_run`; **walk** `write_fields.._given, selected_stages.._manifest, _short_of_stage_7.._charge_reason, stored_upstream.._run_key`; **record** `run_document, export_run` |
| `pipeline/checks.py` | **options** `registry_options..check_species`; **switches** `_switch_values.._check_switch_partners`; **rest** `_check_driver..check_operating_point`; **blocks** `require_runnable.._check_generation` |
| `sweep/plan.py` | **checks** `SweepPlanError, Point, _digest_at.._check_ladders`; **plan** `SweepPlan, Outline..plan_from_document` |
| `api/project/runs.py` | **records** `Staleness..SweepPoint`; **read** `rename_members.._stood_at, _Now`; **runs** `ProjectRuns` |
| `api/project/results.py` | **records** `ResultsProblem, DatasetResiduals`; **helpers** `_extended.._closure`; **results** `ProjectResults` |
| `charge/protonation.py` | **base** `ProtonationError..frame_pdb`; **registration** `_describe_atom.._unapplied`; **driver** `_quiet_libraries.._pka_row`; **assembly** `_table_radius..export_pqr`; **stage** `_resolved.._registration_record` |
| `charge/stage.py` | **resolved** `smoothed_dielectric_deviations..produced_gates`; **written** `_field_document.._derived_entries`; **stage** `_missing_stage..fixed_charge_density, FieldStage` |
| `charge/fields.py` | **document** `FieldDocumentError..FieldDocument, FormBuilder, Form, CHARGE_FORMS, _sign`; **forms** `load_document..create_form, _uniform..case_field`, with the three `CHARGE_FORMS.register` calls after `_slab`; **balance** `_relative..check_conservation` |
| `geometry/region.py` | **record** `_Strict..to_model_frame`; **faces** `lumen_interval..build_region`; **graph** `measure..check_junction`; **stage** `derive_region..RegionStage` |
| `geometry/contour.py` | **outline** `ContourGateError..innermost_crossings`; **measured** `ConditionedContour..lumen_change`; **stage** `_specs..ContourStage` |
| `plot/data.py` | **domain** `axis_label..mesh_of, lumen_window_nm`; **residues** `ProtonationCharges..DensityAtoms`; **scales** `ColourScale..grid_contours`; **charge** `ChargeVolumes..charge_grids`; **curves** `CorrectionCurves..qoi_rows`; **fields** `field_menu..pore_window`; **difference** `DifferenceGrid..in_window`; **sweeps** `SweepCurves..sweep_rows` |
| `validation/explainers.py` | **study** `_Strict..pinned, _nearest`; **compiling** `State.._worded, _has..dumped` |
| `validation/explainer_export.py` | **solve** `Prepared.._without_solution`; **index** `exported..computed_now` |
| `gui/workbench/scenes.py` | **models** `_Head..EquationsScene, TableScene`; **scales** `Grid.._edges`; **maps** `field..difference_at`; **revolution** `RevolvedPart..revolved`; **plane** `_stops_table..marks`; **tables** `_finite.._row_values` |
| `gui/web/plane.py` | **drawing** `Plane.._values`; **mesh** `_kept.._mesh_layer`; **region** `_supplied..handle_value`; **charts** `_nice..physics_chart`; **layers** `material_names.._isolevel_layer`; **view** `plane, region_preview`; **physics** `Stored..physics_plane` |
| `gui/web/study.py` | **model** `record_of..first_sample`; **sweeps** `AxisRow..axis_paths`; **rows** `physics_rows..pair_charge_map`; **runs** `study_entries..scalar_quantities`; **plans** `Planned..point_rows` |
| `gui/web/meso.py` | **model** `kept..figures`; **atoms** `MesoLook..scene_stamp, group`; **overlay** `Overlay..cancel_render`; **map** `Scene..isolevel_lines`; **sites** `near.._charge_rows` |
| `gui/web/molview.py` | **structure** `_chain_id..first_frame_pdb`; **tables** `_table..extent_a`; **drawing** `SideView..overlaid` |
| `gui/web/analysis.py` | **model** `RunChoice.._stamped`; **maps** what part 1 leaves of `quantities_of..field_title`; **charts** `probe_quantities..iv_chart` |
| `gui/web/physics.py` | **chosen** the rest; **model** `PhysicsModel` |

Five names of part 5 are used by no part of their own module, so they go where their subject is: `SICN_FLOOR` to **domain** of
`plot/data/`, `FIELD_FORMAT` and `Quantity` to **document** of `charge/fields/`, `STUDY_SCHEMA` to **study** of
`validation/explainers/`, and `MEMBRANE_OVERSHOOT`, which `KEY_CONSTANTS` alone reads, to **stage** of `geometry/region/` with it.

**The patches of part 5,** each at the part that reads the name:

| Test | Name | Part |
|---|---|---|
| `test_protonation.py` | `run_pdb2pqr`, `_versions` | `charge.protonation.stage` |
| `test_protonation.py` | `_pinned` | `charge.protonation.driver` |
| `test_gui_selftest.py` | `pdb2pqr_arguments` | `charge.protonation.driver` |
| `test_validation_identity.py` | `Q_NET_TOLERANCE_E`, `REGISTRATION_TOLERANCE_A`, `MINIMUM_CALPHA` | `charge.protonation.base`, whose `_gate_parameters` puts them in a key. At any other address the test passes without testing |
| `test_field_frame.py` | `read_region` | `charge.stage.resolved` |
| `tests/tier2/mesh/test_axis_weight_order.py` | `AXISYMMETRIC`, on each module of the list `STAGE_MODULES` | `charge.stage.resolved` and `charge.stage.stage`, both in the list in place of `charge.stage`. The file is `slow`, so the lane checks that each listed module binds the name, and does not run it |
| `test_stage_conformance.py` | the source it replaces | `charge/stage/stage.py` |
| `test_exclusion_shell.py` | `EXCLUSION_QUAD_SEGS` | `geometry.region.faces` |
| `test_extensions.py` | `CYLINDER_REVISION` | `geometry.region.stage` |
| `test_contour.py` | `KEY_CONSTANTS` | `geometry.contour.stage` |
| `test_meso.py` | `volume_density` | `plot.data.residues` |

A package also exports the names that a string or a module's attribute reaches, which a search for imports misses: `costs.py`
names `ProtonationTable` at `charge.protonation` and `read_region` and `write_region` at `geometry.region`, and the figures and
tests read `data.<name>`, `contour.<name>`, `region.<name>` and `protonation.<name>`, `plot.data.DISPLAY` among them.

A test may also read a split module's source, as a file and not by a name. Each lane, and each join, searches `tests/` for such
reads (`__file__`, `getsource`, `glob`, `read_text`), and has the test read every part of the package. Read at the old address,
the test finds an `__init__.py` with nothing to check, and either fails or passes by reading nothing.

The classes, by method. The forms (`_Form`, `_MesoForm`) are a part **form** each, and a suite's other functions its part **words**.

| Class | Parts, over **words** |
|---|---|
| `AnalysisSide` | **read** `project, results, fields, runs, label_of, labels_of, entry_label, group_label, _entry_words, _swept, _study_of_entry, _listed_study, _stale, point_of, _group, _shown_runs, measured`; **segments** the functions `_layered..arrow_segments`; **sets** the functions `_set_said.._set_plotted`; **tree** `tools, tree, _data_nodes, _run_node, _entry_node, _stale_line, _drawn_runs, _dated, choosers`; **maps** `map, pair, difference, revolved, point, _at_probes, _colours`; **charts** `line, global_, _residual_notes, section, _section_currents`; **marks** `marks, value, _drawn_at, _values_at, quantities, probes, cuts`; **saving** `export, _saved_point, python, notebook, notebook_address`; **forms** `pane, _data_form, _run_sections, _deviations_note, _group_form, _materials, _scrubber, _quantities, _vectors` and the functions `_definition_form.._quantities_form`; **writes** the rest, with `_results_held` |
| `StudySide` | **read** `model, held, stale, rows, picked, _rows, planned, at_once, estimated, _threads, _sweep_held, script, comparable, other, keeps_linked`, which `_Form` calls; **sweep_form** `_Form`'s sections of a sweep, as a class `_SweepForm`; **form** the rest of `_Form`; **shown** `tools, pane, states, _states, case, map, _drawn_map, _unrun, _starts, _preflight, _before, _tool_states, points, _to_points, runs, convergence, rungs, manifest, differences`; **acts** `follow, _signature, _follow, _run_study, _start, _act_on_sweep, _cancel_sweep, _queue_points, _queued, run_unrun`; **sweeps** `_formed, _write_rows, _write_axes, _write_row, _remove_axis, _mode, _add_axis, _axis, _axis_form, _recipe, _origin, _range, _sample, _import, _copy_points, _write_script, _write_sweep, _act_on_rows`; **writes** the rest |
| `MolecularSide` | **read** `model, _key, look, _set_look, edit, dismissed_of, _set_edit, background, positive, picked, _picked, _as_edit`; **scenes** `tools, pane, states, _states, scene, placed, colours, drawn, bar, drop, file, groups, titration, _titration_plot, rmsd, exposed`; **writes** the rest |
| `MesoSide` | **read** `model, _key, held, look, _selected, _reasons`; **shown** `tools, pane, states, _states, scene, bar, file, map, value, marks, residues, vertices`; **outline** `_edited, _step, _reshape, _outline, _assess, _watch_assess, _poll_assess, _traced, _opened_model, vertex, pick_vertex, edit_vertex, choose, select, shift, tool, paste, insert, remove`; **writes** the rest; `_hold_outline` stays on the class, which holds the part **outline** as `_editing` |
| `PhysicsSide`, `ContinuumSide`, `LibrarySide` | Each whole in a part **side** (515, 524 and 717 lines) |
| `FrameSide` | **views** the Pydantic models and functions before the class; **shown** `_once, _problems, _refused, _listed, project, tree, marks, route, problems, changes, queue, log, listed_settings, chosen_theme, store, saved_workspace, glossary, folders, history`; **items** `new_study, first_study, clone_study, delete_study, fork_for_study, _study_new, _study_made, open_item, new_model, clone_model, rename_model, delete_model, _move_plugin_held, _model_changed`; **projects** `open_project, new_project, _created, import_case, open_library, switched, export, clean_store, clear_deleted`; **settings** the rest; **side** the class itself, with `register` |
| `ProjectModels`, a public class that keeps every public method with its docstring | **records** the classes before it; **helpers** the functions after it; **read** `_naming, _namings, _users, _held, _reaching, molecular_for, _layers_over, _build_case, _shown_continuum`; **writing** `set_value, set_values, _edited, _put_default, _cover, _checked_write, _check_forks, _check_file, _staged, _linked_to, name_structure, set_exposed, fork, fork_for_study, save_variant, derive, _copy, send_back, _remove`; **users** `used_by, studies_of, studies_by_model, _layers_with, impact, impacts, unused, tidy, delete, built_on, rename`; **cases** the rest; **models** the class itself |

**How each TypeScript split is made (items 47 to 50).**

1. A declaration moves with its comments, and its text does not change, but for `export` before it. A file's opening comment
   is shared out: each part opens with the lines that are about it.
2. A part imports from the parts before it in *The TypeScript parts* and never from the file it came from. An importer
   elsewhere, a test among them, names the part that holds the name.
3. In the map, `MapState` holds the variables of `mount` and the functions that the table gives it, each an arrow function in a
   field, because a method would lose `this` where it is handed on. A variable that `mount` declares with `const` is `readonly`.
   Every other part is a function `f(on: MapState, …)` with the body it had, `on.` before each name of the state. No part copies
   a variable of the state into one of its own, which would go stale, and none declares a variable outside its functions.
4. `node .claude/scripts/same_tree.mjs <base> <old file>=<each file that now holds a part>` runs before the commit, with
   `--cut mount` for the map. Give one `<old>=<new>,…` for each file that the comparison reaches: once items 47 and 48 are both
   built, the map's two together. The commit's body names each finding with its reason. For a file that is not cut open, it
   finds nothing.
5. Format with `npx biome check --write` and never with `--unsafe`, whose fix for focused tests renames a function `fit` to
   `it`. Then `uv run just web` passes, which runs Biome, Knip and the type check, and `git status web/tests/answers` is empty.

**The TypeScript parts,** lowest first, as *The parts*; the old file comes last and holds the rest. The sizes are of the
declarations alone.

| File | Parts |
|---|---|
| `web/plugins/views/map/furniture.ts` | **layout** `Chosen..leaderTo` (380); **paint** `LINE_EM..paintTexts` (205); **furniture** the class (755) |
| `web/plugins/views/map/view.ts` | **words** `MOST_REFITS..MapSource` (265); **state** `MapState`, with the variables of `mount`, `remeasure..gestured`, `command, setTool, movesMarks, selectedCount, markTools, places, write, cameraMoved, panBy, panShare, zoomAbout` (310); **finding** `isPicked..announce` but `listenMarks` and `readMarks`, `nearestProbe, hitAt, edgeAt, hasLayer` (180); **acts** `pickTo, pressTool, pasteClipboard, link, savePicture, measure, clearMarks, readValue, bringIn, act` (385); **tools** `holdTools, refreshStrip` (120); **reading** `listenMarks, readMarks` (70); **pointer** `onDouble, stopGestures, reshape, reshaped` (290); **properties** `setShown, reread, properties, over, dropRanges` (185); **view** `mount` (200) |
| `web/plugins/views/table/view.ts` | **look** `RING_PX, WIDTHS, RULES, tables` (170); **sheet** the other declarations (325); **view** `mount` |
| `web/plugins/views/molecule/view.ts` | **molstar** `Vec3..POSTPROCESSING` (115); **camera** `TURN_RAD..MOVE_MS, FRONT_A, FRONT_GRID, cameraKey, vec..cameraOf` (55); **canvas** `RULES, canvasesSeen, blobOf, once..heard` (85); **view** `mount`, which leaves about 90 lines for its imports and comments |
| `web/plugins/views/plot/view.ts` | **axes** `MARGIN..suffix` (195); **figure** `Drawn..shown` (340); **view** `CHART_KEYS, PICK_KEYS, plots, mount` |
| `web/src/frame/Form.tsx` | **FormAction** `refusalOf, IconButton, CopyButton, COPIED_MS, runAction, Actions` (155); **FormControl** `FileControl, shownNumber..TypedControl` (630); **Form** the rest (405) |
| `web/src/frame/commands.ts` | **selecting** `useSuites..shownAgain, hasProject, frame` (310); **layouts** `layingOut..layOutDefault` (105); **commands** the rest (615) |

Where a part would pass the limit or need a name of a later one, the lane moves the declaration to a part that fits, and its
commit names it.

**The lanes.** Estimates in minutes; *serial* is the part's items one after another, with its closing item.

| Part | Lane | Items | Files it writes, beside its packages | Tests it runs | Minutes |
|---|---|---|---|---|---|
| 4 | A | 15, 16 | `src/nanopnp_dev/{modularity,errors}.py`, `test_model_interface.py`, `test_case_leaves.py` | those of items 15 and 16 | 120 |
| 4 | B | 17, 18 | `test_variables.py`, `test_project{,_copies,_stale}.py`, `test_gui_study_side.py` | those of items 17 and 18 | 115 |
| 5 | A | 21, 22 | `src/nanopnp_dev/{modularity,errors}.py`, `validation/explainer_index.py`, `test_protonation.py`, `test_field_frame.py`, `test_stage_conformance.py`, `test_gui_selftest.py`, `test_validation_identity.py`, `test_explainers.py`, `tests/tier2/mesh/test_axis_weight_order.py` | those of items 21 and 22 | 120 |
| 5 | B | 23, 24 | `test_exclusion_shell.py`, `test_extensions.py`, `test_contour.py`, `test_meso.py` | those of items 23 and 24 | 95 |
| 7 | A | 32, 33 | `test_gui_analysis_side.py` | those of items 32 and 33 | 140 |
| 7 | B | 34, 35 | `src/nanopnp_dev/errors.py`, `test_gui_study_side.py`, `test_gui_follow.py` | those of items 34 and 35 | 160 |
| 8 | A | 38, 39 | `test_gui_{molecular,meso,continuum}_side.py`, `test_meso_charge.py` | those of items 38 and 39 | 255 |
| 8 | B | 40, 41 | `test_gui_{physics,library,frame}_side.py` | those of items 40 and 41 | 215 |
| 9 | A | 47, 48 | every file of `web/plugins/views/map/` | those of items 47 and 48 | 105 |
| 9 | B | 49, 50 | the files of `web/plugins/views/{table,molecule,plot}/`; those of `web/src/frame/` and `web/src/main.tsx` that import `Form` or `commands`; `web/tests/frame/robust.test.ts` | those of items 49 and 50 | 145 |

| Part | Serial | With lanes (start 5, join 10) | Saved |
|---|---|---|---|
| 4 | 245 | 145 | 100 (41%) |
| 5 | 240 | 160 | 80 (33%) |
| 7 | 310 | 185 | 125 (40%) |
| 8 | 530 | 330 | 200 (38%) |
| 9 | 305 | 215 | 90 (30%) |

A lane reads modules that the other splits, and each keeps the address and names it is read by (D8), so neither lane needs the
other's commits. Each lane's Tier 1 and 2 tests, run together at `66ac68d`, took 28 to 66 s, and `test_gui_answers.py` 33 s more; in parts 7
and 8 a lane runs `uv run just web` once first, without which that file skips. The size test's list,
`docs/project/modularity-layering.yaml`, the specification and the knowledge notes belong to the join. Parts 1, 2, 3 and 6 are estimated at 205, 175, 130 and 195 minutes.

Part 9 is estimated at part 7's rate, 24 to 31 minutes for each 1,000 lines, with 45 minutes for item 46. Measured, the lanes
of parts 7 and 8 took 14 to 19 minutes each against the 140 to 255 estimated, so the estimates serve to compare a serial build
with lanes and are no forecast: measured so, part 9's lanes save nearer 10 minutes than 90, less than RUL-p722-2 asks for. The
main session set the lanes. The forecast in *In brief* comes from the log of measures (`usage.py --summary`) after each part's
land: 4.0 agent hours after part 1 with the plan, then 4.6, 5.2, 6.2, 7.4, 8.1, 9.2 and 10.1 after part 8. So a part took 0.6
to 1.2, before what its review adds later. Parts 9 and 10 together are taken as 2 to 3.

### Work items

From item 5 on, an item that moves, removes or shortens a file on the size test's list changes the list in the same commit, and
`tests/tier1/architecture/test_file_sizes.py` passes. In a part with lanes, the joining item does it for both. An edit that would
lengthen a listed file is made to fit.

Part 1, the checks and what they find:

- [x] 1. `pyproject.toml`'s `filterwarnings` as *Implementation details* gives it; `structure/fetch.py` closes the `HTTPError` of a refused download, and `tests/tier1/api/test_store.py` its file; REV-0.1151-1, that mrcfile's next release or a bound on NumPy must settle the deprecated setting; §7.6 (D4). Done when `tests/tier1/structure/test_structure_fetch.py`, `tests/tier1/api/test_store.py`, `tests/tier1/density/test_density.py`, `tests/tier1/gui/test_gui_{molecular,frame}_side.py` and the land's push gate pass. **Executor:** main

  > **Outcome — a fifth entry.** `tests/conftest.py` warns that a named file's `slow` tests were left out, and that notice stopped
  > the run. An entry keeps it a warning. The review widened the entry for MDAnalysis's deleted reader, which Python 3.12 and
  > 3.13 word differently from 3.14.
- [x] 2. The 14 ruff families in `[tool.ruff.lint]` and the four mypy codes in `[tool.mypy]`, with every report fixed and no result changed; `_when` names the local zone, and REV-0.1151-2 records that Study and Analysis write a run's time in different zones; §7.6 (D2, D4). Done when the land's push gate passes. **Executor:** main

  > **Outcome — three reports whose offered fix would have changed what the code does.** `any` over a list that moves a run's
  > input files (`pipeline/run.py`, `api/project/transfer.py`) must move every file, so the list stays, under a comment. The
  > workbench hands a write's values on unchecked, so Study's and Continuum's checks of a number stay and their arguments are typed
  > `object`. Nine lines carry a `noqa`, each with its reason. `PERF401` asks for a gate that is collected in a loop to be
  > written as a comprehension, so VER-70's walk now reads a comprehension's filter too.
- [x] 3. `web/knip.json`, `knip` in `web/package.json` and its lock, `justfile:web`, `@lumino/disposable` declared at 2.1.6, and the unused exports and types removed; §7.6 (D4). Done when `uv run just web`, `uv run just web-test` and the land's push gate pass. **Executor:** main

  > **Outcome — nothing to delete.** Each of the 27 exports and five types is used in its own file, so each lost its `export`
  > alone. The lock gains Knip and what it needs, all MIT, ISC or BSD-3, and moves no other package.
- [x] 4. The dead names that *Grounding* lists removed; `kit.sh` and `colab.sh`'s first mode removed, with what `.claude/skills/np-gui/render.md`, `kit.cjs`, `colab_t4.py` and the note on the Colab browser say of them (D1). Done when `tests/tier1/gui/test_gui_{analysis,study,meso,physics}_side.py`, `tests/tier1/gui/test_gui_console.py`, `tests/tier1/mesh/test_mesh_generate.py`, `tests/tier1/post/test_field_export.py` and the land's push gate pass. **Executor:** general-purpose on Sonnet at high

  > **Outcome — six more names went.** The removals left `analysis.py:FieldMap`, `plane.py:{png, palette_stops}` and
  > `geometry.py:ImageModel.{display, rgba, colour_index}` with no caller, so they went too. `gui/web/analysis.py` is then 943 lines
  > long, within the limit. Item 32 still splits it, as the scope says.
- [x] 5. `tests/tier1/architecture/test_file_sizes.py`: VER-134 (a), with its list of each file then over the limit, 34 Python and seven TypeScript files at `2bc7764`, in place of `SPLIT_BOUND` and its test in `test_layering.py` (D3). Done when `tests/tier1/architecture/test_file_sizes.py` and `tests/tier1/architecture/test_layering.py` pass. **Executor:** main
- [x] 6. `.claude/scripts/same_tree.py --moved`, tried on a copy of one module cut in two by hand, whole and with one number changed, and its line in the script's docstring (D2). Done when the code and review say so. **Executor:** main

  > **Outcome — the comparison also reads the imports.** They were the one thing it passed over, and a part that took a name from
  > another module would have changed a result with no line of code changed. A name of the old module that a part now imports from
  > elsewhere is printed. `charge/fields.py`, cut in two by hand, gives 83 statements the same; with one tolerance changed, one
  > registration removed and one import moved, each is named.
- [x] 7. Close part 1 (D9); done when it lands and its pull request is open. **Executor:** main

Part 2, the old formats:

- [x] 8. `io/case.py` and `io/models.py` without the earlier schemas, and their importers `api/project/{library,models,runs,studies,transfer}.py` without the conversions, `runs.py:_hash_as_read_now` among them; the refusals of a case and a physics model as *The refusals* gives them; the 14 tracked cases rewritten to `nanopnp/case/v0.10`, each hash compared before and after; §5.3.1's NOTEs on the schema, on model files and on `physics.migration`, VER-47, VER-93 (e), VER-133 (d) and the holds line of RUL-7.18-1 (D5). Done when `tests/tier1/mesh/test_case_schema.py`, `tests/tier1/api/test_models.py`, `tests/tier1/api/test_project{,_library,_stale}.py`, `tests/tier1/architecture/test_file_sizes.py`, `tests/tier1/physics/test_migration_term.py`, `tests/tier1/post/test_names.py`, `tests/tier1/pipeline/test_case_schema_v05.py`, `tests/tier1/validation/test_attribution.py`, `tests/tier1/cli/test_cli.py` and the land's push gate pass. **Executor:** main

  > **Outcome — three things that the refusal needed.** The words live in a module of their own, `io/earlier.py`, because
  > `io/case.py` may not grow. A run solved from an earlier case has its own refusal, which says to open it in the version that
  > solved it: the case's own words would have a reader edit a `case.yaml` that `check_run` holds to the manifest. An edited
  > project keeps such runs, and one of them stopped `Project.runs.stale`, `impact` and the tree's marks for its whole study, so
  > `Staleness` gains `unread`, the run's refusal, by which it is listed as out of date. The 14 cases keep their hashes.
- [x] 9. `io/project.py`, `api/project/{__init__,folder,runs,results,problems,storage,transfer}.py`, `cli/workbench.py`, `core/paths.py`, `gui/workbench/{follow,history}.py` and `gui/web/states.py` without what *Grounding* lists, the item kind `comparison` among it, and with what it says stays; the project file at `nanopnp/project/v0.10`, `data/library/nanopnp-project.yaml` rewritten to it, and an earlier one refused as *The refusals* gives it; `cli/workbench.py:_project_to_open` passing over a last project that is refused, with a warning that gives the refusal; §5.3.5, VER-109, VER-112 (a) and (b), VER-115 (d) and the holds lines of RUL-p957-5, RUL-8.11-1 and RUL-8.12-13 (D5). Done when `tests/tier1/api/test_project{,_copies,_deleted,_exports,_first,_library,_results,_stale}.py`, `tests/tier1/core/test_paths.py`, `tests/tier1/gui/test_gui_{answers,follow,history,library_side,settings,server}.py`, `tests/tier1/cli/test_cli.py`, `tests/tier1/architecture/test_file_sizes.py` and the land's push gate pass, and no recorded answer but a project file's identifier changes. **Executor:** main

  > **Outcome — one more key to name.** A project file may hold a comparison among its open and current items, which the
  > workbench would refuse later, so the refusal names those too. `io/earlier.py` holds its words. A copy that a killed program
  > left in `inputs/` under a name without a token is no longer cleared, and an export takes it. No recorded answer changed, for
  > none holds the project file's identifier. `api/project/runs.py` is now 1,225 lines long and `results.py` 1,044.
- [x] 10. `docs/guide/{case-files,python,sweeps,running}.md` and `docs/guide/workbench/library.md`: what is refused and what to do, for a case, a model, a project, the reader's own library and a finished run, and `adopt-runs` gone (D5). Done when `uv run just docs` passes and the code and review say so. **Executor:** main
- [x] 11. Close part 2 (D9); done when it lands and its pull request is open. **Executor:** main

Part 3, the development tools:

- [x] 12. The 17 modules and `cli/reference.py` moved with `git mv` to `src/nanopnp_dev/` (`reference.py` for the last), `dx_text` to `density/grid.py`; every importer that `git grep -E "nanopnp[./]validation|cli[./]reference"` finds in `src/`, `tests/`, `.claude/`, `.github/`, `docs/scripts/` and `justfile`; the paths taken from a file's place; `pyproject.toml`'s source-archive `exclude` and docstring rule (`!src/{nanopnp,nanopnp_dev}/**`); `modularity-layering.yaml`; *The tools under the checks*, with VER-61, VER-70, VER-72 and VER-88 saying that they read both folders; VER-134 (c) in `tests/tier1/architecture/test_layering.py`; the size test's three entries at their new paths; a NOTE under §5.1's table (D3, D6). Done when `tests/tier1/architecture/`, `tests/tier1/validation/`, `tests/tier1/pipeline/test_stage_conformance.py`, `tests/tier1/gui/test_meso_charge.py`, `uv run just docs` and the land's push gate pass, and `uv build`, run once into a scratch folder, puts no file of `nanopnp_dev` in the wheel or the archive. **Executor:** main

  > **Outcome — the site's page of exit codes is shorter.** It lists the classes of the installed library, so it no longer names
  > those of the tools, which no command raises. `density/grid.py` also takes `ANGSTROM_PER_NM` from `density/map.py`, which
  > imports it, so that `dx_text` and the CCP4 writer share one factor. `modularity.py` is 1,752 lines long, `apbs.py` 1,454 and
  > `errors.py` 1,006.
- [x] 13. The new names in §3's NOTE on QR-07, VER-61, VER-64, VER-65, VER-88, VER-89, §7.6, Appendix A, `.claude/skills/np-ship/phase.md`, `docs/javascripts/import-graph.js` and the knowledge notes that the same search finds, a dated record left as it is; `src/nanopnp_dev/**` in the paths of `.claude/rules/physics-numerics.md`, and `write_dx`'s address in `.claude/rules/python.md` (D6). Done when `tests/tier1/architecture/test_written_architecture.py`, `uv run .claude/scripts/links.py` and `uv run just docs` pass. **Executor:** general-purpose on Sonnet at high

  > **Outcome — the `validation/` row of §5.1.** It still listed the manufactured solutions and the benchmarks, which item 12
  > moved out, so the row and the package's docstring now say what is left. The footnote of the numerics note that quotes a
  > commit of WP45 keeps the path of its day.
- [x] 14. Close part 3 (D9); done when it lands and its pull request is open. **Executor:** main

Part 4, the formats, the pipeline and the project folder:

- [x] 15. `io/case/` and `io/models/`, with `errors.py`'s two entries and `test_model_interface.py`'s path (D2, D8). Done when `tests/tier1/mesh/test_case_schema.py`, `tests/tier1/pipeline/test_case_{fields,leaves,terms}.py`, `tests/tier1/api/test_{case,models,expanded_documents}.py`, `tests/tier1/physics/test_model_interface.py` and `tests/tier1/validation/test_error_base.py` pass. **Executor:** np-builder, lane A
  > **Outcome — VER-88's scan stopped at a package's exports.** It looked for a function in the module that the import names, so
  > three valid raises that go through `stored_artefact_refused` and `case_refusal` were reported. `errors.py:_Index.function` now
  > follows an export to the part that defines it.
- [x] 16. `pipeline/run/` and `pipeline/checks/`, with `modularity.py`'s two defaults and the tests' patches (D2, D8). Done when `tests/tier1/pipeline/test_{run,run_record,run_inputs,run_corrections,extensions,stage_conformance,case_leaves}.py`, `tests/tier1/physics/test_model_interface.py` and `tests/tier1/api/test_store.py` pass. **Executor:** np-builder, lane A
  > **Outcome — the walk's guard reads the folder.** `modularity.py`'s `stage_sets` and `function_literals` take a `folder`, read
  > every part in it and fail where it holds none, so that the test cannot pass by reading nothing. The site's page names a set
  > by its part and line.
- [x] 17. `sweep/plan/` and `api/project/models/` (D2, D8). Done when `tests/tier1/sweep/`, `tests/tier1/api/test_project_{forks,first,library}.py` and `tests/tier1/api/test_models.py` pass. **Executor:** np-builder, lane B
  > **Outcome — a part for `ProjectModels` itself.** The class, its public methods and the three private ones that
  > `library.py` calls, is a part **models**; the plan named only what it hands work to. `same_tree.py --moved` names 39 new
  > statements: the four parts' classes, their constructors and the methods that hand a call on.
- [x] 18. `api/project/runs/` and `api/project/results/`, with the tests' patches (D2, D8). Done when `tests/tier1/api/test_project{,_copies,_deleted,_exports,_results,_stale,_sweep_points}.py` and `tests/tier1/gui/test_gui_study_side.py` pass. **Executor:** np-builder, lane B
- [x] 19. Join lanes A and B (D10), the size test's list eight files shorter, the live specification and knowledge notes that name a split file by path brought up to date; done when both lanes' commits are on the branch, `tests/tier1/architecture/test_file_sizes.py` passes, `uv run just docs` passes and it lands. **Executor:** main
  > **Outcome — a test that neither lane listed.** `test_forecast.py` replaces `resolve` on each module of a list, both
  > `sweep.plan` and `pipeline.run` among them, and a search for a patch by its full address misses it. Lane B therefore left
  > `sweep/plan/` to the join, which committed it with that line. The note on a stage's workspace also named a function that is
  > gone, and now names the one that makes the folder.
- [x] 20. Close part 4 (D9); done when it lands and its pull request is open. **Executor:** main

Part 5, the charge, the geometry, the figures and the explainers:

- [x] 45. `modularity.py:stage_conformance` and `undeclared_reads` follow a stage whose module is a package to the part that defines its class, and from there to the functions of its other parts, before either lane splits a stage; VER-64 (D2, D8). Done when `tests/tier1/pipeline/test_stage_conformance.py` and `tests/tier1/architecture/test_{layering,file_sizes}.py` pass, and the upstream reads found in the present stages are the same before and after. **Executor:** main

  > **Outcome — a seam that both lanes need, added when the build reached part 5.** Both walks looked for the class and its
  > helpers in the one file that the registry names. Behind a package's exports the first would have failed, and the second
  > would have passed by reading nothing. All 36 upstream reads of the present stages are still found, each at its line.
- [x] 21. `charge/protonation/`, `charge/stage/` and `charge/fields/`, with `errors.py`'s entry, which must not lengthen that file, `modularity.py`'s registry point at the part **forms**, which holds the registrations, and the tests' patches (D2, D8). Done when `tests/tier1/charge/`, `tests/tier1/pipeline/test_stage_conformance.py`, `tests/tier1/gui/test_gui_selftest.py`, `tests/tier1/validation/test_{validation_identity,error_base}.py` and `tests/tier2/charge/test_charge_conservation.py` pass, and each module of `STAGE_MODULES` binds `AXISYMMETRIC`. **Executor:** np-builder, lane A
  > **Outcome — names that only tests took.** `_pinned`, `_versions`, `read_region`, `check_stored_frame`, `Q_NET_TOLERANCE_E`,
  > `REGISTRATION_TOLERANCE_A` and `MINIMUM_CALPHA` are no longer names of the packages; the tests name the part that holds each.
  > `same_tree.py --moved` reports one finding, `logger` held twice in `charge/stage/`: both parts log under the package's name.
- [x] 22. `validation/explainers/` and `validation/explainer_export/`, `solver_digest` reading the parts, and a case in `test_explainers.py` that changes a part and sees the digest change (D2, D8). Done when `tests/tier1/validation/test_explainers.py` and `tests/tier1/validation/test_explainer_figure.py` pass. **Executor:** np-builder, lane A
  > **Outcome — the digest changes with every split.** `solver_digest` reads the parts too, and covers each file's path, so
  > `docs/scripts/explainers.py check` prints that the explainers' data are not confirmed. The digest of part 5's base,
  > `1136660`, already differed from the recorded one, so the notice is not new. A phase's close answers it.
- [x] 23. `geometry/region/` and `geometry/contour/`, with the tests' patches (D2, D8). Done when `tests/tier1/geometry/`, `tests/tier1/mesh/test_exclusion_shell.py`, `tests/tier1/pipeline/test_{extensions,stage_conformance}.py`, `tests/tier1/validation/test_speedup.py` and `tests/tier2/geometry/test_region_reference.py` pass. **Executor:** np-builder, lane B
- [x] 24. `plot/data/`, with the test's patch (D2, D8). Done when `tests/tier1/plot/test_figures.py`, `tests/tier1/structure/test_meso.py`, `tests/tier1/post/test_sections.py`, `tests/tier1/physics/test_analysis.py` and `tests/tier1/gui/test_meso_charge.py` pass. **Executor:** np-builder, lane B
- [x] 25. Join lanes A and B (D10), with the list eight files shorter and the documents as in item 19: §4's NOTE on the group types, §5.5's charge forms, VER-55 and VER-125 where they name a file, `docs/design/workbench.md`, `docs/design/generators/tree/extract.py` and the knowledge notes that `git grep` finds, one of which holds a `resource` path; done when both lanes' commits are on the branch, `tests/tier1/architecture/test_file_sizes.py` passes, `uv run just docs` passes and it lands. **Executor:** main
  > **Outcome — two addresses beyond the search for paths.** A docstring of `mesh/sizing.py` named a constant that
  > `geometry.region` does not export, and now names its part. A script that patches the net charge's tolerance has to patch it in
  > two parts, which the note on a finite difference of an atomic charge now says. The review items under `docs/project/review/`
  > keep the paths they were written with, as in item 19.
- [x] 26. The stored walks solved again, handed back as a `RUN`: `uv run pytest --nightly tests/tier2/solve/test_guard_numbers.py tests/tier2/examples` (VER-62, VER-80). A number outside its tolerance is this package's defect: find the moved line, and record no number again (D2). Done when `tests/tier2/solve/test_guard_numbers.py` and `tests/tier2/examples/` pass. **Executor:** main
  > **Outcome — no number moved.** All 61 tests passed on `fc4e56d` in 201 s, with none skipped. The guard numbers and the
  > examples were each solved on their recorded mesh, and the largest relative drift is 1.8 × 10⁻¹⁵, in example 3's electro-osmotic
  > flow, against 10⁻⁸ allowed. The command as written had first passed 54 and skipped the seven guard walks, because their numbers
  > are recorded for `linux-x86_64/X86_V3` alone and the machine offers AVX-512. The run that counts set CI's own cap,
  > `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"`.
- [x] 27. Close part 5 (D9); done when it lands and its pull request is open. **Executor:** main
  > **Outcome — two tests that read a split module's source.** The part's first push gate failed. VER-25's walk parsed
  > `__init__.py` alone for four stages, and VER-118's list of criteria left out `geometry/region/`. The lanes' and the join's
  > choice of tests had missed both. Each now reads every part, and was seen to fail on a defect put into a part. *Implementation
  > details* gives the search that later splits make.

Part 6, the workbench's layers:

- [x] 28. The moves of D7, `gui/workbench/{forms,interface}.py` exporting what moved; the strings, `errors.py`'s entries, §7.2's rows, `CONTRIBUTING.md` and the scripts that *Grounding* lists; the loggers of `server.py`, `states.py` and `jobs.py` given their old names in words; VER-134 (b) in `tests/tier1/architecture/test_layering.py` (D2, D7). Done when `tests/tier1/architecture/test_{layering,file_sizes}.py`, `tests/tier1/gui/test_gui_{answers,server,selftest,detach,route,viewmodels,plugin_side,qa_agent_side}.py`, `tests/tier1/validation/test_error_base.py`, `tests/gui/frame/test_gui_{plugins,frame_robust}.py`, `uv run just docs` and the land's push gate pass. **Executor:** main
  > **Outcome — two addresses that a program outside the library may name.** The desktop wrapper's entry is now
  > `python -m nanopnp.gui.workbench.server`, and `nanopnp.gui.workbench.jobs` is gone, which no guide names; the package's changelog
  > note lists the first. Run by that entry, the server's log lines name their module where they said `__main__`. `served.py` still
  > exports `to_field` and `to_study`, which it uses itself, so no suite changes an import.
- [x] 29. `gui/workbench/scenes/`, with the test's patch and its entry gone from the size test's list; `tests/gui/gui_named.py:Named` also refuses a dictionary or set in `vars()` of each value of a side whose class lies in the side's own package (D2, D8). Done when `tests/tier1/gui/test_gui_{scenes,analysis_side,history,follow}.py`, `tests/tier1/gui/test_meso_charge.py`, `tests/tier1/gui/test_gui_answers.py`, `tests/tier1/architecture/test_file_sizes.py` and `tests/gui/views/test_gui_views_map.py` pass. **Executor:** main
  > **Outcome — two notes had changed places.** The text that explains a map without a log scale stood under the constant for a
  > relative difference, in another part, so each now has its own. `gui_named.py:held_by_parts` follows a side's parts, and their
  > parts, wherever a value's class lies in the side's package, and a case in `test_gui_history.py` sees it find one of each kind.
- [x] 30. The six repeated blocks merged: the five of the suites into functions of `gui/workbench/suites/served.py`, and that of `gui/{assess,render}.py` into one class of `gui/processes.py`, which `AssessProcess` and `RenderProcess` extend (D2). Done when `tests/tier1/architecture/test_file_sizes.py`, `tests/tier1/gui/test_gui_{continuum,molecular,study,meso}_side.py`, `tests/tier1/gui/test_gui_{assess,solver_process}.py` and the land's push gate pass. **Executor:** main
  > **Outcome — six functions, and a seventh block that must stay.** `served.py` gains `tool_entries`, `item_states`, `start_build`,
  > `end_build`, `blocked_note` and `field_refusal`, which Meso, Physics and Study call too where they did the same. Each side's
  > `states` therefore hands an item to its own `_states`, which goes with it to the part **shown** or **read**. A case path is read
  > in a file's mappings by `gui/web/fields.py:value_in`, in place of three copies. `OneShotProcess` words a second start of either
  > process alike, which no user meets. At ten lines, pylint now finds one block: the names that `gui/workbench/forms.py` exports.
- [x] 31. Close part 6 (D9); done when it lands and its pull request is open. **Executor:** main

Part 7, Analysis and Study:

- [x] 32. `gui/web/analysis/`, and the functions of `suites/analysis/`: **words**, **segments** and **sets** (D2, D8). Done when `tests/tier1/gui/test_gui_{analysis_side,notebooks}.py`, `tests/tier1/physics/test_analysis.py` and `tests/tier1/api/test_project_exports.py` pass. **Executor:** np-builder, lane A
  > **Outcome — the part `read` came first.** `sets` reads a run's fields through `_AnalysisRead`, so that part was made with this
  > item: from the side, it would have imported the class that imports it.
- [x] 33. `AnalysisSide` cut into its parts, with its own tests' calls (D2, D8). Done when `tests/tier1/gui/test_gui_{analysis_side,notebooks,follow,answers}.py` pass. **Executor:** np-builder, lane A
  > **Outcome — six methods stay on the class.** `tools`, `tree`, `pane`, `map`, `notebook` and `notebook_address` hand their call
  > on, because other modules or other suites' tests call them. The eight parts lie on the side as `_read` to `_writes`.
- [x] 34. `gui/web/study/`, with `errors.py`'s entry and the tests' patches (D2, D8). Done when `tests/tier1/gui/test_gui_{study_side,follow,expanded}.py`, `tests/tier1/gui/test_study_runs.py` and `tests/tier1/validation/test_error_base.py` pass. **Executor:** np-builder, lane B
- [x] 35. `suites/study/`, with its own tests' calls (D2, D8). Done when `tests/tier1/gui/test_gui_{study_side,follow,history,answers}.py` pass. **Executor:** np-builder, lane B
  > **Outcome — one part more than the table named.** `_Form` passed the limit with its imports, so a sweep's sections are a class
  > of their own in **sweep_form**, and three methods that the form calls are in **read**, below it; the table now says so. `tools`
  > and `states` stay on the class beside `pane` and `set`: `tests/gui/gui_heard.py:formed` checks `states` only on a side that has
  > it, so its move would have dropped that check with no failure.
- [x] 36. Join lanes A and B (D10), with the list three files shorter and the documents as in item 19; done when both lanes' commits are on the branch, `tests/tier1/architecture/test_file_sizes.py` passes, `tests/gui/suites/test_gui_{analysis,study}.py` pass and it lands. **Executor:** main
  > **Outcome — the comparison missed a change that a lane made.** Lane A wrote `self._side.point` for `self.point` in a class that
  > was not cut up, and `same_tree.py --moved` passed it; mypy found it. The script now reads a part's attribute as `self` only in a
  > part and in the class cut up, and names that line. Its findings are unchanged for this part's four splits and for 12 of
  > those of parts 4 to 6. No test outside the lanes reads one of the four modules by its path. All of `tests/tier1/gui/` and
  > `tests/tier1/architecture/` passed on the joined tree, not the lanes' files alone.
- [x] 37. Close part 7 (D9); done when it lands and its pull request is open. **Executor:** main

Part 8, the other screens and the records:

- [x] 38. `gui/web/molview/` and `suites/molecular/`, with its own tests' calls and patches (D2, D8). Done when `tests/tier1/gui/test_gui_{molecular_side,answers}.py` and `tests/tier1/structure/test_meso.py` pass. **Executor:** np-builder, lane A
  > **Outcome — where the side's `exposing` lies.** `_MolecularRead` holds it as an attribute, so that the form and the parts above
  > it reach it there. `tools`, `pane`, `states` and `set` stay on the class.
- [x] 39. `suites/continuum/`, `gui/web/meso/` and `suites/meso/`, with their own tests' calls (D2, D8). Done when `tests/tier1/gui/test_gui_{continuum_side,meso_side,history,answers}.py` and `tests/tier1/gui/test_meso_charge.py` pass. **Executor:** np-builder, lane A
  > **Outcome — the part outline is `_editing` on the side.** The part has a method `_outline`, and an attribute of that name made
  > `same_tree.py --moved` report five differences that were none. Ten methods stay on `MesoSide`, because other suites' tests call
  > them. `gui/web/meso/` also exports `_READ` and `_RENDERS`, which `gui_named.py` finds only on the package.
- [x] 40. `gui/web/physics/`, `suites/physics/` and `gui/web/plane/`, with the test's patch (D2, D8). Done when `tests/tier1/gui/test_gui_{physics_side,expanded,answers}.py` and `tests/tier1/physics/test_physics_model.py` pass. **Executor:** np-builder, lane B
- [x] 41. `suites/library/` and `gui/workbench/frame/`, with their own tests' calls and patches (D2, D8). Done when `tests/tier1/gui/test_gui_{library_side,frame_side,route,answers}.py` pass. **Executor:** np-builder, lane B
  > **Outcome — 32 methods stay on `FrameSide`.** Other suites' tests call them. `register`, which *The parts* did not place, lies
  > with the class in a part **side**.
- [x] 42. Join lanes A and B (D10), with no file of `src/nanopnp/` left on the list, an assertion of that in `tests/tier1/architecture/test_file_sizes.py`, and the documents as in item 19; done when both lanes' commits are on the branch, `tests/tier1/architecture/test_file_sizes.py`, `tests/gui/suites/test_gui_{molecular,meso,continuum,physics,library}.py` and `tests/gui/frame/test_gui_{frame,frame_undo,tree,first_study}.py` pass and it lands. **Executor:** main
  > **Outcome — two dead functions that item 4 missed.** Nothing called the module function `_refused` of `frame.py`, before the
  > split or after it: `FrameSide` has a method of that name, whose calls hid it from a search by name. A search of `src/` for each
  > function and class that its own module does not use and no other module imports then found `gui/web/builds.py:covering`. Both
  > are removed in a commit of their own, so `same_tree.py --moved` names the first as missing from the frame. All of
  > `tests/tier1/gui/` and `tests/tier1/architecture/` passed on the joined tree (1,155 tests in 192 s, with the size list's own test
  > after its edit), and so did the nine browser files (42 tests in 121 s). No conflict arose between the lanes, and no test reads
  > one of the ten modules as a file.
- [x] 43. REV-263, REV-267, REV-272 and REV-273, whose named packages have all merged: each read against the code, and closed or its remainder named with an owner. Done when the code and review say so. **Executor:** main
  > **Outcome — all four are fixed, and one has a remainder.** REV-263 and REV-273 had been built in full, and REV-272 waited only
  > for phases that have closed. Of REV-267's points on the screens that WP8.13 removed, two still show in the rebuilt workbench: a
  > shown number drops its trailing zeros, and the glossary's *Switch* explains a changed setting. They are REV-0.1151-7, owned by
  > the package for the screen items (RUL-p1150-18). That owner is the session's choice.
- [x] 44. `changelog.d/wp0.1151.md`, which names the server's entry `python -m nanopnp.gui.web.server` as moved to `python -m nanopnp.gui.workbench.server` and `nanopnp.gui.workbench.jobs` as gone; `CONTRIBUTING.md` on the new checks and `src/nanopnp_dev/`, `.claude/rules/python.md` on the size limit and how a module is split, the holds lines of RUL-0.1151-1 to RUL-0.1151-6, and this plan's Outcome (D9). Done when `uv run just docs` and the land's push gate pass. **Executor:** main

  > **Outcome — the note gathers what three parts left to it.** Beside the server's entry and `nanopnp.gui.workbench.jobs`, it
  > names the projects of 0.10.0-alpha.1, which are refused too, the key `refused` of `nanopnp model list --json`, the tools that
  > are no longer installed, and `adopt-runs`, which has to run in 0.9.0 if it is still needed. `.claude/rules/python.md` gains the
  > steps of a split, because they outlive this plan.

Part 9, the front end's long files:

- [x] 46. `.claude/scripts/same_tree.mjs`, which compares each declaration of a split TypeScript module with its original by the compiler that `web/` installs, and with `--cut` each statement of one long function (D11); §8.4.5's list of scripts. Done when it finds nothing on the seven files as they stand, and names each deliberate change made in a small module cut up by hand: a number changed, a line dropped, a statement gone, a declaration held twice, a name taken from another module, a stale copy of a variable, two statements in another order, a function made a method, and a variable made common to every call. **Executor:** main
  > **Outcome — the trial found a change that nobody meant.** The seven files give 491 declarations and statements, all the same.
  > Each of the nine deliberate changes is named, and a module cut up by hand as D11 says leaves only its wiring: the state made,
  > its constructor, a call that hands on. A trial split of `plot/view.ts` and of `Form.tsx`, undone afterwards, moved 80 more
  > without a finding but one: Biome's unsafe fix had renamed the plot's `fit` to `it`, which step 5 now forbids. A comparison
  > takes about a second.
- [x] 47. `web/plugins/views/map/furniture.ts` split into **layout**, **paint** and itself (D11). Done when `same_tree.mjs` finds nothing, and `uv run just web` and `uv run just web-test tests/views/map.test.ts tests/views/linked.test.ts` pass. **Executor:** np-builder, lane A
- [x] 48. `web/plugins/views/map/view.ts` split, `mount` cut open over `MapState` (D11). Done when `same_tree.mjs --cut mount` finds nothing missing, held twice, moved or out of order that the commit does not explain; `uv run just web` and `uv run just web-test tests/views/map.test.ts tests/views/linked.test.ts tests/suites/continuum.test.ts tests/suites/physics.test.ts` pass; and so does `tests/gui/views/test_gui_views_map.py` with `NANOPNP_REQUIRE_BROWSER=1`. **Executor:** np-builder, lane A
  > **Outcome — 256 statements and declarations are the same, and 22 findings are wiring.** They are the types of the fields that
  > the constructor sets, the functions handed on with the state, and the wiring itself. `reread` and `properties` take the source
  > as a parameter, because `mount` makes it last. The commit names each, and two more that were faults of the script (item 51).
  > `view.ts` has 216 lines, and the map's largest part is `furniture.ts` with 813.
- [x] 49. `web/plugins/views/{table,molecule,plot}/view.ts` split (D11). Done when `same_tree.mjs` finds nothing, and `uv run just web`, `uv run just web-test tests/views/table.test.ts tests/views/molecule.test.ts tests/views/plot.test.ts` and `tests/gui/views/test_gui_views_others.py`, with `NANOPNP_REQUIRE_BROWSER=1`, pass. **Executor:** np-builder, lane B
  > **Outcome — nothing found, and two variables stay in `view.ts`.** `tables` and `canvasesSeen` are set by `mount`, and no module
  > can set a variable that it imports. The largest file is the molecule's `view.ts`, with 967 lines.
- [x] 50. `web/src/frame/Form.tsx` and `web/src/frame/commands.ts` split, and their importers naming the parts (D11). Done when `same_tree.mjs` finds nothing, and `uv run just web` and `uv run just web-test tests/frame/form.test.ts tests/frame/robust.test.ts tests/frame/tools.test.ts tests/frame/layout.test.ts tests/frame/undo.test.ts tests/frame/route.test.ts` pass. **Executor:** np-builder, lane B
  > **Outcome — nothing found, and the order in which modules load had to be kept by hand.** `listed`, `read`, the
  > `store.subscribe` that sets them and `forgetItem` stay in `commands.ts`. `places.ts` imports `selecting.ts` and subscribes too as
  > it loads, so from `selecting.ts` the subscription would have run before that of `places.ts`, where it runs after it today.
  > `same_tree.mjs` does not compare the order in which files load; since the part's review it names a statement that another file
  > now runs as it loads. `Notices.tsx` now loads before `pointer.ts`: the one listens to the notices and the
  > other to the window, so neither can see it.
- [x] 51. Join lanes A and B (D10), with the size test's list seven files shorter and an assertion that it names no file outside `src/nanopnp_dev/`; VER-134 (a); the knowledge notes that name a split file (`a-click-while-mol-star-reads-its-pick-buffer.md`, `a-box-that-filters-its-choices-in-react-aria.md`), a dated record left as it is. Done when both lanes' commits are on the branch; `same_tree.mjs` gives the lanes' findings again on the joined tree; `tests/tier1/architecture/test_file_sizes.py`, `uv run just web`, all of `uv run just web-test` and `uv run just docs` pass; `git diff <base> -- web/tests/answers` is empty; and `tests/gui/views/`, `tests/gui/suites/` and `tests/gui/frame/test_gui_{frame,frame_undo,frame_robust,plugins,tree,first_study}.py` pass with `NANOPNP_REQUIRE_BROWSER=1`. **Executor:** main
  > **Outcome — no conflict between the lanes, and the joined tree passes.** `same_tree.mjs` gives the lanes' findings again, but
  > for two faults of its own that the map showed and that are mended here. It took every statement of the added class before all
  > those left in the function, so it called `frame(…)` out of order, which still runs first; and it read the formatter's
  > parentheses round what an arrow function returns as a change. Moving `frame(…)` or `refreshStrip(on)` in `mount` by hand is
  > still named. All of `web/tests/` passed (551 tests in 375 s, with the 2 that are expected to fail) and so did the named browser
  > files (72 tests in 133 s). No recorded answer changed. The note on Mol*'s pick buffer still names the right file, because
  > `lociAt` stayed in `molecule/view.ts`.
- [x] 52. Close part 9 (D9); done when it lands and its pull request is open. **Executor:** main

Part 10, the open items:

- [x] 53. CCP4 and MRC maps read with gemmi in one function that `density/map.py:_read_interchange` and `density/grid.py:_read_griddata` both call, OpenDX still through gridData (D12). It returns `[x, y, z]` values, the origin (ORIGIN plus NSTART times the voxel size) and the spacing as gridData gives them, and refuses in words what gridData refused. A big-endian file of mode 0, 1, 6 or 12 has its values read from its data block with NumPy, because gemmi misreads them. A file that opens today and would not then, such as one of complex numbers, or one compressed under a plain suffix, is refused in words and listed in the pull request. The filter for mrcfile's warning leaves `pyproject.toml`, and each test that reads a map through gridData on purpose carries it as a mark, so that a read of nanopnp's own through mrcfile fails its test. VER-29 and VER-49; IF-05's NOTE and §2.6's rows on gemmi and GridDataFormats; the density note of `knowledge/07-software-stack/`, with gemmi's misreading; REV-0.1151-1 fixed. Done when a test in `tests/tier1/density/test_density.py` compares the two readers over ORIGIN alone, NSTART alone and both, the six axis orders, both byte orders and every data mode that gridData reads, on a map with three different sizes and spacings, and `tests/tier1/density/`, `tests/tier1/charge/test_{charge_fields,library_behaviour}.py` and `tests/tier2/examples/test_examples_06_pdb_to_mesh.py` pass. **Executor:** main
  > **Outcome — one reader, `density/grid.py:_read_ccp4`.** It gives gridData's values, origin and spacing bit for bit on 180
  > files, so a field read from a map keeps its content hash. Extended headers of a length that is no multiple of four are read
  > from the data block too, because gemmi misreads them. Six kinds of file that opened are refused in words: complex numbers, a
  > map word whose fourth byte is no space, axes that are not 1, 2 and 3 once each, an extended header over 4 MB, a compressed file
  > whose name does not end in `.gz`, and a field document's data file whose `format` is not what it holds, which the suffix used
  > to overrule. A field in a `.map` file, which could not be read, now can.
- [x] 54. `.claude/scripts/gui/kit.cjs` without its phases `base`, `full` and `failcheck`, what they alone use, and what the script's header, its usage line and `.claude/skills/np-gui/render.md` say of them; REV-0.1151-3 fixed (D12). Done when `render_workbench.py --kit` gives the same marks before and after on `frame.states.json` and on `gallery/views.states.json`, whose measures use code that the phases share. **Executor:** general-purpose on Sonnet at high
  > **Outcome — the marks are the same.** `kit.cjs` went from 1,620 to 1,144 lines, with no line of the phase `frame` changed. The
  > kit gave the same marks before and after, all met, on the 60 states of `frame.states.json` and the 21 of
  > `gallery/views.states.json`. Only P1's two draw counts differed, by one or two, and they vary so from run to run.
- [x] 55. `nanopnp model updates` names a refused library: in the text, and under `refused` with `--json`, and "no update is offered" only where every library was read; the same for a single source that is refused, if the code shows that it is passed over too. §5.3.5, `docs/guide/workbench/library.md` where it describes the command, and REV-0.1151-5 fixed (D12). Done when a case in `tests/tier1/cli/test_cli.py` with a user's library under `nanopnp/project/v0.9` passes, and `tests/tier1/api/test_project_library.py`. **Executor:** main
  > **Outcome — three things were passed over, not one.** The listing also hid a source model whose own file is refused, and a
  > model of the project that is. `Project.library.updates`, new, gives the changed models and a reason for each refusal: under the
  > library's name, whether or not a model was taken from it, or under `<kind>/<name>`. The command prints both.
- [x] 56. `tests/tier1/architecture/test_worker_ended.py`: `test_waits` waits for a file that `ENDS_AT_A_STEAL` writes before it ends the worker, and does not end by itself after that; both assertions stay; REV-0.1151-6 fixed (D12). Done when the file passes 20 times running, five of them beside a load on every processor. **Executor:** main
  > **Outcome — the fault was the other way round, so the wait is too.** The first worker was not past `test_waits` when it was
  > ended, but had not been heard to start it: its tests then went back whole, `test_waits` ran elsewhere, and a second ask ended
  > another worker inside another test. So `ENDS_AT_A_STEAL` waits for a file that `test_waits` writes as it starts, and ends one
  > worker alone; `test_waits` ends only with its worker. With the start held back by hand the old test failed in each of three
  > tries, once as it was seen to, and the new one passed. The file passed 20 times running, the last five beside a load on all
  > four processors.
- [x] 57. `gui/web/numbers.py` keeps the trailing zeros of a computed or recorded value, in both styles, and a value that the user typed stays as typed: each call of `Look.text` and `Look.words` is read for which it hands on. The glossary's *Switch* becomes *Changed setting*, in its place in the order, with the two forms that name its id. `docs/design/workbench.md` and the guide where they show such a number, the recorded answers recorded again, and REV-0.1151-7 fixed (D12). Done when a test in `tests/tier1/gui/` shows 48.00 pA beside 47.99 pA and a typed 0.15 M as 0.15 M; every changed line of `web/tests/answers/` differs in the zeros of a number or in the entry's name alone; and `tests/tier1/gui/`, `uv run just web-test` and the browser files that read such a number pass. **Executor:** main
  > **Outcome — zeros are kept unless the caller says that a value is exact.** `Look.text`, `Look.words` and `shown` take
  > `exact`, which drops them as before. It is given for a value of a case, a limit, a published parameter, a count and a scale's
  > round tick, and an integer is always written whole. What a run or a build recorded keeps them, a bias or a grid spacing that
  > the user once typed among it: Analysis says 50.00 mV of a run where the study's form says 50 mV. A mantissa of one is still
  > the power alone, as `science` writes it. A file's size keeps its zeros too. Rounding that carries no longer adds a figure:
  > 9.9996 reads 10.00.
  >
  > Texts that other code formats by itself, with Python's `:g`, are unchanged, such as a cut's place and the conductance in the
  > note under a current–voltage curve. In 96 files of recorded answers, only the zeros of numbers and the glossary's entry
  > differ: a new recording also moved times, hashes and the last digits of a solve, and a script put those back to what they
  > were.
- [x] 59. The map's two faults that the review of part 9 left open (D12): `web/plugins/views/map/view.ts`'s probe gives the box that a Shift and a drag draws under `box`, where it gave the plot's rectangle; and `reading.ts:readMarks` passes over the refusal of a read of the marks that a newer read has followed, as it does an answer. Done when `web/tests/suites/meso.test.ts` reads the box during such a drag, a case in `web/tests/views/map.test.ts` refuses an older read after a newer answer, and `uv run just web` and those of both files that reach the map pass. **Executor:** main
- [x] 58. The records: `changelog.d/wp0.1151.md` on what a user sees of items 53, 55 and 57, on the front end's files and in its first lines on RUL-0.1151-7 to RUL-0.1151-14; a rule on splitting a TypeScript module, beside *Splitting a module* in `.claude/rules/python.md`; a knowledge note on TypeScript 7's interface to programs and Biome's unsafe fix; the holds lines of the new rulings; and this plan's status and summary. Done when `uv run just docs` and the land's push gate pass. **Executor:** main

  > **Outcome — cost.** `usage.py --summary` at 12:19 UTC on 29 December 2026, after the review of part 10 and before the ship's
  > records: 3 sessions, 66 sub-agents, 14.5 agent hours and 18 touches; output tokens 1.74 M on Opus 5.6 and 0.88 M on Sonnet
  > 5.6. The estimate was 4 sessions, 21 to 31 agent hours and 25 touches for parts 1 to 8 (§8.3), and 2 to 3 hours for parts 9
  > and 10. After part 8 was landed the log stood at
  > 10.1 hours, so what followed, part 8's review and parts 9 and 10 with theirs, took 4.4.

### Verification

| Tests | Tier | Identifiers | Oracle and tolerance |
|---|---|---|---|
| `tests/tier1/architecture/test_file_sizes.py`, new | 1 | VER-134 (a); RUL-0.1151-1, RUL-0.1151-2 | Each file's lines against 1,000 or its listed count, exactly. Over a copy in `tmp_path`: a listed file grown, shrunk, back within the limit or gone, and an unlisted one over it, each fail naming the file. From item 42 on, the list holds no path under `src/nanopnp/`, and from item 51 on none outside `src/nanopnp_dev/` |
| `tests/tier1/architecture/test_layering.py` | 1 | VER-134 (b), (c); VER-61 | `modularity.py:import_edges` of the tree, which reads each file's syntax. A module's source with an import of `gui/workbench/` of each of the three kinds added is found. For (c), a walk of each file's syntax tree, because `import_edges` keeps to `nanopnp`'s own modules: an import and a string naming `nanopnp_dev`, added to a source, are each found. `pyproject.toml`, read as TOML, lists `src/nanopnp` alone for the wheel and excludes `src/nanopnp_dev` from the source archive. The search for cycles reads both folders, and finds one written between two sources of `nanopnp_dev` |
| `tests/tier1/validation/test_source_conventions.py`, `test_error_base.py`, `test_nan_gates.py` | 1 | VER-70, VER-72, VER-88 | Their present rules, over both folders. For each, a violation written into a source under `nanopnp_dev/` is found and named at `src/nanopnp_dev/`; a row of `BUILTIN_RAISES` or `RECORD_USE_EXEMPT` that names no code fails, as today |
| `tests/tier1/mesh/test_case_schema.py`, `tests/tier1/post/test_names.py`, `tests/tier1/physics/test_migration_term.py` | 1 | VER-47, VER-93 (e), VER-133 (d); IF-03 | A case and a physics model under each earlier identifier are refused before any structural check, naming that identifier, the present one and what to change; the 14 rewritten cases keep their hashes, compared at the commit that rewrites them. A physics model that holds an origin has both lists named |
| `tests/tier1/api/test_project_stale.py` | 1 | VER-133 (d) | A solved run whose manifest and `case.yaml` are given an earlier identifier: it is refused when read, naming the identifier, and does not stand for its study |
| `tests/tier1/api/test_project_results.py`, `test_project.py`, `test_project_library.py` | 1 | VER-109; FR-32 | A project file under `v0.6` with a `layout`, one under `v0.9`, and one under `v0.9` that names a comparison are each refused at the opening, naming both identifiers and each key to delete that the file holds, and the last the comparisons' files. Each opens once edited as its message says. One under `v0.10` with a `comparisons` key is refused at that key. A user's library under `v0.9` is refused by a listing, a taking and a saving, and the shipped models still list and are taken. After each refusal every file on disk has the bytes it had |
| `tests/tier1/api/test_project_results.py` | 1 | VER-112 (a), (b) | A `comparisons/` folder beside a `v0.10` project is neither read nor changed. A results file's entry `shown` that is no run is still renamed, with its groups |
| `tests/tier1/gui/test_gui_follow.py` | 1 | VER-115 (d) | A read that writes the tree's defaults and a run's fields file, with no comparison file, is named by no catch-up |
| `tests/tier1/cli/test_cli.py` | 1 | FR-32; IF-02 | With a last project under `v0.9` recorded, the workbench's launch is given no project and the log holds the refusal; the same folder named on the command line is refused |
| `tests/tier1/gui/test_gui_answers.py` | 1 | VER-122 | The recorded answers, which parts 3 to 9 do not record again, against a live server's |
| Each split module's own tests, as its item names them | 1, 2 | D2; QR-13 | Their present oracles and tolerances, none of them edited: a test changes an import, a patch's address or the object a method is called on, and no expected value |
| `tests/tier1/validation/test_explainers.py` | 1 | VER-132 | A changed part of `explainer_export/` changes the solver's digest, over the small tree the file already builds |
| `tests/tier1/gui/test_gui_history.py`, `test_gui_follow.py` through `tests/gui/gui_named.py` | 1 | VER-126 | A part that holds a dictionary or set fails the walk, shown on a side given one |
| `tests/tier2/solve/test_guard_numbers.py`, `tests/tier2/examples/` with `--nightly`, item 26 | 2 | VER-62, VER-80; VER-46 | The recorded numbers, each within 10⁻⁸ relative on a recorded mesh, or that walk's own tolerance. None is recorded again |
| `web/tests/`, `tests/gui/` as items 47 to 51 name them | components, browser | D11; VER-103, VER-122 | Their present assertions, none of them edited but for an import's path |
| `tests/tier1/density/test_density.py` | 1 | VER-49, VER-29; IF-05; RUL-0.1151-13 | gemmi's reading against gridData's on the same file: the values exactly, the origin and the spacing within float32's rounding of the header. The files are written with their header words set by hand, so that neither reader made them, and one node of known position is asserted as a third route |
| `tests/tier1/cli/test_cli.py`, `tests/tier1/api/test_project_library.py`; `tests/tier1/gui/` for numbers and the glossary | 1 | RUL-0.1151-9, RUL-0.1151-14; IF-02 | The refused library's name and reason in the text and under `refused`; the words of a computed and of a typed value |
| `web/tests/views/map.test.ts`, `web/tests/suites/meso.test.ts` | components | VER-103 (e), VER-117 (k); RUL-0.1151-15 | An older read of the marks refused after a newer answer leaves the readout, and the newest one's refusal is said; the box in pixels, within 1, during a Shift-drag |
| `uv run just web`; every test run | the gate, CI | D4 | `knip` and `filterwarnings` themselves: exit status |

`same_tree.py --moved` and `same_tree.mjs` are no tests: each is run once for each split, and the review reads its output (D2, D11).

### Out of scope

| Deferred | Owner |
|---|---|
| `modularity.py`, `apbs.py` and `errors.py` of `src/nanopnp_dev/`, which the list holds at their size | Not planned: they are not installed, and the list stops them growing |
| The 14 test files over the limit, and any limit on tests | Not planned: RUL-0.1151-1 and RUL-0.1151-2 are about the library and the front end |
| The explainers' three modules leaving the installed library | Phase 16 (RUL-0.1151-3) |
| A bound on NumPy | None: the author prefers none (RUL-0.1151-13) |
| Writing maps through GridDataFormats and mrcfile | Not planned: writing does not use the setting that NumPy drops |
| One form for the times that Study and Analysis show, local with its offset | REV-0.1151-2, to the package for the screen items (RUL-0.1151-10; RUL-p1150-18) |
| A renamed model or an embedded input writing into a file of an earlier release | Left as it is (RUL-0.1151-8) |
| Names that only tests use | None is to go: they check physics, numerics or a guard |
| The development records apart from the source | Its own package (RUL-p1150-19; REV-p1132-1) |
| mypy over the tests and scripts, and an import linter in `modularity.py`'s place | Not planned: import-linter reports a part of what VER-61 does ([the note](../../../knowledge/07-software-stack/25-complexity-and-import-contract-tools.md)) |

### Open questions

None. The author settled the seven open items on 29 December 2026 (RUL-0.1151-8 to RUL-0.1151-14), and the two findings that
the review of part 9 left open (RUL-0.1151-15).
