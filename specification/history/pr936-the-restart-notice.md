---
type: Ruling Record
title: "8.2 p936: The workbench's restart notice, agreed 21 December 2026"
description: "Records the author's ruling at the chore of pull request 936: a page that hears its server restarted says so in a floating notice that stays until it is closed, where the lost connection is already said, rather than in a mark of the status line."
---

#### 8.2 p936: The workbench's restart notice, agreed 21 December 2026

The chore takes D3's restart notice and reload scope from the input note on development tooling
(`docs/plans/sessions/dev-tooling-and-qa.md`, on the branch `feat/dev-tools`), which asked that the page say *Server
restarted* in the status line. The workbench says its lost connection in a floating notice above the status line,
not in the line itself, so where the restart is said was a design choice. The session put it to the author in one
`AskUserQuestion` call offering a floating notice (recommended) and a mark in the status line, each with a sketch.
The author took the recommendation.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p936-1 | **A restart is said in a floating notice above the status line that stays until it is closed** (recommended), where the lost connection's notice shows, and not as a mark of the status line. The notice says the server restarted and the page read everything again, and names each entry the queue showed waiting or running when the connection was lost, asking that it be queued again | Once the notice is closed the status line shows nothing of the restart; the log keeps the notice | ADR-004's NOTE on the front end rebuilt; VER-102 (r); in this pull request |
