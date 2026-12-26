# Spike 3 — the open pore's fields against explicit blocked-pore solves, for BD-1: report

**Status:** complete, 22 December 2026, on the branch `claude/spike-3-open-pore-route`. It answers
[brief.md](brief.md) and is to be checked independently before `00-overview.md` links it. Planning
only, not normative requirements: `SPECIFICATION.md` always governs. The result is provisional until
Phase 11 validates the reference's forces (`VAL-12` to `VAL-14`): it says where the cheap routes
depart from nanopnp's own model, and not where either departs from an experiment.

## In brief

| Route | Crossover | The plan takes |
|---|---|---|
| O1, the drift route to the force | 0.2 to 0.3 | 0.2 |
| O2, the reciprocal route to the force | 0.2 to 0.3 | 0.2 |
| C1, the excluded section, for the current | none to 0.1 | none |
| C2, 3/2 times C1 | none to 0.1 | none |

- **The force.** Both routes hold at the ratios 0.1 and 0.2 and fail at 0.5 and 0.7. At 0.3 one
  measure of the ten decides: at +100 mV with −4 e the landscapes lie 0.511 `kT` (O1) and
  0.525 `kT` (O2) from the reference's, against a mark of 0.5 `kT`. On the brief's rule BD-1's open
  route therefore serves small analytes alone, and its plan rests on blocked-pore tables.
  ([Qualified below](#after-the-independent-check), point 1.)
- **What fails is the charge's part.** The flow's part is right within 0.034 `kT` up to the ratio 0.3
  and within 0.20 `kT` at 0.5. Henry's mobility times the confined drag makes the charge's part
  6 to 10 % too large up to 0.3, 20 % at 0.5 and 40 % at 0.7. (These are errors of the step;
  [point 3 below](#after-the-independent-check) gives them by position.)
- **The trends survive.** Every sign and every order that L2 reads holds, for both routes, at all
  five ratios. Their sizes do not: a trend with charge comes out 6 to 14 % too large up to the ratio
  0.3, 20 % at 0.5 and 41 % at 0.7.
- **The current fails at the small ratios, not the large ones.** A charged sphere changes the
  current in a way that no excluded volume describes: at the ratio 0.1 it *raises* the current on one
  side of the membrane and lowers it on the other. C2 holds for the uncharged sphere, solved at
  +50 mV alone, at every ratio, and in every condition at 0.7.
- **The limit is not the ratio alone.** The force routes' error grows in proportion to the bias and at
  least in proportion to the charge, so the crossover of 0.2 belongs to the biases and charges tested.
  (And to this pore and salt: [point 2 below](#after-the-independent-check).)

## The evidence that the routes came first

| Commit | Time, UTC | What it holds |
|---|---|---|
| `502a4e5` | 18:26:26 | The case, the routes, the marks and the comparison script |
| `c603614` | 18:26:44 | The shells of `NUM-28`'s extension |
| `cd66ea7` | 18:54:08 | The pilot |
| `c6d4b95` | 19:17:25 | The checks' output and every number of every route |
| — | 19:25:13 | The first solve of the reference starts |
| `2dd7b0b` | 21:16:20 | The reference, alone |
| — | 21:16:23 | `compare.py` runs, once |
| `f25d21e` | 21:16:36 | The marks, the verdict and the figures |

`open_pore_routes.py`, `routes.py`, `marks.py` and `compare.py` have not changed since `502a4e5`. No
route was changed after its comparison was seen, and nothing was fitted to the reference. Three
things were seen before the comparison: the reviewer's probes that the brief describes, which also
suggested the factor of C2; the pilot's forces; and the drags and transfer errors of the routes'
table. A separate script, not committed, recomputed L1, L2, L3 and all sixteen crossovers from the
two tables without `marks.py` or `compare.py`, and agrees with `verdict.json` in every state.

## The pilot

The mesh has a largest element of 3 nm, 0.12 nm at the pore's wall and 0.03 nm at the sphere.

| Requirement of the brief | Limit | Found |
|---|---|---|
| Domain and surface routes, widest difference over the pilot's points | 0.1 pN | 0.032 pN |
| Landscape at 0.5, −4 e, +50 mV, largest change when every size is halved | 0.1 `kT` | 0.0046 `kT` |
| Force when every size is halved, at 0.7 / 0.2 / 0.1 | 0.03 pN | 0.0020 / 0.00004 / 0.0002 pN |
| Blockade when every size is halved, largest of the three points | 0.001 | 0.000063 |
| Force when the reservoir is doubled, at 0.7 / 0.2 / 0.1 | 2 % | 1.32 / 1.54 / 1.57 % |

The open pore's current at +50 mV is 443.18 pA, 443.28 pA on the halved mesh and 436.15 pA in the
doubled reservoir. The shells, in nm outside the sphere, are 0.25 to 2.0 at the ratios 0.1 to 0.3,
0.25 to 1.6 at 0.5 and 0.26 to 1.05 at 0.7. Three shells were tried at each of ten poses, and all
extracted the force (`results/pilot-shells.csv`).

**A first pilot was discarded.** It had 0.06 nm at the sphere, and its first stage left the domain
and surface routes 0.093 pN apart at the ratio 0.1 and z = +6.5 nm. The surface route does not use
the shell, so no shell could repair it, and the sphere's mesh was refined instead.

## The checks

All pass (`results/checks.json`).

- **Drag in a closed tube.** At the ratios 0.3 and 0.5 it is 2.370 and 5.947 times `6πηa`, against the
  brief's 2.37 and 5.95. The primary source read is [Haberman and Sayre (1958)][hs], Table 1, "Exact
  Theory", page 24, which gives 2.371 and 5.970: the unit solve lies 0.06 % and 0.39 % below them. At
  0.1, 0.2 and 0.7 it gives 1.262, 1.679 and 24.67 against 1.263, 1.680 and 24.955. The scan was read
  by eye.
- **Reciprocal force.** At the ratio 0.3, at the centre, at +50 mV with −4 e, `∫ f·û dV` returns
  1.52555 pN against an `F^hd` of 1.52565 pN, 0.007 % apart.
- **Henry's function.** `f` is 1.0000 at `κa` of 0.01 and 1.4963 at 1,000, and `2f/3` is 0.676, 0.711
  and 0.885 at 0.50, 2.08 and 16.47.
- **Transfer.** Over all 360 rows, carrying the open pore's fields loses at most 0.0009 % of the flow
  rate and 0.019 % of the lumen's potential drop, against 0.5 %.
- **The marks** return the expected state on fourteen made-up cases.
- **Resolution of the routes**, beyond the brief: halving every size moves each part of a route by
  less than 0.15 % at four poses.

## The reference

All 360 blocked solves and the three open ones converged, none aborted, and every force was
extracted with its first shell. The domain and surface routes agree within 0.045 pN at every point.
The eighteen solves shared with the pilot return the same forces. Every ratio is judged, and no
ratio holds L1 untested when all conditions are read together.

## L1 and the landscapes

Energies are in `kT`. *Mark* is L1's, and the columns O1 and O2 give each route's largest difference
from the reference's landscape. An entry without a word holds. The last two columns give the largest
difference in force.

| Ratio | Condition | Largest size | Mark | O1 | O2 | Step | O1 step | O2 step | O1 `ΔF`, pN | O2 `ΔF`, pN |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.1 | +50 mV, 0 e | 0.85 | 0.50 | 0.000 | 0.000 | −0.85 | −0.85 | −0.85 | 0.000 | 0.000 |
| 0.1 | +50 mV, −4 e | 3.79 | 1.00 | 0.383 | 0.383 | 3.79 | 4.18 | 4.18 | 0.086 | 0.086 |
| 0.1 | +25 mV, −4 e | 1.90 | 0.95 | 0.192 | 0.192 | 1.90 | 2.09 | 2.09 | 0.044 | 0.044 |
| 0.1 | +100 mV, −4 e | 7.60 | 1.00 | 0.761 | 0.762 | 7.60 | 8.36 | 8.36 | 0.171 | 0.171 |
| 0.2 | +50 mV, 0 e | 2.00 | 1.00 | 0.007 | 0.005 | −2.00 | −2.01 | −2.01 | 0.004 | 0.003 |
| 0.2 | +50 mV, −4 e | 1.96 | 0.98 | 0.213 | 0.216 | 1.96 | 2.17 | 2.17 | 0.062 | 0.063 |
| 0.2 | +50 mV, −8 e | 5.62 | 1.00 | 0.735 | 0.738 | 5.62 | 6.36 | 6.36 | 0.183 | 0.185 |
| 0.2 | +25 mV, −4 e | 0.98 | 0.50 | 0.107 | 0.108 | 0.98 | 1.08 | 1.09 | 0.035 | 0.036 |
| 0.2 | +100 mV, −4 e | 3.93 | 1.00 | 0.425 | 0.429 | 3.93 | 4.36 | 4.36 | 0.121 | 0.123 |
| 0.3 | +50 mV, 0 e | 3.58 | 1.00 | 0.033 | 0.025 | −3.58 | −3.61 | −3.61 | 0.019 | 0.012 |
| 0.3 | +50 mV, −4 e | 0.28 | 0.50 | 0.254 | 0.261 | 0.09 | 0.34 | 0.35 | 0.086 | 0.091 |
| 0.3 | +50 mV, −8 e | 3.65 | 1.00 | 0.640 | 0.648 | 3.65 | 4.29 | 4.30 | 0.197 | 0.202 |
| 0.3 | +25 mV, −4 e | 0.15 | 0.50 | 0.127 | 0.131 | 0.04 | 0.17 | 0.17 | 0.051 | 0.053 |
| 0.3 | +100 mV, −4 e | 0.61 | 0.50 | 0.511 **undecided** | 0.525 **undecided** | 0.20 | 0.71 | 0.72 | 0.169 | 0.179 |
| 0.5 | +50 mV, 0 e | 8.73 | 1.00 | 0.204 | 0.109 | −8.73 | −8.93 | −8.84 | 0.121 | 0.074 |
| 0.5 | +50 mV, −4 e | 5.19 | 1.00 | 0.503 | 0.585 | −5.19 | −4.69 | −4.61 | 0.197 | 0.239 |
| 0.5 | +50 mV, −8 e | 1.67 | 0.84 | 1.225 **fails** | 1.307 **fails** | −1.67 | −0.45 | −0.37 | 0.444 | 0.485 |
| 0.5 | +25 mV, −4 e | 2.60 | 1.00 | 0.250 | 0.291 | −2.60 | −2.35 | −2.31 | 0.125 | 0.145 |
| 0.5 | +100 mV, −4 e | 10.35 | 1.00 | 1.036 **undecided** | 1.190 **fails** | −10.35 | −9.31 | −9.16 | 0.396 | 0.481 |
| 0.7 | +50 mV, 0 e | 18.84 | 1.00 | 0.618 | 0.603 | −18.84 | −19.40 | −18.25 | 0.482 | 0.356 |
| 0.7 | +50 mV, −4 e | 15.04 | 1.00 | 0.978 **undecided** | 2.127 **fails** | −15.04 | −14.06 | −12.91 | 0.536 | 0.866 |
| 0.7 | +50 mV, −8 e | 11.25 | 1.00 | 2.546 **fails** | 3.695 **fails** | −11.25 | −8.71 | −7.56 | 1.141 | 1.471 |
| 0.7 | +25 mV, −4 e | 7.52 | 1.00 | 0.482 | 1.059 **undecided** | −7.52 | −7.04 | −6.46 | 0.387 | 0.540 |
| 0.7 | +100 mV, −4 e | 30.05 | 1.00 | 2.070 **fails** | 4.332 **fails** | −30.05 | −27.98 | −25.72 | 1.032 | 1.714 |

![Energy landscapes of the reference and of both force routes](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-3-open-pore-route/results/landscapes.png)

Wherever the sphere is charged, the largest difference stands at the far end, +14 nm, because the
error accumulates along the pore. At the ratios 0.1 and 0.2 the error in the force has one sign at all
fifteen positions. From 0.3 up it changes sign, mostly on the near side of the lumen's centre, and the
rest outweighs that. The largest difference is also proportional to the bias: at the ratio 0.2 with
−4 e it is 0.107, 0.213 and 0.425 `kT` at +25, +50 and +100 mV for O1.

**The measure at 0.3.** It is undecided because it lies within the brief's band of 0.1 `kT`. The
pilot's own landscape moved by 0.005 `kT` on halving, so the mesh explains little of that band, and
both routes stand above the mark, O1 by 0.011 `kT`. The landscape there is almost flat, 0.61 `kT` at
most, because the flow's part and the charge's nearly cancel, and that is what sets the mark at its
floor of 0.5 `kT`. ([Point 1 and the smaller points below](#after-the-independent-check).)

## L2 and the trends

Every reading holds for both routes: 8 at the ratio 0.1, 11 at 0.2, 5 at 0.3, 11 at 0.5 and 11 at 0.7
(`results/marks-steps.csv`). At 0.3 only 5 are read because the three steps with −4 e lie within
0.2 `kT` of zero in the reference.

L2 does not see two things.

- **The sizes of the trends are off.** The difference between the steps at two charges is 6 to 14 % too
  large up to the ratio 0.3, 20 % at 0.5 and 41 % at 0.7. It is the same for both routes, because they
  share the charge's part. The difference between the steps at two biases is 10 to 11 % too large at 0.1
  and 0.2; at 0.5 and 0.7 it is too small, by 7 to 10 % for O1 and by 11 to 15 % for O2.
- **A force can have the wrong sign where the step has the right one.** At the ratio 0.5 with −8 e the
  force at the centre is −0.29 pN by O1 against +0.08 pN.

## L3 and the current

Blockades are in per cent of the open pore's current. The counts are over the conditions and the
positions at which the whole sphere lies in the lumen.

| Route | Ratio | Hold, undecided, fail | Worst difference against its mark, % | Where | Reference, % | Route, % |
|---|---|---|---|---|---|---|
| C1 | 0.1 | 23, 5, 0 | 0.46 against 0.40 | +100 mV, −4 e, z = +5.5 nm | 0.49 | 0.03 |
| C1 | 0.2 | 21, 9, 5 | 0.71 against 0.40 | +100 mV, −4 e, z = +4 nm | 0.96 | 0.25 |
| C1 | 0.3 | 3, 6, 16 | 1.10 against 0.40 | +50 mV, −8 e, z = +4 nm | 1.99 | 0.89 |
| C1 | 0.5 | 1, 0, 24 | 2.90 against 1.50 | +50 mV, −8 e, z = +2 nm | 7.51 | 4.60 |
| C1 | 0.7 | 0, 0, 15 | 6.45 against 4.31 | +50 mV, −8 e, z = +2 nm | 21.56 | 15.11 |
| C2 | 0.1 | 24, 4, 0 | 0.47 against 0.40 | +100 mV, −4 e, z = −5.5 nm | −0.42 | 0.05 |
| C2 | 0.2 | 24, 7, 4 | 0.58 against 0.40 | +100 mV, −4 e, z = +4 nm | 0.96 | 0.38 |
| C2 | 0.3 | 15, 6, 4 | 0.66 against 0.40 | +50 mV, −8 e, z = +4 nm | 1.99 | 1.33 |
| C2 | 0.5 | 24, 1, 0 | 1.14 against 1.12 | +100 mV, −4 e, z = −4 nm | 5.61 | 6.75 |
| C2 | 0.7 | 15, 0, 0 | 1.46 against 3.92 | +100 mV, −4 e, z = −2 nm | 19.62 | 21.08 |

The same marks by condition, each entry the worst state over the positions. This reading was made
after the comparison and does not enter the verdict.

| Route | Ratio | +50 mV, 0 e | +50 mV, −4 e | +50 mV, −8 e | +25 mV, −4 e | +100 mV, −4 e |
|---|---|---|---|---|---|---|
| C1 | 0.1 | holds | holds | left out | holds | undecided |
| C1 | 0.2 | holds | undecided | fails | undecided | fails |
| C1 | 0.3 | fails | fails | fails | fails | fails |
| C1 | 0.5 | fails | fails | fails | fails | fails |
| C1 | 0.7 | fails | fails | fails | fails | fails |
| C2 | 0.1 | holds | holds | left out | holds | undecided |
| C2 | 0.2 | holds | undecided | fails | holds | fails |
| C2 | 0.3 | holds | undecided | fails | undecided | fails |
| C2 | 0.5 | holds | holds | holds | holds | undecided |
| C2 | 0.7 | holds | holds | holds | holds | holds |

![Current blockade of the reference and of both current routes](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-3-open-pore-route/results/blockades.png)

- **C2 is right about the volume.** For the uncharged sphere at the centre it gives 0.046, 0.38, 1.33,
  6.75 and 21.1 % against 0.052, 0.42, 1.41, 6.74 and 20.5 %. C1 gives 0.60 to 0.68 of the reference
  up to the ratio 0.5 and 0.74 at 0.7. The factor 3/2 was suggested by the reviewer's probes at the
  centre, so its agreement there is not independent evidence.
- **Neither route knows the sphere's charge.** The charge adds a part that is odd in the position
  ([and an even one, point 4 below](#after-the-independent-check)). It is half the difference between
  the blockades at +6.5 and −6.5 nm, in per cent:

| Ratio | +50 mV, 0 e | +25 mV, −4 e | +50 mV, −4 e | +100 mV, −4 e | +50 mV, −8 e |
|---|---|---|---|---|---|
| 0.1 | 0.00 | 0.11 | 0.21 | 0.42 | left out |
| 0.2 | 0.01 | 0.12 | 0.24 | 0.47 | 0.45 |
| 0.3 | 0.02 | 0.13 | 0.26 | 0.52 | 0.50 |
| 0.5 | 0.08 | 0.18 | 0.36 | 0.71 | 0.63 |
| 0.7 | 0.34 | 0.33 | 0.67 | 1.33 | 1.00 |

  Up to the ratio 0.3 this part is proportional to the bias and nearly so to the charge, and it
  hardly depends on the sphere's size. It therefore exceeds the volume's part at the ratio 0.1, about
  equals it at 0.2 and +100 mV, and is a correction at 0.5 and 0.7, where the uncharged sphere shows
  an odd part of its own. A likely cause, not tested here, is that the sphere's double layer is selective for
  cations and polarises the salt on its two sides under bias.
- **The upper end of 0.1 says little.** At the ratio 0.1 the reference's blockade never exceeds 0.49 %,
  and L3's floor is 0.4 % with a band of 0.1 %. A route that predicts no blockade at all would also be
  undecided there.

**The mouths and the reservoirs.** L3 leaves these positions out. At +50 mV, in per cent, with the
uncharged sphere:

| Ratio | Source | −14 | −10 | −7.5 | −6.5 | +6.5 | +7.5 | +10 | +14 |
|---|---|---|---|---|---|---|---|---|---|
| 0.1 | reference | 0.00 | 0.01 | 0.02 | 0.03 | 0.04 | 0.02 | 0.01 | 0.00 |
|  | C1 | 0.00 | 0.00 | 0.00 | 0.02 | 0.02 | 0.00 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 0.00 | 0.02 | 0.02 | 0.00 | 0.00 | 0.00 |
| 0.2 | reference | 0.00 | 0.06 | 0.18 | 0.25 | 0.27 | 0.18 | 0.06 | 0.01 |
|  | C1 | 0.00 | 0.00 | 0.00 | 0.13 | 0.13 | 0.00 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 0.00 | 0.19 | 0.19 | 0.00 | 0.00 | 0.00 |
| 0.3 | reference | 0.02 | 0.18 | 0.60 | 0.84 | 0.88 | 0.61 | 0.18 | 0.02 |
|  | C1 | 0.00 | 0.00 | 0.04 | 0.45 | 0.45 | 0.04 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 0.06 | 0.67 | 0.67 | 0.06 | 0.00 | 0.00 |
| 0.5 | reference | 0.12 | 0.88 | 2.92 | 4.09 | 4.25 | 2.98 | 0.85 | 0.11 |
|  | C1 | 0.00 | 0.00 | 0.84 | 2.36 | 2.36 | 0.84 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 1.26 | 3.49 | 3.49 | 1.26 | 0.00 | 0.00 |
| 0.7 | reference | 0.36 | 2.72 | 9.25 | 12.93 | 13.61 | 9.55 | 2.66 | 0.34 |
|  | C1 | 0.00 | 0.00 | 4.11 | 8.17 | 8.17 | 4.11 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 6.03 | 11.78 | 11.78 | 6.03 | 0.00 | 0.00 |

And with −4 e:

| Ratio | Source | −14 | −10 | −7.5 | −6.5 | +6.5 | +7.5 | +10 | +14 |
|---|---|---|---|---|---|---|---|---|---|
| 0.1 | reference | −0.01 | −0.08 | −0.20 | −0.22 | 0.20 | 0.14 | 0.03 | 0.00 |
|  | C1 | 0.00 | 0.00 | 0.00 | 0.02 | 0.02 | 0.00 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 0.00 | 0.02 | 0.02 | 0.00 | 0.00 | 0.00 |
| 0.2 | reference | −0.01 | −0.03 | −0.01 | 0.04 | 0.52 | 0.36 | 0.11 | 0.01 |
|  | C1 | 0.00 | 0.00 | 0.00 | 0.13 | 0.13 | 0.00 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 0.00 | 0.19 | 0.19 | 0.00 | 0.00 | 0.00 |
| 0.3 | reference | 0.01 | 0.10 | 0.42 | 0.66 | 1.18 | 0.83 | 0.24 | 0.03 |
|  | C1 | 0.00 | 0.00 | 0.04 | 0.45 | 0.45 | 0.04 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 0.06 | 0.67 | 0.67 | 0.06 | 0.00 | 0.00 |
| 0.5 | reference | 0.10 | 0.79 | 2.77 | 3.95 | 4.66 | 3.28 | 0.94 | 0.13 |
|  | C1 | 0.00 | 0.00 | 0.84 | 2.36 | 2.36 | 0.84 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 1.26 | 3.49 | 3.49 | 1.26 | 0.00 | 0.00 |
| 0.7 | reference | 0.35 | 2.64 | 9.13 | 12.85 | 14.19 | 9.99 | 2.78 | 0.35 |
|  | C1 | 0.00 | 0.00 | 4.11 | 8.17 | 8.17 | 4.11 | 0.00 | 0.00 |
|  | C2 | 0.00 | 0.00 | 6.03 | 11.78 | 11.78 | 6.03 | 0.00 | 0.00 |

C1 and C2 count only the part of the sphere inside the lumen, so they give nothing at 10 nm, where
the reference still shows 2.7 % at the ratio 0.7 and 0.9 % at 0.5. At a mouth, ±6.5 nm, C2 gives 0.76
to 0.91 of the reference for the uncharged sphere from the ratio 0.3 up, and 0.71 to 0.75 of it at 0.2.
The other conditions are in `results/mouths.csv`.

## The flow's part and the charge's part

All at +50 mV, energies in `kT`. The flow's part is the uncharged sphere's force:

| Ratio | Step | O1 | O2 | O1 apart, kT | O2 apart, kT | O1 apart, pN | O2 apart, pN |
|---|---|---|---|---|---|---|---|
| 0.1 | −0.85 | −0.85 | −0.85 | 0.000 | 0.000 | 0.000 | 0.000 |
| 0.2 | −2.00 | −2.01 | −2.01 | 0.007 | 0.005 | 0.004 | 0.003 |
| 0.3 | −3.58 | −3.61 | −3.61 | 0.033 | 0.025 | 0.019 | 0.012 |
| 0.5 | −8.73 | −8.93 | −8.84 | 0.204 | 0.109 | 0.121 | 0.074 |
| 0.7 | −18.84 | −19.40 | −18.25 | 0.618 | 0.603 | 0.482 | 0.356 |

The charge's part is the difference from it. The diagnostic takes `q Ē_z` plus the lone sphere's
cloud weighted with `û`:

| Ratio | Charge | Step | O1 and O2 | Diagnostic | O1, O2 apart, kT | Diagnostic apart, kT | O1, O2 apart, pN | Diagnostic apart, pN |
|---|---|---|---|---|---|---|---|---|
| 0.1 | −4 e | 4.65 | 5.03 (+8.2 %) | 4.59 (−1.2 %) | 0.383 | 0.059 | 0.086 | 0.023 |
| 0.2 | −4 e | 3.96 | 4.18 (+5.6 %) | 3.80 (−4.1 %) | 0.220 | 0.164 | 0.063 | 0.055 |
| 0.2 | −8 e | 7.63 | 8.37 (+9.7 %) | 7.46 (−2.2 %) | 0.742 | 0.180 | 0.184 | 0.075 |
| 0.3 | −4 e | 3.67 | 3.95 (+7.8 %) | 3.38 (−7.8 %) | 0.286 | 0.286 | 0.092 | 0.100 |
| 0.3 | −8 e | 7.23 | 7.90 (+9.3 %) | 6.73 (−7.0 %) | 0.673 | 0.506 | 0.203 | 0.184 |
| 0.5 | −4 e | 3.54 | 4.24 (+19.6 %) | 2.99 (−15.6 %) | 0.695 | 0.554 | 0.241 | 0.247 |
| 0.5 | −8 e | 7.06 | 8.48 (+20.1 %) | 5.98 (−15.4 %) | 1.416 | 1.092 | 0.487 | 0.490 |
| 0.7 | −4 e | 3.81 | 5.34 (+40.4 %) | 2.81 (−26.1 %) | 1.538 | 1.150 | 0.617 | 0.619 |
| 0.7 | −8 e | 7.59 | 10.70 (+40.9 %) | 5.63 (−25.9 %) | 3.106 | 2.286 | 1.245 | 1.238 |

- **The flow's part is not what limits BD-1.** The simple average O1 is as good as the reciprocal
  integral O2: O2 is closer at 0.5 and falls 9 % short of the force at the centre at 0.7.
- **The charge's part is what fails.** The drift route makes it too large and the diagnostic too small
  at every ratio, so in the step the two bracket the reference. The diagnostic's step is within 1.2 %
  at the ratio 0.1, as far off as O1's at 0.3 with −4 e, and 26 % short at 0.7.
- **Reading, not tested.** At the ratio 0.1 the lone sphere's `ζ` is −100 mV, beyond the small
  potentials that Henry's formula assumes, and the diagnostic, which uses the sphere's true cloud,
  removes most of the error. At 0.5 and 0.7 both use the open pore's undisturbed field. The
  insulating sphere crowds the field into the gap beside it, which neither route includes, and the
  diagnostic's growing shortfall is consistent with that.

## The other reported measures

**`γ(z)` over `6πη₀a`.** The values at +z and −z agree within 0.1 % and are averaged here:

| Ratio | 0 | ±2 | ±4 | ±5.5 | ±6.5 | ±7.5 | ±10 | ±14 |
|---|---|---|---|---|---|---|---|---|
| 0.1 | 1.20 | 1.20 | 1.20 | 1.21 | 1.21 | 1.21 | 1.16 | 1.10 |
| 0.2 | 1.43 | 1.43 | 1.44 | 1.45 | 1.46 | 1.45 | 1.32 | 1.18 |
| 0.3 | 1.73 | 1.73 | 1.74 | 1.77 | 1.79 | 1.77 | 1.53 | 1.27 |
| 0.5 | 2.60 | 2.60 | 2.63 | 2.73 | 2.79 | 2.74 | 2.12 | 1.48 |
| 0.7 | 4.25 | 4.24 | 4.23 | 4.40 | 4.53 | 4.41 | 3.09 | 1.78 |

The drag is lower than in the closed tube of the checks, as it should be in a short pore through which
the sphere can push fluid into the open reservoirs.

**`F^em` and `F^hd` apart**, at the centre, in pN, with each route's total. The other positions are in
`results/reference.csv`:

| Ratio | Condition | `F^em` | `F^hd` | `F` | O1 | O2 |
|---|---|---|---|---|---|---|
| 0.1 | +50 mV, 0 e | 0.000 | 0.148 | 0.148 | 0.148 | 0.148 |
| 0.1 | +50 mV, −4 e | −1.461 | 0.544 | −0.917 | −1.002 | −1.002 |
| 0.1 | +25 mV, −4 e | −0.731 | 0.272 | −0.458 | −0.501 | −0.501 |
| 0.1 | +100 mV, −4 e | −2.923 | 1.087 | −1.836 | −2.004 | −2.004 |
| 0.2 | +50 mV, 0 e | 0.000 | 0.354 | 0.354 | 0.355 | 0.355 |
| 0.2 | +50 mV, −4 e | −1.634 | 1.083 | −0.551 | −0.605 | −0.605 |
| 0.2 | +50 mV, −8 e | −2.949 | 1.559 | −1.390 | −1.567 | −1.566 |
| 0.2 | +25 mV, −4 e | −0.817 | 0.542 | −0.275 | −0.302 | −0.302 |
| 0.2 | +100 mV, −4 e | −3.266 | 2.162 | −1.105 | −1.214 | −1.212 |
| 0.3 | +50 mV, 0 e | 0.002 | 0.644 | 0.646 | 0.649 | 0.651 |
| 0.3 | +50 mV, −4 e | −1.713 | 1.526 | −0.188 | −0.261 | −0.259 |
| 0.3 | +50 mV, −8 e | −3.294 | 2.295 | −0.999 | −1.170 | −1.168 |
| 0.3 | +25 mV, −4 e | −0.857 | 0.763 | −0.094 | −0.130 | −0.129 |
| 0.3 | +100 mV, −4 e | −3.424 | 3.045 | −0.379 | −0.528 | −0.523 |
| 0.5 | +50 mV, 0 e | 0.016 | 1.638 | 1.654 | 1.669 | 1.657 |
| 0.5 | +50 mV, −4 e | −1.823 | 2.688 | 0.865 | 0.693 | 0.681 |
| 0.5 | +50 mV, −8 e | −3.625 | 3.705 | 0.080 | −0.285 | −0.297 |
| 0.5 | +25 mV, −4 e | −0.912 | 1.345 | 0.432 | 0.347 | 0.341 |
| 0.5 | +100 mV, −4 e | −3.635 | 5.366 | 1.731 | 1.372 | 1.352 |
| 0.7 | +50 mV, 0 e | 0.108 | 3.770 | 3.878 | 3.902 | 3.541 |
| 0.7 | +50 mV, −4 e | −1.943 | 4.986 | 3.042 | 2.639 | 2.279 |
| 0.7 | +50 mV, −8 e | −3.972 | 6.185 | 2.213 | 1.375 | 1.014 |
| 0.7 | +25 mV, −4 e | −0.974 | 2.494 | 1.520 | 1.321 | 1.140 |
| 0.7 | +100 mV, −4 e | −3.848 | 9.954 | 6.106 | 5.251 | 4.543 |

**Each bias alone:**

| Route | +25 mV | +50 mV | +100 mV |
|---|---|---|---|
| O1 | 0.7 | 0.3 | 0.3 to 0.5 |
| O2 | 0.5 to 0.7 | 0.3 | 0.3 |
| C1 | 0.1 to 0.2 | 0.1 | none to 0.1 |
| C2 | 0.2 to 0.7 | 0.1 | none to 0.1 |

At +25 and +100 mV only the condition with −4 e is judged, so these columns test the charge less than
the one at +50 mV. The rule for flat landscapes was read on the conditions of that bias: 0.2 and 0.3 at
+25 mV and 0.3 at +100 mV then hold L1 untested. That is why +100 mV alone reaches 0.3, while the
same measure leaves 0.3 undecided in the verdict. Were the rule read on all conditions, +100 mV would
give O1 0.2 to 0.5 and O2 0.2 to 0.3, and +25 mV would not change.

## What the result means

**For the multiscale note's guess of 0.3.** The guess is close, and the plan should take 0.2. More
useful than either number is what the error depends on. It sits in the charge's part, 6 to 10 % of it
up to the ratio 0.3, and it accumulates along the pore. L1's ceiling is 1 `kT`, so the ratio at which a
route fails falls as the bias or the charge rises. By extrapolation, O1 at the ratio 0.2 with −8 e
passes 1 `kT` near +70 mV. The brief solved −8 e at +50 mV alone, so a plan that relies on the open
route should state its range in charge and bias as well as in ratio. ([Points 1 to 3
below](#after-the-independent-check).)

**For the decision-log row *BD-1 promises trends, after Phase 11*.** The row stands, and the open route
can serve it more widely than its crossover suggests: signs and orders with bias and charge hold up to
the ratio 0.7. Three limits belong beside it.

- The row argues that a differential quantity cancels much of the error of an absolute one. That holds
  for errors common to both terms, and the open route's is not one: it lies in the response to the
  charge and the bias itself. From −4 e to −8 e the routes overstate the change by 11 to 41 %.
- An error of 0.7 `kT`, the size at the ratio 0.2 with −8 e, is a factor of 2 in a dwell time.
- Bias and analyte charge were varied here. The wall's charge was not, so a trend with pH is untested.

**For BD-1's current trace.** It needs the blocked pore's current at every ratio for a charged analyte
([too strong: see the smaller points below](#after-the-independent-check)).
C2 is a fair stand-in for an uncharged one inside the lumen, and at the ratios 0.5 and 0.7 it stays
within the mark at every point except one, which is 1.137 % of the current off against a mark of
1.123 %. A trace
from C1 or C2 would miss the shape of a small charged analyte's event altogether, a rise on
one side of the centre and a fall on the other. It would also start every event late and end it early,
since both routes vanish outside the mouths.

**For the plan of the open route.** O1 is the simpler and does as well. If a later package wants a
higher crossover, the place to work is the charge's part, and the diagnostic is not by itself the
answer.

## Choices the brief leaves open

| Choice | Reason |
|---|---|
| The sphere's charge density is `q` over the volume of the sphere as meshed | The mesh's chords cut the volume short, and the routes take exactly `q` |
| The Debye length, in `κa` and in the ball's radius, takes the corrections file's permittivity at 0.3 M (74.71, so 0.542 nm) | It is the permittivity the brief gives the mobility |
| The lone sphere's outer boundary is free of traction | There is no flow, and this fixes the pressure's constant |
| Fields are carried by position onto third-order elements of the unit solve's mesh | The transfer then loses less than 0.02 % |
| `ū_z` and `Ē_z` are Gauss quadratures of 48 by 48 points on the open pore's own solution | They need no transfer |
| `γ` is taken from the dissipation of the unit solve | No other boundary does work, so it equals the drag's work and needs no surface traction |
| The unit solve and the blocked solve at a position share one mesh | The sphere's chords are then the same on both sides |
| The routes and the blockade use the open pore on the pilot's mesh | Both sides carry the same discretisation |
| The blockade of C1 and C2 is `ΔR / (V/I + ΔR)` | The added resistance is in series with the whole pore, access regions included |
| Every condition is solved from the start of the default ladder | No solve depends on a neighbour |
| The rule for flat landscapes is applied to each bias's own conditions in the crossovers by bias | They are "taken alone" |

## Departures from the brief

There is none in the case, the routes, the checks or the marks. Two points of procedure ([and a third,
point 5 below](#after-the-independent-check)):

- `just land` committed its own file under `.claude/measures/`, outside the spike's folder. The
  session changed nothing else outside the folder.
- `nanopnp_commit` in the tables, `a89c64aff263`, is the last commit that changed `src/` or `data/`,
  and not the branch's head, which moves with the spike's own files.

## Core-hours

| Stage | Core-hours |
|---|---|
| Reference, 363 solves | 7.32 |
| Pilot, 42 solves | 1.46 |
| Shells | 0.26 |
| Routes | 0.48 |
| Checks | about 1.1, estimated from their wall time |
| Probes and the discarded pilot | about 0.8, estimated |
| **Total** | **about 11.4 of 30** |

## How to repeat it

`pilot.py` and `reference.py` refuse to solve unless each process is held to one thread.
`reference.py` resumes from its log, so give it a new one to solve everything again.

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(git rev-parse --show-toplevel)"
S=docs/plans/sessions/future-directions/spikes/spike-3-open-pore-route
uv run python $S/pilot.py --workers 4 --log /tmp/spike-3/pilot.jsonl
uv run python $S/checks.py --workers 4 --log /tmp/spike-3/checks.jsonl
uv run python $S/routes.py --workers 4 --log /tmp/spike-3/routes.jsonl
uv run python $S/reference.py --workers 4 --log /tmp/spike-3/reference.jsonl
uv run python $S/compare.py
uv run python $S/figures.py
```

`compare.py` and `figures.py` read only `results/` and take seconds. `reference.py` took 1 h 51 min on
four cores.

## After the independent check

*Added on 22 December 2026.* The parent session had the result checked independently, and the record is
`check.md` in this folder on the branch `claude/festive-allen-gqh2w1`. The result stands. This section
states what the report above left out or put too simply. It changes no mark, no crossover and no stored
result. Points 1 and 2 are read from the stored tables. The other numbers were computed again here from
those tables and from the reference's meshes by `after_check.py`, which writes `results/after-check.json`
and `results/gates.csv`. With the variables of *How to repeat it* set:

```bash
uv run python $S/after_check.py
```

**1. The error does not grow steadily with the ratio, and small is not the same as safe.** At +100 mV
with −4 e the largest differences of the landscape, in `kT`, are:

| Ratio | O1 | O2 | Mark |
|---|---|---|---|
| 0.1 | 0.761 | 0.762 | 1.00 |
| 0.2 | 0.425 | 0.429 | 1.00 |
| 0.3 | 0.511 | 0.525 | 0.50 |
| 0.5 | 1.036 | 1.190 | 1.00 |

The error at 0.1 is larger than at 0.2 and at 0.3. The ratio 0.3 is undecided because the reference's
landscape is nearly flat there and its mark is therefore half as large, and not because the error jumps.
The crossover of 0.2 is thus no boundary below which every analyte is safe. By the proportionality to the
bias, O1 at the ratio 0.1 with −4 e passes 1 `kT` near +130 mV, and −8 e was never posed at 0.1.

**2. The crossover belongs to this pore and this salt, and not to the ratio.** The pore, the salt and the
charges in e were fixed, so the ratio changes the sphere's surface potential and `κa` with it
(`results/lone-spheres.csv`):

| Ratio | `ζ` with −4 e, mV | `ζ` with −8 e, mV | `κa` |
|---|---|---|---|
| 0.1 | −100.4 | left out | 0.83 |
| 0.2 | −34.3 | −68.7 | 1.66 |
| 0.3 | −17.6 | −35.2 | 2.49 |
| 0.5 | −7.2 | −14.4 | 4.15 |
| 0.7 | −3.9 | −7.8 | 5.81 |

The error also accumulates along the lumen, so it depends on the pore's length. The crossover of 0.2 holds
for a radius of 4.5 nm, a length of 13 nm, 0.3 M and −0.02 C/m², and for the biases and charges tested. No
run here separates the effect of the ratio from those of `ζ`, `κa` and the length.

**3. The charge's part is further off point by point than in the step.** The figures of 6 to 10 %, 20 % and
40 % are errors of the step, which is an integral over the position. At single positions, at +50 mV and
over both charges, the error of the charge's part is:

| Ratio | Of the step | Smallest, at a position | Largest, at a position |
|---|---|---|---|
| 0.1 | +8 % | +7.5 %, at −5.5 nm | +9.7 %, at +7.5 nm |
| 0.2 | +6 and +10 % | +2.0 %, at −14 nm | +13.1 %, at +6.5 nm |
| 0.3 | +8 and +9 % | +0.1 %, at +14 nm | +15.7 %, at +6.5 nm |
| 0.5 | +20 % | −2.7 %, at −14 nm | +44.9 %, at +6.5 nm |
| 0.7 | +40 and +41 % | −5.8 %, at −14 nm | +190 %, at +6.5 nm |

The worst place is the `cis` mouth, at +6.5 nm, or 1 nm outside it at the ratio 0.1. At the ratio 0.7 with −8 e the
reference's charge's part there is −0.66 pN and the routes' is −1.90 pN. BD-1 moves the analyte by the
force itself, so it needs these figures and not only those of the step.

**4. The charge's blockade has an even part as well as an odd one.** Take the blockade with a charge less
the uncharged sphere's, both at +50 mV, and split it into its even and odd parts in the position. In per
cent of the open current:

| Ratio | Charge | Even, at the centre | Even, at ±6.5 nm | Odd, at ±6.5 nm |
|---|---|---|---|---|
| 0.1 | −4 e | +0.03 | −0.05 | 0.21 |
| 0.2 | −4 e | +0.12 | +0.02 | 0.23 |
| 0.2 | −8 e | +0.08 | −0.06 | 0.44 |
| 0.3 | −4 e | +0.19 | +0.06 | 0.25 |
| 0.3 | −8 e | +0.25 | +0.05 | 0.48 |
| 0.5 | −4 e | +0.27 | +0.14 | 0.28 |
| 0.5 | −8 e | +0.48 | +0.24 | 0.55 |
| 0.7 | −4 e | +0.36 | +0.25 | 0.33 |
| 0.7 | −8 e | +0.68 | +0.48 | 0.67 |

- C2's worst failure at 0.3, with −8 e at +4 nm, is 0.66 %. Of that, 0.47 % is odd and 0.19 % even, so a
  term that is odd alone would not repair it.
- The table of odd parts in *L3 and the current* is that of the whole blockade, and at 0.5 and 0.7 it
  holds the uncharged sphere's own odd part of 0.08 and 0.34 %. The charge's own odd part, given here,
  grows only from 0.21 to 0.33 % between the ratios 0.1 and 0.7 with −4 e.
- The uncharged sphere was solved at +50 mV alone, so this split is not available at the other biases.

**5. Three of the pipeline's gates were skipped, and all pass.** `blocked_pore.solve` calls `run_ladder`
directly. That skips `NUM-34`'s gate on the wall distance, which a run of the pipeline applies before its
ladder, and stage 6's gates on the wall's segments and on negative radii. The report should have said so.
They were run here on the reference's meshes, the open one and all 75 blocked ones, and all 76 pass:

| Gate | Bound | Worst found |
|---|---|---|
| Smallest wall distance over the fluid (`NUM-34`) | −1 × 10⁻³ nm | +2.9 × 10⁻⁶ nm, no negative sample |
| Mean wall segment over its 0.12 nm target | 1.15 | 1.09 |
| Longest wall segment over its target | 2.0 | 1.20 |
| Smallest radius of a vertex | 0 nm | 0 nm |

The pilot's halved meshes and its doubled reservoirs were not gated.

**Three smaller points.**

- **The margin at 0.3 depends on the quadrature.** With the brief's trapezoidal rule the routes stand 0.511
  and 0.525 `kT` from the reference. With a cubic spline through the same fifteen forces they stand 0.499
  and 0.508 `kT` away, so O1 falls just under its mark of 0.5 `kT`. The check quotes 0.502 and 0.510; two
  end conditions tried here, not-a-knot and natural, do not return those values. All of them leave 0.3
  undecided.
- **"At every ratio for a charged analyte" is too strong.** Inside the lumen C2 holds in every condition
  solved at the ratio 0.7, and at 0.5 at every point except one, which is undecided. What stands is that no
  current route has a crossover a plan can use, that both miss the charge's effect where it weighs most,
  at 0.1 to 0.3, and that both miss the blockade outside the mouths at every ratio.
- **`κa` uses the classical Debye length, 0.542 nm, and the model screens over 0.599 nm.** The corrections
  scale the ions' mobility down more than their diffusivity, which weakens the screening. The length was
  found twice, from the corrections' own factors and from the decay of the lone sphere's cloud. With it,
  Henry's `f` falls by 0.3 % at the ratio 0.1 and 1.2 % at 0.7, far less than the error of the charge's
  part.

**What this changes for BD-1.** The open pore gives the flow's part widely: within 0.03 `kT` up to the ratio
0.3 and 0.20 `kT` at 0.5. It gives the charge's part only for weakly charged analytes at low bias. A plan should
bound the open route by the charge, the bias and the pore as well as by the ratio, and check it against
blocked-pore solves for the pore it is used on.

[hs]: https://dome.mit.edu/handle/1721.3/48988
