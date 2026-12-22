# Spike 3 — the open pore's fields against explicit blocked-pore solves, for BD-1: brief

**Status:** third draft of 22 December 2026, revised after an independent review of the first and
that reviewer's second pass on the next (Opus 5.6 at high effort, the same day), awaiting the
author's approval of its marks. The approval
is recorded here in a commit made before any measured solve of the spike runs, and the file is not
edited afterwards; the spike's report records every departure from it. Planning only, not normative
requirements: `SPECIFICATION.md` always governs.

This is Spike 3 of [00-overview.md](../../00-overview.md). It feeds BD-1 of
[multiscale-bd-md-qc.md](../../multiscale-bd-md-qc.md) and Wave 1 of
[01-project-replan-input.md](../../01-project-replan-input.md).

## The question

BD-1 needs the force on an analyte at each axial position, and the current with the analyte there,
for every bias and analyte charge a user asks for. One ePNP-NS solve with the analyte embedded gives
one position at one bias and one charge. Up to what ratio of the analyte's radius to the pore's can
both be had instead from the open pore's fields and one linear Stokes solve for each position? The
multiscale note guesses 0.3 and says that no source gives the ratio.

**What a verdict covers.** A sphere on the axis of a uniformly charged cylinder, in nanopnp's own
model on both sides of the comparison. The forces of `FR-21` and `FR-22` are verified against closed
forms (`VER-19` to `VER-22`) and not yet validated against PlyAB (`VAL-12` to `VAL-14`, `OPN-03`), so
the result is provisional until Phase 11 validates them: it says where the cheap route departs from
the model, and not where either departs from an experiment.

**What was seen before these marks were set.** The reviewer's probes solved the reference at the
centre of the lumen at the five ratios at +50 mV, with 0 e at each, −4 e at all but 0.2 and −8 e
at 0.2 and 0.3, and at a few positions at and beyond a mouth, and computed both force routes and
both current routes there. Those numbers shaped
L1's allowance, L3 and the route C2. No landscape of a route has been compared with the
reference's.

## The case

The pore follows the reference-shaped case of `tests/tier2/physics/test_force_convergence.py`: a
cylinder of radius 4.5 nm in a 13 nm membrane, a wall charge of −0.02 C/m², 0.3 M NaCl, `epnp-ns` on
`willems2020_nacl` with every correction on under the default ladder, an analyte of permittivity 20,
and the wall distance taken to the pore's wall alone (`PHY-02`). It departs from that benchmark in
three things, each on purpose: the reservoir is 30 nm, so that a sphere 14 nm from the centre stays
clear of the outer boundary; the membrane's permittivity is `PHY-20`'s 3.2; and the body is a sphere.

| Parameter | Values |
|---|---|
| Sphere radius over pore radius | 0.1, 0.2, 0.3, 0.5, 0.7 (radii of 0.45 to 3.15 nm) |
| Axial position of the centre | 0, ±2, ±4, ±5.5, ±6.5, ±7.5, ±10, ±14 nm |
| The five conditions: bias, and analyte charge as a smeared volume charge | +50 mV with 0, −4 and −8 e; +25 mV and +100 mV with −4 e |

The condition of −8 e is left out at the ratio 0.1, where the sphere's charge fails the packing
gate. That leaves 360 blocked-pore solves, the *reference*. Each gives `F^em`, `F^hd`, their sum `F`
and the current (`NUM-28`, `NUM-29`).

**The session builds the geometry itself.** The case file takes no analyte before v0.12, and
`PoreWithAnalyte` refuses a body that reaches a pore's mouth, so the library's builder serves 27 of
the 75 geometries. The session writes its own in the spike's folder: the lumen and both reservoirs
fused into one fluid face, the sphere subtracted from it, and fluid, sphere and membrane glued in
that order, which the first draft's reviewer found to extract the force at every position. At the
centre of the lumen its forces agree with those on `mesh_pore_with_analyte`'s mesh within 0.02 pN.

**The measures.**

- The *landscape* is `ΔU(z) = −∫ F dz` from the position at −14 nm, by the trapezoidal rule on the
  fifteen positions, in units of `kT`. The reference and every route share that rule, so its own
  error cancels in a difference of landscapes and stays in a landscape reported alone.
- The *step* of a landscape is `ΔU(+14 nm) − ΔU(−14 nm)`, with its sign.
- The *blockade* is one less the current over the open pore's at the same bias.

**The reference is settled by a pilot.** The session picks one mesh for all blocked solves, and for
each ratio the shell of `NUM-28`'s extension. On that mesh the domain and surface routes agree
within `NUM-29`'s 0.1 pN at every pilot point; the landscape at the ratio 0.5 with −4 e at +50 mV
moves by at most 0.1 `kT` anywhere when every mesh size is halved; and at three more points, each at
+50 mV, that halving moves the force by at most 0.03 pN and the blockade by at most 0.001: the ratio
0.7 with −4 e at +6.5 nm, the ratio 0.2 with −8 e at the centre, and the ratio 0.1 with −4 e at the
centre. At those three points a doubling of the reservoir moves the force by at most 2 %: a larger
reservoir takes more of the bias, and the routes share the reference's reservoir, so that shift is
common to both sides. The *reference error* is then 0.1 `kT` on a landscape and 0.001 on a
blockade. If no mesh within the budget reaches these,
the spike stops and reports to the parent session. A force extraction that fails on a converged
solve is repaired by its shell and is not an aborted solve.

## The routes compared

Each route takes the open pore's solution and, for each radius and position, one linear Stokes
solve, the *unit solve*, which the session writes directly on the backend: the sphere moves along
the axis at unit velocity, the pore's wall and the membrane hold the fluid, the reservoirs' outer
boundaries are free of traction, no electrical force acts, and the viscosity is the open pore's
field at +50 mV, used for every bias. Its drag gives `γ(z)`, and its velocity field is `û`. The open
pore's fields are carried to the unit solve's mesh in a way the session chooses and records, and
that returns the open pore's flow rate and the drop of its potential along the lumen within 0.5 %. The session fits nothing to the
reference.

- **The mobility** `μ_e` of a sphere of radius `a` and charge `q` is Henry's, `(2εζ/3η) f(κa)`, with
  Ohshima's form of `f`; `ε` and `η` are the corrections file's at 0.3 M with no wall factor; and `ζ`
  is the mean potential over the sphere's surface in an equilibrium `epnp-ns` solve of the sphere
  alone, in a ball of electrolyte whose radius is the larger of ten sphere radii and the sphere's
  radius plus fifteen Debye lengths.
- **O1, the drift route:** `F = γ(z) [ū_z + μ_e Ē_z]`, with `ū_z` and `Ē_z` the open pore's axial
  velocity and field averaged over the volume the sphere would occupy.
- **O2, the reciprocal route:** the flow's part of O1 is replaced by `+∫ f·û dV` over the fluid
  outside the sphere, with `f = ρ_ion E` the open pore's body force: the force a body force exerts on
  a held body in Stokes flow. The charge's part stays `γ(z) μ_e Ē_z`.
- **The current's routes.** C1 raises the lumen's resistance by the volume the sphere excludes,
  `ΔR = ∫ [1/(κ π (R² − a(z′)²)) − 1/(κ π R²)] dz′` over the part of the sphere inside the lumen,
  with `a(z′)` the sphere's radius at that height and `κ = I L / (π R² ΔV)`, where `ΔV` is the drop
  of the open pore's potential between the lumen's two end sections, each averaged over its area.
  C2 is C1 with `ΔR` multiplied by 3/2, the factor by which a small insulating sphere distorts a
  uniform field; the reviewer's probes at the centre suggested it, which the report states.

**A diagnostic, outside the verdict.** The charge's part is also computed as `q Ē_z` on the sphere
plus `∫ ρ_cloud E·û dV`, with `ρ_cloud` the double layer's charge in the sphere-alone solve and `E`
the open pore's field: the sphere's own cloud weighted with `û` in place of the free mobility
multiplied by a confined drag.

**Checks before any comparison.**

- The unit solve, with a uniform viscosity, for a sphere on the axis of a tube of radius 4.5 nm and
  length 40 nm whose ends hold the fluid, returns a drag of 2.37 and 5.95 times `6πηa` at the ratios
  0.3 and 0.5, each within 2 %. The first draft's reviewer computed those two numbers with a solve of
  its own. The session also compares them with the wall correction of a primary source it can read,
  and reports the comparison; `happel1983` is held as metadata only.
- On one blocked solution, at the ratio 0.3, `+∫ f·û dV` with that solution's own body force and
  viscosity returns its `F^hd` within 2 %.
- `f(κa)` is 1 at `κa` of 0.01 and 1.5 at 1,000, each within 1 %, and `2f/3` is 0.676, 0.711 and
  0.885 at `κa` of 0.50, 2.08 and 16.47 (`knowledge/05-analyte-and-forces/`, the Tier 2 evidence).

The routes' code and the checks' output are committed before the reference is compared.

## Marks

For each ratio, a force's route is judged on L1 and L2 and a current's route on L3, against the
reference on the same positions.

| Mark | Measure | A route holds at a ratio when |
|---|---|---|
| L1, the landscape | For each condition, the largest difference of `ΔU` from the reference's over the positions | In every condition, at most `min(1, max(0.5, S/2))` `kT`, with `S` the largest size of the reference's landscape in that condition, which is also the error of a route that predicts no force |
| L2, the trends | The step, across the charges at +50 mV and across the biases at −4 e | The route's step has the reference's sign wherever the reference's exceeds 0.5 `kT` in size, and the route orders the steps as the reference does in both sets wherever two reference steps differ by more than 0.5 `kT` |
| L3, the current | The difference of the blockade from the reference's, over the conditions and the positions at which the whole sphere lies inside the lumen | At most a fifth of the reference's blockade wherever that exceeds 0.02, and at most 0.004 elsewhere |

- **Flat landscapes.** A ratio at which no condition's reference landscape exceeds 1 `kT` in size
  holds L1 untested, and the report says so.
- **Undecided.** A ratio is *undecided* where a measure of L1 lies within 0.1 `kT` of its mark;
  where a step of the route that L2 reads for its sign lies within 0.1 `kT` of zero, or two that it
  orders lie within 0.1 `kT` of each other; or where a measure of L3 lies within the larger of 0.001
  and a tenth of its mark. A ratio that fails any measure outside its undecided band fails, whatever
  its other measures.
- **The mouths and the reservoirs.** L3 leaves out the positions at which the sphere reaches a mouth
  or lies outside, where both current routes give almost no blockade and the reference still shows
  one. The report gives the reference's blockade and each route's there, apart.

**Reported, outside the verdict:** the largest difference of `F` in pN, and the reference's largest
`|ΔU|` and step, for each ratio, condition and route; the flow's part, which is the uncharged
sphere's force, and the charge's part, which is the difference from it, each against the route's own
part; the diagnostic's charge part; `γ(z)` over `6π η₀ a`; the reference's `F^em` and `F^hd` apart;
and each crossover at +25, +50 and +100 mV taken alone.

**The verdict** is a *crossover* for each of O1, O2, C1 and C2: the largest ratio at which the route
holds, and holds at every smaller ratio that was judged. A ratio with an aborted solve among its
positions is not judged, and is passed over. A route that fails at the smallest ratio judged has no
crossover. Where any ratio is undecided the crossover is a range: its lower end is the crossover
with every undecided ratio counted as failing, which may be none, and its upper end the crossover
with every one counted as holding. The plan takes the lower end.

- **The better force route's crossover is 0.3 or above:** BD-1 is planned on that route up to its
  crossover, with blocked-pore tables above it; where both routes reach the same ratio, the plan
  takes the simpler, O1.
- **It is 0.1 or 0.2:** BD-1's open route serves small analytes alone, and its plan rests on
  blocked-pore tables, which Phase 11's sweep over positions supplies (`FR-22`).
- **Neither force route has one:** BD-1 is planned on blocked-pore tables throughout, and the report
  says which part fails: the flow's, the charge's, or the field's distortion by the sphere.

The current's crossovers say, in the same way, from what ratio BD-1's current trace needs the
blocked pore's current.

## Rules of the spike

- The session changes nothing under `src/`, `tests/`, `data/`, `specification/` or `knowledge/`, and
  adds no dependency. Its files live in this folder. It builds its solves on the library and the
  backend, as the Tier 2 benchmarks do, and writes no fitted coefficient into its code.
- Every solve runs on one thread. A blocked solve that aborts at a gate is recorded with the gate's
  name.
- Each route is compared once. A change to a route after its comparison is seen is the repair of a
  bug or nothing, and the report lists each.
- A physics choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.
- **Budget:** one session and 30 core-hours of solves, the pilot included.

## What the session hands back

The scripts that build, solve and compare; `results/` with the reference's forces and currents, the
routes' and `γ(z)`, each with the nanopnp commit; and `report.md`, which gives the pilot's numbers,
the checks' output, each mark by ratio and route, the four crossovers, the reported measures, and
what the result means for the multiscale note's guess of 0.3 and for the decision log's row *BD-1
promises trends, after Phase 11*. It commits on its own branch, opens no pull request, and messages
the parent session with the crossovers and every departure from this brief. The parent session has
the result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
