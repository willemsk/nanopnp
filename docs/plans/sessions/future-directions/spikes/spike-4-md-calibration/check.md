# Spike 4 — the independent check of the result

**Status:** record of the parent session, 25 December 2026. The spike's report, scripts and results
are on the branch `claude/spike-4-md-calibration`, in this folder, at `e2bf7780` as checked and at
`9d404b20` with the corrections its report took afterwards; this file records the check that the [brief](brief.md) asks for before `00-overview.md` links the
outcome. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

**The check's verdict: the four statements and every registered class stand as the brief's rules
give them.** Colab is usable unattended when each poll runs a line in the kernel. A state point is
*cheap* at 1 mol/kg and *rentable* at 0.1 mol/kg, and so is the friction share. Both force fields
are *not calibrated*. Scaled ions at a wall of whole charges *distort* the double layer. No mark,
no class and no number of the analysis is wrong. Two classes are narrower than the report says:
model M's failure on the transport number holds only with the registered blocks of 2 ns, and the
wall's class holds only while the ions are counted to about 0.8 nm from the wall. Three densities
in the report's table are misprinted, and four of its sentences say more than the evidence does.
The checker was a fresh agent on Opus 5.6 at high effort, in its own worktree, told to try to break
the result. It ran no molecular dynamics, used no credential and changed no tracked file.

## What was checked, and how

- **The marks.** The checker wrote its own estimator from the brief's text: cross-displacements by
  Fourier transform, blocks of 2 ns, least-squares slopes and a delete-one jackknife. Both
  diffusivities, the conductivity, the transport number, the salt's diffusion coefficient, the
  friction share, the permittivity and the density, for both models at both concentrations, agree
  with `results/analysis/bulk-*.json` in value and in standard error to every digit printed, three
  to five. Taking every lag of 1 ps in place of the script's grid moves nothing by more than 0.05
  standard errors. The ions' own mean-square displacements were reduced on the runtime, so for the
  two `D` the check covers the fit, the box term and the errors alone.
- **G1, the stress runs, the 8 nm box, the wall and the costs** were recomputed with the checker's
  code and agree: the three shares, `d` = 0.3262 ± 0.0123, all seven cut-offs of the report's
  table, each `t*` and the T4-hours. G2's density and two `D` are independent; its two peaks come
  from the spike's script alone, and its pair terms were read from the committed check file.
- **The spike's script.** `analyse.py all`, run in a scratch copy, returns every committed file of
  `results/analysis/` byte for byte, except `selftest.json`, which another script writes and which
  was not run again.
- **Targets and bands** all equal the brief and `values.py` at the molarities realised. The
  literature values are plausible from general knowledge, and were not looked up.
- **The order of the work.** `brief.md` is unchanged since its approval at `d81e2dfa`.
  `analyse.py` and `values.py` have one commit, `4f057ea4`, at 22:44 UTC on 22 December, and
  production began at 06:51 UTC on 23 December. `speeds.json` was fixed on 22 December. After
  production began, `choices.md` changed on compute units alone. No salt system started before G1,
  and no other salt run of model M before G2. For the bulk runs, the wall and the 8 nm box the
  commit of the data precedes that of the analysis. For G1, G2 and the stress runs the last data
  and the analysis share a commit, so the history cannot show their order.
- **The runtimes.** The hours, the 78.2 T4-hours and the 139.1 compute units match
  `gpu-hours.csv`, and the 50.6 hours without a loss are right (50.55).
- **The registered expectations** are all in the report's table, true in substance and with the
  right outcomes.

## What the check found

Each finding qualifies a statement. None changes a registered mark or class.

1. **Model M's transport number at 1 mol/kg fails only with blocks of 2 ns.** The band is 0.040.
   With the registered blocks the value is 0.4316 ± 0.0116 and lies 0.042 outside the target after
   two standard errors. With blocks of 4, 5, 8, 10, 20 and 40 ns, on the same data, window and
   rule, that excess is 0.036, 0.033, 0.037, 0.033, 0.029 and 0.038, and the mark reads
   *undecided* each time.
   - The class *not calibrated* still stands on any of these, through `D` of Na⁺ at 0.1 mol/kg,
     which fails at block lengths up to 20 ns.
   - The report's sentence "No class changes" was tested as written. With the replicas' scatter in
     place of the blocks' at both places, the transport number fails more firmly (standard error
     0.0067, excess 0.052) and `D` of Na⁺ at 0.1 mol/kg reads *undecided*, so model M is still
     *not calibrated*. The sentence is right for that test.
   - The class breaks at one choice: with each whole replica of 40 ns as one block at both places,
     both marks read *undecided*, and so would the class.
   - The window of 5 to 50 ps, read after the result, gives 0.429 ± 0.004, which fails clearly. The
     failure is probably real, and the registered window shows it narrowly.
2. **The wall's class depends on how far from the wall the ions are counted, and the report does
   not say so.** The cut-off of 0.575 nm was fixed before the result, in `choices.md` at
   `9f51990e` and in the code, and applied as written; `|d| − 2 SE` is 0.302 against 0.15. By the
   same rule the wall reads *distorts* up to 0.80 nm (0.167), *undecided* from 0.85 nm (0.147) and
   *does not distort at this charge* at 1.0 nm (0.139 for `|d| + 2 SE`). The report prints `d` at
   these distances, and not that the class turns.
3. **The advice on the wall mixes two comparisons.** The report says that "the wall's charges are
   scaled by the same 0.75, or the first two ion layers hold a third more charge than they do at a
   wall that matches the ions". Scaling the wall's charges by 0.75 gives W2. The third is against
   W2′, which has 24 sites and the same charge on the face. Against W2, W1's share is 44 % higher,
   and the ionic charge within the cut-off is 1.92 times as large, 15.2 against 7.9 e a face.
4. **"Mode B must not put scaled ions against an unscaled wall" is too strong.** The spike has
   one lattice of point charges, one charge density and one model. It shows that the two walls
   differ by a third in the first two ion layers, and not which of them is nearer to a real wall.
   The brief says the result "indicates the size of the effect and does not measure it for a
   pore", and the report's opening leaves that out. That the ions are "bound to the sites" is
   inferred from their distance to the plane; no lateral position was kept.
5. **"Lost, 19 to 37 minutes after the last call that ran code" is not what was observed.** By
   `notes.md`, the first runtime was lost between 18.7 and 63.6 minutes after its last call and
   the second between 18.8 and 36.6. The report's range is where the two overlap, if one rule is
   assumed for both. The controlled evidence that the kernel call helps is one pair of runs, the
   second try against the third.
6. **The polling every 12 minutes is not evidenced in the repository.** `keepalive.csv` holds the
   spike session's own calls, which in production lie about 100 minutes apart and up to 131.8. The
   second session's log was not committed. "Usable unattended" also needed that second session
   and five scheduled tasks, which the first statement does not say and departure 5 names in part.
7. **The excess scatter between replicas at 0.1 mol/kg is real, and longer blocks do not explain
   it.** The ratios are right, 1.68 at 0.1 mol/kg and 0.89 at 1 mol/kg. Shuffling blocks between
   replicas gives a probability of 0.006 at 0.1 mol/kg and 0.65 at 1 mol/kg; `D` of Na⁺ in model M
   is the worst case, at 2.97 and 0.013. Neighbouring blocks are nearly uncorrelated, between
   −0.14 and +0.13, so nothing shows that the blocks are too short. "Probably somewhat small" is
   fair, and the costs of 120 and 320 T4-hours that follow are right and still *rentable*.
8. **The conclusions on the friction are looser than written.** "Somewhere between 0.1 and 0.3"
   at 1 mol/kg fits the window of 5 to 50 ps alone. In the marked window, two standard errors span
   0.00 to 0.19 for model M and 0.18 to 0.32 for model O. "Neither model resolves it from zero at
   0.1 mol/kg" holds in the marked window, for model O at 1.96 standard errors; in the short
   window both do, at 3.0 and 5.9.
9. **The dilute box: the conclusion is right and its reason is weak.** "`D` of Na⁺ moves the other
   way" rests on a difference of 0.5 standard errors. The better reason is that the box term
   changes by 0.05 × 10⁻⁹ m²/s between the two boxes, so it would have to be 87 % too large to
   give the 0.043 seen. "About one spike in seven" is right, and nearer one in six with the ten
   blocks of the 8 nm run.
10. **The cost is right, with three notes.** "About 100 compute units" for a state point at each
    concentration adds model M's 12.6 to model O's 86.4; one model alone takes 85 (M) or 98 (O).
    The friction share is not in it. Its trajectories are longer than the state points' and
    contain them, so its cost is the whole and not an addition: about 280 units for both
    concentrations by the worse model at each, and about 260 for either model alone. The speeds
    come from timings of 60 seconds on a T4, no production ran on a T4, and on the L4 production at
    0.1 mol/kg ran about 5 % below its own timing. Of the three classes the report calls certain,
    the nearest to its limit is the state point at 0.1 mol/kg, whose range begins at 55 T4-hours
    against 50.

**Slips.**

- Three densities of the calibration table are misprinted: model O at 1 mol/kg is 1032.7 and not
  1033.0, model M at 0.1 mol/kg is 1001.2 and not 1001.0, and model O at 0.1 mol/kg is 1000.7 and
  not 1001.0. Each mark still holds. Model O's conductivity at 0.1 mol/kg is 17.5 % low, which
  rounds to −17 and not −18. The parent session read the four values in `calibration-*.json`.
- W2′'s profile of Na⁺ has a small earlier peak at 0.215 nm and a minimum at 0.245 nm, which the
  registered smoothing removes. The report's "first peak" at 0.345 nm and "first minimum" at
  0.575 nm are those of the smoothed profile. The main minimum is flat from 0.55 to 0.60 nm, where
  `d` runs from about 0.34 to 0.31.
- Three small departures are not listed: the pair timings lasted 60 seconds where the brief says
  two minutes, six timings were spoilt by the hand-run test and five of them repeated, and the
  restart check passed at its second attempt.
- Departure 1 is described fairly. Its hand-run, from 22:42 to 22:55 UTC, overlapped the commit of
  the analysis at 22:44, and no estimator changed afterwards, so nothing shows that it steered a
  choice. The estimates it showed are in `notes.md` and not in the report.

**What stands as written.** "33 ± 1 % more" matches the definition of `d`; it is relative, and
amounts to 21 points of the face's charge. The five wall replicas are independent enough: the
share's correlation is gone within about 1 ns, and the error from the replicas is 0.0105 against
0.0123. A slow drift common to all five cannot be excluded. The stress mark's failure is right, at
0.691 mPa·s against a limit of 0.727, and it voids the viscosity's cost alone, as the brief says.

## What was not checked

- The simulations themselves: no trajectory was kept, so the unwrapping and the reductions made on
  the runtime cannot be run again.
- The pair terms and the published values against their papers. The check compared the brief, the
  force-field file and `values.py`.
- The cause of the 19 % shortfall in the viscosity, and of the two lost runtimes.
- The second session's record of its polls, the author's readings of the balance, and Google's
  last list of runtimes. None is in the repository.
- Whether each analysis ran once. The history holds one result for each stage and cannot show a
  run that was not recorded.

## What a plan should carry

- **Mode A on rented GPUs** needs a supervisor that runs code in the kernel at each poll, from a
  process that outlives the session. A state point for one model at both concentrations takes 85
  to 98 compute units. Runs long enough for the friction share take about 260 in all, and give
  the state points with it.
- **Neither force field replaces measured bulk data** at the 10 % level, so v1's fitted
  corrections stay the reference for NaCl. Model M's failure is narrow on one mark and rests on
  the blocks' error on the other; model O's is clear.
- **The wall** differs by a third in the first two ion layers between whole and scaled charges of
  the same face charge, on one lattice of point charges. A plan for Mode B should test the wall's
  charges with the ions' scaling on a wall closer to a protein before it fixes either.
- **The viscosity** is not to be taken from OpenMM's stress tensor until the 19 % is explained.
- **The friction** of Spike 5b is supported in sign at 1 mol/kg by model O and not fixed in size
  by either model at this cost.

## The parent session's reading

The parent session read the report and the checker's result, and confirmed from the committed
files the four misprinted values, the wall's shares and `d`, the transport number's value, error
and excess of 0.0419, the single commit of `analyse.py` and `values.py`, and that `brief.md` is
unchanged since its approval. It did not repeat the checker's runs with longer blocks. The spike
session is asked to correct its report on the slips and on findings 1 to 10, in one pass.

## The spike's own answer

The spike's session corrected `report.md` in one commit, `f9167bc8` (head `9d404b20`), which
touches that file alone. Its last section, *Changes after the independent check*, lists the
changes. It ran no analysis again, and no result file, window, mark or class changed. The parent
session read the whole change against this record: every slip and every finding is taken up.

The session checked each number against its own files and corrected this record in two places,
which now read as it found them.

- **The friction's cost is not on top of the state points'.** This record first said "about 280
  units more". The 280 is model M's 50.5 at 1 mol/kg and model O's 230.4 at 0.1 mol/kg, the worse
  model at each, and it is the whole cost of trajectories that contain the state points'. One
  model alone takes 264 (M) or 261 (O).
- **The box term would have to be 87 % too large,** 0.0434 over a change of 0.0500 × 10⁻⁹ m²/s,
  where the checker wrote "about 85".

It also made one point more exact. The timings of 60 seconds are of model M with two jobs at a
time, on the T4 and on the L4; model O's speeds are those, scaled by timings of two minutes with
one job at a time.
