# WP7.07 hand-off

## Step

Implement, done. Items 1 to 10 are ticked; the package's PR is
[#707](https://github.com/willemsk/nanopnp/pull/707), branch `ccr-e5177109-xnba3l`, its body brought to the tree
with item 10 before this hand-back. No question is out.

## Done

- `2151e58d` fix: a field may not take a record number's name, interface 0 (WP7.07 item 10)
- `7a95a3ad` docs: tick WP7.07 item 10
- This step's commit, `docs: WP7.07 hand-off, implement done`.

## Measured

- Item 10's five test files and `tests/tier1/test_layering.py`, 8 workers: 137 passed in 45 s.
- `tests/tier2/test_installed_package.py`: 4 passed in 5.6 s.
- `uv run just docs`: builds in 23 s.

## Decided

- `record_keys` reads `OUTPUTS.get`, as the plan says: `check_document` refuses an unregistered output before
  `check_names` runs in `pipeline.case.resolve`.
- `_admit` also refuses an output stating a key of `ALWAYS_KEYS`, so stage 11's old overwrite check went (the
  plan's Outcome of item 10).
- `docs/design/kernel.md`'s `API_VERSION`, 1, stays as a record of WP6.17, as its `register_model` did; the
  rulings' `.holds.yaml` lines keep `open: WP7.07` for the ship to settle, as RUL-7.07-1's does.

## Open

None.

## Next

`/np-ship wp 7.07` on PR #707, the ship's model Sonnet 5.5 at medium effort: `.claude/skills/np-ship/SKILL.md`,
its review covering items 1 to 10.
