# WP7.16 hand-off

**Step.** Implement: item 1 done and ticked; item 2, the `RUN` before any fix, handed back to the main session.

**Done.**

- `ab3f464` feat: the speed-up's timed harness and its registered limits (WP7.16 item 1).
- `ccd468a` docs: tick WP7.16 item 1.
- This note's commit.

**Measured.** A smoke run of the harness's `_solve` child, not the registered tube and not for the record: the tube
case at 0.3 nm (5,600 cells), variant `before`, threads unset: wall 70.4 s, solve stage 69.0 s (timed total within
0.01 %), `linear` 39.3 s, `jacobian` 22.0 s, `residual` 3.6 s, building share 0.37, step ratio 1.77 (`9-salt-0.08409M`
against `6-flow`), 61 linear calls, peak 548 MB. At 1.0 nm the case is refused by NUM-34's wall-distance gate.

**Decided.**

- The walks' children inherit the caller's environment; only the `tube` and `whole` children have the three thread
  variables removed, and their `environment` record says `unset`.
- `speedup.py` imports `nanopnp.sweep.plan` inside `_plan_child`: a new static edge `validation → sweep` in
  `docs/project/modularity-layering.yaml`; its `SystemExit` has an entry in `validation/errors.py`.
- A quantity is compared by `|a − b| / max(|a|, |b|)`, 0 where both are 0; two runs that report different quantity
  names are refused.
- `variant_entry` keeps the child's whole output beside `building_share` and `step_ratio`, so that `judge` can read
  a variant merged from an earlier run of the record.

**Open.** None.

**Next.** The main session runs item 2's `RUN` (in the hand-back). The next helper reads
`$(git rev-parse --absolute-git-dir)/speedup/before.log` and `.../speedup/speed-up.json`, writes item 2's Outcome in
`docs/plans/phase-7/wp7.16-the-speed-up.md` (a table of each cost against its D2 limit: the tube's building share and
step ratio, the seven REV-171 costs on `quickstart`, `2wcd` and `plan`), ticks item 2, then starts item 3
(`src/nanopnp/numerics/linear.py`, the plan's *Item 3*). First command:
`tail -5 "$(git rev-parse --absolute-git-dir)/speedup/before.log"`.
