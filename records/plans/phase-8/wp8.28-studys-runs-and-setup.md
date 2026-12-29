# WP8.28 — Study's runs and setup

**Status: delivered, 22 December 2026.** Written on 22 December 2026 by Fable 5.2 at high, for the package's signals: its
entry in the phase plan left four things open. One helper drafted and finished it, resumed with the author's answers;
the twelve findings of its fresh-context review are applied ([the report](../../code_reviews/wp8.28.md)).
Inherits the Phase 8 plan's criterion 14 and the work of [WP8.10](wp8.10-study-and-the-runs.md),
[WP8.21](wp8.21-the-shared-views-second-pass.md), [WP8.31](wp8.31-the-library-of-models.md) and
[WP8.32](wp8.32-the-project-tree-the-map-and-the-library.md).

**Built.** *Runs* filters its list, folds each sweep under one row, on disk or queued, and draws a long list in a
window (WB-98, WB-102); a sweep is cancelled as one and finished by two buttons (FR-27, WB-140); *Manifest* and
*Differences* stand behind *Convergence* (FR-25, WB-141); Study setup's outputs are checkboxes, *Before the run* stands
beside the study's column (WB-142), and the project map holds *Run all not run*. VER-121 (a) to (m) and VER-103 (z) and
(aa) hold in the files under *Verification*; VER-102 (o) and VER-108 (c) and (h) are amended; REV-8.10-5 and REV-8.28-1
are fixed. Live: `ProjectRuns.sweep_points`, `manifest_differences` and `ProjectStudies.preflight` are the one source of
those screens (QR-13); a table scene's `levels`, `opens`, `fold`, `pace_ms` and `fit`, a note's `quiet` and a `multi`
field's `columns`, plugin interface version 0; every shared table's columns are resized (WB-143). Evidence:
[the measures](../../design/audit/wp8.28.json), [the walk](../../design/audit/wp8.28-criteria.md) and
[the author's marks](../../design/reviews/2026-12-22-study.md).

> **Outcome — the author's marks moved three things the plan had drawn.** At the digest *Before the run* went from under
> the study's column to its right (RUL-8.28-4), a sweep's point is named by its place alone in *Runs* (RUL-8.28-5), and
> *Differences* fits its columns to its view, every shared table's columns being dragged as well (RUL-8.28-6), which the
> plan did not foresee and which added VER-103 (aa). A value's label above its box in a narrow pane fixed REV-8.28-1,
> a fault older than the package that its own measures found.

> **Outcome — the two reviews and CI changed what was built.** Reviewed on 23 December 2026, part 1
> ([the report](../../code_reviews/wp8.28-2.md)) had 5 findings fixed, among them a cancelled sweep writing over an
> earlier solve, and part 2 ([the report](../../code_reviews/wp8.28-3.md)) 9, among them a run refused only after its
> solve that *Before the run* called ready. The early run found VER-89 failing, and the push gate a race in the suite's
> `loadfile` scheduler, older than the package and fixed in it. Left open: REV-8.28-2 to REV-8.28-7.

Measured (claude/relaxed-ramanujan-8s7hcb-part2), against an estimate of about 3 sessions, 10 to 16 agent hours and
about 5 touches: 1 session, 16 sub-agents, 7.2 agent hours, 11 touches; claude-fable-5-2 0.25 M out, 52 M cached,
claude-opus-5-6 0.68 M out, 122 M cached, claude-sonnet-5-6 0.01 M out, 0 M cached. The log reaches `75149053`: part
2's review and the ship after it are not in it. Five build windows read over the 10,000-word limit, at most 20,739
words.

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.28 entry. `SPECIFICATION.md` governs;
every identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Study's list of runs stays usable when long: a box filters it, and it draws only the rows in
view. Each sweep is one row that counts its points by state and opens to show them, and sweeps are still listed after a
restart. A sweep is cancelled after one question, and two buttons finish it: Retry failed runs the points that
broke, and Run the rest those stopped or never run. Two new tabs behind the convergence plot show a run's manifest,
the record of what reproduces it, and what differs between two runs. In Study setup the outputs are checkboxes in
two columns, and a summary under the study's map says whether the study can run, what the run builds and reuses,
how long that took last time, which values the study sets itself, and its physics. The project map gains a button
that runs every study not yet run.

**Cost.** About 3 sessions, 10 to 16 agent hours, and about 5 more times you act: this plan's merge, two for the
digest, and two linked pull requests to merge. Nothing new is installed.

**What could go wrong.** A layout saved earlier gains two tabs in Runs. A retry runs the sweep as it was planned:
after its study changed, a retried point may be refused, as its row says. The summary's time is the last run's,
not a prediction. A very long sweep, opened, is read again as each point lands; the performance package measures
it.

**Your call.** Merge this plan's pull request to approve it, or name a decision to change. *Recommendation:*
merge; your choices are in.

## Execution brief

**Scope.** *Runs*: the list filtered, sorted and drawn in a window of rows; each sweep folded under one row and the
sweeps on disk listed after a restart (RUL-P8.4-16); an ended run's record kept while its file stands (REV-8.10-5);
a live run's views read at a set pace and the live regions quiet; a sweep cancelled and its unfinished points run
again; a run's manifest and two runs' differences. Study setup: *Outputs* as checkboxes and a summary before a run;
the project map's *Run all not run*. The ledger's lines 4.5-1 to 4.5-6 and 5-12 close here.

**Dependencies.** All merged: WP8.10's three areas of Runs, WP8.21's table, WP8.31's staleness and WP8.32's map.
WP8.29 builds on D4's read of a sweep's points and D11's read of the run to come.

**Requirements.** FR-25 (a manifest shown), FR-27 (a sweep cancelled), FR-31 and FR-32; QR-13 (the page computes
nothing), QR-16 (the live regions); WB-98, WB-102, WB-138, WB-140 to WB-143; RUL-8.10-6, RUL-8.10-7, RUL-P8.4-16,
RUL-P8.6-4, RUL-8.22-2, RUL-8.28-1 to RUL-8.28-6; REV-8.10-5. No open `OPN-` item lies in its area.

**The specification, amended by this plan's commit:** VER-121 defined, with its row in §7.2 and its lines in the
traceability matrix; WB-140 to WB-142 added to the design document; the rulings recorded
([RUL-8.28-1 to RUL-8.28-3](../../../specification/history/wp8.28-studys-runs-and-setup.md)); the phase plan's entry
rewritten. Each item below amends the clause of what it builds.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Delivery | A stack of two parts, bottom to top: part 1 (items 1 to 11: *Runs*, its list and its actions); part 2 (items 12 to 18: Study setup, the project map's button, the digest and the records) | Each half passes the gate alone and is read alone; ruled by the author (RUL-p986-1) |
| D2. Lanes | Serial: about 795 minutes, or 660 with the table's view (150) beside Study's server side (160), which saves 135, under a quarter of the serial time (199) | *Does it pay* fails on the quarter; ruled by the author (RUL-p722-1) and decided by the plan |
| D3. The fold, drawn | After the study's runs, a row per sweep, the newest first: "Sweep over Bias, 22 Dec 13:40", its *State* cell counting its points by state. Its button opens its points under it, each a row named by its place, "Point 1 of 5" (RUL-8.28-5), and shuts them. A sweep opens shut; its point's queue line opens it and picks the point. The server holds which sweeps are open, by project and study, and sends no point of a shut sweep. A sweep's row is picked like a run's, the form then showing the sweep. A point picked stays the pick while its sweep is shut: the form and the views keep it, and *Runs* marks its sweep's row. The header *The sweep's points* leaves | RUL-P8.4-16 settles the fold and leaves its drawing to this plan; a shut sweep costs one row, whatever its size; decided by the plan |
| D4. A sweep and its points, from disk | A sweep is its folder under `sweeps/`, whether the queue holds its points or a restart forgot them. The library reads its points, `Project.runs.sweep_points(sweep)`. A point's row takes the queue's last entry for that folder and index, else the member read from disk; its key, `point:<folder>:<index>`, is the same before and after a restart | RUL-P8.4-16; one read serves the workbench, Python and WP8.29 (QR-13); decided by the plan |
| D5. The table: rows under rows, drawn in a window | `views:table` takes a level and an open mark per row, a parent's button writing its fold to the server; above 200 rows shown it draws the rows near the visible ones alone, each on one line, the rest kept as data. The sort orders each parent's rows among themselves, the filter keeps a parent while one of its rows stands, and the copy, the arrows and the pick act on every row. *Runs* gains the filter box | The phase entry's "filtered, sorted and virtualised"; every table gains the window and no library is added (CON-09); decided by the plan |
| D6. A record read once per change | The workbench keeps each run record it read by its file's stamp (time, size and inode), at most 4,096, and each sweep's points by its files' stamps. The list, the form, the tree's state, *Convergence* and *Rungs* read a record through them alone, and so does the listing an out-of-date answer makes; `Outdated` still reads a run's own files once for each answer, which it keeps by its signature | REV-8.10-5's recommendation, which moves no ruling; decided by the plan |
| D7. A live run's reads paced, its live regions quiet | A scene may name a pace: its view reads again on a topic at most once per pace, the last read never dropped. Runs' three views take 500 ms. The picked run's progress and Newton headline stand in a note the pane does not read aloud; its name and state are still said, and a picked sweep's counts are as quiet. The queue's spoken line says "Queue running" while an entry waits or runs, and the counts once none does | The ledger's line 4.5-4; a sweep of 100 points otherwise speaks 200 times (QR-16; WCAG 2.2 4.1.3); decided by the plan |
| D8. A sweep's three actions | On the picked sweep's form: *Cancel sweep…* asks, then stops every waiting and running point of that sweep, solved points keeping their results. *Retry failed* queues the points that broke off or were refused, and no other. *Run the rest* queues those stopped, never run or unread. Each names its count, runs its points in wave order, and works on a sweep in the queue or on disk | Asked which points each button takes, the author chose two retry buttons, against the recommended one; the question before follows RUL-8.22-2; ruled by the author (RUL-8.28-1; WB-140) |
| D9. The manifest and the differences | Two tabs behind *Convergence*. *Manifest* lists the picked run's manifest under a header per group, the switches away from the validated default first. *Diff with* in the form takes a second run or point, *Diff two runs* brings *Differences* forward, and it lists each case value, manifest value and number that differs, side by side: a number equal in both runs is left out, and one that a single run records is not compared, as a note then says. Nothing is written to the project | Asked where both stand, the author chose the tabs, as recommended; ruled by the author (RUL-8.28-2; WB-141) |
| D10. *Outputs* as checkboxes | One multiple choice, a checkbox per output, in two columns where it offers more than five and its pane is wide enough; the field keeps the id `outputs`, which the map's output buttons focus. It is served the known words alone, so a word the study's file misnames goes at the first tick, as it does today | The phase entry (ledger 4.5-6); the host already draws the kind; decided by the plan |
| D11. The summary before a run | At the right of the study's column, or under it in a view narrower than 660 px (RUL-8.28-4), *Before the run*: whether the study can run, with the refusal and a link where it cannot; the stages the run builds and those it reuses; what the newest run that built them all took; the values the study sets itself, each a link; its outputs and threads; and the physics *Overview* lists, with each correction's model and parts, or *off*. The library answers the build, the reuse, the time and the values, `Project.studies.preflight(name)`; a refusal that call raises is the verdict | Asked what the summary holds, the author chose it with the physics repeated, against the shorter recommended one; ruled by the author (RUL-8.28-3; WB-142) |
| D12. The claims | A new VER-121, rows (a) to (m): the library's and the server's in Tier 1, the screens' in the browser suite. VER-103 gains (z), the table's rows under rows, its window and the pace; VER-102 (o) is amended for a quiet note, VER-108 (c) for *Outputs* and VER-108 (h) for the sweep's row | A package claims its `VER-` in its own plan (the phase plan's *Verification*); decided by the plan |
| D13. *Run all not run* | A button beside *New study* on the project map queues a run of each study that has no run record and no run of its own waiting or running, and that no check refuses; it is held with its reason where there is none | WP8.32 left it to this package, its ruling record telling the author so; board B draws it; decided by the plan |

D3's drawing, at 1440 px, the second sweep shut:

```text
Run                                  State                          Bias      Current    Conductance
Run 3, 22 Dec 14:03                  solved                         100 mV    1.21 nA    12.1 nS
Run 2, 21 Dec 09:02                  solved ↻                       50 mV     0.61 nA    12.2 nS
▾ Sweep over Bias, 22 Dec 13:40      3 solved, 1 failed, 1 waiting
    Point 1 of 5                     solved                         −100 mV   −1.02 nA   10.2 nS
    Point 3 of 5                     failed
    Point 5 of 5                     waiting
▸ Sweep over Bias, 21 Dec 09:12      5 solved
```

### Grounding

Checked at `7ecda2a`.

**D3, the fold.**

- `gui/workbench/suites/study.py:StudySide.runs` builds *Runs* with `scenes.table` from `StudySide.rows`, which is
  `listed_runs` then `listed_points`, the points under the group `POINTS_GROUP`. The change lists, after the study's
  runs, a row per sweep with the key `sweep:<folder name>`, then the points of each open sweep at level 1;
  `POINTS_GROUP` leaves.
- `StudySide.held` returns a `_Held` per project and study, whose `picked` every tab shares and a restart forgets.
  It gains `opened`, the folder names of the sweeps shown open, and `other`, D9's second run. A new write `fold`
  (`root`, `study`, `key`, `open`) joins `StudySide.writes`, and names `TOPIC`.
- `StudySide.shown(entry=)` sets `picked` to `entry:<n>` when a queue line shows Runs; the change also opens that
  entry's sweep. `StudySide.pick` refuses a key that starts with neither `entry:` nor `record:`; it takes `sweep:`
  and `point:` as well. `StudySide.picked` resolves `entry:<n>` through `Listed.number` and `Listed.earlier` and falls
  back to the first row; a point's entry resolves to its `point:` row. It looks among the rows sent, so the change
  resolves a point's key against its sweep's points, open or shut.
- `_Form._runs` writes the picked run's lines and `_convergence` the words where no run is drawn. A picked sweep
  takes lines of its own and D8's actions, and *Convergence* and *Rungs* say to open the sweep and pick a point.
- `StudySide.states` and `_Form._runs_note` read `listed_runs(...)[:1]`: the tree's row keeps the newest of the
  study's own runs, as RUL-8.10-7 has it, and neither changes.
- `gui/web/runs.py:sweep_label` gives a point's label, which stands. A sweep's name is written from its plan's
  `document["axes"]`, each axis by `axis_paths(model)`'s label where it varies one path, else by its `name`.

**D4, a sweep from disk.**

- `api/project/runs.py:ProjectRuns.sweeps(study)` returns each folder under `sweeps/` that holds `plan.json` and
  varies the study. `ProjectRuns._points` reads a sweep's members with `sweep/collect.py:read_members`, which raises
  `SweepCollectionError` on one unreadable file; `ProjectRuns.member(sweep, directory)` resolves a member's run
  folder. The change adds `ProjectRuns.sweep_points(sweep)`, which reads `plan.json` with `sweep/plan.py:read_plan`
  and each `members/<index:06d>.json` alone, so that one unreadable file is that point's `unread` and no refusal.
- `sweep/run.py:MemberResult` holds `status` (`ok`, `failed` or `cancelled`), `exit_class`, `error`, `quantities`,
  `directory` and `seconds`. `api/sweep.py:run_point` writes it into the sweep's `members/`, and
  `gui/solver.py:_member` calls it with the plan file's folder, so a point the workbench ran leaves its member file.
  A point dropped while it waited leaves none.
- `gui/web/queue.py:Entry` holds `point` and `study`, and neither the sweep nor the index.
  `gui/web/runs.py:queue_sweep` holds the sweep's folder and its plan file in its closure, and its inner `member`
  makes each entry. The change adds `Entry.sweep`, the folder's name, and `Entry.index`.
- One plan run twice writes one folder (`io/store.py:Store.sweep_directory` keys it by the plan's name and hash), so
  a point's row takes the last entry of the queue for its folder and index. `run_point` writes a member as `failed`
  or `cancelled`, and nothing where its process is ended or its entry dropped (`Queue.drop`), so a member file that
  says `ok` beside an entry that ended otherwise is an earlier solve's.
- `gui/web/study.py:listed_points` lists the queue's point entries alone; `listed_sweeps(model, queue)` replaces it.
- `ProjectRuns.staleness` finds a sweep's point through `_listed_by`, so `gui/workbench/outdated.py:Outdated.of`
  already answers for a point's run folder. `StudySide.stale` maps each run folder to one row key, and two sweeps
  that share a point share its run folder, which the store names from the point's case; the change maps a folder
  to every row key that holds it.
- `core/public.py:PUBLIC` lists each public name with its module, `Staleness` among them; `SweepPoint` and D11's
  `Preflight` join it.

**D5, the table.**

- `web/plugins/views/table/view.ts:drawn` builds a `tr` for every row at each read, and `mount`'s source callback
  replaces the body's children. `order`, `keep` and `fold` sort, filter and fold by moving and hiding those rows; a
  group's fold is held per tab in `workbench.state` under `table-folds:<view>`. The change keeps the rows as data and
  draws from them; a group's fold stays the tab's.
- `gui/workbench/scenes.py:table` and `TableScene` take `groups`, `keys`, `values`, `tips` and `outdated`, each one
  entry per row, checked against the rows' count; `web/src/scenes.d.ts:TableScene` mirrors them.
- `StudySide.case` passes `filter=True`; `StudySide.runs` passes none.
- The table's tests are VER-103's, in `tests/gui/views/test_gui_views_others.py`, over the gallery, the fixture
  plugin in `.claude/scripts/gui/gallery/` whose reads build each scene, and in `tests/tier1/gui/test_gui_scenes.py`.

**D6, the records.**

- `suites/study.py:_run_cells` reads a row's record three times: `run_state` calls `reached`, `_run_cells` calls
  `reached` again, and `record_quantities` calls `io/runs.py:held_record`, each a read and a validation of
  `run.json`. `ProjectRuns.of`, which `listed_runs` calls, reads each of the study's records once more.
- *Runs* listens on `LIST_TOPICS`, which holds `frame:queue`; `gui/workbench/opened.py:pump` publishes it whenever
  `Queue.moved` changed, each `PUMP_S` of 0.25 s at most.
- `gui/web/study.py:QueuePlaces` keeps a study's places by `_runs_seen`, each record folder's name and `run.json`
  time: a scan and a stat, no read. The cache follows it.
- `gui/web/runs.py:recorded_convergence` calls `read_record` for *Convergence*, *Rungs* and the form, and
  `ProjectRuns.member` calls `held_record` for a member whose folder is absolute.
- `Outdated.of` keeps each answer by a signature of the project's files and the run's `run.json`. One answer calls
  `ProjectRuns.staleness`, whose `_listed_by` reads every record of each study through `of` and each member's through
  `_points`, before `pipeline/run.py:read_run` reads the run's own record, manifest and case.

**D7, the pace and the live regions.**

- `web/plugins/views/source.ts:Source` reads again on each of its scene's topics, one read in flight and the newest
  waiting, with no least interval. *Convergence* and *Rungs* listen on `RUN_TOPICS`, which holds `frame:queue` and
  `RUN_TOPIC`; `StudySide._follow` names the latter each `POLL_S` of 0.5 s where the followed run moved.
- `web/src/frame/Properties.tsx:useNotesSaid` says each note a form's new read changed, in the pane's
  `role="status"` line, which VER-102 (o) holds on the fixture plugin `panes` of `tests/gui/gui_frame.py`.
  `tests/gui/frame/test_gui_plugins.py` holds `examples/plugin/src/workbench-api.d.ts` to the bytes of the
  workbench's own. `_Form._runs` puts the run's progress line and `convergence.headline`, which change at each
  Newton step, in the note `picked`.
- `web/src/frame/BottomPanel.tsx` says `QueueSummary`, the queue's counts by state, in a `role="status"` line, which
  changes at each point's start and end.

**D8, a sweep's actions.**

- `Queue.drop` ends a waiting entry and asks a running one to stop; `Queue.retry` takes an entry's `again` once,
  and the queue's line offers *Retry* while an entry holds one, whatever a later entry did for the same point.
  A point's `again` is `member(index, ())`, and `queue_sweep`'s `gather` collects once every entry of its closure
  ended. After a restart no closure stands, so a new `gui/web/runs.py:queue_points` queues chosen indices of a
  sweep's folder from its `plan.json`, and `queue_sweep` is written over it.
- `api/sweep.py:_parent_artefact` returns no artefact where the parent holds no converged state, and the point then
  starts cold: a point retried alone does not fail for its parent.
- `forms.py:Action.confirm` asks in the host's dialog, and the user's setting `confirm` turns such questions off.

**D9, the manifest and the differences.**

- `io/manifest.py:read` parses a run folder's `manifest.json`; its document holds `schema`, `created_at`, `hash`,
  `case` and the eight groups of `GROUPS`, `DEVIATIONS_GROUP` the switches away from the validated default.
- `api/results.py:differences` and `quantity_differences` compare two runs' cases and numbers, and Analysis alone
  calls them. `differences` returns the paths that differ; `quantity_differences` returns every number both runs
  record, equal ones too, and leaves out one that a single run records. Nothing compares two manifests;
  `manifest_differences` joins them.
- `web/plugins/study/index.ts:VIEWS.runs` names Runs' three views. `web/src/workbench-api.d.ts:ViewRef.beside` takes
  `tab`, which opens a view as a tab of the area of the view named before it; the plugin's own `Opened.beside` types
  `right` and `down` alone. `workbench.views.open(kind, subject)` shows a view that is open.

**D10, the outputs.**

- `_Form._outputs` draws a `FormTable` whose rows are toggles (`TableRow.pressed`), each with the action
  `output:<word>`, which `StudySide._output` takes. `forms.py:FormField` has the kind `multi`, which
  `web/src/frame/Form.tsx:MultiControl` draws as a group of checkboxes and `frame.css`'s `.np-Multi` stands in one
  column; no form of the workbench uses it yet. `_output` writes the known words alone, so a word the study's file
  misnames goes as any output is pressed, and `MultiControl` sends back the whole list it was served. Where
  `_outputs_of` is None, the study forming no case and its file listing no outputs, the table says so and has no row.
- `StudySide._write` routes a field's id, and takes one without a dot only where the study's file writes it
  (`own_path`), so `outputs` needs a branch of its own.
- `gui/web/map.py:ProjectMap._setup` gives each output a `MapTool` whose `field` is `outputs`.

**D11 and D13, the map.**

- `StudySide.map` returns a `MapScene`, and `web/plugins/study/map.ts:mountMap` draws its cells in one grid; with a
  study it draws that study's column alone, the area under it empty. With none it draws *New study* in its head,
  and a *Runs* cell whose state is `empty` draws *Run*, held by `MapCell.held`. That state is `empty` while neither
  a record nor a run of the queue is listed (`run_state`), whereas `StudySide.map` finds a study not run by
  `StudyRow.runs`, the count of its records.
- `gui/web/blocked.py:study_blocked` gives the refusal in plain words with its field: it resolves the case and
  looks for its input files. `pipeline/run.py:keyed_walk` keys each stage of a resolved case against the store and
  runs none, an `Identity` saying whether a walk builds it, and a stage's key may refuse besides;
  `sweep/forecast.py:forecast` calls it per point, and `_plan` words what it raises (`REFUSED`) as the plan's
  refusal. `io/runs.py:StageRecord` holds a stage's `seconds` and `cached`.
- `api/project/studies.py:ProjectStudies.values` lists a study's values, `StudyValue.study` its own where it sets
  one. `gui/web/study.py:physics_rows` gives *Overview*'s physics, the paths of `PHYSICS_SHOWN`, which hold no
  correction; `gui/web/physics.py:corrections_in_force` words the corrections a resolved case applies. The threads
  are the workbench's setting `threads_per_solve`.
- `gui/web/study.py:planned` keeps a sweep's plan by `_texts(model)`, the texts of the study's files, and the count
  of ended entries, and `StudySide.shown` drops it through `forget`. Neither sees the store cleaned or an input
  file changed: `gui/workbench/frame.py:clean_store` names `frame:log` and `frame:store`, which `MAP_TOPICS` does
  not hold, and `_texts` reads no file that `io/case_paths.py:input_paths` names.

**The tests.** `tests/gui/suites/test_gui_study.py` takes the state `solved`, a study solved once and swept over two
biases, through its fixtures `solved`, `shown` and `alone`, with `tests/gui/gui_study.py`'s helpers and
`gui_server.reset` and `until`. `tests/tier1/gui/test_gui_study_side.py` drives `StudySide` over the same state
through its `Bench`, whose `entry` makes a queue's entry of any state. `tests/tier1/api/test_project_stale.py` shows
how a library test builds and solves the charged tube with Poisson's model alone. `solved` holds a sweep on disk, so
*Runs* gains its row there: the tests of VER-108 (h) and (k) wait for one row per record, and that of (i) counts the
rows. `tests/gui/gui_study.py:VIEWS` names Runs' three views, which six tests unpack.

### Implementation details

**Item 1.** In `api/project/runs.py`:

```python
PointStatus = Literal["ok", "failed", "cancelled", "unread", "not_run"]


@dataclass(frozen=True)
class SweepPoint:
    index: int
    point_id: str
    assignments: Mapping[str, FieldValue]
    wave: int
    status: PointStatus
    refused: bool  # a failed member whose exit class is EXIT_CASE or EXIT_GATE
    error: str | None
    run: Path | None  # ProjectRuns.member(sweep, member.directory)
    quantities: Mapping[str, Canonicalisable] | None
    seconds: float | None
```

`sweep_points(sweep, *, read=held_record)` returns one per point of the plan, in index order, and raises
`SweepPlanError` where `plan.json` does not read; `read` is the reader of a folder's record, which `member` takes
too. `api/results.py:manifest_differences(first, second)` returns `(path, first's, second's)` for each path
under the eight `GROUPS` at which the two manifests differ, sorted, by `_flat`; it joins `__all__`.

**Item 2.** `TableScene` gains `levels: list[int] | None` (0, or 1 for a row under the nearest level-0 row before
it), `opens: list[bool | None] | None` (None for a row with no button) and `pace_ms: int | None`; `TableWrites`
gains `fold`. `scenes.table` checks each length, that a level-1 row follows a row, and that a row with an open mark
has a key and the scene a `fold`. `PlotScene` and `scenes.plot` gain `pace_ms`. `FormNote` gains `quiet: bool`.

**Item 3.** The table keeps its rows as data and draws from them. A parent's first cell holds a button with
`aria-expanded` whose name is the row's head; pressed, or Right and Left on the focused row, it sends
`{...context, key, open}` to `writes.fold`. A level-1 row's first cell is set in. Above `WINDOW_ROWS = 200` rows
shown, the body holds the rows within 30 of the visible ones and a spacer row above and below, the row height taken
from the first row drawn, every cell on one line with its whole text as its title; the table carries
`aria-rowcount` and each row `aria-rowindex`. The arrows, Home and End move through the rows shown, scrolling the
target into the window before it takes the focus. `probe()` gains `drawn`, the rows in the page. `Source` reads
`pace_ms` beside the scene's topics: a read a topic asks for starts no sooner than the pace after the last one
started, by one timer that `dispose` clears; the view's own `read()` goes at once. The gallery gains three reads:
a table with rows under rows, one of 1,000 rows and one with a pace.

**Item 6.** In `gui/web/study.py`, `Stamped` keeps what a reader made of a file by `(st_mtime_ns, st_size, st_ino)`,
dropping the oldest above 4,096; `record_of(directory)` reads `run.json` through it. `reached`, `charge_record`
and `record_quantities` call it, as do `suites/study.py`'s two calls of `held_record`, and `replayed` hands its
record to `recorded_convergence`, which gains `record`. `ProjectRuns.of`, `newest_first` and `staleness` take
`read=held_record` as item 1's two calls do, and `staleness` gives it to `_listed_by`'s `of` and to `_points`'
`member`. `listed_runs`, `StudyModel.records`, `listed_sweeps` and `Outdated._read` pass `record_of`. A sweep's
points are kept by the stamps of its `plan.json` and of each member file.

**Item 7.** `listed_sweeps` returns, the newest first, each folder of `ProjectRuns.sweeps` with its name, its time
(the newest of its entries' `queued`, else of its member files, else `plan.json`'s) and its points. A point is a
`Listed` with its `entry`, its `record` (the point's `run`) and the new `sweep` and `index`, which give its key. Its
state is its entry's word while the entry has not ended. After that, and with no entry, a member that says `ok` is
*solved* however the entry ended, since that file is then an earlier solve's and its results stand (RUL-8.28-1).
Any other point takes its entry's word where the entry ended other than done, else *blocked* for a failed member
that is `refused`, *failed*, *stopped* for `cancelled`, *not run* and *no record* for `unread`. Its numbers are
its member's. A sweep's *State* counts those words in the order solved, blocked, failed, stopped,
running, waiting, not run, no record. A sweep whose plan does not read is one row, its state *unreadable*, its tip
the refusal. `queue_points(queue, project, study, sweep, indices, *, threads)` queues the indices by wave, each
after the entries of earlier waves that have not ended, sets `point`, `sweep` and `index`, and collects once all it queued
ended; an entry's `again` queues its index alone. Queuing a point sets `again` to None on every earlier entry of
its folder and index, so that one point is retried from its newest entry alone. The picked run's note splits:
`picked`, its name, identifier and state, and `progress`, quiet, the rest. `StudySide.picked` resolves a `point:`
key, and a point's `entry:` key, against every sweep's points; while that sweep is shut, *Runs* sends the sweep's
key as the picked one. `StudySide.stale` maps a run folder to every row key that holds it. VER-108 (h) is amended:
*Runs* holds a row per run record and, after them, a row per sweep. The tests of VER-108 (h), (i) and (k), and
each test of `test_gui_study_side.py` that counts *Runs*' rows on `solved`, count the runs' rows by their keys.

**Item 8.** A picked sweep's form says its name in the note `picked` and, in a quiet note, its points' count and
states, its folder and whether its dataset is collected (`DATASET_FILENAME`). Its actions carry the folder:
`cancel-sweep:<folder>`, shown while a point waits or runs, with `confirm` "Cancel this sweep? 12 waiting points
are dropped and 2 running ones stopped. Solved points keep their results."; `retry-failed:<folder>`, "Retry failed
(2 points)", held with "No point failed."; and `run-rest:<folder>`, "Run the rest (12 points)", held with "No
point is left to run.". A point whose entry has not ended is in neither count, nor is one whose member says `ok`.
A refusal of `queue_points` is said with the paths relative to the project.

**Item 9.** `VIEWS.runs` becomes *Convergence*, *Manifest* and *Differences* (both `views:table`, `beside: "tab"`),
*Runs*, *Rungs*. `StudySide.manifest` draws columns *Entry* and *Value*, a group per manifest group under its
title, *Away from the validated default* first, each value by `text_of`, with the filter; where no run with a
manifest is picked, one note. The form's *Picked run* gains the choice *Diff with*, with `search`, of every other
run and point that holds a record, and the action *Diff two runs*, the command `study:show-differences`, held until
one is chosen. `StudySide.differences` draws columns *Value* and the two runs' names under the groups *Case*,
*Manifest* and *Numbers*, a value as `Look.text` gives it where its path has a unit. *Numbers* holds the rows of
`quantity_differences` whose two values are not equal. Where the two records do not hold the same keys, a note
says "A number that only one of the two runs records is not compared."; where no row stands, one sentence says
that nothing differs. `tests/gui/gui_study.py:VIEWS` gains the two views, and the six tests that unpack Runs'
views take five.

**Item 12.** `FormField` gains `columns`, 1 or 2, for `multi` alone; `.np-Multi[data-columns="2"]` is a grid of two
columns where its pane is at least 280 px wide. `_Form._outputs` returns the field `outputs`, its value the words
of `_outputs_of` that `options_at("outputs")` holds, in that order, so the page never sends back a word the file
misnames. Where `_outputs_of` is None, the field is held with the sentence the table's `empty` says today, no box
ticked. `_write` takes the field: each word checked against `options_at`, written in that order. The action
`output:` and `_output` leave.

**Item 13.** In `api/project/studies.py`:

```python
@dataclass(frozen=True)
class Preflight:
    builds: tuple[str, ...]  # the stages a run would build, in walk order
    reuses: tuple[str, ...]  # those the store holds
    timed: tuple[float, Path] | None  # the seconds those built stages took, and the run
    own: tuple[str, ...]  # the case paths the study sets itself
    outputs: tuple[str, ...]
```

`preflight` resolves the study's case as a run does, keys it with `keyed_walk` and raises what a run's refusal
raises. `timed` is from the newest of the study's runs whose record holds every stage of `builds` not `cached`.

**Item 14.** `MapScene` gains `before`, None with no study: a title, a verdict with its tone and its link, lines, the
links of the study's own values, and the physics rows; and `unrun`, how many studies *Run all not run* would start.
`mountMap` draws `before` in a section under the grid, each link an ordinary tab stop that calls `show`. The map asks
`preflight` only where `study_blocked` passes; a refusal it raises (`REFUSED`) is the verdict, worded as `_plan` words
a sweep's, with no stage and no link. The summary is kept by `_texts(model)`, the size and time of each file
`input_paths` names for the study's case, the times of its runs' records, the count of ended entries and the new
`Opened.cleaned`, which `clean_store` counts up; `forget` drops it, and `MAP_TOPICS` gains `frame:store` and
`analysis:results`, which the server's follower names for a run made elsewhere. The write `run-unrun` (`root`) queues,
in the project's order, each study that has no record and no counted entry that has not ended, and that neither
`study_blocked` nor `preflight` refuses; `unrun` counts the same studies.

| Part | Items | Its pull request |
|---|---|---|
| 1 | 1 to 11 | `feat: WP8.28 — Study's runs and setup (part 1 of 2)` |
| 2 | 12 to 18 | `feat: WP8.28 — Study's runs and setup (part 2 of 2)` |

### Work items

- [x] 1. `api/project/runs.py`, `api/results.py`, `core/public.py`: `sweep_points`, `SweepPoint` and
  `manifest_differences` (D4, D9); done when `tests/tier1/api/test_project_sweep_points.py` and
  `tests/tier1/api/test_results_manifests.py` pass. **Executor:** main
- [x] 2. `gui/workbench/scenes.py`, `gui/workbench/forms.py`, `web/src/scenes.d.ts`, `web/src/workbench-api.d.ts`
  and its copy `examples/plugin/src/workbench-api.d.ts`, `docs/guide/plugins.md`: the table's levels, open marks
  and fold, a scene's pace and a quiet note (D5, D7); done when `tests/tier1/gui/test_gui_scenes.py` and
  `tests/gui/frame/test_gui_plugins.py` pass. **Executor:** main
- [x] 3. `web/plugins/views/table/view.ts`, `web/plugins/views/source.ts`, `.claude/scripts/gui/gallery/`: rows
  under rows, the window and the pace, with VER-103 (z) in §7.2 (D5, D7); done when
  `tests/gui/views/test_gui_views_others.py` passes. **Executor:** main
- [x] 4. `web/src/frame/Properties.tsx`, `web/src/frame/BottomPanel.tsx`, `tests/gui/gui_frame.py`: a quiet note
  is not said, with VER-102 (o) amended, and the queue's spoken line (D7); done when
  `tests/gui/frame/test_gui_frame.py` passes. **Executor:** main
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. `gui/web/study.py`, `gui/web/runs.py`, `gui/workbench/suites/study.py`, `gui/workbench/outdated.py`,
  `api/project/runs.py`, `docs/project/review/REV-8.10-5.md`: the records kept by their stamps, the review item set
  fixed (D6); done when `tests/tier1/gui/test_gui_study_side.py` and `tests/tier1/api/test_project_stale.py` pass.
  **Executor:** main
- [x] 7. `gui/web/queue.py`, `gui/web/runs.py`, `gui/web/study.py`, `gui/workbench/suites/study.py`,
  `docs/design/workbench.md`: the sweeps' rows, the fold, the filter, the pace and the quiet note, with WB-98,
  WB-102 and VER-108 (h) amended and the tests that count *Runs*' rows rewritten (D3, D4, D7); done when
  `tests/tier1/gui/test_gui_study_side.py` and `tests/gui/suites/test_gui_study.py` pass. **Executor:** main
- [x] 8. `gui/workbench/suites/study.py`, `gui/web/runs.py`, `docs/design/workbench.md`'s row of Runs: the sweep's
  form and its three actions (D8); done when `tests/tier1/gui/test_gui_study_side.py` and
  `tests/gui/suites/test_gui_study.py` pass. **Executor:** main
- [x] 9. `gui/workbench/suites/study.py`, `web/plugins/study/index.ts`, `tests/gui/gui_study.py`,
  `docs/design/workbench.md`'s row of Runs: *Manifest*, *Differences*, *Diff with* and *Diff two runs* (D9); done when
  `tests/tier1/gui/test_gui_study_side.py` and `tests/gui/suites/test_gui_study.py` pass. **Executor:** main
- [x] 10. `tests/gui/suites/test_gui_study.py`, `tests/gui/gui_study.py`, `.claude/scripts/gui/study.states.json`:
  Runs' browser tests and a kit state with a sweep open (D3, D7, D8, D9); done when
  `tests/gui/suites/test_gui_study.py` passes. **Executor:** main
- [x] 11. Close part 1 (D1); done when it lands and its pull request is open. **Executor:** main
- [x] 12. `gui/workbench/forms.py`, `web/src/workbench-api.d.ts` and its copy, `web/src/frame/Form.tsx`,
  `web/src/frame/frame.css`, `gui/workbench/suites/study.py`, `docs/guide/plugins.md`: *Outputs* as checkboxes,
  with VER-108 (c) amended (D10); done when `tests/tier1/gui/test_gui_study_side.py`,
  `tests/gui/suites/test_gui_study.py` and `tests/gui/frame/test_gui_plugins.py` pass. **Executor:** main
- [x] 13. `api/project/studies.py`, `core/public.py`: `preflight` and `Preflight` (D11); done when
  `tests/tier1/api/test_project_preflight.py` passes. **Executor:** main
- [x] 14. `gui/web/study.py`, `gui/workbench/suites/study.py`, `gui/workbench/frame.py`,
  `gui/workbench/opened.py`, `web/plugins/study/map.ts`, `web/plugins/study/study.css`,
  `docs/design/workbench.md`'s row of Study setup: the summary and *Run all not run* (D11, D13); done when
  `tests/tier1/gui/test_gui_study_side.py` and `tests/gui/suites/test_gui_study.py` pass. **Executor:** main
- [x] 15. Compaction checkpoint. **Executor:** main
- [x] 16. `docs/design/audit/wp8.28.json`, `docs/design/audit/wp8.28-criteria.md`, `audit-ledger.md`,
  `docs/guide/workbench.md`, `docs/guide/sweeps.md`, `changelog.d/wp8.28.md`: the marks K1 to K4 on Runs and Study
  setup by `render_workbench.py --kit`, the ledger's lines 4.5-1 to 4.5-6 and 5-12, the guide and the changelog;
  done when the code and review say so. **Executor:** main
- [x] 17. The digest of Runs and Study setup, round 2 of `study` (`/np-gui publish`, then `collect`), its marks
  applied; done when the code and review say so. **Executor:** main
- [x] 18. This plan's Outcome and status, `current.md` and the hand-off; done when the land's push gate passes.
  **Executor:** main

### Verification

VER-121's row in §7.2 holds each claim whole, an assertion per point named there; the rows below point into it. The
browser rows run on the state `solved` through `test_gui_study.py`'s fixtures, the server rows through
`test_gui_study_side.py`'s `Bench`, and the library rows on a charged tube the test builds and solves with Poisson's
model. Each number shown equals its read within 10⁻¹² relative (the phase plan's criterion 8).

| Test file | Tier | Claim | Oracle |
|---|---|---|---|
| `tests/gui/views/test_gui_views_others.py`, `tests/tier1/gui/test_gui_scenes.py` | browser, 1 | VER-103 (z), new with item 3: on the gallery's scenes, a parent's button and Right send the fold and its rows stand under it; the sort keeps each row under its parent, and the filter a parent whose row stands; of 1,000 rows under 300 are in the page, `aria-rowcount` is 1,001, End reaches the last row, which picked sends its key, the filter counts over all 1,000 and the copy holds them; a scene paced at 500 ms reads once for ten topics within the pace and again after it, on `page.clock`; `scenes.table` refuses each malformed level and open mark | The gallery's own rows; counts by hand |
| `tests/gui/frame/test_gui_frame.py` | browser | VER-102 (o), amended with item 4: a note marked quiet that a write changes is not said by the pane's status line, and the note beside it is | The fixture plugin `panes` of `tests/gui/gui_frame.py`, its form given a quiet note |
| `tests/gui/suites/test_gui_study.py`, `tests/tier1/gui/test_gui_study_side.py` | browser, 1 | VER-108 (c), amended with item 12: an output ticked stands in the study's `outputs`, and one unticked leaves it | The study's file |
| `tests/tier1/api/test_project_sweep_points.py` | 1 | (a) a sweep's points with their states | A sweep folder the test writes with `write_plan` and `MemberResult.write`, each status by hand |
| `tests/tier1/api/test_results_manifests.py` | 1 | (b) two manifests' differences | Two solved runs apart in bias and threads, the paths by hand |
| `tests/tier1/api/test_project_preflight.py` | 1 | (c) what a run builds, reuses and took | The next run's own record, its stages cached or not |
| `tests/gui/suites/test_gui_study.py` | browser | VER-108 (h), amended with item 7: *Runs* holds a row per run record and, after them, a row per sweep; its test and those of (i) and (k) count the runs' rows by their keys | The study's records |
| `tests/tier1/gui/test_gui_study_side.py` | 1 | (d) the sweeps' rows, the fold and a point's queue line; a pick kept while its sweep is shut; a dropped entry's solved point; the out-of-date mark on a point two sweeps share | `sweep_points`; `Look.text`; a second sweep folder the test writes, one member naming the first's run folder |
| the same | 1 | (e) each `run.json` read once by *Runs*' own reads, and one out-of-date answer reading its own run's alone | A count of `Path.read_text`'s calls per `run.json`, over 100 copies of the state's run folder under names of their own, `opened.outdated` replaced by one that answers nothing; one assertion per read of *Runs*, the form, the state, *Convergence* and *Rungs*, one for a record written again with its time moved 2 s, and one for `staleness` with `record_of` |
| the same | 1 | (f) the sweep's three actions, and no second retry of a point queued again | Entries and member files the test makes, the indices by hand; `Queue.retry`'s refusal |
| the same | 1 | (g) *Manifest* and *Differences*, no row for an equal number | The manifest's file; the three library reads; a copy of a run's folder, for the sentence |
| the same | 1 | (h) *Outputs* and a misnamed word; *Before the run*, a refusal of `preflight` and the store cleaned; *Run all not run*, pressed twice | The study's file; `preflight`, and one the test replaces to raise; `clean_store`; the queue's entries |
| `tests/gui/suites/test_gui_study.py` | browser | (i) the sweep's row, opened by keys, and the filter | `sweep_points`; the record's convergence |
| the same | browser | (j) the two tabs and *Diff two runs* | The manifest's file; the two records |
| the same | browser | (k) the quiet status lines | The pane's and the panel's status lines |
| the same | browser | (l) the checkboxes and the summary | `options_at`; `preflight` |
| the same | browser | (m) the map's button, and no error on any screen of (i) to (m) | The map's read |

```bash
uv run pytest tests/tier1/api/test_project_sweep_points.py tests/tier1/api/test_results_manifests.py \
  tests/tier1/api/test_project_preflight.py tests/tier1/gui/test_gui_study_side.py tests/tier1/gui/test_gui_scenes.py
NANOPNP_REQUIRE_BROWSER=1 uv run pytest -n auto --dist load tests/gui/suites/test_gui_study.py \
  tests/gui/views/test_gui_views_others.py tests/gui/frame/test_gui_frame.py tests/gui/frame/test_gui_plugins.py
```

Rewritten, not weakened: `test_study_side_lists_a_sweeps_point_apart_and_its_queue_line_picks_its_row`, for the fold
(RUL-P8.4-16); the two tests of an output switched on and
`test_study_side_an_output_the_study_misnames_goes_as_another_is_pressed`, for the checkboxes, the misnamed word
still leaving at the first write; and the tests of VER-108 (h), (i) and (k), for the sweep's row.

### Out of scope

- A sweep's generators, samples and cluster script, and its wall-time estimate: WP8.29.
- The speed of a long sweep opened, its out-of-date answers among them, and of the map: WP8.15.
- The maps of two runs side by side: Analysis's comparison, as today.
- A comparison kept in the project from *Differences*: the project's re-plan.
- `nanopnp sweep` retrying a sweep's unfinished points from the command line: WP8.29.
- Back from a cell opened on the map (REV-8.32's open points): the author's.

### Open questions

None blocks the build. D13 is the plan's reading of WP8.32's deferral, and the author may strike it at the merge.
