# Spike 2b — the independent check of the result

**Status:** record of the parent session, 23 December 2026. The spike's report, scripts and results
are on the branch `claude/spike-2b-mouth-terms`, in this folder, at `9b848b7` as checked and at
`271764f` with the section its report gained afterwards; this file
records the check that the [brief](brief.md) asks for before `00-overview.md` links the outcome.
Planning only, not normative requirements: `SPECIFICATION.md` always governs.

**The check's verdict: every class stands as registered, and all three passes rest on the brief's
nominal reference errors.** W1 passes on the whole set and on radii of 1 nm and above. W2 passes on
the whole set and fails at 1 nm and above on M4's fourth objective. V3, the control, fails on both.
The block outside is resolved, and W1 and W2 hold there. Each class is the same against the
corrected and the uncorrected reference. The brief registered Spike 2's reference errors, 1 % of
`G` and 0.005 of `t₊`, and this spike measured errors several times smaller. With the measured
errors in the same rules, W1 misses M1's floor on both ranges and W2 misses M4 on the whole set, so
nothing would pass. The report does not say this, and one of its sentences reads as the opposite.
The checker was a fresh agent on Opus 5.6 at high effort, in its own worktree, told to try to break
the result. Its solves took about 0.8 core-hours, and no tracked file changed.

## What was checked, and how

- **The marks.** The checker wrote its own scorer from the brief's text. M1 to M5, the tolerant
  objective, the coverage, every cell's span and the block's ρ, for W1, W2, V3 and the index, on
  both ranges and against both references, agree with every digit the report prints, the bootstrap
  intervals included. V0's row was not recomputed.
- **The models.** The checker's own spectral Poisson–Boltzmann solver, which shares only nanopnp's
  material functions with the session's code, returns W1, W2 and V3 on all 408 designs to 7.3 ×
  10⁻⁵ in `G`, 2.1 × 10⁻⁵ in `t₊` and 1.1 × 10⁻⁴ in `Q`. The agreement needs nanopnp's clamp on the
  local concentration, which the brief does not mention; without it `G` differs by up to 0.5 % in
  the block and by less than 0.1 % in the factorial. Running `terms.py` again returns `rom.csv`
  exactly.
- **The models' checks.** Checks 2 to 5 run again to the same output. The six files of `spike2/`
  are the blobs of `9e12d25`. M6 on the checker's machine is 0.60 ms for W1 and 0.65 ms for W2.
- **The reference.** Ten designs solved anew, nine of them from cold, return the reference's `G`
  to 5 × 10⁻¹⁵ and its `Q` to 2 × 10⁻¹⁴: two that W2 loses, a third lost above 1 nm, two in the
  unscored cells, two of the block at 20 nm and −0.15 C/m², and three at random. The correction to
  an unbounded reservoir is applied as the brief writes it, to 9 × 10⁻¹³ over all 663 rows, and the
  reservoirs and mesh sizes follow the rule. All 29 of the checker's manifests show two `interface`
  edges, and its own detector finds none of the study's 32 distinct geometries faulty.
- **The order of the work.** `brief.md` is unchanged since `d45f122`. The models, the designs,
  `spike2/` and `rom.csv` are unchanged since `add6eae`, which is 8 seconds before the first
  solve. `src`, `data` and `uv.lock` equal `a89c64a`. The reference was complete at 12:38:57 UTC
  and the scores were committed at 12:46:16 UTC.
- **`score.diff`** matches the real difference from Spike 2's scorer. Every changed line falls
  under the six changes the brief allows, a heading or a figure's label, and none alters a mark or
  a limit.
- **The report's numbers.** The core-hours (6.999), the pilot, the ladders, the errors in `G` and
  `t₊`, the 40 designs corrected by more than 1 %, "71 of 72 pores", "28, one, none" and the
  mouths' ratios at 0.02 M all match the files.

## What the check found

1. **At the measured error W1 fails M1 on both ranges.** This qualifies both of W1's passes and
   changes no registered class.
   - The rule was applied as written. A cell is unscored below five reference errors, the error
     being the nominal 1 % of the cell's median. At 0.6 M the cells at 4 and 5 nm span 4.09 and
     3.13 errors. The brief's band for a class both ways, four to six errors, holds the 4 nm cell
     alone, where W1's ρ is 0.561, so no class turns on it. The 5 nm cell lies outside the band.
   - With 0.16 % in the rule, all 24 cells are scored. W1's lowest cell is then ρ = 0.454, under
     M1's floor of 0.50. The switch comes at any error of about 0.63 % or less. Against the
     uncorrected reference that cell gives 0.479, also under the floor.
   - The low ρ is real. The checker solved the 15 designs of that cell again on a mesh 1.5 times
     finer: `G` moved by 0.004 to 0.012 %, and W1's ρ stayed at 0.4536.
   - It is systematic. On Spike 2's own designs W1 gives ρ of 0.454 and 0.111 in the cells at 1 M
     and 3.5 and 5 nm, which were unscored there too.
   - The report is open that the pass "leans on two cells being left out" and that ρ there is 0.45.
     Its sentence "At that size every class holds" is true only because its trials add an error of
     0.1 to 0.3 % to the reference while the scoring rule keeps 1 %.
2. **W2's pass on the whole set rests on the tolerance of 0.005 on `t₊`.** This qualifies W2's
   pass, and the report's wording needs correcting.
   - W2 keeps 17 of the 20 best designs, not 18. The eighteenth is a near-best design at 0.02 M,
     2.5 nm, 12 nm and −0.06 C/m², whose `t₊` of 0.98544 lies 0.0031 below the last of the best.
     The brief's definition allows it, so the pass stands.
   - With a tolerance on `t₊` below 0.0031 the mean recall is 0.85 and W2 fails. The spike
     measured errors in `t₊` of about 5 × 10⁻⁵ or less.
   - The designs W2 loses include the one of highest `t₊` at 0.02 M and at 0.06 M.
   - W1 also loses the best design at 0.02 M and is covered by the same near-best design. It would
     pass M4 without it, at 0.95.
3. **W2's 0.90 is not an accident of ties, rounding, the seed or the median.** No tie falls at the
   cut, so the recall is 0.90 for every order of ties, with or without rounding at nine figures,
   and for the lower, middle or upper median. The three designs lost on the whole set have W2's
   `G` at 0.994, 0.946 and 0.973 of its own median; the closest kept has 1.033. Were admission read
   on `G`/V0, W2 would reach 1.00 on both ranges; the brief says `G`, so the session's reading is
   the brief's.
4. **The measured error of 0.16 % comes from two designs of the block, and neither ladder is
   asymptotic.** `ladders.csv` gives `no-order`, `not-asymptotic` and `floor`, and the report does
   not say so. Both ladders are at 20 nm and −0.15 C/m², outside the factorial. The checker's finer
   mesh at 0.6 M and 5 nm supports a smaller error there, 0.012 % at most for that step.
5. **The share of designs "too high" in `Q` does not match its heading.** `errors.py` compares
   signed values, so a negative flow counts the other way. By magnitude the shares are 45 % on the
   whole set, where the report has 47 %, and 24 % above 1 nm, where it has 40 %. The block's 29 %
   stands. No mark is touched.
6. **"`score.py` changed once, before the factorial ran" is loose.** Four of the factorial's 72
   sweeps, the pilot's bases, ran between 08:56:34 and 09:07:40 UTC, and `e578973` is at 09:20:20.
   The change alters only how one mean is printed.
7. **"And outside the ranges" is narrow.** The block extends the thickness to 20 nm and the charge
   to −0.15 C/m². Its concentrations and radii lie inside the ranges. V3 holds there and the index
   would too, as the report says.

**The checker's trials with a random error,** 150 each, with its own code and seeds. The count is
of trials that pass.

| Error added to `G`, to `t₊` | Error in the scoring rule | W1, either range | W2, whole set | W2, 1 nm and above |
|---|---|---|---|---|
| 1 %, 0.0025 | 1 %, 0.005 | 63, where the report has 70 | 87, where the report has 90 | 0 |
| 0.16 %, 0.0002 | 1 %, 0.005 | 150 | 150 | 0 |
| 0.16 %, 0.0002 | 0.16 %, 0.0002 | 47 | 0 | 0 |

**The four departures.** The two added scripts and the corrected guard on the code's version are
harmless. The analysis after the scores is disclosed, with the reservation of finding 1. The 28
failed warm starts are counted the same, and nine designs solved from cold agree with their
warm-started values to about 10⁻¹⁴, so the start does not move a converged answer. It can decide
whether a design is feasible: 0.6 M, 0.6 nm, 12 nm and −0.06 C/m² fails the positivity gate from
cold, and solves and matches in a sweep of the charge.

## What was not checked

- The checker's solves use the same nanopnp code, so they show that the reference repeats, not
  that its physics is right.
- The store of solutions, the 38 meshes and the 663 manifests are not in the repository. That no
  manifest holds a deviation, and the seams' lengths, rest on the session's own files.
- That the marks were run once cannot be proved. The commit times and the log of core-hours are
  consistent with it, and the session wrote both.
- The ladders and the pilot's doubled reservoirs were not solved again, the tables of the series
  were re-derived only at 0.02 M, and the figures were not inspected.

## What a plan should carry

1. **W1 does not rank `G`/V0 in wide pores at high salt,** at 4 to 5 nm and 0.6 M, and at 3.5 to
   5 nm and 1 M on Spike 2's designs. The differences there are 3 to 4 % in all, and the reference
   resolves them. W2 does better, with ρ of 0.74 and 0.64 at 4 and 5 nm.
2. **No hard threshold on a conductance is put on W2.** It drops strongly charged pores just above
   the threshold, the best design at 0.02 and at 0.06 M among them. Admission at 0.8 of the median,
   a level the brief fixed before any solve and outside the verdict, kept every best design on both
   ranges.
3. **W1's `G` is not a prediction.** It is too high for all 360 designs, by up to a factor of 2.1.
   W2's is within 20 % for 98 % of the designs at 1 nm and above, and up to 1.68 times too high in
   narrow, weakly charged pores at low salt.
4. **`Q` ranks poorly within wide cells at 0.02 M,** with ρ of 0.26 to 0.46, though M3 passes.
5. **For the largest `t₊` alone, the one-line index loses nothing.**

## The parent session's reading

The registered classes stand, because the brief fixed the reference errors before any solve and
says that "the rule of five reference errors, as registered, gives the verdict". They are passes
*at the registered, nominal reference error*. The nominal error was there to keep a cell out of
the score where its spread could be the reference's own noise. This spike shows that the spread in
the two unscored cells is not noise, so those cells hold a real, if small, failure of W1 to rank.
The same holds for the tolerance on `t₊` that carries W2 over M4.

Neither term has therefore earned an unqualified pass. Of the two, W2 is the better model on every
measure but one: it ranks `G` better pooled, in the median cell and in the lowest scored cell, and
it predicts `G` where W1 does not. Its one failure has a known mechanism, a hard threshold at the
median, and the brief registered the remedy outside the verdict: admission at 0.8 of the median,
which kept every best design here. Which term Wave 2 plans with, and on what condition, is for the
author to rule.

*Correction of 23 December 2026, from the third check of the report-out's storyboard.* "On every
measure but one" overstates the comparison, and the list after its colon is what holds. W2 is the
better model for the conductance: it ranks `G`/V0 better pooled, in the median cell and in the
lowest scored cell, and it predicts `G` where W1 does not. On the other marks W1 leads or ties: on
M4's fourth objective at the hard threshold, which is W2's one failed mark; on the ranking of `t₊`,
by 0.001 to 0.004 with both models far above the limits (0.998, 0.996 and 0.993 against 0.997, 0.993
and 0.989 on the whole set); and in cost, at 0.74 against 0.80 ms for a limit of 50 ms. The two rank
`Q` alike. The values are those of the spike's report at `271764f`. No mark, class or number
changes. The author was shown these values on 23 December 2026 and answered that the ruling "W2,
tolerant threshold" stands. The words "leads or ties" are those of that storyboard's fourth check,
which found "leads elsewhere" too wide: beyond the marks W2 is ahead in places.

## The spike's own answer

The session added *After the independent check* to its report (`b0a40bc`), and brought its record
of the ruling into line with this file's (`f50b7e0`, branch head `271764f`).
It accepts all eight findings put to it and changes no mark, class or result file. It repeated six
from its stored files; the checker's finer mesh and its cold start need solves and stand on the
checker's evidence.

**It corrects this record on one point, and it is right.** This file first said that admission at
0.8 of the median was found after the scores were seen. The approved brief fixed that level,
outside the verdict, at `d45f122`, before the session's first solve. The 360 designs are therefore
one test of it on designs not seen before. The level was chosen with Spike 2's scores in view. The
text above now has it so.

**The classes by the error in the rule,** from the session's stored files. The first row gives the
verdict.

| Errors in the rule, `G` and `t₊` | W1, whole set | W1, 1 nm and above | W2, whole set | W2, 1 nm and above |
|---|---|---|---|---|
| 1 %, 0.005, as registered | pass | pass | pass | fail, M4 at 0.75 |
| 0.16 %, 0.005 | fail, M1 at 0.454 | fail, M1 at 0.454 | pass | fail, M4 at 0.75 |
| 1 %, 0.0002 | pass | pass | fail, M4 at 0.85 | fail, M4 at 0.75 |
| 0.16 %, 0.0002, both as measured | fail, M1 at 0.454 | fail, M1 at 0.454 | fail, M4 at 0.85 | fail, M4 at 0.75 |

So W1 fails through the error on `G` alone, at 0.627 % or less, and W2 fails on the whole set
through the tolerance on `t₊` alone, below 0.0031.

**Two things it adds, which the check did not have and has not verified.**

- On Spike 2's designs W2 too is under M1's floor at 1 M and 5 nm, with ρ of 0.314, and has 0.636
  at 3.5 nm. V3 has 0.407 at 5 nm, so none of the three ranks `G`/V0 there. Both cells lie above
  this spike's 0.6 M.
- The level of 0.8 is not delicate here. In steps of 0.05, every level from 0.30 to 0.90 of W2's
  own median keeps all 20 best designs on the whole set and all 12 at 1 nm and above; at 0.95 W2
  keeps 19 and 9. The scan was made after the scores and is exploratory.

It also places the clamp that the checker's own models needed: `PHY-01` clamps each ion's
concentration before the mean that drives the corrections, at `spike2/rom.py` line 302, and the 2D
reference applies the same clamp. The ladders' bars of 0.16 % are cautious ones, because
`mesh-error` widens an estimate that is not asymptotic by a factor of 3.

## The author's ruling

The author was asked twice on 23 December 2026 which 1D term Wave 2 should plan its pre-filter
with, the choices being W2 with a tolerant threshold, W1 for ranking alone, no pre-filter yet, and
one more registered test.

- **The first answer was "W2, tolerant threshold".** The question said that admission at 0.8 of the
  median had worked only after the fact, which was this record's error.
- **Told of the error, the author answered "Reconsider the term",** and the four choices were put
  again with the corrected facts, the classes by the error in the rule and W2's ρ at 1 M and 5 nm.
- **The second answer was again "W2, tolerant threshold",** and it is the ruling.

The registered classes are unchanged. Wave 2 plans the pre-filter with W2, for ranking and for a
value with a stated tolerance, and puts no hard threshold on a conductance. Admission at 0.8 of the
median counts as tested once on cylinders not seen before. The plan records the limits: uniformly
charged cylinders, concentrations up to 0.6 M, and a new check when the filter first meets shaped
pores.
