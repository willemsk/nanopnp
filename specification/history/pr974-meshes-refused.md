---
type: Ruling Record
title: "8.2 p974: Supplied meshes that are refused, agreed 22 December 2026"
description: "Records the author's ruling at the chore of pull request 974: a supplied mesh with an unnamed edge around its fluid, or with cells in two physical groups, is refused before the solve rather than run with a warning."
---

#### 8.2 p974: Supplied meshes that are refused, agreed 22 December 2026

The second codebase review ([pr973](../../records/code_reviews/pr973.md), CR-34 and CR-35) found two kinds of mesh file
that ran to a wrong current without a message. The session put the choice in one `AskUserQuestion` call, its
recommendation first, with the choice that pull request 976 records and the question on lanes, which the author
answered with a serial build.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p974-1 *Extended by RUL-p979-1.* | **A supplied mesh is refused if an edge around its fluid is in no group, or if a cell is in two groups** (*the recommendation*), over a warning and a run that goes on | A mesh that ran before can be refused until its curves are named. The outer edge of a solid may stay unnamed, since no condition is imposed on it | §5.3.1's NOTE on `inputs.mesh.groups`; in this pull request |
