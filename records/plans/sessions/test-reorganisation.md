# The tests reorganised: a note for Phase 8's amendment

**Status: written 17 December 2026 during WP8.30, at `9f827df`, from a discussion with the author. Not a plan and
not normative; `SPECIFICATION.md` governs. The author asked that Phase 8 be amended for this work once WP8.30 has
merged (`/np-plan amend 8`). The same day the author folded it into WP8.30 ("I will execute on the reorg in this
WP"); [WP8.30's plan](../phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md), D9 to D14, verified it and supersedes
*A sequence* and *What the amendment must settle*. The counts and claims below are corrected; the other projects'
layouts were not checked, and nothing in the plan rests on them.**

## Why

The author asked whether the tests are organised in the best way, and how similar projects organise theirs. The
discussion ended with the author choosing three changes together, to be planned as one package after WP8.30:

1. **The browser end-to-end tests become a suite of their own**, outside the tiers.
2. **Tier 1 and Tier 2 gain subsystem folders** that mirror `src/nanopnp/`.
3. **`pytest-playwright` provides the browser layer**, under nanopnp's own server pool.

## How the tests are organised today

Three mechanisms each carry one axis:

| Axis | Mechanism | Example |
|---|---|---|
| Cost and purpose (the tier) | The directory, which sets the tier (§7.1) | `tests/tier1/` to `tests/tier4/` |
| Kind of test | A file-name convention inside a flat `tests/tier1/` | `test_gui_*.py` (browser), `test_gui_*_side.py` (no browser), `gui_*.py` (helpers) |
| Where a test runs | Markers in `pyproject.toml` | `ci`, `slow`, `nightly`, `records`, `ledger` |

At `9f827df`, `tests/tier1/` holds 169 test files in one folder, `tests/tier2/` 69, `tests/tier3/` 8 and
`tests/tier4/` none. The 35 `test_gui_*.py` files and the 10 `gui_*.py` helpers hold about 18,000 lines. The
browser tests number 282 of Tier 1's 2,556, in 17 of the 35 files; the other 18, History's 48 tests among them,
start no browser. The browser tests fill most of the Tier 1 shard's slowest list; that shard's median before WP8.30 was 931 s. `tests/conftest.py` holds
1,133 lines, and since WP8.30's item 5 `tests/tier1/conftest.py` holds the worker's `browser` and `servers`.

What works: the tiers follow the verification structure (VER, then VAL) and say when a test runs, which suits
the physics. Within the browser tests, the files follow the workbench (one per suite, the frame by concern, the
views by view, the VER-78 walk by state), and the `_side` files test the logic without a browser.

Where it strains:

- **Tier 1 no longer says what it costs.** §7.1 defines it as unit and property tests that take seconds, yet the
  browser tests, which take minutes as a group, live there. The `ci` marker and the `test_gui_` prefix carry the
  real distinction, and the push gate excludes them by marker (RUL-p822-2).
- **One flat folder of 169 files**, with the GUI helpers as sibling modules and the browser fixtures in scope for
  every physics test.
- **Grouping by workbench state now matters.** Shared servers pay when a state's tests land on one worker; WP8.30's
  `--dist worksteal` scatters them. WP8.30's item 17 durations show whether that costs time.

## What similar projects do

From memory, to be checked at planning, not verified on 17 December:

- **Python libraries with a browser front end keep browser end-to-end tests as a suite of their own.** Panel keeps
  them in `panel/tests/ui/`, run with `--ui` in their own CI job; Streamlit in a top-level `e2e_playwright/`
  folder with its own sharded job; JupyterLab in its `galata` package; Bokeh in separate integration tests.
- **Desktop GUI projects such as napari keep tests beside each subpackage** (`_tests/` folders) and separate GUI
  tests by fixtures and by headless or Qt CI jobs.
- **Finite-element codes such as dolfinx and Firedrake split by kind, then by subsystem** (for example
  `test/unit/<area>/` beside demos or regression tests).
- **`pytest-playwright` gives a browser per worker and a fresh context per test**, the part WP8.30's item 5 built
  by hand, and can keep a trace and a screenshot of a failing test. nanopnp's server pool and per-test reset have
  no plugin equivalent.

## The shape chosen

```
tests/
  tier1/            unit and property tests, seconds
    mesh/ charge/ case/ physics/ solve/ …   (mirroring src/nanopnp/, §5.1)
  tier2/            analytic benchmarks, by subsystem the same way
  tier3/ tier4/     unchanged
  gui/              browser end-to-end, a suite of its own with its own CI job
    conftest.py     pytest-playwright's browser under nanopnp's server pool
    frame/ suites/ views/ states/
```

The tier stays the outer folder, so §7.1's rule that a directory sets the tier still holds for Tiers 1 to 4. The
`_side` tests stay in Tier 1, in a `gui/` subsystem folder there.

## Pros and cons

| | Pros | Cons |
|---|---|---|
| Browser suite of its own | Tier 1 means seconds again; selection by folder rather than marker and glob; its own CI job, shardable by folder; a physics failure no longer waits behind the browser tests | §7.1, VER-78's wording, the `ci` marker's meaning, `.claude/rules/tests.md`, the push gate and CI's shards change, under a ruling |
| Subsystem folders | Tests are found beside their module's name; `tests/conftest.py` splits by subsystem, so fixtures are scoped where they are used | About 240 files move; `git blame` follows a whole-file rename, so only rewritten lines change hands, and no `.git-blame-ignore-revs` is needed. Helpers imported as top-level modules need packages, which also let two folders hold files of one name; pytest's `importlib` mode would bar the 16 imports between test modules |
| `pytest-playwright` | A trace and a screenshot of each failing browser test as a CI artefact, where a chance failure leaves only a log line today | Its `browser`, `context` and `page` fixtures clash with ours, and its traces cover only pages its own fixtures open; a new test-only dependency to vet (CON-09); `NANOPNP_CHROMIUM` moves into its launch arguments; item 5's fixtures are reworked soon after landing |
| All three | One move, one ruling, one set of records rewritten | The steadiness WP8.30 proves can be lost when fixtures change scope, so the package must prove it again |

**The records cost most.** At `9f827df`, 409 tracked files outside `tests/` name `tests/tier1`, and 465 name
`tests/tier1` or `tests/tier2` (checked with `git grep -l` on 17 December). 109 are live: 72 knowledge notes (whose
524 `[tested: …]` references must name a real test), the specification outside its history and the traceability
matrix, the rules, `examples/*/README.md`, `data/`, `docs/project/`, `docs/design/kernel.md` and `pyproject.toml`,
and `tests/data/ledger.json` names 81 tests. They must be rewritten in the move's commit, by script. The rest, about 355,
are dated records (code reviews, old plans, rulings), which stay as written and whose paths then no longer resolve.

## A sequence

One package, its items in this order:

1. **`pytest-playwright` first, with the files where they are.** Small and measurable; it shows whether the plugin
   and the server pool fit before anything moves.
2. **The browser suite moves to `tests/gui/`**, with its own CI job and shards, under the author's ruling on §7.1.
3. **Subsystem folders for Tiers 1 and 2**: one scripted commit moves the files and rewrites the live records, with
   a guard test that no knowledge tag or specification path names a missing test.
4. **The steadiness proved again**: five consecutive passing runs of one head, as WP8.30's criterion 21 asks, and
   the shards' times recorded against WP8.30's after measure.

A rough estimate is two to three sessions; the author acts on the ruling, the plan's merge and the package's merge.

## What the amendment must settle

- **The browser suite's place**: a suite outside the tiers or a fifth tier; §7.1's new text; whether the push gate
  runs any of it (RUL-p822-2 says it runs none today); VER-78's text on where the state tests lie.
- **The folder map** for Tiers 1 and 2, from §5.1's module table, and a home for cross-cutting tests such as the
  architecture guards and the `records` tests.
- **Imports**: packages with `__init__.py`, or pytest's `importlib` import mode, and how clashing names resolve.
- **`pytest-playwright`**: its licence against CON-09, vetted as `supermatt:dependency-vetting` describes; its
  fixture names against ours; the local executable path; which failure artefacts CI keeps, and for how long;
  its behaviour under `pytest-xdist`. Its option names are checked against its current documentation (Context7).
- **CI**: how many shards the browser suite takes, by folder; the scope of ruff's TID251 ban
  (RUL-P8.5-4) and `tests/tier1/test_fixed_waits.py`'s globs on the new paths; CON-13's three platforms.
- **The records**: the script that rewrites live paths, the guard on them, and the rule that dated records are not
  rewritten.
- **The position**: after WP8.30, and before or after WP8.24 in the order `docs/plans/phase-8/current.md` gives.
- **The rulings that bear on it**: §7.1, §7.6, VER-78, RUL-p822-2, RUL-P8.5-1 to RUL-P8.5-4, BA7 and BA14 (a
  session may restructure while the push gate passes), BL1 (the more modular structure comes first), CON-09,
  CON-13.
