# Code review wp7.10: unequal reservoirs

2026-12-04 · PR #718, head `0e9e17e` on base `18360d6` · scope: the package's diff, `git diff 18360d6...0e9e17e`
(42 files), against the plan
[`docs/plans/phase-7/wp7.10-unequal-reservoirs.md`](../plans/phase-7/wp7.10-unequal-reservoirs.md),
FR-25, FR-48, PHY-09, NUM-18, NUM-26, NUM-27, NUM-30, §5.3.1, VER-24, VER-95, RUL-7.10-1 to RUL-7.10-3 and
§8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (8 findings)
as input · status: completed.

Tests run after the fixes: `test_reversal_search`, `test_sweep_plan`, `test_qoi`, `test_qoi_stage` and
`test_mesh_sizing` in `tests/tier1`, and `test_reversal_potential` and `test_ladder` in `tests/tier2`: 139 passed.
The crossing test's new assertion fails on the reviewed head (two entries at one bias). The plan-time refusal of
finding 4 was probed outside the suite, with no test added. The commit hook ran Tier 1 at each commit. No
`gate.sh run`, `--nightly`, `--slow`, benchmark or sweep. Line numbers are from the reviewed head.

## Findings

1 to 8 are the hunt's findings, in its order; 9 to 12 are this review's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/post/qoi.py:560` | Axes 2 and 3 (NUM-27's NOTE on unequal reservoirs). With the reservoirs unequal, no operating point is equilibrium, so `extract` always calls `transport_number`, which raises at a total of exactly zero. The search ends on the zero by design: the plan measured the total at `E_rev` at 5 × 10⁻²⁶ A, round-off of ±2.4 × 10⁻¹⁰ A species currents, so an exact 0.0 is a plausible iterate. `find_zero` exits on it, and `_Currents.checked()` then fails stage 11 where the search succeeded. Confirmed | Fixed (`3842c54`). With unequal reservoirs and a total of exactly zero, `t₊` is `null`; the route check still runs. NUM-27's NOTE says so. Equal reservoirs keep the refusal at a nonzero bias. No test: `extract` needs a solved state, and the change is one condition |
| 2 | Nit | `src/nanopnp/post/export.py:537`; `post/fields.py:111` | Axis 2 (V16). Exported fields and figures take one bulk per species, cis's, so `log10(c/c_bulk)` on trans reads a 3× enrichment at 1 and 3 M. The plan's *Out of scope* defers it ("a map scaled by the bulk takes cis's: Phase 8's plots"). The `bulk_mol_m3` docstring said "the value on the Dirichlet boundaries". Confirmed | Docstring fixed (`3842c54`): cis's, and trans's only where the reservoirs are equal. The figure is left to the author: the plan defers it, but no `REV-` item records the deferral and V16's text ("the value the solve imposed on cis and trans") no longer holds. Recommendation: open `REV-7.10-1` for Phase 8's plots, to draw each reservoir against its own bulk (a trans entry scaled by `resolved.reservoir_ratio`) |
| 3 | Nit | `src/nanopnp/sweep/collect.py:138` | Axis 3 (NUM-27). A member exactly on the zero gave two `reversal` entries at its bias: once as the end of one pair and once as the start of the next. Confirmed | Fixed (`3842c54`). A pair that starts on a zero is skipped unless it is the line's first. `test_num27_a_sweeps_crossing_interpolates_a_line_exactly` now has a line with an interior exact zero; it fails on the head |
| 4 | Nit | `src/nanopnp/sweep/plan.py:747` | Axis 2 (§5.3.1's NOTE on `outputs:`: "refused rather than silently ignored where it cannot be met"). A sweep asking for `reversal_crossing` without `current` ran every member and wrote `reversal: []`, with a note per line, because no member records `current_A`. Confirmed | Fixed for the crossing (`3842c54`). `_check_lines` refuses at plan time and names `outputs`. §5.3.1's NOTE and the outputs guide say so. Probed outside the suite; no test, since it is an input refusal (N1). `rectification` has the same gap from before this package: see finding 11 |
| 5 | Nit | `src/nanopnp/post/reversal.py:117` | Axis 2 (NUM-27's NOTE). Steps capped at 25 mV and 20 solves reach about 0.4 V before the zero is bracketed. A run farther from `E_rev` fails as unconverged, naming its iterates. The refusal is the specified one, not a wrong answer, but the guide and changelog promised "three to ten further solves" with no condition. Confirmed | Fixed (`3842c54`). The outputs guide states the reach and says to start nearer. The changelog says "near it and at most 20, steps capped at 25 mV". The search is unchanged: its constants are NUM-27's |
| 6 | Nit | `src/nanopnp/mesh/sizing.py:201`; `pipeline/run.py:329` | Axis 1 (§8.4.2). Two stale docstrings. Confirmed | Fixed (`3842c54`). `resolve_wall_size` names the larger reservoir's concentration. `conductance_nS` adds unequal reservoirs to its `None` cases |
| 7 | Nit | `src/nanopnp/post/reversal.py:1`, `:37`; `solve/continuation.py:281`; `post/outputs.py:65`; `io/case.py:606` | Axis 1 (`.claude/rules/python.md`: identifiers live in test names and commit messages). Confirmed for the module docstring, the constants' comment, `electrode_potential`'s docstring and `Extraction`'s. Refuted for the schema description in `io/case.py` | Fixed (`3842c54`). The constants' comment cites `SPECIFICATION.md §6.7`, as the rule asks of a fixed number's source. The schema description is user-facing text and stays, as wp7.09's finding 7 ruled for the file's descriptions and the refusals that cite their clause. The same applies to the refusal messages in `pipeline/reservoirs.py` |
| 8 | Nit | `knowledge/02-electrokinetics-background/plancks-limit-and-the-reversal-potential.md:3` | Axis 1 (`CLAUDE.md`, *Durable learnings*: no number in a concept's title). "(WP7.10)" stood in the title and in its heading. Confirmed | Fixed (`3842c54`). Both are dropped; `sources` names the plan |
| 9 | Nit | `tests/tier1/test_reversal_search.py:62`; `tests/tier2/test_ladder.py:295` | Axis 1 (`.claude/rules/python.md`, imports at the top). Each new test imported `nanopnp` modules inside its body. Confirmed | Fixed (`3842c54`), hoisted |
| 10 | Nit | `tests/tier1/test_sweep_plan.py:366` | Axis 1 (§8.2.13 N1). `test_fr24_a_crossing_reads_lines_of_bias_beside_another_axis` ended on the refusal of a sweep with no bias line. That is a plan input check, not a numerical or physical gate. The test's grouping of lines, which a wrong crossing would follow from, is in scope. Confirmed | Fixed (`a5dd168`, `test: drop tests outside the test scope`). The refusal assertion is dropped; the rest of the test stays |
| 11 | Nit | `src/nanopnp/sweep/plan.py:737` (before this package) | Axis 2 (§5.3.1's NOTE on `outputs:`). `rectification` without `current` has finding 4's gap: every member runs, and each pair gets a note. Not this package's code. Confirmed | Left to the author. Recommendation: a chore that refuses it at plan time, as finding 4 does for the crossing, with §5.3.1's sentence on `rectification` |
| 12 | Doubt | `src/nanopnp/post/qoi.py:560` | Axis 3. Near `E_rev`, `t₊ = I₊/(I₊ + I₋)` is a ratio over a vanishing total. At the searched zero it can be of order 10¹⁵, and it is reported, as NUM-27's NOTE asks ("the transport number is reported"). It is not wrong, but it is not a selectivity, and nothing flags it | Left as specified. RUL-7.10-3 ruled that the number is reported. A reader of `transport_number` at or near `E_rev` reads a number of that size, which is the definition's |

The fix commit is `3842c54` (`fix: close the review gaps in the reversal potential, the crossing and the
records`). The drop commit is `a5dd168`. This report is its own commit.

## Checked and found true

- **The electrodes' term and its sign.** `electrode_potential` puts `bias/V_T + ln r` on trans when cis is
  grounded and `bias/V_T − ln r` on cis when trans is grounded. In both cases `φ_trans − φ_cis = V_cis-ref + V_T ln
  r`, which is PHY-09's row and NOTE. Planck's `E_j = −t V_T ln r` is positive for NaCl at `r` = 3, since Cl⁻ is
  faster. `E_rev = E_j − V_T ln r` gives −22.37 mV, as VER-95 asserts. VER-95 (c) would catch a flipped term
  under `ground: trans` by about 56 mV. A swapped reservoir moves (a) by 45 mV or more.
- **The search.** The first step goes against the current's sign. The secant is capped at 25 mV. The retained
  end is the previous iterate on a sign change, and Illinois halves its value when the bracket's other side
  repeats. The regula falsi step goes through the bracket's two points. `solve` admits exactly `max_solves`
  solves. The slope check guards against a current that falls with the bias.
- **The slope under either ground.** `_bias_solver` passes the cis-referenced bias back through
  `cis_referenced_bias`, which is its own inverse. With that conversion missing, the run under `ground: trans`
  would difference at the mirrored bias and flip the slope's sign, and VER-95 (e) would fail. Each side starts
  warm from the run's own state, as NUM-27's NOTE says.
- **The ladder (NUM-18's NOTE).** Every rung after the trans ramp carries `concentration_values` and the
  electrodes' term at `r`. So do `single_rung` (transport models alone), the top rung `restore_rung` rebuilds, and
  a warm-started member's `rungs[-1:]`. The ramp rungs hold `r^f` on both the concentration and the term. The
  tier-2 test compares the climb with a cold solve of the top rung, and requires the reservoirs to move the current
  by more than 10 %. So a dropped trans concentration cannot pass.
- **The route check's scale (NUM-26's NOTE).** It uses `max(|I|, max_i |I_i|)` for the total and for each
  species, and applies it at zero bias too. The summary names `scale_A` only where it is set, so the records of
  equal reservoirs do not move.
- **Keys and the manifest (FR-25, VER-24).** The leaf is dropped from the case artefact while it is unset, named
  in `solve_provenance` only when it is set, listed in `SWITCH_PATHS` and in `WALL_SIZE_PATHS`, and unread by
  `pb`, `pb-linear` and `poisson`. VER-71's fingerprint now reads each species' essential data.
- **The wall (NUM-30).** `auto`, the corrected ratio and the run's Debye record read the larger reservoir's
  concentration, with its permittivity.
- **The specification.** Each behaviour the diff changes is in its clause: PHY-09's NOTE, NUM-18's, NUM-26's and
  NUM-27's NOTEs, and §5.3.1's NOTEs, from the plan's commit. VER-95's NOTE gives the case path's figures. The two
  amendments in `3842c54` (finding 1's `null` and finding 4's refusal) are written into NUM-27's NOTE and §5.3.1's.
