---
type: Ruling Record
title: "8.2 7.07: The library's shape, agreed 3 December 2026"
description: "Records the author's ruling at WP7.07's plan: the project interface, one class with forty-nine operations, splits into six named parts reached from the project, and the old calls go at once, listed old to new in the release notes."
---

#### 8.2 7.07: The library's shape, agreed 3 December 2026

Rulings by the author on 3 December 2026, at `/np-plan wp 7.07` under `/np-carry`. The author chose Fable 5.2 at
high effort for the plan's draft (§8.2.56 BF9), committed as `a96e086` on the code at `b75f975`, which put one
question with three options, their consequences and a preview. The author answered with the recommendation, and
chose Opus 5.5 at high effort for the helper that finished the plan (RUL-p683-1). The plan's other decisions were
decided by the plan or settled by the phase entry with §8.2.62 BL8, §8.2.50 AZ3 and §8.2.47 AW11: they are in
[the plan](../../docs/plans/phase-7/wp7.07-the-librarys-shape.md), not here.

Not asked again, as already settled: that `Project` splits, no stage builds its upstream stages, the registries
take one shape and the dead code goes (the Phase 7 plan's WP7.07 entry, the architecture survey's steps R6 to R8
and R10); that before v1.0 the public surface may change, each break listed in `CHANGELOG.md` with its migration
(IF-01's NOTE on the public surface; §8.2.6 F4); and that the workbench's screens are rebuilt in Phase 8 (§8.1's
Phase 8 row).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-7.07-1 | *Added 3 December 2026, at WP7.07's plan.* **The project interface splits into named parts, and the old calls go at once.** `Project` holds 49 public members over ten concerns; the workbench and the command line call them 120 times, the tests 137, and no page of the user guide, example or notebook calls one. The Phase 7 plan's entry splits the class and leaves the names to this plan (its open decision 13). Asked "How should the project interface, one class with forty-nine operations today, be divided before the workbench is rebuilt on it?" and offered "Named parts, old calls gone" (*the recommendation*: the workbench rebuilt in Phase 8 is written once, against the smaller pieces), "Named parts, old calls kept one release", each old call warning that it is deprecated until the phase's close removes it, and "One class, its code split behind", no public name moving, the author chose "Named parts, old calls gone (Recommended)" | `Project` keeps twelve members (`create`, `open`, `root`, `name`, `items`, `path`, `session`, `import_case`, `export`, `problems`, `changes`, `reset`) and reaches six parts as attributes, `models`, `studies`, `runs`, `inputs`, `storage` and `window`, each a public class of `api/project/`. A part's method drops the word its part says (`studies.new` for `new_study`). Of the 37 other members, 36 move to their parts in WP7.07's build with no deprecated alias, and `open_items`, which nothing reads, goes. The library's own callers and the specification's 31 pointers to a `Project` method move in the commit that renames them; `changelog.d/wp7.07.md` lists every call old to new under **Changed**. A script written against version 0.7's `Project` fails at once, naming the call | None in this commit; §5.3.1's, §5.3.2's and §5.3.5's pointers to a `Project` method and VER-60's move with the rename. Open: WP7.07 |
