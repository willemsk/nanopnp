# WP8.30 hand-off, implement items 17 to 19

- **Step:** Implement. Items 17 and 18 are built and ticked, and item 19, the compaction checkpoint, is ticked. Item 20
  comes next.
- **Done:**
  - `63f227a test: the browser suite in tests/gui/, its own CI legs, absolute imports (WP8.30 item 17)`,
    `e26064d docs: tick WP8.30 item 17`
  - `695b3da test: Tiers 1 and 2 in their subpackages' folders; VER-79 (d) (WP8.30 item 18)`,
    `d2e515c docs: tick WP8.30 item 18`
  - `120af93 docs: tick WP8.30 item 19`
- **Measured:**
  - CI run 50161190887 on `80faebc`, item 15's first run: green. `tests (tier1)` took 1,180 s (2,556 passed in
    1,177.28 s), `install-deps` 25 s on a cache hit, and the upload step was skipped because nothing failed.
  - Items 17 and 18: the timings, the collection counts and the push gate's selection are in their Outcomes.
- **Decided:**
  - `ci.yml`'s `tests` job now has four legs: `tier1`, `tier2`, `gui-suites` and `gui-frame`. They have not run
    yet. The first CI run on the landed head is the first run of the four legs. Read that run before relying on
    them, and before starting item 20.
  - The browser suite marks `gui`, and `-m ci` now selects Tier 2's 18 tests alone. Tier 1's `conftest.py` raises
    `UsageError` for a test that takes a browser.
  - `test_ver101_k_…` read the job's counts in three reads while the job still counted, which once failed locally.
    It now reads them in one `evaluate`, with its assertions unchanged.
  - The `citation=` and `model_file=` strings inside tests keep their old paths, because they are fixture data that
    may enter a hash. The five dated Markdown links into moved files are listed in `.claude/scripts/links.py`'s
    `KNOWN`.
  - REV-8.30-2 (open, low) holds the missing check-wording test. REV-8.30-1 stays reserved for item 20's macOS
    check.
  - Item 21's `knowledge/log.d/` entry should also name the reworded claim in
    `knowledge/07-software-stack/the-continuum-suite-in-the-rebuilt-workbench.md`.
  - Paths: the fast static checks are now `tests/tier1/validation/test_error_base.py`,
    `tests/tier1/architecture/test_layering.py` and `tests/tier1/api/test_public_api.py`, as `wp.md` says.
- **Open:** None.
- **Next:**
  1. Read the PR's first CI run on the landed head
     (`gh run list --branch claude/gifted-babbage-hixegd --limit 3`). Confirm that the four `tests (…)` legs
     passed. If a leg failed, fix it before continuing.
  2. Item 20: run `gh workflow run ci.yml --ref claude/gifted-babbage-hixegd`, then read its legs with
     `gh run view <id> --json jobs`, as the plan's *Item 20* says. Waiting on that run is a `WAIT` hand-back.
