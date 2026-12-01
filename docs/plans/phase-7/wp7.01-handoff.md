# WP7.01 hand-off, ship: the unseen meshes do not fold

## Step

Ship, §5 (drive to green), PR #684, pushed head 3fc64d62. The review is recorded. Item 10 (D9) is blocked
on a ruling: the cause is found and its fix needs the author.

## Done

- This step committed nothing but this note. The golden `tests/tier2/data/number_stability.json` is
  unchanged. The np-builder investigation changed nothing.

## Measured

Run 46636630533 on 88abf1f3: ubuntu 3.12/3.13/3.14 passed; all windows and macos legs failed only on the
`2wcd-charged` unseen-mesh record, 1.18e-4 from the Linux pin b1b8e5089f7f.

Cause (the worker's report): a knife-edge in Netgen's meshing of the protein face. The stage-5 region differs
by at most 9.7e-14 nm between NumPy's X86_V3 (AVX2) and AVX512 dispatch; Netgen's wheel round-off changed
between 2606 (14,226 FMA instructions) and 2608 (none). Only the V3 region under Linux 2608 lands on the
6171-triangle branch (3180 vertices); every other combination (V3 under 2606, AVX512 under either, Windows,
macOS under 2608, the pre-update pin cf215dadd492) lands on the 6185-triangle branch (3187 vertices). A 1e-12
nm perturbation of the profile splits 50/50 between 6185 and 6193 triangles under either version. Meshing a
fixed region is bit-deterministic across threads. Item 7 did not change the recipe. The default-size mesh of
the other test is unstable too (44,911 to 44,987 triangles).

Quantising the profile to 1e-8, 1e-10 or 1e-12 nm gave one mesh (3191 vertices, 6193 triangles) from both
regions under both Netgen versions.

Scripts and logs: /tmp/claude-0/-home-user-nanopnp/6c560f7b-f916-54bd-81fd-9ef2c1fbc120/scratchpad/ (tools/,
region-*.yaml, *.log, ci/*.log).

## Decided

Nothing. No tolerance, ceiling, fold bound or golden was touched.

## Open

Put to the author (`.claude/workflow/author.md`): how to end the 2wcd-charged knife-edge.
(1) Quantise the region geometry to a fixed grid (about 1e-9 nm) in `src/nanopnp/geometry/region.py`, with a
tier-1 platform-independence test, a §5.2.2 clause and a knowledge concept, then re-pin every generated-mesh
walk of `tests/tier2/data/number_stability.json` (needs a D5/D6 ruling); residual risk: Netgen's own
cross-platform round-off, confirmed only by the three-platform CI. (2) Hold NGSolve/Netgen at 2606 (D6): the
measured agreement returns, but by luck, the knife-edge is as live. (3) Fold both branches: needs a ruling
raising the ceiling above 1e-3 (D5/VER-62).

## Next

The main session puts the Open question to the author. On (1): `WORKER` for `np-builder` to implement the
quantisation, the test, the clause and the concept, and re-pin by `merge_number_stability.py` from a fresh
three-platform run; then `just land`, dispatch `ci.yml` with `full: true`, WAIT. On (2): a `WORKER` to put the
upper bound in `pyproject.toml` with its item comment, revert the item 7 pin (`git revert b35612ff` parts
named by D6), write `REV-7.01-<k>`, and a row of item 9's table. On (3): the author names the ceiling; a
`WORKER` changes VER-62 and the fold. Use REST (`gh api repos/willemsk/nanopnp/...`), GraphQL is blocked.
