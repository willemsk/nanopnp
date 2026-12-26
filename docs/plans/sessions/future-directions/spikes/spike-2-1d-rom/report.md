# Spike 2 — the 1D reduced-order model's ranking against 2D ePNP-NS: report

**Status:** finished on 23 December 2026 under [brief.md](brief.md), which has not been edited. The
parent session has the result checked independently before [00-overview.md](../../00-overview.md)
links it. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

## In brief

**The verdict is *fail* on both ranges, the whole set and the radii of 1 nm and above.** None of V1,
V2 and V3 reaches a passing class, so under the brief Wave 2 plans Level 1 without the 1D
pre-filter.

V3 comes closest. It ranks `t₊` and `Q` almost perfectly, beats the one-line index on `G`/V0 by a
clear margin, and costs 0.5 ms. It fails for two reasons:

- **It misranks `G`/V0 in wide pores at 0.3 M and below (M1).** Five of its 28 scored cells fall
  under the floor of 0.50, all at radii of 3.5 and 5 nm, and the lowest is 0.09.
- **It leaves good designs out of the objective that sets a floor on `G` (M4).** The mean recall is
  0.76 on the whole set and 0.80 above 1 nm, against a limit of 0.90. The index, V1 and V2 score
  exactly the same.

Both have the same main cause, the access term of an uncharged pore. In a strongly charged pore at
low salt, most of the resistance sits at the two mouths, and V3 makes it up to 2.7 times too large.
The reference is not at fault: all 450 designs solved, coverage is met on both ranges, and the
misranked cells span at least nine reference errors.

*Added on 23 December 2026: the independent check corrects the name of this cause. See
[After the independent check](#after-the-independent-check).*

A one-line rule already does part of the job. `−σ/(c₀R)` ranks `t₊` with a pooled ρ of 0.98, and its
filter loses nothing at any concentration.

## The marks

A failed mark is in bold. M1 to M3 give the pooled ρ, the median over scored cells and the lowest
scored cell; the lowest cell counts only for M1. M4 gives the mean recall and the largest regret for
each objective in turn: the largest `G`/V0, `t₊` and `Q`, then the largest `t₊` among designs with
`G` at or above the median. `Q` does not count towards M4. M5 gives the difference in pooled ρ from
the index, with its 95 % interval.

**The whole set** (450 designs, none infeasible; cells scored: 28 of 30 on `G`, 30 on `t₊`, 30 on
`Q`; coverage met)

| Model | M1: `G`/V0 | M2: `t₊` | M3: `Q` | M4: recall, regret | M5: `G`/V0 | M6 |
|---|---|---|---|---|---|---|
| Limit | 0.90 / 0.80 / 0.50 | 0.90 / 0.80 | 0.85 / 0.70 | 0.90, 0.05 | +0.03, above zero | 50 ms |
| V1 | **0.509 / 0.790 / 0.190** | 0.991 / 0.996 / 0.993 | 0.993 / 0.969 / 0.259 | **0.82, 0.029; 1.00, 0.000; 1.00, 0.000; 0.76, 0.024** | **−0.266 [−0.337, −0.200]** | 0.34 ms |
| V2 | **0.730 / 0.860 / −0.043** | 0.994 / 0.996 / 0.993 | 0.993 / 0.969 / 0.259 | **0.90, 0.000; 1.00, 0.000; 1.00, 0.000; 0.76, 0.024** | **−0.045 [−0.103, +0.013]** | 0.41 ms |
| V3 | **0.938 / 0.864 / 0.093** | 0.996 / 0.996 / 0.993 | 0.997 / 0.993 / 0.294 | **1.00, 0.000; 1.00, 0.000; 1.00, 0.000; 0.76, 0.024** | +0.163 [+0.111, +0.222] | 0.46 ms |
| Index | 0.774 / 0.722 / 0.006 | 0.984 / 0.982 / 0.971 | 0.926 / 0.972 / 0.928 | 0.79, 0.158; 1.00, 0.000; 0.95, 0.000; 0.76, 0.024 | — | — |
| V0 | undefined | undefined | undefined | 0.36, 0.295; 0.41, 0.055; 0.31, 0.161; 0.24, 0.130 | — | — |

**Radii of 1 nm and above** (300 designs, none infeasible; cells scored: 18 of 20 on `G`, 20 on
`t₊`, 20 on `Q`; coverage met)

| Model | M1: `G`/V0 | M2: `t₊` | M3: `Q` | M4: recall, regret | M5: `G`/V0 | M6 |
|---|---|---|---|---|---|---|
| Limit | 0.90 / 0.80 / 0.50 | 0.90 / 0.80 | 0.85 / 0.70 | 0.90, 0.05 | +0.03, above zero | 50 ms |
| V1 | **0.369 / 0.731 / 0.190** | 0.991 / 0.996 / 0.993 | 0.985 / 0.962 / 0.259 | **0.99, 0.000; 1.00, 0.000; 1.00, 0.000; 0.80, 0.011** | **−0.368 [−0.495, −0.246]** | 0.34 ms |
| V2 | **0.727 / 0.679 / −0.043** | 0.995 / 0.996 / 0.993 | 0.985 / 0.962 / 0.259 | **0.99, 0.000; 1.00, 0.000; 1.00, 0.000; 0.80, 0.011** | **−0.009 [−0.100, +0.085]** | 0.41 ms |
| V3 | **0.874 / 0.705 / 0.093** | 0.997 / 0.996 / 0.993 | 0.992 / 0.976 / 0.294 | **0.97, 0.000; 1.00, 0.000; 1.00, 0.000; 0.80, 0.011** | +0.138 [+0.052, +0.224] | 0.46 ms |
| Index | 0.737 / 0.646 / 0.006 | 0.985 / 0.982 / 0.971 | 0.919 / 0.972 / 0.928 | 0.90, 0.045; 1.00, 0.000; 1.00, 0.000; 0.80, 0.011 | — | — |
| V0 | undefined | undefined | undefined | 0.42, 0.355; 0.34, 0.142; 0.31, 0.158; 0.24, 0.138 | — | — |

V0's ρ is undefined because it gives every design the same `G`/V0 and `t₊`, and no flow. Its recall
and regret are those of a random choice among the designs it admits.

Every variant meets M3 on both ranges, but M3 only decides whether flow objectives may use a
pre-filter that has passed. Every variant also costs far less than the Tier B note's 10 ms.

M5's difference on the other two observables, outside the verdict:

| Variant | `t₊`, whole set | `t₊`, 1 nm and above | `Q`, whole set | `Q`, 1 nm and above |
|---|---|---|---|---|
| V1 | +0.007 [+0.005, +0.010] | +0.006 [+0.004, +0.010] | +0.066 [+0.047, +0.091] | +0.066 [+0.041, +0.101] |
| V2 | +0.010 [+0.007, +0.014] | +0.010 [+0.006, +0.016] | +0.066 [+0.047, +0.091] | +0.066 [+0.041, +0.101] |
| V3 | +0.012 [+0.009, +0.016] | +0.012 [+0.009, +0.017] | +0.071 [+0.050, +0.096] | +0.073 [+0.047, +0.109] |

A separate script, written without `score.py` and not committed, reproduced the three variants' M1,
their pooled ρ for M2 and M3, and their fourth objective on both ranges.

## The cells

No design is infeasible, so every cell holds all 15 designs, or 12 on `Q`, where zero charge is left
out. Every cell is scored on `t₊` and on `Q`. On `G`, the two in brackets are not scored, because
their range is under five reference errors. The table gives that range as a multiple of the
reference error.

| `G`/V0, c₀ (M) | 0.5 nm | 0.75 nm | 1 nm | 2 nm | 3.5 nm | 5 nm |
|---|---|---|---|---|---|---|
| 0.01 | 366 | 310 | 274 | 189 | 124 | 90 |
| 0.03 | 336 | 289 | 253 | 159 | 84 | 50 |
| 0.1 | 280 | 235 | 195 | 97 | 44 | 27 |
| 0.3 | 191 | 137 | 95 | 34 | 15 | 9 |
| 1 | 46 | 22 | 14 | 6 | (3) | (2) |

![Spearman's rho of the index, V1, V2 and V3 against the 2D reference, in each cell of concentration and radius, for G/V0, the cation transport number and the electro-osmotic flow](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2-1d-rom/results/cells.png)

V3's ρ on `G`/V0 is 0.85 or more in all 15 cells at radii of 1 nm and below. It falls to between
0.68 and 0.82 at 2 nm, and to between 0.09 and 0.61 at 3.5 and 5 nm. The second range drops the
narrow radii, where V3 does best, so V3 fails by more there. On `Q`, the variants rank poorly within
the wide cells at 0.01 M, where the index stays above 0.9.

![G/V0 of V1, V2 and V3 against that of the 2D reference, on logarithmic axes, coloured by concentration](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-2-1d-rom/results/conductance.png)

## Why V3 fails

At the three charges analysed (−0.1, −0.03 and 0 C/m²), the reference's `1/G` is close to a straight
line in the membrane's thickness: the 4 nm pores lie within 3.6 % of the line through 6 and 12 nm.
Its slope is the lumen's resistance per length and its intercept is the resistance of the two
mouths, so each can be compared with V3's (`score.py --series`). At −0.1 C/m², V3's value over the
reference's is:

| c₀ (M) | 0.5 nm | 0.75 nm | 1 nm | 2 nm | 3.5 nm | 5 nm |
|---|---|---|---|---|---|---|
| 0.01, lumen | 1.22 | 1.32 | 1.36 | 1.86 | 1.57 | 1.14 |
| 0.01, mouths | 2.71 | 2.63 | 2.52 | 2.14 | 1.86 | 1.78 |
| 0.1, lumen | 1.05 | 1.12 | 1.14 | 1.18 | 1.18 | 1.27 |
| 0.1, mouths | 1.43 | 1.42 | 1.39 | 1.32 | 1.36 | 1.38 |
| 1, lumen | 0.98 | 0.98 | 0.99 | 1.02 | 1.04 | 1.06 |
| 1, mouths | 0.75 | 0.88 | 0.98 | 1.04 | 1.01 | 0.99 |

At 0.01 M the mouths hold 90 to 97 % of the reference's resistance at 6 nm, so their error dominates
the model's. At zero charge the lumen agrees within 3 % and the mouths within 16 %, so the fault
comes with the charge.

**How it breaks the ranking.** A strongly charged pore carries almost only its counter-ion. V3
passes that ion through a mouth with bulk conductivity, so charging a wide, short pore *lowers* the
predicted `G`. In the reference, charging a pore from 0 to −0.1 C/m² raises `G` in 83 of the 90
pores. V3 lowers it in 28 of those 83, all at radii of 2 nm and above.

**How it breaks the fourth objective.** V3's recall is 0.60 at 0.01, 0.03 and 0.1 M and 1.00 above,
on the whole set. The best designs it misses all carry −0.1 C/m², with a `G` 3 to 20 % above the
reference's median, or 2 to 3 % above it on the second range. V3 puts them below its own median and
never considers them, and V1, V2 and V0 miss as many. The designs it keeps instead are nearly as
good, which is why the regret stays at 0.024 or less.

The errors follow the same pattern. The table gives V3's median ln(model/reference) and the 95th
percentile of its magnitude, on the whole set, by the lumen's share of V3's own resistance:

| Lumen's share | Designs | `G` | `t₊` | `Q` |
|---|---|---|---|---|
| below 1/3 | 101 | −0.329, 0.897 | −0.000, 0.522 | −0.214, 0.805 |
| 1/3 to 2/3 | 168 | +0.019, 0.298 | +0.000, 0.216 | +0.025, 0.648 |
| 2/3 and above | 181 | +0.028, 0.197 | +0.000, 0.098 | +0.058, 0.440 |
| all | 450 | +0.017, 0.564 | +0.000, 0.326 | +0.004, 0.693 |

Over all designs, V0 gives +0.235, 1.314 on `G` and −0.213, 3.333 on `t₊`. V1 gives +0.333, 0.890 on
`G`, +0.023, 0.260 on `t₊` and +0.402, 1.030 on `Q`. V2 gives +0.080, 0.660, then +0.000, 0.302,
then +0.409, 1.028. `score.py` prints the same table for every model and both ranges.

## What it means for Tier B's Level 1

The row of 18 December in [00-overview.md](../../00-overview.md) ships Level 1 before Level 2 and
asks for a spike of this model as a multi-fidelity filter. The order of the levels is not affected.
The filter is: **this evidence does not support planning it in Wave 2, on either range.**

- **For the largest `t₊` in a cylinder, no 1D model is needed.** The index already keeps every
  near-best design.
- **For the largest `G`/V0 or `Q` alone, V3 filters well**: its recall is at least 0.97 on both
  ranges, with no regret. The failure is in ranking wide pores against one another and in
  constraints on `G`. A design problem usually has such a constraint, so this does not rescue the
  filter.
- **The missing physics is most likely surface conduction at the mouths**, which the access term
  leaves out. The diagnosis points there but does not prove it. A variant with that term would be a
  new model and would need a new brief. This reference set has now been seen, so the test should use
  designs outside it.

## How it was run

The nanopnp commit is `a89c64aff263b3370cb12f395cf7300669ee15d0`, the last on this branch to touch
`src/`, `data/` or `uv.lock`. Below, `D` is this folder and `W` is a working directory outside the
repository that holds the store, the sweeps and the log of core-hours. Every command ran from the
repository's root.

```text
uv run python D/rom.py check                                   # results/rom-checks.txt
uv run python D/rom.py evaluate                                # results/rom.csv
uv run python D/reference.py pilot-base   --phase pilot   --work W
uv run python D/reference.py pilot-checks --phase pilot   --work W
uv run python D/reference.py pilot-report --phase pilot   --work W
uv run python D/reference.py pilot-base   --phase refined --work W
uv run python D/reference.py pilot-checks --phase refined --work W
uv run python D/reference.py pilot-report --phase refined --work W
uv run python D/reference.py factorial --work W
uv run python D/reference.py mouths --work W                   # results/mouth-checks.txt
uv run python D/reference.py collect --work W                  # results/reference.csv
uv run python D/score.py                                       # the marks
uv run python D/score.py --figures                             # the two figures
uv run python D/score.py --series                              # the diagnosis
```

The bootstrap and the tie-breaking orders both use seed 2, and nothing else is random. Each solve
ran on one thread. No manifest lists a deviation (`FR-25`), and `results/reference.csv` gives each
run's manifest hash.

**The order of the commits is the evidence that nothing was fitted.** `d3b38aa` holds the models,
their checks, their predictions and the scorer, and precedes every solve of the factorial. `507fb82`
holds the solved reference, and precedes the first and only run of the marks on it. `rom.py` and
`results/rom.csv` have not changed since `d3b38aa`.

**The cost was 22.1 core-hours of processor time:** 3.5 for the first pilot, 12.8 for the refined
pilot and 5.8 for the factorial.

## The models' checks

All fourteen checks pass, and they were committed with the models (`results/rom-checks.txt`). The
largest departure of each kind is:

| Check | Largest departure | Limit |
|---|---|---|
| Zero wall charge returns V0 under the same properties (V1, V2, and V3 with its factors off) | 4e-16 | 1e-2 |
| Debye–Hückel profile at a wall potential of 0.05 `V_T`, at the variant's own screening length | 3.6e-3 | 1e-2 |
| Helmholtz–Smoluchowski flow at `R` of 1,000 screening lengths | 2.0e-3 | 1e-2 |
| V3 with its factors on at zero charge, against the section's integral of the ion wall factor | 3.2e-5 | 1e-2 |
| V3's flow at the wall's viscosity, against an independent quadrature (added) | 1.3e-3 | 1e-2 |
| The radial grid doubled from 400 intervals (added) | 5.8e-5 | 1e-3 |

## The pilot

The first pilot met every limit on the mesh but missed the 1 % limit on `G` when the reservoir
doubled, at all four corners at 0.01 M. The one refinement the brief allows tripled the reservoir's
radius for the whole set. What a finite reservoir cuts off falls as its inverse radius, so doubling
would have left about 0.98 % and tripling about 0.66 %. The refined pilot found 0.65 % and met every
limit on all twelve designs.

Each entry is `mesh-error`'s bar, then the change when the reservoir doubles. A miss is in bold.

| c₀ (M) | R (nm) | L (nm) | σ (C/m²) | `G`, first (%) | `G`, refined (%) | `t₊`, refined | `Q`, refined (%) |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.5 | 4 | −0.1 | 0.29, **1.36** | 0.27, 0.43 | 0.0000, 0.0000 | 0.34, 0.42 |
| 0.01 | 0.5 | 12 | −0.1 | 0.38, **1.14** | 0.10, 0.51 | 0.0000, 0.0000 | 0.08, 0.48 |
| 0.01 | 5 | 4 | −0.1 | 0.00, **1.13** | 0.02, 0.36 | 0.0000, 0.0003 | 0.02, 0.27 |
| 0.01 | 5 | 12 | −0.1 | 0.04, **1.97** | 0.02, 0.65 | 0.0000, 0.0002 | 0.04, 0.48 |
| 1 | 0.5 | 4 | −0.1 | 0.62, 0.21 | 0.68, 0.07 | 0.0002, 0.0000 | 0.44, 0.07 |
| 1 | 0.5 | 12 | −0.1 | 0.35, 0.10 | 0.24, 0.04 | 0.0000, 0.0000 | 0.20, 0.03 |
| 1 | 5 | 4 | −0.1 | 0.06, 0.47 | 0.03, 0.16 | 0.0004, 0.0001 | 0.29, 0.16 |
| 1 | 5 | 12 | −0.1 | 0.02, 0.48 | 0.04, 0.16 | 0.0001, 0.0001 | 0.05, 0.18 |
| 0.1 | 1 | 6 | −0.01 | 0.23, 0.34 | 0.22, 0.11 | 0.0004, 0.0002 | 0.38, 0.11 |
| 0.1 | 1 | 6 | −0.03 | 0.36, 0.72 | 0.33, 0.24 | 0.0002, 0.0002 | 0.18, 0.20 |
| 0.1 | 2 | 6 | −0.01 | 0.10, 0.46 | 0.10, 0.15 | 0.0001, 0.0002 | 0.16, 0.15 |
| 0.1 | 2 | 6 | −0.03 | 0.12, 0.67 | 0.13, 0.22 | 0.0002, 0.0004 | 0.15, 0.19 |
| Limit | | | | 1 | 1 | 0.005 | 3 |

In the first pilot, `t₊` moved by at most 0.0012 and `Q` by at most 1.45 %. No pilot design aborted,
so none was replaced.

**The factorial** solved all 450 designs. Three sweeps, at a radius of 2 nm, a thickness of 12 nm
and 0.03, 0.1 and 0.3 M, aborted at the concentration positivity gate on the step to −0.1 C/m². They
were repeated with the stepping stones, as the brief says, and every design then solved.

## Departures from the brief

1. **The budget of 16 core-hours was exceeded.** The refined pilot's large meshes cost more than
   estimated. The user approved about 20 core-hours and then 23, both on 22 December 2026, before
   each limit was reached. The spike used 22.1.
2. **The refined element size is `max(4, R_res/40)`, not `max(4, R_res/20)`.** With the tripled
   reservoir, `R_res/20` gives 32 nm elements at the widest pore, and the elements left in the 4 nm
   membrane fail the mesh quality gate. `R_res/30` fails too. Every mesh passes at `R_res/40`.
3. **A first refined run at `R_res/20` was stopped** when that gate failed, before any limit was
   judged. The core-hours count 210 s for it, which is an estimate.
4. **Two of the refined pilot's `mesh-error` ladders ran out of memory** on their finest mesh, which
   needs 5.5 to 6.6 GB, because another solve was running beside them. Each was completed alone from
   its stored members.
5. **The brief's statement about the geometry fault is wrong, as the parent session reported on 22
   December 2026.** The brief says that every solve in which `CylinderPore.name_edges` names a mouth
   an electrode aborts. For some shapes the solve finishes cleanly with a wrong current. At its
   request, `reference.py mouths` rebuilt all 52 distinct geometries and measured the mouths' seams
   on all 102 stored meshes: **none is affected**, while the check does find the fault in two shapes
   known to have it (`results/mouth-checks.txt`).
6. **`score.py --series` was written after the scores were seen.** It explains the failure and
   enters no mark.

## Choices the brief leaves open

- **"Four at the centre" of the pilot** are 0.1 M and 6 nm at radii of 1 and 2 nm, each at −0.01 and
  −0.03 C/m². These are the middle levels and the two middle charges that carry a flow.
- **The doubled reservoir keeps the element size**, so that only the reservoir differs between the
  two solves.
- **The pilot's corners at 0.5 nm** repeat their charge sweep on each of `mesh-error`'s four meshes,
  as the brief asks. Every other pilot design uses the `nanopnp mesh-error` command itself.
- **V1 to V3 share one numerical path:** a finite-volume Newton solve on 400 radial intervals, with
  the viscosity inside the Stokes integral.
- **A cell's range and the near-best band on `G`** are taken on `G`/V0, the quantity ranked. The
  admission by median reads `G` itself.
- **The index states no conductance**, so in the fourth objective it admits designs on V0's `G`.
- **Equal predictions tie.** Values are ranked at nine significant figures, and ties at the filter's
  edge are averaged over 1,000 random orders.
- **Each model's error is binned by its own lumen share** of the resistance.
- **Core-hours are processor time**, because the push gate's tests shared the machine with some of
  the solves.
- **The pilot's values were seen before the factorial ran**, but after the models were committed.

## Limits

- The verdict covers what the brief says it covers: uniformly charged straight cylinders at +50 mV
  in NaCl. It says nothing about shaped pores, a charge that varies along the axis, or
  rectification.
- V3 carries no steric term and no local permittivity.
- The split into lumen and mouths is a diagnosis from three thicknesses. It shows where V3's
  resistance is wrong, but not that a corrected access term would pass.
- No exploratory variant is reported. The access term corrected for surface conduction is due to Lee
  *et al.* (*Nano Letters*, 2012, 10.1021/nl301412b), whose full text the session could not open,
  and the brief asks for a verified primary source.

## After the independent check

**Added on 23 December 2026.** The parent session had this result checked independently, and its
record is `check.md` in this folder on the parent's branch. **The fail stands on both ranges:** the
checker's own models and scorer reproduce every value, mark and class. This section answers the
points the check raised. It changes no mark, no reported number and no earlier result. Its own
numbers come from `after_check.py`, which solves nothing in 2D and writes `results/after-check.txt`.
All of them were found after the reference was scored, so none carries a verdict.

### The cause was misnamed

The report blames "the access term of an uncharged pore". That name is wrong. An uncharged pore's
mouths have a resistance of `1/(2Rκ)`, with `κ` summed over both ions. The brief gives each ion its
own series instead, with `1/(2Rκ_i)`, so a pore that passes Na⁺ alone gets 2.55 times that
resistance at 0.01 M. This ion-by-ion term is the brief's choice, not the session's, and replacing
it removes V3's failure, as the next heading shows. At −0.1 C/m² and 0.01 M, the reference's mouths
are 0.94 to 1.36 times `1/(2Rκ)`, as the checker found.

**The session disagrees that the ion-by-ion term is a fault, for two reasons.**

- **The reference's own reservoirs conduct ion by ion.** When the reservoir doubles, the ion-by-ion
  estimate predicts the change in `G` over the refined pilot's 59 solves with an error of 0.028 % of
  `G`. The estimate from the total current misses by 0.125 %. Where `t₊` is 0.98 or more, the
  measured change is 1.2 times the ion-by-ion estimate at the median, and 3.1 times the other.
- **The agreement with `1/(2Rκ)` is particular to that corner.** The table gives the reference's
  mouths at a radius of 0.5 nm over each term. As the charge falls or the salt rises, they climb
  from the uncharged pore's value to about Na⁺'s own, and at most to 1.3 times it. At 1 M and −0.03
  C/m² this pore no longer passes Na⁺ alone, so that row is left out.

| c₀ (M) | −0.1 C/m²: over `1/(2Rκ)` | −0.1 C/m²: over `1/(2Rκ₊)` | −0.03 C/m²: over `1/(2Rκ)` | −0.03 C/m²: over `1/(2Rκ₊)` |
|---|---|---|---|---|
| 0.01 | 0.94 | 0.37 | 1.96 | 0.77 |
| 0.03 | 1.26 | 0.49 | 2.59 | 1.01 |
| 0.1 | 1.81 | 0.70 | 3.44 | 1.32 |
| 0.3 | 2.55 | 0.96 | 3.40 | 1.29 |

The session's reading is that the ion-by-ion term is right far from the pore, and that the double
layer adds conduction close to the mouths, which no variant includes. At high charge and low salt
that extra conduction happens to offset the factor of 2.55. The checker found Na⁺ at 3 to 29 times
its bulk concentration on the axis at the mouths, which supports this reading but does not prove it.

### One series for the total current

The checker kept V3's lumen and transport number and used one series for the total current, `G =
[L/g + 1/(2Rκ)]⁻¹`, which is the series the brief already uses for the lumen's field. The session's
own code confirms its numbers:

| Range | M1 | M4: recall, regret on objectives 1, 2 and 4 | M5 |
|---|---|---|---|
| The whole set | 0.975 / 0.907 / 0.629 | 1.00, 0.000 on each | +0.201 [+0.158, +0.253] |
| Radii of 1 nm and above | 0.975 / 0.843 / 0.629 | 1.00, 0.000 on each | +0.238 [+0.177, +0.309] |

These numbers would meet every limit. **They cannot carry a verdict**, because the variant is
outside the brief and was tried after the reference was seen. It is the one exploratory variant of
this report, whose *Limits* were written before it.

They do limit what the fail means. The report says that "this evidence does not support planning"
the filter in Wave 2. That applies to the three variants the brief defined. It does not mean that a
1D filter cannot rank cylinders.

The variant ranks better than V3 but predicts worse, so its errors may cancel in the ranking. It
gives too high a `G` for 98 % of the designs, and the median magnitude of its error in ln `G` is
0.112, against V3's 0.044. At 5 nm, 0.01 M and −0.1 C/m² it is 35 to 38 % too high, and at worst it
is 3.3 times too high. A second brief should therefore register this variant beside one that keeps
the ion-by-ion term and adds the double layer's conduction at the mouths, and score both on designs
outside this set.

### The reference's error is not bounded by 1 %

The pilot accepted the reference on twelve designs, and none of them was the worst. "A reference
error of 1 %" is a statement about those twelve, not a bound over the set.

At 0.01 M, a radius of 2 nm, a thickness of 12 nm and −0.1 C/m², the checker solved with a doubled
reservoir and found that `G` moves by −1.40 %, beyond the brief's limit. The session's ion-by-ion
estimate gives −1.39 % for the same design. Over the 450 designs, the estimate gives:

| Compared with | Designs beyond 1 % | Worst change in `G` |
|---|---|---|
| A doubled reservoir, the brief's test | 2 | −1.39 % |
| An infinite reservoir | 35 | −2.75 % |

Both worst cases are the design above. The estimate is low by up to a quarter for the longest,
narrowest pilot pores, so the counts may be slightly low too. The choice to triple the reservoir
relied on the pilot's worst corner, and so missed this design.

No class changes. With all 450 designs corrected to an infinite reservoir, V3's M1 is 0.938 / 0.864
/ 0.093 on the whole set and 0.874 / 0.709 / 0.093 above 1 nm, and M4 still fails on both.

### The two ranges do not fail equally

- **On the whole set**, V3 passes M1's pooled and median limits. It fails M1 on the floor alone,
  through the five cells named above, and it fails M4.
- **Above 1 nm**, V3 fails all three parts of M1, and M4.

### Smaller points

- **M4's admission has a second reading.** The session read "`G` is at least the median" literally,
  on `G` itself. Read on `G`/V0, V3's fourth objective passes on the whole set (0.92, 0.000) and
  fails above 1 nm (0.80, 0.202). No class changes, because V3 fails M1 either way.
- **The refinement was settled in three commits.** `c29c669` prepared a doubled reservoir while the
  first pilot was still running. `0239008` tripled it once the last corner showed 1.97 %. `7bbe5ad`
  halved the element share after a mesh failed its quality gate. They are the one refinement the
  brief allows, because only one refined set was ever judged against the limits. No sweep was solved
  with the doubled rule, and the sweeps at `R_res/20` were stopped before any was judged.
- **The log of core-hours is now in the repository**, as `results/core-hours.jsonl`. Its 162 entries
  sum to 22.1 core-hours, including the one estimated entry of 210 s.
- **Some of the evidence is not in the repository:** the solution fields, meshes, full manifests,
  case files and solver logs. `results/reference.csv` holds each manifest's hash, and `reference.py`
  solves them again. Two statements rest on the session's word: that the user approved the larger
  budget twice, and that the marks were first computed after `507fb82`.
