---
type: Numerical Result
title: The worked protein pore on finer meshes
description: Example 07's charged 2WCD pore at its own point and at 0.005 and 5 M with ±200 mV, on meshes of size_scale 4, 2 and 1. The shipped mesh is within 0.09 % in current of the default one wherever it is accepted, its one refusal is the mesh's, and both 5 M corners solve on all three meshes.
tags:
- numerics
- mesh
- verification
sources:
- id: wp1204
  resource: records/plans/phase-12/wp12.04-clya-as-on-the-programs-own-outline.md
  title: WP12.04 plan, D1, D4 and item 11's Outcome
- id: sweep
  resource: examples/07-pdb-to-charged-run/corners.sweep.yaml
  title: The sweep of the five points at size_scale 2 and 1
generated:
  by: claude-code/0.11.0
  at: '2027-01-02T00:00:00Z'
---

## The worked protein pore on finer meshes

Example 07 ships at `size_scale` 4, for its run time. Five of its points were solved at 4, 2 and 1 on 2 January 2027:
its own, 0.15 M at +50 mV, and FR-17's four corners. Stabilisation is `none` and every correction is on. The meshes have
6,059, 14,011 and 44,989 triangles, and at 5 M, where the wall's elements are smaller, 7,490, 19,177 and 55,561
**[verified][^wp1204]**.

| Point | Current at 1 | Current at 4, 2, off it | `t₊` at 1 | `t₊` at 4, 2, off it | The two routes differ by, at 4, 2, 1 |
|---|---|---|---|---|---|
| 0.15 M, +50 mV | 47.986 pA | −5.1 × 10⁻⁴, −1.7 × 10⁻⁵ | 0.54132 | −5.9 × 10⁻⁵, +6.5 × 10⁻⁵ | 1.9 × 10⁻⁴, 2.5 × 10⁻⁵, 1.3 × 10⁻⁶ |
| 0.005 M, −200 mV | −30.938 pA | +3.7 × 10⁻⁵, +2.6 × 10⁻⁵ | 0.65112 | +2.9 × 10⁻⁴, +1.9 × 10⁻⁴ | 2.8 × 10⁻⁴, 3.4 × 10⁻⁵, 1.8 × 10⁻⁶ |
| 0.005 M, +200 mV | 1.0692 pA | refused, +1.1 × 10⁻⁴ | 0.94281 | refused, +1.6 × 10⁻⁵ | 1.4 × 10⁻³, 1.8 × 10⁻⁴, 9.2 × 10⁻⁶ |
| 5 M, −200 mV | −4.7632 nA | +3.8 × 10⁻⁴, −8.3 × 10⁻⁵ | 0.34582 | +2.3 × 10⁻⁴, +9.1 × 10⁻⁵ | 1.4 × 10⁻⁶, 1.4 × 10⁻⁶, 2.1 × 10⁻⁷ |
| 5 M, +200 mV | 4.7538 nA | −8.2 × 10⁻⁴, −6.1 × 10⁻⁶ | 0.34718 | −1.6 × 10⁻⁴, −4.2 × 10⁻⁵ | 2.8 × 10⁻⁵, 4.4 × 10⁻⁶, 6.2 × 10⁻⁷ |

- **The refusal at 0.005 M and +200 mV is the mesh's.** The two routes to the current (NUM-24) come together by a factor
  of 8 and then of 20 as the elements halve, so neither is wrong. The current is small there, 1/29 of that at −200 mV,
  so the same absolute error weighs more. The rectification of 29 keeps its value on both finer meshes.
- **The refusals at 5 M were one salt step too large, and not the mesh.** The step from 1.58 to 5 M scales the ions at
  the wall past the packing limit before Newton's first iteration. Split at 2.81 M (NUM-18), both corners converge on
  all three meshes, the coarsest included. A pore at 5 M therefore does not pass the limit of PHY-06.
- **What it costs.** One core took 96 to 157 s a point at 4, 252 to 380 s at 2 and 858 to 1,500 s at 1, while the
  machine ran other work.

[^wp1204]: WP12.04, 2 January 2027, on commit `678d312`, and at `size_scale` 4 on `9da026a`; NGSolve 6.2.2608, one thread: the ten points of `examples/07-pdb-to-charged-run/corners.sweep.yaml`, and the same five at `size_scale` 4.
