# Code review wp0.1015-2: most browser tests moved to component tests, the one review of the three parts

2026-12-23 · PRs #1027, #1028 and #1045, a stack reviewed as one (RUL-0.1015-5), base `3ce3555e`, head `bad701d1` ·
scope: `git diff 3ce3555e...bad701d1` against
[`docs/plans/standalone/wp0.1015-browser-tests-to-component-tests.md`](../plans/standalone/wp0.1015-browser-tests-to-component-tests.md),
VER-122 and the `VER-` rows whose tests moved, §7.1, §7.6, RUL-0.1015-1 to -5 and `.claude/rules/tests.md` · reviewer:
`np-reviewer`, Opus 5.6; the `/code-review` hunt gave three leads · status: completed.

Checks run: the names of the base's 364 browser tests against those of the head, `web/tests/` and Tier 1; the removed
tests read beside the component tests and the Tier 1 tests that take their place; `web/tests/answers/` judged by its
recorder and its guard, not line by line. Tests run after the fixes: the eight `tests/tier1/gui/test_gui_*_side.py`
files the fixes changed, 469 passed; `web/tests/views/map.test.ts`, 27 passed; the tests of the fixed waits, 5 passed.
The assertions added were run against copies of the tree, each with one fault in the server of the kind their finding
describes, 37 in all: 35 failed the test meant for them, two of those only once the test made their write, and the other
two removed a topic that the same write names again, which changes nothing a page shows. No gate, no whole tier or
suite, no `--nightly`.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `web/tests/suites/study.test.ts:1516`; specification axis (VER-121 (k)). Hunt lead 1 | Confirmed. The test writes `quiet: true` on the note `progress` itself, and VER-122's outline reads a flag as "a switch", so a server that stopped marking the note would have every Newton step read aloud with no test failing | Fixed: `test_ver121_k_the_steps_of_a_run_and_the_counts_of_a_sweep_…` reads the flag of a running entry, a record and a sweep |
| 2 | Important | `web/tests/suites/study.test.ts:1255`; specification axis (VER-112 (l)). Hunt lead 2 | Confirmed. No Tier 1 test read *Show result*'s folder or a queue entry's `result`, so a button that named another run would pass | Fixed: `test_ver112_l_show_result_and_a_queue_lines_result_…` checks the record, both points of a sweep and a build, which has none |
| 3 | Important | `web/tests/suites/*.test.ts`, each file's `answering`; specification axis (IF-09, VER-104 to VER-107, VER-112, VER-120, VER-121). Hunt lead 3, and the rest of its class | Confirmed, in every suite and not Meso's alone. A component test names the topics of a write itself. A server that named too few would leave another open view on what it showed before, and only a few writes had their topics checked | Fixed: `tests/gui/gui_heard.py`'s `redrawn` compares the page's reads before and after a write and fails where a changed one is read again on none of the topics named. A test a suite covers Meso, Molecular, Continuum, Physics, Study, Analysis, the Library and the frame's writes of models and studies. The ends of Meso's drawing and measure, and Molecular's shown frame, are checked in the tests that had them |
| 4 | Minor | `web/tests/suites/meso.test.ts`, the outline's edit; specification axis (VER-117 (k)) | Confirmed. The recorded state holds no edit, so the test writes the map's and *Vertices*' `writes`, `edits` and tools itself, and no Tier 1 test read them | Fixed: `test_ver117_k_an_edit_held_names_the_write_of_each_tool_and_cell_…` |
| 5 | Minor | `web/tests/frame/layout.test.ts:129`; specification axis (VER-102 (q)) | Confirmed. `verdict: true`, which puts a note in the pane's footer, is written by the test, and no Tier 1 test read it of a suite's refusal | Fixed: asserted of Molecular's, Meso's, Continuum's and Study's refusals, in the tests that had them |
| 6 | Minor | `src/nanopnp/gui/workbench/frame.py:705`; specification axis (VER-108 (j)) | Confirmed. That a run's line in the queue names the study and `study:runs` was checked by the browser test alone | Fixed: asserted in `test_ver110_f_…` |
| 7 | Minor | `web/tests/views/map.test.ts:819`; physics and numerics axis (a tolerance relaxed; `.claude/rules/tests.md`) | Confirmed. The span of a log or symlog bar was held to its ends' coordinates within 10⁻¹² of each; the moved test allowed 10⁻⁹, and measured the drawn range's 10⁻⁶ on the larger end for both | Fixed: 10⁻¹² of each coordinate, or of 1 where it is smaller, and 10⁻⁶ of each end. It passes |
| 8 | Minor | `CONTRIBUTING.md:177` and `:233`; standards axis | Two lines of the new text ran to 146 and 152 characters | Fixed: wrapped |
| 9 | Important | `web/tests/page.ts` and `web/tests/mount.ts`, a write; specification axis (IF-09) | Confirmed as a gap, with no fault today: no source of the server or the page changed. The page's stand-in takes a write of any name with any values. The server refuses one whose name it does not hold, or whose values do not bind to the handler's arguments (`app.py:350`). The browser tests met that at each write; now a renamed argument, such as `key` of `meso/pick`, passes the component test, which asserts the old name, and Tier 1, which calls the handler by place | Left to the author by the review, then fixed on the author's word of 23 December 2026 ("Resolve the open item as well."), as [REV-0.1015-1](../project/review/REV-0.1015-1.md) says: `web/tests/writes.json` holds the arguments of each write, recorded from the handlers registered; VER-122 (f) holds it to them; and both stand-ins fail a test that sends a write it does not admit (VER-122 (g)). The commit of the fix is its own, after this report's |

Fix commit: the commit that adds this report. `.claude/rules/tests.md` now says to check in Tier 1 what a component test
writes by hand, and `tests/ci_tests.txt` lists the seven new tests over 1.5 s, by hand until `just ci-tests` next records
it.

## Checked and found true

- **No test was dropped.** Of the base's 364 browser tests 66 stay, and each of the other 298 has its name in
  `web/tests/` or Tier 1.
- **What a component test draws from.** The recorder and the guard ask the server for each answer by the same steps, on
  a server never written to. An answer the page asks for and no folder holds fails the test by its name.
- **The outline (VER-122 (c))** reads a flag by its kind and not its value, as its row says. Comparing flags by value
  would change the row and would not reach a note that no recorded state holds, so findings 1, 4 and 5 are closed where
  the server makes the value.
- **Tolerances.** Apart from finding 7, each comparison moved keeps its tolerance or a tighter one.
- **The waits.** `test_fixed_waits.py` refuses a timer in `web/tests/`; no test there is skipped or focused.
- **The gates.** The push gate runs the untagged component tests where the change reaches the workbench, and CI's legs
  run them all (RUL-0.1015-3, RUL-0.1015-4).
- **Licences and layers.** Vitest and its Playwright provider are development packages of `web/`, and enter no wheel
  (CON-09). No form, flux or specified number changed.

## Second look: the fix of finding 9

2026-12-23 · base `fbd286790`, head `5d9a9250e`, read on its own diff · reviewer: `np-reviewer`, Opus 5.6; no hunt. What
the 112 handlers registered take was asked again and equals the file committed. Tests run after the fixes:
`writes.test.ts` and the seven files of `web/tests/views/`, one at a time, and VER-122 (f)'s six, all as they should be.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 10 | Minor | `web/tests/answers.ts:36`; specification axis (VER-122 (g)) | Confirmed. The server hands every handler its `context`, so it refuses a value of that name even for the five writes that take others; the stand-ins let it pass | Fixed: `unadmitted` refuses it, a line of `writes.test.ts` says so, and the recorder asserts it of each handler |
| 11 | Important | `web/tests/mount.ts:218`; specification axis (VER-122 (g)) | Confirmed. The view's stand-in looked for a refused write at once as the test ended. One sent only after an earlier write was answered, as the map queues its own, came later and passed: a test made to do so passed | Fixed: after the test it waits a frame, and for each write still being answered, before it looks. The same test then failed, by the write's name |
| 12 | Important | `web/tests/writes.test.ts:29` and `:41`; physics and numerics axis (a test that passes for the wrong reason) | Confirmed. `test.fails` passes whatever the failure, so a table not drawn, or any other error, passed them | Fixed: the file holds each test's own failure to the text that names the write and the argument |
| 13 | Minor | `specification/07-verification/01-strategy.md:35`; the plan's Outcome; standards axis | A line of the NOTE ran to 180 bytes, over the 120 characters of the file, and the plan still said that one finding "is left open" | Fixed: wrapped, and said as past |

Checked and found true: a required, an optional and an unknown name, a value left undefined, a file part and a wrong
plugin are judged as the server judges them; the page's stand-in keeps a refused write whatever its caller does with
the answer, waits for the page to be quiet before it looks, and checks `frame/workspace` too; every file that opens the
page calls `fresh`, which registers that check. The limit REV-0.1015-1 records, five writes that take any name, is the
server's own.
