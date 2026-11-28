# WP6.12 hand-off

## Step

Implement, after item 4: items 1 to 4 are committed and ticked; item 5, the thirteen walks, is handed back as a
`RUN`. The package's pull request is open, [#231](https://github.com/willemsk/nanopnp/pull/231), head
`claude/clever-lamport-4y01q3`.

## Done

- `3ef64e4` feat: each registered model a list of kernel terms, its declared terms derived
- `52d9ac1` feat: poisson, pb and pb-linear composed from their terms
- `6120ff2` docs: WP6.12 hand-off, implement items 1 to 3
- `4984881` refactor: physics/models.py split into interface, registry and the model modules
- This commit: item 4's tick, this note.

## Measured

- The comparison, `.git/wp6.12/compare.py --against .git/wp6.12/stored.pkl`, after item 4: residual and Jacobian of
  all seven configurations 0 difference, bit for bit (as after items 1 and 2).
- Item 4's four files (`test_model_interface.py`, `test_layering.py`, `test_backend_guard.py`,
  `test_public_api.py`): 70 passed in 45 s. Collection of every tier with `--nightly --slow`: 2,099 tests, no error.
  The commit hook (lint, format, mypy, Tier 1) passed on `4984881`.

## Decided

- `_check_fixed_charge` and `_reject_unknown` stay private in `physics/interface.py`; `coupled_model.py`,
  `single_field.py` and `registry.py` import them from there. `logger` is in `coupled_model.py` and `dielectric.py`,
  `_STERIC_LEAF` in `coupled_model.py`, the `TYPE_CHECKING` protocol checks in `registry.py`.
- `ModelBuilder` is in `interface.py`, beside the protocols; `registry.py` imports it.
- `cli/reference.py:API_SECTIONS` keys both `nanopnp.physics.interface` and `nanopnp.physics.registry` to "Physics
  models", as `core/public.py`'s five rows now name the two.
- Tests that monkeypatch `damped_newton` or `species_concentrations_SI` patch `nanopnp.physics.coupled_model`,
  where `CoupledModel` looks them up (`test_gate_builds.py`, `test_case_leaves.py`).
- For item 6, beyond the last note's list: `docs/project/modularity.md` lines 148, 258 and 284 name
  `physics/models.py`; `architecture-survey.md` lines 156 to 172; `docs/design/kernel.md` line 193 and its table at
  lines 208 to 212; `docs/project/physics-models.md` lines 79 and 115;
  `knowledge/07-software-stack/25-complexity-and-import-contract-tools.md` line 53 (`io.resolved` to
  `physics.models`, now `physics.interface`) and `knowledge/06-numerics-fem/09-ngsolve-traps-found-by-implementing.md`
  (the import timing of `nanopnp.physics.models`). The `CHANGELOG.md` entry lists the split: the five modules,
  `inf_sup_problem` and `equal_order_stabilisations` now in `physics.stabilisation`, and no re-export.

## Open

None.

## Next

Item 5 is the main session's `RUN`; the helper after it reads the log at `.git/wp6.12/walks.log`. Done when it shows
no failure and no skip and its `number stability` section lists thirteen walks; then write item 5's Outcome, each
walk's largest drift, under item 5 in `docs/plans/phase-6/wp6.12-a-model-as-a-list-of-terms.md`, tick item 5 with no
sha (it commits nothing), and go on to item 6. A failed or skipped walk of VER-62 is `BLOCKED`; a guard walk beyond
10⁻⁸ is investigated, never re-recorded to fit (D7). The next model is Opus 5.5 at high effort.
