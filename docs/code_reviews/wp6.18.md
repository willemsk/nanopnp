# Code review wp6.18: the flow in 3D

2026-11-30 · PR #658, head `87de962` on base `0f1278b` · scope: the package's diff, `git diff 0f1278b...87de962`
(12 files), against the plan [`docs/plans/phase-6/wp6.18-the-flow-in-3d.md`](../plans/phase-6/wp6.18-the-flow-in-3d.md),
VER-86, VER-87, VER-14, VER-15, CON-01's NOTE, PHY-08, NUM-17, NUM-22, NUM-26, NUM-27, RUL-P6.19-1, RUL-P6.19-3 and
RUL-6.18-1 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (4 findings) as
input · status: completed.

Tests run: `tests/tier2/test_electroosmosis.py` and `tests/tier2/test_three_d_flow.py -k ver86`, 5 passing after the
fixes, VER-86's `[thin]` in 16.6 s. VER-87 was not rerun: no fix touches it. No `gate.sh run`, `--nightly`, `--slow`,
benchmark or sweep. Line numbers are the reviewed head's.

## Findings

This review found none of its own beyond the hunt's; 1 to 4 are the hunt's, in its order.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `docs/plans/phase-6/phase-6-library-foundations.md:107` | Axis 2 (the plan's item 5 asks for the delivered row, not the close's removal). The hunk that folds WP6.18's section into the delivered table also deleted `### The close`: the end-of-phase report, the three platforms' full run, `v0.7.0`, `/np-ship phase 6` and its cost. No other heading carries it, and `current.md` names the close as next. Confirmed | Fixed (`4d78fcf`): the subsection is restored after the delivered table, word for word |
| 2 | Nit | `tests/tier2/test_three_d_flow.py:151`, `:104` | Axis 1 (§7.6's runtime NOTE: a discretisation coarsened for every push passes each gate with at least three times its headroom). The coarse twin passes Cl⁻'s current at 0.350 % against 1 % (2.86×) and the flow rate at 0.711 % against 2 % (2.81×); the plan's hand-off named it a close call, and no clause did. Confirmed for VER-87. The hunt's failure mode overstates it: the gate fails only where a platform's mesh moves Cl⁻'s current by about 0.65 points or the flow rate by about 1.3, not 0.06; 0.06 is what separates the margin from three times. Refuted for the tube: VER-86's mesh is its clause's own, VER-14's 2D sizes, not a coarsening, and its pressure does not fall with the mesh (4.1, 4.0 and 3.8 × 10⁻⁴ at walls of 0.05, 0.035 and 0.1 nm, the plan's *Grounding*); VER-86's NOTE already names it the least headroom. A finer coarse mesh would move RUL-6.18-1, which fixed 0.5 nm with these numbers in hand | Fixed (`4d78fcf`): VER-87's NOTE records the 2.8 times, why it is under three (the current's tolerance rounded down from 1.06 %, the flow rate adding the twin's 0.07 %) and that RUL-6.18-1 ruled it on these numbers. No tolerance or mesh changes |
| 3 | Nit | `tests/tier2/test_three_d_flow.py:83` | Axis 3 (VER-86: eight directions of the mid-plane). `angle = k * math.pi / 4.0` under `range(DIRECTIONS)` is right only while `DIRECTIONS` is 8; at 16 the loop would sample the same eight directions twice and pass. Confirmed | Fixed (`4d78fcf`): `angle = 2.0 * math.pi * k / DIRECTIONS`, and each message names the direction as `k of DIRECTIONS` instead of `k pi/4` |
| 4 | Nit | `tests/tier2/test_electroosmosis.py:1` | Axis 1 (`.claude/rules/python.md`: `from __future__ import annotations` in every module). The module, now shared with VER-86, lacks the import. Confirmed | Fixed (`4d78fcf`): the import follows the module docstring |

The commit is `4d78fcf` (`fix: close the review gaps in the flow in 3D`), with this report. No test is outside the
test scope, so none is dropped.

## Checked and found true

- **The shared builder (D2).** `stokes_flow` runs the 2D path exactly as before: `geometry_of(mesh, AXISYMMETRIC)`
  gives `(ngs.x, ngs.y)` with `axial = 1`, so the applied potential is `-FIELD * ngs.y` as it was; the context,
  the load's measure and the double layer take the measure handed in; the test module's own `AXISYMMETRIC` equals
  production's, element order 2. VER-14's and VER-15's assertions are unchanged and pass.
- **VER-86's physics.** Under `PLANAR_3D` the hoop term is absent and the divergence is the trace; the applied
  potential is `-FIELD * z`, the body force PHY-08's from the linear double layer's charge. The ends fix the
  transverse velocity and leave the axial one and the potential natural, as the clause says; the do-nothing
  condition there fixes the pressure's constant, so `|p| < 10⁻³` is a real check. The profile reads component 2,
  `u_z`, against `exact_profile` from the 2D module, an independent closed form; dropping `r = a` leaves the ℓ² norm
  unchanged, both sides being zero there. The mesh is gated on straight-sided tetrahedra before `Curve(2)`.
- **VER-87's oracle cannot pass vacuously.** The ions' key set is asserted to be `{"Na+", "Cl-"}` before the per-ion
  loop; `agreement is not None` holds NUM-26's check to have run, and `qoi.extract` raises beyond 10⁻³. A 3D solve
  whose ions ignore the flow misses Na⁺ by about −2.9 % and Cl⁻ by +2.6 % at the coarse mesh, outside 1 %; a 2π
  error of NUM-27 in either measure misses by a factor of six. The 3D model takes no membrane permittivity, its mesh
  holding the fluid alone; the twin's membrane is at 10⁻⁶, as the clause says.
- **The knowledge page's physics.** With the wall negative the flow runs with Na⁺'s migration, so without it Na⁺'s
  current falls and Cl⁻'s rises; 1.891 × −3.17 % and 2.556 × +2.25 % sum to −0.0025 of 4.447, the −0.05 % quoted.
- **The records.** VER-86's and VER-87's NOTEs, Appendix A's CON-01 row, the holds files, the changelog note and the
  log note carry the build's numbers, which agree with the plan's Outcomes.

## Not assessed

- VER-87's `[coarse]` and `[fine]` cases were not rerun; their numbers are the build's Outcome.
- The peak memory of the per-push tube (2.2 GiB) beside the gate's other workers on CI's runners, which the plan's
  hand-off named and planning did not measure, shows on the PR's own CI run.
