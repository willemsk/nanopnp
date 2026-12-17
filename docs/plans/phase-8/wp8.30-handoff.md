# WP8.30 hand-off, implement item 13

- **Step:** Implement. Item 13 built and ticked; item 14 waits on its three reruns, handed back as `RUN`; items 15
  and 16 follow.
- **Done:** `e1be37f docs: tick WP8.30 item 13`, its Outcome in the plan.
- **Measured:**
  - Run 50124241966 (PR, `9f827df`), attempt 1, the cache missed: `tests (tier1)` 1,359 s (2,556 passed in
    1,356.19 s); the steps `playwright` 0 s, `browser` 1 s, `install --with-deps` 25 s, summed 26 s; the cache's save
    5 s; `tests (tier2)` 341 s.
  - Two later PR runs test the same code as `9f827df` (`git diff 9f827df 3a7432a` passes `prose-only.sh`) and hit
    the cache. Run 50140001051 (`74a2a7e`): `tests (tier1)` 1,406 s (2,556 passed in 1,404.01 s), steps 1 + 3 +
    `install-deps` 15 = 19 s; `tests (tier2)` 245 s. Run 50147150031 (`3a7432a`): `tests (tier1)` 1,083 s (2,556
    passed in 1,081.34 s), steps 0 + 3 + 18 = 21 s; `tests (tier2)` 241 s.
  - None of the three converted runs of Tier 1 is under item 2's 931 s median.
- **Decided:**
  - The item 14 reruns follow the plan as written: three whole reruns of run 50124241966. The two prose-head runs
    above are recorded beside them, not counted in their place. Counting them would change D10's method, which is
    the author's decision.
  - `/home/user/nanopnp/.git/wp8.30-item14.sh` runs the three reruns. Before each rerun it waits until no CI run
    of the branch is queued or running, then waits for the attempt to end and prints its `tests (…)` legs: each
    step's seconds, the `### tests (` line and pytest's summary. It stops on an attempt that does not pass.
- **Open:** None.
- **Next:**
  1. Read the `RUN` log the main session passes. If an attempt failed, treat it as a flake for the package to fix,
     as D1 says, and hand back.
  2. Otherwise, add item 14's Outcome to `docs/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md`:
     - The `tests (tier1)` seconds of attempts 2 to 4 and their median, which is the converted suite's median
       before the move.
     - The median of `playwright` + `browser` + the install that ran, summed per attempt.
  3. Apply RUL-8.30-2's threshold. At 33 s or less, the cache stays in `.github/workflows/ci.yml` unchanged.
     Otherwise, remove the `playwright` and `browser` steps and the `install-deps` step that runs on a hit, keep
     `playwright install --with-deps chromium` unconditional, and rewrite the comment above them.
  4. Commit item 14 as `ci:` or `docs:`, then tick it in its own commit.
  5. Build item 15 per the plan's *Item 15, the plugin*, beginning with
     `uv run pytest --collect-only -q --nightly --slow -m "" > <git common dir>/wp8.30-collect-before-15.txt`.
  6. Stop at item 16, the checkpoint.
