# Wave 0's spikes — protocol and pass marks

**Status:** draft of 21 December 2026, written before any spike runs so that the marks are registered first
(the practice of `BC24` and `RUL-P8.1-3`). Every number below is a **proposal for the author's approval**; none
comes from a source, and each is changed only by a ruling written before the spike it governs is run. Planning
only: `SPECIFICATION.md` governs. Companion to [00-overview.md](00-overview.md), which defines the five spikes, and
[01-project-replan-input.md](01-project-replan-input.md), whose Wave 0 row they fill.

## What the spikes are for

Each spike answers one yes-or-no question that a later wave's plan depends on, so that `/np-plan project`
(`RUL-P8.4-13`) reads measurements and not hopes. A spike is not a prototype of the feature: its script is thrown
away, its findings note is kept.

| Spike | Question | What its answer decides |
|---|---|---|
| 5 | Can a coupled two-ion Stefan–Maxwell flux be assembled, stabilised and solved at an acceptable cost beside `epnp-ns`? | Whether Topic 4's Phase A includes step 3, or stops at step 2 with the diagonal law |
| 2 | Does a 1D radial Poisson–Boltzmann and Maxwell–Hall model rank designs like the 2D solve? | Whether Tier B Level 1 gets a pre-filter |
| 1 | Does a hand-wired shape adjoint pass a Taylor test without tripping `WallDistanceGate`? | Whether Wave 2b (Tier B Level 2) is planned |
| 3 | Above what ratio $R_{\text{analyte}}/R_{\text{pore}}$ does open-pore superposition fail? | Whether BD-1 can start from the open pore or needs blocked-pore tables |
| 4 | How long must confined MD run for its Green–Kubo transport coefficients to converge? | Wave 3's compute request |

## Standing rules for every spike

1. **The kernel is read, never changed.** A spike edits nothing under `src/` or `tests/`. It reaches the kernel through
   its public doors (`nanopnp.api`, `Registrar`), and a model it needs beside `epnp-ns` is registered by the spike's own
   script.
2. **One branch and one `docs:` pull request per spike**, holding its findings note and, where it helps, its script.
   The gate runs ruff over the whole tree, so a committed script is ruff-clean. Both live in
   `docs/plans/sessions/future-directions/spikes/` (`NN-<slug>.md`, and `NN-<slug>/` for a script).
3. **The findings note records**: the question; the commit of `main` the spike ran on; the library versions
   (`uv run nanopnp --env`); the exact command that reproduces each number; a table of every measure against its
   mark; the verdict (*pass*, *fail* or *blocked*, each with its reason); what the verdict means for the plan; what was
   left unmeasured; and the sessions and agent hours it took.
4. **A mark is never loosened after a run.** A fail stands as a fail. If the author thinks a mark was wrong, a ruling
   says so and the spike runs again; the note keeps the first run.
5. **A budget stops the spike, not the question.** At the budget a spike writes up what it has, with the verdict
   *blocked* where a mark is unmeasured, and the author decides whether to extend.
6. **The effort and model are named in each note**, as for any session (`.claude/workflow/core.md`). Proposal: Opus at
   high effort for Spikes 5, 1 and 3, Sonnet at high for Spike 2.
7. **The spikes touch no file a Phase 8 package edits**, so they run beside Phase 8's stream (`BQ3`). They claim no
   `WB-`, `VER-` or `RUL-` identifier, and no `REV-` file unless a spike finds a defect in the kernel, which it then
   files as an open item (§8.4.6).

## Spike 5 — consistent transport (run first; budget about 2 sessions, 6 to 12 agent hours)

**Setup.** Register two models beside `epnp-ns`: (a) the variational pair of v1's own closures (Borukhov sterics,
linear decrement) with the composition-only dielectric force $\mathbf{f}_{\text{diel}} = +\sum_i \mu_i^{\text{diel}}\nabla c_i$
assembled directly, not through `flow.dielectric_force`'s `blend_gradient`, and the Einstein relation exact; (b) model
(a) with a coupled two-ion flux slot, a closed-form 2×2 $L_{ij}$ scaled by `PHY-10`'s $f^w_D(d)$, and its `streamline`
and `crosswind` slots. The reference case is the ClyA case of `VER-05` at 0.15 M and 1 M. The baseline for every
measure is `epnp-ns` on the same mesh.

| # | Measure | Proposed mark |
|---|---|---|
| 5.1 | Largest $|\mathbf{u}|$ at zero bias, uncharged pore, equal reservoirs, model (a), on three meshes each halved from the last | At most $10^{-3}$ of `epnp-ns`'s on the same mesh, and falling by at least a factor of 2 per halving |
| 5.2 | The same, inside `PHY-20`'s blend band against outside it | The band's largest $|\mathbf{u}|$ at most twice the rest of the pore's |
| 5.3 | Net volume flow, uncharged pore between 1 M and 0.15 M reservoirs at one ambient pressure | At most $10^{-3}$ of the flow that 1 kPa across the pore drives |
| 5.4 | Smallest eigenvalue of $L_{ij}$ over a grid of the full non-electroneutral packing box $\Phi < 1$, not the electroneutral line alone | Positive at every grid point; a negative point is a fail that names its region |
| 5.5 | Newton iterations over $\pm 200$ mV, on `NUM-02`'s log-concentration unknowns (`NUM-16`) | Converges at every bias, with at most 1.5 times `epnp-ns`'s mean count, and no negative or clipped concentration |
| 5.6 | Oscillation of the coupled flux at the largest $\mathrm{Pe}_K$ the ClyA case reaches | Overshoot below 1 % of the concentration range, with no clipping |
| 5.7 | Manufactured-solution order of $c_i$ with the coupled flux (the `VER-98` form) | At least 1.9 |
| 5.8 | `SplitGmres` iterations and wall time with zero, one and two further scalar species (`NUM-22`) | The layout accepted without a code change; at two further species at most three times `epnp-ns`'s iterations |
| 5.9 | Per-Newton assembly time, compiled | At most twice `epnp-ns`'s |

**Verdict.** The spike *passes* when 5.1 to 5.3 hold for model (a) and 5.4 to 5.9 hold for model (b). It then lets
Phase A plan step 3. If (a) passes and (b) fails, Phase A stops at step 2 with the diagonal law, as the 18 December
ruling provides, and the note names which mark failed. If (a) fails, the spike reports it first: the variational
structure is the rest of Topic 4's premise.

## Spike 2 — the 1D radial reduced model (budget about 1 session, 3 to 6 agent hours)

**Setup.** A pure NumPy and SciPy model of a cylindrical pore: a radial Poisson–Boltzmann double layer with its overlap,
and cis and trans Maxwell–Hall access resistances. The design grid is concentrations $\{0.01, 0.03, 0.1, 0.3, 1.0\}$ M
by radii $\{0.5, 1, 2, 3.5, 5\}$ nm by three surface charges, each solved in 2D ePNP-NS (a cylindrical pore with the
validated defaults) and in the model. The quantity compared is the open-pore conductance at 100 mV, and the ranking
is of the grid's 75 designs.

| # | Measure | Proposed mark |
|---|---|---|
| 2.1 | Spearman rank correlation over the whole grid | At least 0.9 |
| 2.2 | Spearman correlation within each one-parameter slice | At least 0.8 in every slice |
| 2.3 | Of the true best quintile (15 designs), the share that the model places in its own best two quintiles | At least 80 % |
| 2.4 | Cost | At most 50 ms a solve, and at least 100 times cheaper than the 2D solve |

**Verdict.** *Pass* when all four hold, and Tier B Level 1 plans the pre-filter. A fail names the slice where the
ranking breaks, and Level 1 ships without a pre-filter.

## Spike 1 — the shape adjoint (budget about 2 sessions, 6 to 12 agent hours)

**Setup.** On a 2D test pore, hand-wire the three-stage `wall_distance` transpose adjoint, a symbolic
(non-`VoxelCoefficient`) `ChargeForm`, and the $\det(F)^{-1}$ pullback of the deposited charge. The quantity is the
ionic current at a fixed bias, and the parameters are the constriction radius, one spline coefficient of the wall and
one surface-charge value.

| # | Measure | Proposed mark |
|---|---|---|
| 1.1 | Taylor remainder $\lvert J(p+\epsilon h) - J(p) - \epsilon\,g\!\cdot\!h\rvert$ over four successive halvings of $\epsilon$, for ten random directions $h$ | Observed order in $[1.8, 2.2]$ for every direction |
| 1.2 | The adjoint gradient against a central finite difference at the step with the smallest error | Relative error at most $10^{-4}$ per component |
| 1.3 | `WallDistanceGate` over every deformation the test uses | Never tripped, with the smallest $\bar d$ reported against the `wall_h = 0.35 nm` cliff |
| 1.4 | Charge of the deformed mesh against the charge before it | Conserved to the tolerance `QR-03` states (read the clause before the run) |

**Verdict.** *Pass* when all four hold. A fail on 1.1 or 1.2 names the stage whose derivative is wrong, found by
checking each stage's transpose against its own finite difference. Wave 2b stays conditional on this spike.

## Spike 3 — where the open pore stops serving (budget about 2 sessions, 6 to 12 agent hours)

**Prerequisite.** `FR-21`'s analyte body is not built until Phase 11. The spike builds a rigid sphere on the axis as a
hole in the fluid domain from the geometry pipeline's own door, with no change to the library. If that cannot be done
inside the budget, the verdict is *blocked* and the spike moves to Phase 11's plan.

**Setup.** At $R_{\text{analyte}}/R_{\text{pore}} \in \{0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.7\}$ and five axial positions
inside the constriction, compare the open-pore estimate ($\mathbf{u}$, $\mathbf{E}$, $\eta$ and a unit-velocity Stokes
$\gamma(z)$) with the explicit blocked-pore solve.

| # | Measure | Proposed mark |
|---|---|---|
| 3.1 | The ratio at which the open-pore current drop first differs from the blocked-pore one by more than 10 % | Bracketed between two neighbouring ratios of the list |
| 3.2 | The ratio at which $\gamma(z)$ first differs by more than 20 % | Bracketed likewise |
| 3.3 | The Stokes solve's cost per `mesh_geometry_digest` | Reported, no mark |

**Verdict.** The spike *passes* when 3.1 and 3.2 are bracketed, whichever ratio they give. The note's first guess of
0.3 is confirmed if both are at or above it. Below it, BD-1 starts from blocked-pore tables, and the note says so.

## Spike 4 — confined molecular dynamics (not run in Wave 0)

It needs an HPC allocation and an MD stack, neither of which is supplied (`01-project-replan-input.md`, *What the
author supplies*). Its marks are recorded here so that the request is sized, and they are confirmed when an
allocation exists. For each state point from 0.1 to 2.0 M of NaCl and KCl, with `Madrid-2019` and `OPC` or
`TIP4P-2005` water:

| # | Measure | Proposed mark |
|---|---|---|
| 4.1 | Viscosity, conductivity and $L_{+-}$ by Green–Kubo | Block-averaged standard error at most 5 %, on a plateau over at least the last third of the correlation integral |
| 4.2 | Dielectric constant | Standard error at most 3 % |
| 4.3 | Bulk viscosity at 0.1 M against the experimental value | Within 10 % |
| 4.4 | Ion density and co-ion depletion beside a fixed-charge wall, scaled and unscaled | Difference reported, no mark |

The note's 20 to 200 ns per state point is the budget the allocation must cover.

## Order, concurrency and what comes after

1. Merge this protocol, with the author's marks, before any spike runs.
2. Run Spikes 5 and 2 together, in separate sessions. Then Spike 1, then Spike 3.
3. Each spike reports to the author alone; none changes a plan. `/np-plan project` reads the notes with Phase 8's
   end-of-phase report.
4. A spike's verdict joins the decision log in [00-overview.md](00-overview.md) only through that round.

## What the author is asked

- Approve or change the marks above. The ratio marks (5.1 to 5.3, 5.8, 5.9, 2.1 to 2.4) are the least grounded.
- Approve the budgets, and the model and effort in the sixth standing rule.
- Say whether Spike 3's workaround (a sphere cut from the fluid) is acceptable, or whether it waits for Phase 11.
