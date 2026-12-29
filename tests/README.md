# Test suite

One directory per verification tier of `SPECIFICATION.md` §7.1, and `gui/`, the browser suite
outside the tiers. The marker is applied by each directory's `conftest.py`, so placing a file
decides its tier or suite. Inside `tier1/` and `tier2/`, a file sits in the folder named after the
library's subpackage it tests (`mesh/`, `physics/`, `charge/`, …), with `architecture/` for the
guards and `examples/` for Tier 2's worked examples; the first rule that holds places it: a GUI test
(`test_gui_*`) goes to `gui/`; the layering, backend, written-architecture and fixed-wait guards to
`architecture/`; Tier 2's `test_examples_*` to `examples/`; a file whose name, less `test_`, is or
begins with a subpackage's name and `_` to that subpackage; otherwise the subpackage its
`nanopnp.<sub>` imports name most (`nanopnp.case` counts as `io`, `from nanopnp import` as `api`,
`nanopnp_dev` as `validation`; `core` and `io` only when nothing else is named; ties by §5.1's
order). No two test modules share a name (VER-79). Every folder is a package: a test imports another module absolutely (`from
tests.gui.gui_server import until`), and `tests/__init__.py`'s `REPOSITORY` and `TESTS` locate the
repository and this folder.

| Directory | Tier | Runtime | Frequency |
|---|---|---|---|
| `tier1/` | Unit and property tests (§7.2, VER-01 … VER-11) | seconds | every push |
| `tier2/` | Analytic benchmarks (§7.3, VER-12 … VER-22) | minutes | every push, except the walks marked `nightly` |
| `tier3/` | Cross-implementation comparison (§7.4): the published results (VAL-16, VAL-17), COMSOL fields where exported (VAL-01 … VAL-04), VAL-05, VAL-06, VAL-15 | hours | nightly |
| `tier4/` | Experimental reproduction (§7.5, VAL-07 … VAL-14) | hours | before a release |
| `gui/` | The browser suite, marked `gui` (§7.1; VER-78, VER-101 … VER-113): `frame/`, `states/`, `suites/`, `views/` and the helpers `gui_*.py` | minutes | every pull request that is ready, in CI's browser legs |

The workbench's component tests stand outside this folder, in `web/tests/` (§7.1). Each draws one view,
or the whole page, in a headless Chromium over answers recorded from the workbench's server, and
`uv run just web-test` runs them. A claim about the page alone is tested there, and one about the server
alone in `tier1/gui/`; the browser suite keeps what needs both together. CI runs them in `tests (web-1)`
and `tests (web-2)`, cut by each file's time in `web/tests/seconds.json`, and the push gate where the
change reaches `web/`, `src/nanopnp/gui/`, `docs/design/tokens.css` or `docs/javascripts/explainers/`, less
those tagged `ci`, which take over 3 s each.
`tier1/gui/test_gui_answers.py` holds each recorded answer to the server's (VER-122), and
`uv run just web-answers <suite>/<state>` records a folder of `web/tests/answers/` again. It also holds
`web/tests/writes.json`, the arguments of each write, to the server's handlers, and
`uv run just web-answers writes` records that file. `uv run just web-answers explainers` records the small
study that `web/tests/explainers/` draws the documentation's explainers from, which
`tier1/validation/test_explainers.py` solves.

A test that walks the pipeline end to end, an executed example or the 2WCD entry through the
stages, is marked `nightly` (`pytestmark = pytest.mark.nightly`). `uv run pytest` leaves `nightly`
and `slow` tests out, and so does any `-m`: `tests/conftest.py` deselects them whatever `-m` says.
`uv run pytest --nightly` adds the `nightly` ones and `--slow` the `slow` ones; a test marked both is
`slow`'s, which `--slow` selects and `--nightly` alone does not. Naming a `nightly` test's file runs
it without the flag; a `slow` test always needs `--slow`. CI's nightly run calls pytest twice:
`--slow -m "(tier1 or tier2) and slow"`, then `--nightly`. The per-push selection (§7.6) runs
example 01, while it solves in under 60 s, and example 02's charged ePNP-NS walk; neither carries the marker. Never mark an analytic benchmark `nightly`: it is the test that localises a failure.
`slow` is different: a `slow` test is measured and recorded, and no push gates it.

`uv run pytest` runs Tiers 1 and 2 and the browser suite. The push gate, `gate.sh run`, runs
`(tier1 or tier2) and not ci`, so none of the suite (RUL-8.30-4), which CI runs on every pull
request that is ready in `tests (gui-1)` and `tests (gui-2)`: `--gui-shard K/N` (`gui/gui_shards.py`)
cuts it by each test's time in `gui/seconds.json`, which `uv run just gui-seconds <run>` records from
a CI run, as it does the component files' times, and a test with no time yet counts as the median one. Tier 1 refuses a test that takes a browser
(`tier1/conftest.py`). `ci` keeps a per-push test out of the push gate and in CI's pull-request
legs (§7.6; RUL-p822-2, RUL-p1000-6). `tests/ci_tests.txt` lists the tests that get it: those that cost
1.5 s or more on four cores, each shared fixture's time split among the tests that use it
(`ci_selection.py`). `uv run just ci-tests` records the list again; do it when the push gate says that
its tests took longer than usual, and never edit the list to keep a failing test out of the gate. The
commit hook runs no test (RUL-p822-1).

Write a test only where it is in the test scope (`SPECIFICATION.md` §8.2.13 N1): physics and numerics,
core mechanisms, and the licence and architecture guards. Each entry point keeps a thin smoke test. A
new test's name or first line says which silent failure it catches, for example
`test_ver03_correction_check_values`. A requirement identifier is named in a test only where the
requirement is physics, numerics or a core mechanism; other identifiers are verified at review.
