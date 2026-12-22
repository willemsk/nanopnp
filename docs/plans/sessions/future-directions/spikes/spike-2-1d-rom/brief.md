# Spike 2 — the 1D reduced-order model's ranking against 2D ePNP-NS: brief

**Status:** draft of 22 December 2026, awaiting the author's approval of its marks. The approval is
recorded here in a commit made before any reference solve runs, and the file is not edited
afterwards; the spike's report records every departure from it. Planning only, not normative requirements:
`SPECIFICATION.md` always governs.

This is Spike 2 of [00-overview.md](../../00-overview.md), the pilot of the five. It gates the
multi-fidelity pre-filter of Tier B Level 1 in Wave 2
([reverse-design-tier-b.md](../../reverse-design-tier-b.md),
[01-project-replan-input.md](../../01-project-replan-input.md)).

## The question

Does a 1D model, a radial Poisson–Boltzmann double layer with a Maxwell–Hall access resistance at
each mouth, rank cylindrical pore designs as 2D ePNP-NS ranks them, closely enough that a Level 1
optimiser may discard candidates on the 1D model alone? The spike measures rank agreement. It does
not ask whether the 1D model predicts absolute values, and it does not ask whether either model
matches experiment.

## The design set

The reference is the validated `epnp-ns` model on `willems2020_nacl` with every correction on and no
switch away from the validated default, so that each run's manifest lists no deviation (`FR-25`).
Each design is a cylindrical pore with a uniform wall charge (`boundary_conditions.wall_charge_C_m2`)
at +50 mV, on a full factorial of 450 designs:

| Parameter | Levels |
|---|---|
| NaCl concentration | 0.01, 0.03, 0.1, 0.3, 1.0 M |
| Pore radius `R` | 0.5, 0.75, 1, 2, 3.5, 5 nm |
| Wall charge | −0.1, −0.03, −0.01, 0, +0.03 C/m² |
| Membrane thickness | 3, 6, 12 nm |

Three observables are compared: the conductance `G`, the cation transport number `t₊` and the
electro-osmotic flow rate (`current`, `transport_numbers`, `eof_rate`).

**The reference's quality comes first.** Probe solves on 22 December 2026 took 9 to 16 s each on one
thread at `maxh_nm: 4`, `wall_h_nm: 0.35` and a 10 to 20 nm reservoir. At that mesh the 0.5 nm pore
in 0.01 M aborted at the gate that compares the two current routes (exit code 4), and the 0.1 M and
1 M probes warned that the wall size is coarser than `λ_D/5`. The spike therefore starts each
reference mesh at `wall_h_nm = min(0.35, λ_D/5)`, picks each reservoir so that doubling it moves `G`
by less than 1 % on a subset, and runs `nanopnp mesh-error` on at least twelve designs spread over
the factorial. A design that still aborts at a gate is recorded as infeasible with the gate's name
and is never replaced by a number from a relaxed gate.

## The 1D model's variants

The variants are fixed here, and the spike fits no parameter of any of them to the reference set.

- **V0, the baseline:** bulk Maxwell–Hall alone, with Hall's access term as `VER-17` states it; bulk
  `t₊`; no flow.
- **V1:** the non-linear radial Poisson–Boltzmann profile of the charged cylinder, its ionic
  conduction with the electro-osmotic convection of the double layer's charge, the Stokes flow that
  profile drives, and V0's access term in series.
- **V2:** V1 with the bulk properties at the reservoir's concentration taken from the corrections
  file through nanopnp's own materials interface.
- **V3:** V2 with `PHY-10`'s wall functions inside the radial integrals and Borukhov's steric term in
  the profile.

A variant the session adds beyond these four is reported as exploratory and cannot carry the verdict.
Before any comparison each variant passes three checks to within 1 %: at zero wall charge it returns
the Maxwell–Hall conductance; at low wall potential its profile is the Debye–Hückel Bessel solution;
with a thin double layer its flow is the Helmholtz–Smoluchowski value.

## Marks, registered before the run

A *cell* is one concentration and one radius, holding 15 designs. A cell is scored on an observable
only where at least 10 of its designs are feasible and the reference's values spread by more than
2 % of their median; elsewhere it is reported as *not scored*, with the reason. `G` is ranked after
division by V0's conductance, which removes the trivial scaling with `R²` and concentration. The
headline variant is the simplest of V1 to V3 that meets the marks.

| Mark | Measure | Passes at |
|---|---|---|
| M1 | Spearman's ρ of normalised `G` | ≥ 0.90 pooled; median over scored cells ≥ 0.80; no scored cell below 0.50 |
| M2 | Spearman's ρ of `t₊` | ≥ 0.90 pooled; median over scored cells ≥ 0.80 |
| M3 | Spearman's ρ of the flow rate | ≥ 0.85 pooled; median over scored cells ≥ 0.70 |
| M4 | Median relative error of `G` where `R/λ_D ≤ 3` | At most half of V0's |
| M5 | Within each concentration, the share of the reference's best 10 % found in the variant's best 30 %, for the largest `G`, the `t₊` furthest from its bulk value and the largest flow | Mean over concentrations ≥ 0.90 for each objective |
| M6 | Median cost of one evaluation on one thread, NumPy and SciPy alone (`CON-07`) | ≤ 50 ms |

**The verdict.** *Pass:* M1, M2, M4, M5 and M6 hold on every scored cell's range, and Wave 2 plans
the pre-filter. *Partial:* they hold on a stated sub-range of concentration and radius, which the
report draws as a map, and Wave 2 plans the pre-filter for that range alone. *Fail:* otherwise, and
Wave 2 plans Level 1 without it. M3 decides only whether objectives on the flow may use the
pre-filter.

## Rules of the spike

- The session changes nothing under `src/`, `tests/`, `data/`, `specification/` or `knowledge/`, and
  adds no dependency. Its files live in this folder.
- Reference solves go through the public interface (`nanopnp.Case`, `Session`, the sweep), one
  thread each.
- No fitted coefficient is written into the scripts; each comes from the corrections file.
- The session scores each variant once. A change to a variant after its scores are seen is a bug fix
  or nothing, and the report lists each one.
- A physics choice the brief does not settle is recorded as a choice, with its reason. A choice that
  would move a mark stops the spike, and the session reports to the parent session instead.
- **Budget:** one session, and at most 600 reference solves, refinements included.

## What the session hands back

`rom.py`, `reference.py` and `score.py`; `results/reference.csv` with each run's manifest hash and
`results/rom.csv`; and `report.md`, which gives the nanopnp commit, each mark's number and verdict,
the map of scored, unscored and infeasible cells, the error distributions, and what the result means
for the 18 December Tier B row on Level 1. It commits on its own branch, opens no pull request, and
messages the parent session with the verdict and every departure from this brief. The parent session
has the result checked independently before `00-overview.md` links it.

**Executor:** a separate cloud session on Opus 5.6 at `xhigh` effort.
