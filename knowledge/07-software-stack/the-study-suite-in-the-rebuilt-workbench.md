---
type: Library Behaviour
title: The Study suite in the rebuilt workbench (WP8.10)
description: How Study follows a run as it solves, lists each run once, keeps its sweep's plan while nothing it reads moves, and what the browser, the forms and WCAG 2.2's walk found on its screens.
tags:
- software
- library-behaviour
- gui
- accessibility
sources:
- id: wp8.10-plan
  resource: records/plans/phase-8/wp8.10-study-and-the-runs.md
  title: WP8.10 plan, D1 to D14, and the Outcome of item 7
- id: wp8.10-measures
  resource: records/design/audit/wp8.10.json
  title: The record of WP8.10's measures, K1 to K4, K11, C3, REV-261's and REV-275's points and the faults fixed
- id: wp8.10-walk
  resource: records/design/audit/wp8.10-criteria.md
  title: K4's walk of Study against WCAG 2.2 A and AA
generated:
  by: claude-code/0.9.0-alpha.7
  at: '2026-12-12T00:00:00Z'
---

## The Study suite in the rebuilt workbench (WP8.10)

Study is the fifth suite in the rebuilt workbench, served as Meso is
([The Meso suite in the rebuilt workbench](the-meso-suite-in-the-rebuilt-workbench.md)): its four tools' forms are
plain data from `suites/study/`, which calls the logic today's Study pane calls, `gui/web/study/`; the server
keeps the whole case shown, the run picked and the adders' typed boxes by project and study.[^plan] [verified]

### A run followed, and each run listed once

- **A running run is followed by a delayed call, not a poll of the page.** *Run study*, *Run sweep* and a tool's
  `shown` write give `Opened.later` a call, keyed by project and study, that compares the followed run's state, its
  rungs and its Newton steps every 0.5 s, returns the topic `study:run` where they moved, and arms itself again
  while an entry of the study has not ended; once every entry has ended it names nothing.[^plan]
  [tested: test_study_side_follows_a_running_entrys_newton_steps_and_names_nothing_once_it_ended]
- **An ended queue entry is its record's row, or its own.** *Runs* lists the study's own runs once: an entry of
  the queue while it has not ended, and after it ends where its run wrote no record the study holds, *failed* or
  *stopped* with its cause; an ended entry whose run wrote a record is that record's row, found by its run's
  folder. A picked entry of these stays picked while the queue holds it, so a study run's queue line never opens
  another run (RUL-8.10-6).[^plan]
  [tested: test_study_side_lists_each_run_once_an_ended_entry_as_its_record]
  [tested: test_study_side_lists_a_run_ended_with_no_record_and_keeps_it_picked]
- **A queue line opens a row that is listed.** Every entry of a study, a sweep's point among them, opens Runs from
  its queue line on `entry:<n>`, and `picked` falls back to the newest run where no row has that number; a point
  left out of *Runs* therefore opened another run's convergence. `listed_sweeps` lists each sweep on disk with its
  points, and a point's key is its sweep's folder and its index, not its entry, so that the line finds its row
  before a restart and after it, and opens the sweep that holds it (RUL-8.10-7, RUL-P8.4-16).[^plan]
  [tested: test_ver121_d_a_queue_line_of_a_point_opens_its_sweep_and_picks_its_row]
- **A point's file outlives the entry that was to write it again.** A sweep's folder is named by its plan's hash, so
  a sweep run twice writes one folder, and `run_point` writes nothing for a point dropped while it waited. A point is
  therefore said by its entry only until that ends; after that, a member file that says `ok` is an earlier solve's,
  whose numbers stand, and the entry's *stopped* would hide them.
  [tested: test_ver121_d_a_point_is_said_by_its_entry_until_that_ends_and_then_by_its_file]
- **A record read once is kept by its file's time, size and inode.** `record_of` keeps 4,096 records: over 101 of
  them, two reads each of *Runs*, its form, its state, *Convergence* and *Continuation steps* read each
  `run.json` once in all, where one read of the list alone had read each four times.
  [tested: test_ver121_e_a_record_is_read_once_for_every_read_of_runs_until_it_is_written_again]
- **A run's place is counted once, not stored.** No record holds a run's number. `listed_runs` counts the study's
  runs from the oldest, a run of the queue by when it was queued, whether it waits, ended without a record or wrote
  one, and a record no entry of the queue wrote by when it was written; a sweep's point, a rebuild and a build are
  not counted (`Entry.counted`). The queue's line takes its place from the same count when the queue is sent, so
  "Run 2 of charged-tube" and "Run 2, 12 Dec 14:03" agree even where a run fails before its record or runs end out
  of order; a place fixed in the entry's label at queueing parted from the recount in those cases. A record removed
  renumbers the runs after it (RUL-8.10-5, RUL-8.10-6).[^plan]
  [tested: test_study_side_names_a_run_by_one_place_in_its_queue_line_and_in_runs]
- **The queue's places are counted again only where a study's runs moved.** The pump sends the queue up to every
  0.25 s while a run logs, and a count reads and checks every `run.json` of the study. `QueuePlaces` keeps each
  study's places with what they were counted from, each record folder's name and `run.json` time and each counted
  entry's number and state, a scan and a stat with no record read, and counts again only where one of them
  moved.[^plan]
  [tested: test_study_side_counts_the_queues_places_again_only_where_a_studys_runs_moved]
- **The sweep's plan goes stale as the store fills.** The forecast reads the store, which any study's run fills, so
  a forecast kept by the files alone goes stale. `planned` keeps the plan while the texts of the sweep's, the study's
  and its three models' files and the stamps of the input files stand, and the forecast while the count of the
  queue's ended entries stands too; both are made again as Sweep is shown.[^plan]
  [tested: test_study_side_plans_the_sweep_once_until_a_file_an_ended_entry_or_a_showing_moves]
- **The charged tube's numbers.** `states.boot("solved")` took 25 s at the plan; a run of its study through the
  queue takes 7 s at 0.1 V. Its record at 50 mV has 17 rungs and 83 Newton steps, which the plot ticks at 0, 20, 40,
  60 and 80.[^plan]
  [tested: test_ver44_the_convergence_plot_ticks_its_steps_by_a_round_stride_and_its_decades_evenly]

- **A large sweep's rows come before its plan.** Listing 5,000 points takes 0.13 to 0.18 s, checking them about 10 s
  and forecasting them about 11 s. *Points* and Sweep's form therefore answer with the outline (`outline_plan`), which
  is no plan and runs nothing, and the rest is made in a thread behind them (`gui/web/behind.py`) and named on
  `study:plan`. A sweep of up to 200 points, about 0.9 s of work, is waited for, so that its table does not flicker.
  [tested: test_ver124_r_points_holds_its_rows_before_what_they_build_is_known]
  [tested: test_ver124_r_no_sweep_is_queued_or_scripted_before_its_points_are_checked]
- **Python work in one thread slows every file read in another.** A thread that opens or looks at a file gives the
  interpreter's lock up and waits up to 5 ms to have it back from one that computes. The follower's look at 1,000
  runs took 0.2 s of processor time and 2.8 s beside a plan, and a write waited for it. A long piece of work calls
  `TURN.make_way` before each step, which waits for the served reads and for each call inside `TURN.beside`.
  [tested: test_ver124_r_a_long_plan_waits_for_a_call_beside_the_turn_which_waits_for_no_one]

### What the browser and the forms did

- **A popover placed by a page taller than the window opens over its own button.** The properties pane's hidden
  status stretched the page to 1,710 px past the 900 px window, and react-aria placed *More values*' list of 95 paths
  over the button that opened it: the press's release chose the option under the pointer. The rail and properties
  panes contain what they position, and the popover scrolls within itself.[^measures] [verified]
- **An SVG's lines say nothing to a screen reader.** The study's graph draws its lines in an SVG hidden from the
  accessibility tree, so a screen reader heard six buttons and not which feeds which; each box's button is described
  by what its lines join it to, "From Molecular model and Continuum model. Feeds Solve." (WCAG 2.2
  1.3.1).[^walk] [verified]
- **A refusal of a staged write carries pydantic's error down its chain.** A study's value refused at its box names
  the study's file and the case path, `studies/charged-tube.yaml: … charge.ph: Value <= 14.`; the shared
  refusal walks the exception's chain to pydantic's error and says "Value <= 14." (WCAG 2.2 3.3.1).[^walk] [verified]
- **A label read in a flat list loses its section.** A field's label, given under a section's title in its own form,
  read alone in *More values*' list of 89 paths: "Protein", "Wall", "Model". Eleven paths take labels that say what
  they are, "Mesh size at the protein", "Symmetry axis", "Equations solved" (RUL-8.10-4; WCAG 2.2 2.4.6).[^walk]
  [tested: test_ver108_c_each_value_is_a_row_under_its_label_and_name_and_one_with_no_range_says_so]
- **A table that grows while watched talks.** The polite readout of *Continuation steps* says its row count at
  each rung a followed run adds, "4 rows" to "19 rows" in a run of 7 s: the shared table's readout.[^walk] [verified]

[^plan]: WP8.10's plan, `records/plans/phase-8/wp8.10-study-and-the-runs.md`: *Grounding*, *Implementation details* and the Outcome of item 7.
[^measures]: `records/design/audit/wp8.10.json`, `faults_fixed`, the measures of item 7.
[^walk]: `records/design/audit/wp8.10-criteria.md`, K4's walk and its faults fixed, `8eb80e6` the last walked.
