# WP0.1015 hand-off

- **Step:** Implement, part 3 of 3, on `claude/awesome-galileo-kxtn5l-part3`. Item 22 is ticked. Item 23 is open: all of
  it that needs no further CI run is done. Parts 1 and 2 stand as drafts 1027 and 1028, GitHub stack 1029; part 3 has no
  pull request yet.
- **Done:** Criterion 5's five runs stopped twice at their first run, by waits of the tests; the page is sound. Fixed in
  two rounds of three commits, one for each part that owns the lines, to be moved down in this order:
  - To part 1: `a48d60d6f`, `bd5c8d3ca` (`browser.ts`, `page.ts`, `patience.ts`, `mount.ts`, `table.test.ts`, and the
    `_j_` and `_s_` tests and `beforeEach` of `form.test.ts`). `bd5c8d3ca` type-checks alone.
  - To part 2: `63201d22d`, `7727b27f2` (`views/`, `frame/`).
  - On part 3: `ef3805fb6`, `3f5f14bb7` (`suites/`, the plan). `7727b27f2` type-checks on part 3 only with
    `3f5f14bb7`.
  - On part 1, `table.test.ts`'s `copied` and `form.test.ts`'s wait for `panes.count` change too, lines that part 2 took
    out.
- **Measured:**
  - Recorded answers: 6.24 MB and 100,341 lines in 1,013 files, where 7.0 MB and 239,924 lines stood; 8 MB allowed.
    Part 3 adds 49,656 lines to part 2, where it added 100,463.
  - Jobs of early run 51294177243 of the old head `4be77fa21`, which passed: `web` 688 s, `tier1` 429 s, `tier2` 373 s,
    `gui-2` 307 s, `gui-1` 271 s; the 66 browser tests' times sum to 772 s.
  - Before: the slowest of the eight browser legs, a median of 340 s of tests, 416 s as a job.
  - Run 51304021380: `web-1` 286 s of tests, failed; `web-2` 189 s. Run 51317749025: `web-1` 316 s, `web-2` 215 s, failed.
  - Every component test on the 4-core host at normal speed: 259 s before the second round, 318 s after it, one run each.
  - The same under a load, a page that draws on the shared software renderer 84 % of the time, 0.36 s a draw and up to
    2 s: 797, 821 and 811 s, each in a new shuffled order, 310 of 310 passed three times in a row. The two CI legs sum to
    531 s, so the load is about 1.5 times CI's.
  - At normal speed 10 tests without the tag `ci` took 3.1 to 4.2 s, over its 3 s; none is retagged on one run.
- **Decided:** Two component legs and no trace in the full run, in D3 and §7.6. The consequence of RUL-0.1015-4 still
  names one leg `web`; the choice it records is unchanged.
- **Open:** None.
- **Next:**
  1. Once this is landed, hand back the `RUN`
     `/home/user/nanopnp/.git/wp0.1015-five-runs.sh claude/awesome-galileo-kxtn5l-part3 > /home/user/nanopnp/.git/wp0.1015-five-runs.log 2>&1`.
     It starts one early run, reruns it whole four times, prints each test leg's seconds, and stops at the first run
     that does not pass. It takes about 40 to 60 minutes. Its dispatch and its reads work; its reruns are untried.
  2. With the log: put the times after beside those before in *Where the per-push suite's time goes* (its description
     names WP8.30's alone), correct the estimates in `ci.yml`'s comment (about 3 minutes a browser leg, 4.5 a component
     leg) and in the plan (*In brief*, and the last bullet of *D3, where it runs*), write item 23's Outcome, tick it, and
     take *Finishing* of `np-implement/SKILL.md`: the plan's **Status** and delivered summary, part 3's `np-pr-title`,
     `np-pr.md` and `np-pr-base` (`claude/awesome-galileo-kxtn5l-part2`), and the chain in 1027 and 1028.
