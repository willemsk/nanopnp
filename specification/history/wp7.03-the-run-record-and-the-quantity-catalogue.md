---
type: Ruling Record
title: "8.2 7.03: The run record and the quantity catalogue, agreed 2 December 2026"
description: "Records the author's ruling at WP7.03's plan: the runs an earlier version left in a project folder, which the new run record's one reader refuses, are treated as absent everywhere, so a clean-up of the store keeps nothing they name and an export copies only the runs the project lists."
---

#### 8.2 7.03: The run record and the quantity catalogue, agreed 2 December 2026

Ruling by the author on 2 December 2026, at `/np-plan wp 7.03` under `/np-carry`, on branch
`claude/festive-thompson-d2pfgb`. The author chose Fable 5.2 at high effort for the plan's draft (§8.2.56 BF9) and
Opus 5.5 at high effort for the helper that finished it (RUL-p683-1). The draft, committed as `2f685e8` on the code
at `1c8c6a1`, put one question with its two options, their consequences and a preview; it was answered by choosing
an option. The plan's seven other decisions were decided by the plan or settled by §8.2.50 AZ5 and IF-02's NOTE on
reading: they are in [the plan](../../records/plans/phase-7/wp7.03-the-run-record-and-the-quantity-catalogue.md), not
here.

Not asked again, as already ruled: that a run record of an earlier schema is refused, naming its schema and the
`CHANGELOG.md` entry, converted by nothing, and its study shows no runs until it is run again (§8.2.50 AZ5); that no
converter is written before v1.0 (§8.2.53 BC20); and that run labels and the results file are Phase 8's (RUL-P7.1-1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-7.03-1 | *Added 2 December 2026, at WP7.03's plan.* **The runs an earlier version left in a project folder are treated as absent, by the clean-up and the export as by every screen.** After the update to 0.8 a project folder still holds the runs 0.7 made; AZ5 ruled that they are not shown and not converted, and that a study is run again. Today a clean-up of the store keeps every stored result that any run's record names, and an export copies every run folder; AZ5 did not say what either does with runs no longer shown, and a clean-up removes data. Offered treating them as absent (*the recommendation*: one rule everywhere, and a study run again before a clean-up keeps its results), or hiding them while the clean-up keeps what they name and the export copies their folders as they are, the author chose "Treat them as absent (Recommended)" | A clean-up of the store keeps only what a record the one reader reads names, beside what a sweep's member file, a model's build and the window's walk name. The stored results of a 0.7 run go at the next clean-up, the size cap's clean-up on opening the project among them, unless its study is run again first; a run again in 0.8 takes from the store each result still there, as a stage's key covers no library version. A 0.7 sweep member's solve stays kept from its member file, as the sweep stays listed. An export copies only the runs the project lists; a comparison naming a 0.7 run is copied unchanged and shows its missing run in the copy, as it shows the refused one in the project. No program removes a 0.7 run's folder; a run again writes its record over the old one | §5.3.2's NOTE on the store's clean-up; §5.3.5's export and comparison text; §5.3.3's NOTE on the run record, in this commit. Open: WP7.03 |
