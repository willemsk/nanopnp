# Spike 2b — two repaired mouth terms for the 1D model, on designs not yet seen: report

**Status:** finished on 23 December 2026 under [brief.md](brief.md), which has not been edited. The
parent session has the result checked independently before [00-overview.md](../../00-overview.md)
links it. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## In brief

| Range | W1, one series for the total current | W2, ion by ion with the spilled cloud | V3, the control |
|---|---|---|---|
| The whole set | **pass**, and outside the ranges | **pass**, and outside the ranges | fail |
| Radii of 1 nm and above | **pass**, and outside the ranges | **fail**, on M4's fourth objective | fail |

Each class is the same against the corrected and the uncorrected reference, so no verdict is
inconclusive. V3 fails on both ranges, so the new set reproduces Spike 2's failure and the passes
are evidence for the repair. The block outside is resolved, and W1 and W2 both hold there.

Three things qualify the passes.

- **W2's pass on the whole set is exactly on M4's limit.** It keeps 18 of the 20 best designs of
  the fourth objective, a mean recall of 0.90 against 0.90. One design fewer would fail it. Above
  1 nm it keeps 9 of 12, which is 0.75.
- **W1 ranks and does not predict.** Its `G` is too high for every one of the 360 designs, by a
  median of 15 % and by up to a factor of 2.1.
- **W1's pass leans on two cells being left out.** At 0.6 M the radii of 4 and 5 nm span fewer than
  five reference errors in `G`/V0 and are not scored. W1's ρ in the 5 nm cell is 0.45, under M1's
  floor of 0.50. That cell spans 3.1 reference errors, below the four at which the brief asks for a
  class both ways.

## The marks

A failed mark is in bold. M1 to M3 give the pooled ρ, the median over scored cells and the lowest
scored cell; the lowest cell counts only for M1. M4 gives the mean recall and the largest regret for
each objective in turn: the largest `G`/V0, `t₊` and `Q`, then the largest `t₊` among designs with
`G` at or above the median. `Q` does not count towards M4. M5 gives the difference in pooled ρ from
the index, with its 95 % interval. [results/scores.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/results/scores.md) holds everything the
scorer printed.

### Against the corrected reference, which gives the verdict

**The whole set** (360 designs, none infeasible; cells scored: 22 of 24 on `G`, 24 on `t₊`, 24 on
`Q`; coverage met)

| Model | M1: `G`/V0 | M2: `t₊` | M3: `Q` | M4: recall, regret | M5: `G`/V0 | M6 | Class |
|---|---|---|---|---|---|---|---|
| Limit | 0.90 / 0.80 / 0.50 | 0.90 / 0.80 | 0.85 / 0.70 | 0.90, 0.05 | +0.03, above zero | 50 ms | |
| W1 | 0.980 / 0.898 / 0.718 | 0.998 / 0.996 / 0.993 | 0.998 / 0.986 / 0.259 | 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 1.00, 0.001 | +0.174 [+0.131, +0.225] | 0.74 ms | pass |
| W2 | 0.991 / 0.952 / 0.854 | 0.997 / 0.993 / 0.989 | 0.998 / 0.986 / 0.259 | 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 0.90, 0.007 | +0.185 [+0.138, +0.240] | 0.80 ms | pass |
| V3 | **0.925 / 0.812 / −0.146** | 0.998 / 0.996 / 0.993 | 0.998 / 0.986 / 0.259 | **1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 0.80, 0.022** | +0.119 [+0.066, +0.178] | 0.40 ms | fail |
| Index | 0.806 / 0.716 / 0.252 | 0.984 / 0.982 / 0.960 | 0.940 / 0.950 / 0.907 | 0.92, 0.000; 1.00, 0.000; 0.99, 0.000; 0.80, 0.022 | — | — | — |
| V0 | undefined | undefined | undefined | 0.35, 0.253; 0.42, 0.027; 0.32, 0.130; 0.27, 0.102 | — | — | — |

**Radii of 1 nm and above** (240 designs, none infeasible; cells scored: 14 of 16 on `G`, 16 on
`t₊`, 16 on `Q`; coverage met)

| Model | M1: `G`/V0 | M2: `t₊` | M3: `Q` | M4: recall, regret | M5: `G`/V0 | M6 | Class |
|---|---|---|---|---|---|---|---|
| Limit | 0.90 / 0.80 / 0.50 | 0.90 / 0.80 | 0.85 / 0.70 | 0.90, 0.05 | +0.03, above zero | 50 ms | |
| W1 | 0.973 / 0.868 / 0.718 | 0.998 / 0.996 / 0.993 | 0.993 / 0.965 / 0.259 | 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 1.00, 0.000 | +0.219 [+0.160, +0.295] | 0.74 ms | pass |
| W2 | 0.992 / 0.948 / 0.854 | 0.997 / 0.993 / 0.989 | 0.993 / 0.965 / 0.259 | **1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 0.75, 0.022** | +0.238 [+0.176, +0.317] | 0.80 ms | fail |
| V3 | **0.826 / 0.568 / −0.146** | 0.998 / 0.996 / 0.993 | 0.993 / 0.965 / 0.259 | **0.92, 0.044; 1.00, 0.000; 1.00, 0.000; 0.75, 0.022** | **+0.073 [−0.014, +0.173]** | 0.40 ms | fail |
| Index | 0.754 / 0.672 / 0.252 | 0.987 / 0.982 / 0.960 | 0.910 / 0.950 / 0.907 | 0.96, 0.000; 1.00, 0.000; 1.00, 0.000; 0.75, 0.022 | — | — | — |
| V0 | undefined | undefined | undefined | 0.40, 0.319; 0.33, 0.098; 0.32, 0.128; 0.22, 0.100 | — | — | — |

V0's ρ is undefined because it gives every design the same `G`/V0 and `t₊`, and no flow. Its recall
is that of a random choice.

### Against the uncorrected reference

M2, M3 and M6 are the same as above to the last digit shown, and so is every class.

| Range | Model | M1: `G`/V0 | M4: recall, regret | M5: `G`/V0 | Class |
|---|---|---|---|---|---|
| Whole set | W1 | 0.980 / 0.898 / 0.718 | 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 1.00, 0.001 | +0.173 [+0.131, +0.223] | pass |
| Whole set | W2 | 0.991 / 0.959 / 0.854 | 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 0.90, 0.007 | +0.184 [+0.137, +0.239] | pass |
| Whole set | V3 | **0.925 / 0.812 / −0.157** | **0.97, 0.000; 1.00, 0.000; 1.00, 0.000; 0.80, 0.021** | +0.118 [+0.064, +0.177] | fail |
| 1 nm and above | W1 | 0.974 / 0.871 / 0.718 | 1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 1.00, 0.000 | +0.218 [+0.159, +0.293] | pass |
| 1 nm and above | W2 | 0.992 / 0.952 / 0.854 | **1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 0.75, 0.022** | +0.236 [+0.174, +0.314] | fail |
| 1 nm and above | V3 | **0.825 / 0.568 / −0.157** | **0.92, 0.054; 1.00, 0.000; 1.00, 0.000; 0.75, 0.022** | **+0.069 [−0.017, +0.169]** | fail |

### Beside the marks

**The fourth objective with a tolerance.** The model admits every design whose `G` is at least 0.8
of its own median, and the reference admits as before. Both terms then lose nothing.

| Range | W1 | W2 | V3 | Index |
|---|---|---|---|---|
| The whole set | 1.00, 0.000 | 1.00, 0.000 | 0.90, 0.006 | 0.90, 0.007 |
| Radii of 1 nm and above | 1.00, 0.000 | 1.00, 0.000 | 0.75, 0.022 | 0.92, 0.009 |

**M3** is met by all three models on both ranges, so an objective on the flow may use the
pre-filter. The three share one `Q`, and it ranks poorly within wide cells at 0.02 M: ρ is 0.46,
0.29 and 0.26 at 2.5, 4 and 5 nm, where the index stays at 0.91.

**The class both ways.** One cell spans between four and six reference errors, 0.6 M and 4 nm on
`G`/V0, at 4.09 (4.21 uncorrected). It is not scored, and no class turns on it.

## The block outside

The block is resolved: both ladders are inside the reference errors, and all 24 designs solved at
each concentration, where the brief asks for 20.

| Ladder at 20 nm and −0.15 C/m² | `G`, limit 1 % | `t₊`, limit 0.005 | `Q`, limit 3 % |
|---|---|---|---|
| 0.06 M, 1.5 nm | 0.16 % | 0.00001 | 0.10 % |
| 0.2 M, 4 nm | 0.06 % | 0.00002 | 0.04 % |

The table gives ρ on `G`/V0, then on `t₊`. The uncorrected reference gives the same numbers.

| Model | 0.06 M | 0.2 M | Holds outside, all four at 0.80 or more |
|---|---|---|---|
| W1 | 0.990, 0.990 | 0.974, 0.998 | yes |
| W2 | 0.983, 0.992 | 0.997, 0.991 | yes |
| V3 | 0.874, 0.990 | 0.817, 0.998 | yes |
| Index | 0.848, 0.958 | 0.887, 0.981 | — |

V3 holds here too, and so would the index. The block shows that the terms do not break down at a
thicker membrane or a stronger charge. It does not separate them from the control.

## The cells

No design is infeasible, so every cell holds all 15 designs, or 12 on `Q`. Every cell is scored on
`t₊`, whose range is at least 68 reference errors, and on `Q`. On `G`/V0 the range is, in reference
errors, with the two unscored cells in brackets:

| c₀ (M) | 0.6 nm | 0.85 nm | 1.5 nm | 2.5 nm | 4 nm | 5 nm |
|---|---|---|---|---|---|---|
| 0.02 | 233 | 214 | 170 | 116 | 67 | 52 |
| 0.06 | 212 | 180 | 134 | 80 | 44 | 33 |
| 0.2 | 157 | 121 | 70 | 36 | 19 | 14 |
| 0.6 | 69 | 45 | 18 | 8 | (4.1) | (3.1) |

![Spearman's rho of the index, V3, W1 and W2 against the 2D reference, in each cell of concentration and radius, for G/V0, the cation transport number and the electro-osmotic flow](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/results/cells.png)

## The errors in value

These enter no mark. The table gives, for ln(model/reference) against the corrected reference, the
median, the 95th percentile of the magnitude and the share of designs too high.
[results/errors.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/results/errors.md) has V0, the extremes and the uncorrected reference.

| Range | Model | `G` | `t₊` | `Q` |
|---|---|---|---|---|
| Whole set | W1 | +0.143, 0.447, 100 % | −0.001, 0.292, 47 % | −0.014, 0.415, 47 % |
| Whole set | W2 | +0.038, 0.286, 88 % | −0.002, 0.337, 42 % | −0.014, 0.415, 47 % |
| Whole set | V3 | +0.012, 0.456, 55 % | −0.001, 0.292, 47 % | −0.014, 0.415, 47 % |
| 1 nm and above | W1 | +0.115, 0.414, 100 % | +0.000, 0.270, 51 % | −0.071, 0.374, 40 % |
| 1 nm and above | W2 | +0.035, 0.133, 85 % | −0.004, 0.206, 43 % | −0.071, 0.374, 40 % |
| 1 nm and above | V3 | −0.012, 0.442, 46 % | +0.000, 0.270, 51 % | −0.071, 0.374, 40 % |
| Block outside | W1 | +0.154, 0.333, 100 % | −0.005, 0.061, 35 % | −0.038, 0.399, 29 % |
| Block outside | W2 | +0.011, 0.115, 52 % | −0.015, 0.100, 27 % | −0.038, 0.399, 29 % |
| Block outside | V3 | −0.151, 0.438, 33 % | −0.005, 0.061, 35 % | −0.038, 0.399, 29 % |

- **W2 predicts `G` best.** It is more than 20 % off for 9 % of the whole set, 2 % of the designs
  above 1 nm and none of the block. W1 is more than 20 % off for 46, 40 and 42 %.
- **W2 is worst in narrow, weakly charged pores at low salt,** as the brief foresaw. Its largest
  error is a factor of 1.68, at 0.02 M, 0.6 nm, 5 nm and −0.02 C/m².
- **On `t₊` the 95th percentile of the absolute error** is 0.046 for W1 and V3 and 0.051 for W2 on
  the whole set.

![G/V0 of V3, W1 and W2 against that of the 2D reference, on logarithmic axes, coloured by concentration](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/results/conductance.png)

## Where W2 loses designs, and how firm the classes are

This section was written after the scores were seen. It enters no mark.

**The designs W2 loses** all carry −0.1 C/m² at 0.02 or 0.06 M, with a `G` only just above the
reference's median. W2 puts them just below its own, so a hard threshold drops them. This is the
mechanism the brief describes from the old designs.

| Range | c₀ (M) | R, L (nm) | `G` over the reference's median | W2's `G` over its own |
|---|---|---|---|---|
| Whole set | 0.02 | 1.5, 8 | 1.137 | 0.994 |
| Whole set | 0.02 | 1.5, 12 | 1.081 | 0.946 |
| Whole set | 0.06 | 1.5, 8 | 1.050 | 0.973 |
| 1 nm and above | 0.02 | 2.5, 5 | 1.061 | 0.933 |
| 1 nm and above | 0.02 | 2.5, 8 | 1.021 | 0.902 |
| 1 nm and above | 0.06 | 2.5, 5 | 1.015 | 0.942 |

**A random error on the reference.** Each value was given an independent error, 150 times
(`recheck.py`, seed 2). The count is of trials that miss no mark of M1, M2, M4 and the 0.03 of M5.

| Error on `G`, on `t₊` | W1, whole set | W1, 1 nm and above | W2, whole set | W2, 1 nm and above | V3, either range |
|---|---|---|---|---|---|
| 0.1 %, 0.0001 | 150 | 150 | 150 | 0 | 0 |
| 0.2 %, 0.0002 | 150 | 150 | 150 | 0 | 0 |
| 0.3 %, 0.0005 | 149 | 149 | 150 | 0 | 0 |
| 1 %, 0.0025 | 70 | 70 | 90 | 0 | 0 |

This spike measured the reference's error in `G` as at most 0.16 % from the mesh, on the two
ladders, and saw it move by at most 0.05 % as the corrected reservoir doubled, on the pilot. At that
size every class holds. At
the brief's nominal 1 % the passes would not be safe. The error then widens the two flat cells at
0.6 M until they count as scored, and W1 falls under M1's floor there. The two failures, W2 above
1 nm and V3, hold at every size.

**Why V3 fails again.** Charging a pore from 0 to −0.1 C/m² raises `G` in 71 of the reference's 72
pores. V3 lowers it in 28 of those, W2 in one and W1 in none. At −0.1 C/m² and 0.02 M, V3 makes the
mouths 1.6 to 2.2 times too resistive, W1 0.7 to 0.9 times and W2 1.0 to 1.15 times
([results/series.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/results/series.md)).

## What it means for Tier B's Level 1

The row of 18 December in [00-overview.md](../../00-overview.md) ships Level 1 before Level 2 and
asks for a spike of the 1D model as a multi-fidelity filter. The order of the levels is not
affected. By the brief's own table:

- **On the whole set, W2 passes:** the pre-filter is planned with W2 for ranking. A constraint on a
  value is filtered with a tolerance drawn from the errors above, or not at all.
- **On radii of 1 nm and above, W1 passes and W2 does not:** the pre-filter may rank with W1, and no
  constraint on a conductance's value is ever filtered on W1.
- **Both passes carry *and outside the ranges*.**

**The two rows name different models for nested ranges,** and the brief does not say which one a
planner should take. That choice is the parent session's and the author's. These are the facts for
it:

- W1 alone passes on both ranges, and its values cannot be used.
- W2 ranks `G` better, pooled and in the median and lowest cells, and predicts it much better. It
  loses designs only at a hard threshold on `G`: those within 14 % of it on the whole set and
  within 6 % above 1 nm.
- With the threshold at 0.8 of the median, which is outside the verdict, W2 keeps every best design
  on both ranges.

**Limits.** The verdict covers uniformly charged straight cylinders in NaCl at +50 mV, within the
design set's ranges. It says nothing about a shaped pore, a charge that varies along the axis,
charged membrane faces or rectification. A shaped-pore comparison remains the condition for more, as
Spike 2's brief had it. For the largest `t₊` alone, the one-line index already loses nothing, as in
Spike 2.

## How it was run

**The code** is that of `a89c64aff263b3370cb12f395cf7300669ee15d0`, the commit of Spike 2's
reference: `git diff a89c64a HEAD -- src data uv.lock` is empty, and the three trees have the same
hashes. The spike ran on `claude/spike-2b-mouth-terms`, cut from `claude/festive-allen-gqh2w1`.
Below, `D` is this folder and `W` a working directory outside the repository. Every command ran from
the repository's root, each solve on one thread. The scripts log to standard error, and the three
files of output hold that text without `uv`'s own lines.

```text
uv run python D/terms.py check                       # results/checks.txt
uv run python D/terms.py evaluate                    # results/rom.csv
uv run python D/reference.py mouths --work W         # results/mouth-checks.txt, before any solve
uv run python D/reference.py pilot --work W
uv run python D/reference.py pilot-report --work W   # results/pilot.csv
uv run python D/reference.py factorial --work W
uv run python D/reference.py block --work W
uv run python D/reference.py ladders --work W        # one at a time, alone on the machine
uv run python D/reference.py mouths --work W         # again, with every mesh
uv run python D/reference.py collect --work W        # results/reference.csv and ladders.csv
uv run python D/score.py 2> D/results/scores.md      # the marks, once
uv run python D/errors.py 2> D/results/errors.md
uv run python D/score.py --series 2> D/results/series.md
uv run python D/score.py --figures
uv run python D/recheck.py                           # results/recheck.txt
```

**The order of the commits is the evidence that nothing was fitted.** `add6eae` holds the models,
their checks, their predictions and the scorer, and precedes every solve. `5d64f88` holds the
complete reference and precedes the one run of the marks. `terms.py`, `designs.py`, `spike2/` and
`results/rom.csv` have not changed since `add6eae`. `score.py` changed once, in `e578973`, before
the factorial ran: the layout of one table.

**The cost was 7.00 core-hours of processor time** against the budget of 12: 3.70 for the factorial,
0.86 for the pilot's doubled reservoirs, 0.59 for the block and 1.85 for the ladders.

**The solves.** All 663 passed their gates, with no deviation in any manifest (`FR-25`). The two
routes to the current agree to 9 × 10⁻⁷. No sweep aborted, so none was repeated with more steps.

### The models' checks

All five pass ([results/checks.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/results/checks.txt)) and were committed with the models.

| Check | Largest departure | Limit |
|---|---|---|
| 1. `rom.py` is the blob of `9e12d25`, and its own 14 checks print Spike 2's lines | none | none |
| 2. Zero wall charge: W1 and W2 return V3's `G`, and W2 V3's `t₊`, on 72 designs and the block's 6 | 2.2 × 10⁻¹⁶ | 10⁻⁹ |
| 3. A flow of bulk salt adds nothing to the current, for three values of `q₁` | 3.3 × 10⁻¹⁶ | 10⁻¹² |
| 4. `f` at an enrichment of 1, 100 and 0.01 | 2.7 × 10⁻⁷ | 10⁻⁵ |
| 4. `f` with the intervals doubled, both ions of all 408 designs | 1.7 × 10⁻⁷ | 10⁻⁴ |
| 5. The 80 numbers [development.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/development.md) prints, on Spike 2's designs | 0 | 0.002 |

W1 and W2 were written from the brief and not from the development script.

### The pilot

Each design was solved again at twice the reservoir, at 0.02 M and −0.1 C/m². The table gives what
the doubling moves. Every limit is met.

| R, L (nm) | `G`, uncorrected | `G`, corrected | `t₊`, corrected | `Q` |
|---|---|---|---|---|
| 0.6, 12 | −0.47 % | +0.027 % | 0.00000 | −0.48 % |
| 2.5, 12 | −1.04 % | +0.002 % | −0.00001 | −0.88 % |
| 5, 5 | −0.32 % | +0.045 % | +0.00005 | −0.24 % |
| 5, 12 | −0.52 % | +0.039 % | +0.00000 | −0.38 % |
| Limit | — | 0.3 % | 0.005 | 3 % |

Over the factorial the correction lowers `G` by a median of 0.36 % and by 2.5 % at most, and by more
than 1 % in 40 designs.

### The mouths' seams

None is faulty, so no thickness was raised ([results/mouth-checks.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/results/mouth-checks.txt)).
The check covered every geometry before any solve, and the seams of all 38 meshes afterwards. The
factorial's 72 geometries are 25 distinct shapes, because the reservoir's rule does not depend on
the concentration from 0.06 M upwards. The check finds the fault in two shapes known to have it.

### A second calculation of the marks

`recheck.py` recomputes M1, M2, M4 and M5's difference with SciPy and imports nothing of `score.py`.
It returns every number and every class above, against both references
([results/recheck.txt](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/results/recheck.txt)). Before the reference was scored, `score.py` was also
run on Spike 2's designs, where it returned that spike's published marks for V3.

## Departures from the brief

None changes a design, a model, a mark or a limit.

1. **Two scripts were added.** `errors.py` gives the errors in value with the share of designs too
   high. The brief asks for that share and does not list it among the six changes it allows in
   `score.py`. `recheck.py` holds the second calculation and the random-error trials.
2. **The analysis of how firm the classes are was written after the scores were seen.** So was the
   run of `score.py --series`. Both are exploratory.
3. **Some warm starts failed.** The brief has each solve warm-start the next. Where a warm start
   fails the positivity gate, nanopnp climbs its ladder from cold and the solve still has to pass
   every gate. That happened in 28 of the 663 solves, 25 of the factorial and 3 of the pilot, and
   also in Spike 2. `results/reference.csv` marks each solve `warm` or `cold`.
4. **The guard on the code's version was corrected during the run.** It read the last commit to
   touch the code, which this shallow clone cuts off, and it now compares contents. No solve was
   affected.

### The lines changed in the copy of `score.py`

[score.diff](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2b-mouth-terms/score.diff) holds every changed line. By the line numbers of the new file:

| The brief's change | Lines |
|---|---|
| The new levels and designs | 23, 92, 94, 438, 445, 447, 452, 455 to 460, 469 to 473, 494, 507, 508, 528, 668, 673 |
| The models' names | 25, 35, 669 to 671 |
| The two references | 44 to 48, 81 to 83, 129 to 131, 677, 679, 681 to 685 |
| The timing of W1 and W2 | 674 |
| The tolerance of 10⁻⁹ | 49, 338, 340, 352, 361, 362 |
| The fourth objective at 0.8, the block's ρ, the class both ways | 20, 50, 160 to 183, 198 to 209, 244 to 262, 325 to 333, 341 to 346, 555 to 654, 691 to 694 |
| The description at the head of the file | 1, 3, 5 |

`reference.py` is not a copy. It is rewritten from Spike 2's for the new sweeps and keeps that
file's reservoir rule, base case and seam check. The files in `spike2/` are the blobs of `9e12d25`.

## Choices the brief leaves open

- **The pilot's four base solves are the factorial's own sweeps,** which have the same mesh and
  reservoir.
- **The block's sweeps at 5 and 12 nm** took the factorial's stored solves as far as −0.1 C/m².
- **The two ladders are sweeps over `mesh-error`'s own mesh sizes** with `mesh_error` among the
  outputs, which gives the command's estimate at each charge, as Spike 2 did for narrow corners.
- **The correction uses V3's bulk conductivities** `κ_i`, at the reservoir's radius as solved.
- **W1's and W2's lumen share** in the binned errors of `scores.md` is `s`, the field's share.
- **Every scoring choice of Spike 2's report** carries over with its `score.py`: ranks at nine
  figures, ties averaged over 1,000 orders, the admission by median read on `G` itself, and the
  index admitting on V0's `G`.
- **Core-hours are processor time.** The push gate's tests shared the machine with some of the
  solves, though never with a ladder.

## After the independent check

**Added on 23 December 2026.** The parent session's independent check is recorded in `check.md` at
`59d6681` on `claude/festive-allen-gqh2w1`. This section answers its findings. It changes no mark,
no class, no result file and none of the text above; where it contradicts that text, this section
governs. It was written from the stored files and took no new reference solve.

**Every class stands as registered. The passes hold at the registered nominal reference error; at
the measured error W1 misses M1's floor and W2 misses M4.** The first table of this report is to be
read with that sentence beside it. At the measured error neither term passes on either range.

All eight findings are accepted. I could repeat all of them from the stored files but two: the
checker's finer mesh in finding 1 and its cold start in finding 8 need solves, and stand on the
checker's evidence.

### The classes with every cell scored

The rule takes the reference's error in two places: a cell is scored from five errors upwards, and a
near-best design lies within one error of the last of the best. The registered errors are 1 % of `G`
and 0.005 of `t₊`. The measured ones are taken as 0.16 % and 0.0002, the second above the largest
change this spike saw, 0.00005. Every cell is scored at 0.16 %.

| Errors in the rule, `G` and `t₊` | W1, whole set | W1, 1 nm and above | W2, whole set | W2, 1 nm and above |
|---|---|---|---|---|
| 1 %, 0.005: registered, gives the verdict | pass | pass | pass | fail, M4 at 0.75 |
| 0.16 %, 0.005: every cell scored | fail, M1 at 0.454 | fail, M1 at 0.454 | pass, M1 at 0.643 | fail, M4 at 0.75 |
| 1 %, 0.0002 | pass, M4 at 0.95 | pass | fail, M4 at 0.85 | fail, M4 at 0.75 |
| 0.16 %, 0.0002: both as measured | fail, M1 at 0.454 | fail, M1 at 0.454 | fail, M4 at 0.85 | fail, M4 at 0.75 |

M1 is the lowest scored cell, against a floor of 0.50, and M4 the fourth objective's mean recall,
against 0.90. The classes are the same against the uncorrected reference, where W1's lowest cell is
0.479 and W2's 0.657. V3 fails in every row. `score.py` and `recheck.py` give the same table with
the two errors replaced in memory; for `recheck.py`, run in this folder:

```python
import recheck
from statistics import median

recheck._error = lambda kind, values: 0.0002 if kind == "t" else 0.0016 * median(map(abs, values))
recheck.judge(recheck.rows("factorial", "corrected"), "W1")
```

The rows separate two causes. W1 fails through the error on `G` alone, at 0.627 % or less (0.646 %
against the uncorrected reference). W2 fails on the whole set through the error on `t₊` alone, below
0.0031. Above 1 nm W2 fails at any error.

### The findings, one by one

1. **The passes and the reference's error: accepted.** "At that size every class holds" is wrong as
   a statement about the measured error. The trials added 0.1 to 0.3 % to the reference and left 1 %
   in the scoring rule, so they show only that the *registered* classes do not hang on noise of that
   size. With 0.16 % and 0.0002 both added and in the rule, my own 150 trials pass W1 54 times at
   one seed and 59 at another, where the checker has 47, and W2 never. The class turns on the 5 nm
   cell alone, since W1's 0.561 at 4 nm is above the floor. The 5 nm cell's spread is about 20 times
   the measured error, and the finer mesh leaves ρ where it was, so W1 does fail to rank there.
   - On Spike 2's designs W1 gives ρ of 0.454 and 0.111 at 1 M and 3.5 and 5 nm, as the checker
     found, and 0.375 and 0.111 against that reference corrected.
   - **W2 is under the floor there too at 5 nm, which the check does not say.** Its ρ is 0.636 and
     0.314 in the same two cells, and 0.596 and 0.314 corrected. V3 has 0.407 at 5 nm, so none of
     the three ranks `G`/V0 there. Both cells lie above this spike's 0.6 M and enter none of its
     classes.
2. **W2's recall: accepted.** W2 keeps 17 of the 20 best designs and one near-best design in place
   of an eighteenth, so "18 of the 20 best designs" is wrong and the table of three lost designs is
   right. The near-best one is at 0.02 M, 2.5 nm, 12 nm and −0.06 C/m², with `t₊` of 0.98544, 0.0031
   below the last of the best. W1 loses one of the 20, the best at 0.02 M (1.5 nm, 12 nm,
   −0.1 C/m²), and the same near-best design covers it.
   - W2 loses the design of highest `t₊` at 0.02 and at 0.06 M, on both ranges. The table gives what
     that costs; the largest regret stays at 0.007 and 0.022, as reported.
   - Above 1 nm "9 of 12" needs no correction: no near-best design is counted there.
   - With the threshold at 0.8 of the median both terms keep every one of the best designs, with no
     substitute.

   | Range, model | c₀ (M) | Highest `t₊` | Highest `t₊` kept |
   |---|---|---|---|
   | Whole set, W1 | 0.02 | 0.99876 | 0.99803 |
   | Whole set, W2 | 0.02 | 0.99876 | 0.99637 |
   | Whole set, W2 | 0.06 | 0.99151 | 0.98542 |
   | 1 nm and above, W2 | 0.02 | 0.98852 | 0.97009 |
   | 1 nm and above, W2 | 0.06 | 0.93588 | 0.91863 |

3. **The ladders: accepted.** `ladders.csv` gives `no-order` for three of the six bars,
   `not-asymptotic` for two and `floor` for one, and never `asymptotic`. `mesh-error` then widens
   its estimate by a factor of 3 in place of 1.25, so the 0.16 % is a cautious bar and not an error
   read from an order of convergence. Both ladders are block designs, outside the factorial. The
   brief accepts the block on the size of the bars alone, so the block stays resolved. For the
   factorial's mesh the brief relies on Spike 2's refined pilot, and the checker's finer mesh is the
   only test of it on the new designs.
4. **The share of `Q` too high: accepted.** `errors.py` compares signed values. By magnitude, which
   is what ln(model/reference) measures, the shares are 45 % on the whole set and not 47 %, and 24 %
   above 1 nm and not 40 %. The block's 29 % stands. The three models share these numbers, the
   medians and percentiles are ratios and stand, and `results/errors.md` keeps the signed shares.
5. **When `score.py` changed: accepted.** Four of the factorial's 72 sweeps, the pilot's bases, had
   run between 08:56:34 and 09:07:40 UTC, before `e578973` at 09:20:20, and so had two of the
   pilot's doubled solves. The four hold 20 of the 360 scored designs, and the other 68 sweeps
   started from 09:34:00. The change moved one printed mean from the table to a line below it, and
   no value of the new reference had been scored.
6. **"And outside the ranges": accepted.** The words are the brief's qualifier and each pass keeps
   them. They cover a thickness of 20 nm and a charge of −0.15 C/m² only. The block's
   concentrations, 0.06 and 0.2 M, and its radii, 1.5 to 4 nm, are levels of the factorial. It
   tests neither 0.6 M, where W1 does not rank the widest pores, nor 0.02 M or radii under 1 nm,
   where W2's values are worst.
7. **The clamp: accepted.** `PHY-01` clamps each ion's concentration to 5.3 M before the mean that
   drives the corrections. `spike2/rom.py` applies it at line 302, through nanopnp's
   `average_concentration`, and `terms.py` inherits it by calling `rom.lumen` at lines 69 and 72. It
   acts on the mobilities and the viscosity, and not on the Poisson–Boltzmann profile. The
   concentration at the wall passes 5.3 M in 12 of the factorial's 360 designs and 18 of the block's
   48. Without the clamp `G` moves by at most 0.09 % in the factorial and 0.52 % in the block, both
   for W1. The 2D reference applies the same clamp.
8. **The start: accepted.** My records hold 0.6 M, 0.6 nm, 12 nm and −0.06 C/m² as a warm start
   that solved, so they cannot show the cold failure. They show the opposite case 28 times, a warm
   start that fails the positivity gate and a cold climb that solves. "None infeasible" is thus a
   statement about these sweeps with nanopnp's fallback, and not about the designs alone.

### What changes for Tier B's Level 1

The brief's table still gives the two rows above, because the registered rule gives the verdict.
The statement that W1 "alone passes on both ranges" holds at the registered error only. The
evidence supports these uses, and the author has since chosen between the terms, as recorded below:

- **W1** does not rank `G`/V0 at 0.6 M and 5 nm, nor at 1 M and 3.5 to 5 nm. The designs of the
  first cell differ by 3 % in all, which is the most a wrong order costs there.
- **W2** ranks `G`/V0 at 0.64 or better in every cell of this set, but not at 1 M and 5 nm. It
  predicts `G` far better than W1. It should not carry a hard threshold on a conductance: a filter
  that admits at 0.8 of the median kept every best design here. The brief registered that filter
  outside the verdict, and it is untested on other designs.

### The author's ruling

**On 23 December 2026 the author ruled "W2, tolerant threshold".** The parent session had asked
which 1D term Wave 2 should plan its pre-filter with, and offered W2 with a tolerant threshold, W1
for ranking alone, no pre-filter yet, or one more registered test. `check.md` records the ruling at
`1348501`. It stands beside the registered classes and not in their place: W2 passes on the whole
set and fails at 1 nm and above, as registered.

Wave 2 therefore plans the pre-filter with W2, for ranking and for a value with a stated tolerance,
and puts no hard threshold on a conductance. This section first went on: "Its plan tests that
tolerance on designs not yet seen before the filter is relied on." **That sentence is superseded**
by the terms of the author's second answer, below.

Two facts bear on that test.

- **The level of 0.8 was not found after the scores.** `check.md` says that it was. The approved
  brief fixed it, outside the verdict, at `d45f122`, 11 minutes before this session's first solve.
  This spike's 360 designs are thus already one test of it on designs not seen before. It enters no
  mark, and a further test is still worth its cost, because the level was chosen with Spike 2's
  scores in view.
- **The level is not delicate here.** In steps of 0.05, every level from 0.30 to 0.90 of W2's own
  median keeps all 20 best designs on the whole set and all 12 at 1 nm and above. At 0.95 W2 keeps
  19 and 9. This scan was made after the scores and is exploratory.

**The author reconsidered on the corrected facts and ruled again the same day.** Told that the
question had been wrong about the level of 0.8, the author answered "Reconsider the term". The
parent session put the four choices again with the facts corrected, the classes by the error in the
rule and W2's ρ of 0.314 at 1 M and 5 nm among them. The author again answered **"W2, tolerant
threshold"**, and this second answer, of 23 December 2026, is the ruling. `check.md` records it at
`732218c`, where its error on the level is corrected too. The terms are these:

- The registered classes are unchanged.
- Wave 2 plans the pre-filter with W2, for ranking and for a value with a stated tolerance, and puts
  no hard threshold on a conductance.
- Admission at 0.8 of the median counts as tested once on cylinders not seen before. No separate
  test of the tolerance is carried; the remark above that one is worth its cost was this session's
  and is no part of the ruling.
- The plan records the limits, which are uniformly charged cylinders and concentrations up to 0.6 M,
  and a new check when the filter first meets shaped pores.
