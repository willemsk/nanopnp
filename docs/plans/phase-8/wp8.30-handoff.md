# WP8.30 hand-off, implement item 1

- **Step:** Implement; item 1 is built and ticked. Item 2, the before measure, waits on the PR's first CI run.
- **Done:** `5589057 chore: CI logs each test job's 30 slowest tests and its time line (WP8.30 item 1)`;
  `65bc33e docs: tick WP8.30 item 1`.
- **Measured:** None yet.
- **Decided:** The package's PR is opened by the main session after the land, from `np-pr-title` and `np-pr.md` in
  the git common directory (title `feat: WP8.30 — the GUI tests made fast and steady`). The PR's first head is this
  land's head: its only code change is item 1, so it is D1's "first head". `ci.yml`'s `concurrency` cancels a run in
  progress on any push to the branch, so from now until item 2's third attempt ends nothing is pushed: the helpers of
  item 2 hand back `WAIT` with `land: no` and commit no hand-off note between attempts, carrying the run's id in the
  hand-back body instead; the note and item 2's Outcome are committed once, after the third attempt.
- **Open:** None.
- **Next:** Once the PR's first `CI` run on the landed head has ended, find its id with
  `gh api "repos/{owner}/{repo}/actions/runs?branch=claude/gifted-babbage-hixegd&per_page=5" --jq '.workflow_runs[] |
  select(.name=="CI") | "\(.id) \(.head_sha) \(.event) \(.status) \(.conclusion) \(.run_attempt)"'` (a `pull_request`
  run on the land's SHA), then follow the plan's *Implementation details*, *Items 2 and 17*: read attempt 1 (`gh run
  view <id> --attempt 1 --log | grep '### tests (tier1)'`, the `uv run playwright install --with-deps chromium` step's
  seconds from `gh run view <id> --attempt 1 --json jobs`, and the 30 slowest tests from the tier1 job's log), then
  `gh run rerun <id>` (the whole run, never `--failed`) and hand back `WAIT` with `land: no`, naming the run id and the
  attempt awaited. After attempt 3, write item 2's Outcome in
  `docs/plans/phase-8/wp8.30-the-gui-tests-made-fast-and-steady.md` (the three seconds, their median, the Playwright
  step's median, attempt 1's 30 slowest tests), commit it and its tick, then go on to item 3's checkpoint.
