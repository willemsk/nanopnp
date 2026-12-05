# WP7.16 hand-off

**Step.** Implement: items 1 to 6 done and ticked, item 6 the compaction checkpoint; item 7, the `RUN` after the
fixes, is next.

**Done.**

- `e354e46` docs: the speed-up's costs before the fixes (WP7.16 item 2); `c2f696c` its tick.
- `c0f99c8` feat: hold UMFPACK's factorisation within a Newton solve (WP7.16 item 3); `b7a35b1` its tick.
- `033b8b5` feat: assemble the solve on every core unless a count is pinned (WP7.16 item 4); `a74a98e` its tick.
- `6f3a653` feat: deposit the union density's slabs on every core (WP7.16 item 5); `c6ccfae` its Outcome;
  `a1e2a08` its tick.
- `1e5d445` docs: tick WP7.16 item 6. This note's commit.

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

**Open.** None.

**Next.** Hand back item 7's `RUN`, the plan's *The `RUN`s*, with `walks` appended because item 5 changed a
callable:
`G="$(git rev-parse --absolute-git-dir)/speedup"; M="uv run python -m nanopnp.validation.speedup"; $M tube --variant
plain --variant fresh --variant untasked --out "$G/speed-up.json" > "$G/after.log" 2>&1; echo "exit $?" >>
"$G/after.log"; $M walks --out "$G/speed-up.json" >> "$G/after.log" 2>&1; echo "exit $?" >> "$G/after.log"`.
The helper after it reads `$G/after.log` and the record's `judgement`, `tube` and `walks`, judges D4 and D5
(`git revert` of `c0f99c8` or `033b8b5` on a miss), writes item 7's Outcome, a `REV-7.16-<k>` for any cost still
over, and commits with `land: yes`.
