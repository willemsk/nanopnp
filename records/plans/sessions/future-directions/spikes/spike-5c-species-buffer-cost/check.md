# Spike 5c — the independent check of the result

**Status:** record of the parent session, 23 December 2026. The spike's report, scripts and results
are on the branch `claude/spike-5c-species-buffer-cost`, in this folder, at `d5a368e` as checked and
at `faf7ccc` with the section its report gained afterwards; this file records the check that the
[brief](brief.md) asks for before `00-overview.md` links the outcome. Planning only, not normative
requirements: `SPECIFICATION.md` always governs.

**The check's verdict.** Part I's *scales* stands. Part III's *bounded* stands, with a thin margin
on Y2. Part II's *not sound, by the brief's rule* stands as the outcome of the registered rule, and
the evidence puts the failure in where the brief's gate sits and in the path to a total of exactly
zero, not in the two equations. The checker was a fresh agent on Opus 5.6 at high effort, in its
own worktree, told to try to break the result. Its solves took under two core-hours, and no tracked
file changed.

## Q3, the mark that fails

**The abort and the diagnosis reproduce.** Totals of 10, 1 and 0.1 mM take 6 iterations each. The
step to zero aborts with the total buffer `T` at −2.498 × 10⁻⁹ of the salt, at r = 2 nm and
z = −2.33 nm. Without the gate the step converges in 5 iterations, and the current, the transport
number and the flow lie within 4 × 10⁻¹⁶ of a cold start's. A step from 10 mM straight to zero
dips to −3.3 × 10⁻⁵ and still converges, in 7.

**How the gate reads.** The brief gates `T` "at −10⁻¹² of the salt's concentration or above", and
does not say whether the gate reads each iterate or the converged state. The session put it among
the state gates (`extension/nanopnp_spike5c.py:334` and `:729-732`), which production checks on
the state handed in and on every accepted damped step (`numerics/newton.py:209` and `:300`), as
`NUM-17` requires "at every Newton step". The session's reading is therefore the repository's.
Production's own gate is strict (`numerics/gates.py:229`), so v1 cannot state a concentration of
zero at all.

**A negative `T` is harmless to the equations.** `T` enters Bf linearly: no logarithm, root or
division reads it, and the exponentials read the pH alone. With the reservoir's total itself set
to −1.5 × 10⁻¹⁰, −10⁻⁴ and −10⁻³ M, Bf converges in 4 to 6 iterations and varies smoothly through
zero. The Jacobian is not degenerate there: its equilibrated condition number is 3.2 × 10⁴ at
10 mM and 3.8 × 10⁴ at 0.1 mM and at zero, and the smallest singular value of `T`'s block is
1.27 × 10⁻³ at all three.

**The state at zero is the state without buffer.** At pH 4, against v1's rows with H⁺ as an
ordinary tracer, Na⁺ agrees to 5 × 10⁻⁸, Cl⁻ to 10⁻⁷, the H⁺ flux to 1.7 × 10⁻⁵ and the flow to
2 × 10⁻⁸. At pH 7 it agrees with A₂ to 2.5 × 10⁻⁷.

**The overshoot is not the reduction's.** An ordinary acetate tracer in v1's rows, with no pH
field, overshoots the same way on the step from 0.1 mM to zero, to −1.58 × 10⁻⁹, and from 0.01 mM
to −1.58 × 10⁻¹¹. A cation gives −5.0 × 10⁻¹⁰ and −5.0 × 10⁻¹². A neutral species stays within
rounding. Every charged case would trip a floor of −10⁻¹². A charged species stepped to zero
therefore overshoots under Newton whatever the model, and the report's explanation, that Newton
linearises the product of the total and the pH, is incomplete. The checker tested K1 at +50 mV
alone.

### The parent session's reading

The verdict of Part II stays ***not sound*, as registered, on Q3 alone**: the brief's rule is
plain, and a mark is not moved after it is read. The floor of −10⁻¹² was the brief's, written by
the parent session to let a reservoir hold no buffer; it did not foresee that Newton's iterates
pass through small negative totals on the way there. What the evidence supports for planning is
narrower than the verdict's name: the two equations have a well-conditioned solution at zero
total, it is the right one, and they are linear in `T`. What fails is a continuation step to
exactly zero under a gate on iterates. A plan that takes up the buffer needs a rule for the gate
on a trace species at or near zero (read the converged state, or allow an iterate a floor scaled
to the last total), and v1's strict gate needs the same thought for any species at zero.

Whether Part II counts as sound for the planning of Wave 1 is the author's ruling. No further run
is needed for it: the checker's runs without the gate already are the measurement a repeated Q3
would make.

### The author's ruling

Asked on 23 December 2026 how Part II should count for the planning of Wave 1, with the choices of
sound for planning, not sound, and a registered repeat of Q3, the author answered **"Sound for
planning"**. The registered verdict is unchanged and stays *not sound, as registered, on Q3
alone*. Wave 1's plan may take up the buffer's two equations, and it carries a rule for the gate
on a trace species at or near zero.

## What else was checked

- **Q1, Q2 and Q6** recompute from fresh solves. Q1: the Tris-like buffer's pH error is
  1.74 × 10⁻⁴ and its total's 0.220 %; the acetate-like buffer's are 3.0 × 10⁻⁶ and 0.020 %. Q2:
  the balances are at most 5 × 10⁻¹⁴, and a flux written by the checker from the data file agrees
  with the rows' reactions to 4 × 10⁻⁸. Q6 at −100 mV and `s` = 10⁶: fluxes within 3.3 × 10⁻⁵ and
  pH within 4.2 × 10⁻⁴; at `s` = 0 the fluxes differ by +19.7 % and −17.1 %.
- **Q6 is not circular.** F4 has four unknowns, rows of its own and finite sources, and shares
  with Bf one flux helper, which the checker's own flux tests. Its worst departure from the
  equilibrium constant falls from 0.83 at `s` = 1 to 0.006 at `s` = 10⁶.
- **The constants** are plausible and carry no unit error. Acetate's recombination rate comes to
  4.49 × 10¹⁰ per molar second, and the Tris-like buffer's 340 per second is its `K_a` times
  4 × 10¹⁰.
- **The timing marks.** Every ratio that has committed repeats recomputes exactly. The checker's own
  runs, 41 repeats on K1's working mesh, alone on the machine, give A₄ᵐ over A₂ 2.36 (bound 2.6), C⁺
  over A 2.83 (bound 3) and C⁺ over B 1.015 (bound 1.25), with null ratios of 1.020, 0.984 and
  0.963.
- **The order of work.** The extension has one commit, `383891e`, whose hash matches the records
  sampled, and each part's marks follow its checks. After Q3 the script gained the abort's record
  and the diagnosis, and nothing else.
- **The two side findings** hold. A case with K⁺ added passes the schema and `nanopnp run` exits
  with "The error KeyError is unexpected". `coupled_model.py:382` never compiles the cell Péclet
  expression: evaluating it takes 10.65 s against 0.14 s compiled for B, with identical values.

## Caveats

1. **Y2's margin is thin.** The brief scores medians, and the checker's median is 2.83 against 3.
   Its ratio of minima is 3.04, and a bootstrap on the session's finest set spans 2.29 to 2.98.
   *Bounded* stands, and a plan should count assembly of the consistent model at about three
   times A's.
2. **"Equilibrium is not reached in a pore of this length" holds for the case run**, 10 mM of
   acetate at pH 4 and ±100 mV, and not in general. An independent estimate agrees there: transit
   takes about 1 ns for H⁺ and 8 ns for the buffer's species, the reactions take 15 to 1,280 ns,
   and the reaction length is 7 to 9 nm.
3. **The scan over membrane thickness does not show equilibrium being approached.** The session
   ran no case without reaction at 13 or 30 nm. The checker did, at +100 mV: at 30 nm the pH
   differs from Bf's by 0.099 with no reaction and by 0.085 at the published rate, and at 13 nm
   by 0.145 and 0.131. Most of the gain with length comes without any reaction. The report's
   "a longer membrane helps slowly" over-reads the scan.
4. **Some timing sets are kept as summaries alone**: X1 and Part III on the working mesh, with
   A₄ᵐ's 2.33 and one of Y2's 2.70s among them, the finest `SplitGmres` set and the void sets on
   K1's finest mesh. Those ratios cannot be recomputed from repeats.
5. **The repeat counts rose more than once**, not once as the report says: on K1's finest mesh
   from 13 to 25 to 61, and on ClyA from 11 to 25 to 35. Retaking a void set is what the brief
   orders, every mark of the void sets also passed, and no retake turned a verdict.
6. **Two things the report does not list as departures.** `core-hours.csv` shows a development
   run of 136 s on Part II before that part's checks, and the checker cannot tell what was seen.
   The session's own fourth check of Part II ran at altered constants and at `s` = 0, so F4's
   sources had no check before the marks; the checker has since checked them against its own
   integral, to 3 × 10⁻⁶.
7. **Q1's pH plateau does not fall on the finer mesh** (4.27 × 10⁻⁴ on the third level), so its
   cause is open, and "falls on the finer mesh" for Q1's error means by 4 %.

**Not checked:** Q4, the solver part of Q5, X2, X3, ClyA, the sources in the literature, and Q2's
acetate points at positive bias.

## The spike's own answer

The spike's session appended a dated section to its report, at `faf7ccc`, changing no mark,
verdict or result file and solving nothing for it. It accepts the check's findings and disagrees
with one reading.

- **Q3.** Its explanation was incomplete. Newton linearises a concentration times every field
  that the concentration itself moves: the potential for any charged species, and in Bf the pH as
  well. No run separates the two shares. It agrees that no further run is needed.
- **Y2.** Its own bootstrap on K1's finest mesh spans 2.27 to 2.99, with 2 % of draws above 3. It
  withdraws the bound of three times v1 that it had suggested for Rung 5.
- **The thickness scan.** It withdraws "a longer membrane helps slowly" as a statement about the
  reaction: from 6 to 30 nm the pH gap falls by 0.067 at the published rate and by 0.066 with no
  reaction. "Equilibrium is not reached" is limited to the case run.
- **The record.** The repeats were raised three times, each after a void set had been read. The
  development run of 136 s used 30 mM of the Tris-like buffer at pH 7.8 and +25 mV, and the
  extension's hash is the same before and after it. F4's sources had no check before the marks,
  and Q6 could not have caught a wrong constant factor in them. The session also found, unasked,
  that the ladder of `s` was written about four minutes after that run had reached `s` = 10⁴, not
  "before any solve"; that a 22 s development run of Part I solved half of Part II's second
  check; and that a short probe is missing from `core-hours.csv`.
- **Where it disagrees: caveat 7.** The plateau is Q6's pH gap and not Q1's error. K1's third
  level could not have shown it falling, because inside the membrane it keeps the working mesh's
  nodes on the axis, 0.52 to 0.66 nm apart. The largest gap stays at z = +2.47 nm at `s` = 10⁵
  and 10⁶ for both signs of bias, which points to the mesh without proving it. The parent session
  takes the point: the cause stays open, and a later brief that wants a refinement test should
  not use K1's third level for it. Q1's error does fall by little there, 4 % in pH and 10 % in the
  total, for the same reason.
