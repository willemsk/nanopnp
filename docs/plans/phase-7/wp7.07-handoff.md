# WP7.07 hand-off

## Step

Implement, third helper (Opus 5.5 at high): item 7 of [the plan](wp7.07-the-librarys-shape.md) is done and
ticked. Item 8's executor is a `general-purpose` agent on Sonnet at high effort, handed back as `WORKER`.
Items 8 and 9 remain.

## Done

- `faeba158` refactor: the callers name Project's parts (WP7.07 item 7), by the worker.
- `dd7d95ff` docs: tick WP7.07 item 7.

## Measured

- Item 7's done-criterion, the eleven test files on 8 workers with a browser: 247 passed, 0 skipped, 407 s.
  The worker's run without a browser had 101 passed and 146 skipped.
- `uv run mypy src/`: 237 files, no issue. `uv run just docs`: builds, 22 s.

## Decided

- The GUI browser tests run here. Playwright 1.65.2 looks for `chromium_headless_shell-1255`, but the
  container has build 1243, so the tests need `NANOPNP_CHROMIUM=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`.
  `NANOPNP_REQUIRE_BROWSER=1` turns a skip into a failure. `tests/tier1/test_gui_screens.py`'s `_launch` reads
  both variables.

## Open

None.

## Next

Hand item 8 to the worker whose prompt the hand-back carries. When it replies, the next helper reads *Item 8* of
`docs/plans/phase-7/wp7.07-the-librarys-shape.md`. It runs `uv run ruff check .` and `uv run mypy src/`. It
checks with `grep -rn "PACKAGE_ROOT\|RADII_SCHEMA\|chord_nm\|require_reference\|field_bounds\|deviations_group\|DEFAULT_WALL_H_NM\|mesh_size_report\|default_potential_range_mV\|DELTA_LABELS\|read_report\|PROBE_FIELDS\|A16_IO\|has_run\|module_differs\|stale_release_literals\|requirement_releases\|release_pairing_mismatches\|plane_row\|pixel_centre\|pixel_of\|def summarise" src/ tests/ .claude/scripts/ docs/design/generators/`
that no listed name survives. It runs `uv run pytest tests/tier1/test_qoi.py` and the test files the worker's
commit touched (`git show --stat <sha>`), with the browser variables above where a GUI file is among them. Then it
ticks item 8 in its own commit and starts item 9 in the main session.
