# WP7.16 hand-off

**Step.** Implement: items 1 to 6 done and ticked; item 7's `RUN` handed back, its judgement next.

**Done.**

- `e354e46` docs: the speed-up's costs before the fixes (WP7.16 item 2); `c2f696c` its tick.
- `c0f99c8` feat: hold UMFPACK's factorisation within a Newton solve (WP7.16 item 3); `b7a35b1` its tick.
- `033b8b5` feat: assemble the solve on every core unless a count is pinned (WP7.16 item 4); `a74a98e` its tick.
- `6f3a653` feat: deposit the union density's slabs on every core (WP7.16 item 5); `c6ccfae` its Outcome;
  `a1e2a08` its tick.
- `1e5d445` docs: tick WP7.16 item 6.
- This note's commit: item 7's `RUN` handed back.

**Measured.**

- Before the fixes, the record `$G/speed-up.json` (`G="$(git rev-parse --absolute-git-dir)/speedup"`): the tube's
  building share 33.0 % and step ratio 1.50, both under; `union_deposit` on 2WCD 15.65 s, 8.7 % of 179.6 s, over;
  the rest under (item 2's Outcome).
- Item 5, the deposit alone on 2WCD's captured inputs: 18.4 s committed code, 11.9 s new on one thread, 6.2 s on
  four, bit-identical.

**Decided.**

- Item 5's fix threads the deposit's slabs on the rule RUL-7.16-3 set for the assembly (the pinned count, else
  every core), through a new `core/threads.py` (`pinned_threads`, `thread_count`) that `solve/stage.py` now uses in
  place of its `_threads`. No ruling moved; item 9's records (`docs/guide/running.md`, *Threads and cost*; the
  concept; the changelog) name the deposit beside the assembly.
- Item 2 showed the tube's two D2 limits met before any fix; items 3 and 4 were built anyway, each judged at item 7
  by D4 and D5 alone.
- Item 7's `RUN` appends `walks`, as item 5 changed a callable (the plan's *The `RUN`s*).

**Open.** None.

**Next.** The main session gives the log `$G/after.log`. Read it (each part ends `exit <code>`) and the record
`$G/speed-up.json`'s `judgement`, `tube` (variants `plain`, `fresh`, `untasked`) and `walks`. Judge D4 (`plain`
against `fresh`, the held factorisation's saving against its 5 % limit) and D5 (`plain` against `untasked`), with
`git revert` of `c0f99c8` (D4) or `033b8b5` (D5) on a miss; check `union_deposit` on 2WCD against 5 % and 1 s.
Write item 7's Outcome under its line in `docs/plans/phase-7/wp7.16-the-speed-up.md`, a
`docs/project/review/REV-7.16-<k>.md` for any cost still over, tick item 7, commit, and go on to item 8 (its
`speedup.py` variant `pardiso`, then its `RUN`).
