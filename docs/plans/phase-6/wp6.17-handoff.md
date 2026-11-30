# WP6.17 hand-off

## Step

Implement, done: items 1 to 7 of [the plan](wp6.17-the-installed-packages.md) are ticked, both Status lines and
the stream's `current.md` updated. PR #650, `feat: WP6.17 — the installed packages`, is open on
`ccr-64048e14-r5n65x`; this hand-back lands items 5 to 7 with `land: yes`. Next is the ship.

## Done

- `630bf8d` test: VER-85, a term from an installed package solved in a fresh process (WP6.17 item 5)
- `04e4343` feat: the workbench's mark, the reference of terms and the extensions guide (WP6.17 item 6)
- `cfa8282` docs: the specification, records and notes of the installed packages (WP6.17 item 7)
- `864d3eb` docs: WP6.17 delivered, its status lines and the stream's position
- The ticks of items 5 to 7, and this note.

## Measured

- VER-85 (a): 0.155 % from 1.5 times the Maxwell–Hall form, G = 1.473840e-08 S against 1.476123e-08 S.
- `tests/tier2/test_installed_package.py`: 4 tests, 5 fresh processes, 6.0 s.
- `uv run just docs`: exit 0. `render_shell.py --only physics`: 0 page errors, 0 failed checks on the 8 equations
  shots.

## Decided

- The fixture's factory is `tests/conftest.py:write_extension_distribution` (fixture `extension_distribution`,
  session scope), writing `<module>.py` and `<module>-<version>.dist-info/` with `METADATA` and
  `entry_points.txt`; the raising distribution's source is in the test file.
- `run.json`'s numbers are canonical-encoded; the test reads them through `core/hashing.py:decode_floats`.
- The two fixture variants share one digest (a term's `verified_by` is data, not code): recorded as an Outcome
  under the plan's D7 grounding, not asserted.
- The workbench writes `verified by <cases>` (class `term-case`) after a shown term's clauses, and `unverified`, or
  `unverified: <names>` where a joined term is the blank one (class `term-unverified`, `--warn`).
- `cli/reference.py:API_SECTIONS` lists `nanopnp.pipeline.registrar` under *Extensions*; the reference page is
  `reference/terms.md`, *Terms and their cases*.
- REV-6.17-4's check added two entries: `physics/interface.py:ModelBuilder` (called with `electrolyte` and
  `concentration_M`) and `_COUPLED_ARGUMENTS`' `classical`; no parameter or field was renamed.
- The guide's package uses setuptools with `py-modules`; it was not installed and run here, VER-85's fixture
  covering the mechanism.

## Open

None handed back.

## Next

`/np-ship wp 6.17` on Sonnet 5.5 at medium effort: read `.claude/skills/np-ship/SKILL.md`, then its `wp.md` §0,
which resumes from PR #650 (`gh api repos/willemsk/nanopnp/pulls/650`). The PR's **Measured** takes the main
session's usage line for items 5 to 7.
