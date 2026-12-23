---
id: REV-0.1015-1
title: "The component tests' stand-ins for the server accept a write it would refuse"
area: workbench
severity: medium
status: fixed
ruling: none; found by WP0.1015's review and fixed in its part 3, 23 December 2026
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

**Fixed** on 23 December 2026, on the author's word: "Resolve the open item as well."

- *The file.* `web/tests/writes.json` holds, for each write of the workbench and of the two fixture plugins, the
  arguments it must be sent, those it may be, and whether it takes others. `uv run just web-answers writes` records it
  from the handlers registered, by asking the server's own check (`_unbound` of `app.py`) of each argument, so the two
  rules are one.
- *The Tier 1 test.* VER-122 (f) compares the file with the handlers and needs no front end built. With `key` of
  `meso/pick` renamed in the source it failed, naming the write and both names.
- *The stand-ins.* Both refuse a write the file does not admit and fail the test that sent it, naming the write and the
  argument (VER-122 (g), `web/tests/writes.test.ts`). With the file recorded from the renamed handler, the test that
  presses a row of Meso's table failed. With the shared table sending `id` for `key`, so did its own tests.
- *No other way through.* A test cannot let a write pass that no handler takes. A new fixture plugin is named in `SITES`
  of `tests/gui/gui_answers.py`, and its writes are recorded like the workbench's.
- *What it does not see.* `analysis/cut`, `analysis/dataset`, `analysis/ends`, `analysis/probe` and the gallery's
  `select-vertices` take an argument of any name, on the server too, so a misspelt optional one passes both.
