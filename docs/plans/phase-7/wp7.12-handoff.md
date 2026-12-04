# WP7.12 hand-off

**Step.** Implement, after item 6; item 7 is handed to a Sonnet worker (its Executor), whose reply comes back
with the next helper's prompt.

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

**Open.** None.

**Next.** On the worker's reply, first run item 7's check yourself:
`uv run ruff check src/nanopnp/cli/reference.py docs/scripts/generate.py`, then `uv run mypy src/`, then
`uv run python docs/scripts/generate.py`. Then read `docs/_generated/reference/terms.md` against D2. Where it holds,
tick item 7 in `docs/plans/phase-7/wp7.12-the-verification-ledger.md` in its own commit. Then do item 8, reading
`.claude/skills/np-implement/finish.md` for the checkpoint, and item 9. Where the check fails, `git revert` the
worker's commit and hand item 7 to a new worker once.
