# Spike 4 — bulk electrolyte MD on rented GPUs, its cost and its calibration: report

**Status:** complete, and checked independently, on 25 December 2026. The check's record is
[check.md](check.md), and the last section lists what changed here after it. The [brief](brief.md) was
approved before any run and is unchanged; [choices.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-4-md-calibration/choices.md) lists what it left open, and
[notes.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-4-md-calibration/notes.md) is the working record. Planning only, not normative requirements:
`SPECIFICATION.md` always governs.

## The four statements

Every statement after the first holds for runtimes **held by a kernel call at each poll** (ruling 1).

1. **The executor: Colab is usable unattended (G0 passes), held by a kernel call at each poll.** Left
   without one, two runtimes out of two were lost. With one, none was lost in 50.6 hours, and one ran
   for 22.4 hours. In production the calls came from a second session with five scheduled tasks, because
   the spike's own session could not keep a loop alive. This account gets one GPU runtime at a time.
2. **The cost, held by a kernel call at each poll.** A state point is *cheap* at 1 mol/kg
   (10.5 T4-hours) and *rentable* at 0.1 mol/kg (72). The friction share is *cheap* at 1 mol/kg (42)
   and *rentable* at 0.1 mol/kg (192). The viscosity has no class, because its set-up mark failed.
   The small dilute box is biased by the brief's rule in one of its three tests: `D` of Cl⁻ is
   2.5 ± 1.2 % higher in it than in the 8 nm box. The speeds on the 8 nm box are 72, 165 and
   233 ns/day on the T4, the L4 and the A100, and the G4 is not timed.
3. **The calibration, held by a kernel call at each poll.** Model M (TIP4P/2005 with
   Madrid-Transport) is *not calibrated*: its transport number at 1 mol/kg and its `D` of Na⁺ at
   0.1 mol/kg fail. Model O (OPC with unscaled ions) is *not calibrated*: both diffusivities and the
   conductivity at 1 mol/kg and `D` of Na⁺ at 0.1 mol/kg fail.
4. **The wall, held by a kernel call at each poll.** Scaled ions at a wall of whole charges
   **distort** the double layer: the ions within 0.575 nm of the wall compensate 33 ± 1 % more of its
   charge than at a wall of the same charge in scaled sites, against a band of 15 %. With the wall
   scaled throughout (W2), the share is 0.587 ± 0.009, where W1 has 0.846 ± 0.004 and W2′
   0.638 ± 0.005. By the same rule the class holds while the ions are counted to 0.80 nm or less.

**What this means for Wave 3.** Rented GPUs can carry Mode A, at 85 to 98 compute units for one model's
state points at the two concentrations. Neither force field replaces measured bulk data, so v1's
fitted corrections stay the reference for NaCl. On one lattice wall, scaled ions against whole charges
hold a third more charge in the first two ion layers than against scaled charges of the same total. That
indicates the size of the effect and does not measure it for a pore, and it does not show which wall is
nearer to a real one. Mode B should test its wall's charges with the ions' scaling before it fixes either.

## Calibration

Values are ± one standard error over the 100 blocks. A mark compares ± two of them with the band.
The conductivity is scored with whole charges, as the brief says.

| | Target | Model M | Mark | Model O | Mark |
|---|---|---|---|---|---|
| **1 mol/kg** (0.976 M) | | | | | |
| Density, kg/m³ | 1035.8 ± 5.2 | 1033.4 ± 0.5 | holds | 1032.7 ± 0.4 | holds |
| `D` of Na⁺, 10⁻⁹ m²/s | 1.231 ± 0.123 | 1.316 ± 0.006 (+7 %) | holds | 0.908 ± 0.004 (−26 %) | **fails** |
| `D` of Cl⁻, 10⁻⁹ m²/s | 1.774 ± 0.177 | 1.597 ± 0.008 (−10 %) | undecided | 1.409 ± 0.007 (−21 %) | **fails** |
| Conductivity, S/m | 8.41 ± 0.84 | 8.20 ± 0.25 (−3 %) | holds | 5.75 ± 0.19 (−32 %) | **fails** |
| Transport number of Na⁺ | 0.366 ± 0.040 | 0.432 ± 0.012 | **fails** | 0.332 ± 0.011 | undecided |
| Permittivity, no mark | 67.3 | 50.2 ± 0.3 | — | 63.2 ± 0.4 | — |
| **0.1 mol/kg** (0.0995 M) | | | | | |
| Density, kg/m³ | 1001.0 ± 5.0 | 1001.2 ± 0.1 | holds | 1000.7 ± 0.2 | holds |
| `D` of Na⁺, 10⁻⁹ m²/s | 1.283 ± 0.128 | 1.452 ± 0.013 (+13 %) | **fails** | 1.011 ± 0.007 (−21 %) | **fails** |
| `D` of Cl⁻, 10⁻⁹ m²/s | 1.948 ± 0.195 | 1.760 ± 0.013 (−10 %) | undecided | 1.737 ± 0.015 (−11 %) | undecided |
| Conductivity, S/m | 1.062 ± 0.159 | 1.027 ± 0.045 (−3 %) | holds | 0.876 ± 0.036 (−17 %) | undecided |
| Transport number of Na⁺ | 0.385 ± 0.050 | 0.450 ± 0.016 | undecided | 0.340 ± 0.018 | undecided |
| Permittivity | 77.0 ± 7.7 | 57.5 ± 0.3 (−25 %) | fails | 76.4 ± 0.4 (−1 %) | holds |

- **Model M gets the sum right and the split wrong.** Its Na⁺ is too fast and its Cl⁻ too slow, by
  7 to 13 %. The two offset each other in the conductivity, which is 3 % low at both
  concentrations, and add up in the transport number, which is 0.065 high at both.
- **Model M's failure at 1 mol/kg is narrow, and holds with the registered blocks of 2 ns alone.** The
  transport number is off by 0.065, and by 0.042 after two standard errors, against a band of 0.040.
  With blocks of 4, 5, 8, 10, 20 or 40 ns on the same data that excess is 0.029 to 0.038, and the mark
  reads *undecided*. The class then stands through `D` of Na⁺ at 0.1 mol/kg, which fails with blocks of
  up to 20 ns.
- **One choice would change model M's class.** With each whole replica of 40 ns as one block at both
  concentrations, both marks read *undecided*, and so would the class. The window of 5 to 50 ps, read
  after the result, gives a transport number of 0.429 ± 0.004, which fails clearly.
- **Model O is slow before it is paired.** At 1 mol/kg its two diffusivities alone, without any
  correlation between ions, put the conductivity 23 % below the target's own such value. The stronger
  correlation takes off another 11 %. It has 0.163 anions within 0.36 nm of a cation, and model M 0.063.
- **The band on the conductivity is at the edge of what the literature reproduces.** Two groups'
  published values for one model differ by 11 %.
- With the charges as simulated (± 0.75 e), model M's conductivity is 4.62 ± 0.14 S/m at 1 mol/kg and
  0.578 ± 0.025 S/m at 0.1 mol/kg.
- Madrid-2019, which was not run, has published values at 1 mol/kg of 1.11 and 1.45 × 10⁻⁹ m²/s for the
  two `D`, 10 % and 18 % below the targets, and a viscosity of 1.05 mPa·s, 7 % above the measured one.

**The errors at 0.1 mol/kg are probably somewhat small.** The table gives each standard error twice,
from the 100 blocks and from the scatter of the five replicas' means. The replicas' variance is on
average 1.7 times the blocks' at 0.1 mol/kg, and 0.9 times at 1 mol/kg. The marks and the costs use the
blocks, as the brief fixes.

| Blocks / replicas | 1 mol/kg, M | 1 mol/kg, O | 0.1 mol/kg, M | 0.1 mol/kg, O |
|---|---|---|---|---|
| `D` of Na⁺, 10⁻¹² m²/s | 6.2 / 5.0 | 3.8 / 2.5 | 12.6 / 21.7 | 6.8 / 9.9 |
| `D` of Cl⁻, 10⁻¹² m²/s | 7.8 / 8.2 | 6.9 / 2.8 | 13.0 / 11.2 | 14.8 / 16.6 |
| Conductivity, S/m | 0.247 / 0.242 | 0.187 / 0.226 | 0.045 / 0.058 | 0.036 / 0.056 |
| Transport number | 0.0116 / 0.0067 | 0.0115 / 0.0120 | 0.0159 / 0.0233 | 0.0175 / 0.0161 |
| Permittivity | 0.28 / 0.32 | 0.40 / 0.41 | 0.34 / 0.37 | 0.40 / 0.56 |
| Friction share | 0.047 / 0.049 | 0.036 / 0.035 | 0.055 / 0.056 | 0.057 / 0.076 |

`results/analysis/bulk-M.json` and `bulk-O.json` hold every estimate, with the three Onsager
coefficients, the salt's diffusion coefficient and each replica's own values.

## The cost

`t*` is the length that brings a property to its target error, in nanoseconds. The hours are at the
speeds of two jobs sharing a T4: 25.7 and 26.3 ns an hour at 1 mol/kg, and 8.4 and 8.5 at 0.1 mol/kg,
for M and O. They come from Stage 0's timings of 60 s on model M, scaled to model O by two-minute timings
of one job at a time. No production ran on a T4.

| Property | Target error | 1 mol/kg, M / O | 0.1 mol/kg, M / O |
|---|---|---|---|
| `D` of Na⁺ | 3 % | 5 / 4 | 17 / 10 |
| `D` of Cl⁻ | 3 % | 5 / 5 | 12 / 16 |
| Permittivity | 3 % | 7 / 9 | 8 / 6 |
| Conductivity | 3 % | 202 / 236 | 427 / 381 |
| Transport number | 0.01 | 271 / 263 | 507 / 614 |
| Friction share | 0.02 | 1082 / 662 | 1495 / 1637 |
| **State point, T4-hours** | | **10.5** / 10.0, *cheap* | 60 / **72**, *rentable* |
| **Friction, T4-hours** | | **42** / 25, *cheap* | 178 / **192**, *rentable* |

- The transport number decides the state point's cost in both models at both concentrations. A
  hundred blocks fix `t*` to between 0.77 and 1.35 of its value, so the class of the friction at
  1 mol/kg (32 to 57 hours) is not certain, and the other three are.
- If the errors at 0.1 mol/kg are low by the factor above, the two costs there are 120 and 320
  T4-hours, which are still *rentable*.
- **In compute units, a state point costs about 13 at 1 mol/kg and 86 at 0.1 mol/kg, and the friction
  about 50 and 230**, on the T4 at 1.2 an hour. The L4, at 2.73 an hour, takes 18 and 86, and 72 and 230.
  It is 1.6 times as fast at 1 mol/kg and 2.3 times at 0.1 mol/kg.
- **The lag window sets the cost.** Over lags of 5 to 50 ps the transport number would need 26 to
  41 ns, a sixth to a twentieth as much. The estimates from that window differ from the marked ones by
  1.1 joint standard errors at most, in both models at both concentrations. The brief expects such a
  window to overstate the conductivity by a few per cent, and this pilot cannot see a bias that small.
  This was read after the result and enters no mark.

| | 1 mol/kg, M | 1 mol/kg, O | 0.1 mol/kg, M | 0.1 mol/kg, O |
|---|---|---|---|---|
| Conductivity, S/m, marked window | 8.20 ± 0.25 | 5.75 ± 0.19 | 1.027 ± 0.045 | 0.876 ± 0.036 |
| Conductivity, S/m, 5 to 50 ps | 8.13 ± 0.09 | 5.62 ± 0.06 | 1.065 ± 0.012 | 0.852 ± 0.009 |
| Transport number, marked window | 0.432 ± 0.012 | 0.332 ± 0.011 | 0.450 ± 0.016 | 0.340 ± 0.018 |
| Transport number, 5 to 50 ps | 0.429 ± 0.004 | 0.319 ± 0.005 | 0.450 ± 0.004 | 0.344 ± 0.004 |
| Friction share, marked window | 0.097 ± 0.047 | 0.251 ± 0.036 | 0.072 ± 0.055 | 0.112 ± 0.057 |
| Friction share, 5 to 50 ps | 0.151 ± 0.012 | 0.292 ± 0.011 | 0.047 ± 0.016 | 0.093 ± 0.016 |
| Friction share, v1's fits | 0.255 | 0.255 | 0.125 | 0.125 |

**The size of the dilute box.** The 8 nm run of 20 ns against the five replicas in 5.1 nm, model M:

| | 5.1 nm | 8 nm | Difference | In joint standard errors |
|---|---|---|---|---|
| Conductivity over 5 to 50 ps, S/m | 1.065 ± 0.012 | 1.118 ± 0.034 | +5.0 % | 1.5, agrees |
| `D` of Na⁺, 10⁻⁹ m²/s | 1.452 ± 0.013 | 1.462 ± 0.016 | +0.7 % | 0.5, agrees |
| `D` of Cl⁻, 10⁻⁹ m²/s | 1.760 ± 0.013 | 1.717 ± 0.016 | −2.5 % | 2.1, **does not agree** |

By the brief's rule the small box is therefore **biased in `D` of Cl⁻, which it makes 2.5 % too high**.
The evidence is thin: the difference is just past the limit of two, one of three such tests passes it by
chance in about one spike in seven. An error in the box correction is not a likely cause: the correction
changes by 0.050 × 10⁻⁹ m²/s between the two boxes, so it would have to be 87 % too large to give the
0.043 seen. No class depends on it. With 2.5 % taken off, model M's
`D` of Cl⁻ at 0.1 mol/kg would read *fails* where it reads *undecided*, and the model is *not
calibrated* either way.

**The speeds on the 8 nm box**, one job with sampling: 72 ns/day on the T4, 165 on the L4 and 233 on the
A100. Google refused a G4 at both attempts, so **the G4 is not timed**.

## The wall

The first minimum of W2′'s Na⁺ profile, smoothed as `choices.md` says, lies 0.575 nm from the plane of
the charged sites, so the compensated share is the ionic charge within that distance over the face's own
charge. The smoothing matters: the raw profile has a small earlier peak at 0.215 nm, a twelfth as high as
the main one, and a minimum at 0.245 nm.

| Variant | Sites on a face | Compensated share | The five replicas |
|---|---|---|---|
| W1, whole charges | 18 of −1 e | 0.846 ± 0.004 | 0.839 to 0.852 |
| W2′, the same face charge, scaled | 24 of −0.75 e | 0.638 ± 0.005 | 0.627 to 0.651 |
| W2, scaled throughout | 18 of −0.75 e | 0.587 ± 0.009 | 0.563 to 0.607 |

- **The distortion `d` is +0.326 ± 0.012**, and `|d| − 2 SE` is 0.302, above 0.15: the wall
  *distorts*. W1 against W2, which adds the arithmetic of the extra counter-ions, is +0.442 ± 0.023.
- **The cause appears to be ions bound to the sites.** In W1 about 11 Na⁺ a face sit within 0.22 nm of
  the site plane, for 18 sites, with a peak at 0.185 nm. In W2′ it is 0.45 for 24 sites, and the
  smoothed profile's first peak is at 0.345 nm. The distances fit a Na⁺ that sheds water to touch a whole
  charge and keeps it at a scaled one. The binding is inferred from the distance to the plane alone: no
  position along the wall was kept.
- **The count is steady.** All replicas start from one equilibration of 2 ns. W1's bound Na⁺ go from
  10.9 a face in the first 2 ns to 11.3 in the last, so a longer run would, if anything, widen the
  difference.
- **The size and the class depend on how far from the wall one counts.** The range of 0.575 nm follows
  from a rule fixed before any run. By the same rule for the class, the wall *distorts* up to 0.80 nm, is
  *undecided* from 0.85 nm and *does not distort at this charge* at 1.0 nm. This was read after the
  result and enters no mark.

| Counted to, nm | 0.45 | 0.50 | 0.575 | 0.70 | 0.80 | 0.85 | 1.0 | 1.5 |
|---|---|---|---|---|---|---|---|---|
| `d` | +0.45 | +0.40 | **+0.33** | +0.24 | +0.19 | +0.17 | +0.12 | +0.05 |
| Class | distorts | distorts | **distorts** | distorts | distorts | undecided | does not | does not |

The distortion is one of the first two ion layers. Beyond 1 nm the two walls look much alike, because
their total charge is the same.

## The registered expectations

| Expectation | Outcome |
|---|---|
| Model M misses the permittivity | **As expected:** 57.5 against 77.0 at 0.1 mol/kg |
| Model O misses the conductivity at 1 mol/kg, because unscaled ions pair too strongly | **The miss is as expected** (−32 %). **The reason is a third of it:** the ions are too slow on their own |
| Model M's `D` of Cl⁻ reads undecided | **As expected**, at both concentrations |
| Model M's transport number, estimated near 0.43, fails | **As expected** at 1 mol/kg (0.432). Undecided at 0.1 mol/kg |
| The friction share at 1 mol/kg lies between 0.15 and 0.40 in both models | **Model O: as expected**, 0.251 ± 0.036. **Model M: not met**, 0.097 ± 0.047, with 0.15 within two standard errors |
| A state point is *cheap* | **At 1 mol/kg only.** It is *rentable* at 0.1 mol/kg |
| The friction at 0.1 mol/kg is *rentable* | **As expected**, 192 T4-hours |
| W1 compensates more at contact than W2′ | **As expected**, 0.846 against 0.638 |

## Stage 0, G1 and G2

**Stage 0.**

| Check | Result |
|---|---|
| Survival | Lost twice without a kernel call, once with a busy kernel and once with an idle one. The third try, allowed by ruling 1, ran 7,256 s with no restart and seven polls, each with a kernel call |
| Restart | Pass, at the second attempt: a fresh runtime took up a 6 ns checkpoint with positions, velocities and box equal bit for bit |
| Retrieval | Pass: every file's SHA-256 agreed |
| Watchdog | Pass: with no heartbeat and a limit of ten minutes, a runtime was gone at 10.6 minutes; with an empty queue, within one minute |

**The two losses.** After its last call that ran code, the first runtime was seen alive at 18.7 minutes
and found gone at 63.6. The second was seen alive at 18.8 minutes and found gone at 36.6. The cause is
not known. Neither was the watchdog's, and the author ended neither. That the kernel call helps rests on
one controlled pair of runs, the second try against the third, and on production without a loss.

**What held production.** A second session ran the kernel call every 12 minutes, by design, from five
scheduled tasks. Its log of those polls is not in the repository. `results/keepalive.csv` holds this
session's own calls alone, which in production lie about 100 minutes apart and up to 132.

**G1.** Neither model fails.

| | Density, kg/m³ | `D`, 10⁻⁹ m²/s | Permittivity |
|---|---|---|---|
| M, found | 996.5 ± 0.2, holds | 2.316 ± 0.007, holds | 59.4 ± 1.0, undecided |
| M, reference | 997 ± 5.0 | 2.30 ± 0.14 | 57 ± 3.4 |
| O, found | 996.9 ± 0.4, holds | 2.414 ± 0.005, holds | 76.4 ± 1.2, holds |
| O, reference | 997.5 ± 5.0 | 2.38 ± 0.14 | 78 ± 4.7 |

Three reference values could not be confirmed at their source: OPC's `D` and viscosity, and
TIP4P/2005's permittivity (`choices.md`).

**The stress runs' mark fails, and voids the viscosity's cost alone.** The two families agree, at
0.713 ± 0.023 and 0.669 ± 0.022 mPa·s, but their mean of 0.691 is 19 % below 0.855, where the band is
15 %. The analysis was not changed and no run was added. The integral is flat from 2 ps on, and the
shortfall is in all three runs and all five components. **The cause is not known.** Nothing else in the
spike uses the stress.

**G2.** All five marks hold: density 1033.4 ± 0.5 kg/m³ (1035.2 ± 3.1), first peaks at 0.2121 and
0.2930 nm (0.212 and 0.294 ± 0.003), `D` of 1.316 ± 0.006 and 1.597 ± 0.008 × 10⁻⁹ m²/s (1.31 ± 0.16 and
1.59 ± 0.19), and every pair term equal to the paper's table to 5 parts in 10¹⁴.

## The runtimes

| Runtimes | GPU | Hours | T4-hours as the brief counts | Compute units |
|---|---|---|---|---|
| Stage 0: seven, `dev`, `surv`, `surv2`, `surv3`, `wd1`, `wd2`, `wd3` | T4 | 4.95 | 4.95 | 5.9 |
| Stage 0: `gl4`, `l4gate` | L4 | 0.19 | 0.28 | 0.5 |
| Stage 0: `ga100` | A100 | 0.07 | 0.32 | 0.5 |
| `prod1`: water, 1 mol/kg, stress, most of the first halves at 0.1 mol/kg, wall set-ups | L4 | 22.36 | 33.54 | 61.0 |
| `prod2`: the rest of 0.1 mol/kg, walls W2′ and W1 | L4 | 19.62 | 29.43 | 53.6 |
| `prod3`: wall W2, the 8 nm run | L4 | 6.46 | 9.69 | 17.6 |
| **Total** | | **53.6** | **78.2** | **139.1 of 240** |

The units are counted at the rates in `choices.md`, 2.73 an hour for the L4. The author's balance agreed
with that rate over the first 6.5 hours of production, and has not been read since. Google's list held no
runtime of the spike at 07:18 UTC on 25 December. No run failed or was repeated in production.

OpenMM reports itself as 8.6.1 (`8.6.1.dev-b399af4`), on the CUDA platform at mixed precision. Stage 0
ran on the T4, with short timings on an L4 and an A100. **Every production run, the equilibrations
included, ran on an L4**, two jobs at a time under NVIDIA's MPS.

## Departures from the brief

1. **A hand-run test of the pipeline took model M at 1 mol/kg through 1.2 ns before G1**, where the
   brief allows a two-minute timing. Its data are discarded. The session saw its estimates, and no
   window, band or rule was changed after it: `scripts/analyse.py` is unchanged since `4f057ea48`.
2. **A third survival try**, where the brief allows two, by [ruling 1](ruling-1.md).
3. **Each poll runs one line in the kernel**, by the same ruling.
4. **Production ran on the L4**, by [ruling 2](ruling-2.md), because Google allows this account one GPU
   runtime at a time and the T4 would have taken twice as long.
5. **The heartbeat and the kernel call come from a second session** with five scheduled tasks, which
   polls every 12 minutes, by the same ruling. This session copied results and committed its state about every 100 minutes.
6. **The budget is 240 compute units**, by the author's [ruling 4](ruling-4.md), where the brief gives
   110 T4-hours.
7. **The G4 is not timed**, because Google refused it twice.
8. **The timings of two jobs at a time lasted 60 s**, on the T4 and on the L4, where the brief says two
   minutes.
9. **Six two-minute timings were spoilt**, because they shared the GPU with the hand-run test of
   departure 1. Five were repeated, and the sixth, of the pair table's slower form, was not needed.
10. **The restart check passed at its second attempt.** The first stopped before it read the checkpoint,
    through a fault of the test.

No window, range, band or target was changed after a result was seen, so there is no pair of numbers
before and after to give.

**The brief's drops.** Stage 0's timings on the T4 dropped the 8 nm run, and the L4's brought it back.
No drop is in force.

## What it means

**For MD-2's Mode A.**

- A state point can be rented. One at each of the two concentrations takes 85 compute units for model M
  and 98 for model O, about six sevenths of it at 0.1 mol/kg. Adding the worse model's figure at each, as
  the classes do, gives about 100, which is M's 12.6 and O's 86.4.
- The friction share is not in that. It takes about 280 units for the two concentrations by the worse
  model at each, and about 260 for either model alone. Its longer trajectories contain those of the state
  points.
- It needs 270 ns at 1 mol/kg and 610 ns at 0.1 mol/kg, and the friction share 1,100 and 1,600 ns. The
  plan in [multiscale-bd-md-qc.md](../../multiscale-bd-md-qc.md) assumes 20 to 200 ns.
- Neither force field can stand in for measured bulk data at the 10 % level. Mode A should not replace
  v1's fitted corrections for NaCl. On this salt the two diffusivities miss by 7 to 13 % under model M
  and by 11 to 26 % under model O, and a salt with no data deserves no smaller allowance.
- No model here has both the transport and the permittivity right. TIP4P/2005's permittivity is low by
  construction, and OPC's is right.

**For the engine.** OpenMM did all that was asked of it, except the viscosity. Mode A should not take a
viscosity from `computeStressTensor` until the 19 % is explained on a system whose viscosity is known.

**For the force field.** Of the two, model M's family is the one to carry on with for transport. At a
charged wall it raises a question that this pilot sizes and does not settle, because the two scaled walls
answer different ones:

- **Against the same face charge in scaled sites (W2′)**, whole charges hold 33 % more ionic charge in the
  first two ion layers.
- **Against a wall whose own charges are scaled by 0.75 (W2)**, the compensated share is 44 % higher. The
  ionic charge itself is 1.92 times as large, 15.2 against 7.9 e a face, because W2's face also carries a
  quarter less charge.

The wall here is a lattice of point charges, so this indicates the size of the effect and does not
measure it for a protein's carboxylates.

**For Spike 5b's friction.** Its law takes a friction share of 0.13 at 0.1 M and 0.26 at 1 M from v1's
fits. Model O gives 0.251 ± 0.036 at 1 mol/kg, which agrees, and model M 0.097 ± 0.047, which does not.
The two force fields differ by more than either's error, so molecular dynamics at this cost does not fix
the friction's size. At 1 mol/kg, two standard errors in the marked window span 0.00 to 0.19 for model M
and 0.18 to 0.32 for model O, so model O alone supports a positive friction clearly. The narrower range of
about 0.1 to 0.3 for the two together is that of the window of 5 to 50 ps, which enters no mark. At
0.1 mol/kg neither model resolves the friction from zero in the marked window, and both do in the short
one.

## What this pilot does not show

- **How far the cost model reaches.** The two models need lengths within a factor of 1.3 of each other
  at the same concentration, for the state point, so another salt of small ions at 0.1 to 1 mol/kg
  should cost about the same. That is an inference, and KCl is not run. From 1 to 0.1 mol/kg the length
  doubles, and the larger box makes the cost six to seven times as high. Below 0.1 mol/kg both go on
  growing, and the class there is not known. Nothing above 1 mol/kg, no mixture and no other
  temperature is run.
- **The errors of the 8 nm run** come from one run of 20 ns, so they do not contain a scatter between
  replicas.
- **The wall** is a lattice of point charges at −0.05 C/m² under model M alone. A protein, another
  charge and model O are not run.
- **The viscosity** of a salt solution is not measured, and that of water is not trusted.

## Changes after the independent check

The [check](check.md) confirmed every mark, class and number of the analysis. No analysis was run again
for these changes, and no result file, window, mark or class changed.

- **Misprints in the calibration table:** three densities (1032.7 for 1033.0, 1001.2 for 1001.0 and
  1000.7 for 1001.0 kg/m³), and model O's conductivity at 0.1 mol/kg, 17 % low and not 18 %.
- **The executor:** the two losses are given as observed, in place of "19 to 37 minutes". The second
  session, its five scheduled tasks and its missing log are named.
- **Model M's class:** how its two failing marks depend on the length of the blocks.
- **The wall:** the range at which the class turns, the raw profile's earlier peak, and the binding as an
  inference. The advice no longer sets W2's scaling beside the figure against W2′, and "Mode B must not"
  became what one lattice wall shows.
- **The friction:** the ranges at two standard errors in the marked window.
- **The dilute box:** the reason why the box correction is not the likely cause.
- **The cost:** what "about 100 compute units" adds up, the friction share's units, and where the speeds
  come from.
- **The departures:** numbers 8 to 10.
