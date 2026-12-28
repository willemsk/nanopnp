# WP0.1151 — Tidy the code base before the next phases

**Status: planned, not started, 28 December 2026.** Next: the main session's review of the plan's pull request, then
the author's merge, then `/np-carry wp 0.1151`. Written by Opus 5.6 at `xhigh`, for speed, the author's choice against
the recommended Fable: one helper drafted it, and the same helper, resumed with the author's answers, finished it. It
inherits WP38's split of `io/`, WP7.07's registries, Phase 8's workbench and WP0.1127's explainers.

This plan has no phase plan above it: the author's request and rulings set its scope
([RUL-0.1151-1 to RUL-0.1151-6](../../../specification/history/wp0.1151-tidy-codebase.md)). `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Your screens and results stay as they are. The library's 31 Python files over 1,000 lines are split into
smaller parts. New checks stop a change that adds a warning, unused front-end code or an oversized file. The tools that only
this repository uses are no longer installed with the program. Cases, models and projects made with version 0.9.0 or earlier
no longer open, as you decided: the program refuses each and says what to do. That includes your own.

**Cost.** About 4 sessions, 21 to 31 agent hours and 25 of your touches, in eight linked pull requests. The last package built
this way took 12.7 agent hours for five. Users pay nothing, and one free development tool is added.

**What could go wrong.** A moved line could change a number. Each moved function is compared with its original, and the stored
reference runs are solved again; you would see a failed check, not a silent change. The code behind your results moves just
before validation starts, so that phase builds only after the fifth pull request. A library update may bring a new warning
that stops a change until it is fixed.

**Your call.** I told you that no file anywhere would stay over the limit. That was wrong: I had counted Python only. Seven
files of the workbench's front end are over it too. Should they be split as well? *Recommendation:* not now. The check lists
them and stops them growing, and splitting them would add about three agent hours to a package that is already large.

## Scope

*Ruled by the author (RUL-0.1151-1).* Behaviour, results and every stored number stay as they are. Each gain is held by an
automatic check.

**It delivers**, as one stack of eight linked pull requests, from the bottom up:

1. **Checks, and what they find.** New checks fail on a new problem (D4), a size limit stops files growing (D3), and dead
   code goes.
2. **The old formats go.** A file of an earlier release is refused with what to do about it, and no longer converted (D5).
3. **The development tools leave the library** (D6).
4. **The library's formats, pipeline and project folder split**: eight modules of `io/`, `pipeline/`, `sweep/` and
   `api/project/` (D8).
5. **The library's charge, geometry, figures and explainers split**: eight modules (D8).
6. **The workbench's layers.** `gui/web/` imports nothing of `gui/workbench/` (D7), and the scenes' module is split.
7. **Analysis and Study split**, each with its view-model (D8).
8. **The other suites, the frame and their view-models split**, then the package's records.

**It leaves out** what *Out of scope* lists with its owner.

**It is complete when:**

1. No Python file under `src/nanopnp/` is over 1,000 lines, and the size test names no exception among them (VER-134 (a)).
2. A warning that no filter names fails a test run, and unused front-end code fails the front end's build (code and review;
   the gate and CI run both).
3. No code under `src/nanopnp/` converts, moves or looks for a file of an earlier release (VER-47, VER-109; code and review).
4. No installed module serves only this repository's own tests, scripts or documentation, the explainers' two packages and
   `explainer_index.py` apart, which wait for Phase 16 (VER-134 (c); code and review).
5. No module of `gui/web/` imports `gui/workbench/` (VER-134 (b)).
6. The recorded answers of the component tests are unchanged by parts 3 to 8, the stored walks of VER-62 and VER-80 pass with no
   number recorded again, and each moved definition is its original but for the differences its pull request lists (D2).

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
| The screen items (RUL-p1150-18) | `gui/workbench/suites/`, `web/src/frame/` | After this package. If the author starts it first, it merges first, and parts 6 to 8 begin after it. |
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
| D2. No visible change | A split changes no statement but imports, `self` references, the methods that hand a call on (D8) and a merged duplicate. `.claude/scripts/same_tree.py` gains `--moved`, which compares each moved definition with its original and lists every other difference, and the pull request gives that list | VER-122 (c) compares an answer's outline and not its values, so the recorded answers alone would miss a changed number. The script already compares syntax trees; decided by the plan |
| D3. The size limit | 1,000 lines a file, for `src/nanopnp/**/*.py` and the `.ts` and `.tsx` files of `web/src/` and `web/plugins/`. A test names each file over it with its count: the file may shrink, which its count follows, and may not grow, and one now within the limit leaves the list. Each split shortens the list, and part 8 leaves the seven TypeScript files alone on it | 1,000 is pylint's default (`max-module-lines`), the practice the author asked for; ruled by the author (RUL-0.1151-2, RUL-0.1151-6) |
| D4. The checks that join | A warning that no filter names fails a test; `knip`, a development dependency, fails on unused front-end code; ruff gains `C4`, `DTZ`, `FLY`, `FURB`, `G`, `LOG`, `PERF`, `PGH`, `PIE`, `PLE`, `PLW`, `PTH`, `RSE` and `SLOT`; mypy gains `redundant-expr`, `truthy-bool`, `ignore-without-code` and `deprecated`; and D3's limit | "Stop on new problems". Left out, because they report noise here: `TRY`, `TC`, `FBT`, `ARG`, `SLF`, `PT018`, `S`, `ERA`, `PLC0415` (VER-72 holds it) and mypy's `possibly-undefined`; ruled by the author (RUL-0.1151-2) |
| D5. Old formats | Remove what converts, moves or looks for a file of an earlier release. A case or a physics model under an earlier identifier is refused with the lines to change, as `nanopnp/case/v0.5` is today, and a project with the release that opens it, 0.9.0. Tracked files under an old identifier are rewritten to the present one. The project file loses its `comparisons` key and becomes `nanopnp/project/v0.10` | "No", to whether such files must still open. A removed key moves an identifier (§5.3.1's NOTE on the case schema), and an old project is then refused once, at its opening, with what to do, as `v0.5`'s refusal has; ruled by the author (RUL-0.1151-5) |
| D6. The development tools | 17 modules of `validation/` and `cli/reference.py`, 10,320 lines, move to `src/nanopnp_dev/`, which no wheel or source archive carries; the explainers' three stay until Phase 16 | No installed command, public name or screen reaches them, but for `dx_text`, which stays; ruled by the author (RUL-0.1151-3) |
| D7. The workbench's layers | `server.py`, `background.py`, `selftest.py` and `states.py` move to `gui/workbench/`; `forms.py` and `jobs.py` move to `gui/web/`, and `Look` to `gui/web/look.py`, while `gui/workbench/{forms,interface}.py` still export every name that a plugin imports; `to_field` and `to_study` move to `gui/web/blocked.py`. `gui/web/` keeps its name | §5.1's row already puts the server in `gui/workbench/`. A rename would touch 172 files for no gain; decided by the plan |
| D8. How a module is split | It becomes a package of the same name, and every name that another module, test, guide or registry imports stays importable from it. A class over the limit keeps its name, its state and each method that other code calls, and hands its work to parts, each a class given one shared reader. No mixins | No importer, `PUBLIC` entry, registry string or installed plugin changes, and two lanes can move files side by side. Composition keeps each part testable alone, where a mixin would leave one class of 94 methods in more files; decided by the plan |
| D9. Delivery | A stack: part 1 (items 1 to 7: the checks and the dead code), part 2 (items 8 to 11: the old formats), part 3 (items 12 to 14: the development tools), part 4 (items 15 to 20: the library's formats, pipeline and project), part 5 (items 21 to 27: its charge, geometry, figures and explainers), part 6 (items 28 to 31: the workbench's layers), part 7 (items 32 to 37: Analysis and Study), part 8 (items 38 to 44: the other screens and the records), bottom to top | Each part passes the gate alone and is reviewed alone. The library comes before the workbench, so that Phase 12 can start building sooner; ruled by the author (RUL-p986-1, RUL-0.1151-4) |
| D10. Lanes | Serial in parts 1 to 3 and 6. Lanes A and B in part 4 (items 15 and 16; 17 and 18), part 5 (21 and 22; 23 and 24), part 7 (32 and 33; 34 and 35) and part 8 (38 and 39; 40 and 41), each joined A then B | Each split saves 35 to 41% of its part, 80 to 200 minutes (*The lanes*). Parts 1 to 3 and 6 fail *Disjoint files*: their items edit the same files; ruled by the author (RUL-p722-1) and decided by the plan |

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
  `charge/protonation.py`, `gui/web/study.py`), `speedup.py:REV171`, which replaces `enforce_spacing` in the module that owns
  it, `tests/tier1/physics/test_model_interface.py` (`io/case.py`) and `test_stage_conformance.py` (`charge/stage.py`).
  `costs.py` replaces a name in every module that holds it, so an export suffices there.
- `explainer_index.py:solver_digest` takes the explainers' own files by `glob("explainer*.py")`, which misses a package's
  parts. It must also read `explainer*/`, or the digest stops noticing a change of the exporter.
- 54 lines of 20 test files replace a name of these modules with `monkeypatch`. On a package such a line would replace the
  exported name alone, which no part reads, and the test would pass without testing. Each must name the part that uses it.
- Every split under *The parts* was checked on the syntax tree: each part is under 1,000 lines and the parts of a module
  import each other in one direction. `ProjectModels` holds no state but its folder.
- `suites/__init__.py:SIDES` maps a plugin's folder to its class, and `app.py` calls a handler by its key in `reads()` or
  `writes()`, so a method's class and module are free to change. `web/tests/writes.json` holds each write's name and arguments.
- `AnalysisSide` holds five attributes: `opened`, `lock`, `unfolded`, `scrubbed` and `columns`. Its methods meet in a small core of
  reads and in `_write`. The module's other 91 definitions are 1,250 lines of wording and geometry that take no side.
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
  `v0.10`, and none that opens can hold what an earlier release left behind.
- `api/project/results.py`: `_move_comparisons` and `_move_waiting` read `comparisons/*.yaml` into the results file on every
  read. `io/project.py:ComparisonFile`, the `comparison` item kind and `problems.py:_comparison_problems` serve them alone.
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

### Implementation details

**The checks' settings (items 1 and 3).** The filters were run as written, and so was `web/knip.json`:

```toml
filterwarnings = [
    "error",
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

**The comparison (item 6).** `same_tree.py <ref> --moved <old file> <new folder>` parses the old file at `<ref>` and every `.py`
file of the folder. It pairs each function, class, method and module constant by name and compares their trees as the script
does today, after it has read `self.<part>.<name>` and `<Part>.<name>` as `self.<name>`. It prints each definition that is
missing, new, held twice or different, with the difference as a unified diff of `ast.unparse`, then a count, and exits 1 on any.
Where a class is cut up, its methods are looked for in the parts' classes.

**How each split is made (items 15 to 18, 21 to 24, 29, 32 to 35 and 38 to 41).**

1. `<module>.py` becomes the folder `<module>/`, moved with `git mv` to its largest part so that the history follows. A part's
   name is that of no definition the package exports.
2. `__init__.py` holds the module's docstring and exports with `__all__`, by explicit imports from the parts, every name that
   a file outside the package takes from it. A private name is exported as `_name as _name` and keeps its name. A constant
   goes to the lowest part that uses it.
3. A part imports its siblings as `nanopnp.<package>.<part>` and never the package itself.
4. A test's `monkeypatch` names the part that reads the name. No test replaces a name on a split package.
5. A class that is cut up keeps `__init__`, its attributes, `reads()` and `writes()`, whose handlers name the parts' methods.
   A part's class takes the opened project, the class that holds the state (imported for types alone) and the lower parts it
   calls, and holds no dictionary, set or list of its own. A method that another module, or another suite's test, calls stays
   on the class as one line that hands the call on. The suite's own test file calls the part.
6. `same_tree.py --moved` runs before the commit, and the commit's body gives its differences.

**The parts,** lowest first; each imports only those before it. `a..b` is the definitions from `a` to `b` in the file's present
order, less any that another part names.

| Module | Parts |
|---|---|
| `io/case.py` | **build** `UnsupportedCaseSection, _Strict..Charge`; **solve** `Species..Models`; **document** `CaseValidationError, CaseDocument.._frozen` |
| `io/models.py` | **exposed** `owner_of.._holder, _child`; **layers** `leaves.._put`; **records** `ModelRecord, VariableRecord, _expanded.._variant_of` |
| `pipeline/run.py` | **result** `MissingUpstreamError..RunResult, offered, _solve_inputs`; **reopen** `RecordedRun..open_run`; **walk** `write_fields.._given, selected_stages.._manifest, _short_of_stage_7.._charge_reason, stored_upstream.._run_key`; **record** `run_document, export_run` |
| `pipeline/checks.py` | **options** `registry_options..check_species`; **switches** `_switch_values.._check_switch_partners`; **rest** `_check_driver..check_operating_point`; **blocks** `require_runnable.._check_generation` |
| `sweep/plan.py` | **checks** `SweepPlanError, Point, _digest_at.._check_ladders`; **plan** `SweepPlan, Outline..plan_from_document` |
| `api/project/runs.py` | **records** `Staleness..SweepPoint`; **read** `rename_members.._stood_at, _Now`; **runs** `ProjectRuns` |
| `api/project/results.py` | **records** `ResultsProblem, DatasetResiduals`; **helpers** `_extended.._closure`; **results** `ProjectResults` |
| `charge/protonation.py` | **base** `ProtonationError..frame_pdb`; **registration** `_describe_atom.._unapplied`; **driver** `_quiet_libraries.._pka_row`; **assembly** `_table_radius..export_pqr`; **stage** `_resolved.._registration_record` |
| `charge/stage.py` | **resolved** `smoothed_dielectric_deviations..produced_gates`; **written** `_field_document.._derived_entries`; **stage** `_missing_stage..fixed_charge_density, FieldStage` |
| `charge/fields.py` | **document** `FieldDocumentError..FieldDocument, _sign`; **forms** `load_document..create_form, _uniform..case_field`; **balance** `_relative..check_conservation` |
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

The classes, by method. The forms (`_Form`, `_MesoForm`) are a part **form** each, and a suite's other functions its part **words**.

| Class | Parts, over **words** |
|---|---|
| `AnalysisSide` | **read** `project, results, fields, runs, label_of, labels_of, entry_label, group_label, _entry_words, _swept, _study_of_entry, _listed_study, _stale, point_of, _group, _shown_runs, measured`; **segments** the functions `_layered..arrow_segments`; **sets** the functions `_set_said.._set_plotted`; **tree** `tools, tree, _data_nodes, _run_node, _entry_node, _stale_line, _drawn_runs, _dated, choosers`; **maps** `map, pair, difference, revolved, point, _at_probes, _colours`; **charts** `line, global_, _residual_notes, section, _section_currents`; **marks** `marks, value, _drawn_at, _values_at, quantities, probes, cuts`; **saving** `export, _saved_point, python, notebook, notebook_address`; **forms** `pane, _data_form, _run_sections, _deviations_note, _group_form, _materials, _scrubber, _quantities, _vectors` and the functions `_definition_form.._quantities_form`; **writes** the rest, with `_results_held` |
| `StudySide` | **read** `model, held, stale, rows, picked, _rows, planned, at_once, estimated, _threads, _sweep_held, script`; **shown** `tools, pane, states, case, map, _drawn_map, _unrun, _starts, _preflight, _before, _tool_states, points, _to_points, runs, convergence, rungs, manifest, differences, comparable, other`; **acts** `follow, _signature, _follow, _run_study, _start, _act_on_sweep, _cancel_sweep, _queue_points, _queued, run_unrun`; **sweeps** `_formed, _write_rows, _write_axes, _write_row, _remove_axis, _mode, _add_axis, _axis, _axis_form, _recipe, _origin, _range, _sample, keeps_linked, _import, _copy_points, _write_script, _write_sweep, _act_on_rows`; **writes** the rest |
| `MolecularSide` | **read** `model, _key, look, _set_look, edit, dismissed_of, _set_edit, background, positive, picked, _picked, _as_edit`; **scenes** `tools, pane, states, scene, placed, colours, drawn, bar, drop, file, groups, titration, _titration_plot, rmsd, exposed`; **writes** the rest |
| `MesoSide` | **read** `model, _key, held, look, _selected, _reasons`; **shown** `tools, pane, states, scene, bar, file, map, value, marks, residues, vertices`; **outline** `_edited, _step, _reshape, _outline, _assess, _watch_assess, _poll_assess, _traced, _opened_model, vertex, pick_vertex, edit_vertex, choose, select, shift, tool, paste, insert, remove`; **writes** the rest; `_hold_outline` stays on the class |
| `PhysicsSide`, `ContinuumSide`, `LibrarySide` | Each whole in a part **side** (515, 524 and 717 lines) |
| `FrameSide` | **views** the Pydantic models and functions before the class; **shown** `_once, _problems, _refused, _listed, project, tree, marks, route, problems, changes, queue, log, listed_settings, chosen_theme, store, saved_workspace, glossary, folders, history`; **items** `new_study, first_study, clone_study, delete_study, fork_for_study, _study_new, _study_made, open_item, new_model, clone_model, rename_model, delete_model, _move_plugin_held, _model_changed`; **projects** `open_project, new_project, _created, import_case, open_library, switched, export, clean_store, clear_deleted`; **settings** the rest |
| `ProjectModels`, a public class that keeps every public method with its docstring | **records** the classes before it; **helpers** the functions after it; **read** `_naming, _namings, _users, _held, _reaching, molecular_for, _layers_over, _build_case, _shown_continuum`; **writing** `set_value, set_values, _edited, _put_default, _cover, _checked_write, _check_forks, _check_file, _staged, _linked_to, name_structure, set_exposed, fork, fork_for_study, save_variant, derive, _copy, send_back, _remove`; **users** `used_by, studies_of, studies_by_model, _layers_with, impact, impacts, unused, tidy, delete, built_on, rename`; **cases** the rest |

**The lanes.** Estimates in minutes; *serial* is the part's items one after another, with its closing item.

| Part | Lane | Items | Files it writes, beside its packages | Tests it runs | Minutes |
|---|---|---|---|---|---|
| 4 | A | 15, 16 | `src/nanopnp_dev/{modularity,errors}.py`, `test_model_interface.py`, `test_case_leaves.py` | those of items 15 and 16 | 120 |
| 4 | B | 17, 18 | `test_variables.py`, `test_project{,_copies,_stale}.py`, `test_gui_study_side.py` | those of items 17 and 18 | 115 |
| 5 | A | 21, 22 | `src/nanopnp_dev/{modularity,errors}.py`, `validation/explainer_index.py`, `test_protonation.py`, `test_field_frame.py`, `test_stage_conformance.py`, `test_gui_selftest.py`, `test_validation_identity.py`, `test_explainers.py` | those of items 21 and 22 | 120 |
| 5 | B | 23, 24 | `src/nanopnp_dev/speedup.py`, `test_exclusion_shell.py`, `test_extensions.py`, `test_contour.py`, `test_meso.py` | those of items 23 and 24 | 95 |
| 7 | A | 32, 33 | `test_gui_analysis_side.py` | those of items 32 and 33 | 140 |
| 7 | B | 34, 35 | `src/nanopnp_dev/errors.py`, `test_gui_study_side.py`, `test_gui_follow.py` | those of items 34 and 35 | 160 |
| 8 | A | 38, 39 | `test_gui_{molecular,meso,continuum}_side.py`, `test_meso_charge.py` | those of items 38 and 39 | 255 |
| 8 | B | 40, 41 | `test_gui_{physics,library,frame}_side.py` | those of items 40 and 41 | 215 |

| Part | Serial | With lanes (start 5, join 10) | Saved |
|---|---|---|---|
| 4 | 245 | 145 | 100 (41%) |
| 5 | 230 | 150 | 80 (35%) |
| 7 | 310 | 185 | 125 (40%) |
| 8 | 530 | 330 | 200 (38%) |

A lane reads modules that the other splits, and each keeps the address and names it is read by (D8), so neither lane needs the
other's commits. Each lane's Tier 1 and 2 tests, run together at `66ac68d`, took 28 to 66 s, and `test_gui_answers.py` 33 s more; in parts 7
and 8 a lane runs `uv run just web` once first, without which that file skips. The size test's list,
`docs/project/modularity-layering.yaml`, the specification and the knowledge notes belong to the join. Parts 1, 2, 3 and 6 are estimated at 205, 175, 130 and 195 minutes.

### Work items

Part 1, the checks and what they find:

- [ ] 1. `pyproject.toml`'s `filterwarnings` as *Implementation details* gives it; `structure/fetch.py` closes the `HTTPError` of a refused download, and `tests/tier1/api/test_store.py` its file; REV-0.1151-1, that mrcfile's next release or a bound on NumPy must settle the deprecated setting; §7.6 (D4). Done when `tests/tier1/structure/test_structure_fetch.py`, `tests/tier1/api/test_store.py`, `tests/tier1/density/test_density.py`, `tests/tier1/gui/test_gui_{molecular,frame}_side.py` and the land's push gate pass. **Executor:** main
- [ ] 2. The 14 ruff families in `[tool.ruff.lint]` and the four mypy codes in `[tool.mypy]`, with every report fixed and no result changed; `_when` names the local zone, and REV-0.1151-2 records that Study and Analysis write a run's time in different zones; §7.6 (D2, D4). Done when the land's push gate passes. **Executor:** main
- [ ] 3. `web/knip.json`, `knip` in `web/package.json` and its lock, `justfile:web`, `@lumino/disposable` declared at 2.1.6, and the unused exports and types removed; §7.6 (D4). Done when `uv run just web`, `uv run just web-test` and the land's push gate pass. **Executor:** main
- [ ] 4. The dead names that *Grounding* lists removed; `kit.sh` and `colab.sh`'s first mode removed, with what `.claude/skills/np-gui/render.md`, `kit.cjs`, `colab_t4.py` and the note on the Colab browser say of them (D1). Done when `tests/tier1/gui/test_gui_{analysis,study,meso,physics}_side.py`, `tests/tier1/gui/test_gui_console.py`, `tests/tier1/mesh/test_mesh_generate.py`, `tests/tier1/post/test_field_export.py` and the land's push gate pass. **Executor:** general-purpose on Sonnet at high
- [ ] 5. `tests/tier1/architecture/test_file_sizes.py`: VER-134 (a), with its list of each file then over the limit, 34 Python and seven TypeScript files at `2bc7764`, in place of `SPLIT_BOUND` and its test in `test_layering.py` (D3). Done when `tests/tier1/architecture/test_file_sizes.py` and `tests/tier1/architecture/test_layering.py` pass. **Executor:** main
- [ ] 6. `.claude/scripts/same_tree.py --moved`, tried on a copy of one module cut in two by hand, whole and with one number changed, and its line in the script's docstring (D2). Done when the code and review say so. **Executor:** main
- [ ] 7. Close part 1 (D9); done when it lands and its pull request is open. **Executor:** main

Part 2, the old formats:

- [ ] 8. `io/case.py` and `io/models.py` without the earlier schemas: `RETIRED_SCHEMAS` also words the refusals of the earlier cases and physics models, which name the identifier to declare and, where `physics.terms` names Nernst–Planck, Migration to add after it; the 14 tracked cases rewritten to `nanopnp/case/v0.10`, each hash compared before and after; §5.3.1's NOTEs on the schema, on model files and on `physics.migration`, VER-47, VER-93 (e), VER-133 (d) and the holds line of RUL-7.18-1 (D5). Done when `tests/tier1/mesh/test_case_schema.py`, `tests/tier1/api/test_models.py`, `tests/tier1/physics/test_migration_term.py`, `tests/tier1/post/test_names.py`, `tests/tier1/pipeline/test_case_schema_v05.py`, `tests/tier1/validation/test_attribution.py`, `tests/tier1/cli/test_cli.py` and the land's push gate pass. **Executor:** main
- [ ] 9. `io/project.py`, `api/project/{__init__,runs,results,problems,storage}.py`, `cli/workbench.py`, `core/paths.py`, `gui/workbench/history.py` and `gui/web/states.py` without what *Grounding* lists, the project file at `nanopnp/project/v0.10`, an earlier one refused with "nanopnp 0.9.0 opens it"; §5.3.5, VER-109 and the holds line of RUL-p957-5 (D5). Done when `tests/tier1/api/test_project{,_copies,_deleted,_first,_library,_results,_stale}.py`, `tests/tier1/core/test_paths.py`, `tests/tier1/gui/test_gui_{answers,history,library_side,settings,server}.py`, `tests/tier1/cli/test_cli.py` and the land's push gate pass, and no recorded answer but a project file's identifier changes. **Executor:** main
- [ ] 10. `docs/guide/{case-files,python,sweeps,running}.md`: what is refused and what to do, `adopt-runs` gone (D5). Done when `uv run just docs` passes and the code and review say so. **Executor:** main
- [ ] 11. Close part 2 (D9); done when it lands and its pull request is open. **Executor:** main

Part 3, the development tools:

- [ ] 12. The 17 modules and `cli/reference.py` moved with `git mv` to `src/nanopnp_dev/` (`reference.py` for the last), `dx_text` to `density/grid.py`; every importer that `git grep -E "nanopnp[./]validation|cli[./]reference"` finds in `src/`, `tests/`, `.claude/`, `.github/`, `docs/scripts/` and `justfile`; the paths taken from a file's place; `pyproject.toml`'s source-archive `exclude` and docstring rule (`!src/{nanopnp,nanopnp_dev}/**`); `modularity-layering.yaml`; VER-134 (c) in `tests/tier1/architecture/test_layering.py`; a NOTE under §5.1's table (D6). Done when `tests/tier1/architecture/`, `tests/tier1/validation/`, `tests/tier1/pipeline/test_stage_conformance.py`, `tests/tier1/gui/test_meso_charge.py`, `uv run just docs` and the land's push gate pass, and `uv build`, run once into a scratch folder, puts no file of `nanopnp_dev` in the wheel or the archive. **Executor:** main
- [ ] 13. The new names in §3's NOTE on QR-07, VER-61, VER-64, VER-65, VER-88, VER-89, §7.6, Appendix A, `.claude/skills/np-ship/phase.md`, `docs/javascripts/import-graph.js` and the knowledge notes that the same search finds, a dated record left as it is (D6). Done when `tests/tier1/architecture/test_written_architecture.py`, `uv run .claude/scripts/links.py` and `uv run just docs` pass. **Executor:** general-purpose on Sonnet at high
- [ ] 14. Close part 3 (D9); done when it lands and its pull request is open. **Executor:** main

Part 4, the formats, the pipeline and the project folder:

- [ ] 15. `io/case/` and `io/models/`, with `errors.py`'s two entries and `test_model_interface.py`'s path (D2, D8). Done when `tests/tier1/mesh/test_case_schema.py`, `tests/tier1/pipeline/test_case_{fields,leaves,terms}.py`, `tests/tier1/api/test_{case,models,expanded_documents}.py`, `tests/tier1/physics/test_model_interface.py` and `tests/tier1/validation/test_error_base.py` pass. **Executor:** np-builder, lane A
- [ ] 16. `pipeline/run/` and `pipeline/checks/`, with `modularity.py`'s two defaults and the tests' patches (D2, D8). Done when `tests/tier1/pipeline/test_{run,run_record,run_inputs,run_corrections,extensions,stage_conformance,case_leaves}.py`, `tests/tier1/physics/test_model_interface.py` and `tests/tier1/api/test_store.py` pass. **Executor:** np-builder, lane A
- [ ] 17. `sweep/plan/` and `api/project/models/` (D2, D8). Done when `tests/tier1/sweep/`, `tests/tier1/api/test_project_{forks,first,library}.py` and `tests/tier1/api/test_models.py` pass. **Executor:** np-builder, lane B
- [ ] 18. `api/project/runs/` and `api/project/results/`, with the tests' patches (D2, D8). Done when `tests/tier1/api/test_project{,_copies,_deleted,_exports,_results,_stale,_sweep_points}.py` and `tests/tier1/gui/test_gui_study_side.py` pass. **Executor:** np-builder, lane B
- [ ] 19. Join lanes A and B (D10), the size test's list eight files shorter, the live specification and knowledge notes that name a split file by path brought up to date; done when both lanes' commits are on the branch, `uv run just docs` passes and it lands. **Executor:** main
- [ ] 20. Close part 4 (D9); done when it lands and its pull request is open. **Executor:** main

Part 5, the charge, the geometry, the figures and the explainers:

- [ ] 21. `charge/protonation/`, `charge/stage/` and `charge/fields/`, with `errors.py`'s entry, `modularity.py`'s registry point and the tests' patches (D2, D8). Done when `tests/tier1/charge/`, `tests/tier1/pipeline/test_stage_conformance.py`, `tests/tier1/gui/test_gui_selftest.py`, `tests/tier1/validation/test_validation_identity.py` and `tests/tier2/charge/test_charge_conservation.py` pass. **Executor:** np-builder, lane A
- [ ] 22. `validation/explainers/` and `validation/explainer_export/`, `solver_digest` reading the parts, and a case in `test_explainers.py` that changes a part and sees the digest change (D2, D8). Done when `tests/tier1/validation/test_explainers.py` and `tests/tier1/validation/test_explainer_figure.py` pass. **Executor:** np-builder, lane A
- [ ] 23. `geometry/region/` and `geometry/contour/`, with `speedup.py:REV171` and the tests' patches (D2, D8). Done when `tests/tier1/geometry/`, `tests/tier1/mesh/test_exclusion_shell.py`, `tests/tier1/pipeline/test_extensions.py`, `tests/tier1/validation/test_speedup.py` and `tests/tier2/geometry/test_region_reference.py` pass. **Executor:** np-builder, lane B
- [ ] 24. `plot/data/`, with the test's patch (D2, D8). Done when `tests/tier1/plot/test_figures.py`, `tests/tier1/structure/test_meso.py`, `tests/tier1/post/test_sections.py`, `tests/tier1/physics/test_analysis.py` and `tests/tier1/gui/test_meso_charge.py` pass. **Executor:** np-builder, lane B
- [ ] 25. Join lanes A and B (D10), with the list eight files shorter and the documents as in item 19; done when both lanes' commits are on the branch, `uv run just docs` passes and it lands. **Executor:** main
- [ ] 26. The stored walks solved again, handed back as a `RUN`: `uv run pytest --nightly tests/tier2/solve/test_guard_numbers.py tests/tier2/examples` (VER-62, VER-80). A number outside its tolerance is this package's defect: find the moved line, and record no number again (D2). Done when `tests/tier2/solve/test_guard_numbers.py` and `tests/tier2/examples/` pass. **Executor:** main
- [ ] 27. Close part 5 (D9); done when it lands and its pull request is open. **Executor:** main

Part 6, the workbench's layers:

- [ ] 28. The moves of D7, `gui/workbench/{forms,interface}.py` exporting what moved; the strings, `errors.py`'s entries, §7.2's rows, `CONTRIBUTING.md` and the scripts that *Grounding* lists; VER-134 (b) in `tests/tier1/architecture/test_layering.py` (D7). Done when `tests/tier1/architecture/test_layering.py`, `tests/tier1/gui/test_gui_{answers,server,selftest,detach,route,viewmodels,plugin_side,qa_agent_side}.py`, `tests/tier1/validation/test_error_base.py`, `tests/gui/frame/test_gui_{plugins,frame_robust}.py`, `uv run just docs` and the land's push gate pass. **Executor:** main
- [ ] 29. `gui/workbench/scenes/`, with the test's patch and its entry gone from the size test's list; `tests/gui/gui_named.py:Named` also refuses a dictionary or set in `vars()` of each value of a side whose class lies in the side's own package (D2, D8). Done when `tests/tier1/gui/test_gui_{scenes,analysis_side,history,follow}.py`, `tests/tier1/gui/test_meso_charge.py`, `tests/tier1/gui/test_gui_answers.py` and `tests/gui/views/test_gui_views_map.py` pass. **Executor:** main
- [ ] 30. The six repeated blocks merged: the five of the suites into functions of `gui/workbench/suites/served.py`, and that of `gui/{assess,render}.py` into one class of `gui/processes.py`, which `AssessProcess` and `RenderProcess` extend (D2). Done when `tests/tier1/gui/test_gui_{continuum,molecular,study,meso}_side.py`, `tests/tier1/gui/test_gui_{assess,solver_process}.py` and the land's push gate pass. **Executor:** main
- [ ] 31. Close part 6 (D9); done when it lands and its pull request is open. **Executor:** main

Part 7, Analysis and Study:

- [ ] 32. `gui/web/analysis/`, and the functions of `suites/analysis/`: **words**, **segments** and **sets** (D2, D8). Done when `tests/tier1/gui/test_gui_{analysis_side,notebooks}.py`, `tests/tier1/physics/test_analysis.py` and `tests/tier1/api/test_project_exports.py` pass. **Executor:** np-builder, lane A
- [ ] 33. `AnalysisSide` cut into its parts, with its own tests' calls (D2, D8). Done when `tests/tier1/gui/test_gui_{analysis_side,notebooks,follow,answers}.py` pass. **Executor:** np-builder, lane A
- [ ] 34. `gui/web/study/`, with `errors.py`'s entry and the tests' patches (D2, D8). Done when `tests/tier1/gui/test_gui_{study_side,follow,expanded}.py`, `tests/tier1/gui/test_study_runs.py` and `tests/tier1/validation/test_error_base.py` pass. **Executor:** np-builder, lane B
- [ ] 35. `suites/study/`, with its own tests' calls (D2, D8). Done when `tests/tier1/gui/test_gui_{study_side,follow,history,answers}.py` pass. **Executor:** np-builder, lane B
- [ ] 36. Join lanes A and B (D10), with the list four files shorter and the documents as in item 19; done when both lanes' commits are on the branch, `tests/gui/suites/test_gui_{analysis,study}.py` pass and it lands. **Executor:** main
- [ ] 37. Close part 7 (D9); done when it lands and its pull request is open. **Executor:** main

Part 8, the other screens and the records:

- [ ] 38. `gui/web/molview/` and `suites/molecular/`, with its own tests' calls and patches (D2, D8). Done when `tests/tier1/gui/test_gui_{molecular_side,answers}.py` and `tests/tier1/structure/test_meso.py` pass. **Executor:** np-builder, lane A
- [ ] 39. `suites/continuum/`, `gui/web/meso/` and `suites/meso/`, with their own tests' calls (D2, D8). Done when `tests/tier1/gui/test_gui_{continuum_side,meso_side,history,answers}.py` and `tests/tier1/gui/test_meso_charge.py` pass. **Executor:** np-builder, lane A
- [ ] 40. `gui/web/physics/`, `suites/physics/` and `gui/web/plane/`, with the test's patch (D2, D8). Done when `tests/tier1/gui/test_gui_{physics_side,expanded,answers}.py` and `tests/tier1/physics/test_physics_model.py` pass. **Executor:** np-builder, lane B
- [ ] 41. `suites/library/` and `gui/workbench/frame/`, with their own tests' calls and patches (D2, D8). Done when `tests/tier1/gui/test_gui_{library_side,frame_side,route,answers}.py` pass. **Executor:** np-builder, lane B
- [ ] 42. Join lanes A and B (D10), with no Python file left on the list and the documents as in item 19; done when both lanes' commits are on the branch, `tests/tier1/architecture/test_file_sizes.py`, `tests/gui/suites/test_gui_{molecular,meso,continuum,physics,library}.py` and `tests/gui/frame/test_gui_{frame,frame_undo,tree,first_study}.py` pass and it lands. **Executor:** main
- [ ] 43. REV-263, REV-267, REV-272 and REV-273, whose named packages have all merged: each read against the code, and closed or its remainder named with an owner. Done when the code and review say so. **Executor:** main
- [ ] 44. `changelog.d/wp0.1151.md`, `CONTRIBUTING.md` on the new checks and `src/nanopnp_dev/`, `.claude/rules/python.md` on the size limit and how a module is split, the holds lines of RUL-0.1151-1 to RUL-0.1151-6, and this plan's Outcome (D9). Done when `uv run just docs` and the land's push gate pass. **Executor:** main

### Verification

| Tests | Tier | Identifiers | Oracle and tolerance |
|---|---|---|---|
| `tests/tier1/architecture/test_file_sizes.py`, new | 1 | VER-134 (a); RUL-0.1151-1, RUL-0.1151-2 | Each file's lines against 1,000 or its listed count, exactly. Over a copy in `tmp_path`: a listed file grown, shrunk, back within the limit or gone, and an unlisted one over it, each fail naming the file |
| `tests/tier1/architecture/test_layering.py` | 1 | VER-134 (b), (c); VER-61 | `modularity.py:import_edges` of the tree, which reads each file's syntax. A module's source with an import of `gui/workbench/` of each of the three kinds added is found. For (c), a walk of each file's syntax tree, because `import_edges` keeps to `nanopnp`'s own modules: an import and a string naming `nanopnp_dev`, added to a source, are each found. `pyproject.toml`, read as TOML, lists `src/nanopnp` alone for the wheel and excludes `src/nanopnp_dev` from the source archive |
| `tests/tier1/mesh/test_case_schema.py`, `tests/tier1/post/test_names.py`, `tests/tier1/physics/test_migration_term.py` | 1 | VER-47, VER-93 (e), VER-133 (d); IF-03 | A case and a physics model under each earlier identifier are refused before any structural check, naming that identifier, the present one and what to change; the 14 rewritten cases keep their hashes, compared at the commit that rewrites them |
| `tests/tier1/api/test_project_results.py`, `test_project.py`, `test_project_library.py` | 1 | VER-109; FR-32 | A project file under `v0.6` and under `v0.9` is refused at its opening, naming both identifiers and the release that opens it; one under `v0.10` with a `comparisons` key is refused at that key; nothing on disk changes in either case |
| `tests/tier1/gui/test_gui_answers.py` | 1 | VER-122 | The recorded answers, which parts 3 to 8 do not record again, against a live server's |
| Each split module's own tests, as its item names them | 1, 2 | D2; QR-13 | Their present oracles and tolerances, none of them edited: a test changes an import, a patch's address or the object a method is called on, and no expected value |
| `tests/tier1/validation/test_explainers.py` | 1 | VER-132 | A changed part of `explainer_export/` changes the solver's digest, over the small tree the file already builds |
| `tests/tier1/gui/test_gui_history.py`, `test_gui_follow.py` through `tests/gui/gui_named.py` | 1 | VER-126 | A part that holds a dictionary or set fails the walk, shown on a side given one |
| `tests/tier2/solve/test_guard_numbers.py`, `tests/tier2/examples/` with `--nightly`, item 26 | 2 | VER-62, VER-80; VER-46 | The recorded numbers, each within 10⁻⁸ relative on a recorded mesh, or that walk's own tolerance. None is recorded again |
| `uv run just web`; every test run | the gate, CI | D4 | `knip` and `filterwarnings` themselves: exit status |

`same_tree.py --moved` is no test: it is run once for each split, and the review reads its output (D2).

### Out of scope

| Deferred | Owner |
|---|---|
| The seven TypeScript files over the limit, which the list holds at their size | The author, in *Your call*. If split, one more part of about three agent hours that shares no file with parts 2 to 8 |
| The explainers' three modules leaving the installed library | Phase 16 (RUL-0.1151-3) |
| mrcfile's deprecated setting, and a bound on NumPy | REV-0.1151-1, to the next update of a dependency |
| One zone for the times that Study and Analysis show | REV-0.1151-2, to the package for the screen items (RUL-p1150-18) |
| Names that only tests use | None is to go: they check physics, numerics or a guard |
| The development records apart from the source | Its own package (RUL-p1150-19; REV-p1132-1) |
| mypy over the tests and scripts, and an import linter in `modularity.py`'s place | Not planned: import-linter reports a part of what VER-61 does ([the note](../../../knowledge/07-software-stack/25-complexity-and-import-contract-tools.md)) |

### Open questions

None blocks the build. The question in *Your call* is about work beyond the ruled scope, and the answer adds a part or nothing.
