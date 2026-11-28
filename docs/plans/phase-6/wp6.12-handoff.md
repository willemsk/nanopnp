# WP6.12 hand-off

## Step

Implement, at the compaction checkpoint: items 1 and 2 are committed, item 3 ticks itself. The package's pull
request is open, [#231](https://github.com/willemsk/nanopnp/pull/231), head `claude/clever-lamport-4y01q3`.

## Done

- `3ef64e4` feat: each registered model a list of kernel terms, its declared terms derived
- `52d9ac1` feat: poisson, pb and pb-linear composed from their terms
- This commit: the ticks of items 1 to 3, two *Grounding* D3 facts corrected, this note.

## Measured

- The comparison, `.git/wp6.12/compare.py --against .git/wp6.12/stored.pkl` (uncommitted; the operators stored
  from `4ba384f` before the first edit), on the 118-element cylinder: after item 1 and after item 2, residual and
  Jacobian of `pb`, `pb-linear`, `poisson` (estimated rule and rule 8), `pnp`, `pnp-ns` and `epnp-ns` all 0
  difference, bit for bit.
- Each derived display tuple equalled the deleted one field by field before the five were deleted.
- Item 1's six test files: 91 passed, 142 skipped (the screen tests skip here). Item 2's eleven files, the two
  Tier 2 files among them: 154 passed in 30 s.

## Decided

- `physics/pb.py:potential_context(space, measures, inputs, *, fluid=None)` is public: `screened_residual`,
  `PoissonModel.residual_form`, `tests/tier2/test_maxwell_sphere.py` and `test_charge_quadrature.py` build their
  context through it, in place of copying `ground.py:context`.
- `kernel.Side` is a frozen dataclass with its own `__init__` (`functions, variables=None, coefficients=None,
  density=None`); its fields `given_variables` and `given_coefficients` back the properties `variables` and
  `coefficients`, which raise a `RuntimeError` when absent.
- `potential_slots` gives the mobile-charge slot the bonus too; `poisson` adds nothing to it.
- `coupled_builder` passes `flow=False` itself for `pnp`, so a `flow=` option there is still a `TypeError`; for the
  other two `flow` stays a build option.
- VER-41's walk (`test_qr03_every_fixed_charge_source_carries_the_charge_s_rule`) reads every `physics/*.py` but
  `coupled.py` and `poisson.py`, a call with a literal `None` rule skipped, so item 4's split needs no edit there.
- For item 6: `docs/design/kernel.md` lines 71 to 74 and `docs/project/physics-models.md` lines 89 to 93 still name
  the deleted forms, and `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md` line 290 names
  `charge_source`. `CHANGELOG.md` lists `ModelDeclaration(kernel_terms=)`, `coupled_builder`, the five deleted
  forms (`poisson_operator`, `charge_source`, `surface_charge_term`, `linear_pb_operator`,
  `nonlinear_pb_residual`), the five deleted tuples, `solve_step`, `screened_residual`, `potential_context` and
  `Side`'s optional fields. Appendix A's FR-20, FR-40, QR-13 and QR-14 rows and §5.4.4's NOTE are not yet edited.

## Open

None.

## Next

`/np-implement wp 6.12` at item 4, the split of `src/nanopnp/physics/models.py` by the plan's *Implementation
details* table: first run `uv run python .git/wp6.12/compare.py --against .git/wp6.12/stored.pkl` to confirm 0,
then create `src/nanopnp/physics/interface.py`. The comparison script imports `create` from
`nanopnp.physics.registry` once that module exists. Item 5 is a `RUN` hand-back; the next model is Opus 5.5 at high
effort.
