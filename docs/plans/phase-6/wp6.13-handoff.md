# WP6.13 hand-off

## Step

Implement, done in one helper: items 1 to 3 committed and ticked, the PR opened. The ship is next.

## Done

- `41242be` feat: a planar 3D measure, and each measure refuses another dimension
- `0f40007` test: VER-83, VER-13's cylinder on three tetrahedral meshes
- `ce948a8` docs: WP6.13 records
- This commit: the plan's delivered status and item 3's tick, and this note.
- [PR #232](https://github.com/willemsk/nanopnp/pull/232), `feat: WP6.13 — VER-13 on a 3D mesh`, head
  `claude/sweet-shannon-8vdgaf`, base `main`; its body brought to the tree before this hand-back.

## Measured

NGSolve 6.2.2606, four cores, UMFPACK, a single-field linear solve (no stabilisation):

- VER-83's relative `L²` errors 3.765 × 10⁻³, 4.586 × 10⁻⁴, 6.055 × 10⁻⁵ at `h` 0.2559, 0.1225, 0.0630 (750,
  6,829, 50,334 tetrahedra; 1,523, 11,311, 76,192 unknowns); orders 2.86 and 3.04 against `h`, 3.04 and 2.92
  against the nominal 2; the same errors to four digits at the extra order 6.
- The test: 9.34 s; its process peaks at 1,598,256 KiB.
- `uv run just docs`: green, 16 s, `mkdocs.yml` unchanged.
- The item 1 files with `tests/tier2/test_electrostatic_benchmarks.py`: 27 passed in 8.8 s. The rest is the land's.

## Decided

- `tests/tier1/test_charge_quadrature.py::test_qr03_an_explicit_rule_holds_on_a_one_dimensional_mesh` integrated a
  1D mesh under `PLANAR`, which D2 now refuses. Its `SEGM` form is asserted against the exact 0.1 directly; the
  `PLANAR.integrate` leg it compared with is the refused route. Recorded in the plan's *Grounding* D2.
- CON-01's NOTE's item 1 wording landed in item 2's commit (`0f40007`), not item 1's: the first commit command was
  refused whole by the hook before its edits ran.
- The PR's body was written before the implementation; its In brief and sections are brought to the tree in this
  step.

## Open

None.

## Next

1. `/np-ship wp 6.13` on PR #232 (`.claude/skills/np-ship/wp.md` §0), at the review: hand back `REVIEW` for the
   full review of the package.
