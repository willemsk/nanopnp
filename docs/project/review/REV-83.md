---
id: REV-83
title: The longest-first test order is inert under xdist file scheduling
area: performance
severity: low
status: fixed
ruling: '[WP43](../../plans/phase-4/wp43-development-loop.md)'
---

# REV-83 — The longest-first test order is inert under xdist file scheduling

*Area:* performance. *Severity:* low. *Found:* [WP43](../../plans/phase-4/wp43-development-loop.md) item 10.

**Measured.** WP43 D8 collects files longest first so that `--dist loadfile` would start example 07
first. pytest-xdist re-sorts the files by their number of tests unless `--no-loadscope-reorder` is
passed, so the order only breaks ties. On a quiet machine, `--extended` without coverage on 4
cores took 534 s and 512 s with the order, 477 s without it and 474 s with the order and
`--no-loadscope-reorder` (`knowledge/07-software-stack/12-the-suites-blas-threads-buy-nothing.md#122-where-the-time-goes-on-314-and-coverages-sysmon-core`): within the spread of like runs, and every run
bounded by example 07's 421 to 477 s. The shards' bin-packing reads the same record and is
unaffected.

**Fixed.** The sort is dropped from `tests/conftest.py`: collection keeps pytest's own order (`--ff`, `--nf` and fixture grouping stand), and `tests/durations.json` serves the shards' packing alone (`knowledge/07-software-stack/12-the-suites-blas-threads-buy-nothing.md#122-where-the-time-goes-on-314-and-coverages-sysmon-core`).

**Also found in review.** The same sort in `tests/conftest.py` runs `trylast` over every item, so it
overrides the order that `pytest --ff` and `--nf` produce and undoes pytest's own fixture-grouping
reorder, for no measured gain. Dropping the order settles both.
