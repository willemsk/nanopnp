# WP8.29 — The sweep's generators and the cluster script

**Status: delivered, 23 December 2026.** Written on 23 December 2026 by Fable 5.2 at high, for the package's signals: its
entry in the phase plan left three things open. One helper drafted and finished it, resumed with the author's answers,
and a fresh helper on Fable 5.2 at high, the author's choice, wrote in the fixes of its review
([the report](../../code_reviews/wp8.29.md)). Inherits the Phase 8 plan's entry, its criteria 14 and 18 and its open
decision 11, the audit ledger's lines 4.5-7 to 4.5-10, and [WP8.28](wp8.28-studys-runs-and-setup.md)'s reads of a
sweep and of a run to come.

**Built.** An axis of a sweep file makes its values by `generate:`, draws them by `sample:` or reads them from a `csv:`
(FR-24), each point of a sample solved alone (RUL-8.29-1); a plan says each axis's origin and one time with its basis
(FR-25, WB-145); `nanopnp sweep script` writes a Slurm or a shell script (CON-07) and `nanopnp sweep import` copies a CSV
in. Sweep's form writes and shows all of it (FR-31, FR-39; WB-46, WB-144). VER-123 (a) to (m) hold in the files under
*Verification*; VER-108 (g) is amended; the ledger's lines 4.5-7 to 4.5-10 are fixed. Live: `SweepDocument.imported`,
`sweep.estimate.estimate` and `words`, `ProjectRuns.stage_times` and `sweep.cluster`'s texts are the one source of
the command line's and the screen's answers (QR-13); a run record's `built_seconds`; a form's `tips`, Sweep's alone
until the chore of [REV-8.29-1](../../project/review/REV-8.29-1.md). Evidence:
[the measures](../../design/audit/wp8.29.json), [the walk](../../design/audit/wp8.29-criteria.md) and
[the author's marks](../../design/reviews/2026-12-23-sweep.md).

> **Outcome — the author's marks changed how a form explains itself, which the plan did not foresee.** At the digest,
> eleven of thirteen cards were kept. The two marked asked for rules across the whole workbench: explanations behind (i)
> symbols, and names above their boxes in a narrow pane. Sweep has both, *Points from a CSV* folds, and every other
> screen follows in a chore right after the merge (RUL-8.29-5, RUL-8.29-6); a CSV's path stays in the window of
> *Browse…* (RUL-8.29-7).

> **Outcome — the cost.** The In brief estimated about 2 sessions, 10 to 13 agent hours and about 6 touches. The log of
> the carrying session, up to its last land before the second part's review and so without that review, reads:
> 1 session, 16 sub-agents, 5.2 agent hours, 8 touches; claude-fable-5-2 0.27 M out, 41 M cached, claude-opus-5-6
> 0.55 M out, 79 M cached, claude-sonnet-5-6 0.02 M out, 1 M cached.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.29 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** A sweep can say how its values are made instead of listing them: even steps, steps by a constant
ratio, steps mirrored about zero, or a random sample (Latin hypercube or Sobol) that is planned again identically from
its seed. A table of points can come from a CSV file, linked or copied in, as you ruled. Before a sweep runs, it says
about how long it will take, from the times your earlier runs recorded. One command writes a script that runs a sweep
on a cluster. All of this works first in the library and on the command line. Sweep's form in the workbench follows
in a second pull request, and also shows where each axis and each point starts.

**Cost.** About 2 sessions, 10 to 13 agent hours and about 6 touches from you, judged from the last package's 7.2
hours. No new dependency.

**What could go wrong.** A later release of the sampling library could give other points for the same seed: a test
would fail first, and plans already made keep theirs. The estimate can be well off where a
study's runs differ much in time; you would see a sweep overrun it. A script names this computer's folders, so one
written on a laptop does not run on a cluster as it is; its first lines say so.

**Your call.** None is open. You confirmed that both ways of bringing in a CSV are offered everywhere a sweep is
written, in the workbench as on the command line. Merging this plan approves it.

## Execution brief

The sweep file gains three ways to write an axis without listing its values: generated steps, a seeded sample and a
CSV of points. The library says how long a sweep will take from the run times a project has recorded, and writes a
Slurm script over `nanopnp sweep run --index`, or a plain shell script over `--wave`, with no scheduler library
(CON-07). All of it is built and tested in the library and on the command line first (BC11; RUL-P8.4-12), and
Sweep's form follows in a second pull request, showing each axis's origin, the points run at once and each point's
warm start (FR-24, FR-25, FR-31, FR-39; QR-13). The package claims VER-123 and ticks the ledger's lines 4.5-7 to
4.5-10 (criterion 14).

It builds on WP8.28's `ProjectRuns.sweep_points`, `ProjectStudies.preflight` and `queue_points`, and on WP8.22's
history, which tracks a study's sweep file. It adds no dependency, no public name and no layering row: SciPy is a
dependency already, and `api`, `cli` and `gui` each import `sweep` today. [WP0.1015](../standalone/wp0.1015-browser-tests-to-component-tests.md)
is planned and not built: if its build merges first, item 13 records Study's answers again (VER-122).

Amended in this plan's commit: VER-123, new, with the traceability matrix's rows of FR-24, FR-25 and FR-31; WB-144 and
WB-145; the phase plan's WP8.29 entry, its open decision 11 and its verification row; and the ruling record,
[RUL-8.29-1 to RUL-8.29-3](../../../specification/history/wp8.29-the-sweeps-generators-and-the-cluster-script.md).
Amended with the review's fixes: VER-123 (a), (d), (f) to (h), (j) and (k), WB-144, the phase plan's entry, and
RUL-8.29-4, the author's confirmation of RUL-8.29-2's reach. Each item that builds a behaviour amends its clause,
§5.3.3's NOTE on the run record, §5.3.4 or §5.3.5, with it.

### Decisions

Eleven rows: the entry holds six capabilities, and the delivery and the lanes each take a row.

| Decision | Choice | Why/source |
|---|---|---|
| D1. Delivery | A stack of two parts, bottom to top: part 1 (items 1 to 9: the library and the command line), part 2 (items 10 to 17: Sweep's form, its digest and the package's records) | The phase entry's own order; each part passes the gate alone, since a file that uses a new form reads as *another form* in today's form; ruled by the author (RUL-p986-1) |
| D2. Generated steps | An axis of one path may give `generate:` in place of `values:`, with `kind: linear` (`start`, `stop`, `count`, both ends included), `kind: log` (the same keys, a constant ratio, both ends non-zero and of one sign) or `kind: symmetric` (`max`, `count` values on each side, `zero: false`). The recipe stays in the file and is expanded when the file is read. A linear or symmetric value is rounded to 12 significant figures of the largest magnitude, a logarithmic one to 12 of its own, and a symmetric axis negates its positive values. An axis that writes `generate:` and no `origin:` roots at its value of least magnitude, the positive one of a tie. Whatever writes a sweep file writes `origin:` on such an axis where it was declared, 0 included, and never the default worked out, so a later change of the count moves the default with it | Criterion 18 plans a sample again from its seed, so the file holds recipes and the steps follow one rule; unrounded, seven steps from −0.15 to 0.15 hold 0.04999999999999999, which pairs with no −0.05 for a rectification; the guide roots a sweep at its easiest point; decided by the plan |
| D3. A seeded sample | An axis may give `sample:` in place of `assignments:`, with `method: latin_hypercube` or `sobol`, `count`, a required `seed` and `ranges:`, a mapping of each path to `{min, max, scale: linear}`, `scale: log` spacing a range by ratio. The points come from SciPy's `stats.qmc` engines, scrambled, given `numpy.random.default_rng(seed)` by the keyword `rng`; the k-th range in the file's order takes the k-th dimension; values are rounded as D2's. A Sobol count that is no power of two adds a plan warning. The method, count, seed and ranges are recorded in the plan file's record of the sweep, so in the plan's hash, and in the collected dataset | RUL-P8.4-12 (a sample records its seed; FR-25); SciPy's release notes change the legacy `seed` argument's behaviour in 1.19, which `rng` avoids; SciPy warns of the lost balance and does not refuse it; decided by the plan |
| D4. How a sample's points start | Each sampled point is its own warm-start component, solved from the full ladder, so a sample alone is one wave; crossed with a grid axis, that axis's chain stands inside each sampled point. The plan warns with the count. A sampled axis written with an `origin:` is refused | §5.3.4's forest is defined over a grid step; NUM-18; ruled by the author (RUL-8.29-1) |
| D5. A CSV of points | Both ways, wherever a sweep is written. **Linked:** an axis gives `csv:`, a file named beside the sweep file or by an absolute path, whose header row names the paths and whose rows are the assignments; it is read each time the sweep is planned, and its name and digest are in the plan's record. **Imported:** its rows are written into the sweep file as `assignments:`, and the CSV is not read again. The library converts the first into the second (`SweepDocument.imported`), `nanopnp sweep import` writes the converted file, and the workbench's *Import points…* offers both and *Copy into the sweep* converts. A `models.` column in a linked CSV is refused. A project lists a linked CSV among its linked inputs, embeds it as one and carries it in an export. A sweep file can be read with its CSV unread: Sweep then shows a linked axis whose CSV is gone or refused by its file's name and the reason, holds *Run sweep*, and lets another CSV be imported or the axis removed. An open Sweep follows a linked CSV wherever it lies | "Both options should be available, keep link to source file + import fully."; the library reads the models a sweep names from the file as written, so a model in a CSV would be missed; ruled by the author (RUL-8.29-2, its reach confirmed by RUL-8.29-4; WB-144), the command, the project's handling and the unread read decided by the plan |
| D6. What a plan says of itself | `nanopnp sweep plan` prints a line per axis, its count, how it is written and its origin's value, and the estimate; `--json` gains `axes`, `workers` and `estimate`. Each point's parent is in the plan file already | Ledger 4.5-8; the library holds all three today and the command line prints none; decided by the plan |
| D7. The wall-time estimate | A new module `sweep/estimate.py` answers from the forecast and recorded stage times. A stage's time is the median over the runs that built it, the solve's taken apart for a warm-started and a cold solve. A point's time is the sum over the stages the forecast says it builds, so a point already solved counts nothing. The wall time is the sum, over the waves, of the time a wave takes when its points are handed in plan order to the workers. It says one rounded figure, the count at once and the count of solves it rests on; that it is likely less where a warm-started point is counted at a cold time; and that there is no estimate yet, and why, where a stage that builds has no recorded time. `ProjectRuns.stage_times(study)` reads a study's finished runs and its sweeps' points; the command line reads the members of the store's sweeps over the same base case and of the directory the plan is written to, and the base case's own runs in the store, or *run the study once* would be no remedy there. A run made again lands in its earlier run's folder and takes every stage from the store, so its record keeps, for each such stage, the time the record it writes over held for building it (`StageRecord.built_seconds`): a study or sweep run again keeps its basis. *Run the study once* is said only where no finished run is read | The phase entry, "from the project's run times"; WP8.28's `preflight` times one run the same way; the method decided by the plan, what it says ruled by the author (RUL-8.29-3; WB-145) |
| D8. The cluster script | `nanopnp sweep script PLAN --scheduler slurm` or `shell`, over a new module `sweep/cluster.py` that returns text alone. Slurm: a submission script that submits each wave as job arrays counted from 0, of at most `--array-size` tasks (1000, under Slurm's default limit), a larger wave as several, every array after the one before by `afterany`, so at most `--concurrency` points run at once throughout; then the collecting job, after the last array; the member job that every array element runs; and the collecting job's own script. Shell: one script that runs each wave in order through `nanopnp sweep run --wave`, `--workers` points at once, goes on after a wave that fails, collects, and exits with the last failure's code. Each names the plan and the store by absolute path and pins the three thread variables to one. `--time` and repeated `--directive` lines set the limits of the member job and of the collecting job alike, an unpassable value refused. `nanopnp sweep run` gains `--runs`, the folder a project keeps its runs in. Example 05's `render_slurm.py` is replaced by the command | Open decision 11 leaves the name to this plan; the shape is the guide's and example 05's, reviewed at REV-15; a plan names its base case by absolute path, so a script is written where it runs; without `--runs` a project's members land in `store/runs/`, which the project does not list; `sweep run --wave` runs a point whose worker was killed again, where `xargs` drops the rest of a wave when one member dies of a signal; a cluster that asks for an account refuses a job submitted without the directives; decided by the plan |
| D9. Sweep's form | *Combine rows as* gains *Sample* beside *Every combination* and *Stepped list*. In *Every combination* each axis's row chooses *Typed*, *Linear*, *Logarithmic* or *Symmetric* and lists the values the library expands; every axis shows and sets its origin, by value. In *Sample* each row is a range with its scale, and the mode holds the method, the count, the seed and *New seed*; a row whose values are not all numbers, a model or a word, cannot be sampled, so the change to *Sample* is refused naming it, and *Add axis* offers there only what takes a number. A recipe or a logarithmic scale that its row's values cannot give is refused at its field, in words, and the file is left as it was. A sweep file that does not load says why in the form. *Stepped list* gains *Import points…* with *Keep the file linked* (D5). *Plan* says how many points run at once here, naming the setting, and holds the estimate's sentence; each row of *Points* names the point it starts from, or *from scratch*. *Cluster script* writes D8's files into the sweep's folder and names them. Its digest is the author's verdict on the layout | The phase entry and ledger 4.5-7 to 4.5-10; WB-46's two modes; in the workbench the count at once is the setting *Solves at once*, not the file's `workers:`; every value shown is the library's (QR-13); decided by the plan |
| D10. The claims | A new VER-123, rows (a) to (m): the file's three forms, a sample's wave, the estimate, the script and a project's linked CSV in Tier 1's library tests, the form in Tier 1's side tests and the browser suite. VER-108 (g) is amended for the points' starts | A package claims its `VER-` in its own plan (the phase plan's *Verification*); criterion 18 is row (b); N1; decided by the plan |
| D11. Lanes | Serial. The candidate was lane A, items 1 to 3, and lane B, items 5 and 6, inside part 1 | 565 minutes serial against 485 in lanes: the 80 saved are under a quarter of the build, and both lanes would write §5.3.4, which point 2 of *Can it be split* gives to one. The review's fixes add about 120 minutes, 15 to lane A and 55 to lane B, and leave both reasons standing; ruled by the author (RUL-p722-1) and decided by the plan |

### Grounding

Verified at the plan's commit, on `04e2e55`, and the facts the review's fixes rest on, on `7965f62`.

**D2, D3, D5 (the file's new forms).**

- `sweep/document.py:Axis` holds `assignments`, or `path` with `values`, and `origin: int = 0`; its validator
  `_one_form_and_a_real_origin` refuses both forms or neither. It gains `generate`, `sample` and `csv`, exactly one
  of the five forms being written, and the default origin of D2 where `origin` is not in `model_fields_set`.
- A value that an `after` validator puts into the instance's `__dict__` leaves `model_fields_set` as it was
  (Pydantic 2, probed): `'origin' in axis.model_fields_set` stays the mark of a declared origin. `model_dump` with
  `exclude_defaults` then writes the default worked out, 3 of 7, and drops a declared 0, so no writer takes
  `origin` from the dump: `Axis.written()` gives an axis as a file writes it.
- `Axis.points()` expands the single-path form on every call, and `sweep/plan.py:build_plan` and
  `_wall_size_barriers` call it once per grid point. The new forms are expanded once, when the axis is validated,
  and held on the axis, in a new module `sweep/generate.py` that imports NumPy and SciPy inside its functions.
- `load_sweep(path)` reads the text and calls `loads_sweep(text, source=str(path))`, which knows no folder. A CSV is
  read beside the sweep file, so `loads_sweep` gains `beside: Path | None`, passed to the validation as its context;
  a text that names a relative CSV and has no `beside` is refused. `api/sweep.py:plan_sweep` writes one axis of
  values and is unchanged.
- The CSV is read when the axis is validated, so a CSV that is gone or refused fails `load_sweep`.
  `gui/web/study.py:axes` turns any such failure into no axis, `_plan` returns no refusal where `axes` is empty,
  the form then shows `No axis yet.`, and `gui/web/runs.py:_write_sweep` loads the standing file before each
  write, so no write of the form could repair it. `loads_sweep` and `load_sweep` gain `read_linked: bool = True`:
  with it false a `csv:` axis is checked in its form, holds its file's name and no points, and `build_plan`
  refuses the document, naming the axis.
- `SweepDocument.summary()` is the plan's `document`, which `SweepPlan.hash` covers and `document_record` writes
  under `sweep`. It gains an axis's `generate`, `sample` or `csv` (the file as written and its digest) only where the
  axis writes one, as `document_record` adds `crossing`: a plan of a file without them keeps its hash, and so its
  sweep's folder, `<name>-<hash>`.
- `sweep/collect.py:collect` writes the dataset's summary with `plan`, the plan's hash; it gains `sample`, the
  recorded samples, only where the plan holds one. `core/hashing.py:canonical` sorts a mapping's keys, so a plan read
  back would lose the ranges' order, which D3 makes part of the points: both records hold `ranges` as a list of
  `{path, min, max, scale}` in the file's order.
- `sweep/plan.py:_identify` refuses two points whose assignments are equal as numbers, which a rounded sample could
  give only by chance and a CSV by a repeated row; the refusal stands for both.
- `sweep/plan.py:_pairs` matches a bias with its exact negative among the resolved members.
- `sweep/plan.py:_check_axes` validates each value of `axis.points()` through `field_at(path).validate`, and its
  refusal names the axis and the value's place, so an expanded value is checked as a listed one is.
- A plan file holds every point's assignments, and `read_plan` and `SweepPlan.case` read no sweep file: a member
  runs with the CSV gone.
- SciPy 1.18.1 is locked. `qmc.LatinHypercube(d, *, scramble=True, rng=...)` and `qmc.Sobol(d, *, scramble=True,
  rng=...)` take `rng`; an engine given `rng=7` and one given `default_rng(7)` return equal points; `Sobol.random(6)`
  warns "The balance properties of Sobol' points require n to be a power of 2." and returns six points. Over 200
  seeds, 8 Sobol points held 4 in each half of each of three dimensions, and 7 Latin hypercube points one in each
  seventh.
- `gui/web/study.py:parsed` reads a typed value as YAML reads it, `1e-3` a number. It lives in `gui`, which `sweep`
  may not import, so its body moves to `sweep/generate.py:cell_value` and `parsed` calls it: a CSV's cell and a typed
  value are read by one rule.
- `api/project/models.py:ProjectModels._namings` finds the models a sweep names by `_sweep_names`, which reads the
  file's `values` and `assignments` as written. It would not see a model named in a linked CSV, so a model's users,
  its rename and its refusal to be deleted would miss it: D5 refuses that column. Imported rows are assignments, so
  they may name a model.
- `gui/workbench/history.py` tracks `sweeps/*.sweep.yaml` and no input but the project's own parameter sets, and
  `ProjectStudies.clone` copies the sweep file: a linked axis is undone and cloned with its file, and the CSV, an
  input, is left as it is.
- `api/project/inputs.py:ProjectInputs.linked` and `embed` walk `ProjectFolder.bodies()`, the items, and
  `api/project/transfer.py:_export_plan` gathers each item's linked inputs into the copy's `inputs/` through
  `_take`, while `_write_export` copies `sweeps/` whole. None reads a sweep file's `csv:`; each gains it, through
  `ProjectFolder.sweep_file(study)`. A CSV inside `inputs/` or `sweeps/` travels today, since every file of both is
  copied.
- `gui/workbench/follow.py:_read` stamps the project's own files alone, a file of `inputs/` under the kind `input`,
  whose topics in `TOPICS_OF` are `FILE_TOPICS` and Molecular's, not Study's; a CSV beside the sweep file or
  outside the project is not stamped. It gains the kind `points`, with Study's topic and `FILE_TOPICS`, for each
  CSV a sweep file names, stamped after the inputs so that it takes the path's place.

**D4 (a sample's starts).**

- `sweep/plan.py:_barriers` gives a flag per axis, and `_parent_of` and `_depth` pass over a flagged axis, so each
  of its values roots its own component at depth 0. A sampled axis is flagged there, whatever it varies.
- `sweep/plan.py:_warnings` words a flagged axis by the fields `_crossed` returns, which are none for a sample over
  values a warm start crosses: it gains a line of its own for a sampled axis, with the count of members that climb
  the full ladder.

**D6, D7 (the plan's lines and the estimate).**

- `cli/sweeping.py:_sweep` prints `plan`, `hash`, `points`, a line per wave, the warnings and the forecast, and its
  `--json` payload holds `points`, `waves`, `warnings` and `forecast`.
- `sweep/forecast.py:Forecast.points` holds each point's built stages in plan order, keyed against the store, so a
  point whose stages the store holds builds none.
- `io/runs.py:StageRecord` holds `name`, `seconds` and `cached`. `sweep/run.py:MemberResult.warm_start` holds
  `status`, `warm` or `cold` (`solve/state.py:WarmStart.summary`, `cold_start`), and `directory`, its run folder.
- `api/project/runs.py:ProjectRuns._finished(study)` gives the study's own runs and its sweeps' points that reached
  a solve, each with its member where it is a point; `stage_times` is written over it and takes `read`, as
  `sweep_points` does.
- `api/project/studies.py:ProjectStudies._timed` sums the stage seconds of the newest run that built every stage;
  it stays as *Before the run*'s number.
- `gui/web/study.py:planned` keeps a study's plan and forecast under the signature `_texts` gives, the texts of the
  sweep's file, the study's and its models'. A linked CSV's `stamp_of` joins that signature, or a changed CSV would
  leave the kept plan standing. The signature is read only when a page reads Study again, which `follow.py`'s new
  kind brings about.
- `io/store.py:Store.run_directory` names a run's folder by its case's name and digest, and
  `pipeline/run.py:RunResult.write` writes `run.json` over the one there, as §5.3.3's NOTE on the run record says:
  a run made again records every stage `cached`, with the seconds of the look-up. The stored artefacts hold no
  build time but the solve's ladder. `StageRecord` gains `built_seconds: float | None = None`, which `write`
  carries from the standing record; a record without the key reads as before, under the same schema identifier.
  `write_record`'s other callers, `api/project/runs.py:_redirect` and `transfer.py`'s export, copy a record whole.
- A member's `warm_start` is its solve artefact's own summary (`solve/stage.py`), so a point solved again from the
  store still says whether its solve was warm.
- The workbench runs `opened.settings.value("solves_at_once")` entries at once (`gui/workbench/opened.py`), and
  `gui/web/runs.py:write_sweep` keeps the file's `workers:`, which `nanopnp sweep run` alone reads.
- A plain store has no study, so the command line reads the member records (`sweep/collect.py:read_members`) of the
  folders under the store's `sweeps/` whose `plan.json` names the same base path, this sweep's own among them: after
  its first wave, a plan made again says what is left. With `--directory`, `cli/sweeping.py:_sweep` writes the plan
  and its members there and not under the store, as example 05 does with `phase1`, so that directory is read too,
  once where it is one of the store's.

**D8 (the script).**

- `examples/05-clya-reference/render_slurm.py:render` writes the submission script and `<stem>.member.sbatch`,
  each wave `--array=0-<size − 1>%<concurrency>` with `WAVE_FIRST` exported, chained by
  `--dependency=afterany`, and `directive` refuses a value `sbatch` would not read as written. It collects
  nothing, and its header relies on no wave of the reference sweep holding more than 174 points: Slurm refuses a
  task index at or above `MaxArraySize`, 1001 by default (`slurm.conf`), and D4 makes a sample one wave. Its
  README's `plan` block names the script; `validation/examples.py:EXPECTED_EXIT` expects 0 of a `plan` block, and
  `tests/tier2/examples/test_examples_05_clya_reference.py` runs the `run` block alone.
- `SweepPlan.waves()` gives each wave's half-open index range; `nanopnp sweep run PLAN --index N` exits with the
  member's own class, and `nanopnp sweep collect PLAN --csv` writes the dataset; `collect` takes `--store`.
- `nanopnp sweep run PLAN --wave K --workers N` runs one wave through `api/sweep.py:run_plan`, whose `_Workers`
  runs a point again alone where its worker was killed and records it failed where it is killed twice
  (`tests/tier1/api/test_killed_workers.py`); it writes the dataset and exits 0 once every member has ended. GNU
  `xargs` stops handing out its items when a child dies of a signal (the review's probe, findutils 4.9.0).
- `SweepPlan.document_record` writes `base.path` absolute, and `SweepPlan.base_case` refuses a base case that is
  not there.
- `cli/sweeping.py:_sweep` opens `Store(args.store)`; `io/store.py:Store` takes `runs=`, as
  `api/project/folder.py:ProjectFolder.store` and `gui/solver.py` pass it. `ProjectRuns.strays` names the runs a
  sweep left in `store/runs/`.

**D9 (the form).**

- `gui/web/study.py:sweep_rows` reads one axis of assignments as *Stepped list* and axes of `path` and `values` as
  *Every combination*, and returns None for any other form, which `suites/study.py:_Form._sweep` shows as
  `OTHER_FORM`. Until part 2 a file with a new form is shown so and runs.
- `gui/web/study.py:written_axes` builds the axes a mode writes, each by `Axis(...)` with no validation context,
  and keeps an origin while it fits; `gui/web/runs.py:write_sweep` dumps each axis with `exclude_none` and
  `exclude_defaults`, keeps the file's name and `workers`, and reads the text back before it writes. A linked axis
  named `../inputs/<name>` needs its folder, so `written_axes` takes `beside`, the sweeps folder, and builds that
  axis by `Axis.model_validate(..., context={"beside": beside})`; `write_sweep` writes each axis by
  `Axis.written()` and reads the standing file with `read_linked=False`.
- `gui/web/study.py:axis_paths` offers `models.<kind>`, each listed value and each variable, so a row's values can
  be file names, words or lists; `suites/study.py:_current` gives the study's value at a path.
- `suites/study.py:StudySide._axis`, `_mode`, `_add_axis` and `_remove_axis` are the form's writes, each through
  `_write_rows`; `_Held` holds what no file does, the mode of a sweep with no axis among it; `_Form._plan_lines`
  writes *Plan*'s lines, and `gui/web/study.py:point_rows` the *Points* table, whose columns are the point, its
  values, its wave, the stages it builds and its state.
- `gui/workbench/forms.py:FormField.kind` offers `number`, `text`, `choice`, `toggle` and `file`, a `file` field
  browsing the workbench's computer with `accepts` and `folder`, and a `TableRow` holds several fields: the form
  needs no new field kind.
- `gui/web/runs.py:queue_sweep` plans, writes the plan into the store's sweep folder and queues its points; the
  script is written into that folder by the same plan.

### Implementation details

**Item 1.** `sweep/generate.py` holds three strict models, `Linear` and `Log` (`start`, `stop`, `count` ≥ 2) and
`Symmetric` (`max` > 0, `count` ≥ 1, `zero: bool = False`), joined by the discriminator `kind`, and `steps(recipe)`:

- linear: `start + (stop − start)·i/(count − 1)`, each through `rounded(x, scale=max(|start|, |stop|))`; equal ends
  are refused;
- log: `start·(stop/start)^(i/(count − 1))`, each through `rounded(x, scale=|x|)`;
- symmetric: `p_k = rounded(max·k/count, scale=max)` for k from 1 to `count`; the values are `−p_count … −p_1`, then
  0 where `zero`, then `p_1 … p_count`;
- `rounded(x, scale)` is `round(x, 11 − floor(log10(scale))) + 0.0`, the sum turning −0.0 into 0.0.

`Axis` gains `generate`, `sample` and `csv: str | None`, and holds its expanded points in a private attribute that
`points()` returns. Its validator counts the forms written among `assignments`, `values`, `generate`, `sample` and
`csv`, requires one, requires `path` with `values` or `generate` and refuses it beside the others. Where
`generate` is written and `origin` is not, the origin is the index of the least `|value|`, the positive value of a
tie, put into the instance's `__dict__` so that `model_fields_set` does not gain it. `summary()` adds `generate`,
the recipe's dump. `Axis.written()` returns the axis as a file writes it: its name, the keys of the one form it
writes, and `origin` where it is in `model_fields_set` and either is not 0 or the axis writes `generate`.

**Item 2.** `Sample` holds `method`, `count` ≥ 1, `seed` ≥ 0 and `ranges`, at least one `Range` (`min` < `max`,
`scale`; `min` > 0 for `log`). `sampled(sample)` builds `qmc.LatinHypercube(d, rng=default_rng(seed))` or
`qmc.Sobol(d, scramble=True, rng=default_rng(seed))`, takes `random(count)` with SciPy's balance warning caught,
and maps column k to the k-th range: `rounded(min + u·(max − min), scale=max(|min|, |max|))`, or
`min·(max/min)^u` rounded to 12 figures of its own. Every value is a Python `float`. `_barriers` flags an axis whose
`sample` is set; `_warnings` gives such an axis its line where `_crossed` names no field, and a second line for a
Sobol count that is no power of two. `summary()` adds `sample`, and `collect` adds `sample`, a list of
`{axis, method, count, seed, ranges}`, where the plan's record holds one.

**Item 3.** `points_from_csv(path)` returns the assignments and `core.hashing.file_hash` of the file. It decodes
`utf-8-sig`, reads with `csv.reader`'s default dialect, takes the first row as the paths, skips a row whose cells are
all empty, and reads each cell by `cell_value`. `loads_sweep` passes
`context={"beside": beside, "read_linked": read_linked}`; the axis reads its CSV at `beside / csv`, or at `csv`
where it is absolute, and with `read_linked` false reads none, holds no points and sets `Axis.unread`, which
`build_plan` refuses, naming the axis and its file.
`summary()` adds `csv: {file, sha256}`. `SweepDocument.imported()` returns the document with each `csv` axis
written as `assignments`, its name and origin kept. `nanopnp sweep import DOCUMENT [--out FILE]` prints that
document as YAML, each axis by `Axis.written()`, or writes it to `FILE`, its `base:` renamed where `FILE` lies in
another folder; it never writes over `DOCUMENT`, and its help says that comments are not carried. `sweep/document.py:linked_files(path)` returns the CSVs a sweep file
names, each resolved beside it, from the file as written, so a mistake elsewhere in the file hides none.

**Item 5.** `sweep/estimate.py`:

```python
@dataclass(frozen=True)
class StageTimes:
    seconds: Mapping[str, tuple[float, ...]]  # by stage, each run that built it; the solve left out
    warm: tuple[float, ...]  # the solve, started from a neighbour
    cold: tuple[float, ...]  # the solve, from the full ladder
    runs: int  # the finished runs read, timed or not; `solves` is a property, the solves timed


@dataclass(frozen=True)
class Estimate:
    seconds: float | None  # the wall time; None where a stage is untimed
    longest_seconds: float | None  # the longest point
    workers: int
    solves: int
    runs: int  # which of the two sentences without a figure is said
    untimed: tuple[str, ...]
    cold_for_warm: bool  # a point with a parent was counted at a cold time
```

`io/runs.py:StageRecord` gains `built_seconds: float | None = None` and the property `took`: `seconds` where the
stage is not `cached`, else `built_seconds`. `io/runs.py:carried(record, standing)` returns the record with each
stage that is `cached` given the `took` of the standing record's stage of the same name and hash, None where
there is none or no record stands; `pipeline/run.py:RunResult.write` passes it `held_record(self.directory)`
before it writes. `ProjectStudies._timed` reads `took` too, so *Before
the run* and the estimate rest on the same times.

`times_of(pairs)` takes `(RunRecord, MemberResult | None)` pairs and keeps each stage whose `took` is not None; a
solve is warm where its member's `warm_start["status"]` is `warm`, else cold.
`estimate(plan, forecast, times, *, workers)` gives a point the sum of the medians of `forecast.points[index]`;
its solve takes the warm median where `point.parent` is not None and the cold one otherwise, each falling back to the other. Each wave's points go, in
plan order, to the worker free first, and the wave takes until its last point ends. `words(estimate, *, at, of)`
writes the sentence: `About 2 h 10 min at 4 solves at once, from 12 earlier solves of this study.`, with
` Points that start from a neighbour are counted as first runs, so it is likely less.` where `cold_for_warm`;
`Nothing is left to solve.` where no point builds; and, where `untimed`, `No estimate yet: run the study once.`
where `times.runs` is 0 and `No estimate yet: no run on record holds a time for the mesh.` otherwise, which a
study run again before this package can meet. A time reads `under 1 min`, whole minutes under an
hour, hours and tens of minutes under ten hours, and whole hours above. `store_times(folders, plan)` reads the
members of each folder whose plan names the same base path: the command line passes the folders under the store's
`sweeps/` and the directory the plan was written to, each once by its resolved path, and `runs=` the store's
`runs/`, of which it keeps the runs of the base case's own hash. The command line passes
`at="workers"` and `of="this base case"`, with `plan.workers or 1`, and prints a second line,
`the longest point takes about 9 min`, or, where no run was read, that `sweep run --wave 0` gives an estimate: a base
case that asks for a rectification is refused a run by itself. An estimate that rests on no timed solve, as where only
quantities are left to build, names the count of earlier runs instead.

**Item 6.** `sweep/cluster.py:slurm(plan, plan_file, *, store, runs, workdir, out, time, concurrency, array_size,
directives)` and `shell(plan, plan_file, *, store, runs, workdir, out, workers)` each return `{path: text}`, and the
command writes each with `newline="\n"`. Every path in a command is quoted by `shlex.quote`; a value of an `#SBATCH`
line passes the check of `render_slurm.py:directive`, moved here, which refuses what `sbatch` would not read as
written, a working directory with a space among it. The job's name is only a label, so what `sbatch` cannot read in the
sweep's name becomes a hyphen there and refuses nothing. A directive is given as `account=lab` or `--account=lab`, and
an option of the other scheduler is refused, as `sweep run --index` refuses what it does not read.

- **Slurm** gives three texts: `<out>`, `<stem>.member.sbatch` and `<stem>.collect.sbatch`. The member's is
  `render_slurm.py`'s, with each directive as an `#SBATCH` line and `--runs` in its command where given. The
  collecting job's holds the member's `#SBATCH` lines of `--chdir`, `--cpus-per-task`, `--time` and each
  directive, the job name `<name>-collect` and `--output=<logs>/%x-%j.out`, and runs
  `exec nanopnp sweep collect PLAN --store STORE --csv`. The submission script cuts each
  wave into arrays of at most `array_size` tasks, `--array=0-<tasks - 1>%<concurrency>` with `WAVE_FIRST` the
  array's first point index, and submits every array, in plan order, with `--dependency=afterany:$previous` on the
  one before; its last line submits the collecting script the same way.
- **Shell** sets `WORKERS=${WORKERS:-<workers>}` and `status=0`, pins `sweep/run.py:THREAD_VARIABLES`, and for each
  wave k runs `nanopnp sweep run PLAN --store STORE --wave k --workers "$WORKERS" || status=$?`, with `--runs` where
  given; it then runs `nanopnp sweep collect PLAN --store STORE --csv || status=$?` and ends `exit "$status"`. It
  sets no `-e` and holds no `xargs`.

Each text opens with a comment that the paths are this computer's. `--out` defaults to `submit.sh` or `run.sh`
beside the plan, `--time` to `02:00:00`, `--concurrency` to 64, `--array-size` to 1000, `--workers` to
`plan.workers or 1`, `--workdir` to the current directory; an `--array-size` under 1 is refused.

**Item 7.** A helper lists, for each study, the CSVs its sweep file's axes name, by `linked_files`, so a CSV that is
gone refuses no listing. `linked()` adds those outside `inputs/`; `embed(path)` copies one in and writes the
sweep's `csv:` as `../inputs/<name>`; `_export_plan` takes each through `_take`, and `_write_export` writes the
copied sweep file's `csv:` to match.

**Items 10 to 12.** `gui/web/study.py` gains `AxisRow` (`path`, `values`, `generate`, `range`, and `origin`, the
declared one or None) and `SweepRows` (`mode`, `rows`, `sample`, `linked`), which `sweep_rows` returns and
`written_axes` takes with `beside`, the sweeps folder; `SweepMode` gains `sampled`, titled *Sample*. The fields,
each written through `_write_rows`:

| Field | What it writes |
|---|---|
| `axis-form:<i>` | `typed`, `linear`, `log` or `symmetric`. A recipe starts from the row's values: the first and the last, their count, or the largest magnitude and half the count, at least 1; a row of one value v starts from 0.5·v and 1.5·v in order, −1 and 1 for zero, in 2. A row with a value that is no number, and `log` over a first or last value of zero or of unlike signs, are refused at the field in words (`Steps are made of numbers.`; `Logarithmic steps need two ends of one sign, neither 0.`), nothing written. *Typed* writes the expanded values |
| `axis-start:<i>`, `axis-stop:<i>`, `axis-count:<i>`, `axis-max:<i>`, `axis-zero:<i>` | The recipe's keys |
| `axis-origin:<i>` | `origin:`, a choice of the axis's values, written by `Axis.written()`, so index 0 of a recipe stands in the file. `written_axes` passes `origin` only where the file's axis declared it or this field set it; a later change of the recipe keeps a declared origin by its value where the new values hold it and drops it otherwise, back to D2's default |
| `range-min:<i>`, `range-max:<i>`, `range-scale:<i>` | A range of the sample. Entering *Sample*, a row's range is the least and the greatest of its values; of one value v, 0.5·v and 1.5·v in order, or −1 and 1 for zero. A number is an `int` or a `float` and no `bool`: where a row holds another value, `_mode` refuses *Sample*, naming the row (`A sample draws numbers between two ends. <label> takes other values, so remove its axis first.`), and in *Sample* `_add_axis` offers only the paths whose `_current` is a number and refuses another. `log` over a minimum of 0 or less, set by either field, is refused at that field (`A logarithmic range needs a minimum above 0.`), nothing written. Leaving it, *Stepped list* takes the sample's points and *Every combination* each range's two ends |
| `sample-method`, `sample-count`, `sample-seed`, the action `new-seed` | The sample's keys, at first `latin_hypercube`, 8 and 1; *New seed* adds 1 |
| `points-file`, `points-linked` | A CSV chosen on the workbench's computer, the browser opening in the project's `inputs/`. Linked, the axis is `csv:` with the path `ProjectInputs.add(path, link=True)` gives, or `../inputs/<name>` for a file inside `inputs/`, built by `written_axes` with `beside`; not linked, its rows as `assignments:` |
| the action `copy-points` | `SweepDocument.imported()` |
| `script-scheduler`, the action `write-script` | Plans as `queue_sweep` does and writes `cluster.slurm` or `cluster.shell` with the project's `store/` and `runs/`, the time twice the longest point's, counted from the full ladder and times *Threads per solve*, since a job has one thread, and the library's limit at least |

> **Outcome — a row's fields are named by their labels.** The forms of one table hold different fields, so no column
> can head them: the host's `FormTable` names a field that has no column by the field's own label, and its box by that
> label with the row's for a reader. An origin is kept by value on a typed axis too.

`points-linked` and `script-scheduler` are held in `_Held`. The glossary gains *origin*, *sample* and *seed*.

**Item 11, a CSV that does not read.** `gui/web/study.py:axes` reads the file again with `read_linked=False` where
the first read is refused, and `sweep_rows` takes what it gives. For a linked axis `SweepRows.linked` holds the file
as written, its columns and count, or `refusal`, the first read's words, where `Axis.unread`. The form then shows
the file's name and the refusal in the axis's row, holds *Copy into the sweep* and, through the plan's refusal,
*Run sweep*, and leaves *Import points…* and *Remove axis* to write; `_write_sweep` reads the standing file with
`read_linked=False`, and Overview's `_sweep_lines` names such an axis by its file. Where the file loads in neither
read, the form's note gives the loader's words in place of `No axis yet.`, and its fields are held.
`gui/web/study.py:linked_points(root)` returns `linked_files` of each sweep file under the project's `sweeps/`,
kept by a `Stamped`, so read once while the file stands; `follow.py:_read` stamps each under `points`, and
`_texts`' signature takes the stamps of the study's own.

> **Outcome — a CSV's refusal in its own words, and *Plan* never empty.** The marks' walk
> ([K1 to K4](../../design/audit/wp8.29-criteria.md)) found the loader's document head before the reason, and *Plan* an
> empty box where a sweep does not plan. `LinkedCsv.refusal` now holds the CSV's own refusal, and *Plan* says where the
> reason stands.

### Work items

- [x] 1. `sweep/generate.py`, `sweep/document.py`, `specification/05-software-design/03-4-sweeps.md`: generated
  steps, their rounding, their origin and `Axis.written` (D2); done when
  `tests/tier1/sweep/test_sweep_generate.py` and `tests/tier1/sweep/test_sweep_plan.py` pass. **Executor:** main
- [x] 2. `sweep/generate.py`, `sweep/document.py`, `sweep/plan.py`, `sweep/collect.py`, §5.3.4: the seeded sample,
  its one wave, its warnings and its record (D3, D4); done when `tests/tier1/sweep/test_sweep_generate.py`,
  `tests/tier1/sweep/test_sweep_plan.py` and `tests/tier1/sweep/test_sweep_cli.py` pass. **Executor:** main
- [x] 3. `sweep/generate.py`, `sweep/document.py`, `sweep/plan.py`, `gui/web/study.py` (`parsed`),
  `gui/web/runs.py` (the read-back's `beside`), `cli/sweeping.py`, §5.3.4: a CSV linked, read or left unread,
  imported, and `nanopnp sweep import` (D5); done when `tests/tier1/sweep/test_sweep_generate.py`,
  `tests/tier1/sweep/test_sweep_cli.py` and `tests/tier1/gui/test_gui_study_side.py` pass. **Executor:** main
- [x] 4. Compaction checkpoint. **Executor:** main
- [x] 5. `sweep/estimate.py`, `io/runs.py`, `pipeline/run.py`, `api/project/runs.py`, `api/project/studies.py`,
  `cli/sweeping.py`, §5.3.4, `specification/05-software-design/03-3-provenance-manifest.md` (the NOTE on the run
  record): the estimate, a study's stage times, the time a run made again keeps, and the plan's lines (D6, D7);
  done when `tests/tier1/sweep/test_sweep_estimate.py`, `tests/tier1/pipeline/test_run_record.py`,
  `tests/tier1/api/test_project_preflight.py` and `tests/tier1/sweep/test_sweep_cli.py` pass. **Executor:** main
- [x] 6. `sweep/cluster.py`, `cli/sweeping.py`, §5.3.4: the scripts, a large wave's arrays, the collecting job
  and `--runs` (D8); done when `tests/tier1/sweep/test_sweep_script.py` and
  `tests/tier1/sweep/test_sweep_cli.py` pass. **Executor:** main
- [x] 7. `api/project/inputs.py`, `api/project/transfer.py`,
  `specification/05-software-design/03-5-project-folder.md`: a sweep's linked CSV listed, embedded and exported
  (D5); done when `tests/tier1/api/test_project_copies.py` passes. **Executor:** main
- [x] 8. `examples/05-clya-reference/README.md`, `examples/05-clya-reference/render_slurm.py` (removed),
  `docs/guide/sweeps.md`: the example's `plan` block on the command, and the guide's sections on the three forms,
  the estimate and the script (D2 to D8); done when `tests/tier2/examples/test_examples_readmes.py` passes.
  **Executor:** main
- [x] 9. Close part 1 (D1); done when it lands and its pull request is open. **Executor:** main
- [x] 10. `gui/web/study.py`, `gui/web/runs.py`, `gui/web/glossary.py`, `gui/workbench/suites/study.py`,
  `docs/design/workbench.md`'s row of Sweep: an axis's form and origin, *Sample*, and what each refuses (D2, D9);
  done when `tests/tier1/gui/test_gui_study_side.py` and `tests/gui/suites/test_gui_study.py` pass.
  **Executor:** main
- [x] 11. `gui/web/study.py`, `gui/web/runs.py`, `gui/workbench/suites/study.py`, `gui/workbench/follow.py`,
  `docs/design/workbench.md`'s row of Sweep: *Import points…*, *Keep the file linked*, *Copy into the sweep*, a
  CSV that does not read, the kept plan's signature and the followed CSV (D5, D9); done when
  `tests/tier1/gui/test_gui_study_side.py`, `tests/tier1/gui/test_gui_follow.py` and
  `tests/gui/suites/test_gui_study.py` pass. **Executor:** main
- [x] 12. `gui/web/study.py`, `gui/workbench/suites/study.py`, `specification/07-verification/02-tier-1.md`
  (VER-108 (g)), `docs/design/workbench.md`'s row of Sweep: *Plan*'s count and estimate, *Points*' starts and
  *Cluster script* (D6 to D9); done when `tests/tier1/gui/test_gui_study_side.py` and
  `tests/gui/suites/test_gui_study.py` pass. **Executor:** main
- [x] 13. `tests/gui/suites/test_gui_study.py`, `tests/gui/gui_study.py`, `.claude/scripts/gui/study.states.json`:
  the form's browser tests and a kit state with the form in *Sample* (D9, D10); done when
  `tests/gui/suites/test_gui_study.py` passes. **Executor:** main
- [x] 14. Compaction checkpoint. **Executor:** main
- [x] 15. `docs/design/audit/wp8.29.json`, `docs/design/audit/wp8.29-criteria.md`, `audit-ledger.md`,
  `docs/guide/workbench.md`, `docs/guide/sweeps.md`, `changelog.d/wp8.29.md`: the marks K1 to K4 on Sweep by
  `render_workbench.py --kit`, the ledger's lines 4.5-7 to 4.5-10, the guide and the changelog, the run record's
  new key among its lines; done when the code and review say so. **Executor:** main
- [x] 16. The digest of Sweep, round 3 of `study` (`/np-gui publish`, then `collect`), its marks applied; done when
  the code and review say so. **Executor:** main
- [x] 17. This plan's Outcome and status, `current.md` and the hand-off; done when the land's push gate passes.
  **Executor:** main

### Verification

VER-123's row in §7.2 holds each claim whole, an assertion per point named there; the rows below point into it. The
library rows plan a case of one supplied mesh with no mesh check, each new file taking
`tests/tier1/sweep/test_sweep_plan.py`'s `BASE` by import and writing its sweep file beside it in `tmp_path`. The
server rows run through `test_gui_study_side.py`'s `Bench` on the state `solved`, and the browser row through
`test_gui_study.py`'s fixtures after `gui_study.reset_study`.

| Test file | Tier | Claim | Oracle |
|---|---|---|---|
| `tests/tier1/sweep/test_sweep_generate.py` | 1 | VER-123 (a), with item 1: the three kinds' values, the pairs, the origin, what `Axis.written` holds of a declared origin of 0 and of none, and each refusal | Hand values, exact: D2's rounding makes them so; a `SweepDocument` the test loads from text |
| `tests/tier1/sweep/test_sweep_generate.py` | 1 | VER-123 (b), with item 2, criterion 18: a sample planned twice is one plan; each range's parts hold their points; the recorded points of seed 7; the Sobol warning; the record in the plan and the dataset | The plan's hash; the stratification each method defines; values recorded in the test from SciPy 1.18.1, exact, a miss put to the author as a VER-62 miss is |
| `tests/tier1/sweep/test_sweep_generate.py`, `tests/tier1/sweep/test_sweep_plan.py` | 1 | VER-123 (c), with item 2: no parent and wave 0 for every sampled point, the chain of a crossed axis, the refusal of an origin; VER-36's tests unchanged | `Point.parent` and `Point.wave` |
| `tests/tier1/sweep/test_sweep_generate.py`, `tests/tier1/sweep/test_sweep_cli.py` | 1 | VER-123 (d), with item 3: a linked CSV's identities, record and digest, a member built without it, the five refusals, the read with `read_linked` false and its plan's refusal, `imported`, and `nanopnp sweep import` with a declared origin of 0 | The same rows written as assignments; a CSV the test writes in `tmp_path`, then removes |
| `tests/tier1/sweep/test_sweep_generate.py` | 1 | VER-123 (e), with items 1 to 3: an axis of today's two forms keeps its record's four keys | The key set |
| `tests/tier1/sweep/test_sweep_estimate.py` | 1 | VER-123 (f), with item 5: each rule of the estimate, each sentence, the two that say there is no estimate, and `store_times` over a plan's own directory | Hand values within 10⁻¹² relative, as criterion 18's exact reads; a `Forecast` and `StageTimes` the test writes, and members and run records it writes into a directory of `tmp_path` |
| `tests/tier1/api/test_project_preflight.py`, `tests/tier1/pipeline/test_run_record.py` | 1 | VER-123 (g), with item 5: a study's stage times before a run, after one, after two, and after the first made again, with `preflight`'s time; `carried` on a stage of another key and with no record standing | The run's own record, on the file's `tube` fixture, run twice at one bias; the record of `test_run_record.py`'s `walked` fixture and copies of it the test changes |
| `tests/tier1/sweep/test_sweep_script.py`, `tests/tier1/sweep/test_sweep_cli.py` | 1 | VER-123 (h), with items 5 and 6: each array's range and offset, a wave cut into arrays, the chain, the collecting job's script and its directives, the shell's waves each by `--wave`, with no `xargs` and its kept code, the bytes, the quoting in every command, the refusal, and the commands' smoke tests, the estimate under `--directory` among them | A plan of three waves from `SweepPlan.waves()`, cut at an array size of 2; `test_sweep_cli.py`'s `planned` fixture for the commands; `tests/tier1/api/test_killed_workers.py`, unchanged, for the dispatch a wave runs through |
| `tests/tier1/api/test_project_copies.py` | 1 | VER-123 (i), with item 7: a linked CSV listed, embedded and exported | The copy's sweep planned to the same identities |
| `tests/tier1/gui/test_gui_study_side.py`, `tests/tier1/gui/test_gui_follow.py` | 1 | VER-123 (j) to (l), with items 10 to 12: each write in the sweep's file, an origin of 0 read back, each refusal of *Sample* and of a recipe, a linked CSV in `inputs/` and outside, the linked axis whose CSV is removed and its repair, *Plan*'s and *Points*' texts, the kept plan made again, the followed CSV's topic, and the script's files | The file read by `load_sweep`; a CSV the test writes into the fixture project's `inputs/` and into `tmp_path`; `Follow.catch_up`'s topics after `os.utime` moves the CSV by 2 s; `words`, `estimate` and `stage_times`; `cluster.slurm` |
| `tests/gui/suites/test_gui_study.py` | browser | VER-123 (m), with item 13; VER-108 (g), amended with item 12: *Points* names each point's start | The page against the sweep's file and `build_plan` |
| `tests/tier2/examples/test_examples_readmes.py` | 2 | VER-46, with item 8: example 05's README leaves no command untagged | The README's blocks |

```bash
uv run pytest tests/tier1/sweep/test_sweep_generate.py tests/tier1/sweep/test_sweep_estimate.py \
  tests/tier1/sweep/test_sweep_script.py tests/tier1/sweep/test_sweep_plan.py tests/tier1/sweep/test_sweep_cli.py \
  tests/tier1/api/test_project_preflight.py tests/tier1/api/test_project_copies.py \
  tests/tier1/pipeline/test_run_record.py tests/tier1/gui/test_gui_study_side.py tests/tier1/gui/test_gui_follow.py
NANOPNP_REQUIRE_BROWSER=1 uv run pytest tests/gui/suites/test_gui_study.py
```

### Out of scope

- A sample's points started from their nearest solved neighbour, a range of times and a timing run: ruled out for
  now (RUL-8.29-1, RUL-8.29-3); the project's re-plan after Phase 8's close takes each if it is asked for.
- A plan carried to another computer, whose base path is absolute, and so a script written on a laptop for a
  cluster: the project's re-plan.
- Scripts for PBS, LSF or another scheduler, for which the shell script is the starting point; stage times taken
  apart by thread count; an optimised Latin hypercube and other sequences: the project's re-plan.
- The audit's chips for discrete values, which no line of the ledger holds: WP8.16's walk of the ledger.
- How fast *Points* draws a sample of thousands of points: WP8.15, which measures a sweep opened (REV-8.28-3).

### Open questions

None. The author confirmed the reach of RUL-8.29-2 on 23 December 2026, before the merge: both ways, everywhere
(RUL-8.29-4).
