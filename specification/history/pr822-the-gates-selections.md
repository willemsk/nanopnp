---
type: Ruling Record
title: "8.2 p822: The gates' selections, agreed 11 December 2026"
description: "Records the author's rulings at the chore of pull request 822: the commit hook runs no test, and the push gate runs the per-push selection less the tests marked `ci`, the browser tests and the heaviest Tier 2 benchmarks, which CI's pull-request legs run."
---

#### 8.2 p822: The gates' selections, agreed 11 December 2026

The author's statement on 10 December 2026, given to `/np-chore` on branch
`claude/dreamy-euler-3dujgn`, in the author's words: "The commit and push gates are taking very long
again (13 minutes!). I would like to get the commit gate in 30 s and the push gate in 4 minutes. Go
through all the tests and ask - is this test useful? - does it have to be in the gates? - can it be
made faster? Then act accordingly to speed up the gates." The chore measured both gates on the 4-core
cloud host: Tier 1 alone took 177 s, but once the front end is built, as every push gate builds it,
the browser tests of VER-78 and VER-101 to VER-106 run too, and the per-push selection took 635 s,
2,383 s of test time of which 1,099 s were browser tests and `test_gui_screens.py` alone 523 s in one
worker. CI's tier-1 leg took 11 to 18 minutes and its tier-2 leg about 5. It then put two questions to
the author with `AskUserQuestion`.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p822-1 | **The commit hook runs no test.** It runs the lock check, ruff, the format check, the records' check and mypy; every test waits for the push gate. The author chose "No tests at commit" (*against the recommendation*, which kept the Tier 1 tests under about half a second and left about 180 marked ones to the push gate) over that and keeping all of Tier 1. L2 ran all of Tier 1 at every commit: 177 s on the cloud host, whose hook finds no browser, and more where Playwright's own browser is installed and the front end built, as the browser tests then run too | A commit takes seconds; a broken test surfaces at the push gate, often after several commits. The front end's build and the Gmsh requirement leave the commit hook with its tests. Supersedes §8.2.11 L2 | §7.6's per-push NOTE and its front-end and Gmsh NOTEs; VER-74's row; `gate.sh`; `CLAUDE.md`; `CONTRIBUTING.md`; `tests/README.md`; `.claude/workflow/lanes.md`, in this commit |
| RUL-p822-2 *Its `ci` marking of the browser tests is replaced by RUL-8.30-4's suite, which the push gate does not select; its limit of 15 s, of Tier 2 alone, is replaced by RUL-p1000-6.* | **The push gate runs the per-push selection less the tests marked `ci`, which CI's pull-request legs run.** A test that takes the `browser` fixture, and every test of `test_gui_plugins.py`, carries `ci`; so does each Tier 2 test measured at 15 s or more, with a test that shares its module fixture. The author chose "Medium suite; CI runs the rest" (*the recommendation*: the only way to about 4 minutes without weakening or deleting a benchmark) over running everything made faster, about 7 to 8 minutes, or the browser tests only where the workbench changed. The push gate ran exactly CI's per-push selection (§8.2.11 L3; §8.2.13 N4) | The push gate no longer equals CI's selection: a break of a screen or of a heavy benchmark is found by CI after the push, and fixed before the merge as any red CI is. CI's legs and the nightly run are unchanged, so every `ci` test still runs before each merge, and N4's "every push runs" holds in CI. The push gate keeps `NANOPNP_REQUIRE_BROWSER=1`, though it runs no browser test, so that a front end the build left out fails the server tests it runs instead of skipping them | §7.6's per-push NOTE; VER-78, VER-101 to VER-106 (where each requires a browser); §8.4.4's restructuring rule; `pyproject.toml`'s markers; `tests/tier1/conftest.py`; `gate.sh`; `CLAUDE.md`; `CONTRIBUTING.md`; `tests/README.md`; `.claude/workflow/helper.md`, in this commit |
