# WP0.1015 hand-off

- **Step:** Implement, part 3 of 3, on `claude/awesome-galileo-kxtn5l-part3`. Item 22 is ticked. Item 23 is open: all of
  it that needs no further CI run is done. Parts 1 and 2 stand as drafts 1027 and 1028, GitHub stack 1029; part 3 has no
  pull request yet.
- **Done:** Part 3 stands on part 2's `9db3844d2`, and so on WP8.29 (`854cc028a`). The four commits that parts 1 and 2 now
  hold were skipped. Two commits follow the rebase: part 3's eleven folders of answers recorded again, and WP8.29's four
  `ver123_m` browser tests moved to `study.test.ts`, with their Tier 1 half in `test_gui_study_side.py` and
  `test_gui_history.py`. Criterion 1's command prints nothing against `854cc028a`: 364 functions, 66 stay, 298 move.
- **Measured:**
  - Recorded answers: 6.26 MB; 8 MB allowed. Part 3 adds 41,078 lines of them to part 2.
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
  1. Read `/home/user/nanopnp/.git/wp0.1015-web-all.log`, the run of every component test after this land. Fix what
     failed. Where all 314 passed, hand back the `RUN`
     `/home/user/nanopnp/.git/wp0.1015-five-runs.sh claude/awesome-galileo-kxtn5l-part3 > /home/user/nanopnp/.git/wp0.1015-five-runs.log 2>&1`.
     It starts one early run, reruns it whole four times, prints each test leg's seconds, and stops at the first run
     that does not pass. It takes about 40 to 60 minutes. Its dispatch and its reads work; its reruns are untried.
  2. With that log: record the times by `uv run just gui-seconds <run>`, because `study.test.ts`'s 128 s is an
     estimate, put the times after beside those before in *Where the per-push suite's time goes* (its description names
     WP8.30's alone), correct the estimates in `ci.yml`'s comment (about 3 minutes a browser leg, 4.5 a component
     leg) and in the plan (*In brief*, and the last bullet of *D3, where it runs*), write item 23's Outcome, tick it, and
     take *Finishing* of `np-implement/SKILL.md`: the plan's **Status** and delivered summary, part 3's `np-pr-title`,
     `np-pr.md` and `np-pr-base` (`claude/awesome-galileo-kxtn5l-part2`), and the chain in 1027 and 1028.
