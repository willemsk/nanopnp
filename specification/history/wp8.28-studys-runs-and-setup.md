---
type: Ruling Record
title: "8.2 8.28: Study's runs and setup, agreed 22 December 2026"
description: "Records the author's rulings at WP8.28's plan: Cancel sweep stops every waiting and running point of a sweep after a question, Retry failed runs again the points that broke and Run the rest those stopped or never run; a run's manifest and the differences of two runs stand as tabs behind Convergence in Runs; and the summary under a study's map says whether the study can run, what the run builds and reuses, what that took last time, the values the study sets itself, and its physics."
---

#### 8.2 8.28: Study's runs and setup, agreed 22 December 2026

Rulings by the author on 22 December 2026, at `/np-plan wp 8.28`, carried by `/np-carry`. The author chose Fable 5.2
at high effort for the plan, the recommendation, for the package's signals (§8.2.56 BF9; RUL-p927-2), lanes where
they pay (RUL-p722-1) and a stack of linked pull requests (RUL-p986-1). The plan's decisions were drafted and grounded
on the code at `7ecda2a` by the draft's helper, which handed back three questions, the points the Phase 8 plan's
WP8.28 entry names and leaves open, each with its options, their consequences and a preview; the carrying session put
them to the author in one call and returned the answers unchanged, with no free text, and the same helper, resumed,
finished the plan. The author took one recommendation and chose against two, giving no reason.

Not asked again, as already ruled: a sweep's points fold under its row and sweeps on disk come back after a restart
(RUL-P8.4-16); a run's name and the count of a study's runs (RUL-8.10-5 to RUL-8.10-7); Runs' three areas
(RUL-8.10-1); *Outputs* and the summary before a run are this package's, the graph's states WP8.32's (RUL-P8.6-4); and
a question before an action that undo cannot bring back (RUL-8.22-2). Decided by the plan and told to the author in the
round's brief, with no objection: the fold's drawing, a sweep's row after the study's runs, shut until opened; the
list's filter and its window of rows; a record read once per change; a live run's views read at a set pace and its
live regions quiet; *Outputs* as checkboxes in two columns; a stack of two parts, *Runs* then Study setup; and a
serial build, two lanes saving under a quarter. Decided by the plan after the round, from WP8.32's deferral, and told
in the plan's summary: *Run all not run* on the project map.

The third question's third option said that *Overview* lists "each correction on or off". It does not: its physics is the
model, the flow, the parameter set, the concentration, the temperature, the bias, the grounded side and the
stabilisation. RUL-8.28-3 is recorded as the author read it, so the summary holds *Overview*'s rows and a line per
correction.

NOTE: *Decided by the carrying session on 22 December 2026, not ruled by the author, at the review of part 1 (finding 5
of `docs/code_reviews/wp8.28-2.md`).* The author had that day told the session "Run autonomous from now on. Use your
best judgement on decisions". Under that delegation the session took the reviewer's recommendation: a member that is
cancelled leaves the `ok` record of its point's earlier solve in place, and one that fails replaces it. This upholds
RUL-8.28-1's "solved points keep their results" for a solved point that is running again when its sweep is cancelled.
It holds in §5.3.4, for the library, the command line and the workbench alike, and is tested in VER-38.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.28-1 | *Added 22 December 2026, at WP8.28's plan.* **A sweep is stopped as one, and two buttons finish it.** Asked "What should Cancel sweep and Retry failed do to a sweep's points? Today a sweep's points are separate lines of the queue: each is cancelled or retried one at a time, and Cancel all stops every run of every study. The phase plan names the two buttons and does not say which points each acts on (the audit's line 4.5-5).", and offered stopping all and retrying every unsolved point with one button (*the recommendation*: one button brings an interrupted sweep to its end, whatever interrupted it), stopping all with two retry buttons, and letting the running points finish, the author chose "Stop all, two retry buttons" (*against the recommendation*), with its preview as written | On the picked sweep's form, *Cancel sweep…* asks first, then drops every waiting point of that sweep and stops every running one; solved points keep their results. *Retry failed* runs again the points that broke off or were refused, and no other; *Run the rest* runs those stopped, never run or whose record does not read. Each button names its count and is held with its reason where it has no point. Both run their points in wave order, a point starting from a solved neighbour where there is one, and both work on a sweep found on disk after a restart | WB-140, in this commit; VER-121 (f), in this commit. the Phase 8 plan's WP8.28 entry, in this commit. Open: WP8.28's item 8 |
| RUL-8.28-2 | *Added 22 December 2026, at WP8.28's plan.* **A run's manifest and the differences of two runs are tabs in Runs.** Asked "Where should a run's manifest, and the comparison of two runs, show? A run's manifest is the record of what reproduces it: the files it read, the versions, the mesh, the solver's settings and every switch away from the validated default. Today it is a file in the run's folder that no screen shows. Two runs can be compared in Analysis alone. The phase plan asks for a manifest inspector and Diff two runs in Runs, and does not say where they stand (the audit's line 4.5-5).", and offered both as tabs in Runs (*the recommendation*: why two runs differ is asked where the runs are listed, and answered without adding entries to the results tree), the manifest in Runs with the comparison in Analysis, and both in the pane, the author chose "Both as tabs in Runs (Recommended)", with its preview as written | *Manifest* and *Differences* are tabs behind *Convergence*. *Manifest* lists the picked run's manifest under a header per section, the switches away from the validated default first, with the filter and the copy. With a run picked, *Diff with* in the form takes a second run or sweep point of the study, and *Diff two runs* brings *Differences* forward: each case value, manifest value and recorded number that differs, side by side, under *Case*, *Manifest* and *Numbers*, and a sentence where nothing does. Nothing is written to the project; the maps of two runs stay Analysis's comparison | WB-141, in this commit; VER-121 (g) and (j), in this commit. the Phase 8 plan's WP8.28 entry, in this commit. Open: WP8.28's item 9 |
| RUL-8.28-3 | *Added 22 December 2026, at WP8.28's plan.* **The summary before a run says what it will do, with the physics repeated.** Asked "What should the summary under the study's map say before a run? Study setup's view shows the study's stages as one column and leaves the rest of its area empty. Before a run nothing says what it will do; only a refusal shows, in the form. The phase plan asks for a pre-flight summary there and does not say what it holds (the audit's line 4.5-6).", and offered the verdict, the work and the study's own values (*the recommendation*: it answers whether the study can run, what it will cost and whether it is the study meant), the verdict and the own values alone, and the first with the physics repeated, the author chose "With the physics repeated" (*against the recommendation*), with its preview as written | Under the study's map, *Before the run* says whether the study can run, with the refusal in plain words and a link to its field where it cannot; the stages the run builds and those it reuses from the store; what those stages took in the newest run that built them, said as last time's; the values the study sets itself, each a link to its field; its outputs and the threads it solves on; and the physics *Overview* lists, with each correction's model and parts, or *off*. No stage runs for it. The library answers the build, the reuse, the time and the values in one call | WB-142, in this commit; VER-121 (c), (h) and (l), in this commit. the Phase 8 plan's WP8.28 entry, in this commit. Open: WP8.28's items 13 and 14 |
