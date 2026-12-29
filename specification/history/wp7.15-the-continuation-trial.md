---
type: Ruling Record
title: "8.2 7.15: The continuation trial, agreed 5 December 2026"
description: "Records the author's rulings at WP7.15's plan: the trial's corners are a charged tube at two wall charges and worked example 07's protein pore, and the second mark holds VER-62's five ladder walks and VER-80's two stabilisation guards to one part in a million, all seven re-pinned together on a pass."
---

#### 8.2 7.15: The continuation trial, agreed 5 December 2026

Rulings by the author on 5 December 2026, at `/np-plan wp 7.15` under `/np-carry`. The author chose Fable 5.2 at
high effort for the plan's draft (§8.2.56 BF9), committed as `bf33b37` on the code at `a79bc43`, which put two
questions in one call, each with its options, their consequences and a preview. The author took the recommendation
of both. A second helper on Opus 5.5 at high effort, chosen by the author (RUL-p683-1), recorded the rulings and
finished the plan. The plan's other decisions were decided by the plan: they are in
[the plan](../../records/plans/phase-7/wp7.15-the-continuation-trial.md), not here.

Not asked again, as already ruled: that the trial runs at the corners of FR-17's envelope, registers its marks
before any run, every corner converging and no quantity of VER-62's walks moving beyond Newton's stopping
tolerance, and adopts the path on a full pass with no further ruling, NUM-18 standing on any miss (§8.2.53 BC24);
that it is a package of its own before the speed-up (RUL-P7.1-3); that a missed new criterion is fixed or put to
the author before the merge (RUL-P7.1-8); and that the build runs in lanes where they pay (RUL-p722-1).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-7.15-1 | *Added 5 December 2026, at WP7.15's plan.* **The trial's corners are a charged tube at two wall charges and worked example 07's protein pore.** Asked "On which pores must the new solving path reach the four extreme operating points before it replaces today's?", with BC24 naming FR-17's corners, 0.005 and 5 M at −200 and +200 mV, and no pore, and the repository holding no ClyA with its charge, and offered the charged tube and a protein pore (*the recommendation*), the tube alone, and the tube at the weak wall charge alone, the author chose "Charged tube and a protein pore (Recommended)": the idealised tube at a weak and a strong wall charge, where the new path must converge at all eight corners, and the protein pore of example 07 with its deposited charge, where it must converge wherever today's path does | Mark 1 reads: the trial's path converges at each corner of `test_envelope.py`'s 2 nm × 13 nm tube at −0.02 and −0.05 C/m², its first wall layer `min(0.035 nm, λ_D/5)`, every correction on, and on example 07's case as shipped at each corner where NUM-18's ladder converges. NUM-18's ladder is climbed at every corner too and recorded beside it; a corner it fails is a review item. Twelve corners, about five machine hours | NUM-18's NOTE on the trial; the Phase 7 plan's WP7.15 entry, in this commit. Open: WP7.15 |
| RUL-7.15-2 | *Added 5 December 2026, at WP7.15's plan.* **The second mark holds all seven stored runs that ride the ladder to one part in a million.** Asked "Which stored check numbers must stay within the mark?", with BC24 holding the new path to "no quantity of VER-62's walks moves beyond Newton's stopping tolerance", NUM-16's relative tolerance 10⁻⁶, five of VER-62's seven walks on the ladder, VER-80's `guard-reference` and `guard-supg` on it too and unnamed by BC24, and a stored number re-pinned only by ruling (G10), and offered all seven (*the recommendation*), the five with the guards' values brought to the author before their fold, and the five with the guards within VER-62's ceiling of 10⁻³, the author chose "All seven runs that use the path (Recommended)": the five named runs and the two stabilisation guards are all held to one part in a million, and all re-recorded together on a pass | With the trial's path the default, in the reference environment, each scalar the golden holds for examples 01, 02 (both cases), 03's charged sweep and 07, and for `guard-reference` and `guard-supg`, their stabilisation currents among them, lies within 10⁻⁶ relative of its pin, every walk holding its pin to 10⁻⁸ on the commit before. The ruling is taken in advance: on a pass the seven are re-pinned in the adoption's commit, each record becoming its walk's one mesh (`merge_number_stability.py --update --bound 1e-6`); a miss of one leaves NUM-18 and every pin as they are. The seven walks of a single rung hold 10⁻⁸ untouched | VER-62; VER-80; NUM-18's NOTE on the trial, in this commit. Open: WP7.15 |
