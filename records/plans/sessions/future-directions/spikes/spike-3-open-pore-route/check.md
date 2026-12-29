# Spike 3 — the independent check of the result

**Status:** record of the parent session, 22 December 2026. The spike's report, scripts and results
are on the branch `claude/spike-3-open-pore-route`, in this folder, at `befc55e` as checked and at
`87110b6` with the section its report gained afterwards; this file records
the check that the [brief](brief.md) asks for before `00-overview.md` links the outcome. Planning
only, not normative requirements: `SPECIFICATION.md` always governs.

**The check's verdict: the result stands, with caveats.** The reference, the routes and the marks
reproduce independently, and the crossovers are the brief's reading: the two routes to the force,
O1 and O2, hold up to a ratio of 0.2 and are undecided at 0.3; the two routes to the current, C1
and C2, hold at no ratio and are undecided at 0.1. The checker was a fresh agent on Opus 5.6 at
high effort, in its own worktree, told to try to break the result. Its solves took about one
core-hour, and no tracked file changed.

## What was checked, and how

- **The reference.** Ten blocked-pore solves were repeated on the checker's own meshes, with the
  library's `mesh_pore_with_analyte` wherever the sphere lies inside the lumen and a separately
  glued fluid at the mouths and outside, and with its own force extraction. The worst disagreement
  with `results/reference.csv` is 0.0008 pN in the force and 0.008 of a percentage point in the
  blockade. A stress integral coded by hand on a circle 0.3 nm off the sphere agrees within
  0.006 pN, and within 0.016 pN at a ratio of 0.1, a gap the omitted dielectric-gradient force
  explains.
- **The gates.** The spike's solves call the ladder directly, which skips `NUM-34`'s wall-distance
  gate and stage 6's wall-size and radius gates, as Spike 5b's review prototype did. The checker
  ran all three on the open mesh and on all 75 blocked meshes, and all pass: the smallest wall
  distance is +2.9 × 10⁻⁶ nm with no negative sample. The spike's report does not say that the
  gates were skipped.
- **The routes.** They are the brief's in sign, averaging volume, viscosity and units. All 360
  values of O1 rebuild from the drag, the mean velocity, the mean field and the mobility within
  2 × 10⁻⁷ pN; the nine zeta potentials agree with the checker's own radial solve within 0.6 %;
  and O1, O2 and the drag from the checker's own open pore and Stokes solve agree with the stored
  ones to three or four digits.
- **The marks.** The checker's own code returns all 20 states, all four crossovers and all 48
  rows of the landscape's table. At 0.3 each route to the force has one undecided measure in ten
  and no failure, which the brief makes a range.
- **The process.** The brief is byte-identical to its approved commit `396808c`. Nothing under
  `src/`, `tests/`, `data/`, `specification/` or `knowledge/` changed. No script changed after the
  first commit, and the routes' numbers were committed before the reference.

**Not checked:** 350 of the 360 reference solves on an independent mesh; the diagnostic route's
integral; the tube-drag and reciprocal checks, the pilot's halving and the reservoir's doubling,
which were read and not run; and the forces against any experiment.

## The caveats

1. **0.3 is undecided because its mark is lower there, not because the error jumps.** O1's largest
   error of the landscape at +100 mV and −4 e is 0.76, 0.43, 0.51 and 1.04 kT at ratios of 0.1,
   0.2, 0.3 and 0.5: it is larger at 0.1 than at 0.2 and 0.3. The landscape at 0.3 is nearly flat,
   so it meets a mark of 0.5 kT where 0.1 and 0.2 meet 1 kT. "Small analytes are safe" does not
   follow: by the report's own linear scaling, O1 at 0.1 with −4 e passes 1 kT near +130 mV, and
   −8 e was never posed there.
2. **The ratio is mixed with the surface potential and with `κa`.** The pore's radius, the salt
   and the charge in elementary charges were fixed, so a ratio of 0.1 is also a zeta potential of
   −100 mV at `κa` = 0.83, and 0.7 is −3.9 mV at `κa` = 5.8. The error also accumulates along the
   lumen, so it depends on the pore's length. The crossover of 0.2 belongs to a radius of 4.5 nm,
   a length of 13 nm, 0.3 M and −0.02 C/m², and to the biases and charges tested.
3. **The quoted errors of the charge's part are those of the step, an integral over the position.**
   Point by point the charge's part is off by +7.5 to +9.7 % at 0.1, +2 to +13 % at 0.2, 0 to
   +16 % at 0.3, −3 to +45 % at 0.5 and −6 to +190 % at 0.7, the worst near the `cis` mouth. That
   matters where BD-1 uses the force itself and not the step.
4. **The charge's blockade is not odd in the position alone.** Charged less uncharged at +50 mV
   also has an even part: 0.03, 0.13, 0.19, 0.27 and 0.36 % at the centre with −4 e over the five
   ratios, and 0.68 % at 0.7 with −8 e. A remedy that adds an odd term alone would not suffice.

## The spike's own answer

The spike's session then added a section, *After the independent check*, to its report at
`87110b6`, changing no mark, crossover or stored result.

- **It reproduced every number of the four caveats** from its own tables, and ran the three
  skipped gates itself on the open mesh and the 75 blocked meshes: 76 of 76 pass
  (`results/gates.csv`). The pilot's halved and doubled-reservoir meshes were not gated.
- **It did not reproduce one minor figure.** The checker's cubic spline put O1's error at 0.3 at
  0.502 kT against the mark of 0.5; the session's gives 0.499. The state is *undecided* by either.
- **It corrected a table of its own.** The odd part it had reported was the whole blockade's, so
  at 0.5 and 0.7 it included the uncharged sphere's own odd part. The charge's own odd part at
  ±6.5 nm with −4 e grows only from 0.21 to 0.33 % over the five ratios.
- **It measured the model's screening length** at 0.599 nm against the classical 0.542 nm; Henry's
  function then falls by 0.3 to 1.2 %.

## What the result means, with the caveats

- **For BD-1's force.** The flow's part from the open pore is good to 0.03 kT up to a ratio of 0.3
  and to 0.2 kT at 0.5. The charge's part is the weak one, by 6 to 10 % of its step even for small
  analytes, and its error grows with bias and at least with charge. The open pore therefore serves
  the hydrodynamic part widely and the electric part for weakly charged analytes at low bias; the
  crossover of 0.2 is a statement about this pore and these conditions, not a size limit.
- **For BD-1's current.** A charged analyte needs blocked-pore tables. For an uncharged sphere at
  +50 mV the slice formula with its factor of 3/2 holds at every ratio inside the lumen.
- **The result stays provisional** until Phase 11 validates the forces, as the brief says.
