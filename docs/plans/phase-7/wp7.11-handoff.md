# WP7.11 hand-off

## Step

Implement, after the join: items 1 to 8 are ticked, items 9 and 10 are left. Both lane worktrees and their
branches are removed.

## Done

- Lane A, cherry-picked: `4bb4e00` item 1, `6791300` item 2, `fdee19d` item 3, `5322915` item 4.
- Lane B, cherry-picked: `5812e85` item 5, `0d00601` item 6, `5bc0a94` item 7.
- `6b4d0f1` docs: join lanes A and B (WP7.11 item 8).
- This note's commit, `docs: WP7.11 hand-off, join`.

## Measured

- The lanes, from the fan-out's commit at 13:06 to each lane's last commit: lane A 32 minutes, lane B 24 minutes.
  The plan's estimates (D10) were serial 255 minutes and lanes 190. The join took about 15 minutes.
- The joined lanes' test files and `tests/tier2/test_examples_04_python_api.py`: 93 passed in 26 s at `-n 4`.
- `uv run just docs`: passes in 18 s.

## Decided

- The join already wrote the records that item 10 lists, except REV-182: six review items set `fixed`,
  `changelog.d/wp7.11.md`, `knowledge/log.d/2026-12-04-wp7.11.md`. Appendix A needed no edit, because the plan's
  commit wrote the FR-28 and IF-07 rows. Item 10 is left with REV-182, after item 9, and its land.
- The fan-out has landed (`land: pushed 9e1ba0e`), so no `--lease` is needed any more.

## Open

None.

## Next

Item 9, as `main`. Write `tests/tier2/test_density_2wcd.py` as the plan's *Implementation details*, Item 9,
says (D9; read `tests/tier2/test_contour_2wcd.py` and example 07's `charge:` block first), and commit it as
`test: ... (WP7.11 item 9)`. Then hand back `RUN`:
`uv run pytest --slow tests/tier2/test_density_2wcd.py -k polar > <git dir>/wp7.11-polar.log 2>&1`, with
`land: yes`. A miss of D9's mark goes to the author before the merge (RUL-P7.1-8).
