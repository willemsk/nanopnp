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

## Ship, CI read (full run 46665377426, head 965bbd58)

- Failures are the same on ubuntu py3.12, 3.13 and 3.14 and on windows py3.12 and 3.13: no Python-version dependence. The
  meshes are identical across the three Pythons (example-07 f5a47b3716ec, 2wcd-charged 110510a3e6b1, 2wcd-shell edd876d8d795
  on linux X86_V3; windows 2wcd-charged 6bf19ce7ba7d, the only walk windows printed); the stored values differ by 1 to 8 ulp.
- Three causes: (1) unseen-mesh records; (2) `tests/tier2/test_val05_2wcd.py:131` and `tests/tier3/test_val05_ensemble.py:92`
  compare the region to the ungridded stage 4 profile with `array_equal` (5 setup errors of the `walked` fixture on every
  leg); (3) xdist "Logging error" teardown noise, ignored.
- Still running when read (15:17Z): macos py3.12/3.13/3.14 and windows py3.14. Nothing is pushed since 965bbd58, so they
  keep running and print their records; a push would cancel them.

## Measured (CI read)

- Linux X86_V3 fold of example-07 and 2wcd-shell succeeded (4 meshes each; mesh-moved tolerance 1e-8 and 5.46e-4).
- 2wcd-charged (new mesh 110510a3e6b1, also windows 6bf19ce7ba7d, against the reference b1b8e5089f7f): conductance and
  current move 2.95e-5; `currents_A[Cl-]` 1.187e-3 and `currents_A[Na+]` 1.217e-3 (the two nearly cancel); `q_mesh_e` 4e-14.
  The fold refuses: it argues a mesh-moved tolerance of 1.22e-2 (10 x the drift), above the 1e-3 ceiling. Python-independent.

## Decided

Nothing new.

## Open

2wcd-charged's species currents drift 1.22e-3 from the old pin, past RUL-7.01-4's 1e-3 bound, from the region's rounding
(RUL-7.01-5), not a dependency update: RUL-7.01-4 sends a miss to the author. To put as `ASK` once the test fix is
committed (options: widen the bound to 2e-3 for the walk's species currents; re-pin the walk on the new mesh dropping the
old one, tolerance 1e-8 for the total current, as `replace`; hold the grid).

## Done (this read)

- `tests/tier2/data/number_stability.json`: folded example-07 and 2wcd-shell linux records (local commit, not pushed).

## Next

1. A `WORKER` (np-builder) fixes `tests/tier2/test_val05_2wcd.py:131` and `tests/tier3/test_val05_ensemble.py:92`
   (compare to `on_grid(stage 4)`), commits locally, runs the touched tests only.
2. The next ship helper hands back `ASK` on the 2wcd-charged bound (see Open). On the answer it folds
   `2wcd-charged`; the records are in the CI logs: ubuntu py3.13 job 142705908530 and windows py3.13 job 142705908614
   (`gh api repos/willemsk/nanopnp/actions/jobs/<id>/logs`, the JSON printed under the unseen-mesh message).
3. When macos and windows py3.14 and macos py3.12/3.13 finish (`gh run view 46665377426 --repo willemsk/nanopnp`), read their
   unseen-mesh records and fold them too. Then land once (`land: yes`); the pull_request run on ubuntu comes first, so
   iterate on ubuntu py3.14 alone, and dispatch `full` again only when it is green (REST command above in the wake).
