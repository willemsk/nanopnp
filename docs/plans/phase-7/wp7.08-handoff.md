# WP7.08 hand-off

## Step

Implement, done: items 1 to 10 are committed and ticked, and the package's pull request is open, #710. The ship
comes next.

## Done

- `d584d03` test: a shape, a form and a stage from an installed package (WP7.08 item 9)
- `b0b2751` docs: tick WP7.08 item 9
- `c99d3ac` docs: the doors in the guides, the changelog and the records (WP7.08 item 10)
- `bd07354` docs: tick WP7.08 item 10

## Measured

- `tests/tier2/test_installed_package.py`, run in the foreground: 11 passed in 12 s, VER-85's four with VER-94's.
- VER-94: each cone 1.403605 × 10⁻⁸ S against the closed form's 1.407632 × 10⁻⁸ S, 0.286 %; the ring's `q_mesh_e`
  6.82 × 10⁻⁵ from −2. One CLI run of a cone: 1.3 s.
- `tests/tier1/test_extensions.py` with `test_reproduce_diagnostics.py`: 34 passed, 2 s. `uv run just docs`: green, 24 s.

## Decided

- A reproduction at another extension version exited 1: §5.3.3 puts each extension's record, version included, in
  the solve key, so every hash from the solve on moved. `api/reproduce.py:reproduce` now drops a differing artefact
  hash when `check_extensions` reports a drift, keeps a stage not reached as a drift, and names the skip in
  `Reproduction.unchecked`; §5.5's NOTE says so (`d584d03`). The plan's D6 grounding carries the correction.
- The doors' fixture is `tests/conftest.py:FIXTURE_DOORS_SOURCE`, written by the `doors_distribution` fixture;
  `_drawn_cone` takes its reservoirs from `CylinderPore(1.0, …).faces()[2:]`, as the plan says.
- `nanopnp env` lists four registrations, not the plan's five; the plan's row is corrected.
- The pull request body's Verification leaves the gate box for the land, and the knowledge box unticked: no
  durable finding.

## Open

None.

## Next

Run `/np-ship wp 7.08` on PR #710: read `.claude/skills/np-ship/wp.md` and start at its §0, from the PR.
