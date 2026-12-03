# WP7.07 hand-off

## Step

Plan, item 10's version revised on the author's ruling, before item 10 is built. Items 1 to 9 are ticked and
landed; the package's PR is [#707](https://github.com/willemsk/nanopnp/pull/707), branch `ccr-e5177109-xnba3l`.
Item 10 is unbuilt. One `ASK` is out: whether the other version tags not at 0.x are renumbered.

## Done

- This step's commit, `docs: WP7.07 hand-off, item 10's version ruled`: RUL-7.07-3 added to
  `specification/history/wp7.07-the-librarys-shape.md` and its `.holds.yaml`, RUL-7.07-2's consequence no longer
  raising the version, RUL-6.17-3's first cell pointing to RUL-7.07-3; §2.7's Versioning NOTE and §5.5's NOTE on an
  installed package amended; `.claude/rules/python.md`'s restructuring line; VER-52's stale `nanopnp/region/v1`
  corrected to `v0.5`; the plan's D9, grounding, item 10's details, a *Verification* row, *Out of scope*, *Open
  questions*, In brief and status.

## Measured

- The plan: 4,227 words outside its Outcome; 1,005 in `### Grounding`, 1,101 in `### Implementation details`,
  2,121 outside both. Before this step: 4,075, 961, 1,093 and 2,021. The In brief: 260 words.
- `decisions.py --check`: passes.

## Decided

- The survey of versions nanopnp declares, on `622424d6`: at 0.x, the case schema and every other
  `nanopnp/<family>/v0.N` schema (`v0.5` to `v0.9`). Not at 0.x: `Registrar.API_VERSION` (1, renumbered 0 by item
  10); `pipeline/extension.py`'s `nanopnp/stage/<name>/v1`, the artefact schema of a stage of one's own (§5.5);
  `core/hashing.py:HASH_PREFIX`, `nanopnp/hash/v1`, prefixed to every content hash; `charge/kernel.py:KERNEL_ID`
  `azimuthal-mean-3d-gaussian/v1`, `LATTICE_RECORD` `origin-and-spacing/v1`, and
  `charge/dielectric.py:TRANSITION_ID` `cubic-step-over-signed-distance/v1`, each in the charge stage's key.
- Not versions under the rule, written into §2.7 and RUL-7.07-3: the revision counters
  `SOLVE_ALGORITHM_REVISION` and `CHANNEL_AXIS_REVISION`, 1, whose bump is the route that moves a stale key
  (§5.3.2); another project's format (`gui/render.py:RENDERER_VERSION` 0.2.39, Mol*'s MVS 1.4, PDB2PQR 3.7.1).
- Renumbering the hash prefix moves every artefact key: every store misses once, the keys pinned in tests
  (`tests/tier2/test_exclusion_keys.py:KEYS_V05`, `tests/tier1/test_artefact_hashing.py`) are re-pinned, and
  `nanopnp reproduce` of an earlier v0.8 pre-release's run reports every stage's key as drift. The charge tags
  do the same for a structure's charge, solve and QoI keys. The stage schema moves only a stage of one's own's key.

## Open

The `ASK` handed back, verbatim in its JSON: the stage schema's renumbering, and the hash prefix's and the three
charge tags'.

## Next

Record the author's answers as RUL-7.07-4 in `specification/history/wp7.07-the-librarys-shape.md`, with its
`.holds.yaml` line, and replace §2.7's last sentence ("Whether the tags written before the rule …") in
`specification/02-product-overview.md` with what the answers make hold. A renumbering the author defers to a chore
gets `docs/project/review/REV-7.07-1.md`; one pulled into WP7.07 joins item 10's details and its *Verification*.
Run `uv run .claude/scripts/decisions.py --check`, commit as `docs: WP7.07 hand-off, the version tags ruled`, and
hand back. Then an `np-builder` builds item 10 of `docs/plans/phase-7/wp7.07-the-librarys-shape.md` by
`/np-implement wp 7.07`, its details under *Item 10, the record's numbers*; its done-criterion runs `uv run pytest
tests/tier1/test_names.py tests/tier1/test_qoi_stage.py tests/tier1/test_extensions.py
tests/tier1/test_model_interface.py`, and the land runs the rest. Then `/np-ship wp 7.07`.
