---
type: Ruling Record
title: "8.2 p1000: Work packages that belong to no phase, agreed 22 December 2026"
description: "Records the author's rulings at the chore of pull request 1000: a work package can be planned, built and shipped with no phase, it does not count towards the three streams, its merge takes the next alpha tag, it is named after its plan's pull request, a red CI run wakes the session that owns a package's pull request, and the push gate leaves its slowest tests to CI."
---

#### 8.2 p1000: Work packages that belong to no phase, agreed 22 December 2026

The author asked on 22 December 2026, in the session of a `/np-chore` on the GUI tests: "I would like to be able to run a
full work package flow (i.e., plan, implement, ship, carry) also as standalone package, without needing phase amendment
first. This would fill the gap when something is too big to be chore (i.e., requires proper planning), but still
independent of a change/feature not to warrant a full phased WP."

RUL-p1000-2 and 3 were put with `AskUserQuestion`, each option with its cost and its risk. RUL-p1000-4 is the author's own
proposal, made while the chore was built. The chore arrives as a stack of pull requests, as the author chose: this
record belongs to the first, the second fixes the GUI tests and holds RUL-p1000-5, and the third shortens the land
and holds RUL-p1000-6. The move of most GUI tests out of the full browser is
meant to be the first standalone package.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1000-1 | **A work package can belong to no phase.** The author's words are above | `/np-plan new <what>` and `/np-carry new <what>` start it, and the other commands take it by its name. The author rules on its scope, which its own plan states in place of a phase plan's entry, and it has no position page. Work that changes an entry or a completion criterion of an open phase's plan, or that needs several packages, still goes to `/np-plan amend` or `/np-plan phase` | §8.4.4; `.claude/workflow/core.md`, *Standalone packages*, in this pull request |
| RUL-p1000-2 | **"No limit, like a chore".** Chosen over counting it as one of the three streams (*the recommendation*) and over one extra place beside them | It is no stream, and any number may be open at once. The risk named was large changes that overlap, seen as merge conflicts and repeated CI runs, so each plan's scope names the open work whose files it also changes | §8.4.4, in this pull request |
| RUL-p1000-3 | **"Always tag it"** (*the recommendation*), over a tag only where users see the change, and over none | Its merge takes the next alpha of the open series, from the same note as any package's, even where it changes tests alone. `next_tag.sh` needed no change | §8.4.1, in this pull request |
| RUL-p1000-4 | **It takes its number from its first pull request.** "Perhaps the work package can take the number of the first PR it is going to use? What do you think? I would have to be automatically generated then. Because I don't want to look up which number was used last..." | It is named `WP0.<pr>` after its plan's pull request, which the command opens first, as a draft that holds the request. This replaces a count from 01, under which two packages planned at once could take one number | §8.4.4; `core.md`, *Starting one*, in this pull request |
| RUL-p1000-5 | **"Wake on red CI only".** Asked, before the second pull request was built, "When CI goes red on a package's pull request, should it wake the session that owns it? Today no session watches a pull request, by your ruling of RUL-p821-1. In WP8.32 the first red CI waited 96 minutes before anyone picked it up.", and offered this, keeping it as it was, and deciding later, with no recommendation | The session that marks a work package's pull request ready subscribes to it and acts on a failed check of its present head as it would on the author's word that CI has run. Every other event starts nothing, though each still costs the session a short turn. The session's own limit, not the author's: it stops after two such fixes with no word from the author. A chore and a plan's pull request are watched by none | §8.4.4; `core.md`, *Waiting on a pull request*; `np-ship/SKILL.md` §5; `np-carry/SKILL.md` §4; the steward, in the second pull request. Amends RUL-p821-1 |
| RUL-p1000-6 | **"Move slow tests to CI".** The author asked during the chore: "Landing also takes considerable time. If there is a way to speed it up to ~2 minutes that would be ideal." A land took 6 to 7.5 minutes, 5.5 of them the push gate's tests. Offered this (*the recommendation*), estimated at 2 to 2.5 minutes a land with about 200 test functions run only on CI, and every test on CI alone, at about 1 minute, the author chose this | The push gate leaves to CI each test of Tiers 1 and 2 that costs 1.5 s or more, with its share of the fixtures it shares; a recorded list names them. The land builds the documentation beside the gate. CI's legs and the nightly run keep every test, so each still runs before a merge, and a break of a listed test is found after the push | §7.6; `tests/README.md`; `CLAUDE.md`; `.claude/scripts/land.sh`, in the third pull request. Replaces RUL-p822-2's limit |
