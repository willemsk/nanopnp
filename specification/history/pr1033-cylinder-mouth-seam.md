---
type: Ruling Record
title: "8.2 p1033: Stored cylinders with an electrode across the mouth, agreed 23 December 2026"
description: "Records the author's ruling at the chore of pull request 1033: every stored result of the library's own cylinder is recomputed when next asked for, because about one in four was solved with an electrode across the pore's mouth."
---

#### 8.2 p1033: Stored cylinders with an electrode across the mouth, agreed 23 December 2026

`CylinderPore.name_edges` named a mouth `cis` or `trans` wherever its height rounded past the membrane's face: 120 of
550 cylinders on a grid of round numbers, and 107 of 400 at random. Each ran through every gate to a wrong current. Stage
5's key holds only the declared numbers, so a store would go on serving those regions, meshes and solutions after the
fix, and §5.3.2 leaves such an invalidation to the author (REV-77). The session put the choice in one `AskUserQuestion`
call, its recommendation first, with the question on lanes, which the author answered with a serial build.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1033-1 | **"Recompute all cylinders"** (*the recommendation*), over a new key for the mislabelled ones alone, which would keep the faulty rule in the code and could judge a geometry differently on another machine, and over keeping the stored results | Stage 5's key of the library's own cylinder carries a `cylinder_revision`, so each stored cylinder, right or wrong, is computed once more when next asked for. The old entries stay on disk until the store is cleaned, and finished runs keep their recorded numbers. A reproduction of an older cylinder run that was right reports its moved keys as a drift, though its numbers agree (REV-p1033-1), which the question did not say; one of a mislabelled run is refused, because its mesh moved. A region from a structure, a supplied mesh or an installed package's shape keeps its key | §5.3.2's NOTE on the solution payload; in this pull request |
