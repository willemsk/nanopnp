# WP7.18 hand-off

## Step

Implement, by the second build helper (Opus 5.5 at high): items 2, 3 and 4 (the checkpoint) ticked. Item 5 is next.

## Done

- `f63c1f9` `chore: move case and physics-model identifiers to v0.8 (WP7.18 item 2)`, by the Sonnet worker.
- `b350dae` `docs: tick WP7.18 item 2`.
- `0a63d8c` `feat: read each field by the physics model's name (WP7.18 item 3)`.
- `1ebaa37` `docs: tick WP7.18 item 3`.
- The next commit, `docs: WP7.18 hand-off, checkpoint`, ticks item 4 and writes this note.

## Measured

- Item 2's 54 edited test files and `test_case_schema.py`: 577 passed, 252 s (`-n auto --dist loadfile`).
- `test_names.py`, parts (a) to (e): 13 passed, 3.0 s.
- Item 3's files with `test_results.py`, `test_qoi_stage.py` and `test_case_schema.py`: all pass.

## Decided

- `field_names` refuses a stored name that is reserved, or a clash among fields, components, a current density's
  size, `r`, `z`, `F`, `speed` and `space_charge`, whether or not the table renamed it; its message ends
  "Give another name in physics.names." only where the table is not empty. `check_names` prefixes `physics.names: `.
- `speed` is built from the field whose library symbol is `u`, under its model name; `space_charge` from each
  `c_<species>_mol_m3` key's model name.
- `field_keys` adds a current density per species only where `solves_transport(model)`, as `current_densities` does.
- `check_names` carries a one-line docstring: `pipeline/checks.py` sits at 1261 lines under MOD-13's bound of 1266
  (`tests/tier1/test_layering.py`).
- `Definitions.unused` is a public dataclass field after `hidden`; `_checked` takes `unused=`.
- `test_names.py` part (b) reads the renamed run through `for_fields(..., names=TABLE)`: `RunData.names()` comes in
  item 5, whose part (f) reads the run's own table by default. Part (d) without flow sets `numerics.continuation:
  none`, as the ladder refuses `physics.flow: false`.

## Open

None.

## Next

Start item 5: `src/nanopnp/api/results.py` gains `RunData.names()` (reading `physics.names` of `<run>/case.yaml` as
`valences` does) and `definitions(entries=None, *, names=None)`; `src/nanopnp/pipeline/run.py:_run_key(manifest,
names)` adds `keyed["names"]` only for a table not empty, `_walk` passing `document.physics.names`. Add parts (f)
and (g) to `tests/tier1/test_names.py`, then run `uv run pytest -q tests/tier1/test_results.py tests/tier1/test_run.py
tests/tier1/test_names.py`.
