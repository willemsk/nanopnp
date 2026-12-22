# Spike 3 — the open pore's fields against explicit blocked-pore solves, for BD-1: brief

**Status:** first draft of 22 December 2026, awaiting an independent review and then the author's
approval of its marks. The approval is recorded here in a commit made before any measured solve of
the spike runs, and the file is not edited afterwards; the spike's report records every departure
from it. Planning only, not normative requirements: `SPECIFICATION.md` always governs.

This is Spike 3 of [00-overview.md](../../00-overview.md). It feeds BD-1 of
[multiscale-bd-md-qc.md](../../multiscale-bd-md-qc.md) and Wave 1 of
[01-project-replan-input.md](../../01-project-replan-input.md).

## The question

BD-1 needs the force on an analyte at each axial position, and the current with the analyte there,
for every bias and analyte charge a user asks for. One ePNP-NS solve with the analyte embedded gives
one position at one bias and one charge. Up to what ratio of the analyte's radius to the pore's can
both be had instead from the open pore's fields and one linear Stokes solve for each position, which
serve every bias and charge at once? The multiscale note guesses 0.3 and says that no source gives
the ratio.

**What a verdict covers.** A sphere on the axis of a uniformly charged cylinder, in nanopnp's own
model on both sides of the comparison. The forces of `FR-21` and `FR-22` are verified against closed
forms (`VER-19` to `VER-22`) and not yet validated against PlyAB (`VAL-12` to `VAL-14`, `OPN-03`), so
the result is provisional until Phase 11 validates them: it says where the cheap route departs from
the model, and not where either departs from an experiment.

## The case

The pore is the reference-shaped case of `tests/tier2/physics/test_force_convergence.py`, built
through the library as that benchmark builds it, because the case file takes no analyte before
v0.12: a cylinder of radius 4.5 nm in a 13 nm membrane, a wall charge of −0.02 C/m², 0.3 M NaCl,
`epnp-ns` on `willems2020_nacl` with every correction on under the default ladder, permittivities
of 3.2 for the membrane and 20 for the analyte, the wall distance taken to the pore's wall alone
(`PHY-02`), and a reservoir of 30 nm.

| Parameter | Values |
|---|---|
| Sphere radius over pore radius | 0.1, 0.2, 0.3, 0.5, 0.7 (radii of 0.45 to 3.15 nm) |
| Axial position of the centre | 0, ±2, ±4, ±5.5, ±6.5, ±7.5, ±10, ±14 nm |
| Bias and analyte charge, as a smeared volume charge | +50 mV with 0, −4 and −8 e; +25 mV and +100 mV with −4 e |

That is 375 blocked-pore solves, the *reference*. Each gives `F^em`, `F^hd`, their sum `F` and the
current (`NUM-28`, `NUM-29`). The landscape is `ΔU(z) = −∫ F dz` from the most `trans` position, by
the trapezoidal rule on the fifteen positions, in units of `kT`; the *residual current* is the
current over the open pore's at the same bias.

**The reference is settled by a pilot.** The session picks one mesh for all blocked solves, on which
the domain and surface routes agree within `NUM-29`'s 0.1 pN at every pilot point, and on which the
landscape at the ratio 0.5 with −4 e at +50 mV moves by at most 0.25 `kT` anywhere when every mesh
size is halved. That 0.25 `kT` is the reference's error. If no mesh within the budget reaches it,
the spike stops and reports to the parent session.

## The routes compared

Each route takes the open pore's solution at the bias, and for each radius and position one linear
Stokes solve, the *unit solve*: the sphere moves along the axis at unit velocity, the pore's wall
and the membrane hold the fluid, the reservoirs' outer boundaries are as the model has them, no
electrical force acts, and the viscosity is the open pore's field. Its drag gives `γ(z)`, and its
velocity field is `û`. The session fits nothing to the reference.

- **The mobility** `μ_e` of a sphere of radius `a` and charge `q` is Henry's, `(2εζ/3η) f(κa)`, with
  Ohshima's form of `f` as `VER-21`'s test takes it, the bulk's `ε` and `η`, and `ζ` read from an
  equilibrium solve of the sphere alone in the bulk electrolyte as the mean potential over its
  surface.
- **O1, the drift route:** `F = γ(z) [ū_z + μ_e Ē_z]`, with `ū_z` and `Ē_z` the open pore's axial
  velocity and field averaged over the volume the sphere would occupy.
- **O2, the reciprocal route:** the flow's part of O1 is replaced by `∫ f·û dV` over the fluid
  outside the sphere, with `f = ρ_ion E` the open pore's body force: the force a body force exerts on
  a held body in Stokes flow. The electrophoretic part stays `γ(z) μ_e Ē_z`.
- **The current's route:** the open pore's current with the lumen's resistance raised by the volume
  the sphere excludes, `ΔR = ∫ [1/(κ π (R² − a(z′)²)) − 1/(κ π R²)] dz′` over the part of the sphere
  inside the lumen, `a(z′)` the sphere's radius at that height and `κ` the lumen's mean conductivity
  in the open pore.

**Checks before any comparison.** The unit solve returns the drag of a sphere on the axis of a long
tube of uniform viscosity, at the ratios 0.3 and 0.5, within 2 % of the wall correction in Happel and
Brenner (1983), from the source itself. On one blocked solution, at the ratio 0.3, `∫ f·û dV` with
that solution's own body force and viscosity returns its `F^hd` within 2 %. And the mobility
returns `VER-21`'s check values. The routes' code and the checks' output are committed before the
reference is compared.

## Marks

For each ratio, each route is judged on three measures, against the reference on the same positions.

| Mark | Measure | A route holds at a ratio when |
|---|---|---|
| L1, the landscape | The largest difference of `ΔU` from the reference's over the positions, at +50 mV, for each of the three charges | At most 1 `kT` for each charge |
| L2, the trends | The *depth*, the largest `ΔU` less the smallest over the positions, across the three charges at +50 mV and across the three biases at −4 e | The route orders the three depths as the reference does in both sets, wherever two reference depths differ by more than 0.5 `kT` |
| L3, the current | The largest difference of the residual current from the reference's over the positions and the five conditions | At most 0.05 |

Also reported, outside the verdict: the largest difference of `F` in pN for each ratio and route;
`γ(z)` over `6π η₀ a` for each ratio; the reference's `F^em` and `F^hd` apart; and the share of
the difference that the uncharged sphere already shows, which is the flow's part alone.

**The verdict** is a ratio for each route and one for the current: the *crossover*, the largest
ratio at which the route holds L1 and L2, or the current's route holds L3, and holds at every
smaller ratio tested.

- **A route's crossover is 0.3 or above:** BD-1 is planned on that route up to its crossover, with
  blocked-pore tables above it; where both routes reach one, the plan takes the simpler, O1.
- **Both crossovers are 0.1 or 0.2:** BD-1's open route serves small analytes alone, and its plan
  rests on blocked-pore tables, which Phase 11's sweep over positions supplies (`FR-22`).
- **No route holds at 0.1:** BD-1 is planned on blocked-pore tables throughout, and the report says
  which part of the route fails: the flow's, the electrophoretic or the field's distortion by the
  sphere.

The current's crossover says, in the same way, from what ratio BD-1's current trace needs the
blocked pore's current.

## Rules of the spike

- The session changes nothing under `src/`, `tests/`, `data/`, `specification/` or `knowledge/`, and
  adds no dependency. Its files live in this folder. It builds its solves through the library, as
  the Tier 2 benchmarks do, and writes no fitted coefficient into its code.
- Every solve runs on one thread. A blocked solve that aborts at a gate is recorded with the gate's
  name; a ratio with an aborted solve among its positions has no landscape and is reported as not
  judged, and the crossover then stops below it.
- Each route is compared once. A change to a route after its comparison is seen is the repair of a
  bug or nothing, and the report lists each.
- A physics choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.
- **Budget:** one session and 30 core-hours of solves, the pilot included.

## What the session hands back

The scripts that build, solve and compare; `results/` with the reference's forces and currents, the
routes' and `γ(z)`, each with the nanopnp commit; and `report.md`, which gives the pilot's numbers,
the checks' output, each mark by ratio and route, the three crossovers, the reported measures, and
what the result means for the multiscale note's guess of 0.3 and for the decision log's row *BD-1
promises trends, after Phase 11*. It commits on its own branch, opens no pull request, and messages
the parent session with the crossovers and every departure from this brief. The parent session has
the result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
