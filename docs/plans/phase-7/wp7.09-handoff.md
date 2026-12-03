# WP7.09 hand-off

## Step

Implement, item 3: the measurement's code is committed; its run is handed back as `RUN`. Items 1 and 2 are done and
ticked.

## Done

- `145b757` `feat: PHY-07's density continuity as a switch, off by default (WP7.09 item 1)`; `99113b4` its tick.
- `966aa4b` `test: VER-18's manufactured solution under a varying density with PHY-07's term (WP7.09 item 2)`;
  `1e0b612` its tick.
- `efb2a01` `test: the density continuity's measurement on the five ClyA cases and example 02 (WP7.09 item 3)`.
- `78760ef` `fix: lay out the sweeps folder before the reference mesh in the density continuity's measurement (WP7.09
  item 3)`: the first RUN failed in 5.8 s on the five ClyA cases, `nanopnp mesh --out` refusing the missing
  `sweeps/` folder; example 02 passed. The RUN is handed back again.

## Measured

- VER-18's second solution (2 M, density correction alone, term on): every field converges at its order, the
  finest error under 10⁻⁴. With the term left out of the solve or of the source, the velocity's error floors at
  2×10⁻³ and the pressure's at 3×10⁻² on 0.4, 0.2 and 0.1 nm.
- Example 02's charged pore, ladder off-solve against one Newton solve with the term on, foreground smoke of
  `test_term_effects.py[epnpns.case.yaml]`, 5 s: `eof_m3_s` −2.254×10⁻⁴ relative; currents and conductance
  +3.6×10⁻⁶; transport number −4.5×10⁻⁷. The first RUN gave the same numbers; the second repeats it with the five
  ClyA cases.
- `nanopnp mesh reference` into a fresh `sweeps/` folder: 6.5 s.
- This host is `linux-x86_64/AVX512_SPR`, 4 cores and 15 GB; the golden's reference environment is
  `linux-x86_64/X86_V3`, so the VER-62 and VER-80 walks skip here.

## Decided

- Item 1: the case check (`pipeline/checks.py:_check_switch_partners`) also refuses `density_continuity: true` beside
  a density model that applies no fit, as it refuses `variable_density: false` there (PHY-22). The ladder's
  `RUNG_HASHES` in `tests/tier1/test_model_interface.py` are re-recorded: the provenance's switches gained
  `density_continuity`, each new digest equal to the old with that key removed.
- Item 3: example 02 is measured in `test_term_effects.py` beside the five cases, since the guard walk is held in the
  reference environment alone. The guard walk's test was taken out of item 3's commit because
  `test_number_stability_file.py::test_ver62_every_golden_walk_is_asserted_by_exactly_one_test` fails on a walk
  with no pin: item 7 adds it with its pin. It is `test_ver80_the_density_continuity_holds_its_numbers`, the
  pattern of `test_ver80_a_flow_without_inertia_holds_its_numbers` with `{**SINGLE_RUNG,
  "physics.density_continuity": True}`, `_check_model(result, {"density_continuity": True}, "none")`, an assertion
  that `physics.density_continuity` is among the manifest's deviations, and walk `guard-density-continuity`;
  `DEFAULT` gains `"density_continuity": False` after `inertia`.
- The RUN uses `-n 2`, not the plan's `-n 5`: one factorisation at the reference mesh is 6.2 GB (§6.6).

## Open

None.

## Next

Read `<git dir>/wp7.09-am2.log`: one `AM2 <case> <quantity>: off …, on …, relative change …` line per quantity,
`MOVES` marking a change of 10⁻³ or more; the JSON tables are under `<git dir>/wp7.09-am2/popen-gw*/`. Write the table
into item 3's Outcome in `docs/plans/phase-7/wp7.09-the-models-open-terms.md` (each quantity VAL-16 and VAL-17
compare, its largest change and the case), tick item 3, then item 4, the checkpoint (`finish.md`), then item 5.
