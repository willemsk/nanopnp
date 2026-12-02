# WP7.18 hand-off

## Step

Implement, by the first build helper (Opus 5.5 at high): item 1 done and ticked; item 2, the sweep, handed to a
`general-purpose` worker on Sonnet at high effort.

## Done

- `7ad121f` `feat: case schema v0.8 with physics.names (WP7.18 item 1)`.
- `792f802` `docs: tick WP7.18 item 1`.
- The next commit, `test: track the case artefact's v0.8 store name in FR-39's study test`, fixes the land's push
  gate: `tests/tier2/test_named_models.py` named the case artefact's store directory `nanopnp-case-v0.6`.

## Measured

- Item 1's six test files and `test_case_json_schema.py`, `test_stages.py`, `test_manifest.py`: 160 passed, 71 s.
- `tests/tier1/test_names.py` parts (a) and (e): 2 passed, 1.0 s.
- The failed land's push gate: 1 failed, 2129 passed; `tests/tier2/test_named_models.py` after the fix: 1 passed, 9 s.

## Decided

- `DEFAULT_CASE_HASH` moves to `d3fff55d…` and not back to the plan's measured `f4cbe9b9…`: the case artefact's own
  `schema` is `CASE_SCHEMA` too, so the identifier's move changes the hash besides the dumped `schema` key.
- The cylindrical pore fixture's walk has six stages, no `region` (its mesh is supplied): `test_names.py` lists
  `case`, `mesh`, `materials`, `solve`, `qoi`, `report`.
- The schema's refusal of `physics.names` is a `field_validator`, so its location is `physics.names`.
- An earlier physics model identifier is `io/models.py:EARLIER_MODEL_SCHEMAS`; an earlier case one
  `io/case.py:EARLIER_SCHEMAS` with `current(declared)`.
- Item 1 already swept `tests/tier1/test_case_schema.py`, `test_case_schema_v05.py` and `test_case_leaves.py`, and
  added VER-47's test to `test_case_schema.py`.

## Open

None.

## Next

Tick item 2 when the worker's commit is on the branch: run `uv run pytest -q tests/tier1/test_case_schema.py` and the
test files the worker's report lists, then tick `- [ ] 2.` in
`docs/plans/phase-7/wp7.18-a-fields-name-in-the-physics-model.md` in its own commit, and start item 3 in
`src/nanopnp/post/definitions.py`.
