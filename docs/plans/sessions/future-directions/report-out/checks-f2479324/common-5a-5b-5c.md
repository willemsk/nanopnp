# The independent check of the paper at `f2479324`: Common ground and Spikes 5a, 5b and 5c

**Status:** the report of a checker (Opus 5.6 at high effort), 25 December 2026, as it was handed
back, with its lines rewrapped. Line numbers are those of `paper/report.md` at `f2479324` on
`claude/report-paper`. [check.md](../check.md) says what the parent session took from it. Planning
only, not normative requirements.

**Result of the check: Common ground, Spikes 5a, 5b and 5c, and their Appendices B, C and D**

The part is sound. No verdict is stated stronger or weaker than registered, and every table I
compared agrees with its result file. All derivations lead to their last lines. Ten findings need a
change, most serious first.

**1. Line 3186, *error***
- Now: "falls from 19% to $3\times10^{-5}$, nearly in proportion to $1/s$."
- Evidence: `results/buffer/limit-acetate-like-*.json` gives the largest flux difference at +100 mV
  as follows.

| $s$ | 1 | 10 | 10² | 10³ | 10⁴ | 10⁵ | 10⁶ |
|---|---|---|---|---|---|---|---|
| Difference | 0.190 | 0.155 | 0.064 | 0.012 | 1.5 × 10⁻³ | 1.6 × 10⁻⁴ | 2.3 × 10⁻⁵ |

- At −100 mV the last value is 3.3 × 10⁻⁵. The total fall is about 6,000-fold over a factor of 10⁶,
  so it is not proportional to $1/s$. The spike claims this only "above $s$ = 10³".
- Replace with: "falls from 19% to $3\times10^{-5}$. It hardly changes at first, and between
  $s=10^3$ and $10^5$ it falls eight- to tenfold with each tenfold increase of $s$."

**2. Lines 3023–3035 and 3905–3906, the reaction length, *error* in the record and *clarity***

9.2 nm is right for Eq. (5c.7) with the reservoir's concentrations. I rederived the formula and get
9.17 nm. The three numbers are compatible:
- **Check, 7 to 9 nm:** 9.2 nm is the reservoir's value. With the lumen's concentrations (pH 3.35,
  so $c_\mathrm H$ is 4.5 times higher and $c_\mathrm B$ 4.5 times lower) the formula gives 7.0 nm.
  That this is how the checker got the range is my inference.
- **Brief, near 14 nm:** Eq. (5c.7) without its proton term $k_\mathrm ac_\mathrm B/D_\mathrm H$
  gives 14.5 nm. The brief does not show its arithmetic, so this is also an inference.

The text does not tell the reader enough, in three ways:
- **(a)** "We therefore expected … and said so before the runs" rests the forecast on 9 nm and the
  four times. The brief registered it on "near 14 nm". The times (1, 8, 15 and 1,280 ns) come from
  the later `check.md`, caveat 2.
- **(b)** The main text does not say that the field and the flow are left out. Only Appendix B.5c
  does. At 100 mV over 6 nm the drift dominates diffusion over one reaction length ($FE\ell_\mathrm
  r/RT\approx6$).
- **(c)** Without that caveat, "much longer than this … is in equilibrium" sits badly with Table
  5c.6. At 30 nm the reactions close only 0.014 of a gap of 0.099.

Replacements:
- Line 3023: "Linearising Eqs. (5c.3) and (5c.4), and leaving out the field and the flow, shows that
  it decays over the distance (Appendix B.5c)"
- Lines 3030–3031: "For 10 mM of an acetate buffer at pH 4 the reaction length is 9 nm with the
  concentrations of the reservoir and about 7 nm with those in the lumen, in both cases longer than
  our membrane of 6 nm. A strong field carries the ions further before they react, so that the
  formula is only a first estimate."
- Lines 3034–3035: "Before the runs we had expected that the reduction would not hold in the base
  pore, from a rougher estimate of 14 nm. The numbers given here were worked out afterwards and
  point the same way."
- Lines 3905–3906: "The independent check found 7 to 9 nm by an estimate of its own. With the
  concentrations in the lumen, where the pH is 0.65 lower, Eq. (5c.7) gives 7.0 nm. The brief had
  estimated 14 nm. Equation (5c.7) without its proton term gives 14.5 nm."

**3. Lines 2437–2438, *error***
- Now: "Ours matches the first two, and the third comes out too low."
- Evidence: "too low" claims a comparison with the truth. The chapter denies this at 2512–2514, and
  Spike 5b contradicts it at 2641–2645. There the consistent model gives 1.8 × 10⁻⁹ m²/s at 1 M (I
  recompute 1.84), above the handbook's 1.5.
- Replace with: "Ours matches the first two, and the third comes out lower than in ePNP-NS."

**4. Lines 79 and 3319–3320, with 37–38 and 3157–3158, *error***
- Now: "half a step for each further ion".
- Evidence: `results/species-times-*.csv` gives 1.51 and 1.55 for one ion, and 2.33 and 2.24 for
  two. Two ions therefore add 1.24 to 1.33 steps, not 1.0, and the second alone adds 0.69 to 0.82. A
  salt brings two ions, so a plan would count too little. The spike says "one further ion … half a
  step".
- Line 79: "A quarter of a step for each dilute species, half a step for one further ion and 1.2 to
  1.3 steps for two"
- Lines 3319–3320: "A plan can count a quarter of a step for each dilute species, half a step for
  one further ion and 1.2 to 1.3 steps for two."
- Lines 37–38: "… a quarter of a Newton step, one further ion of a salt about half a step and two
  about 1.3 steps (Spike 5c)."
- Lines 3157–3158: "Tracers add about a quarter of a step each, one further ion about half and two
  about 1.3."

**5. Lines 3273–3274, *clarity*: an untested explanation not marked as such**
- Now: "The profiles probably come closer in a longer pore because the field in it is weaker, and
  not because the reactions have more time."
- Evidence: `sources.md` calls this an interpretation, but the text has only "probably". It is
  physically sensible, because a weaker field disturbs the concentrations at the mouths less.
- The spike's scan at the published rate (`results/buffer/length-*.csv`) is consistent with it. At a
  similar mean field the gap grows with length: 0.031 at 6 nm and 25 mV, 0.062 at 13 nm and 50 mV,
  0.085 at 30 nm and 100 mV. So the fall at fixed bias can come from the weaker field, but not from
  the length.
- Append: "We did not test this explanation."

**6. Lines 206–207, *error*, small**
- Now: "returns to within 1% of it at 1.45 nm".
- Evidence: Table C.G1 and its coefficients give $1+\exp[-3.36(1.45-0.147)]$ = 1.0125. One per cent
  is reached at 1.52 nm. The 0.99 in `PHY-12` is $\eta^0/\eta^w$ = 0.988, rounded.
- Replace with: "returns to within 1% of it at 1.5 nm". The matching row in `sources.md` needs the
  same change.

**7. Lines 2376–2378, *clarity***
- Now: "the ratio between the two rises from 1.24 on the coarsest mesh to 1.79 on level 4."
- Evidence: this holds at 0.1 M only. At 1 M the ratios are 1.26, 1.21, 1.37 and 1.55
  (`results/marks.csv`).
- Replace with: "so that at 0.1 M the ratio between the two rises from 1.24 on the coarsest mesh to
  1.79 on level 4, and at 1 M from 1.26 to 1.55."

**8. Line 350, *clarity***
- Now: "which is 0.96 nm at 0.1 M and 0.30 nm at 1 M."
- Evidence: this uses $\varepsilon_r$ = 78.15. Line 204 has just given 67.0 at 1 M, with which a
  reader gets 0.28 nm.
- Replace with: "which is 0.96 nm at 0.1 M and 0.30 nm at 1 M with the permittivity at infinite
  dilution."

**9. Line 2226, and the same words at 2465, *clarity***
- Now: "the field varies without limit as the distance to the edge goes to zero, and the dielectric
  cost … varies faster still".
- Evidence: the field itself diverges there, roughly as $r^{-1/3}$ for this corner and permittivity
  contrast. "Varies" does not say so.
- Replace with "the field grows without limit … grows faster still", and at 2465 "where the field
  grows without limit".

**10. Line 3137, heading, *clarity***
- Now: "A further species costs a quarter or a half of a Newton step."
- This follows finding 4. Replace with: "A dilute species costs a quarter of a Newton step and a
  further ion at least half."

**The points you asked about**
- **Steric free energy, $\Pi$ and the dissipation identity (5a):** all correct in signs, factors and
  dimensions. $f_\mathrm{st}$ returns exactly $\boldsymbol\beta_i$, and Eq. (5a.5) follows. Eq.
  (5a.6) holds with inertia neglected, as the text says.
- **Dissipation of the coupled law and Appendix B.5b:** correct. With $\xi=0$ it reduces to the
  first term of Eq. (5a.6). The inverse, both determinants and Eq. (5b.4) are right.
- **Weaker flow (5a):** sensible and correctly marked as untested. I solved an infinite charged
  cylinder with the report's fits, with and without the Einstein relation restored. The excess
  charge is unchanged, and it sits closer to the wall.

| Salt | Mean distance of the excess charge from the wall | Na⁺ at the wall | Flow | Flow in the spike (E) |
|---|---|---|---|---|
| 0.1 M | 0.49 → 0.46 nm | +14% | −7% | −4.7% |
| 1 M | 0.30 → 0.26 nm | +13% | −14% | −13.0% |

- **Cl⁻ under stabilisation at zero bias:** confirmed in `results/rest-modes.csv` at 0.1 M. The text
  and Appendix D state it correctly.

| Mesh, 0.1 M | Coupled model | Consistent model |
|---|---|---|
| Working | 0.00144 → 0.0206 | 0.00186 → 0.0198 |
| Finest | 0.00124 → 0.0139 | 0.00155 → 0.0133 |

  The streamline term alone and both terms together give identical values. At 1 M the values stay
  below 0.004.

**Recomputed from the result files or the fits**
- **Common ground:** the fits' values, Table G.2, Debye lengths and wall factors.
- **5a:** Tables 5a.3 and 5a.4, the residual-flow ratios, the rim shares and the reduced-pressure
  estimate.
- **5b:** $D_s$, the friction shares, the thermodynamic factors, Table 5b.1, the stabilisation
  errors, the rescue counts and the salt fluxes.
- **5c:** Tables 5c.2 to 5c.4 and 5c.6, and the times in B.5c.

**Compared with the spikes' reports and checks only**
- Tables 5b.2 and 5c.5, the bootstrap range, the verdicts, and Appendix D.
- Eqs. (5b.5) to (5b.7) were compared with `physics/stabilisation.py`, and Newton's settings with
  `NUM-16` and `NUM-17`.

**Rederived:** Eqs. (G.8), (G.9), (5a.2) to (5a.6), (5b.2) to (5b.4), (5c.5), (5c.7) and (5c.8).

**Not checked**
- No nanopnp solve was repeated.
- The numbers behind the report's own illustrations, except those traceable to stored results.
- The literature citations and the buffer constants' primary sources.
- Statements about Spikes 1 and 4 inside these chapters.
- The quadrature orders in Appendix C, beyond the 4 and 6 in the code.
