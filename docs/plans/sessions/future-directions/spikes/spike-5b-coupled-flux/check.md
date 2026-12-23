# Spike 5b — the independent check of the result

**Status:** record of the parent session, 22 December 2026. The spike's report, scripts and results
are on the branch `claude/spike-5b-coupled-flux`, in this folder, at `10ef2f4` as checked and at
`08427d0` with the section its report gained afterwards; this file records the check that the
[brief](brief.md) asks for before `00-overview.md` links the outcome.
Planning only, not normative requirements: `SPECIFICATION.md` always governs.

**The check's verdict: *stabilised per species* stands, with caveats.** The coupled law is the
brief's, candidate P is fed the model's own diffusivity and wind, and every mark recomputes to the
same outcome. The caveats concern how far the rescue of T2 generalises, how precise the cost ratios
are, and what a manifest of case P records. The checker was a fresh agent on Opus 5.6 at high
effort, in its own worktree, told to try to break the result. Its solves took about one core-hour,
and no tracked file changed.

## What was checked, and how

- **The law.** At 200 random states, with the two concentrations unequal by up to three decades
  and the wall distance from 0 to 3 nm, the extension's coefficients satisfy the two friction
  equations to 8 × 10⁻¹⁵. A weak form of the checker's own, built from the corrections file and
  importing no `nanopnp` module, leaves a flux residual of 9 × 10⁻¹² and 2 × 10⁻¹¹ of the migration
  on S's converged state of K1 at 0.1 M and +50 mV. With the two concentrations swapped in `L` it
  leaves 1.6 × 10⁻² and 0.43, with the diagonal law 9 × 10⁻⁴ and 7 × 10⁻³, and with v1's law 0.30
  and 0.35. C⁺ returns Spike 5a's stored C to all six digits at both concentrations, and S differs
  from C⁺ in the flux terms alone.
- **The stabilisation.** The checker's own `τ`, crosswind viscosity, projection and approximate
  residual, with `𝔻_ii = L_ii/c̃_i` and the rest of the row as the wind, reproduce S's `sl` and
  `slcw` states to 10⁻⁸, and to 10⁻⁷ at the pinned configuration. Fed v1's `D_i` instead they are
  3 to 5 × 10⁻² off at a wall size of 0.8 nm. No sample has a crosswind viscosity above zero at a
  cell Péclet number of at most 1, and 924 of 30,104 samples are active at 0.8 nm.
- **The marks.** R1, R2, R3, N1, T1, T2 and the containment recompute from `runs.csv` without the
  spike's scorer and agree with `marks.csv` within rounding. Rest on K1, the +50 mV states, R2, R3,
  the reversal biases, T1 at 0.8 and 0.4 nm and the pinned configuration were solved again and
  match the stored values to the digits given. T1's ratio of 1.355 ± 0.091 is computed as the brief
  defines it, and its worst corner is 1.449, below 1.5; with the checker's own indicator route for
  every current it is 1.350. The two electrodes' reaction fluxes agree to 10⁻¹⁴, so the route the
  session took on case P is sound. The 0.85 % disagreement under `NUM-26` is at the pinned
  configuration, where no mark reads a current.
- **The ruling.** On every setup of case P, and on nothing else, the distance is the analytic one
  to the lumen's wall, capped at 3 nm. All 265 converged points of P pass `NUM-34`.
- **The process.** The brief is byte-identical to its approved commit `b86d2f5`. Nothing under
  `src/`, `tests/`, `data/`, `specification/` or `knowledge/` changed. The extension is unchanged
  since `a962b90`, and the checks and the pilot were committed before the marks.

## The caveats

1. **The rescue of T2 is one configuration, and `slcw` is erratic near its limit.**
   - At the pinned `(1.0 nm, −0.12 C/m²)` the ratio of 1.41 to v1 counts the easy early steps of
     the charge. On the last three solves, at the full charge, S takes 67 iterations against v1's
     41, a ratio of 1.63. C⁺ takes 67 too, so the excess is the diagonal law's.
   - At `(1.0, −0.16)` under `slcw` all three converge: 152, 182 and 180 iterations.
   - At `(1.2, −0.12)` under `slcw`, S stalls at −0.10 C/m², v1 stalls at −0.12, and C⁺ converges
     throughout. Under `sl` all three converge there.
   - The streamline term alone is therefore the more robust rescue, for v1 as for S. Step 3 can
     plan on `NUM-14`'s operators with that qualification.
2. **The cost ratios are noisier than the report's two digits, and T4 still holds.** On the
   checker's repeats with no other solve running, S over C⁺ on K1 under `none` came out at 1.27
   and then at 1.73, from medians of 1.43 s and 1.99 s for the same run. The ratio of fastest steps
   is steadier, 1.27 to 1.33 in all four comparisons, and `profile.csv` gives 1.40 for the
   linearisation alone. About 1.3 to 1.4 is a better estimate of S over C⁺ than the report's 1.66
   and 1.92. S over v1 came out at 2.3 to 3.7 under `none` and 6.4 under `slcw`, against the
   report's 2.1 to 2.8 and 5.6 to 5.7.
3. **T4 cannot be recomputed from what is committed.** The raw step times are not stored. The
   medians of `runs.csv`'s medians give 1.37, 1.88, 1.09 and 1.21, which all pass, and the report's
   "at most 2.44 and 2.39" cannot be checked.
4. **A manifest of case P does not record the substituted wall distance.** It holds the sources,
   the cap and the measured minimum, so it reads as the program's own field. The session's script
   says so and its report does not, which matters under `FR-25`.
5. **The account of the manifest hashes is incomplete.** The class digests of C⁺ and S change
   between processes, as the report says. Every manifest hash also changes from run to run, v1's
   included, because it covers the run's wall time. No number depends on either.

## Smaller points

- **R1's open question is answered.** On a fifth level of K1, finer than the brief's, the rest
  norm of S over C⁺ is 1.27 at 1 M, against 1.25 at the fourth, and 1.04 at 0.1 M, and S's norm
  still falls. The ratio levels off below the mark's 1.5.
- **The analytic distance is exact in the lumen alone.** Interpolated at order 2 it is up to
  0.06 nm off within 1 nm of the wall in the reservoirs and 0.19 nm beyond. Every model shares the
  field.
- **S had already run on K1 and U when the scorer gained T1's uncertainties.** It had not run on
  P, and the edit touches T1 alone.
- **The shift.** On K1 at 0.1 M and +50 mV the current within 0.5 nm of the wall rises by 16 % and
  the rest of the lumen's stays within 0.1 %. That supports the note's surface conduction, as a
  property of the stand-in friction.

## Not checked

N1's path beyond +50 mV, K1 at 1 M away from rest, T1 at 0.2 nm and under `slcw` at 0.4 nm, and R1
at the third level were recomputed from stored records and not solved again. The momentum row was
compared by the identity of the code and by C⁺'s stored flow. The session's `checks.py` and
`profile_step.py` were read and not rerun, and the machine's load during the session's timing runs
is not recorded.

## The spike's own answer

The spike's session accepted every point and appended a dated section to its report, at `08427d0`,
changing no mark, no reported number and no existing file of results. It spent about 0.4 core-hours
confirming the check's numbers with its own.

- **The rescue.** Confirmed to the iteration. Under the streamline term alone all three models
  converge at both further configurations, and the section tells step 3 to rely on that term. Two
  nuances: v1's stall at `(1.2, −0.12)` is just short of the tolerance, at 1.3 × 10⁻⁶ against
  10⁻⁶, and S's is not, at 1.9 × 10⁻³; and the count on the last three solves is not steady either.
- **The cost.** T4 repeated alone on the machine is much steadier: S over C⁺ is 1.25 and 1.36 on
  K1 and 1.24 and 1.33 on P, so 1.2 to 1.4, and the first run's 1.66 and 1.92 did not repeat. S
  over v1, over both runs, is 2.1 to 3.7 under `none` and 5.6 to 6.4 under `slcw`. The raw step
  times of both runs are now committed.
- **Two errors the check had not listed.** The diagonal law's share of S's excess cost over v1 is
  about two thirds, 66 to 70 % in all four comparisons, and not the 39 to 88 % the report gave.
  One column of `timing.csv` counts 24 steps where the median is over 25; no mark reads it.
- **The hashes.** A manifest's hash also covers the program's version string, which moves with
  each commit.

## The author's ruling on the cost

Asked on 23 December 2026 whether the cost of the coupled flux's Newton step is acceptable (2 to 4
times v1's without stabilisation, about 6 times with the crosswind term, about two thirds of the
excess being the diagonal law's), the author answered **"Acceptable, plan a cost item"**. Wave 1
plans the coupled flux and carries a work item to cut the cost of assembly.
