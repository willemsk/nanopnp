---
id: REV-0.1015-1
title: "The component tests' stand-ins for the server accept a write it would refuse"
area: workbench
severity: medium
status: open
ruling: none; owned by Phase 8, the current phase; found by WP0.1015's review
---

# REV-0.1015-1: a component test's stand-in takes any write

*Area:* workbench. *Severity:* medium. *Found:* WP0.1015's review of its three parts,
[finding 9](../../code_reviews/wp0.1015-2.md).

`web/tests/page.ts` and `web/tests/mount.ts` take a write of any name with any values. The server refuses one whose name
it does not hold, or whose values do not bind to the handler's arguments (`src/nanopnp/gui/workbench/app.py`). The
browser tests that moved met that refusal at each write. Now a renamed argument, such as `key` of `meso/pick`, passes
the component test, which asserts the old name, and Tier 1, which calls the handler by position, wherever no remaining
browser test sends that write. The review found no such fault: no source of the server or of the page changed.

*Recommendation:* add `web/tests/writes.json` with each write's required and optional arguments, a Tier 1 test that
holds it to the signatures of the registered handlers, and a check in both stand-ins that fails a write the file does
not admit. It needs a run of every component test.
