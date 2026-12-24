---
type: Ruling Record
title: "8.2 8.15: The performance package, agreed 23 December 2026"
description: "Records the author's rulings at WP8.15's plan: the speeds of the first read after start-up and of a big project are measured and reported and gate nothing; a hidden view gives up its graphics memory only under pressure, past eight kept alive; and the store says when it was cleaned, with a setting that also looks through its folders. While the package was built, the author added the big project's clear slow causes to it, with targets that gate nothing. After it was built, the author left the graphics card's measure to a chore."
---

#### 8.2 8.15: The performance package, agreed 23 December 2026

Rulings by the author on 23 December 2026, at `/np-plan wp 8.15`, carried by `/np-carry`. The author chose Fable 5.2
at high effort for the plan, the recommendation, for the package's signals (§8.2.56 BF9; RUL-p927-2), lanes where
they pay (RUL-p722-1) and a stack of linked pull requests (RUL-p986-1). The plan's decisions were drafted and grounded
on the code at `774b45c` by the draft's helper, which handed back three questions, the points the Phase 8 plan's
WP8.15 entry and REV-8.28-3 leave open, each with its options, their consequences and a preview; the carrying session
put them to the author in one call and returned the answers unchanged, and the same helper, resumed, finished the
plan. The author took one recommendation, chose another offered option on the speed lines, and answered the question
on the store in free text, picking no option.

Not asked again, as already ruled: the maps' lines in software and on a graphics card, the control on an empty page,
and what happens with no valid login (RUL-P8.3-7; RUL-P8.1-5; the Phase 8 plan's criteria 6, 7 and 16 and *What the
author supplies*). Decided by the plan and told to the author in the round's brief, with no objection: the routes by
which a map's arrays are sent once, a grid is drawn as an image and the molecule's text is kept, and that the card's
measure runs the real server on the Colab machine.

RUL-8.15-3 is recorded in the author's own words. The question's options were listed in the order "The store says
when it was cleaned (Recommended)", "Look through the store's folders" and "Leave it as it is", so the plan reads
"A" as the first and "B" as the second, and "a toggle … in options" as a setting on the workbench's Settings page,
off unless the user turns it on. This is wider than any option the question held: both are built, about 2 agent hours
together by the two options' previews. The plan's summary puts this reading before the author, who approves it or
changes it at the plan's merge.

RUL-8.15-4 was given in free text while the package was built, on 23 December 2026, after the carrying session
reported the big project's first measures; no question was put. The author named no number and left the realistic
speed to the session's judgement, so the three targets are the carrying session's, set under that delegation, and not
the author's words. Later that day the carrying session listed the three targets to the author in a table, and the
author confirmed them, typing in that session: "keep those targets and carry on, I will check back when you are
finished."

One choice inside RUL-8.15-4 was made while the author was away, and is not the author's own pick. The building helper
asked "Points still takes about 27 s to open on a planned sample of 5,000 points, and as long to answer a typed seed.
Should its rows appear before what each point builds is worked out?", and offered "Rows first, the forecast after"
(*the recommendation*), "Leave it to the polish package" and "Work the forecast out only when asked". The carrying
session took the recommendation under the author's delegation of 23 December 2026, quoted in RUL-8.15-4's row
([REV-8.15-1](../../docs/project/review/REV-8.15-1.md)). The pull request of the package's first part names it among
what the author should look at. The author kept it on 24 December 2026, marking round 4 of the digest `study`
([the verdicts](../../docs/design/reviews/2026-12-24-study.md)).

RUL-8.15-5 was given on 24 December 2026, after the package was built, in free text to the carrying session, which held
the graphics card's second attempt and the digest's marks open. The author wrote: "Marks are in, recompute the test
data. L4 won't be available for a while, log it as a follow-up item for a chore". The carrying session reads "L4" as the author's other Colab session, which may hold the card
allocation; the measure itself is on a T4.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-8.15-1 | *Added 23 December 2026, at WP8.15's plan. Amended by RUL-8.15-4: the big project's clear slow causes are fixed in this package.* **The first read after start-up and a big project are measured and reported, and gate nothing.** Asked "Which speed lines must the first read after start-up and a big project meet? The phase plan gives the maps their lines, but asks for 'the server's cold reads' with no line, and three earlier packages left this one speeds to measure with no size: a long sweep opened in Runs, the project map, and Points with a large sample. Nothing measures them today. (The Phase 8 plan's WP8.15 entry; RUL-P7.1-8.)", and offered a gate at stated sizes (*the recommendation*: the phase registers a line before its number is known), a measure reported that gates nothing, and a gate at ten times those sizes, the author chose "Measure and report, gate nothing", described as "The same reads are timed and written down, and nothing fails on them. A slow one becomes a review item for the polish package." | WP8.15 times each view's first draw on a freshly started server, and, on a project with a sweep of 1,000 points, 50 studies and a sample of 5,000 points, how long *Runs*, the project map and *Points* take to open and to answer a change. The numbers go into the package's record and no criterion of the phase holds them. A read slower than 5 s to open, or than 200 ms to answer a change, is recorded as a review item owned by WP8.16; those two numbers say what is reported as slow and are no line of the phase | The Phase 8 plan's WP8.15 entry, in this commit. Open: WP8.15's items 2 and 12 |
| RUL-8.15-2 | *Added 23 December 2026, at WP8.15's plan.* **A hidden view gives up its graphics memory only under pressure.** Asked "When should a view you are not looking at give up its graphics memory? Every map, 3D view and molecule you open keeps a graphics context until you close it, also in suites you have left. A browser lets one page hold only so many (about 16 in Chrome; the build measures it), then takes the oldest away, and today nothing redraws that view. The phase plan says a hidden suite's are 'released' but not when. (Audit ledger line 3-8.)", and offered release under pressure alone (*the recommendation*: it bounds graphics memory and stays under the browser's cap without slowing every change of suite), release as soon as a suite is hidden, and no release with a lost view repaired, the author chose "Only under pressure (Recommended)", with its preview as written | The workbench keeps at most 8 maps, 3D views and molecules alive. A view on screen is never released. Past 8, the hidden view shown longest ago gives up its WebGL context and is drawn again when shown, from what the page holds, with no read from the server and its camera kept. A view whose context the browser took is drawn again the same way. A view kind takes part by two optional calls of the plugin interface, whose version stays 0 | WB-146, in this commit; VER-124 (i) and (j), in this commit. Open: WP8.15's item 10 |
| RUL-8.15-3 | *Added 23 December 2026, at WP8.15's plan.* **The store says when it was cleaned, and a setting also looks through its folders.** Asked "Should the workbench notice when another program cleans the project's store? Study's 'Before the run' says which stages a run will reuse. If you clean the store from a terminal or a second window while the workbench is open, it goes on saying 'reused' until something else makes it read again. The run itself is always right, because it builds what is missing. Nothing in the workbench follows another program's clean-up today. (REV-8.28-3.)", and offered a mark the store writes at each clean-up (*the recommendation*: one check a second costs nothing measurable, where looking through the store's folders grows with the store), a look through the store's folders, and no change, the author picked none and answered: "A, with a toggle for B in options." | Every clean-up of a store by nanopnp that removes an entry writes a mark in the store. The workbench reads that one file each second, and every screen that says what is built reads again: *Before the run*, the project map and each suite's tools and views. A setting under *Runs and storage*, off by default and settable by the user or by a project, makes the workbench also look through the store's folders every 5 s, so that an entry deleted by hand is noticed too. With the setting off, a deletion by hand is not noticed, as today | §5.3.2's NOTE on the store's clean-up, with WP8.15's item 6; WB-147, in this commit; VER-124 (f), in this commit. Open: WP8.15's item 6 |
| RUL-8.15-4 | *Added 23 December 2026, while WP8.15 was built.* **The big project's clear slow causes are fixed in this package.** Told the first measures on the project of 1,000 solved points, 50 studies and a planned sample of 5,000 (a page ready after 110 to 209 s; *Runs* open in 5.7 and 5.4 s; Sweep in 7.2 and 9.9 s, a change answered in 10.9 s; the project map in 5.4 and 4.8 s, a change in 25.1 s; *Points* not open after 300 s), the author wrote: "If there are clear speeds gains to be had that fall within the scope of this package, by all means implement them. Use your best judgement on what a realistic and useable speed should be." | It amends RUL-8.15-1: the big project is still measured and gates nothing, and its clear causes are now fixed here. The carrying session set the targets under the author's delegation: the workbench is ready on that project within 10 s of a fresh start; each of *Runs*, Sweep, the project map and *Points* opens within 3 s; and a change is answered within 1 s. They are targets and not gates, and they take the place of RUL-8.15-1's two numbers on that project. What still misses one after the work is a review item owned by WP8.16, with its cause and its number. A gain is taken only where a profile shows its cause; no number, content hash or stored result changes; no dependency and no schema changes; and every answer kept is dropped when what it depends on changes, held by a test | The Phase 8 plan's WP8.15 entry, in this commit. Open: WP8.15's items 6a and after, and 12 |
| RUL-8.15-5 | *Added 24 December 2026, after WP8.15 was built. It amends RUL-P8.3-7's placement of the card's measure in WP8.15.* **The graphics card's measure leaves the package for a chore.** The author wrote: "L4 won't be available for a while, log it as a follow-up item for a chore" | WP8.15's D10's second and last attempt is made by a later `/np-chore`, once the author says that their other Colab session has ended. [REV-258](../../docs/project/review/REV-258.md) carries it and stays `deferred`. Criterion 7 stays not measured. The lines that gate and the two-attempt limit are unchanged | The Phase 8 plan's criterion 7, WP8.15 entry and *What the author supplies*, in this commit. Open: the chore, REV-258 |
