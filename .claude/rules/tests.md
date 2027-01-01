---
paths:
  - "tests/**"
  - "web/tests/**"
---

## Testing

A test's directory (`tests/tier{1,2,3,4}/`) determines its tier, and a browser test lives in
`tests/gui/`, the browser suite outside the tiers (§7.1; RUL-8.30-4). In Tiers 1 and 2 a file sits
in the folder named after the §5.1 subpackage it tests (RUL-8.30-5), by the first rule that holds: a
GUI test (`test_gui_*`) goes to `gui/`; the layering, backend, written-architecture and fixed-wait
guards to `architecture/`; Tier 2's `test_examples_*` to `examples/`; a file whose name, less
`test_`, is or begins with a subpackage's name and `_` to that subpackage; otherwise the subpackage
its `nanopnp.<sub>` imports name most (`nanopnp.case` counts as `io`, `from nanopnp import` as
`api`, `nanopnp_dev` as `validation`; `core` and `io` only when nothing else is named; ties by
§5.1's order). Each folder holds an `__init__.py`, and no two test modules share a name (VER-79). Every folder under `tests/` is a
package: import another test module or helper absolutely (`from tests.gui.gui_server import until`),
and reach the repository through `tests.REPOSITORY` or `tests.TESTS`, never through
`Path(__file__).parents[k]`.

| Tier | Content | Runtime | When |
|---|---|---|---|
| 1 | Unit and property tests (VER-01 … VER-11) | seconds | every push |
| 2 | Analytic benchmarks (VER-12 … VER-22) | minutes | every push |
| 3 | Cross-implementation comparison (VAL-01 … VAL-06, VAL-16, VAL-17) | hours | nightly, recorded not gated, except VAL-16 and VAL-17: a few of their points can fail the night, and their full set gates a release (§7.6) |
| 4 | Experimental reproduction (VAL-07 … VAL-14) | hours | before a tagged release; the measured currents and VAL-10 run in the full set of the comparison, where VAL-10 alone gates, and the nightly points are set beside the measured currents too (§7.6) |
| `gui` | The browser suite (VER-78, VER-101 … VER-113), in `frame/`, `states/`, `suites/` and `views/` | minutes | every pull request that is ready, in CI's browser legs; never in the push gate |
| `web/tests/` | The component tests (§7.1), in `frame/`, `suites/` and `views/`, with the stand-ins' own in `writes.test.ts`, run by `uv run just web-test` | a minute or two | every pull request that is ready, in CI's `web-` legs; the push gate where the change reaches the workbench, less those tagged `ci` |

*When* names what the push gate, CI and the nightly run start; the push gate leaves the
tests marked `ci`, most of them listed in `tests/ci_tests.txt`, to CI (§7.6; RUL-p1000-6). By hand,
run only the tests your change can affect (§8.4.2; RUL-p975-1; `CLAUDE.md`, *Testing*).

- **Where a GUI test goes (§7.1; RUL-0.1015-1):** Write a claim about the page as a component test in
  `web/tests/`, over recorded answers, and a claim about the server as a Tier 1 test in
  `tests/tier1/gui/`. Write a browser test in `tests/gui/` only where the claim needs the page and
  the server together: every tool of a state drawn from live answers; one edit and one build per
  suite, followed to the file or the store; what outlives a page (a reload, a second tab, a restart,
  a cut stream, a rebuild); an installed plugin, the console, Comment Mode and the QA agent; a file
  the server renders; and the window's picture.
- **Test scope (§7.1; §8.2.13 N1):** Write tests only for physics and numerics, core mechanisms,
  and licence/architecture guards (CON-10, CON-12, VER-61, VER-65, VER-79, and no forbidden backend
  imports). Keep a thin smoke test for each public entry point, and test refusals only when they
  enforce a numerical or physical gate.
- **Naming:** Make every new test's name (or first line) state the silent failure it catches—for
  example, `test_ver03_ion_wall_function_check_values`.
- **Identifiers:** Include a requirement identifier in a test name only when the requirement covers
  physics, numerics, or a core mechanism; code review verifies the remaining requirements (§7.1;
  N3).
- **Regression discipline:** Never relax an existing tolerance or weaken a kept test.
- **Debugging order:** Fix Tier 2 failures before investigating a Tier 3 discrepancy.
- **Offline execution:** Tests must require neither network access nor a COMSOL licence. Tier 3
  tests read archived reference data only.

## Determinism and speed

These rules govern every new or changed test, and above all the GUI, server and process tests. An
existing test that breaks one is brought into line when a session changes that test.

- **Wait on a condition, never on the clock.** A test waits with a deadline for the state it needs:
  a Playwright `expect(...)` assertion, `wait_for_function` on the state hook or a `data-*` ready
  attribute, or a polling loop that exits on the condition. It never synchronises with
  `time.sleep` or `wait_for_timeout`. A test about the passing of time controls the clock
  (Playwright's `page.clock`, or an injected time source) instead of waiting it out.
- **Use the browser tests' waits.** In `tests/gui/` and `tests/tier1/gui/`, a Python poll
  is `gui_server.until`, whose interval is the one `time.sleep` allowed there. A check that an
  action sent nothing waits for the action's end, then calls `gui_server.quiet(page)`, which waits
  until the page's state hook counts no request in flight (`pending` at 0). Ruff's TID251 refuses
  `time.sleep` in those files, and `tests/tier1/architecture/test_fixed_waits.py` refuses `wait_for_timeout`,
  `networkidle`, and any `time.sleep` text off a line marked `# noqa: TID251 - <reason>`. Mark
  such a line only for a poll that ends on its condition, and give the reason.
- **Write a component test over recorded answers.** `mountView` draws one shared view, and
  `openPage`, called once in a file's `beforeAll` with `fresh()` in `beforeEach`, the whole page.
  Assert the write the page sends, then change the recorded answer in the keys the write changes,
  call `changed`, and assert what the page draws. Wait with `expect.poll`, `expect.element` or
  `vi.waitFor`; `tests/tier1/architecture/test_fixed_waits.py` refuses a `setTimeout` or
  `setInterval` off a line marked `fixed-wait: <reason>`. Click with `browser.ts`'s `press`, because
  `userEvent.click` misreads the name of an element whose style adds a glyph. Where a test needs an
  answer that no folder of `web/tests/answers/` holds, or VER-122 fails on one, name its read in the
  folder's `index.json` and record the folder with `uv run just web-answers <suite>/<state>`; never
  write or edit an answer's file by hand.
- **Check in Tier 1 what a component test writes by hand.** The topics that a write names, a flag of
  a note and a run's folder are the component test's own there, so nothing says that the server
  sends them. Add the write to its suite's `…_names_the_topics_…` test, which
  `tests/gui/gui_heard.py`'s `redrawn` fails where a changed answer is read again on none of the
  topics named, and assert the flag or the folder beside it. A write's name and arguments need no
  such test: both stand-ins fail a test whose page sends what `web/tests/writes.json` does not
  admit, and VER-122 (f) holds that file to the handlers. Record it with
  `uv run just web-answers writes` after changing a handler's arguments, never by hand, and name a
  new fixture plugin in `SITES` of `tests/gui/gui_answers.py`.
- **Tag a slow component test `ci`.** One that takes over 3 s in a run of them all takes
  `{ tags: ["ci"] }` after its title: the push gate leaves it out, and CI runs it (§7.6;
  RUL-0.1015-4). `uv run just web-test --reporter=json --outputFile=<file>` gives each test's
  `duration` in ms, and `uv run just web-test '--tags-filter=!ci'` runs what the push gate runs.
- **Assert with auto-waiting checks.** After an action, a browser test asserts through `expect(...)`,
  which retries until the page settles, rather than reading an attribute once and comparing it. It
  never uses `networkidle`.
- **Keep tests independent.** A browser test opens its own context, unless its module shares one
  page across its tests. A test that shares a page, server or project with others resets the state
  it reads, or asserts in a way that cannot see a previous test's result. No test depends on the
  order of the tests before it.
- **Reset a shared server at entry.** Each worker keeps one browser and one server per state and
  fixture plugin (`tests/gui/conftest.py`'s `browser` and `servers`). A test on a shared server
  calls `gui_server.reset(served)`, then its suite's own reset, before it opens its page: `reset`
  stops the queue, puts back the project's files, reopens the project and restores the user
  settings. A test that changes the project's items or store, or reads the boot's refusal, takes
  `servers.private(...)`; a file whose tests walk the history or leave delayed calls takes a server
  of its own (`servers.get(..., own=<name>)`).
- **End every process the test starts.** A test that starts a process waits for it, reaps it, or
  ends it, and bounds each such wait. A child that the test's own process parents must be reaped,
  because a zombie reads as alive on macOS (see `knowledge/07-software-stack/`, *A zombie child
  reads as alive on macOS*). Ending a process tree must work on Windows, where `terminate()` and
  `kill()` do not reach children.
- **Respect file-time resolution.** A test that changes a file's time sets it with `os.utime` and
  moves it by at least 2 s (FAT's step; NTFS keeps 100 ns), never by 1 ns. A test whose result
  depends on files' order by time gives them times at least 2 s apart, or checks that ties break
  the same way on every platform.
- **Pin the bytes that are checked.** Any tree that a hash or a format checker reads has its line
  endings fixed in `.gitattributes` (note 14 of `knowledge/07-software-stack/`).
- **Stay within a time budget.** A browser test's body finishes in about 10 s once its fixtures are
  up, and a shared fixture's setup in about 30 s; the pytest-timeout bound of §7.6 is a ceiling for
  a stalled test, not a budget. A test over budget is split, or moved to a `*_side` test without a
  browser. It is marked `slow` only where another test on every push gates the same claim on the
  same kind of input (§7.6).
- **Test platform behaviour on every platform.** Processes, files, paths and line endings are
  exercised on Windows, macOS and Linux. Browser rendering is exercised on Linux only.
- **Fix a flaky test; never hide it.** A test seen to flake is fixed, or deleted if it guards
  nothing, before it is next changed. It is never given a blanket `xfail` or a skip, nor rerun until
  it passes (see *Regression discipline*).
