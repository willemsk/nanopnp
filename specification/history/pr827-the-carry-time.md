---
type: Ruling Record
title: "8.2 p827: The carry's time, agreed 11 December 2026"
description: "Records the author's rulings at the chore of pull request 827, which measured why a carried work package takes so long: a mid-package land runs a light gate and overlaps the next helper, a worktree keeps rebuilding its ignored files, a done criterion names the changed screens' tests, and VER-78's grid is split for CI."
---

#### 8.2 p827: The carry's time, agreed 11 December 2026

The author's statement on 11 December 2026, given to `/np-chore` on branch
`claude/dazzling-gates-ytvpfu`, in the author's words: "Find why a carried work package takes so long,
and propose the changes that cut it most". Its evidence was WP8.09's `/np-carry` session of the same
day. The chore measured that session's costs on the 4-core cloud host
([the study](../../docs/project/carry-time.md)):

- A land takes about 5.3 min, of which the push gate is about 280 s and its pytest step 264 s. No
  helper runs meanwhile.
- CI's pull-request legs run every test the gate runs.
- `test_gui_screens.py` holds one worker for 493 of the browser tests' 500 s.
- A fresh worktree costs about 47 s.

The chore then put four questions to the author with `AskUserQuestion`. Each ruling below is made by
a later chore; this one changed only a builder's own test runs (`np-implement/wp.md`).

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p827-1 | **A mid-package land runs a light gate, and the next helper starts while it runs.** The author chose "Both" (*the recommendation*) over the overlap alone, the light gate alone, and neither. Asked: each land waits for the full push gate and no helper runs meanwhile, about 32 min on WP8.09 | A land before the last one of a package runs lint, types, the front end, the self-test, the `records` tests and the test files the branch changed, and the next helper starts from the committed head while it runs. The full per-push selection less the `ci` tests runs at the last land before the review. A fault in a test the branch did not touch is found by CI after the push, not before it; a failed land reaches the helper then running | Open: a chore that amends §8.4.4, §8.2.56 BF11's wait on the land, RUL-p817-2's overlap, RUL-p822-2, §7.6's per-push and timings NOTEs, `np-carry/SKILL.md` §4, `helper.md`, `gate.sh` and `land.sh` |
| RUL-p827-2 | **A helper's worktree keeps rebuilding its ignored files.** The author chose "Keep rebuilding" (*against the recommendation*, which copied the main checkout's `.mypy_cache` and, where the lock matched, `web/node_modules`) over that and copying the type-check cache alone. Asked: a fresh worktree spends 27 s on its first type check and 19 s installing the front end's packages | RUL-p817-2's "rebuilt, not copied" stands; a helper's start costs about 47 s | None: RUL-p817-2 stands |
| RUL-p827-3 | **A done criterion names the tests of the screens its item changes.** The author chose "Name the screens" (*the recommendation*) over keeping whole files. Asked: WP8.09's items 4 and 6 named all of `test_gui_screens.py`, 146 browser tests, though each changed Meso alone | A plan's item that changes a screen names that screen's tests (as `-k meso`) as its done criterion; CI still runs the whole file before the merge. A break of another suite's screen is found by CI, not by the builder | Open: a chore that amends `np-plan/write.md`'s done criteria |
| RUL-p827-4 | **VER-78's grid of every state by every screen is split across files, so that no CI worker holds it whole.** The author chose "Split the grid" (*the recommendation*) over leaving it. Asked: CI's Tier 1 leg spreads tests a file at a time, and `test_gui_screens.py` sets the browser tests' wall time | The grid's tests move, unchanged, into files of one or two states each; each CI run of a pull request is about 3 min shorter. The traceability matrix's FR-31, FR-33, FR-34 and FR-35 rows name the new files | Open: a chore that splits `tests/tier1/test_gui_screens.py` and amends the traceability matrix |
