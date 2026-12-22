# Spike 2 — the 1D reduced-order model's ranking against 2D ePNP-NS: brief

**Status:** second draft of 22 December 2026, revised after an independent review of the first
(Opus 5.6 at high effort, the same day), awaiting the author's approval of its marks. The approval
is recorded here in a commit made before any reference solve of the factorial runs, and the file is
not edited afterwards; the spike's report records every departure from it. Planning only, not
normative requirements: `SPECIFICATION.md` always governs.

This is Spike 2 of [00-overview.md](../../00-overview.md), the pilot of the five. It gates the
multi-fidelity pre-filter of Tier B Level 1 in Wave 2
([reverse-design-tier-b.md](../../reverse-design-tier-b.md),
[01-project-replan-input.md](../../01-project-replan-input.md)).

## The question

Does a 1D model, a radial Poisson–Boltzmann double layer with a Maxwell–Hall access resistance at
each mouth, rank cylindrical pore designs as 2D ePNP-NS ranks them, closely enough that a Level 1
optimiser may discard candidates on the 1D model alone, and better than a one-line index does? The
spike measures rank agreement. It does not ask whether the 1D model predicts absolute values, and it
does not ask whether either model matches experiment.

**What a verdict covers.** Uniformly charged straight cylinders at one bias, with the access term of
an uncharged pore. It says nothing about a shaped pore, a wall charge that varies along the axis, or
rectification, which a model of resistances in series cannot show at all. A pass admits the
pre-filter to Wave 2's plan for parametric cylinders and names a shaped-pore comparison as the
condition for more.

## The design set

The reference is the validated `epnp-ns` model on `willems2020_nacl` with every correction on,
`solid_permittivities: {membrane: 3.2}` and no switch away from the validated default, so that each
run's manifest lists no deviation (`FR-25`). Each design is a cylindrical pore with a uniform wall
charge (`boundary_conditions.wall_charge_C_m2`) at +50 mV with `cis` grounded, on a full factorial
of 450 designs:

| Parameter | Levels |
|---|---|
| NaCl concentration `c₀` | 0.01, 0.03, 0.1, 0.3, 1.0 M |
| Pore radius `R` | 0.5, 0.75, 1, 2, 3.5, 5 nm |
| Wall charge `σ` | −0.1, −0.03, −0.01, 0, +0.03 C/m² |
| Membrane thickness `L` | 4, 6, 12 nm |

The thinnest membrane is 4 nm and not 3 nm, because at 2 and 3 nm `CylinderPore.name_edges` names
the upper mouth of a wide pore an electrode and every such solve aborts; that fault is reported
apart from this spike.

Three observables are compared, as the code defines them: the conductance `G = I/V` at the applied
bias, the cation transport number `t₊ = I₊/(I₊ + I₋)` with convection, and the electro-osmotic flow
rate `Q` in m³/s (`current`, `transport_numbers`, `eof_rate`).

**The reference is settled by a pilot before the factorial runs.**

- **The wall:** `wall_h_nm: auto`, which is `NUM-30`'s `min(0.05 nm, λ_D/5)`. The first draft's
  0.35 nm lost five narrow pores at low salt to gate aborts that 0.05 nm solved.
- **The reservoir:** its radius is `max(20 nm, 10 λ_D, 100 / (π [L/(πR²) + 1/(2R)]))`, which keeps
  the access resistance that a finite reservoir cuts off below about 1 % of the pore's total.
- **The order:** within each concentration, radius and thickness, the wall charge is swept outwards
  from zero so that the sweep's warm start carries each design to the next (`FR-17`). Cold starts at
  −0.1 C/m² and 0.5 nm failed the positivity gate in the review's probes.
- **The pilot:** twelve designs, the eight corners of concentration, radius and thickness at
  −0.1 C/m² and four at the centre, each with `nanopnp mesh-error` and one solve at twice the
  reservoir. The reference is accepted where the mesh-error estimate and the reservoir's doubling
  each move `G` by at most 1 %, `t₊` by at most 0.005 and `Q` by at most 3 %. Those three numbers are
  then the *reference error* of each observable. If a pilot design misses them, the session refines
  once, for the whole set; if it still misses, the spike stops and reports to the parent session.
  A pilot design that aborts at a gate is noted and replaced by the same design at −0.03 C/m².
- **A design that aborts at a gate** is recorded as infeasible with the gate's name, counts as
  missing from its cell, and is never replaced by a number from a relaxed gate.

## The models compared

The session fits no parameter of any model to the reference set.

**Baselines.** V0 is bulk Maxwell–Hall as `VER-17` states it, `G = κ₀ [L/(πR²) + 1/(2R)]⁻¹`, with
`κ₀` from the mobilities at infinite dilution, the bulk `t₊` and no flow. Three one-line indices
stand for the ranking a model-free rule gives: `|σ|/(c₀R)` for normalised `G`, `−σ/(c₀R)` for `t₊`
and `−σR` for `Q`.

**V1.** The non-linear radial Poisson–Boltzmann profile `φ(r)` of the cylinder, with
`ε_f ∂φ/∂r = σ` at the wall, no field in the membrane, and `c_i(r) = c₀ exp(−z_i φ/V_T)`.
Properties are those at infinite dilution.

- *Flow:* the Stokes balance under the lumen's axial field `E`, with no slip, gives
  `u(r) = −ε E ∫ φ′(s)/η ds` from `r` to `R`, and `Q` is its integral over the section, multiplied
  by `1/(1 + 3πR/(8L))` for the hydrodynamic resistance of the two mouths in series with the lumen.
- *Conduction:* each ion's conductance per length, `g_i`, is its migration plus the charge it
  carries in `u(r)`, integrated over the section. Each ion then has its own series,
  `G_i = [L/g_i + 1/(2R κ_i)]⁻¹` with `κ_i` its bulk conductivity, so that `G = G₊ + G₋` and
  `t₊ = G₊/G`.
- *The lumen's field:* `E = (V/L) · (L/g)/(L/g + 1/(2Rκ))`, with `g` and `κ` summed over the ions.

**V2.** V1 with every bulk property at `c₀` taken from the corrections file through nanopnp's
materials interface, and each ion's profile set by its own zero-flux balance, that is by its own
ratio of mobility to diffusivity at `c₀` in place of `V_T` (`PHY-14`).

**V3.** V2 with `PHY-10`'s factors evaluated locally inside the radial integrals: the wall factors
at `d = R − r` and the concentration factors at the local mean concentration. It carries no steric
term, which the report states as a limit.

**Checks before any comparison**, with the wall factors off for V3: at zero wall charge each variant
returns V0 to 1 % under the same properties; at a wall potential below `0.1 V_T` the profile is the
Debye–Hückel Bessel solution to 1 %; and at `R/λ_D = 200`, off the design set, the lumen's flow is
the Helmholtz–Smoluchowski value to 1 %. V3 with its wall factors on is checked at zero charge
against the section's integral of the ion wall factor. The models' code and the checks' output are
committed before the factorial's reference is scored.

A variant beyond these is exploratory and cannot carry the verdict; one that corrects the access
term for surface conduction is welcome there, from a primary source the session has verified.

## Marks

**Definitions.** A *cell* is one concentration and one radius, 15 designs. A cell is scored on an
observable where at least 10 designs are feasible and the reference's range, largest less smallest,
is at least five times that observable's reference error. `G` is ranked after division by V0's
value. Designs at zero wall charge are left out of every measure on `Q`. Spearman's ρ uses average
ranks for ties. *Pooled* means over all feasible designs of the range judged.

**Coverage.** A range is judged only if at least four fifths of its cells are scored on `G` and on
`t₊`, with one or more at each of its concentrations and each of its radii. Otherwise the verdict on
that range is *inconclusive*, and the fault is the reference's.

**The filter's objectives**, each within one concentration (90 designs): the largest `G`/V0; the
largest `t₊`; the largest `Q`; and the largest `t₊` among designs whose `G` is at least that
concentration's median, where the model's own `G` decides which designs it admits. For each, *recall*
is the share of the reference's best 9 found in the model's best 27, and *regret* is the reference's
best value less the best reference value among those 27, over the reference's range.

| Mark | Measure | Passes at |
|---|---|---|
| M1 | ρ of `G`/V0 | ≥ 0.90 pooled; median over scored cells ≥ 0.80; no scored cell below 0.50 |
| M2 | ρ of `t₊` | ≥ 0.90 pooled; median over scored cells ≥ 0.80 |
| M3 | ρ of `Q` | ≥ 0.85 pooled; median over scored cells ≥ 0.70 |
| M4 | The four objectives | Mean recall over concentrations ≥ 0.90 and regret ≤ 0.05 at every concentration, for the first, second and fourth |
| M5 | Advantage over the indices | The variant's pooled ρ exceeds its index's on `G`/V0, and on `t₊` or `Q`, the 95 % interval of each difference excluding zero under a paired bootstrap over designs (2,000 resamples, seed 2) |
| M6 | Median cost of one evaluation on one thread, NumPy and SciPy alone (`CON-07`) | ≤ 50 ms |

The report also gives, outside the verdict, each model's error in `G`, `t₊` and `Q` as the median
and the 95th percentile of the logarithm of its ratio to the reference, against the lumen's share of
the resistance, and M4's third objective.

**The verdict** is given for exactly two ranges, the whole set and the radii of 1 nm and above, and
for the simplest of V1 to V3 that meets every mark of its class on the range; all three are reported.

- **Pass:** M1, M2, M4, M5 and M6. Wave 2 plans the 1D model as the pre-filter on that range.
- **Pass without advantage:** M1, M2, M4 and M6 but not M5. Ranking cylinders needs no 1D model;
  Wave 2 does not plan one on this evidence, and the shaped-pore comparison decides.
- **Fail:** otherwise. Wave 2 plans Level 1 without the pre-filter.

M3 decides only whether objectives on the flow may use the pre-filter.

## Rules of the spike

- The session changes nothing under `src/`, `tests/`, `data/`, `specification/` or `knowledge/`, and
  adds no dependency. Its files live in this folder.
- Reference solves go through the public interface (`nanopnp.Case`, `Session`, the sweep), one
  thread each.
- No fitted coefficient is written into the scripts; each comes from the corrections file.
- The session scores each model once. A change to a model after its scores are seen is the repair
  of a bug or nothing, and the report lists each.
- A physics choice this brief leaves open is recorded as a choice, with its reason. Where the brief
  contradicts itself or cannot be followed, the session stops and reports to the parent session.
- **Budget:** one session and 16 core-hours of reference solves, the pilot included.

## What the session hands back

`rom.py`, `reference.py` and `score.py`; `results/reference.csv` with each run's manifest hash and
`results/rom.csv`; and `report.md`, which gives the nanopnp commit, the pilot's numbers, each mark's
number and verdict on both ranges, the map of scored, unscored and infeasible cells, and what the
result means for the 18 December Tier B row on Level 1. It commits on its own branch, opens no pull
request, and messages the parent session with the verdict and every departure from this brief. The
parent session has the result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
