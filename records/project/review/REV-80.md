---
id: REV-80
title: A source change selects every process-starting test file, so the commit hook misses its 60 s budget
area: performance
severity: medium
status: fixed
ruling: '[WP44](../../plans/phase-4/wp44-simplify-the-loop.md)'
---

# REV-80 — A source change selects every process-starting test file, so the commit hook misses its 60 s budget

*Area:* performance. *Severity:* medium. *Found:* [WP43](../../plans/phase-4/wp43-development-loop.md) item 2.

**Measured.** On 4 cores, Python 3.14.6, with a map recorded on the commit's parent, a planted body
change through the hook took 115 s in `rectification_ratio` (866 tests in 40 files; 8 tests call it)
and 155 s in `total_current` (1,012 tests), against §8.2.10 J7's 60 s and WP43 D5's predicted 30 to
50 s. D4 selects every test that starts a process on any change under the source root, and selection
is by whole file: 151 tests in 30 files, which alone take 64.7 s of wall time. 25 of the 30 files
start a Python child that imports the package; the rest start `git`, `bash` or `apbs`. The cost is
the whole-file widening of a few process-starting tests into slow files (`test_backend_registries.py`,
`test_val06_ring.py`'s setup, `test_sweep_plan.py`, `test_examples_plan.py`).

The same rule sets the push gate's follow-up floor: with `--extended`, the process starters include
the example walks, example 07 (477 s) among them, so a one-line docstring change in `post/qoi.py`
followed up in 685 s (955 tests in 50 files) against 966 s for the full run (WP43 item 3, both under
a parallel agent's load).

At the close (WP43 item 10, tree `4d9c306`, quiet machine, map of the same tree), a one-line
body change took 136 s in `post/qoi.py` (1,016 tests), 207 s in `physics/poisson.py` (1,260 tests)
and 234 s in `io/case.py`, which fell back (REV-81). All three miss the budget beyond its 90 s
margin.

**Open.** Either route keeps the selection sound: trace the Python children (the recorder carried
into the child through its environment), so a child is a set of functions rather than "anything";
or move each process-starting test that does not need its file's module fixtures into a file of its
own. A third, re-setting the budget, is the author's (J7).

**Fixed.** By removal ([WP44](../../plans/phase-4/wp44-simplify-the-loop.md), §8.2.11 L2): the commit hook runs all of Tier 1, so no
process-starting test is selected or widened and no commit falls back. The recorder, selector and map are deleted.
