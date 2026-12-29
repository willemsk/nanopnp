# Code review wp0.1015: Most browser tests moved to component tests, the plan's review

2026-12-22 · PR #1015, head `e7ab1bd` · scope: the plan
[`docs/plans/standalone/wp0.1015-browser-tests-to-component-tests.md`](../plans/standalone/wp0.1015-browser-tests-to-component-tests.md)
and its amendments (VER-122, its lines in Appendix A and the ruling record), against `SPECIFICATION.md`, RUL-0.1015-1 to
RUL-0.1015-3, RUL-8.30-4, the browser suite in `tests/gui/`, the front end in `web/`, Vitest 5.1.2's documentation and
`np-plan/wp.md` · reviewer: the main session of `/np-carry`, `code-review` at medium on the landed head, reporting only
(RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.6 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `e7ab1bd`, the fixtures and states of every moved test
among it. Two trials outside the repository, in the scratch copy of `web/` that the plan calls the spike: the tool's
powers, its traces and its storage; and the whole page with an upload's stand-in and `fresh()`, in the tests' order and
shuffled. One comparison: the seven fixture states built twice, apart, and the 570 reads of a walk over their tools
compared by the outline VER-122 (c) now defines. The plan's words counted by section. No test of the repository was run
but the `records` tests, and no gate: the land gates the tree.

## Findings

All ten are the review's, in its order; line numbers are the reviewed head's. Each was confirmed. None changes one of the
author's three choices, and none needed a new ruling.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 83; D4; criterion 3; VER-122 (b) | A round trip through a model passes a form whose field the server has since renamed. Confirmed: a renamed field id passes `ServedForm` | Fixed as first proposed: VER-122 (c) compares every recorded answer, with a model or none, with a live read of its state: keys, ids, columns, titles, labels and their order; (b) also reads the live answer by the index's model; (e) plants a renamed id, a dropped field and another model. Between the two builds all 570 reads agreed but `analysis/tree`, whose run folders the recorder now replaces. Criterion 3, D4 and the In brief say what is compared |
| 2 | Important | Line 236; items 1, 9, 11, 14 to 17 | Moved tests had no answers for their states. Confirmed by the fixture each asks for | Fixed: a folder is `<suite>/<state>/`, and *Implementation details* lists all of them with the item that records each and the tests that read it. A second state's tests stand in `<name>.<state>.test.ts`. The items and the lane table follow. The cap goes from 4 to 8 MB, for an estimate of 5 to 7 MB |
| 3 | Important | Line 232; item 1 | Answers with no model came from `shared`, whatever the folder's state. Confirmed: `states.py:share` adds two studies, a fork and a spare model | Fixed as first proposed: every answer of a folder comes from its own state, and so does the live read it is held to |
| 4 | Important | Line 193; D1; *What stays* | `ver102_x` asserts what a reload keeps. Confirmed; no other browser test covers a user's theme over a reload | Fixed: it stays, so 65 stay and 269 move. The reloads of `ver102_r_deleting_an_unused_model…` and `ver104_h` were read and are set-up alone: a changed answer and `changed` replace them |
| 5 | Important | Line 317; items 2 and 4 | Traces would lie beside the tests. Confirmed in the spike. A copy does reach `web/.vitest/`, as an attachment, but `actions/upload-artifact` leaves out a hidden folder by default, so nothing would have been uploaded | Fixed: `tracesDir` lies under `web/.vitest/`, which the flag was seen to keep; the failure's screenshots already do; the upload sets `include-hidden-files` |
| 6 | Important | Line 233; item 1 | The recorder could not be built from the helpers named. Confirmed | Fixed: the recorder is the guard's own fixture, run by pytest under `--record-answers`, as `ci-tests` is; `gui_server.fetched` gives the bytes to both. Neither resets its server, since a reset drops the refusal that `ver102_d` reads |
| 7 | Important | Line 287; D5; item 3 | `fresh()` left the frame's state. Confirmed | Fixed: `fresh()` takes back the store, the layout, the selection, the plugins' kept values and the window, and fails where the page's `state()` differs from its start. Built and run in the spike, shuffled too, at 0.1 to 0.5 s. The plan lists what it leaves; each moved file is also run shuffled |
| 8 | Important | Line 285; item 3 | An upload goes by `XMLHttpRequest`. Confirmed in `server.ts:upload` | Fixed: `openPage` replaces it, and a write in `writes` carries its files. The name and the bytes arrived in the spike |
| 9 | Important | Line 285; item 3 | `sessionStorage` outlives a test file. Confirmed in the spike with two files on one worker | Fixed: `openPage` clears it before the import. No component test claims anything of a reload, so none sets it |
| 10 | Important | Line 249; item 2 | Lanes would lack browser powers they may not add. Confirmed | Fixed: item 2 delivers two commands, `mouse` and `scheme`, and three stand-ins, for the clipboard, a download and a new tab, in a table with the tests that need each. The clipboard is a stand-in, because one real clipboard is shared by every worker. The lanes are barred from these files |

**What the fixes moved besides.** The estimate of the component tests rose from about a minute to a minute and a half,
because each test of the whole page first runs `fresh()`. The author ruled on a minute (RUL-0.1015-3) and was told that the
answer would change if it grew well beyond that, so D3 has a stage of over two minutes put to them, and the In brief says
the new figure. `Mounted` and `OpenPage` list the reads asked, and `openPage` takes a change to the answers it starts
on, both of which moved tests need. The guard's cases on `solved`, `shared` and the pore are marked `ci`, since those
states take 15 to 23 s to build.

## The word targets

With the fixes the plan holds about 7,300 words against a target of 3,500: 1,900 in the grounding, 2,250 in the details
against 1,000, and 3,180 elsewhere against 1,500. Before the review it held 5,503, 1,318, 1,205 and 2,980. The growth is
the grounding the review found missing, the table of folders, the table of browser powers and the steps of `fresh()`,
each a choice an implementer would otherwise make (RUL-p988-3).
