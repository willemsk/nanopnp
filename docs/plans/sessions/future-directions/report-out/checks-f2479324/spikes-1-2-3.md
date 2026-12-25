# The independent check of the paper at `f2479324`: Spikes 1, 2, 2b and 3

**Status:** the report of a checker (Opus 5.6 at high effort), 25 December 2026, as it was handed
back, with its lines rewrapped. Line numbers are those of `paper/report.md` at `f2479324` on
`claude/report-paper`. [check.md](../check.md) says what the parent session took from it. Planning
only, not normative requirements.

**Result:** the numbers of this part hold, apart from one percentage. I found 7 errors and 7 points
of clarity. The most serious are a units error in Spike 2's equations, an untested explanation in
Spike 3 that works in the wrong direction, and a wrong statement about where the drift estimate
holds.

## Errors

**1. Lines 857 and 868, a factor of F is missing.** *Error.*
- **Now:** "The voltage $V_i=D_i/\mu_i$ would be $RT/F$", and in Eq. (2.3) "$m_i = F\int
  c_i\,\mu_i\,\mathrm dA$".
- **Wrong because:** Eq. (G.2) and Table G.3 define $\mu_i$ as the molar mobility, so $D_i/\mu_i =
  RT$, which is not a voltage. $F\int c_i\mu_i\,\mathrm dA$ then has different units from $a_i =
  F\int c_iu_1\,\mathrm dA$, to which it is added. The code (`rom.py`, `lumen`) and Spike 2b's brief
  use the mobility in m² V⁻¹ s⁻¹, which is $F\mu_i$ here.
- **Line 857:** replace `$V_i=D_i/\mu_i$` by `$V_i=D_i/(F\mu_i)$`.
- **Line 868:** replace `m_i = F\int c_i\,\mu_i\,\mathrm dA` by `m_i = F^2\int c_i\,\mu_i\,\mathrm
  dA`.

**2. Lines 1512–1520, the second reason has the wrong sign for what it should explain.** *Error, in
an untested explanation.*
- **Now:** "We see two reasons, one at each end of the range … For large spheres it fails in the
  opposite direction … There the field is no longer that of the open pore. It is squeezed into the
  gap between sphere and wall and becomes stronger, and neither calculation takes this into
  account."
- **Wrong because:** a stronger field raises the true effect of the charge, so an estimate that
  leaves it out comes out too small. That fits the second calculation (−16 and −26%). It cannot
  explain why the drift estimate is 20 to 40% too large, which is the paragraph's subject. Spike 3's
  `report.md` uses the squeezed field for the diagnostic's shortfall only.
- **Evidence:** `results/routes.csv` at the centre, ratio 0.7, −4 e, +50 mV gives −1.263 pN for the
  drift estimate and −0.608 pN for the second calculation, both with the same open-pore field. The
  explicit value from `reference.csv` is −0.836 pN. The drift estimate's excess therefore comes from
  multiplying the free mobility by the confined friction.
- **Replace from "For large spheres it fails" to the end of the paragraph with:** "For large spheres
  it fails in the opposite direction, by −16% at 0.5 and −26% at 0.7. The drift estimate is too
  large there probably because Eq. (3.2) multiplies the mobility of a sphere in open water by the
  friction inside the pore, although the walls hinder the electrophoretic motion as well. The second
  calculation avoids this and comes out too small, which fits a field that is squeezed into the gap
  between sphere and wall and becomes stronger. Neither calculation takes that into account."

**3. Lines 1586–1587, wrong range at +50 mV.** *Error.*
- **Now:** "At +25 mV the drift estimate for −4 $e$ held up to 0.7, although at 0.2 and 0.3 the
  landscape was too flat for a test, and at +50 mV up to 0.3."
- **Wrong because:** read plainly, this gives −4 e a range of 0.3 at +50 mV. With −4 e it holds at
  0.5 (0.503 against 1.00) and is undecided at 0.7 (0.978), by Table 3.1 and `marks-landscape.csv`.
  The 0.3 is for all charges at +50 mV, and −8 e sets it.
- **Replace "and at +50 mV up to 0.3." with:** "and at +50 mV up to 0.5. With −8 $e$ at +50 mV it
  held only up to 0.3."

**4. Line 471, wrong equation.** *Error.*
- **Now:** "The current of Eq. (G.9) is itself a residual".
- **Wrong because:** Eq. (G.9) is the potential of the *trans* reservoir. The current is Eq. (G.10),
  and the form differentiated is the one from the residual at the electrode (Spike 1, `brief.md`,
  *What is differentiated*, 1).
- **Replace with:** "The current, in the second of the two ways described below Eq. (G.10), is
  itself a residual".

**5. Line 4507, 11% should be 12%.** *Error.*
- **Now:** "with a median error of 11%".
- **Wrong because:** 0.112 is the median of $\ln(G/G_\mathrm{ref})$. I recomputed 0.1118, a factor
  of 1.118. Elsewhere the text converts the logarithm to a ratio (0.143 becomes 15%, 0.038 becomes
  4%), and Spike 2b's brief says "by a median of 12 %".
- **Replace with:** "with a median error of 12%". The matching row of `sources.md` (line 113) needs
  the same change.

**6. Lines 926–930, "small potentials" was lost.** *Error.*
- **Now:** "It is the result for the end of a long charged cylinder in a uniform medium, where by
  symmetry the potential at the end is half of that far inside."
- **Wrong because:** the argument superposes two half-cylinders, which holds for the linear equation
  only. Spike 2b's brief says "the *linear* result". At −0.1 C/m² the potentials are far from small.
- **Replace with:** "It is the result at small potentials for the end of a long charged cylinder in
  a uniform medium, where two half-cylinders add up to an infinite one, so that the potential at the
  end is half of that far inside."

**7. Lines 3741–3742, a factor $1/\kappa$ is misplaced.** *Error, minor.*
- **Now:** "For a small sphere the integral in Eq. (3.6) is $\int\pi a(z')^2\,\mathrm dz'/(\kappa
  A^2)=v/(\kappa A^2)$."
- **Wrong because:** the integral in Eq. (3.6) stands behind $1/\kappa_L$ and equals $v/A^2$. The
  whole $\Delta R$ equals $v/(\kappa A^2)$.
- **Replace "the integral in Eq. (3.6) is" with:** "$\Delta R$ of Eq. (3.6) is".

## Clarity

**8. Lines 1489–1492, a qualification of the old report is lost.**
- The old report (its line 698) and Spike 3's `report.md` say that the slice estimate's agreement at
  the centre is not independent evidence, because the reviewer's solves there suggested the factor
  3/2. Line 1434 gives the fact but not the consequence.
- **Add after "as one expects without the factor of 3/2.":** "The agreement of the slice estimate at
  the centre is no independent evidence, because solves at that position had suggested the factor."

**9. Line 1377.**
- **Now:** "this raises the resistance by another factor of 3/2". Read plainly, the whole resistance
  grows by 3/2.
- **Replace with:** "this makes the added resistance larger by a factor of 3/2".

**10. Lines 750–751.**
- **Now:** "On the coarse mesh the distance to the wall failed first, from 0.4 nm".
- This is true for the radius and the bump only. For the constriction the triangles failed first,
  and the distance never did (Table C.1d; Spike 1's report says "under `s1` and `s4`").
- **Replace with:** "On the coarse mesh the distance to the wall failed first for the radius and the
  bump, from 0.4 nm".

**11. Lines 957–958.**
- **Now:** "with its sign it ranks the transport number". With its sign, $\sigma/(c_0R)$ ranks it in
  reverse. `rom.py`, `indices`, uses $-\sigma/(c_0R)$.
- **Replace with:** "as $-\sigma/(c_0R)$ it ranks the transport number".

**12. Lines 1230–1232.**
- **Now:** "the original one would pass this criterion for all pores of the first study, though not
  the others". This reads as if it failed every other criterion. It fails only the one on the
  conductance (Table C.2b).
- **Replace "though not the others" with:** "though it would still fail the one on the conductance".

**13. Lines 698–699.**
- **Now:** "At 1 M the effect of the ring on the gradient along the radius is only
  $7.8\times10^{-4}$". The number is the relative error from holding the ring's density, not the
  ring's effect.
- **Replace with:** "At 1 M this mistake changes the gradient along the radius by only
  $7.8\times10^{-4}$".

**14. Line 1443.**
- **Now:** "and it is worse at 0.5 and 0.7". For the uncharged sphere the reciprocal estimate is
  better there (0.109 against 0.204 $kT$ at 0.5, 0.603 against 0.618 at 0.7).
- **Replace with:** "and with a charged sphere it is worse at 0.5 and 0.7".

## The points you named
- **Eq. (1.5) and B.1:** correct.
- **Meaning of the adjoint state:** correct.
- **Uniform electrolyte:** 1.656 and −0.656, as printed.
- **Shells and index:** $1/(2\pi R\kappa)$, Eqs. (2.7) and (2.10) and $2|\sigma|/(FR)$ are correct.
  The exceptions are findings 6 and 11.
- **B.2:** every line follows. $f$ = 0.50623 and 3.26683.
- **B.3:** the reciprocal theorem's signs and the 3/2 are correct, apart from finding 7.
- **Rims:** sensible, and marked as opinion.
- **Salt at the charged sphere:** sensible, and marked as untested. Its direction agrees with the
  data: at a ratio of 0.1 the current rises with the sphere on the *trans* side (−0.22% at −6.5 nm)
  and falls on the *cis* side (+0.20%).
- **Spike 2b's corrections:** the text has the corrected values, 45% and 24% (recomputed 45.1 and
  24.5), and 17 of 20 plus one substitute (recomputed).
- **Rulings 11 to 13:** respected. "Leads or ties" is used, and no line says that the single series
  keeps every best pore.

## What was done
- **Recomputed from result files:**
  - Spike 1's derived exponents and percentages.
  - Spike 2b's errors in value, shares too high, reservoir correction and counts of raised or
    lowered conductance.
  - The conditional objective of all three models on both ranges, at both tolerances and at both
    thresholds (1.0 and 0.8 of the median).
  - The values of Figure 2-b (0.221, 0.090, 0.219 and 0.186 nS), the factor 2.55, and the first
    study's single series.
  - The +50 mV, −4 e landscape marks of Spike 3.
- **Compared with the spikes' reports, checks and briefs:** the tables of the three chapters and
  their parts of Appendices A, C and D. The other correlations and Spike 3's other tables were
  compared with the reports only, not recomputed.
- **Rederived:** Eqs. (1.2) to (1.7), (2.1) to (2.10), (3.4) and (3.6), and B.1 to B.3. I also
  confirmed Eq. (1.5) numerically against a finite difference, to about 5 × 10⁻⁸. Eqs. (1.9), (2.6)
  to (2.9), (3.2), (3.3) and (3.6) match the code.
- **Not checked:** the drawn figures, the cited papers, any new 2D solve, and the timings.
