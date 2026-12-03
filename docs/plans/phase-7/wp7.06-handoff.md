# WP7.06 hand-off

## Step

Implement, first helper (Opus 5.5 at high): items 1 to 4 built and the compaction checkpoint, item 5,
ticked. Items 6, 7 and 8 remain.

## Done

- `ce01871` refactor: the deployed coefficient and its element means into post (WP7.06 item 1)
- `7a45d55` refactor: the charge map's block means onto StoredLattice (WP7.06 item 2)
- `e61a8f0` refactor: the maps' colour scales and the axial cuts into plot.data (WP7.06 item 3)
- `ad1ad8d` refactor: the 3D scenes' data into post.scenes (WP7.06 item 4)
- the ticks of items 1 to 5, each a `docs: tick WP7.06 item <k>` commit; this note.

## Measured

- 49 passed: `test_scenes.py`, `test_gui_render.py`, `test_backend_guard.py`, `test_gui_viewmodels.py`,
  `test_layering.py`, `test_source_conventions.py`, after item 4.
- 33 passed: `test_figures.py`, `test_analysis.py`, `test_meso_charge.py`, `test_gui_charge.py`,
  `test_gui_render.py`, after item 3.

## Decided

- `ElementMeans.read` is a classmethod; `MapScale` has an `ends` property, `(low, high)`, which the shell
  reads.
- `axial_cuts` takes z in nm as `* 1e9`, as the shell's `_z_samples` did, so the cut's samples are the
  shell's to the bit.
- `render_charge` takes `limit` and the range from `colour_scale(np.asarray(scene.sampled))`, `.largest`
  and `.full()`; `gui/render.py` imports `plot.data` and `post.scenes` at module scope, and still loads no
  `ngsolve` (checked in a fresh process, and by `test_gui_viewmodels.py`).
- `StoredLattice.block_means`' refusal of a block under one node has no test: it is not a numerical gate
  (§8.2.13 N1). The block test runs both quantities at origin r = 0 and 0.5, so the zero-weight axis
  column of a volume density is covered.
- `test_meso_charge.py` imports `_volumes_m3` from `test_deployed.py`, as `test_cli.py` imports from
  another test file; ruff sorts `test_deployed` among the third-party imports.

## Open

None.

## Next

Start item 6 of `docs/plans/phase-7/wp7.06-the-shells-numbers-into-the-library.md`, the quality bars:
read `src/nanopnp/mesh/quality.py`, `src/nanopnp/gui/web/continuum_tools.py` (`show_histogram`) and
`src/nanopnp/gui/web/plane.py` (`_mesh_layer`), as `.claude/skills/np-implement/wp.md` says; then items 7
and 8, and the finishing of `.claude/skills/np-implement/finish.md` with the PR.
