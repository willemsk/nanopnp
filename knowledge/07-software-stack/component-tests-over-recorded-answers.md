---
type: Library Behaviour
title: Component tests over recorded answers
description: How Vitest 5.1.2's browser mode draws the workbench's views and its whole page with no server, where it differs from a real page, and what a test costs there.
tags:
- software
- library-behaviour
- testing
- gui
sources:
- id: wp1015
  resource: records/plans/standalone/wp0.1015-browser-tests-to-component-tests.md
  title: WP0.1015 plan, the Grounding of D2, D3 and D5 and the Implementation details
- id: wp1505
  resource: web/vitest.config.mjs
  title: The arguments of the component tests' browser, found at WP15.05
generated:
  by: claude-code
  at: '2026-12-23T00:00:00Z'
verified:
- by: process:the 310 component tests, twice whole at WP0.1015's item 21 and three times at item 23
  at: '2026-12-23T00:00:00Z'
---

## Component tests over recorded answers

A component test of `web/tests/` draws one view, or the whole page, in a headless Chromium over answers recorded from
the workbench's server (§7.1). Vitest 5.1.2 runs it in its browser mode through Playwright 1.65.2, and
`web/vitest.config.mjs` holds the configuration that the points below explain. VER-122 holds the answers to the
server's.

### What the stand-ins for the server refuse

`web/tests/page.ts` and `web/tests/mount.ts` take the server's place. Like it, they refuse a write whose name no plugin
registers or whose arguments do not bind to its handler, and the test that sent it then fails by the write and the
argument. They read `web/tests/writes.json`, which `uv run just web-answers writes` records by asking the server's own
check of each argument of each handler registered **[tested:
tests/tier1/gui/test_gui_answers.py::test_ver122_f_each_write_is_recorded_with_the_arguments_its_handler_takes]**. A
handler that takes `**kwargs`, as `analysis/cut` does, admits any name there and on the server. The values themselves
are not checked, nor is what the write then does: that is Tier 1's.

### What the configuration needs

- **The packages the page imports are listed** in `optimizeDeps.include`. Vite otherwise finds one during the first run,
  builds it, reloads the page and fails the file that needed it **[verified][^wp1015]**.
- **`NODE_ENV` is defined as `development`.** Vitest sets `test`, under which React Aria's virtualiser draws every row
  of a list whatever its box and reads a `process` that no browser has, which took the frame down
  **[verified][^wp1015]**.
- **Mol\*, KaTeX and the tokens are sent as they lie,** by a middleware: Vite rewrites a script that it serves itself
  **[verified][^wp1015]**.
- **`expect.poll` waits 30 s,** as every other wait does (`web/tests/patience.ts`). Its own limit, 1 s, is shorter than
  one draw on a busy computer, and 10 s ran out on CI **[verified][^wp1015]**.
- **A trace's folder is set in the configuration.** With `--browser.trace=retain-on-failure` alone, a trace goes to
  `__traces__/` beside the test file **[verified][^wp1015]**.

### What differs from a real page

- **A click by role or name can wait 30 s and fail.** `userEvent.click` and `getByRole` misread the name of an element
  whose style adds a glyph with a spoken text, `content: "▲" / ""`, as each table head here has. `web/tests/browser.ts`
  therefore clicks with the real mouse at the middle of the element's box (`press`), and reads a spoken name by
  Playwright's own reading, through a command **[verified][^wp1015]**.
- **The mouse's place is the browser's page, not the test's.** The test runs in a frame, so a command that drives
  `page.mouse` adds the frame's box to each point **[verified][^wp1015]**.
- **A test cannot reload its page:** the reload ends the test's own frame. A claim about a reload stays in the browser
  suite **[verified][^wp1015]**.
- **Files that one worker runs share `sessionStorage`,** so the page would open on the place that an earlier file left;
  `openPage` clears it first **[verified][^wp1015]**.
- **The real clipboard asks for a permission and is one for every worker,** so the tests stand in for it
  **[verified][^wp1015]**.
- **Mol\* reads its files with `XMLHttpRequest`,** as the page sends its uploads. A stand-in for that class must leave
  every address but the uploads' to the browser, or no molecule loads **[verified][^wp1015]**.
- **A click made while Mol\* turns its camera can find no residue.** A test waits until the molecule rests before the
  next one **[verified][^wp1015]**.
- **A key's scroll can be lost on a busy computer.** Chromium animates the scroll of an arrow key, and drops the
  animation, and the scroll with it, where the frame after the key takes about 0.15 s or longer. A plain scrolling `div`
  with none of the workbench's code loses it alike, and the next press scrolls. The tests' browser therefore starts with
  `--disable-smooth-scrolling` **[verified][^wp1505]**.

### What a test costs

- **A view alone,** after its file's first test: a table 0.05 s, a plot 0.02 s, a WebGL field map 0.07 s, a drag on a
  plot 0.2 s, a Mol\* molecule 1.8 to 2.4 s in software rendering. The same views' browser tests took 3 to 21 s on CI
  **[verified][^wp1015]**.
- **The whole page** starts in 1.7 s, once in a file. Taking it back to its start before each test costs 0.3 to 1.1 s,
  of which 0.3 s waits out the save of its layout **[verified][^wp1015]**.
- **The processor is the limit,** not the number of workers: 180 tests took 178 s on three workers and 179 s on four, on
  four cores. The 310 of WP0.1015's item 21 took 310 s twice, alone on those cores, and the 211 of at most 3 s took 78 s.
  Once every wait asked again for what is still drawn, all 314 took 334 s and the 205 of at most 3 s took 85 s, one run
  each **[verified][^wp1015]**.
- **A trace of every test makes the suite about a third longer,** though `retain-on-failure` keeps only the failed
  ones': alone on the four cores it took 336 s and 347 s with it and 258 s without, one to two runs each. CI therefore
  runs only the failed files again with a trace **[verified][^wp1015]**.
- **A CI runner takes 1.4 to 1.9 times as long as those cores:** without the trace, the two legs' tests took 474 to
  640 s together in five runs, a median of 544 s; with it, 629 s in one job **[verified][^wp1015]**. Vitest's
  `--shard` cuts the files by their number, so `web/vitest.config.mjs` cuts them by their recorded times **[verified][^wp1015]**.
- **Neither `jsdom` nor `happy-dom` replaces the browser.** `jsdom` lacks the `ResizeObserver` that the table's view
  constructs, and neither lays out a page or draws WebGL **[verified][^wp1015]**.

What the change did to CI's browser legs is in *Where the per-push suite's time goes*
([The browser tests on CI's runners](where-the-per-push-suites-time-goes.md#the-browser-tests-on-cis-runners)).

[^wp1015]: [WP0.1015's plan](../../records/plans/standalone/wp0.1015-browser-tests-to-component-tests.md), the Grounding of
    D2, D3 and D5 and the Implementation details, measured on the 4-core cloud host with Chromium build 1243.
[^wp1505]: The browser's arguments and the comment on them in `web/vitest.config.mjs`, found at WP15.05 on 31 December 2026,
    as VER-129 (f) failed on a loaded one-core host.
