# Code review 113: WP6.16, the author's pull-in of REV-304 to REV-306

2026-11-29 · PR #640, branch `ccr-c673cc9f-c36jx2`, head `af07ce0` on base `b93fd3f` · scope: the builder's three
commits `2c769ff`, `4fcca9a` and `af07ce0`, read from `git diff b93fd3f...af07ce0`, against
the hand-off `docs/plans/phase-6/wp6.16-handoff.md` at `fd628b2`, since deleted, REV-304, REV-305 and REV-306's sections in
[review-items.md](../project/review-items.md), the plan's D3, NUM-22, NUM-27 and its NOTEs, NUM-28 and CON-01's NOTE ·
reviewer: `np-reviewer`, Opus 5.5 at high effort, no `/code-review` hunt on this diff · status: completed.

Probes: every public function of `post/forces.py` that multiplies by `TWO_PI`, and the path each takes to
`_require_axisymmetric`; every caller of `reaction_flux_currents` and `reaction_force` in `src/`, `tests/`,
`docs/`, `knowledge/` and any notebook; the Schur approximation's sign flipped (`matrix + mass`) in a working copy,
`test_num22_the_split_reproduces_a_five_field_direct_solve[False]` run on it, the change reverted. Tests run:
`tests/tier1/test_forces.py`, `tests/tier1/test_qoi.py` and `tests/tier2/test_iterative_solve_2d.py`, all passing
after the fix. No `gate.sh run` or `--nightly`. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Medium | `src/nanopnp/post/forces.py:763-798` | Axis 2 and 3 (REV-306's recommendation and NUM-27's NOTE; "never return a plausible wrong answer"). `reaction_force` is public, in `__all__`, and returns `-TWO_PI * force_N * traction` with no measure, so a caller with a planar 2D solution gets a per-unit-depth force times `2π` with no error: the fault REV-306 closes on every other route. Inside the package it is reached only through `extract`, after `_integrands`' refusal, so no stage meets it. Confirmed | Fixed: `measures` is a required keyword, refused by `_require_axisymmetric` before anything else and checked against the mesh's dimension after the residual check, as `reaction_flux_currents` does; `extract` passes its own; the two refusal tests pass `AXISYMMETRIC`, and `test_num27_the_forces_refuse_the_planar_measure_rather_than_put_two_pi_on_it` checks the reaction route too. A small edit that mirrors REV-305 and moves no ruling, so no row. REV-306's section and `CHANGELOG.md` say so |
| 2 | Nit | `docs/plans/phase-6/wp6.16-ver-17-on-a-3d-mesh.md:49` | Axis 2 (the plan states what the code does). D3 read "takes `measures`, the axisymmetric one by default, … (the ship made it a required keyword, REV-305)": two contrary statements in one sentence. Confirmed | Fixed: D3 says the keyword is required since the ship and that the plan had the default |

The commit is `fix: close the review gaps in the forces' reaction route`, with this report.

## Checked and found true

- **REV-306, the refusal.** `_integrands` refuses first, before any mesh or model access, and `domain_force`,
  `surface_force`, `dielectric_gradient_residual` and `extract` each build their terms through it;
  `electrostatic_domain_force` and `electrostatic_surface_force` refuse on their first line. With finding 1, every
  public path that multiplies by `2π` refuses a measure that is not axisymmetric. The test's `match` is the
  refusal's own phrase, and the solution has no space, so no later error can pass it. CON-01's NOTE and the
  `CHANGELOG.md` line state the behaviour.
- **REV-305, the keyword.** `measures` has no default; `qoi.extract` passes its own; every test call site passes it
  (`AXISYMMETRIC`, or VER-40's `replace` of it); no call in `docs/`, `knowledge/` or a notebook. A planar 2D caller
  now reaches `azimuthal_factor`'s refusal, and the 3D test still reaches the dimension refusal first.
- **REV-304, the bounds.** With the Schur approximation's sign flipped the five-field solve still converged and
  matched the direct solve, and took 118 to 152 GMRES iterations a step, two to two and a half times the bound of
  60, against 41 to 44 measured with the right sign: the bound catches the fault with margin on either side, and a
  count is deterministic on a fixed mesh. Without the flow there is no Schur block; the bound of 40 against 33 at
  most guards the potential and ion cycle, the only preconditioner there. `_captured` passes no measure where the
  flow is absent, as the bare `SplitGmres` builder did before.

## Not assessed

- The flipped sign under the pressure constraint (`[True]`): the run stopped at the first failure; the builder
  reports both fail.
- Iteration counts on platforms other than this Linux machine; CI's three runners are the check.
