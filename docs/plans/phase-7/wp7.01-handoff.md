# WP7.01 hand-off, ship: the region on a grid, reviewed

## Step

Ship, §5 (drive to green), PR #684. Item 10 (D9): the quantisation the author ruled is committed. The re-pin of
`tests/tier2/data/number_stability.json` waits on a fresh three-platform run.

## Done

- 6c86db00 fix: round stage 5's region to a 1e-9 nm grid before meshing. `derive_region` rounds the model-frame
  profile, the exclusion loop and the inner chord's ends to `GRID_NM = 1e-9` (`on_grid`); `KEY_CONSTANTS` gains
  `grid_nm`. §5.2.2 NOTE on the region's grid (FR-09, FR-10, VER-62). Tier 1
  `test_ver62_a_profile_moved_by_round_off_assembles_the_same_region`. Concept
  `knowledge/06-numerics-fem/netgen-meshes-a-round-off-move-of-a-region-apart.md`, note
  `knowledge/log.d/2026-12-01-region-grid.md`. Re-recorded pins: `NETGEN_KEY` in `tests/tier1/test_mesh_gmsh.py`
  (the region key moved) and the fixture chord `1.981845238` in `tests/tier1/test_region.py`. The golden is unchanged.
- 97736811 test: re-record VER-59's v0.5 keys for the stage-5 grid (`grid_nm` moved the pinned keys; the land's gate).
- 0e066ec8 docs: record RUL-7.01-5, the region's grid (the author's D9 answer, now a row).

## Measured

- The two stored `2wcd-charged` regions (V3 and AVX512), re-derived on the grid: 3194 vertices, 6199 triangles from
  both, hash 110510a3e6b1 under Netgen 6.2.2608 and 2fe52567d73c under 6.2.2606 (before: 6171/6185 and 6185/6185).
- Largest vertex move 4.99e-10 nm. 279 of 322 coordinates differ between the two regions, 5.1e-12 nm in sum: the
  chance a grid midpoint splits them is 0.5 %.
- With the chord's ends left off the grid the same profile meshes under another hash (64bfb9882794): they reach the mesh.
- Tier 1 default selection: 1708 passed, 142 skipped. The default-selection Tier 2 files that build a structure
  region (artefact cache, current routes, exclusion stern, mesh backends, region reference, reproducibility, self
  golden): 60 passed.

## Decided

- The author's D9 answer, "Round the geometry (Recommended)", is RUL-7.01-5. The walks the grid moves, every one
  `nightly`: `2wcd-charged`, `2wcd-shell` and `example-07` deploy a new mesh hash on every platform. Examples 01 to 03
  and the six guards mesh an idealised pore and do not move.
- The region-grid fix is code written after the review of ce32753, a change to a clause and a key: it gets its own
  review at medium effort (`np-ship/wp.md` §4, BF8), before the full run, so that the run is on the final head.

## Open

None.

## Next

The medium review of `aa3b13cd..HEAD` is done (a9f7792f, f2f4d102 `docs/code_reviews/wp7.01-2.md`); the land failed at the
documentation build on two adjacent `[tested: …]` markers, read as a reference link, which the commit of this note
separates. The main session lands. A fresh ship helper then dispatches `ci.yml` with `full: true` on the PR's head by
REST (`gh api repos/willemsk/nanopnp/actions/workflows/ci.yml/dispatches -f ref=ccr-3f423304-8mjwu2 -f
inputs[full]=true`) and hands back `WAIT`. On its return it folds the printed records of the three walks into
`tests/tier2/data/number_stability.json` with `tests/tier2/data/merge_number_stability.py`, within RUL-7.01-4's bound.
