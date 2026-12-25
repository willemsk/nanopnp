# The independent check of the paper at `f2479324`: the Summary, Spike 4 and Appendices A, B.4, C, D and E

**Status:** the report of a checker (Opus 5.6 at high effort), 25 December 2026, as it was handed
back, with its lines rewrapped. Line numbers are those of `paper/report.md` at `f2479324` on
`claude/report-paper`. [check.md](../check.md) says what the parent session took from it. Planning
only, not normative requirements.

**Result.** I found 8 errors and 6 clarity points. No table value is wrong, except the 0.097
recomputation in Appendix B.4 (finding 8). All eleven open decisions are present, under the same
numbers, and can be decided from the text. The quoted verdicts and rulings in Appendix A match their
records.

`s4/` means
`/home/user/nanopnp/docs/plans/sessions/future-directions/spikes/spike-4-md-calibration/`.

## Errors, most serious first

**1. Line 1844, error (contradicts the registered rule and the chapter's own Discussion).**
- Now: "One failure makes a model "not calibrated"."
- Wrong: by `s4/brief.md` (*The calibration*) and `scripts/analyse.py` (`calibration`), only the
  density or a transport property can do this. The permittivity at 0.1 mol/kg only separates
  *calibrated* from *calibrated for transport*.
- As written, the scaled model's failed permittivity (−25%, Table 4.2) would settle its verdict.
  Lines 1989–2000 say, correctly, that the verdict could become "undecided".
- Replace with: "One failure in the density or a transport property makes a model "not calibrated".
  The permittivity only decides whether a model that passes all of these is calibrated in full or
  for transport alone."

**2. Lines 62–64, error (overclaims).**
- Now: "All properties of a salt solution at one concentration can be simulated in 10 to 72 hours of
  an inexpensive rented GPU"
- Wrong: 10 to 72 T4-hours is the state point only (both diffusivities, conductivity, transport
  number, permittivity). The friction share needs 25 to 192 hours (`results/analysis/cost-*.json`),
  and the viscosity has no class because its set-up mark failed.
- Replace with: "The diffusivities, the conductivity, the transport number and the permittivity of a
  salt solution at one concentration can be simulated in 10 to 72 hours of an inexpensive rented
  GPU, without anyone at the screen (Spike 4). The friction between its ions needs 25 to 192 hours,
  and the cost of a viscosity is not known."

**3. Lines 1712–1713, error (same cause as 2).**
- Now: "We call the simulation of all bulk properties at one composition a *state point*."
- Wrong: Table 4.1 lists the friction share separately, and the brief's definition excludes the
  friction share and the viscosity.
- Replace with: "We call the simulation of both diffusivities, the conductivity, the transport
  number and the permittivity at one composition a *state point*. The friction share and the
  viscosity are counted separately."

**4. Lines 1856 and 1958–1959, error.**
- Now: "In production none was lost in 50.6 hours" and "on 50.6 hours of production without a loss".
- Wrong: production ran 22.358 + 19.618 + 6.462 = 48.44 h (`results/gpu-hours.csv`; Table E.2 gives
  the same). The 50.55 h includes the third test run, `surv3`, 2.115 h. The spike's report says
  "With one [a call], none was lost in 50.6 hours", not "in production".
- Replace line 1856 with: "With this call none was lost in 50.6 hours, 48.4 of them in production,
  and one runtime lived for 22.4 hours."
- Replace lines 1958–1959 with: "and on 48.4 hours of production without a loss."

**5. Lines 1783–1785, error (physically false).**
- Now: "A Langevin thermostat … damps each particle and would falsify every property that we wanted
  to measure."
- Wrong: it falsifies the transport properties only. The brief says "every transport property".
  Equilibrium averages such as the permittivity and the density are unaffected, and the spike took
  its densities from the Langevin equilibration itself (`analyse.py`, `density`; Table C.4c).
- Replace the ending with: "damps each particle and would falsify every transport property."

**6. Lines 1743–1745, error.**
- Now: "Madrid-2019, whose published diffusivities and viscosity already miss our tolerances
  (Appendix D)."
- Wrong: only Cl⁻ misses (1.45 against 1.774, −18%). Na⁺ is 1.11 against 1.231, −9.8%, inside the
  10%. No tolerance was set for a salt solution's viscosity.
- Replace with: "Madrid-2019, whose published diffusivity of Cl⁻, 18% too low, already misses our
  tolerance, and whose solution is 7% too viscous (Appendix D)."

**7. Lines 4769–4770, error.**
- Now: "under the direction of the author, who approved each brief and took the decisions quoted in
  Appendix A."
- Wrong: Spike 1's brief was approved by the parent session ("The author has not read these marks",
  `spike-1-adjoint/brief.md`). Rulings 1 to 3 of Spike 4 were also taken by that session. Appendix A
  itself says both (lines 3417–3418 and in the Spike 4 rulings).
- Replace with: "under the direction of the author, who approved every brief but that of Spike 1 and
  took most of the decisions quoted in Appendix A. The others were taken by the session that led the
  spikes, under the author's delegation, and the author confirmed them afterwards."

**8. Line 3780, error (minor).**
- Now: "the coefficients of Table C.4e give 0.097".
- Wrong: the printed values 40.4, 52.4 and 2.3 give 2.3 × 88.2 / 2111.7 = 0.096. Only the stored
  values (403.51, 524.14, 23.17 × 10⁻¹²) give 0.0968.
- Replace with: "the coefficients of Table C.4e, before rounding, give 0.097".

## Clarity

**9. Line 83 (Table S.1), a lost qualification.**
- Now: "Two corrected ones pass with the nominal errors, one of them not for radii of 1 nm and
  above".
- Wrong: the reader cannot tell that this is the version the author chose. W2 is the one with "fail"
  on radii of 1 nm and above.
- Replace with: "Two corrected ones pass with the nominal errors, but the chosen one fails for radii
  of 1 nm and above".

**10. Lines 1985–1987, an explanation that covers only part of the gap.**
- The dipole moments are right: I get 2.305 and 2.480 D.
- Their squares differ by a factor of 1.15, while ε − 1 for pure water differs by 1.29 in our runs
  (59.4 against 76.4) and by 1.38 in the published values. The dipole therefore explains only about
  half.
- After "as a square." add: "This accounts for about half of the difference. The rest must come from
  how strongly neighbouring molecules align, which we did not examine."

**11. Line 1927, heading stronger than the finding.**
- Now: "**The friction share is found with the right sign and an uncertain size**".
- Wrong: the check says the sign is supported by model O alone, at 1 mol/kg. Lines 2016–2018 say the
  same.
- Replace with: "**The friction share comes out positive, clearly so in one case only, and its size
  is uncertain**".

**12. Line 16.**
- Now: "Each had a single question, and its criteria were fixed before the runs."
- Wrong: Spike 4 had four questions (its brief, and lines 1612–1622), and Spike 5c had three parts.
- Replace with: "The questions and the criteria of each were fixed before its runs."

**13. Line 4252 (Table C.4c).**
- Now: "2 ns with a Langevin thermostat (1 ps⁻¹) and a Monte Carlo barostat (1 bar)".
- Wrong: the slit had no barostat (`brief.md`, *The wall*; `runtime/md.py`, `wall_equilibrate`).
- Append: "; no barostat in the slit".

**14. Lines 3386–3387.**
- Now: "a concentration of 2 mol/kg".
- Wrong: the overview and the old report say 2 M.
- Replace with: "a concentration of 2 M".

## What I recomputed
- **The analysis.** I ran `analyse.py all` in a scratch copy, since deleted. It reproduced every
  committed file of `results/analysis/`.
- **Spike 4's numbers.** From those files and the series I checked Tables 4.1 to 4.3, C.4d to C.4j
  and E.2. That includes both error estimates, all *t\**, hours and compute units, both lag windows,
  the dilute-box test and the wall at every counting distance.
- **Other Spike 4 checks.** I also checked the block lengths of 4 to 40 ns, the bound Na⁺ counts,
  the first-shell waters (4.4 and 5.3) and the force-field table.

## What I rederived
- **Equations.** Eqs. (4.1) to (4.7) and all of Appendix B.4, including the right-hand side of Eq.
  (4.4), its link to Eq. (5b.4), and the frame change (0.256 becomes 0.152 to 0.153).
- **Derived numbers.** The χ² range (73.36 and 128.42, so 0.77 and 1.35) and 1/√1.78 = 0.75 are
  right.
- **Untested explanations.** The slow unscaled ions and the smaller friction of the scaled ones are
  physically sensible and marked as untested. The report gives no reason why protein force fields
  use whole charges. It only states that they do, which is correct.

## Other comparisons
- **Appendix A.** I compared the quotations with the briefs, reports, checks and rulings.
- **Summary.** I compared it with the chapters and with the old front table, rulings and decisions.
- **References.** All 27 DOIs resolve, with matching authors, title, volume, pages and year. The MIT
  page for Haberman and Sayre exists. Landau and Newman match `bibliography/references.yaml`, whose
  own note says Newman was never opened.
- **Appendix E.** The commits and files it names exist.

## Not checked
- The simulations themselves, since no trajectory was kept.
- Force-field and literature values against the papers.
- The second session's polling log and the account balance.
- The drawn figures.
- The other chapters, beyond what the Summary takes from them.
