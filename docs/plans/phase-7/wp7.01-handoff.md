# WP7.01 hand-off, ship: the region on a grid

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

- The author's D9 answer, "Round the geometry (Recommended)", option (1): quantise the region geometry to about
  1e-9 nm, a Tier 1 test, a §5.2.2 clause and a concept, then re-pin every generated-mesh walk. It has no
  RUL row in `specification/history/wp7.01-python-312-ci-and-dependencies.md` yet.
- The walks the grid moves, every one `nightly`: `2wcd-charged`, `2wcd-shell` and `example-07` deploy a new
  mesh hash on every platform. Examples 01 to 03 and the six guards mesh an idealised pore and do not move.
  `test_examples_06_pdb_to_mesh.py` compares two of its own meshes and holds no pin.

## Open

None.

## Next

The main session lands 6c86db00 and this note (`just land`). A fresh ship helper then dispatches `ci.yml` with
`full: true` on the PR's head by REST (`gh api repos/willemsk/nanopnp/actions/workflows/ci.yml/dispatches -f
ref=ccr-3f423304-8mjwu2 -f inputs[full]=true`) and hands back `WAIT`. On its return it folds the printed records of
the three walks into `tests/tier2/data/number_stability.json` with `tests/tier2/data/merge_number_stability.py`,
checking the moved walks against the author's D9 re-pin ruling, and adds the D9 ruling's RUL row if the ship records it.
