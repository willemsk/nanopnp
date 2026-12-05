# WP7.16 hand-off

**Step.** Implement: items 1 to 7 done and ticked; item 8's code committed, its `RUN` handed back in two parts, the
walks with `whole` first, then `whole --variant pardiso`.

**Done.**

- `6fdde2f` fix: hold the solve's BLAS to one thread inside the task manager (WP7.16 item 7). RUL-7.16-5 recorded,
  §2.6's row, QR-07's NOTE on threads (so item 9's NOTE is written), `THIRD-PARTY-LICENSES.md`'s row, item 7 ticked.
- `551fdf4` feat: time PARDISO's whole solve in the speed-up harness (WP7.16 item 8).
- This note's commit.

**Measured.**

- The quick-start walk on `6fdde2f`'s code, four cores, unpinned, three runs: 1.89 to 2.30 s of wall, 1.53 to 1.94 s in
  the solve stage (8.8 s before the cap; item 7's Outcome has them).
- `_solve` of the quick-start with variant `pardiso` under `uv run --frozen --with mkl`: quantities against UMFPACK's
  within 4.9 × 10⁻¹³ relative; solve stage 1.83 s against 1.66 s; without `mkl` it raises NGSolve's "MKL Pardiso is
  not available".

**Decided.**

- The `RUN` is split in two: the background ceiling is 7,200 s, and the walks with `whole` were estimated at about
  1.3 h (the tube's 154,230 unknowns factorised in 3.5 s; the whole has about 10⁶).

**Open.** None.

**Next.** The main session gives the `RUN`'s logs, `$G/walks.log` and `$G/whole.log`, with
`G="$(git rev-parse --absolute-git-dir)/speedup"`.

1. Read `$G/walks.log`: each of the eight files passes, so each walk holds its pin; a failure is traced before anything
   else (a walk is pinned under one thread, where the BLAS cap changes nothing). Read `$G/whole.log` and `$G/speed-up.json`'s
   `whole`: within 10,800 s, its `qr07`. A run over its budget or killed is put to the author as `ASK` (RUL-P7.1-8).
2. Hand back `RUN` of the second part, from `/home/user/nanopnp`:
   `G="$(git rev-parse --absolute-git-dir)/speedup"; uv run --frozen --with mkl python -m nanopnp.validation.speedup
   whole --variant pardiso --out "$G/speed-up.json" > "$G/pardiso.log" 2>&1`, after writing this note again.
3. On its log: `speed-up.json`'s `pardiso` with `against_umfpack`; write item 8's Outcome (the walks, `whole`'s seconds,
   peak, factorisation and QR-07's numbers, PARDISO's beside them), tick item 8, then item 9, the records.
