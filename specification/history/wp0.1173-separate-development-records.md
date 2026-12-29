---
type: Ruling Record
title: "8.2 0.1173: Separate the development records from the source, agreed 29 December 2026"
description: "Records the author's two rulings for WP0.1173: the plans, code reviews, review items, registers and design rounds move from docs/ to one top-level folder, records/, while the rulings, the knowledge base and the workflow's own folder stay; and the design rounds' screenshots leave the main branch for a branch of the same repository, design-rounds, which sessions may push."
---

#### 8.2 0.1173: Separate the development records from the source, agreed 29 December 2026

The author started this standalone package (RUL-p1000-1), which `REV-p1132-1` and RUL-p1150-19 name, on 29 December 2026, with
the request "separate the development records from the source" and the words "Launch as an np-carry sub-session Opus Opus
High.", read as Opus 5.6 at high effort for the main session and the planner. At its start they chose lanes where they pay
(RUL-p722-1) and one pull request (RUL-p986-1).

At pull request 1132 the author had written: "Perhaps we should in general find a better way to separate the agentic
development files from the actual source code and docs." There they were inclined to move the screenshots out too, and did
not want the history rewritten (RUL-p1132-1).

The plan's draft measured the checkout at `8a56000`: 172 MB, of which the 344 screenshots of the design rounds are 97 MB. It
handed back two questions with their options, costs and risks, which the main session put to the author in one dialog. The
author took both recommendations and added no words.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-0.1173-1 | *Added 29 December 2026, at WP0.1173's plan.* **The scope: "Both: pictures out, texts in one folder (Recommended)"**, over the pictures alone and over everything in another repository | The plans, code reviews, review items, registers and the design rounds' texts move to `records/`. The rulings, the knowledge base, `.claude/`, the living design documents, and the inputs that tests run stay. A link to an old address on `main` stops working outside the repository | §7.6, §8.4.4 and §8.4.6, with WP0.1173's build. Open: WP0.1173 |
| RUL-0.1173-2 | *Added 29 December 2026, at WP0.1173's plan.* **The pictures: "A separate branch of this repository (Recommended)"**, over a repository of their own | The screenshots live on the branch `design-rounds`, which sessions may push besides their own. A full clone still grows with each round, and a clone of `main` alone does not take the new pictures | §8.4.1, with WP0.1173's build. Open: WP0.1173 |
