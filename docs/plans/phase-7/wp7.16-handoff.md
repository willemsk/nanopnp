# WP7.16 hand-off

**Step.** Implement: items 1 to 7 done and ticked; item 8's code committed, its `RUN` part 1 (the walks with `whole`)
read and in budget, part 2 (`whole --variant pardiso`) handed back.

**Done.**

- `6fdde2f` fix: hold the solve's BLAS to one thread inside the task manager (WP7.16 item 7).
- `551fdf4` feat: time PARDISO's whole solve in the speed-up harness (WP7.16 item 8).
- `0ae66f0` docs: WP7.16 hand-off, implement item 8's RUN.
- This note's commit.

**Measured.** Part 1, on `0ae66f0`, clean tree, four cores (Xeon 2.30 GHz, 15.7 GiB), thread variables unset:

- The eight walk files (`$G/walks.log`): 45 passed in 198.54 s, `exit 0`, so each walk holds its pin. The log's
  `--- Logging error ---` blocks are xdist workers writing MDAnalysis's netCDF4 import notice to a closed capture stream
  at teardown; no test fails on them.
- `whole` (`$G/whole.log`, `exit 0`; `$G/speed-up.json`'s `whole`): 108,512 cells; solve 1,534.9 s, wall 1,570.2 s,
  budget 10,800 s; peak 8,872 MB. QR-07's limits in the record: 2,000 s and 9.6 GB, both held.
- Totals: linear 1,373.7 s, Jacobian 103.6 s, residual 17.0 s; building share 0.079 (120.6 s, limit 0.5).
- Factorisation: 33 calls at 1,000,560 unknowns, first 37.19 s, later median 34.60 s.
- Step ratio at `8-steric`: 1.11 (flow step 35.94 s, limit 2.0), not over.
- Quantities at +50 mV: current 6.667948 × 10⁻¹¹ A, conductance 1.333590 × 10⁻⁹ S, transport number 0.384943,
  EOF −5.43 × 10⁻²⁴ m³/s.

**Decided.** None new.

**Open.** None.

**Next.** The main session gives the `RUN`'s log, `$G/pardiso.log`, with
`G="$(git rev-parse --absolute-git-dir)/speedup"`.

1. Read `$G/pardiso.log` (its `exit` line) and `$G/speed-up.json`'s `pardiso` with `against_umfpack`; a run killed or
   over budget is put to the author as `ASK` (RUL-P7.1-8).
2. Write item 8's Outcome in `docs/plans/phase-7/wp7.16-the-speed-up.md` from this note's *Measured* and PARDISO's numbers beside
   them, tick item 8, then do item 9, the records.
