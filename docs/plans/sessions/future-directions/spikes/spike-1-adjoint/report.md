# Spike 1 — the adjoint gradient for shape and charge: report

**Verdict: feasible. Level 2 may be planned.** A1, C1, S1, G1, N1 and M1 hold, so the last of the
[brief](brief.md)'s five verdicts applies. E1, E2 and K1 hold too, so neither *deposit not carried*
nor *over cost* applies.

An independent check followed. It upholds the verdict and every mark, reads D2 as holding, and
narrows what the result covers (*After the independent check*, at the end).

**One qualifier needs the parent session's eye.** By the first measure I wrote for it, D2 misses one
of its bounds: 1.02 × 10⁻¹⁰ against 10⁻¹⁰, in the transposed pass's identity along `s5`. I read that
as a fault of the measure and not of the chain, for the reasons under *The distance chain on its
own*, and I have therefore not attached *no mollified chain*. A reader who holds the first measure
to the letter should attach it. It changes no class.

One gradient of the current in all eleven parameters costs 0.40 of one Newton solve from a
neighbouring shape. Over the 117 combinations of state, direction and quantity, its worst error
against a central difference is 1.0 × 10⁻⁷.

Every solve ran on 22 and 23 December 2026 on this branch, from `7fc6a30`, on one thread. The
session is the executor the brief names, at `xhigh` effort. The checks ran at `5e6bb89` and were
committed at `ed22f00`, before any mark was measured. The marks ran at `8da668c` and were committed
at `1a87575`. The diagnostics, the controls and the reported measures ran at `8ddd79e`, D2's Taylor
test at `4763c06`. No line of `adjoint.py` or of `chain.py` has changed since the first mark was
seen. `kit.py`, which builds the terms they differentiate, was edited once after the marks, for the
rule control.

## The marks

`score.py` computes each number from the records and writes
[results/marks.json](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-1-adjoint/results/marks.json).

| Mark | What it measures | Number | Bound | Outcome |
|---|---|---|---|---|
| A1 | The adjoint against the tangent, 18 pairs | 2.2 × 10⁻¹² (`I` along `q1`, 1 M) | At most 10⁻¹⁰ | Holds |
| C1 | Charge: the worst gradient error of 63 | 1.0 × 10⁻⁷ (`Q` along `q4`, 0.1 M, +100 mV) | At most 10⁻⁶ | Holds |
| C1 | Charge: combinations that pass the order | 63 of 63, one by the second limb | All | Holds |
| S1 | Shape: the worst gradient error of 54 | 2.7 × 10⁻⁸ (`I`, the combination, 0.1 M, +100 mV) | At most 10⁻⁶ | Holds |
| S1 | Shape: combinations that pass the order | 54 of 54, all by the first limb | All | Holds |
| G1 | Gate failures on S1's meshes | None, at the base and at all 14 steps | None | Holds |
| N1 | The error of `I` along `s1` without the chain | 2.1 × 10⁻² at 0.1 M, 1.9 × 10⁻² at 1 M | At least 10⁻³ | Holds |
| E1 | The change of the carried deposit's charge | 8.1 × 10⁻¹⁶ of an element's own | At most 10⁻¹⁰ | Holds |
| E2 | Shape with a deposit: the worst error of 8 | 2.5 × 10⁻⁸ (`I`, the combination) | As S1 | Holds, all by the first limb |
| M1 | The gradient against nine fresh meshes | 0.16 % (`I` along `s5`) | At most 2 % | Holds |
| K1 | One gradient over one solve | 0.40 on the working mesh, 0.39 on the finer | At most 1 | Holds |

- **The one direction that needs the second limb** is `Q` along `q3` at 1 M, as in the review's
  prototype. Its orders run 1.83, 1.94 and 1.99 before the remainder falls below 100 `φ_J`.
- **G1 was tested at every step and both signs,** which is more than the mark asks. The least SICN
  is 0.680, the least gamma 0.596 and the widest gap between the two current routes 3.4 × 10⁻⁸.
- **The floor `φ_J`** is at most 3.6 × 10⁻¹⁵ of each quantity.

M1's fits, each a least-squares quadratic through nine pores meshed afresh:

| Quantity and parameter | The adjoint's gradient | The fit's slope | Apart | The slope's standard error |
|---|---|---|---|---|
| `I` along `s1` | 110.08 pA/nm | 110.06 pA/nm | 0.019 % | 0.024 % |
| `Q` along `s1` | 1.2508 × 10⁻¹⁸ m³/s per nm | 1.2505 × 10⁻¹⁸ | 0.022 % | 0.023 % |
| `I` along `s5` | −20.13 pA/nm | −20.17 pA/nm | 0.16 % | 0.17 % |
| `Q` along `s5` | −1.0739 × 10⁻¹⁹ m³/s per nm | −1.0725 × 10⁻¹⁹ | 0.13 % | 0.28 % |

Every fresh mesh passes the gates of G1 and the check of its labels. Every standard error is below
0.5 %, so M1 is testable, and each gap is within one standard error.

### The gradient's error in every direction

Each cell gives the errors of `I`, `I_Na` and `Q`.

**C1**

| Direction | 0.1M+100mV | 0.1M-100mV | 1M+100mV |
|---|---|---|---|
| `q1` | 1e-10, 1e-10, 3e-10 | 2e-10, 4e-11, 3e-10 | 7e-10, 1e-10, 6e-12 |
| `q2` | 2e-10, 4e-10, 2e-11 | 1e-10, 2e-10, 1e-9 | 3e-10, 9e-11, 8e-10 |
| `q3` | 7e-11, 2e-10, 8e-11 | 2e-10, 3e-10, 2e-10 | 1e-9, 4e-10, 3e-11 |
| `q4` | 6e-9, 9e-9, 1e-7 | 6e-10, 2e-9, 5e-10 | 7e-9, 5e-9, 2e-10 |
| `q5` | 1e-8, 2e-9, 5e-10 | 3e-10, 9e-10, 8e-10 | 1e-9, 5e-9, 2e-10 |
| `q6` | 4e-8, 3e-9, 5e-9 | 3e-9, 4e-9, 1e-8 | 9e-8, 1e-8, 6e-9 |
| charge combination | 3e-10, 1e-10, 1e-10 | 8e-10, 4e-10, 5e-11 | 7e-10, 6e-11, 1e-11 |

**S1**

| Direction | 0.1M+100mV | 0.1M-100mV | 1M+100mV |
|---|---|---|---|
| `s1` | 2e-11, 1e-11, 2e-11 | 6e-11, 8e-12, 2e-11 | 9e-11, 1e-10, 3e-11 |
| `s2` | 3e-10, 5e-10, 1e-9 | 2e-10, 3e-10, 4e-10 | 1e-9, 2e-9, 1e-9 |
| `s3` | 1e-9, 9e-10, 6e-10 | 6e-10, 1e-9, 7e-10 | 5e-10, 6e-10, 2e-9 |
| `s4` | 7e-10, 4e-10, 4e-10 | 5e-11, 2e-11, 3e-10 | 5e-10, 2e-10, 2e-10 |
| `s5` | 2e-10, 9e-11, 1e-10 | 2e-10, 2e-10, 2e-10 | 3e-10, 9e-11, 1e-11 |
| shape combination | 3e-8, 6e-9, 5e-9 | 2e-10, 9e-12, 1e-9 | 4e-10, 7e-11, 1e-9 |

## The checks

All passed. Their records are `results/checks-*.json`.

| Check | Result | Asked |
|---|---|---|
| The residual under explicit rules against production's | The same bits, term by term and as a whole, for T, T-grid and T-dep, also on a perturbed state and on a deformed mesh | 10⁻¹² |
| The Jacobian against the residual's differences | An order of 2.00 in three directions at the three states, in each field's block. No coefficient is lagged | 1.9 |
| `I`, `I_Na` and `Q` against `post/qoi.py` | At most 2.1 × 10⁻¹⁵ | 10⁻¹² |
| `NUM-34`, `NUM-26`, the positivity gate and `QR-03` on T, T-grid and T-dep | Pass at the three states | Pass |
| T's symbolic ring | −4 e to 1.8 × 10⁻¹⁰ | 0.1 % |
| The chain of explicit operators against `wall_distance()` | 1.1 × 10⁻¹³ nm, and 1.2 × 10⁻¹³ nm under `s1` at 0.05 nm. With the projection at order 5 it is 2.1 and 2.6 nm off | 10⁻¹¹ nm |
| The partial derivatives | Orders of 1.997 to 2.000 along each shape with the distance held, along six directions of the distance alone, and along `q4` to `q6`. Along `q1` to `q3` at most 1.2 × 10⁻¹⁶ of the residual's norm | 1.9; 10⁻¹² |
| The quality gate on moved vertices | It refuses an element turned over on purpose. The undeformed coordinates of the same deformation still pass | Refuses |
| The seam's repair | T's three meshes and its quantities are the same bits with and without it | Unchanged |

The rules are 3, 3, 8, 4, 3, 3, 3, 7, 7, 7 and 3, in the order of the slots. The brief's table has 2
and 3 where these have 4 (the wall's charge) and 7 (the pressure). Those terms are polynomials that
the lower rules integrate exactly, and only these rules return production's own bits.

## What the runs show

### The gradient has to go through the distance, and the chain does it

Left out, the chain costs `I`'s gradient along `s1` an error of 2 %, which is 10⁹ times the error
with it. At 0.1 M and +100 mV the chain's share is 1.9 to 2.6 % for the four shapes that move the
wall radially, and 0.6 % along `s5`. The prototype found 7.6 % along `s1`. The share depends on the
extension, because it is the part of the derivative that the moving mesh does not already carry.

### The deposit is carried, and then depends on the extension

Multiplied by `r₀ / (r det F)`, every element keeps its charge to round-off. With `1 / det F` alone,
0.1 nm of `s1` to `s4` changes the total by 0.8 to 3.3 %, and 0.1 nm of `s5` changes it by nothing,
as the brief predicts. Held, it changes by 2.8 % along `s1` and 3.3 % along `s5`.

The carried gradient of `I` along `s1` is 109.66 pA/nm under the session's extension and
109.85 pA/nm under a second one that dies away behind the wall over 1 nm: 0.17 % apart. T's symbolic
ring, which stays fixed in space, gives 3.7 × 10⁻⁵ between the same two, which is the mesh's own
part. Both gradients pass their own Taylor test, so the difference is real: the two extensions
carry the charge to different places.

### The gradient follows the pore

M1's gaps are as small as the noise between fresh meshes lets them be. A search that differences `I`
across two fresh meshes meets that noise directly:

| Radii, nm | Quotient | pA/nm | Against the adjoint gradient |
|---|---|---|---|
| 2.00 and 2.02 | one-sided, outwards | 111.03 | +0.86 % |
| 1.98 and 2.00 | one-sided, inwards | 109.07 | -0.92 % |
| 1.99 and 2.01 | centred | 110.85 | +0.70 % |
| 1.98 and 2.02 | centred, 0.04 nm apart | 110.05 | -0.03 % |

The one-sided quotients are off by the curvature of `I`, 0.9 % at this step. The centred one is free
of that and still 0.7 % off, which is noise: the meshes differ by 0.015 pA more than the pores do.

## The distance chain on its own

**D1 holds.** At 2 × 10⁻⁵ nm the chain's tangent agrees with a central difference of
`wall_distance()` to at most 1.7 × 10⁻⁸ over the fluid on the working mesh, 1.5 × 10⁻⁸ on the finer
and 4.5 × 10⁻⁸ on the coarse. The identity holds to 2.8 × 10⁻¹³. At 10⁻⁴ nm the working mesh still
agrees to 6 × 10⁻⁹. From 0.003 nm to 0.1 nm the difference is 1 to 5 % along `s1`, `s2` and `s4`,
because sampling points cross the cap at `d_max`. In the lumen alone it stays at 2 × 10⁻³ or below.

**D2 holds with one reservation.** The mollified chain's tangent agrees to at most 4.0 × 10⁻⁸, and
S1's test of `I` along `s1` with that field in the residual passes with an error of 2.9 × 10⁻¹². The
reservation is the identity along `s5`.

- *The first measure* took one random vector for each shape and divided by its product with the
  tangent. For `s5` that gave 1.02 × 10⁻¹⁰ against 10⁻¹⁰. The product there is 10⁻⁴ of the two
  vectors' norms, so the measure divides round-off by a number that happens to nearly vanish.
- *The measures added beside it* do not hang on one draw. For the derivatives of `I` and of `Q` in
  the distance, which are what a gradient passes through the chain, the identity holds to at most
  7.8 × 10⁻¹⁴. Over twelve further draws, relative to the norms, it holds to at most 2.0 × 10⁻¹⁴.
- The measures were added after the first number was seen. The chain's code did not change. The
  first number stays in [results/diagnostics-d2.json](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-1-adjoint/results/diagnostics-d2.json) as `identity`,
  and the first runs are in [results/first-runs](https://github.com/willemsk/nanopnp-spikes/tree/main/docs/plans/sessions/future-directions/spikes/spike-1-adjoint/results/first-runs).

## The controls

Each is a gradient built wrong on purpose. The brief sets a bound for `I` alone.

| Control | Bound | 0.1 M, +100 mV | 0.1 M, −100 mV | 1 M, +100 mV | Outcome |
|---|---|---|---|---|---|
| The rule, `s1` | Above 10⁻⁵ | 2.1 × 10⁻⁴ | 2.4 × 10⁻⁴ | 1.0 × 10⁻⁴ | Fails, as it should |
| The grid, `s1` | Above 10⁻³ | 4.8 × 10⁻³ | 2.3 × 10⁻² | 2.7 × 10⁻³ | Fails, as it should |
| The grid, `s4` | Above 10⁻³ | 1.3 × 10⁻³ | 6.0 × 10⁻³ | 2.6 × 10⁻³ | Fails, as it should |
| The held deposit, `s1` | Above 10⁻³ | 6.0 × 10⁻³ | 1.7 × 10⁻² | 7.8 × 10⁻⁴ | Fails at 0.1 M. **Short of its bound at 1 M** |
| The held deposit, `s5` | Above 10⁻³ | 3.8 × 10⁻² | 1.0 × 10⁻¹ | 3.7 × 10⁻³ | Fails, as it should |

- **The held deposit at 1 M along `s1` does not reach its bound.** The term is 7.8 × 10⁻⁴ of `I`'s
  gradient there, probably because the salt at 1 M screens the ring. It is still 780 times the bound
  of 10⁻⁶ that E2 sets, and 2.6 × 10⁻² of `Q`'s gradient. E2 is measured at 0.1 M and +100 mV alone,
  where the control fails along both directions, so E2 stands as evidence.
- **N1, the first control,** fails by a factor of 19 to 21, as the marks' table shows.
- **The rule** costs `I` between 3.0 × 10⁻⁵ and 9.0 × 10⁻⁴ over the five shapes and the three
  states.

## Reported measures

### The gradients

`I` is in pA and `Q` in 10⁻¹⁸ m³/s, each per unit of its parameter's scale. The bracket gives the
finer mesh's difference. `Q` along `q4` at 0.1 M and +100 mV nearly cancels, so its 16 % is of a
very small number. [results/tables.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-1-adjoint/results/tables.md) adds `I_Na`.

| Parameter | `I`, 0.1M+100mV | `I`, 0.1M-100mV | `I`, 1M+100mV | `Q`, 0.1M+100mV | `Q`, 0.1M-100mV | `Q`, 1M+100mV |
|---|---|---|---|---|---|---|
| `s1` | 110.1 (-0.00 %) | -113.5 (-0.00 %) | 943.8 (+0.01 %) | 1.251 (+0.03 %) | -1.253 (-0.03 %) | 0.8449 (+0.07 %) |
| `s2` | -21.22 (+0.05 %) | -18.93 (+0.09 %) | -7.476 (+0.12 %) | -0.09637 (-0.09 %) | -0.06547 (+0.20 %) | -0.04264 (+0.10 %) |
| `s3` | 16.65 (+0.06 %) | -17.44 (-0.07 %) | 225.4 (+0.06 %) | 0.2185 (+0.09 %) | -0.217 (-0.09 %) | 0.09738 (+0.29 %) |
| `s4` | 22.46 (-0.04 %) | -45.13 (+0.04 %) | 189.5 (-0.05 %) | 0.306 (-0.02 %) | -0.3871 (+0.01 %) | 0.2988 (+0.01 %) |
| `s5` | -20.13 (-0.06 %) | 23.76 (+0.07 %) | -230.3 (-0.06 %) | -0.1074 (-0.13 %) | 0.1188 (+0.13 %) | -0.1346 (-0.22 %) |
| `q1` | -44.82 (-0.02 %) | 42.47 (+0.04 %) | -2.104 (-1.47 %) | -0.398 (+0.01 %) | 0.4072 (+0.00 %) | -0.7969 (-0.06 %) |
| `q2` | 18.68 (+0.01 %) | 14.18 (-0.02 %) | 26.09 (+0.09 %) | 0.05066 (+0.01 %) | 0.01116 (-0.30 %) | -0.017 (+0.15 %) |
| `q3` | -2.338 (-0.06 %) | 6.728 (+0.04 %) | 2.529 (+0.03 %) | -0.03331 (-0.00 %) | 0.04452 (+0.01 %) | -0.07052 (-0.06 %) |
| `q4` | -0.4445 (-0.15 %) | -2.986 (-0.01 %) | -1.23 (-0.20 %) | 4.179e-05 (-15.72 %) | -0.01002 (+0.02 %) | -0.01524 (-0.08 %) |
| `q5` | -0.4407 (-0.10 %) | 2.447 (-0.03 %) | 2.535 (+0.03 %) | -0.01601 (+0.01 %) | 0.01732 (-0.05 %) | -0.05039 (-0.06 %) |
| `q6` | 0.02937 (+0.01 %) | -0.1645 (+0.09 %) | -0.1734 (-0.02 %) | 0.001087 (-0.03 %) | -0.00117 (+0.10 %) | 0.00345 (+0.06 %) |

The chain's share of each shape's gradient, in per cent:

| Share through the distance, % | `I`, 0.1M+100mV | `I`, 0.1M-100mV | `I`, 1M+100mV | `Q`, 0.1M+100mV | `Q`, 0.1M-100mV | `Q`, 1M+100mV |
|---|---|---|---|---|---|---|
| `s1` | 2.09 | 2.11 | 1.90 | 2.14 | 2.18 | 2.88 |
| `s2` | 2.60 | 2.50 | 14.49 | 1.02 | 0.26 | 1.30 |
| `s3` | 1.89 | 1.94 | 1.60 | 2.89 | 2.99 | 6.04 |
| `s4` | 2.50 | 2.56 | 2.39 | 1.60 | 1.50 | 1.68 |
| `s5` | 0.62 | 0.54 | 0.33 | 0.67 | 0.62 | 0.60 |

### The clamps

At the three states no integration point has a concentration at either end of the driver's range, a
distance below zero or a `w` above 1, neither at the base nor within the largest step. The cap at
`d_max` is active at 13.5 % of the points in the fluid, all of them 3 nm or more from the wall.

Within the largest step along `s1`, `s2`, `s4` or the combination, one point in the fluid changes
side of that cap. The kink it makes in the slope of `I` is at most 2.6 × 10⁻⁷ of the gradient along
a single shape, and that of `Q` at most 3.1 × 10⁻⁶. Along the combination at 0.1 M and +100 mV it is
5.8 × 10⁻⁶ of `I`'s gradient, which nearly cancels there. No charge direction moves a point across.
A corrected coefficient has saturated at 3 nm from the wall, so the cap is harmless here. A clamp
with weight behind it would leave the gradient one-sided, and no state of T tests that.

### The sensitivity along the wall

![The derivatives of the current and of the flow along the wall](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-1-adjoint/results/wall-sensitivity.png)

One adjoint solve gives each curve. The displacement's curve passes the nodal shape derivative back
through the extension's transposed solve. Each integrates to the gradient along `s1` or `q1`. At the
rims the right-hand curves run off the scale.

| Share within 0.5 nm of a rim | 0.1 M, +100 mV | 0.1 M, −100 mV | 1 M, +100 mV |
|---|---|---|---|
| `I`, the wall's displacement | 52 % | 53 % | 31 % |
| `Q`, the wall's displacement | 47 % | 47 % | 67 % |
| `I`, the wall's charge | 31 % | 32 % | 48 % |
| `Q`, the wall's charge | 27 % | 26 % | 16 % |

That part of the wall is 17 % of its length. The two rim nodes alone hold 7 to 34 % of the shape
derivative. The corner is singular, so a sculpted rim needs a smoothing metric or a rounded rim: the
nodal gradient there is the mesh's as much as the pore's.

### The reach

The first amplitude at which each gate of G1 fails, in steps of 0.05 nm up to 1 nm. The solve
converged at every one, and `NUM-26` and the positivity gate never failed.

| Mesh | Direction | First failure of each gate, nm |
|---|---|---|
| working | `s1`, outwards | none up to 1 nm |
| working | `s1`, inwards | minimum gamma at 0.75; minimum SICN at 1 |
| working | `s3`, outwards | none up to 1 nm |
| working | `s3`, inwards | none up to 1 nm |
| working | `s4`, outwards | minimum gamma at 0.85; minimum SICN at 0.9 |
| working | `s4`, inwards | minimum SICN at 0.85; minimum gamma at 0.85 |
| coarse | `s1`, outwards | NUM-34 at 0.5 |
| coarse | `s1`, inwards | NUM-34 at 0.75 |
| coarse | `s3`, outwards | minimum gamma at 1 |
| coarse | `s3`, inwards | minimum gamma at 0.9; minimum SICN at 1 |
| coarse | `s4`, outwards | NUM-34 at 0.4 |
| coarse | `s4`, inwards | NUM-34 at 0.55; minimum SICN at 0.9; minimum gamma at 0.9 |

- **On the working mesh quality fails first,** and no direction fails before 0.75 nm. Under `s1` the
  deformed mesh and a fresh one of the same pore give the same `I` to 1.7 × 10⁻⁴ up to there, and to
  2.6 × 10⁻⁴ at 1 nm inwards.
- **On the coarse mesh `NUM-34` fails first** under `s1` and `s4`, from 0.4 nm, while the elements
  still pass. Level 2 has to test the distance after each step there, and not the elements alone. T
  passes every gate on that mesh at the base. Six of the 40 fresh coarse meshes fail a gate too, so
  the coarse comparison, off by up to 7 %, says little about the deformation.
- The undeformed coordinates pass the quality gate at every amplitude.

[results/tables.md](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-1-adjoint/results/tables.md) has the comparison with a fresh mesh at each amplitude.

### The cost

| Part of one gradient of `I` | Working mesh, s | Finer mesh, s |
|---|---|---|
| The Jacobian's assembly | 0.239 | 0.513 |
| Its factorisation | 0.223 | 0.561 |
| The transposed solve, one refinement step included | 0.081 | 0.203 |
| The shape derivative: writing it, and its compilation to a list of steps | 0.007 | 0.007 |
| The shape derivative: its assembly | 0.418 | 0.871 |
| The distance chain, forward, sensitivity and transposed | 0.112 | 0.223 |
| The six charge parameters | 0.008 | 0.015 |
| **The whole, the median of five** | **1.100** | **2.395** |
| **One solve from the base to `s1` = 0.02 nm** | **2.763** | **6.121** |
| The gradient with the state's Jacobian and factor reused | 0.63 | 1.32 |

The solve is production's: it builds its distance field and its residual form, and takes five Newton
iterations. With the factor reused the ratio is 0.23 and 0.22. Each further quantity then costs a
transposed solve, a shape derivative and a transposed pass. No C++ compiler is called. The process
peaks at 308 MB for the gradient against 300 MB for the solve on the working mesh, and at 431 MB
against 420 MB on the finer.

### The flow's indicator

Set again on the base's own band, the indicator changes the gradient of `Q` along `s5` by at most
3.3 × 10⁻⁵. On a band that follows the membrane, which is production's rule, it changes it by at
most 3.2 × 10⁻¹¹. Along `s4` both change it by at most 2.0 × 10⁻¹¹.

## Against the review's prototype

| Measure | The prototype | This session |
|---|---|---|
| The base | 23,190 unknowns; `I` = 154.5 pA; the floor at most 6 × 10⁻¹⁵ | 23,190; 154.49 pA; 3.6 × 10⁻¹⁵ |
| The Jacobian's order | 2.00 | 2.00 |
| A1 | At most 9 × 10⁻¹⁴ at 0.1 M, 3.5 × 10⁻¹² at 1 M | 1.0 × 10⁻¹³ and 2.2 × 10⁻¹² |
| The rules | 3, 3, 8, 2, 3, 3, 3, 7, 3, 7, 3, to 2 × 10⁻¹⁴ | 3, 3, 8, 4, 3, 3, 3, 7, 7, 7, 3, the same bits |
| `I`'s gradient at NGSolve's default rule | 3 × 10⁻⁵ to 1.6 × 10⁻³ off | 3.0 × 10⁻⁵ to 9.0 × 10⁻⁴ off |
| C1 and S1 | 117 of 117; the worst 1.3 × 10⁻⁷, `Q` along `q4` | 117 of 117; the worst 1.0 × 10⁻⁷, the same one |
| The direction that passes by the second limb | `Q` along `q3` at 1 M | The same |
| D1 and D2 at 2 × 10⁻⁵ nm | 4 × 10⁻⁸ or better | 4.5 × 10⁻⁸ or better |
| D2 along `s1` at 10⁻⁴ nm | 2.4 × 10⁻⁵ off | 4.7 × 10⁻⁹ off |
| D1 at 0.003 to 0.1 nm | 1 to 5 × 10⁻² off for most fields | 1 to 5 × 10⁻² along `s1`, `s2` and `s4` |
| The chain's share of `I` along `s1` | 7.6 % and 6.9 %; 13 to 32 % with others | 2.1 % and 1.9 %; 2.2 % with the second |
| The chain's share of `I` along `s5` | 0.3 to 0.6 % | 0.33 to 0.62 % |
| The rule | 3.3 to 7.8 × 10⁻⁴ along `s1` | 1.0 to 2.4 × 10⁻⁴ |
| The grid | 3.2 to 9.7 × 10⁻³ along `s1`, 4.9 to 6.6 × 10⁻³ along `s4` | 2.7 × 10⁻³ to 2.3 × 10⁻², and 1.3 to 6.0 × 10⁻³ |
| The held deposit | 2.3 to 5.7 × 10⁻³ along `s1`, 3.9 × 10⁻² along `s5` | 7.8 × 10⁻⁴ to 1.7 × 10⁻², and 3.7 × 10⁻³ to 0.10 |
| T-grid's `I` against T's | Within 3.4 × 10⁻⁷ | Within 3.3 × 10⁻⁷ |
| Held, `s1` at 0.1 nm changes the deposit's charge | 1.0 % | 2.8 % |
| E2 | At most 8 × 10⁻⁸ | At most 2.5 × 10⁻⁸ |
| The indicator along `s5` | 3.3 × 10⁻⁵; 4 × 10⁻¹¹ on a band that follows | 3.3 × 10⁻⁵; 3.2 × 10⁻¹¹ |
| M1 along `s1` | 0.01 % for both; a standard error of at most 0.03 % | 0.019 % and 0.022 %; at most 0.024 % |
| M1 along `s5` | 0.16 % and 0.13 %; at most 0.28 % | 0.16 % and 0.13 %; at most 0.28 % |
| K1 | 1.05 s to 2.80 s, 0.37; 2.33 s to 6.55 s, 0.36 | 1.10 s to 2.76 s, 0.40; 2.40 s to 6.12 s, 0.39 |
| The meshes | 2,890, 6,063 and 482 elements; all pass | The same; all pass |
| The first failure by element quality | 0.35 to 0.70 nm, working; 0.70 nm or beyond, coarse | 0.75 nm or beyond, working; 0.9 nm or beyond, coarse |

The two differ most where the measure depends on the extension: the chain's share, the controls'
sizes, the held deposit's charge and the reach. The session's extension
stiffens the small elements, and the prototype's is not known here. The value the brief gives for a
first step of 0.1 was not measured again.

## Choices the brief left open

- **The extension.** `−div(k ∇χ) = 0` for the radial displacement alone, planar, at order 1, over
  the fluid and the membrane, with `k` one over the element's size. It is zero on the axis, the
  electrodes and the outer boundary and slides along the faces. The power was chosen by element
  quality alone, before any gradient was computed. With a constant `k` the working mesh
  fails from 0.3 nm.
- **The solves.** The program's damped loop with its gates, its first step undamped and its absolute
  floor at zero, then undamped steps until each field's update is below 10⁻¹¹. The largest last
  update is 4.8 × 10⁻¹⁴.
- **One residual form** serves all solves of a direction. Its distance, deformation and charge
  parameters are updated in place.
- **A1** is judged on the worse of two comparisons: `λᵀ ∂R/∂p δ` against `(∂J/∂u) u′`, and the whole
  gradient by the transposed route against the whole derivative by the tangent.
- **E1's relative change** is of each element's own charge where that is above 10⁻¹² of the total,
  and of the total elsewhere.
- **The gates of a deformed mesh** sample the points located once on the undeformed mesh.
- **D1's identity, the kink's size and the second extension's length of 1 nm** are the session's own
  definitions, in the scripts.

## The patch to `src/`

One, in `CylinderPore.name_edges`: an edge at `|z| = L/2` inside the pore's radius is left unnamed
there, and `shape()` then names it `interface`. The brief words it as naming the edge. I left it to
`shape()` because the route that names no mouths, `mesh_cylinder_pore`, has to keep its `default`
group, which Tier 1 asserts. On all seven pores that the fault hits, one seam was an electrode and
both are now mouths. **`main` still has the fault,** and it gives a wrong current with no error.

## What the kernel could not express

Nothing in the adjoint needed a patch. These are the doors it had to go round.

- **The extension interface** has no door for a derivative. A registered `ChargeForm` is a NumPy
  callable on a grid, so each form needs a second, symbolic builder.
- **`Measures`** estimates a rule for each form and tells no one which. A derivative needs the rule
  of the term it came from, so `volume` and `surface` should take or report one for every slot.
  `kernel.integrals` could hand each slot's rule on.
- **`wall_distance()`** returns the field and discards `w`, the factor and the projection. An
  adjoint needs an object that keeps them, with a tangent and a transposed pass. `chain.py` does it
  in 200 lines.
- **The quality gates** read coordinates that a deformation does not move. `from_ngsolve` should add
  the deformation or refuse a deformed mesh.
- **The deposit's lock** digests the same undeformed coordinates, so a deposit bound after a
  deformation is accepted and wrong. It needs a carried form, and a digest that sees the
  deformation.
- **`PHY-20`'s blend, the stabilised modes and the log branch** were outside the spike.

## What it means

### For Wave 2b

Level 2 may be planned, for the wall's shape and for its charge, in the default mode. It inherits
these questions.

1. **The extension is part of the model once a charge is carried.** The choice moved
   this gradient by 0.17 %. A real pore's charge lies closer to its wall and may feel it more.
2. **The step between meshes** is set by quality on a fine wall and by `NUM-34` on a coarse one.
   Both gates have to read the moved mesh.
3. **The transfer of a state to a fresh mesh** was not tested, nor was any optimiser.
4. **The rim** holds about half of the shape sensitivity at 0.1 M in 17 % of the wall.
5. **The evidence is one cylinder** with straight walls, at three states, with no clamp active that
   matters. A state where the driver's range clamps would need its own test.

### For `FR-47`

`BC17` names three tests. This spike has run two of them in part, and none on an atom's charge.

| `BC17`'s test | Here |
|---|---|
| The identity between adjoint and tangent | Run along the wall's charge `q1` and the radius `s1` alone: A1, at most 2.2 × 10⁻¹² |
| Finite differences above Newton's floor | Run for the wall's charge and the smeared ring: C1, 63 combinations, at most 1.0 × 10⁻⁷ |
| Grahame's relation (`VER-12`, `VER-77`) | Not run |

The state's adjoint is the one `FR-47` needs, and it took no change to the kernel. What `FR-47` adds
is the map from an atom's charge to the residual: the deposit's projection, transposed, which is
linear in the charges. `BC17`'s caveat about an active clamp was not exercised, because none was
active in the driver.

## Departures from the brief

1. **D2's identity** is judged on measures added after the first was seen, as above.
2. **The rule control was run twice.** Its first form took a bare `dx`, which dropped production's
   bonus orders and returned NaN on the axis at every state. It now differentiates production's own
   integrals. This is the repair of a bug in the control. `results/first-runs` has the NaN records.
3. **The seam's repair** leaves the edge for `shape()` to name, as above.
4. **The adjoint gained one option between the checks and the marks,** for the rule control: other
   rules for the shape derivative alone. The marks' path through it is unchanged.
5. **Beyond the brief:** the controls ran at all three states, G1 at every step, and D1 on three
   meshes and at further steps.

There was no repair to the adjoint after a mark was seen.

## Budget, and how to run it again

The scripts took 1.56 core-hours of the 8, repeats included
([results/core-hours.csv](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-1-adjoint/results/core-hours.csv)). A few minutes of probes while writing them are
not in the log, nor is the push gate. The runs at `8ddd79e` and `4763c06` were made in a second
worktree on the same commit, while the push gate held this one. From this folder, on one thread:

```bash
uv run --frozen python checks.py residual             # and jacobian, partials, gates, chain, ...
uv run --frozen python marks.py taylor 0.1M+100mV s1  # and a1, e1, m1, k1
uv run --frozen python score.py
uv run --frozen python controls.py d1 working         # and d2, rule, grid, held
uv run --frozen python reported.py gradients 0.1M+100mV working
uv run --frozen python tables.py > results/tables.md
```

`kit.py` poses the problem, `shape.py` holds the five fields, `chain.py` the distance and
`adjoint.py` the gradient. Each script's head lists its arguments. The weights of the two
combinations are in `directions.json`.

## After the independent check

**Added on 23 December 2026.** The parent session had the result checked by a fresh agent. Its
record, `check.md`, is on `claude/festive-allen-gqh2w1` in this folder. The verdict stands: class 5,
*feasible*, with no qualifier. I agree with every point it raises. No mark, no reported number and
no earlier record has changed. My own numbers below come from `after_check.py` and are in
[results/after-the-check.json](https://github.com/willemsk/nanopnp-spikes/blob/main/docs/plans/sessions/future-directions/spikes/spike-1-adjoint/results/after-the-check.json); a number of the checker's is named as
such.

**D2 is read as holding,** so *no mollified chain* does not attach. The brief names no normalisation
for the identity. Over 200 draws the checker finds at most 2.6 × 10⁻¹⁴ of the two vectors' norms
along `s5`. The reading is the parent session's, made after the result under the author's
delegation, and the author may overturn it.

### What *feasible* does not establish

Level 2 may be planned. The spike does not show that Level 2 works. It says nothing about:

- a curved wall or a real pore's;
- a stabilised mode, or the log-concentration branch;
- an active clamp that carries weight. Only the distance's cap at 3 nm was active, where the
  corrections have saturated;
- a free contour, whose gradient would have to be independent of the mesh. Two rim nodes hold 7 to
  34 % of the shape derivative here;
- a carried charge's gradient that is independent of the extension. It moved by 0.17 % here;
- the transfer of a state to another mesh, meshing afresh within a loop, or an optimiser.

### Corrections to how the result reads

1. **What changed after the marks.** The report said that no line of the adjoint or of the chain had
   changed. That holds for `adjoint.py` and `chain.py` alone. `Problem.pieces()` in `kit.py` builds
   every term the adjoint differentiates, and I edited it at `8ddd79e`, after the marks, for the
   rule control.
   - *The gradients did not move.* The 99 gradients stored after the edit equal the marks' own bit
     for bit. The checker's, run again at the head, agree to 2 × 10⁻¹².
   - *The residual check* was run again after the edit, at 00:34:57 in the log. It returned what the
     first run had, and I put the first record back, so that run left none. I have run it once more:
     each term and the whole residual are still production's bits, for T, T-grid and T-dep.
2. **M1 covers less than its name.** It compares `s1` and `s5` with fresh meshes, at 0.1 M and +100
   mV. The taper, the constriction and the bump at the mouth were never compared with one.
   - *Along `s1` the evidence is strong.* A cubic fit, or a quadratic without the outer pair, stays
     within 0.036 %. The checker's five further fresh meshes at each of the other two states agree
     to 0.043 %.
   - *Along `s5` the 0.16 % flatters.* The table below gives the other fits. M1 resolves `s5` to
     about 1 %, which is inside its bound of 2 %.
3. **C1's worst error rests on the size guard.** `Q` along `q4` at 0.1 M and +100 mV is the one
   combination of the 117 where 10⁻⁴ `|J|` stands in for the derivative. Relative to the derivative
   itself its error is 2.2 × 10⁻⁷. It is still the worst, and it still passes.
4. **An optimiser should budget 0.67 of a solve for a gradient, not 0.40.** K1's 0.40 is against a
   solve that starts damped at 0.2 and takes five iterations, as the brief prescribes. The same
   solve started undamped takes three, and the ratio is then 0.67 on the working mesh, by the
   checker's timing and by mine. An earlier timing of mine gave 0.59, so the figure is good to about
   a tenth. The finer mesh was not timed this way.
5. **`FR-47` has less behind it than the report said.** The identity between adjoint and tangent was
   run along the wall's charge and the radius alone. The ring has finite differences and not the
   identity. No atom's charge was differentiated.

M1's gap between the adjoint's gradient and the fitted slope, by the fit:

| Quantity and parameter | The brief's quadratic | A cubic | A quadratic without ±0.2 nm |
|---|---|---|---|
| `I` along `s1` | 0.019 % | 0.036 % | 0.029 % |
| `Q` along `s1` | 0.022 % | 0.035 % | 0.021 % |
| `I` along `s5` | 0.16 % | 0.57 % | 0.41 % |
| `Q` along `s5` | 0.13 % | 0.96 % | 0.62 % |

### Two smaller points

- **Some floors are zero.** Of the 132 floors `φ_J` stored with the Taylor tests, 27 are exactly
  zero, 26 of them in C1 and S1. The rule of 100 `φ_J` then excludes nothing. With one floor of 4 ×
  10⁻¹⁵ `|J|` in their place, no outcome of C1 or S1 changes.
- **The rule control is marginal for `Q` along `s1` at 1 M.** Its error there is 1.6 × 10⁻⁶, close
  to the 10⁻⁶ that S1 asks of a right gradient. The brief bounds this control for `I` alone, where
  it is 1.0 × 10⁻⁴ at that state.

### What was edited above

Four places, in wording alone: the verdict's opening, which now says that Level 2 may be planned and
points here; the sentence on what changed after the marks; the lead of *For `FR-47`*; and
two rows of its table. The new timings took about two minutes of one core and are not in the log.
