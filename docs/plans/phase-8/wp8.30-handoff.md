# WP8.30 hand-off, implement item 12

- **Step:** Implement. Item 12 is ticked; item 13, the dispatched three-platform run, is next and waits on the land.
- **Done:** `347cdbc test: ruff and a guard refuse fixed waits in the browser tests; CI spreads Tier 1 by worksteal
  and caches the browser (WP8.30 item 12)`; `ed56931 docs: tick WP8.30 item 12`.
- **Measured:** `tests/tier1/test_fixed_waits.py`: 3 passed over 45 files read. Static Tier 1 checks with the
  guard: 41 passed in 37 s. `pytest -m records`: 3 passed.
- **Decided:**
  - The cache's key reads Playwright's version with `importlib.metadata` after `uv sync` (step `id: playwright`);
    `actions/cache@v6` (step `id: browser`) on `~/.cache/ms-playwright`; on a hit `playwright install-deps
    chromium`, else `playwright install --with-deps chromium`. Item 14 sums the steps `playwright`, `browser`
    (its restore) and whichever install ran. The first run on the new head misses and saves; a hit needs a later
    run or rerun of that key.
  - `--dist` comes from the step's `DIST` variable, `worksteal` on the `tier1` shard and `loadfile` on `tier2`.
    Worksteal may set a non-GUI module fixture up in two workers, such as `test_models.py`'s 56 s setup; item 17's
    durations show it.
  - `actionlint` is absent on this host and GitHub's API is closed to this helper, so `actions/cache@v6` stands as
    the plan names it, unchecked against the action's releases; the YAML parses.
- **Open:** None.
- **Next:** After the land pushes, the main session dispatches item 13's run: `gh workflow run ci.yml --ref
  claude/gifted-babbage-hixegd` (`changes`' mode `main` runs `platforms`). Item 13 is done when its three `tier
  1-2` legs pass, `tests/tier1/test_gui_detach.py` among them (`test_a_child_ended_and_not_reaped_reads_as_ended`
  on macOS above all). A failed leg is fixed from its log under `.claude/skills/steward/failures.md`. Then item
  14 reads three `tests (tier1)` runs that hit the cache (`gh run view <id> --attempt <k> --json jobs`, the summed
  seconds of the version, cache and install steps) against item 2's 38 s median and keeps the cache only at 33 s
  or less, otherwise removes its two steps and the hit's install. The PR's own run on the landed head is
  worksteal's first: its `### tests (tier1)` line is worth recording beside the before median of 931 s. The next
  stretch runs on Opus 5.5 at high.
