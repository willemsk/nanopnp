---
type: Ruling Record
title: "8.2 p979: A wall named as a seam, and the case of a built mesh, agreed 22 December 2026"
description: "Records the author's rulings at the chore of pull request 979: a supplied mesh whose fluid is bounded by an edge named interface or membrane_outer is refused, and the identity of a golden's case names the membrane and the reservoir of every mesh the case builds."
---

#### 8.2 p979: A wall named as a seam, and the case of a built mesh, agreed 22 December 2026

The reviews of pull requests 974 and 976 each left one point to the author, as REV-p974-1 and REV-p976-1, because closing it
went further than the ruling it touched. The session put both as questions at the hand-back of the review's stack, each with
its recommendation, and the author answered "yes to all three"; the third was whether to watch the pull requests.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p979-1 | **A supplied mesh is refused if an edge that bounds its fluid is named `interface` or `membrane_outer`** (*the recommendation*) | Extends RUL-p974-1, which speaks of an edge in no group. A mesh that ran before can be refused until its groups are mapped to the surface they lie on. No mesh the program makes has such an edge | §5.3.1's NOTE on `inputs.mesh.groups`; in this pull request |
| RUL-p979-2 | **The identity of a golden's case names the membrane and the reservoir of every mesh that the case builds, from a profile or a structure too** (*the recommendation*), with the profile or the structure by its contents | Extends RUL-p976-1, which speaks of an idealised pore. The hashes of cases that build their mesh move once. The five frozen cases supply a mesh, and theirs do not. No golden existed on that day | VAL-03; in this pull request |
