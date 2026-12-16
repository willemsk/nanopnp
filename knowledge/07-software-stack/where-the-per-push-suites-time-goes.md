---
type: Measurement
title: Where the per-push suite's time goes
description: What the commit hook and the push gate cost on the 4-core cloud host before and after the gates' selections were ruled, which tests carry the time, and what a browser test spends on a fresh browser context.
tags:
- software
- testing
- gate
sources:
- id: pr822
  resource: specification/history/pr822-the-gates-selections.md
  title: The gates' selections, the chore of pull request 822
generated:
  by: claude-code
  at: '2026-12-11T00:00:00Z'
---

## Where the per-push suite's time goes

Measured on the 4-core cloud host on 10 and 11 December 2026, before at `e08f578` and after at
`24141b1`, with the push gate's
environment: `-n auto --dist loadfile`, one BLAS thread per worker, `NPY_DISABLE_CPU_FEATURES` set
**[verified][^pr822]**.

### Before the gates' selections

- **Tier 1 alone**, the commit hook's selection where no browser launches: 177 s wall, 528 s of test
  time. The 114 tests of 1 s or more carry 413 s of it; the 2,000 or so under 0.3 s carry 44 s
  **[verified][^pr822]**.
- **The per-push selection with the front end built** and a browser found, as `gate.sh run` ran it:
  635 s wall, 2,383 s of test time. The browser tests of VER-78 and VER-101 to VER-106 carry 1,099 s,
  and VER-78's file of the first shell, which then held its states' grid whole, alone 523 s: `--dist
  loadfile` keeps a file in one worker, so that file set the wall time. Tier 2 carried 710 s, the rest of Tier 1 573 s **[verified][^pr822]**.
- **CI**, on pull requests of 10 December 2026: the tier-1 leg, browser tests included, took 11 to
  18 minutes; the tier-2 leg about 5 **[verified][^ci]**.

### After

The commit hook runs no test (RUL-p822-1). The push gate leaves out the 254 tests marked `ci`, 236
browser tests and 18 Tier 2 tests of 15 s or more with those that share their module fixture
(RUL-p822-2). The commit hook took 1 to 2 s, and the whole push gate 226 s and 245 s in the lands of
`24141b1` and `452cb2b`: lock, lint, types, the front end's build, pytest and the self-test. Its pytest stage, run apart with
`--durations=0`, took 219 s wall, 804 s of test time at 92 % of the four workers. The largest files
left are the two that seed the vendored 2WCD, `test_models.py` (51 s, its protonation) and
`test_project.py` (46 s, its structure, contour and mesh), the only per-push users of those seeds
**[verified][^pr822]**.

### A browser test's fresh context

Each VER-78 test opens a page in a new browser context, so the workbench's script bundle loads cold:
about 1.2 s of a 2 to 4.5 s test. Over the 33 screens of one state, with the cookie taken by a
request instead of a first page load, the screens took 74 s against 88 s; with one context shared by
the state's screens, 55 s. A Mol* screen still spends about 2.5 s drawing its molecule in SwiftShader
**[verified][^pr822]**.

[^pr822]: Measured by the chore of pull request 822 in this container
    ([its record](../../specification/history/pr822-the-gates-selections.md)): pytest's
    `--durations=0` over the commit hook's and the push gate's selections, before and after, and a
    Playwright script that timed each navigation of the `charged-tube` state's screens.

[^ci]: The `tests (tier1)` and `tests (tier2)` jobs of CI runs 48530301513 and 48658196229 on 10 December 2026,
    from the GitHub API's job start and end times.
