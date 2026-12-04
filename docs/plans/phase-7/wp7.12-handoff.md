# WP7.12 hand-off

**Step.** Implement, at item 8's checkpoint; items 1 to 8 are ticked, item 9 is next.

**Done.**

- `c2046e6` docs: tick WP7.12 item 2
- `03a1262` test: restore the varying density's pressure assertion (WP7.12 item 2)
- `78de48b` feat: manufactured sources with varying coefficients, a wall distance and PHY-23's terms (WP7.12 item 3)
- `b25f1de` docs: tick WP7.12 item 3
- `fb29852` test: PHY-23's decrement and force under a manufactured solution (WP7.12 item 4)
- `ace4901` docs: tick WP7.12 item 4
- `501a642` test: the corrections under a manufactured solution (WP7.12 item 5)
- `a304bac` docs: tick WP7.12 item 5
- `12aab22` feat: each shipped term's and correction's analytic case, held to the ledger (WP7.12 item 6)
- `2be0c8d` docs: tick WP7.12 item 6
- `1f26cf4` docs: the verification ledger's page (WP7.12 item 7), by the Sonnet worker
- `62479b2` docs: tick WP7.12 item 7
- `9d7fea1` docs: tick WP7.12 item 8
- this note's commit.

**Measured.**

- Item 2's check: the seven files passed 55 tests in 69 s on four workers.
- VER-98, the meshes 0.4, 0.2 and 0.1 nm, unstabilised, steric `borukhov` on. Minimum rates: `φ̃` 2.94, `ũ` 3.04,
  Na⁺ 2.61, Cl⁻ 2.12, `p̃` 2.68. Finest errors: `φ̃` 7.1 × 10⁻⁶, `ũ` 2.9 × 10⁻⁶, Na⁺ 7.4 × 10⁻⁷, Cl⁻ 6.0 × 10⁻⁷.
  The test runs in 15 s.
- VER-99, the same meshes, unstabilised, steric off, `d = 2 − r`. Minimum rates: `φ̃` 2.99, `ũ` 3.01, Na⁺ 3.19,
  Cl⁻ 3.15, `p̃` 2.52. Finest errors: `φ̃` 7.7 × 10⁻⁶, `ũ` 2.9 × 10⁻⁶, Na⁺ 1.2 × 10⁻⁶, Cl⁻ 1.4 × 10⁻⁶. The test runs in 10 s.
- `uv run just ledger`: 19 tests passed in 57 s, recording 73 measurements on `ace4901`. `tests/tier2/test_mms.py`
  passes 7 tests in 53 s on four workers.
- Item 7: `docs/scripts/generate.py` wrote 300 pages; `terms.md` holds six models, `willems2020_nacl`'s five
  properties, `borukhov`, twelve case tables (VER-03 to VER-99) and the record line.

**Decided.**

- Item 2's worker left `assert min, ...` in the varying density's pressure check, which always passed;
  `03a1262` restores it.
- VER-98's model carries steric `borukhov`, since its row names `epnp-ns`'s terms. VER-99 turns steric off, as its
  row says.
- The VER-98 parts are compared as follows. The force's largest magnitude is compared with the ionic force's. Each
  ion's decrement divergence is compared with its migration divergence. Both comparisons use planar divergences
  and start at `r = 0.05` nm.
- In `validation/mms.py`, these are public: `coefficient_names`, `diffusivity_name`, `mobility_name`, `VISCOSITY`,
  `PERMITTIVITY`, the accessors `diffusivity`, `mobility`, `viscosity`, `permittivity`,
  `permittivity_sensitivity`, `excess_potential` and `branch_conditions`.
- VER-70's scan rejects a gate written as `>`, so the off-axis check reads `not (... <= bound)`.
- Item 7's page, reviewed against D2: the cases tables carry a "Must stay" column (above for an order, below for
  an error); with no ledger the cases section says so and shows no numbers. The old title "Terms and their cases"
  stays in `CHANGELOG.md`, a released entry. `docs/_generated` is untracked.

**Open.** None.

**Next.** Do item 9 of `docs/plans/phase-7/wp7.12-the-verification-ledger.md` (its *Implementation details*,
**Item 9**): write `knowledge/06-numerics-fem/the-dielectric-decrements-order.md` from VER-98's numbers above, set
`status: fixed` in `docs/project/review/REV-6.17-2.md`, write `changelog.d/wp7.12.md` and
`knowledge/log.d/2026-12-04-wp7.12.md`. Commit, tick item 9 in its own commit, then follow
`.claude/skills/np-implement/finish.md`, *Keeping the record straight* and *Finishing*, and hand back `DONE` with
`land: yes`.
