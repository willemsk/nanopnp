# Spike 2 — the 1D reduced-order model's ranking against 2D ePNP-NS: brief

**Status:** third draft of 22 December 2026, revised after an independent review of the first and
that reviewer's second pass on the next (Opus 5.6 at high effort, the same day), awaiting the
author's approval of its marks. The approval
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
- **The reservoir:** its radius `R_res` is `max(20 nm, 10 λ_D, 100 / (π [L/(πR²) + 1/(2R)]))`,
  20 to 211 nm over the set, which keeps the access resistance that a finite reservoir cuts off
  at about 1 % of the pore's total. The element size is `maxh_nm = max(4, R_res/20)`.
- **The order:** within each concentration, radius and thickness, the wall charge is swept outwards
  from zero so that the sweep's warm start carries each design to the next (`FR-17`). At radii of
  1 nm and below the sweep also solves −0.02, −0.04, −0.055, −0.07 and −0.085 C/m², as stepping
  stones that are not scored: without them the step from −0.03 to −0.1 C/m² failed the positivity
  gate in the review's probes, and with them every probe solved. A wider pore whose sweep aborts at a
  step is swept again with them.
- **The pilot:** twelve designs, the eight corners of concentration, radius and thickness at
  −0.1 C/m² and four at the centre, each with `nanopnp mesh-error` and one solve at twice the
  reservoir. `mesh-error` starts cold, so a narrow corner is checked by repeating its charge sweep at
  each of `mesh-error`'s mesh sizes. The reference is accepted where `mesh-error`'s bar, not its
  smaller estimate, and the reservoir's doubling each move `G` by at most 1 %, `t₊` by at most 0.005
  and `Q` by at most 3 %. These three limits are the *reference error* of each observable from then
  on, the two relative ones taken on the median magnitude of the designs compared. If a pilot design misses a limit,
  the session refines once, for the whole set; if it still misses, the spike stops and reports to
  the parent session. A pilot design that still aborts at a gate is noted and replaced by the same
  design at −0.03 C/m².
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
  carries in `u(r)`, integrated over the section. That `u(r)` is taken without the mouths' factor,
  which is a choice of this brief and not a result. Each ion then has its own series,
  `G_i = [L/g_i + 1/(2R κ_i)]⁻¹` with `κ_i` its bulk conductivity, so that `G = G₊ + G₋` and
  `t₊ = G₊/G`.
- *The lumen's field:* `E = (V/L) · (L/g)/(L/g + 1/(2Rκ))`, with `g` and `κ` summed over the ions.

**V2.** V1 with every bulk property at `c₀` taken from the corrections file through nanopnp's
materials interface, and each ion's profile set by its own zero-flux balance: `D_i/μ_i` at `c₀`,
as a voltage, stands in place of `V_T` in that ion's exponent (`PHY-14`).

**V3.** V2's profile and V2's permittivity, with `PHY-10`'s factors on the mobilities and the
viscosity evaluated locally inside the section's integrals: the wall factors at `d = R − r` and the
concentration factors at the local mean concentration. The viscosity then stays inside the flow's
integral. It carries no steric term and no local permittivity, which the report states as limits.

**Checks before any comparison**, with V3's wall factors and local concentration factors off: at
zero wall charge each variant returns V0 to 1 % under the same properties; at a wall potential
below `0.1 V_T` the profile is the Debye–Hückel Bessel solution to 1 %, at the variant's own
screening length, which for V2 and V3 is `κ² = F c₀ (μ₊/D₊ + μ₋/D₋)/ε`; and at that wall potential
and `R` of 1,000 screening lengths, off the design set, the lumen's flow is the
Helmholtz–Smoluchowski value to 1 %. V3 with its factors on is checked at zero charge against the
section's integral of the ion wall factor. The models' code and the checks' output are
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

**The filter's objectives**, each within one concentration of the range judged: the largest `G`/V0;
the largest `t₊`; the largest `Q`; and the largest `t₊` among the designs *admitted*, those whose
`G` is at least the median, the reference admitting on its own `G` and median and a model on its
own. For the first three every feasible design is admitted. The *best* are the first tenth, rounded
up, of the designs the reference admits, and a *near-best* design is any of those it admits whose
reference value is no more than one reference error below the last of the best. The model *keeps* the first three tenths, rounded up, of
the designs it admits, and only a kept design that the reference also admits counts. *Recall* is the
count of kept near-best designs over the count of the best, capped at 1. *Regret* is the reference's
best value less the best reference value among the kept, over the reference's range on its admitted
designs, and is 1 where none counts.

| Mark | Measure | Passes at |
|---|---|---|
| M1 | ρ of `G`/V0 | ≥ 0.90 pooled; median over scored cells ≥ 0.80; no scored cell below 0.50 |
| M2 | ρ of `t₊` | ≥ 0.90 pooled; median over scored cells ≥ 0.80 |
| M3 | ρ of `Q` | ≥ 0.85 pooled; median over scored cells ≥ 0.70 |
| M4 | The four objectives | Mean recall over concentrations ≥ 0.90 and regret ≤ 0.05 at every concentration, for the first, second and fourth |
| M5 | Advantage over the index on `G`/V0 | The variant's pooled ρ exceeds the index's by at least 0.03, the 95 % interval of the difference excluding zero under a paired bootstrap over designs (2,000 resamples, seed 2) |
| M6 | Median cost of one evaluation on one thread, NumPy and SciPy alone (`CON-07`) | ≤ 50 ms, with the Tier B note's 10 ms reported against |

The report also gives, outside the verdict: each model's error in `G`, `t₊` and `Q` as the median
and the 95th percentile of the logarithm of its ratio to the reference, against the lumen's share of
the resistance; M4's third objective; every measure of M1 to M4 for V0 and for each index beside the
variants'; and M5's difference on `t₊` and on `Q`.

**The verdict** is given for exactly two ranges, the whole set and the radii of 1 nm and above. On
each it is the best class that any of V1 to V3 reaches, named with the simplest variant that reaches
it; all three are reported.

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
