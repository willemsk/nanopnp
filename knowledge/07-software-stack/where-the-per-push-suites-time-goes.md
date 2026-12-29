---
type: Measurement
title: Where the per-push suite's time goes
description: What the commit hook and the push gate cost on the 4-core cloud host before and after the gates' selections were ruled, which tests carry the time, what a browser test spends on a fresh browser context, what CI's browser tests took before and after WP8.30's conversion, and what they and the component tests took once WP0.1015 had moved most of them.
tags:
- software
- testing
- gate
sources:
- id: pr822
  resource: specification/history/pr822-the-gates-selections.md
  title: The gates' selections, the chore of pull request 822
- id: wp830
  resource: records/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md
  title: WP8.30 plan, D10 and the Outcomes of items 2, 7 and 14
- id: wp1015
  resource: records/plans/standalone/wp0.1015-browser-tests-to-component-tests.md
  title: WP0.1015 plan, D3 and criterion 5
- id: wp819
  resource: records/project/review/REV-p822-1.md
  title: REV-p822-1, closed by WP8.19's item 42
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

### The slowest tests left to CI

By 22 December 2026 the push gate had grown to 329 to 399 s in five lands, and a land to 370 to 440 s.
Its pytest stage took 332 s wall, 1,229 s of test time: 800 s in the tests themselves and about 400 s in
fixtures shared by a module or a session. Lint, types, the front end's build and the self-test took 12 s
together. Leaving out the tests over 2 s by pytest's `--durations` saved less than their sum, 162 s wall of
332 s, because the set-up of a shared fixture moves to the next test that uses it **[verified][^pr1000]**.

`tests/ci_selection.py` therefore splits each shared fixture's time among its users and leaves out a test
that costs 1.5 s or more with its share: 194 of the 2,343 test functions when first recorded and 185 when
recorded again the same day, 11 of them new (RUL-p1000-6). With the first list the pytest stage
took 122 s wall, its four workers ending within 3 s of each other. With the documentation build
beside it the gate took 158 s and the land 164 s **[verified][^pr1000]**.

### The component tests before a push

Since WP0.1015 the push gate also runs the component tests of at most 3 s where a change reaches the workbench. In the
land of `deda55cc3` that stage took 120 s for 214 tests, pytest's 183 s, and the whole gate 320 s; the author had chosen
these tests on an estimate of about 6 minutes a push (RUL-0.1015-4). The stage takes longer than its tests did alone:
the 211 of an earlier head took 78 s, before their waits asked again for what is still drawn, and the stage took 96, 107
and 120 s in three lands. Nine more tests took over 3 s in a later run of them all and were tagged `ci`; the 205 left
took 85 s, run alone **[verified][^wp1015-after]**.

### A browser test's fresh context

Each VER-78 test opens a page in a new browser context, so the workbench's script bundle loads cold:
about 1.2 s of a 2 to 4.5 s test. Over the 33 screens of one state, with the cookie taken by a
request instead of a first page load, the screens took 74 s against 88 s; with one context shared by
the state's screens, 55 s. A Mol* screen still spends about 2.5 s drawing its molecule in SwiftShader
**[verified][^pr822]**.

That gain has gone since a test walks a suite in one page: the seven walks of the same state took 25.1 and 24.5 s
with a context each, and 24.6 and 25.1 s with one context between them **[verified][^wp819]**.

### The browser tests on CI's runners

A pull request's `tests (tier1)` leg ran the browser tests beside the rest of Tier 1 until WP8.30 moved
them to legs of their own. On the ubuntu runner `-n auto` gives two workers, since pytest-xdist counts
physical cores through psutil **[verified][^wp830]**.

- **Before WP8.30**, a fresh browser context, a server per file and fixed waits: three whole attempts of
  one run took 913, 1,224 and 931 s, a median of 931 s. Of the 30 slowest tests, 24 were browser tests
  and nine of them Molecular's. Attempt 2 ran the same seven slowest tests at 1.4 to 1.7 times attempt 1's
  seconds, so the runner, not the code, moved the time **[verified][^wp830]**.
- **Converted**, one Chromium and one server per state per worker and waits on conditions, the files where
  they stood: three runs of one code took 1,406, 1,083 and 922 s, a median of 1,083 s, 152 s over the
  931 s. Their slowest tests ran 1.2 to 2.0 times the first measure's, the tests that touch no browser
  among them (`test_models.py`'s set-up 70.37 s against 56.48 s), so three runs on shared runners do
  not resolve a change of that size **[verified][^wp830]**.
- **On four local workers** the conversion's gain shows: the frame's tests, split into four files, took 66
  s against 123 s for the one file before **[verified][^wp830]**.
- **The browser's download**, `playwright install --with-deps chromium`, took 38 s at its median. Cached
  under `~/.cache/ms-playwright` and keyed on Playwright's version, a hit took 19, 21 and 179 s with the
  system packages, which install on every run: the third fetched 22.7 MB from the runner's mirror at
  139 kB/s, as a miss also does **[verified][^wp830]**.
- **Cut into eight legs by each test's recorded time,** before WP0.1015 moved most of the suite to
  [component tests](component-tests-over-recorded-answers.md): in five runs of 23 December 2026, each of 406 tests,
  the slowest leg's tests took 308 to 370 s, a median of 340 s, and the eight legs' together 1,862 to 2,196 s, a
  median of 2,018 s. With each job's set-up the slowest took 374 to 568 s, a median of 416 s, and the eight together
  2,383 to 2,881 s, a median of 2,520 s **[verified][^wp1015]**.
- **Cut to two browser legs and two of component tests,** once 298 of the 364 browser tests had moved: in five runs of
  one head the same day, all passed, the slower browser leg's tests took 200 to 270 s, a median of 256 s, and the slower
  component leg's 249 to 336 s, a median of 295 s. The four legs' tests took 933 to 1,172 s together, a median of 950 s,
  under half of the eight legs' 2,018 s. With each job's set-up the slowest of the four took 319 to 381 s, a median of
  349 s, and the four together 1,178 to 1,407 s, a median of 1,208 s against 2,520 s. The slowest job of a ready pull
  request is now `tests (tier1)`, 401 to 620 s, a median of 440 s **[verified][^wp1015-after]**.

[^pr822]: Measured by the chore of pull request 822 in this container
    ([its record](../../specification/history/pr822-the-gates-selections.md)): pytest's
    `--durations=0` over the commit hook's and the push gate's selections, before and after, and a
    Playwright script that timed each navigation of the `charged-tube` state's screens.

[^pr1000]: The chore of pull request 1000, 22 December 2026, on the 4-core cloud host, before and
    after its third part: `gate.sh`'s own lines in the lands' logs, each stage timed apart, pytest's `--durations=0`,
    and each worker's first and last test.

[^ci]: The `tests (tier1)` and `tests (tier2)` jobs of CI runs 48530301513 and 48658196229 on 10 December 2026,
    from the GitHub API's job start and end times.

[^wp830]: [WP8.30's plan](../../records/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md),
    D10 and the Outcomes of items 2, 7 and 14: CI run 50072258545's three attempts, runs 50140001051,
    50147150031 and 50151799294, `tests (tier1)` from the step summary and pytest's `--durations=30`.

[^wp1015]: Measured for [WP0.1015](../../records/plans/standalone/wp0.1015-browser-tests-to-component-tests.md)'s
    criterion 5: CI runs 51284603090, 51285569390, 51287368062 (its second attempt), 51288123349 and 51288799301, all
    passed, the tests' time from the line `### tests (gui-k)` of each job's log and the job's from the GitHub API.

[^wp1015-after]: WP0.1015's item 23: CI run 51362528932 of `deda55cc3`, its five attempts read as those above; the push
    gate's own lines in three lands on the 4-core cloud host, the documentation build beside it; and `uv run just
    web-test '--tags-filter=!ci'` there, one run.

[^wp819]: Measured by WP8.19's item 42 in this container on 27 December 2026: pytest's `--durations=0` over
    `tests/gui/states/test_gui_states_charged.py`, two runs each way ([REV-p822-1](../../records/project/review/REV-p822-1.md)).
