# WP7.09 hand-off

## Step

Implement, at item 5: items 1 to 4 are done and ticked; item 4, the compaction checkpoint, ends this helper.

## Done

- `145b757` `feat: PHY-07's density continuity as a switch, off by default (WP7.09 item 1)`; `99113b4` its tick.
- `966aa4b` `test: VER-18's manufactured solution under a varying density with PHY-07's term (WP7.09 item 2)`;
  `1e0b612` its tick.
- `efb2a01` `test: the density continuity's measurement on the five ClyA cases and example 02 (WP7.09 item 3)`;
  `78760ef` its fix, the `sweeps/` folder laid out before the reference mesh.
- `ae03378` `docs: tick WP7.09 item 3, the density continuity's measurement`: the table is item 3's Outcome.
- This commit: item 4's tick and this note.

## Measured

- AM2's run: 6 passed in 2,044 s, `-n 2`, on this host. Largest change of a compared quantity: `eof_m3_s`
  −2.25×10⁻⁴ on example 02; on the five ClyA cases +1.15×10⁻⁴ (0.05 M −200 mV); every other quantity
  under 4.2×10⁻⁶. No `MOVES`: REV-223 closes at item 10, and NUM-04's NOTE takes the 2.25×10⁻⁴.
- This host is `linux-x86_64/AVX512_SPR`, 4 cores and 15 GB. With
  `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"`, as CI and `.claude/hooks/gate.sh` set it,
  `nanopnp.validation.stability.environment()` returns `linux-x86_64/X86_V3`, the golden's reference
  environment (checked). The earlier skips came from the variable's absence alone: item 7's walks can run and
  record here.

## Decided

- Item 1: the case check (`pipeline/checks.py:_check_switch_partners`) also refuses `density_continuity: true` beside
  a density model that applies no fit, as it refuses `variable_density: false` there (PHY-22). The ladder's
  `RUNG_HASHES` in `tests/tier1/test_model_interface.py` were re-recorded: each new digest equals the old with
  the `density_continuity` key removed.
- Item 3: example 02 is measured in `test_term_effects.py` beside the five cases, not by the guard walk.
- Item 7 adds the guard walk with its pin, in `tests/tier2/test_guard_numbers.py`:
  `test_ver80_the_density_continuity_holds_its_numbers`, the pattern of
  `test_ver80_a_flow_without_inertia_holds_its_numbers` with `{**SINGLE_RUNG, "physics.density_continuity": True}`,
  `_check_model(result, {"density_continuity": True}, "none")`, an assertion that `physics.density_continuity`
  is among the manifest's deviations, and walk `guard-density-continuity`; `DEFAULT` gains
  `"density_continuity": False` after `inertia`. It was left out of item 3 because
  `test_number_stability_file.py::test_ver62_every_golden_walk_is_asserted_by_exactly_one_test` fails on a walk
  with no pin.
- Item 7's `RUN` sets `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR"` and the three thread variables
  to 1, with `NANOPNP_RECORD_STABILITY=<git dir>/wp7.09-walks`. A factorisation at the reference mesh is
  6.2 GB, so no more than `-n 2` at that mesh.

## Open

None.

## Next

Item 5, the pore charge's force (D4), as the plan's *Implementation details*, item 5, says: start in
`src/nanopnp/physics/flow.py` with `pore_charge_force(context, side)`, then `physics/coupled.py`'s
`PORE_CHARGE_FORCE` and `MAXWELL_FORCES`, `physics/interface.py:ModelSolution.fixed_charge`, `post/forces.py`,
and VER-22's new case in `tests/tier2/test_force_routes.py`. Read NUM-28 and NUM-29 first
(`uv run .claude/scripts/clause.py NUM-28`). Done when
`uv run pytest tests/tier2/test_force_routes.py tests/tier1/test_forces.py` passes.
