# WP7.09 hand-off

## Step

Implement, in item 7: items 1 to 6 are done and ticked; item 7's walks are recorded and folded, its
done-criterion is a `RUN` hand-back.

## Done

- `7ef5c92` `feat: the pore charge's force in the force split (WP7.09 item 5)`; `ede98f1` its tick.
- `3b0d883` `feat: the blend's solid permittivity continuous outside the solids (WP7.09 item 6)`; `a0517c2` its tick.
- `28945e9` `test: log REV-257's force on 2wcd-shell's walk (WP7.09 item 7)`.
- `fe74f2d` `test: VER-59's stage-ten key at algorithm revision 2 (WP7.09 item 6)`, the land's fix.
- `77cb270` `test: VER-62's walks re-recorded for the blend and the density continuity (WP7.09 item 7)`, with
  item 7's Outcome in the plan; this note follows it.

## Measured

- `2wcd-shell` with D5 undone: old pin held to 5.7 × 10⁻¹⁵. Re-pinned: largest move 1.25 × 10⁻⁴ (`currents_A[Na+]`).
- `guard-density-continuity` against `example-02-epnpns`, same mesh: largest 2.25 × 10⁻⁴ (`eof_m3_s`).
- REV-257's force over the fluid: 0 pN exactly (`χ` is zero in `electrolyte`); over `exclusion`: +0.022 pN.
- Item 7's RUN: `new` 105 s, `undone` 97 s, run in parallel.

## Decided

- The `2wcd-shell` fold is `--update`, not `--replace`: `--replace` keeps the three other meshes' old values,
  1.3 × 10⁻⁴ off, whose spread argues a tolerance of 1.4 × 10⁻³, above the ceiling. `--update` drops them, as
  *Updating a dependency* does; the walk now has one mesh and no mesh-moved tolerance.
- The exclusion layer's +0.022 pN is from a probe on the walk's stored state, not logged by the test; the plan's
  measure is over the fluid.

## Open

None.

## Next

1. Hand back `RUN` for item 7's done-criterion, its command:
   `cd /home/user/nanopnp && env -u CI NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR" OMP_NUM_THREADS=1
   OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 uv run pytest --nightly -p no:cacheprovider -n 2 --dist loadfile
   -o log_cli=true --log-cli-level=INFO tests/tier2/test_guard_numbers.py tests/tier2/test_exclusion_2wcd_walk.py
   > .git/wp7.09-check.log 2>&1; echo "exit $?" >> .git/wp7.09-check.log`
   (this note's commit is that hand-back's; the helper after it starts at 2).
2. Read `.git/wp7.09-check.log`: its last line `exit 0` and every walk passing. A failure of a walk this package
   did not move is traced before anything else; a failure of `2wcd-shell` or `guard-density-continuity` stops
   for the author under RUL-7.09-3.
3. Tick item 7 in `docs/plans/phase-7/wp7.09-the-models-open-terms.md`, commit `docs: tick WP7.09 item 7, the
   walks`, and go on to item 8, the compaction checkpoint, then item 9.
