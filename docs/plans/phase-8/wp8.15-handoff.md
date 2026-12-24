# WP8.15 hand-off, implement: items 6h and 7

- **Step:** Implement, part 1 of 3 closed. Items 1 to 7 are ticked. The main session lands this commit, opens part 1's
  pull request from `np-pr-title` and `np-pr.md`, and publishes the digest, round 4 of `study`.
- **Done:** 2bad1454c `feat: Points shows a sweep's rows before its plan is known (WP8.15 item 6h)`, and this note's
  commit, which ticks item 7. `after` of the audit held `bytes` already, and item 6h sends no array.
- **Measured:** [The audit](../../design/audit/wp8.15.json), `after.study.big`'s `map` and `points` and
  `after.study.kit`, and D13's Outcome in the plan.
- **Decided:**
  - "Rows first, the forecast after (Recommended)" was the carrying session's choice under the author's delegation
    ([REV-8.15-1](../../project/review/REV-8.15-1.md)). The pull request puts it to the author.
  - A digest is due although the plan said none was, since *Points* and Sweep's form have a new state: three cards in
    `docs/design/study/round-4/`, on the page of rounds 1 to 3. A `change` on one is fixed in part 1.
  - A read waits for a sweep of up to 200 points, for at most 1 s, and answers a larger one at once.
  - A tool shown again keeps the last plan of the same files until the new one is made; an edited file or another
    seed never does.
  - The project map read after every view's read was tried and taken back: its change went from 0.8 to 1.7 s.
- **Open:** The digest's marks. The project map's change takes 1.1 s, the median, where a plan is worked out beside it
  (target 1 s) and 0.7 s where none is; item 12 measures `big` again and records what still misses.
- **Next:** Branch part 2 from part 1's landed head (`stack.md`, rule 2) and start item 8:
  `web/plugins/views/map/draw.ts`, `map/view.ts` and `revolved/view.ts` (D3), with
  `uv run just web-test tests/views/map.test.ts tests/views/revolved.test.ts`. Where the digest's marks have come,
  collect them first (`MARKS`, topic `study`, round 4).
  A browser run needs `NANOPNP_CHROMIUM=/usr/bin/google-chrome`; `frames.cjs` and `kit.cjs` also need
  `NODE_PATH=/usr/local/lib/node_modules_global`, and `kit.cjs` an `npm ci` in `.claude/scripts/gui/`. A run on `big`
  works on the one build: copy `<git common dir>/wp8.08/big-*` first and put it back after. The commit hook reads the
  tree before a shell call starts, so edit in one call and commit in the next.
