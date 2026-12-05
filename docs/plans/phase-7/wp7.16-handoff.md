# WP7.16 hand-off

**Step.** Implement: item 1 done and ticked; item 2's first `RUN` wrote the tube's `before` and failed in `walks`;
the fix committed and the `walks` part handed back as a `RUN` alone. The plan amended for RUL-7.16-4.

**Done.**

- `e2e9c40` fix: mesh the reference sweep for the speed-up's timed plan.
- `5758ec0` docs: amend WP7.16 to time PARDISO and resolve REV-281 (RUL-7.16-4).
- This note's commit.

**Measured.**

- Item 2's first run (`$G/before.log`): the tube, variant `before`, 16:04:03 to 16:08:08, about 245 s of wall; the
  quick-start walk about 4 s; the 2WCD walk about 214 s. Only the tube's entry reached `$G/speed-up.json`.
- Untimed trial of the fix: the reference mesh written in 7.6 s; `plan_from_document` on the scratch copy, meshes
  checked, 87.5 s, 3,675 points.
- PARDISO probe, `uv run --frozen --with mkl` on `f69596a`: `mkl` 2026.2.2; 11,829 unknowns, PARDISO against
  UMFPACK 2.6 × 10⁻¹⁵ relative; a PARDISO inverse's `Update()` against a fresh one 1.5 × 10⁻¹⁵.

**Decided.**

- The `_plan` child keeps the plan as registered, meshes checked: the parent copies `SWEEP` and `SWEEP_CASE` into
  its scratch and writes `clya-reference.msh` there untimed (`speedup.py:_reference_sweep`); a static edge
  `validation → mesh` in `modularity-layering.yaml`.
- The author's message, in their words: "Pull in REV-281 as well, I allow the `mkl` argument." Recorded as
  RUL-7.16-4 in `specification/history/wp7.16-the-speed-up.md` (with its holds line); the plan's D6, Grounding,
  implementation details, the `RUN`s, items 8 and 9 and *Out of scope* amended; the phase plan's entry, its old
  text in `phase-7-record.md`; `current.md`'s line; a *Placed* paragraph in `REV-281.md`.

**Open.** None.

**Next.** The main session runs the `walks` `RUN` (in the hand-back), appending to `$G/before.log`. The next helper
reads `tail -20 "$(git rev-parse --absolute-git-dir)/speedup/before.log"` and `$G/speed-up.json` (both `tube` and
`walks` must be there), writes item 2's Outcome in `docs/plans/phase-7/wp7.16-the-speed-up.md` (a table of each cost
against its D2 limit: the tube's building share and step ratio, the seven REV-171 costs on `quickstart`, `2wcd` and
`plan`), ticks item 2, then starts item 3 (`src/nanopnp/numerics/linear.py`, the plan's *Item 3*).
