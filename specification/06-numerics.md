---
type: Specification
title: "6. Numerical methods specification"
description: "Fixes the discretisation, weak forms, scaling, stabilisation, Newton and continuation, linear solvers, current and force extraction and mesh resolution for the §4 model, and records where the reference differs."
---

## 6. Numerical methods specification

This section fixes the discretisation and the solution algorithm for the model of §4. Requirements
carry `NUM-nn` identifiers and use the keywords of §1.5; verification activities that exercise them
are in §7. Settings of the reference implementation (Appendix B) that differ from what is required here
are recorded, so that the cross-implementation comparison of §7.4 can account for them.

### 6.1 Discretisation

**NUM-01.** The discretisation SHALL be continuous Galerkin on triangles in the (r, z) half-plane,
with the element degrees below, and every volume and surface measure SHALL carry the `r` weight
of §6.2.

| Field | Element | Domain | Reference implementation |
|---|---|---|---|
| `φ` | P2 | `Ω` | Lagrange, quadratic |
| `c_i` | P2 | `Ω_w` | Lagrange, quadratic |
| `u` | P2, vector-valued | `Ω_w` | Lagrange, linear |
| `p` | P1 | `Ω_w` | Lagrange, linear |

Rationale: the Taylor–Hood P2/P1 pair is inf-sup stable ([Taylor & Hood (1973)][taylor1973];
[Boffi, Brezzi & Fortin (2013)][boffi2013]), so the flow block needs no pressure stabilisation of
its own.

**NUM-02.** The Nernst–Planck equations SHALL be discretised in the logarithms of the concentrations,
`c_i = exp(w_i)`, by default where the model solves the flow, and in primitive concentrations `c_i` by default
elsewhere. Each branch SHALL be selectable by a flag. Slotboom variables ([Slotboom (1973)][slotboom1973])
SHALL NOT be used.

| Form | Positivity | Conditioning at ±200 mV | Status |
|---|---|---|---|
| Primitive `c_i` | not guaranteed | good | default without the flow, and under NUM-14's `willems2020` |
| Slotboom `c_i = c₀ e^(−z_i φ̃) ρ_i` | yes | coefficient spread `e^(2φ̃)` ≈ 5.8 × 10⁶ | rejected |
| Log / entropy `c_i = e^(w_i)` | exact | moderate, requires damping | default with the flow |
| Mixed / HDG | yes | locally conservative | deferred to post-v1 |

Rationale: `φ̃ = φF/RT` spans ±7.78 over the ±200 mV envelope, so the Slotboom exponential weights
span six decades within one solve. The log form ([Metti, Xu & Liu (2016)][metti2016]) gives provable positivity and a discrete energy law, at the cost of a harder nonlinear
problem. With the flow it is also what keeps the water at rest: at equilibrium `w_i = −z_i φ̃` lies in the discrete
space, so each ion's flux is zero at every point and the ions' force is the gradient of their osmotic pressure
(VER-138). Primitive concentrations of the same order leave ClyA's water at 0.2 mm/s at 0 mV.

NOTE (NUM-02, the flag; §8.2.62 BL7; §8.2.63 BM1): the flag is the case key `numerics.log_variables`,
owned by the physics model's file. Both a single rung and the NUM-18 ladder take it as set
(RUL-12.01-3). It is a switch record (§5.4.4) that excludes PHY-23's
switch, whose terms differentiate the permittivity in `c~_i`, so a case or a model with both is refused;
a value that differs from the default is a deviation in the FR-25 manifest. Unset, the key is left out of the
case artefact's parameters, and `model_options` holds it where it is solved as true, so a case solved without
logarithms keeps its solve's key. A case asking for `analyte_force`
beside it is refused at resolution where a fit of the permittivity applies, its concentration or its
wall part: either makes `eps~_r` vary with the state, and the force's gradient of it is not given on the
branch.

NOTE (NUM-02, NUM-03, the default by a rule; RUL-12.01-4, RUL-12.01-7): an unset `numerics.log_variables` SHALL be true
where the model solves the flow, unless the stabilisation is NUM-14's `willems2020`, and false elsewhere
(`io/switches.py:log_by_default`). Where that default is true and the case refuses logarithms, by PHY-23's switch or by
`analyte_force` beside a fit of the permittivity, an unset key is false, and the potential and the ions are solved at
third order unless the case states `numerics.log_variables`, or `phi` or `c` under `numerics.elements`. Such a case is a
deviation, stated or not, because the default is of the flow and the mode alone. A mode that a package registers is not
exempt, whatever pair it permits. So that no sweep starts a point from a state in another unknown, `numerics.log_variables`
is a warm-start barrier, and each setting that can refuse logarithms is one where it changes what an axis's points solve
for (§5.3.2).

**NUM-03.** The velocity–pressure element pair SHALL be configurable. Equal-order P1/P1 SHALL be
selectable only together with the flow stabilisation of §6.4.2. The element degree of every field
SHALL be recorded in the run provenance record.

The reference used P1+P1 for velocity and pressure and quadratic elements for potential and
concentrations (NUM-01, last column). That flow pair is a known source of cross-implementation
discrepancy: a stabilised P1+P1 solve and a Taylor–Hood solve are different discretisations of the
same PDE, so only the converged velocity field is comparable, not the operator.

NOTE (NUM-03, NUM-04, the pressure's unknown; RUL-12.01-1; VER-138): where the momentum balance applies the ions' force,
PHY-08's *Body force*, the first-order pressure field SHALL hold `p′ = p − RT Σ_i (c_i − c_0)`, the pressure less the
ions' osmotic part, `c_0` being the scaling concentration of NUM-09. The forms of NUM-04 read `p = p′ + RT Σ_i (c_i − c_0)`, so no equation and no
boundary condition changes: a first-order field cannot follow the osmotic pressure of a double layer, and its error drove
water along the wall at 0 mV, at up to 1.9 mm/s in ClyA on the default mesh. Two cases keep `p` itself as the unknown: a
model that applies no such force, whose pressure has no osmotic part to balance, and a stabilisation that permits equal orders, whose
flow terms read the whole pressure (NUM-14). The model's record names which it is (`pressure_unknown`), and every reader of a result is given `p`
(§3.1's NOTE on a field read between its nodes). Between reservoirs of unequal salt the split has a small flow of its
own, which VER-138 (d) limits.

### 6.2 Axisymmetric weak forms

**NUM-04.** The weak forms SHALL be those below, with `∇ = (∂_r, ∂_z)` and the `r` weight on every
integral. The `2π` factor cancels and SHALL be dropped consistently from both sides.

Poisson, over all of `Ω` including protein and membrane, test function `v`:

```
∫ ε ∇φ·∇v  r dr dz  =  ∫ ( ρ_pore + F Σ_i z_i c_i ) v  r dr dz  +  ∫_Γ σ_s v  r ds
```

Nernst–Planck, per species on `Ω_w`, test function `w`, with `J_i` as defined in PHY-04:

```
∫ J_i·∇w  r dr dz  =  0
J_i = −[ D_i ∇c_i  +  z_i μ_i c_i ∇φ  +  D_i β_i c_i  −  u c_i ]
```

Navier–Stokes / Stokes on `Ω_w`, test functions `(v, q)`:

```
∫ [ 2η ε̂(u):ε̂(v) + 2η u_r v_r / r²  −  p d̂iv v  −  q d̂iv u ]  r dr dz  =  ∫ f·v  r dr dz
d̂iv u = ∂_r u_r + u_r/r + ∂_z u_z
```

Under `physics.inertia` the left side gains `+ ∫ ϱ (u·∇)u·v r dr dz` (`ϱ = ϱ₀` with
`physics.variable_density` off), and under `physics.variable_density` the continuity row reads
`−∫ q (ϱ d̂iv u + u·∇ϱ) r dr dz`; constant-density Stokes is both off.

NOTE (NUM-04, PHY-07; §8.2.37 AM2; RUL-7.09-1 to RUL-7.09-3; RUL-12.02-3): the part `u·∇ϱ` of the continuity row is the
term `Density continuity`, in force by PHY-07's rule. Under mass continuity
`∇·(ϱu) = 0`, conservative momentum advection `∇·(ϱu⊗u)` reduces identically to the assembled `ϱ(u·∇)u` (PHY-07); with
`physics.density_continuity: false` the row reads `−∫ q ϱ d̂iv u r dr dz`, and the two differ by `u(u·∇ϱ)`. WP7.09
measured the term's effect on each quantity VAL-16 and VAL-17 compare, on the five frozen ClyA cases as they are and on
example 02's charged pore, against a bound of 10⁻³ relative: the largest change is the electro-osmotic flow rate's,
2.25 × 10⁻⁴ on example 02 (1.15 × 10⁻⁴ on the ClyA cases, at 0.05 M and −200 mV); the currents, the transport number and
the in-pore averages change by 4.13 × 10⁻⁶ or less. No compared quantity moves by the bound, so REV-223 is closed. On the
walks of VER-62 the term moves more, and still less than the bound: the flow rate by up to 3.57 × 10⁻⁴ (example 03 at
−100 mV; 3.58 × 10⁻⁴ on a mesh of half the size), and on example 07 the current by 2.95 × 10⁻⁵ and chloride's by
6.70 × 10⁻⁵, of which the coarse mesh gives a part (the current moves by 1.40 × 10⁻⁵ at half its `size_scale`; WP12.02).
The flow rate is the volume that crosses the membrane's band, whose water is about 10⁻³ denser than the reservoir's.
WP12.02 read the reference's own row in its report, and the author ruled mass continuity the default, which the reference
does not solve (PHY-07's NOTE; RUL-12.02-5; §8.2.51 BA3, BA5; §8.2.53 BC7).

**NUM-05.** The cylindrical hoop-strain term `2η u_r v_r / r²` SHALL be assembled. After
multiplication by the `r` weight it appears as `2η u_r v_r / r`, which is integrable because
`u_r → 0` on the axis.

Rationale: the term is the weak-form counterpart of the strong-form `−u_r/r²` contribution the
reference carries inside its axisymmetric interface. Omitting it produces plausible but incorrect
flow fields with no solver diagnostic (derivation:
`knowledge/06-numerics-fem/derivations-of-numerical-methods.md`).

**NUM-06.** At `r = 0` the only essential condition SHALL be `u_r = 0`. The conditions
`∂_r φ = ∂_r c_i = ∂_r u_z = 0` SHALL be left natural. Dirichlet conditions on `φ` or `c_i` at the
axis SHALL NOT be imposed.

Rationale: the `r` weight annihilates the axis boundary term. The analysis is set in the weighted
space `H¹_1(Ω)` ([Mercier & Raugel (1982)][mercier1982];
[Bernardi, Dauge & Maday (1999)][bernardi1999]) with standard convergence rates.

**NUM-07.** Every form containing a `1/r` factor SHALL be assembled at integration order ≥ 3, and
the implementation SHALL assert this at assembly time rather than rely on defaults.

Rationale: Gauss rules on triangles do sample `r = 0`. The NGSolve order-2 triangle rule places its
three points at the edge midpoints (0, ½), (½, 0), (½, ½), so an element with an edge on the axis is
sampled exactly at `r = 0`: on NGSolve 6.2.2606 `Integrate(gf*gf/(x*x)*x, mesh, order=2)` returns
NaN, while orders 3 and 4 return the correct value. Any term left at order 2 (a P1 pressure block, a
coarse continuation mesh, an unset `bonus_intorder`) silently yields NaN in the hoop-strain term.

**NUM-08.** A unit test SHALL integrate a known `1/r`-weighted quantity on an axis-touching mesh
and SHALL fail on NaN or on a deviation from the analytic value of more than 10⁻¹² relative.

NOTE (NUM-08, its tolerance; REV-225; WP7.11): the test integrates the square of the P2 interpolant of `r` over
`r²`, with the `r` weight, on a cylinder of unit radius and length meshed into 34 elements that touch the axis;
the analytic value is `∫ r dr dz = 0.5`. The interpolant of `r` is exact, so the integrand is `r` at every
quadrature point off the axis and any rule of order 3 or above integrates it exactly; the test's runs at order 8.
What remains is the round-off of the quadrature's sums in double precision, of the order of the machine epsilon,
2.2 × 10⁻¹⁶, times the number of terms: measured, 1.4 × 10⁻¹⁴. 10⁻¹² is about seventy times that, so the test
fails on a wrong weight, a wrong measure or a dropped element, each an error of a percent or more, and not on the
order in which the terms are added; a rule that samples the axis returns NaN (NUM-07).

NOTE (NUM-08): the reference assembled its flow momentum, continuity, stabilisation and density-continuity
terms at integration order 2. NUM-07 governs here irrespective of that setting.

NOTE (NUM-07, NUM-08, the `r` weight and the default order): NGSolve's default order does not count
the `r` weight, so non-singular P2 terms are integrated one order short; it is a consistency error, not
a NaN, and it converges with the mesh. Every non-singular axisymmetric form of every model SHALL therefore be assembled
one order above the backend's estimate, by one default of the measure (`Measures.weight_extra_order`; RUL-12.01-2). A form
with a `1/r` factor already stands three orders above it and keeps that, and a planar form has no weight and gains
nothing. A supplied field's source term is assembled at order 8 (PHY-19's NOTE on the consumer leg), which this does not
change.
Measurements: `knowledge/06-numerics-fem/02-axisymmetric-weak-forms.md` §2.2.

### 6.3 Scaling

**NUM-09.** The equations SHALL be solved in the nondimensional variables below.

| Scale | Definition | Value or range |
|---|---|---|
| Length | `L₀` = 1 nm, the mesh unit | — |
| Potential | `φ̃ = φ/V_T`, `V_T = RT/F` | 25.693 mV at 298.15 K |
| Concentration | `c̃ = c/c₀` | — |
| Diffusivity | `D₀` | 1.334 × 10⁻⁹ m² s⁻¹ |
| Velocity | `u₀ = ε V_T²/(η L₀)` | — |
| Pressure | `p₀ = ε V_T²/L₀²` | — |
| Debye parameter | `λ̃ = λ_D/L₀`, `λ_D² = ε RT/(2 F² c₀)` | `λ̃ ∈ [0.175, 1.357]`; against a pore radius `a` = 2 nm, `λ_D/a ∈ [0.088, 0.679]` |
| Péclet number | `Pe = ε V_T²/(η D₀)` | 0.385 at 298.15 K, ε_r = 78.15, η = 0.890 mPa·s |

NOTE (NUM-09): the commonly quoted `Pe` = 0.34 corresponds to η = 1.00 mPa·s, that is ≈ 20 °C; the
temperature SHALL be consistent across all material properties. At either value, convective
transport of ions is not dominant.

Debye lengths for a 1:1 electrolyte at 25 °C, which set the near-wall mesh requirement of §6.8:

| Salt concentration | `λ_D` |
|---|---|
| 0.05 M | 1.357 nm |
| 1 M | 0.304 nm |
| 3 M | 0.175 nm |

**NUM-10.** Row scaling SHALL be applied after nondimensionalisation so that the factorised system
is equilibrated. The direct solvers discharge it: UMFPACK applies its default row scaling, and the
SuperLU path divides each row by its largest magnitude (`equilibrate`). No separate field-wise block
scaling is applied; the nondimensionalisation (NUM-09) is what keeps the diagonal blocks within a few
orders of magnitude.

### 6.4 Stabilisation

#### 6.4.1 Production policy

Electromigration is the advective operator in the Nernst–Planck equation, with velocity
`b_i = z_i D_i ∇φ̃ / L₀` and cell Péclet number `Pe_h = ½ |z_i| |∇φ̃| h̃`. Inside the double layer
`|∇φ̃| ≈ |ζ̃|/λ̃_D`, so resolving it with five elements (`h̃ = λ̃_D/5`) gives
`Pe_h = |z_i| |ζ̃| / 10`, below 1 for a monovalent electrolyte whenever |ζ| ≲ 257 mV. `λ̃_D/5` is the
coarser of NUM-30's two first-layer targets, `min(0.05 nm, λ_D/5)`: a mesh that meets NUM-30 is at least
this fine at the wall, and its `Pe_h` at most this.

`Pe_h < 1` is a heuristic sufficient condition derived for one-dimensional linear
constant-coefficient advection–diffusion on a uniform mesh. It is stated here as a mesh design rule,
not as a proof for this nonlinear, coupled, `r`-weighted system. [Chaudhry et al. (2014)][chaudhry2014] report spurious negative concentrations near
charged nanopore walls with plain Galerkin on under-resolved meshes, removed by SUPG
([Brooks & Hughes (1982)][brooks1982]) with
`σ_± = (h_τ / 2‖b_±‖)·ψ(Pe_τ)`, `ψ(q) = min(q, 1)`.

**NUM-11.** The production solve SHALL run without stabilisation. SUPG SHALL be available behind a
flag for coarse continuation meshes and default to off for the final solve.

Rationale: SUPG biases the current quantity of interest and destroys Jacobian symmetry.

**NUM-12.** The solver SHALL evaluate `Pe_h` on the assembled mesh and SHALL emit a warning naming
the element location when `Pe_h ≥ 1` anywhere in `Ω_w`.

NOTE (NUM-12, which `Pe_h`): the form printed above assumes the Einstein relation, `μ_i = D_i/V_T`, which
PHY-14 and VER-05 forbid at finite concentration — `D` and `μ` carry different concentration
corrections and `D_i/μ_i` drifts upward with concentration (PHY-14's rationale). The implementation SHALL
therefore evaluate the cell Péclet as `Pe_K = ‖b_i‖ h_K / (2 D_i)` on the advective velocity it
actually assembles, the sum of the drifts of the flux terms in force (§5.4.4): `b_i = z_i μ_i ∇φ̃ +
D_i β_i − Pe u` at the validated default, with `D_i ∇μ̃_ex,i` added under PHY-23's switch, and SHALL
record which expression produced the number, listing those drifts. The printed form is the `c → 0` limit of that one and overestimates it by
`D_i/(μ_i V_T)`, so it errs towards warning early rather than late.

NOTE (NUM-12, when): there is no `∇φ̃` before a solve, so "on the assembled mesh" means on that mesh's
converged state. The evaluation SHALL run in every stabilisation mode, `none` included: a diagnostic
that runs only when the stabilisation is on is a diagnostic that never runs in production.

**NUM-13.** The stabilisation mode in force SHALL be recorded in the run provenance record.

#### 6.4.2 Optional reference-matching stabilised mode

The published currents were computed with consistent stabilisation active in both the transport and
the flow interfaces. An unstabilised solve is therefore a different discretisation of the same PDE,
and per-cent-level disagreement is an implementation difference rather than a defect.

**NUM-14.** An optional stabilised mode, `willems2020`, reproducing the reference settings below SHALL be
provided, and SHALL be used for like-for-like comparison against published currents (§7.4).

| Setting | Transport of Diluted Species | Flow |
|---|---|---|
| Streamline diffusion | on | on |
| Crosswind diffusion | on | on |
| Crosswind diffusion type | Do Carmo and Galeão | not recorded in the report |
| Equation residual | Approximate residual | not recorded in the report |
| Isotropic diffusion | off | off |
| Convective term | conservative form | not applicable |

NOTE (NUM-14, what the reference's setting names are taken to mean): COMSOL exports none of
`tds.streamline`, `tds.crosswind`, `spf.streamlinens` or `spf.crosswindns`, so the mode above
reproduces the reference's *settings* and not its operator, and the difference between the two is an
irreducible systematic in any §7.4 comparison, bounded only by mesh refinement. Three readings are
therefore fixed here rather than left to the implementation.

- **Approximate residual** means the second derivatives of the trial fields that the flux's
  divergence brings are dropped from the residual the stabilisation is built on, leaving the
  advective residual and its sources. What is dropped is the divergence of the diffusive flux and of
  the wind; the wind is taken whole, a second derivative inside a drift with it, as PHY-23's
  decrement carries `∇∇φ̃`. The streamline term is then inconsistent by construction — its residual does not vanish on the exact
  solution — and the resulting loss of one order in the L² convergence rate of VER-18 is a property
  of the mode rather than a defect, and SHALL be measured and reported rather than assumed away.
- **Crosswind diffusion, Do Carmo and Galeão** ([Galeão & Dutra do Carmo (1988)][galeao1988];
  [Dutra do Carmo & Galeão (1991)][docarmo1991]) means a term of that family: residual-scaled, acting
  across the streamline, and vanishing identically where the element Péclet number is at or below
  the reciprocal of its tuning constant. On a mesh meeting NUM-30 that condition holds everywhere, so
  the term SHALL be verified on a mesh coarse enough to activate it, and the fraction of elements on
  which it is active SHALL be reported with any comparison that relies on the mode.
- **Convective term in conservative form** costs nothing to match: the Nernst–Planck weak form of
  NUM-04 is already the divergence form integrated by parts.
- **The flow row's equation residual is not recorded in the report**, so the approximation above is
  applied to the momentum residual on the same rule, and that choice is this project's rather than
  the reference's. Its cost SHALL be measured and reported rather than assumed: on a stable
  (Taylor–Hood) velocity–pressure pair the flow terms are **not** asymptotically inert, and the
  resulting loss is one further order in L² — the mode converges at first order where the transport
  stabilisation alone converges at second. The reference ran its flow stabilisation on an equal-order
  pair (RSK-18), where it is what makes the pair admissible at all
  ([Hughes, Franca & Balestra (1986)][hughes1986]; [Shakib, Hughes & Johan (1991)][shakib1991]), so no configuration the reference
  itself ran is affected. A §7.4 comparison that pairs this mode with a stable element pair SHALL
  record that its residual is dominated by the flow terms rather than by the transport ones.

NOTE (NUM-14, the unknowns; RUL-12.01-1, RUL-12.01-4; NUM-02, NUM-03): the mode SHALL keep the whole pressure as its
unknown, and its ions SHALL stay primitive unless the case says otherwise, because it carries the reference's
discretisation, which solves for both. Its water therefore still moves at 0 mV, by the error of the reference's own
elements.

NOTE (NUM-14, the grad-div term; PHY-07, REV-7.09-1): the flow stabilisation's grad-div term SHALL penalise the
continuity row's whole residual over the density, `τ_c (d̂iv v)(d̂iv u + u·∇ϱ/ϱ)`, where PHY-07's density continuity is in
force, and `τ_c (d̂iv v)(d̂iv u)` where it is not. On the divergence alone it would pull the solution of `∇·(ϱu) = 0` off
it, by an error that falls only with the mesh. VER-41 checks it on a flow in closed form.

NOTE (NUM-14, the zero-wind linearisation): every magnitude the mode takes of a vector SHALL be floored
inside the square root. The parameters are evaluated at the iterate, so their derivative with
respect to the trial functions is structurally zero — but a backend that evaluates
`d/du ‖g‖ = (g · ∂g/∂u)/‖g‖` numerically rather than folding that zero away returns `0/0` wherever
`g` vanishes identically, and the assembled Jacobian is then singular with no diagnostic naming a
stabilisation term. `b̃_i = 0` exactly is the converged state of every rung of the NUM-18 ladder
below stage 4, so this is the ordinary path and not a corner of the envelope. The floor SHALL be
small enough to be invisible against any magnitude a solve produces, and the property SHALL be
verified on the assembled Jacobian and not on the residual, which is finite there in every mode
(VER-41).

NOTE (NUM-14, no drift in force; RUL-0.1127-8; VER-133): where no term in force states a drift, as with
`physics.migration` and `physics.flow` off and no steric flux, the wind `b̃_i` SHALL be zero and no error. The cell
Péclet number is then zero, and so is each stabilisation term.

**NUM-15.** In the mode of NUM-14 the crosswind term SHALL be assembled at integration order 6 and
the streamline term at integration order 4.

NOTE (NUM-15): "at integration order *n*" SHALL be read as a lower bound. The quadrature order reaching the
finite-element backend is a bonus added to an integrand-dependent estimate rather than an absolute
setting, so an implementation SHALL request a bonus of *n*, which guarantees at least order *n*.
Overshoot costs quadrature points and not correctness, which is the same trade NUM-07 already makes.

NOTE (NUM-15): the reference gated pseudo-time stepping off (`spf.usePseudoTimeStepping = 0`). Its
equal-order P1+P1 flow elements are LBB-unstable without this stabilisation (NUM-03).

### 6.5 Nonlinear solution and continuation

**NUM-16.** The primary nonlinear strategy SHALL be monolithic damped Newton on the fully coupled
system with a direct linear solve (§6.6), damping adapted on residual reduction and bounded below.
If the minimally damped step still fails to reduce the residual, that step SHALL be accepted rather
than the solve aborted. The reference settings SHALL be the starting point for the defaults:

| Setting | Value |
|---|---|
| Coupling | fully coupled, no segregation groups |
| Initial damping factor | 0.2 |
| Minimum damping factor | 1.0 × 10⁻² |
| Recovery damping factor | 0.2 |
| Maximum iterations | 100 |
| Relative tolerance | 1 × 10⁻⁶, on the per-field relative update of the undamped direction |
| Absolute residual floor | 1 × 10⁻¹² |
| Damping growth on an accepted step | × 2 (this project's choice; the reference records none) |

A damped step whose `‖δφ‖_∞` exceeds `V_T` SHALL be cut as a rejected trial; at the minimum damping
the cap aborts the solve, naming the location.

NOTE (NUM-16, on the relative tolerance). A criterion measured on the residual alone, relative to the
residual on entry, makes a warm start onto an already-converged state demand a further six orders of
magnitude from a residual already at its floor — which is the operation every rung of the ladder in
NUM-18 performs. The implementation therefore converges on a relative-update test evaluated on the undamped
Newton direction, field by field: for every field `f`, `‖δu_f‖ ≤ rtol · max(‖u_f‖, 10⁻⁶ · max(‖u‖, 1))`,
or when the residual is at its absolute floor. One norm over all fields is dominated by the largest,
and the residual relative to its entry value is one norm too
(`knowledge/06-numerics-fem/05-nonlinear-solution.md`). A step that failed to reduce the residual never counts as convergence. `numerics.nonlinear.rtol` SHALL
be finite and lie in (0, 1) and `max_iter` SHALL be at least 1, because the update test can never pass
for a NaN `rtol` and every rung would then report a divergence the case caused.

NOTE (NUM-16, on a non-finite trial residual). A trial step whose residual is NaN or infinite
is a broken state, not a step that fails to reduce the residual, so the acceptance above does not reach it. Above the
minimum damping it cuts the damping as a rejected trial does. At the minimum the NUM-17 state gates are checked on the
trial state first, so a broken field is named with its location; if they pass, the solve raises a divergence naming the
residual, the iteration and the damping. Either way the solve restores the iterate the step started from. A Newton
direction that is itself non-finite raises a divergence naming the linear solve, before any trial, with the state
unchanged.

NOTE (NUM-16, the absolute residual floor; REV-225; WP7.11): the floor is the Euclidean norm of the residual over
the free degrees of freedom, in NUM-09's scaled variables, where a converged state's entries are of order one. It
accepts a state whose residual is at its round-off, and spares the one step a warm start onto a converged state
would take to show the update test that nothing moves. Measured on the push gate's two VER-62 walks, examples 01
and 02: converged residuals of 0 to 3.4 × 10⁻¹³ and 0 to 2.5 × 10⁻¹³, and `3-equilibrium-pnp` accepted at entry at
1.0 × 10⁻¹³. With the floor at zero the same walks take 71 iterations against 64 and 111 against 110, with no
forced step, and `current_A` moves by one unit in the last place. The floor therefore decides when a solve stops
and not where: `tests/tier2/numerics/test_ladder.py` runs a ladder twice, the second with the floor at zero, and holds that
the second converges with no forced step and that every field is within the relative tolerance's update measure of
the first's (measured, 10⁻¹⁵ relative). A floor much above the round-off would accept a state the update test
rejects; one below it is never reached, and the update test alone stops the solve.

NOTE (NUM-16, NUM-17, the increment cap; REV-225; WP7.11): in NUM-09's scaling `φ̃ = φ/V_T`, so the cap
`‖δφ‖_∞ ≤ V_T` is `‖δφ̃‖_∞ ≤ 1`, the increment over which a monovalent ion's Boltzmann factor `exp(∓φ̃)`, which the
concentrations follow in the double layer, changes e-fold. Newton's linearisation of that factor is trusted over
no larger step; a step beyond it is cut as a rejected trial, not taken. Measured on the same two walks: example 01,
64 checks, the largest increment 0.148, none cut; example 02, 118 checks, 8 cut, the largest cut 1.49 and the
largest passed 0.929. The cap is a damping rule and sets no mark: no converged number depends on it.

**NUM-17.** The following SHALL be asserted at every Newton step, and a violation SHALL abort the
solve with a diagnostic naming the field and the spatial location:

| Assertion | Condition |
|---|---|
| Concentration positivity | `min_i c_i > 0` |
| Packing fraction | `Φ < 1` where the model has the steric flux, and `Φ` finite in every model (PHY-06) |

Rationale: a silently negative concentration produces a plausible but wrong current. The potential
increment cap is NUM-16's damping cut.

**NUM-18.** The solve SHALL proceed along the continuation ladder below, each rung warm-started
from the converged state of the previous one.

1. Linear Poisson–Boltzmann.
2. Nonlinear Poisson–Boltzmann.
3. Equilibrium PNP at `V_bias` = 0, `u` = 0.
4. Ramp `σ_s` and `ρ_pore` from 0 to target.
5. Ramp `V_bias` from 0 to ±200 mV, in steps of ≈ 10 mV near onset; where the reservoirs differ, then ramp trans's
   concentration from cis's to its own (NOTE below).
6. Enable the Stokes / Navier–Stokes coupling.
7. Enable the `⟨c⟩`- and `d`-dependent `D`, `μ`, `ε`, `ϱ` corrections.
8. Enable the steric flux `β_i`.
9. Sweep salt concentration from 0.05 M to 3 M.

Rationale: enabling the corrections last isolates their contribution to any convergence failure.

NOTE (NUM-18): the ladder above is a fixed path, not a configuration. Flow is enabled at rung 6 and the
corrections at rung 7, so a run with a switch record (§5.4.4) off its validated default, `physics.flow`,
`variable_density` or `inertia` off, or the PHY-23 dielectric-gradient forces on, is not a rung of this
ladder but a different run. An implementation SHALL NOT read these switch records from the case when `numerics.continuation` selects the ladder, and SHALL
refuse a case that sets one off its default rather than solve it, naming its path and
`numerics.continuation: none`: the FR-25 manifest would otherwise record a deviation the solve never
carried, which §5.3.3 exists to make impossible. The same applies to `physics.model: pnp`, whose
flow-free transport no rung above 6 carries. Single-rung runs (`numerics.continuation: none`) take every
switch as given; that is how an ablation asks for a configuration the ladder cannot express
(§8.2.63 BM2). Two records are no part of the path, and the ladder takes each from the case. The ions' unknown (NUM-02,
`numerics.log_variables`) belongs to the discretisation, as the stabilisation mode does, and every rung from stage 3 on
solves in it (RUL-12.01-3). It SHALL NOT change between two rungs, because a change to the log branch takes the
logarithm of a primitive concentration, which may stand below zero. PHY-07's density continuity
(`physics.density_continuity`) is the flow's continuity row, and every rung from 7 on solves it as the case does; at
rung 6 the density is constant, so the term is zero and is not assembled (RUL-12.02-3).

NOTE (NUM-18, the trial of another path; §8.2.53 BC24; RUL-P7.1-3; RUL-7.15-1, RUL-7.15-2; REV-283): the ladder
above stands, because the path that ramps the salt in the classical model and switches the corrections on at the
target concentration misses WP7.15's first pass mark. The mark, registered before any run at the corners of FR-17's
envelope, 0.005 and 5 M at −200 and +200 mV, every correction on, is that the path converges at each of the eight
corners of an idealised tube of 2 nm radius through a 13 nm membrane at wall charges of −0.02 and −0.05 C/m², and on
worked example 07's protein pore at each corner where the ladder above converges. The path is refused at the tube's
two 5 M corners at −0.05 C/m², where the ladder above converges: its last classical salt rung passes the packing
limit on the pore wall near its mouths, Φ = 1.0006 at r = 2 nm, z = −5.725 and +5.726 nm (PHY-05, PHY-06). The
limit stopped every model when the trial ran; since RUL-12.04-1 it stops a model with the steric flux alone. At every
other corner where both return quantities, the path's lie within 2.0 × 10⁻¹² relative of the ladder's. The
second mark, VER-62's seven walks within 10⁻⁶ of their pins (NUM-16), is therefore not run, and no pin moves.

NOTE (NUM-18, unequal reservoirs; FR-48, PHY-09; RUL-7.10-1): where `electrolyte.trans_concentration_M` is set,
stage 5 ends with rungs of the classical model at the ladder's build salt that hold trans at `r^f` times cis's,
`r = c_trans/c_cis` and `f` the fractions of a linear ramp in as many steps as stage 9's sweep, up to 1, PHY-09's
electrodes' term at the same `r^f`. Every later rung holds `r`, so stage 9's sweep scales both reservoirs together
and ends at the case's two. The reservoirs are boundary data, not a switch record: the ladder carries them rather
than refusing them. A single rung (`numerics.continuation: none`), a member warm-started from a neighbour and the
rung a stored state is restored on each hold the case's two.

NOTE (NUM-18, the salt step that is split; PHY-06, FR-17; VER-160; WP12.04): a rung of stage 9 starts from the scaled
concentrations of the rung below it, unchanged, so its start holds that rung's `Φ` times the ratio of the two salts. The
start can therefore break PHY-06 where neither rung's solution does: ClyA-AS at 5 M converges at `Φ` = 0.79, and its
start from 1.58 M stands at 1.22. Where a start breaks the limit, the ladder SHALL first solve a rung at the geometric
mean of the two salts, by the same rule, and then start the rung again from that state. Once the two salts stand closer
than a ratio of 1.05 it SHALL solve the rung as it stands, so that the gate refuses it naming the value and the place.
Only a step between two rungs of stage 9, or from stage 8 or 6 to the first of them, is split, and never the single rung
of a member warm-started from a neighbour, which climbs from the foot instead (below). The record lists an added rung
as it lists the others, by its salt. A climb whose starts all pass keeps its rungs, so no stored number moves.

NOTE (NUM-18, FR-24, a member warm-started from a neighbour): a sweep member that starts from the converged
state of a neighbouring operating point SHALL solve the target rung alone rather than re-climbing the
ladder. That is not a departure from the fixed path above but stage 9 of it — the salt sweep, whose
rungs are warm starts one step apart — generalised to the other axes of the envelope, and re-solving
the nine rungs below a converged neighbour would re-derive the answer the neighbour already is. The
provenance manifest SHALL record the rungs actually run and the artefact hash of the state the member
started from, and a member whose neighbour is unavailable SHALL take the full ladder and record that
it did, so that a sweep's timings say which members paid for what. A member whose solve from its neighbour's
state fails, on a gate (QR-12), without converging (NUM-16) or on a matrix that cannot be factorised, SHALL be solved again from scratch, as the case run alone is, and
its warm-start record SHALL say `cold`, that the start failed, and why; only a failure of that second solve is
the member's own (RUL-p957-1). A cancel ends the member and starts no second solve.

**NUM-19.** The mesh SHALL be adapted between continuation rungs only, never within a rung.

**NUM-20.** The fallbacks below SHOULD be implemented in the order given, after NUM-16 is in
place.

| Fallback | Specification | Source |
|---|---|---|
| Pseudo-transient continuation | Add `M/Δt` to the Poisson and Nernst–Planck diagonal blocks and grow `Δt` by SER | [Kelley & Keyes (1998)][kelley1998] |
| Hybrid segregated | Newton on the PNP block, fixed point for Stokes, with a corrected Poisson step adding the linearised screening term `χ_F (2q²c₀/kT) φ^(k+1)` to the LHS, evaluated at `φ^k` on the RHS | [Mitscha-Baude et al. (2017)][mitschabaude2017]; semiconductor Gummel map ([Gummel (1964)][gummel1964]) |
| Poisson–Boltzmann initial guess | Initialise from the PB solution rather than `φ = 0`, `u = 0`, `c_i = c₀`, to cure the high-surface-charge failure mode | [Mitscha-Baude et al. (2017)][mitschabaude2017] |
| Damped Newton with ℓ₂ backtracking | Backtracking line search under the NUM-17 increment cap | [Bank & Rose (1981)][bank1981] |

NOTE (NUM-20): because the ePNP-NS model violates the Einstein relation (§4.3), the PB solution is an
approximate initialiser and not the exact zero-bias limit.

### 6.6 Linear solution

**NUM-21.** The linear systems of the 2D axisymmetric problem SHALL be solved by a sparse direct
method by default, per the configuration table below. `sparsecholesky` SHALL NOT be used.

| Path | Solver | Settings and constraints |
|---|---|---|
| An installation, pip wheel (default) | `umfpack`, or scipy `superlu` as a BSD-licensed fallback | `sparsecholesky` is SPD-only and cannot factorise this unsymmetric coupled system; SuiteSparse UMFPACK is GPL-2+, which bears on an installation's obligations (CON-11, ADR-003) |
| HPC, source build | MUMPS via ngsPETSc / PETSc | `icntl_14 = 40` because the block system is badly scaled; BLR via `icntl_35` when memory-constrained; also unlocks `PCFIELDSPLIT` for the 3D phase |

Rationale: in 2D, nested-dissection fill is O(N log N) and factorisation O(N^1.5); direct methods
become impractical in 3D at 10⁵ to 10⁶ DOF. The NGSolve pip wheel reports `USE_MUMPS: False`
(likewise `USE_HYPRE`, `USE_PARDISO`, `USE_MKL`) and `inverse="mumps"` raises
`SparseMatrix::InverseMatrix: no inverse available for type mumps`, so MUMPS requires a source
build with MPI.

NOTE (NUM-21): UMFPACK factorises the reference-sized system and SuperLU does not
(`knowledge/06-numerics-fem/06-linear-solvers.md` §6.1); this discharges §8.2 criterion 3 and closes the
measurement RSK-10 asked for. CON-11 and ADR-003 carry the consequence.

NOTE (NUM-21): the reference used PARDISO with pivoting perturbation 1 × 10⁻¹³ and sparsity-pattern reuse.
PARDISO is likewise absent from the NGSolve wheel, so the reference linear solver cannot be
reproduced on the default path. The converged solution does not depend on this choice; timings do.
The engine loads PARDISO from pip's `mkl` on Windows and Linux x86-64; MKL is closed, so it is at most a solver
a user registers (CON-08; REV-281; §8.2.53 BC12). Measured by WP7.16 on QR-07's whole solve, 1,000,560 unknowns
at the last stage, on QR-07's container under `uv run --with mkl` (`mkl` 2026.2.2): PARDISO takes 834 s in the
solve stage against UMFPACK's 1,535 s and peaks at 11,212 MiB against 8,872 MiB, its first factorisation
29 s against 37 s and a later one 14.7 s against 34.6 s, the medians; the quantities agree to 2.9 × 10⁻¹³ relative
(`docs/project/speed-up.json`, `pardiso`; RUL-7.16-4). PARDISO ran on four threads, UMFPACK's BLAS on one: NGSolve's
wrapper sets MKL's count to the task manager's at each call, past the BLAS limit of QR-07's NOTE on threads.

NOTE (NUM-21, the direct solve in 3D): on the pore's 3D mesh at VER-17's sizes, 212,466 unknowns of three
fields, one Newton step under UMFPACK on one thread peaks at 6.00 GiB and takes 51.5 s, the factor 89 % of it
(`knowledge/06-numerics-fem/06-linear-solvers.md` §6.2). It misses the 4 GiB and 10 s that the 3D benchmark on
every push needs, so the direct default does not carry 3D (NUM-22).

**NUM-22.** An iterative fallback SHALL be implemented before any 3D capability: GMRES, preconditioned by a
multiplicative split over the blocks `{(φ, c_i), (u, p)}`, each block corrected on the residual that the blocks
before it leave. The block `(φ, c_i)` SHALL take a two-level multigrid that keeps its fields coupled: a direct
solve of every field's unknowns at the mesh's vertices, then one backward Gauss–Seidel sweep over blocks that join
the fields' unknowns at each mesh node. The block `(u, p)` SHALL take the same two-level cycle on the velocity,
then a direct solve of a Stokes Schur complement approximated by the pressure mass matrix at the reference
viscosity, `S ≈ −μ₀⁻¹ M_p`, added to the Jacobian's own pressure block, which holds the pressure's mean constraint
where the system has one. A solve SHALL stop at a preconditioned residual reduced by 10⁻¹⁰ and SHALL be refused
unless its true residual on the free unknowns is reduced by 10⁻⁶.

Rationale: the multiplicative split reflects the weak PNP-to-NS coupling direction.

NOTE (NUM-22; §8.2.64 BN1): the fallback is built in Phase 6, before VER-17 is solved on a 3D mesh, and is measured
on the pore's planned 3D mesh, 212,466 unknowns, against the marks the direct solve missed there: a peak of at most
4 GiB and at most 10 s for one Newton step (NUM-21's NOTE on the direct solve in 3D). It meets them, at 0.64 GiB
and 9.0 s in 21 iterations, each field's step within 2.7 × 10⁻¹⁰ of the direct step's
(`knowledge/06-numerics-fem/06-linear-solvers.md` §6.3). `PCFIELDSPLIT` is on NUM-21's source-build path, not the
pip wheel's, so the fallback is built from the pip wheel's own objects (CON-07): NGSolve's GMRES, its block
smoother and UMFPACK.

NOTE (NUM-22, the preconditioner; §8.2.65 BO1): both blocks are built, the flow's checked against the direct solve
in 2D. The numbers are measured (`knowledge/06-numerics-fem/06-linear-solvers.md` §6.3), GMRES to 10⁻¹⁰. Algebraic
multigrid per scalar block is not built: at 1 M the ions screen the potential within 0.3 nm, so the scalar blocks
do not decouple. Solved exactly, with Gauss–Seidel between them, they take 43 and 70 iterations on 3D pores of
14,691 and 94,152 unknowns, and the coupled two-level multigrid 26 and 21. `selfp` is not built: on a charged 2D
pore with the flow it takes 55 to 70 iterations at 14,110 unknowns and 75 to 100 at 40,044, and the pressure mass
matrix 43 to 47 at both. The mass matrix is at the reference viscosity, which needs no state: on the corrected
model with its wall function, 45 to 54 iterations against 40 to 43 with the viscosity's weight. The coarse solves
are direct, so the fallback carries a mesh whose vertex system a direct solve carries. The smoother presumes
§5.2.2's gate: on elements stretched a thousand to one it reaches 300 iterations. At the stop, the true residual is
at most 5.0 × 10⁻⁹ of the right-hand side's; a preconditioner that fails leaves it near 1, and 10⁻⁶ refuses that.
Where the solved pressure leaves out the ions' osmotic part, a step of the ions moves that part in the momentum
row, and the velocity's inexact cycle meets it as a force: 140 to 158 iterations on the charged 2D pore, against 41
to 44 with the whole pressure. The caller therefore states the part's factor `S`, and the cycle takes `S Σ_i δc̃_i`
from the pressure at each mesh vertex before it solves for the velocity: 44 to 48 (WP12.01). The factor holds on the
primitive branch alone.
The answer is held to the direct solve's at 10⁻⁸ per field, a hundredth of NUM-16's tolerance: the two solvers'
converged states agree to 10⁻¹⁵, at equal Newton counts.

### 6.7 Quantity-of-interest extraction

**NUM-23.** The ionic current SHALL NOT be computed by integrating the continuous-Galerkin flux
over an interior cross-section.

Rationale: CG fluxes are not pointwise conservative, so the current differs between cross-sections
by per-cent-level amounts, which can exceed the rectification signal at low bias.

**NUM-24.** The domain-indicator form SHALL be implemented, `ψ` being a smooth indicator equal to 1
in the cis reservoir and 0 in the trans reservoir:

```
I     = F Σ_i z_i ∫_Ω J_i·∇ψ  r dr dz
Q_EOF =           ∫_Ω u·∇ψ  r dr dz
```

Rationale: it is superconvergent and cross-section independent.

NOTE (NUM-24, sign): with `ψ = 1` on cis, `∫_Ω J_i·∇ψ r dr dz` is by the divergence theorem and
`∇·J_i = 0` the flux of species `i` *out through the cis cap*, so the sign above references the
current to the grounded cis electrode of §5.2.2 and a positive current flows trans → cis, in `+z`.
That is the sign for which an uncharged ohmic pore has `G = I/V_bias > 0` at either sign of the
bias, which is what VER-17 asserts; a minus would reference the trans electrode and negate every
conductance. It is also the sign that
makes this route agree with NUM-25 evaluated on `Γ_w,c`, whose reaction flux is the same
`∮ ψ J_i·n` with the same outward normal — so a minus here would have made the NUM-26 agreement
check fail on every solution.

NOTE (NUM-24, `boundary_conditions.ground: trans`): the case may ground trans instead, which puts its bias
on cis. The current is still referenced to cis, so every quantity SHALL be reported against the
cis-referenced bias `φ_trans − φ_cis`, which is the negative of the case's `bias_V`, and that is the
bias the quantities record. One physical state then reports one set of numbers whichever electrode
is grounded, `G > 0` holds under either, and a sweep pairs its rectification members by the biases
they recorded.

NOTE (NUM-24, a stabilised mode, NUM-14): under a stabilisation mode the functional above SHALL carry the
stabilisation form of the species evaluated with `ψ` as its test function, in addition to
`∫ J_i·∇ψ r dr dz`. The NUM-26 identity below is an identity between two evaluations of *the
assembled residual*, and in a stabilised mode the assembled residual contains that term; omitting it
from this route alone would make the two routes differ by exactly the quantity the mode exists to
measure, failing NUM-26 on every stabilised solve for the one reason that is not a defect. The
difference the term makes SHALL be reported per species as the stabilisation's contribution to the
current, which is NUM-11's "SUPG biases the current quantity of interest" turned into a number from a
single run rather than from a difference of two.

NOTE (NUM-24, a term's current; FR-23, QR-13; RUL-0.1127-1, RUL-0.1127-8; VER-130): the current that one term of a
species' flux carries through a section is this form with that term's own contribution to the flux in place of `J_i`:
diffusion's, migration's, the steric flux's, advection's or a registered term's. The stabilisation's contribution of the
NOTE above, taken with every term in force because its wind sums their drifts, has a current of its own. The terms'
currents and the stabilisation's add up to the species' current at every section. That sum alone is conserved: a term's
own current changes from height to height, so its value is a mean over the band of `ψ`, and a report of it SHALL state the
band's half-width. Each is evaluated as the product of `ψ`'s coefficients with one vector over `ψ`'s space
(`post.qoi.term_loads`), by the quadrature rule of the whole flux.

NOTE (NUM-24, a section's band; RUL-8.24-2): the current through a section `z = z₀` is this form with the
indicator's band at the section, each side of `z₀` the lesser of a tenth of the membrane's span and the distance to
the nearer face (`post.sections.section_currents`; `RunResult`, `RunData` and `Project.results.section_currents`).
Any two bands' `ψ` differ by a function that vanishes on both electrodes, a test function of the converged residual,
so each section's current is the run's to what Newton left: within §5.3.1's nonlinear tolerance, measured at
8.7 × 10⁻⁸ of the largest species current on the test pore (VER-114 (d)). That holds only where the band separates
the electrodes, strictly between the membrane's faces; a section at or beyond a face is refused, naming the span,
since both geometries name a reservoir's whole outer boundary `cis` or `trans` and a band there puts `∇ψ` on that
boundary (9.8% off, unchecked). No current is offered through a reservoir's section, and none by a cross-section sum
of the sampled density (NUM-23). A caller may ask for each term's current as well (`by_term`).

NOTE (NUM-24, a section of the lumen beyond the membrane; RUL-8.24-2, RUL-0.1127-1; VER-130): the pore's body may
reach beyond the membrane's faces, and there a `ψ` that steps in the lumen alone still separates the electrodes. The
fluid elements that meet the band and are joined, by an edge, to the axis, or to the surface of an analyte that stands
on it, are the lumen's slice, and `ψ` SHALL step on these alone. On the rest of the fluid `ψ` SHALL be 1 where that reaches cis and 0 where it reaches trans, at the band's
own height beside the body too, and a pocket that the slice cuts off takes the slice's value where they meet. Where the
slice does not separate the two, as above the pore's mouth, the section SHALL be refused, naming the heights that the pore's
wall spans. The band reaches a tenth of the membrane's span to each side of `z₀`, or to the nearer end of the wall. This
section is for the documentation's explainers (`post.sections.lumen_currents`): no public function, command or screen
offers it, and what the NOTE above offers a user is unchanged.

**NUM-25.** The variational reaction flux SHALL also be implemented: the assembled residual
evaluated against a test function equal to 1 on a Dirichlet electrode
([Hughes et al. (2000)][hughes2000]).

**NUM-26.** Both routes SHALL be exercised on the same solution in continuous integration and their
agreement asserted against a declared tolerance. **That tolerance is 1 × 10⁻³ relative**, on the
total current, at every operating point of the FR-17 envelope.

Rationale for the number: the tolerance has to sit well below the smallest signal the current is
asked to resolve, which is the rectification signal `|RR − 1|` at the lowest envelope bias of
±50 mV — of order 10⁻¹ for a charged pore. A tenth of a per cent leaves two orders of margin. It is
a ceiling on a bug rather than a numerical budget: `ψ` differs from the NUM-25 boundary indicator by
a function vanishing on both electrodes, hence by a legitimate test function of the converged
residual, so the two routes are the *same* integral and what remains between them is quadrature and
the residual Newton left behind. Measured: 4 × 10⁻⁶ on the VER-11 configuration (0.5 M,
−0.05 C/m², ±50 mV, classical PNP) and 5 × 10⁻⁷ on VER-17's uncharged pore. On classical PNP the
remainder does not fall with the mesh, because it is set by the residual Newton leaves behind; with
a wall correction active the agreement is a resolution diagnostic
(`knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md` §7.1.1).

NOTE (NUM-26, a precondition, not a detail): the identity above holds only where `ψ` is *exactly* 1 and 0 on
the two electrodes. Interpolated over the whole mesh it is not — the membrane spans the transition
band, and an element straddling the band shares its corner vertex with a reservoir cap, smearing
about 8 × 10⁻³ of `ψ` onto an electrode where it must vanish. `ψ` SHALL therefore be built on the
fluid domain alone. Over the whole mesh the route agreement degrades by a factor of about 170, which
would pass this tolerance while being a real error (`knowledge/06-numerics-fem/07-quantities-of-interest-and-the-flux-trap.md` §7).

NOTE (NUM-26, unequal reservoirs; FR-48; RUL-7.10-3): where the reservoirs differ, the total current vanishes at
`E_rev` while each species still carries a current of the bias's order, so the two routes' relative difference to
the total is of order one on a right solution: measured at `E_rev` on VER-95's pore at 1 and 3 M, the species
currents ±2.416 × 10⁻¹⁰ A, the totals 5 × 10⁻²⁶ A and 6 × 10⁻²¹ A, 2 × 10⁻¹¹ of the species current apart. There the
check of the total and of each species SHALL be relative to the larger of `|I|` and the largest species current
`max_i |I_i|`, the summary naming that scale, and SHALL be applied at zero bias too. With equal reservoirs it is
unchanged, but for the NOTE below.

NOTE (NUM-26, migration off; PHY-22; RUL-0.1127-8; VER-133): with `physics.migration` off, equal reservoirs and no
other term in force that drives an ion or the water, each ion stays at its bulk concentration at every bias, so that
both routes are round-off and the check SHALL NOT be applied, as at zero bias (NUM-27's NOTE). The library's terms that
drive one are Migration and PHY-23's pair; a registered term counts as driving one, because the library cannot know
otherwise. Where such a term is in force, the check SHALL be applied, relative to the larger of `|I|` and the largest
species current, as between unequal reservoirs: a force on the water alone carries both ions and next to no net
current.

NOTE (NUM-26): the reference computed `F*(z_cpos*tds.ntflux_cpos + z_cneg*tds.ntflux_cneg)` at integration
order 4, `ntflux` being the variational reaction flux from the assembled weak residual, so the
published currents are unaffected by NUM-23.

**NUM-27.** The derived quantities below SHALL be computed from the same `ψ` integrals as NUM-24.

| Quantity | Definition |
|---|---|
| Transport number | `t₊ = I₊ / (I₊ + I₋)` |
| Rectification ratio | `RR = |I(+V)| / |I(−V)|` |
| Conductance | `G = I / V_bias`, with equal reservoirs |
| Slope conductance | `G_d = (I(V_bias + δ) − I(V_bias − δ)) / (2δ)`, `δ` = 1 mV |
| Reversal potential | `E_rev`, the `V_bias` at which `I = 0`, with unequal reservoirs |
| Electro-osmotic flow rate | `Q_EOF` as defined in NUM-24 |

NOTE (NUM-27): any pore-averaged quantity reported as a regression target SHALL state whether the `2πr`
Jacobian is included, because the source work's pore averages appear to omit it while being
described as volume averages.

NOTE (NUM-27, this implementation's convention): the axisymmetric weak forms of §6.2 carry the `r` weight
only, the `2π` having cancelled from both sides, so every integral in the solver — including both
current routes above — is `∫ f r dr dz`. The `2π` is restored **once**, in the quantity-of-interest
extraction, so every SI quantity reported (`I`, `Q_EOF`, and everything derived from them) is a true
three-dimensional quantity and includes the full Jacobian. Because both routes inherit the same
convention, their NUM-26 agreement is independent of it while their SI values are not.
Under the planar 3D measure (CON-01's NOTE) the integral is over the volume itself: nothing is restored, and
the quantity reported is three-dimensional as it stands. A planar 2D integral is per unit depth and has no
SI current, so the extraction refuses that measure.

NOTE (NUM-27, zero bias): at `V_bias = 0` exactly, as on the equilibrium rung of §6.5 or the 0 V member of an
I–V sweep, every current is round-off (1e-27 A against 1e-25 A for the two routes on a coarse
uncharged pore), so the transport number and the conductance, each a ratio to it, SHALL be
reported as undefined (`null`) rather than computed, and the NUM-26 check SHALL NOT be applied,
because a relative difference between two round-offs is of order one whatever the extraction does.
The summary records `routes_checked: false`. The currents and `Q_EOF` are still reported, and a
case asking only for `eof_rate` at zero bias SHALL run.

NOTE (NUM-27, migration off; PHY-22; RUL-0.1127-8; VER-133): where NUM-26's NOTE on migration leaves the check out,
the transport number and the conductance SHALL be `null` at every bias, the slope conductance `null` with nothing
solved, and a sweep SHALL give a note in place of the rectification ratio of a pair with such a member. Where another
term does drive a current, `t₊` and the chord conductance SHALL be `null` where `|I| ≤ 10⁻³ Σ_i |I_i|`, the floor of
the NOTE below, and the slope conductance where either of its two solves is under it. A sweep SHALL give a note and no
ratio for any pair with a member whose total is under that floor, with migration or without, since the ratio is then
one of two unresolved totals; `post/qoi.py` `rectification` SHALL refuse both kinds of pair. Between unequal
reservoirs, a case with migration off and no other term in force that NUM-26's NOTE counts as driving SHALL be refused
where it asks for a reversal potential or a crossing. The bias then reaches the ions through the flow alone, by the
body force on the charge that diffusion separates: on the pore of `test_without_migration.py`, 0.15 M against 0.3 M,
300 mV moved the total by 1.5 × 10⁻⁵ of itself, and by round-off without the flow.

NOTE (NUM-27, unequal reservoirs; FR-48, PHY-09; RUL-7.10-3): where the reservoirs differ, the current at
`V_bias = 0` is the junction's and the electrodes', not round-off, so the zero-bias NOTE above does not apply
there: the transport number is reported, and the routes are checked under NUM-26's NOTE on unequal reservoirs. Near
`E_rev` the total vanishes while each species still carries a current, so `t₊ = I₊ / (I₊ + I₋)` is a ratio over the
solve's error in the total, about 5 × 10¹⁵ at the searched zero on VER-95's pore: `t₊` SHALL be reported as `null`
where `|I| ≤ 10⁻³ Σ_i |I_i|`, the summed species currents. The floor is NUM-26's tolerance, because the route check
holds the total no closer than that fraction of the species currents, so below it the total, and the sign and size
of `t₊`, are not resolved; above it `|t₊|` is below 10³. The currents and `E_rev` are still
reported. The chord conductance `I/V_bias`, which diverges at zero bias and
changes sign at `E_rev`, SHALL be reported as undefined (`null`), and so SHALL the water's conductance `Q_EOF/V_bias`
(FR-61), because the difference in salt moves water at zero bias too. The slope conductance `G_d` is reported on request at any operating point, with equal
reservoirs too: two further solves of the run's last rung, each warm from its converged state, at the
cis-referenced bias `V_bias ± δ` (NUM-24's NOTE), so `G_d` is the same under either ground. `δ` = 1 mV: the central
difference's truncation is `δ² I‴/6`, about `(δ/V_T)²/6` = 2.5 × 10⁻⁴ of `G_d` where the current bends on the
thermal voltage's scale, and smaller where it is ohmic; each current's Newton remainder, measured at
2 × 10⁻¹¹ of the species current (NUM-26's NOTE), is divided by `2δ`, below 10⁻⁹ of `G_d` on VER-95's pore, whose
`G_d δ` VER-17's closed form at 2 M puts at about a tenth of the species current. The record holds `G_d` and `δ`.

NOTE (NUM-27, the reversal potential; FR-48; RUL-7.10-2): `E_rev` is found two ways, each refused beside equal
reservoirs. On one run, `outputs: [reversal_potential]`: from the converged state, a secant search over the
cis-referenced bias, its steps capped at 25 mV and by regula falsi once a sign change brackets the zero, each
iterate a warm solve of the run's last rung at the case's Newton settings, stops when a step is within
`rtol · V_T`, NUM-16's resolution of the potential; a search that needs more than 20 solves, or whose current does
not rise with the bias, SHALL be refused naming its iterates. The record holds `E_rev`, PHY-09's electrodes' term
`V_T ln(c_Cl,trans/c_Cl,cis)` and the iterates. On a sweep, `outputs: [reversal_crossing]`: on each line of members
equal but in the bias, each sign change of the current between adjacent recorded biases is interpolated linearly,
with no further solve; on evenly spaced biases its error is at most `|I₁ − 2I₂ + I₃| / (8|I′|)`, the curvature of
three neighbours over eight times the slope. As `rectification`, it is refused on one run and on a sweep with no
line of two biases.

**NUM-28.** The force on an embedded analyte SHALL be evaluated in domain form,

```
F_z = −∫_Ω ( T_M + T_H ) : ∇w  dV
T_M = ε ( E⊗E − ½|E|² I )        T_H = −p I + η ( ∇u + ∇uᵀ )
```

with `w` a smooth extension of `e_z` from the body, rather than as the surface integral
`F = ∮_S (T_M + T_H)·n dS`, for the superconvergence reason of NUM-24.

NOTE (NUM-28): the form as printed is exact only where `∇·(T_M + T_H) = 0` in the fluid. The divergence
theorem gives, in full,

```
F_z = ∮_∂B (T·n_B)·e_z dS = −∫_Ω T : ∇w dV − ∫_Ω (∇·T)·w dV
```

and in this model neither tensor is divergence-free: `∇·T_M = (ρ_ion + ρ_pore) E − ½|E|²∇ε`
([Landau, Lifshitz & Pitaevskii (1984)][landau1984]; derivation:
`knowledge/06-numerics-fem/derivations-of-numerical-methods.md`) and, from PHY-07
and PHY-08, `∇·T_H = −f + Re ϱ(u·∇)u` with `f` the body force the momentum equation actually
carries. Each contribution SHALL therefore carry its own consistency term,

```
F^em = −∫ T_M : ∇w − ∫ f_ion·w − ∫ f_KH·w − ∫ f_pore·w
F^hd = −∫ T_H : ∇w + ∫ f·w − Re ∫ ϱ (u·∇)u·w
```

with `f_ion = ρ_ion E` (PHY-08), `f_KH = −½|E|²∇ε` the Korteweg–Helmholtz force and `f_pore = ρ_pore E` the
force on the fixed charge PHY-16 deposits in the fluid, which the momentum equation does not carry (PHY-08). Written this
way each contribution equals the traction of its own tensor over the body's surface, so the domain
and surface routes agree contribution by contribution. Omitting the consistency terms leaves the
*split* a function of where the transition shell of `w` was placed — `∫ f_ion·w` is the electrical
force on all the fluid inside that shell, a quantity of the same order as the contributions
themselves — while leaving the total almost unaffected, which is exactly the plausible wrong answer
RSK-04 describes.

NOTE (NUM-28; §8.2.37 AM2; REV-224): where PHY-16 deposits charge in the fluid, `∇·T_M` also carries
`ρ_pore E`. `f_pore` is the kernel's term `Pore-charge force`, stated once and read by the split alone, in no
model's list of terms, so no solve assembles it; the run's fixed charge travels with its solution, so a split
read from a stored state takes the charge the solve took (WP7.09).

NOTE (NUM-28): the two consistency terms cancel in the sum only when the momentum equation carries every
force the Maxwell tensor implies, that is when `f = f_ion + f_KH`. The validated model omits `f_KH`
(PHY-23), so wherever the permittivity correction is active the printed form above differs from the
force by exactly `−∫ f_KH·w`. That term SHALL be reported alongside the force rather than absorbed
into it, so that the omission is a recorded measurement and not an unexplained route discrepancy.
It vanishes identically in a classical configuration and whenever the dielectric-gradient body force
is enabled, which is why VER-22 gates classically. `∇ε` in `f_KH` is the whole gradient of the
corrected permittivity, its wall fit's `(∂ε/∂d) ∇d` included where the correction file gives one
(PHY-23's NOTE): a gradient over the concentrations alone leaves the split short of the Maxwell
stress by that part.

NOTE (NUM-28): the contraction carries no `1/r` factor. For an axial `w`, `(∇w)_φφ = w_r/r = 0`, so the hoop
components of both tensors are contracted against zero and `T : ∇w = T_rz ∂_r w_z + T_zz ∂_z w_z`.
The integrals still carry the `r` weight and the NUM-07 integration-order floor, but they are not
singular forms.

NOTE (NUM-28): `w` SHALL be built by interpolation on the fluid alone, for the reasons NUM-24 gives for `ψ`,
and SHALL be verified to equal `e_z` on the body and zero on every other boundary before it is used;
an inverted or leaking extension returns the force on a different body with no other symptom
(QR-12).

**NUM-29.** The electromechanical and hydrodynamic contributions SHALL each be resolved to well
below 1 pN, the domain-form and surface-integral evaluations SHALL agree to better than 0.1 pN, and
the force feature SHALL carry its own mesh convergence study.

Rationale: at `V_bias` = +50 mV, `q_Hb` = −4 e and 300 mM NaCl the reference analyte case has
`|F^em| ≈ |F^hd| ≈ 10 pN` of opposite sign, so the net force is a near-cancellation of two
approximately 10 pN terms; an error in either integral flips the sign of the total and with it the
trapping landscape (RSK-04).

NOTE (NUM-29): agreement of the two routes on the *total* does not establish the split, and the split is what
RSK-04 concerns. An implementation MAY take a third route for `F^hd` alone — the analyte surface is
a Dirichlet boundary for `u`, so the assembled momentum residual paired with a test function equal
to `e_z` there is the traction integral itself, by the NUM-25 argument. It is independent of `w`
exactly, so it disagrees with the domain form precisely when a NUM-28 consistency term is missing or
mis-signed, which no comparison of the two stress routes can detect.

NOTE (the force surface, NUM-29, QR-12): the surface routes orient the traction
normal by the material on each side of the body's surface. A force surface whose two sides are not
one pair of materials all along it SHALL be refused, naming the surface and the materials it meets,
rather than oriented by a material's name, which would negate part of the traction without warning.
The sides SHALL be compared by material and not by domain name: `electrolyte`, `cis` and `trans`
are three names for one fluid, so a body straddling the seam between the lumen and a reservoir on a
supplied mesh meets one pair and SHALL pass, while a surface meeting a fluid on one side and a
solid on the other, or two solids, is the pair the gate is for and SHALL be refused. Refusing the
straddling body would refuse a configuration the reference model admits, the normal being oriented
by a star-shape test about the body's centroid that needs no single material pair.

### 6.8 Mesh resolution and adaptivity

**NUM-30.** The mesh SHALL resolve the double layer to the following targets.

| Parameter | Value |
|---|---|
| First wall layer `h₁` | `min(0.05 nm, λ_D/5)`, λ_D at `ε_r,f⁰`; 0.035 nm at 3 M, 0.05 nm at 0.05 M |
| Geometric growth ratio | 1.15 to 1.2 over ≈ 15 layers |
| Far-reservoir element size | 5 to 10 nm |
| Expected element count | 5 × 10⁴ to 2 × 10⁵ |

NOTE (NUM-30, the wall target and its ceiling): the 0.05 nm ceiling holds because `λ_D/5` at
0.05 M, 0.27 nm, would be coarser than the ion wall function's decay length, 1/6.2 = 0.161 nm, and
than stage 4's contour resolution, and five times the validated reference's pore-boundary size. The §5.3.1 NOTE on `numerics.mesh` is the contract.

NOTE (NUM-30): the reference reached the published results with graded free triangular meshing and no
boundary-layer node, at 120,917 triangles with minimum element quality 0.6378 and average 0.9765.

**NUM-31.** The wall-distance field `d` is PHY-02's (screened-Poisson approximation via
[Varadhan (1967)][varadhan1967]). Mollification to C¹ MAY be applied as that clause allows.

**NUM-32.** Goal-oriented dual-weighted-residual adaptivity targeting the ionic current
([Becker & Rannacher (2001)][becker2001]) MAY be provided as an optional refinement loop. It
SHALL NOT be a v1 default.

NOTE (NUM-32; §8.2.53 BC9): an estimate of a quantity's mesh error comes before any adaptivity, as
FR-46: a ladder of finer meshes, the observed order and an error bar. The ladder has four meshes or a
safety factor, takes its ratio from the element counts, since Netgen's meshes are not nested, and
reads only differences above Newton's stopping floor. The bar is the mesh error on the given contour.

NOTE (NUM-32, the estimate; FR-46; RUL-7.13-1): the estimate is taken on a *ladder*, three or more meshes of
one case that differ only in `numerics.mesh.size_scale`, and is of the coarsest, whose value is reported
untouched. With `h_k = N_k^(−1/2)`, `N_k` the element count, each three neighbouring meshes, coarse to fine, give
an observed order `p` from `(f₂ − f₁)/(f₃ − f₂) = r₃₂^p (r₂₁^p − 1)/(r₃₂^p − 1)`, `r₂₁ = h₁/h₂` and
`r₃₂ = h₂/h₃`, where the two differences share a sign ([Celik et al. (2008)][celik2008]). A difference under `10 × numerics.nonlinear.rtol` of the
finest value SHALL NOT be read: NUM-16 bounds a field's last update by `rtol`, and the two current routes differ
by up to 9.0 × 10⁻⁶ on the shipped examples (NUM-26). The finest three meshes whose two differences are read give
the reported order and Richardson's limit `F = f₃ + (f₃ − f₂)/(r₃₂^p − 1)`, with `p` capped at twice the element
order, the highest of the fields the model solves, the rate of a functional. The estimate `δ` is the larger of `|f₁ − F|` and the largest `|f₁ − f_k|`, and
the latter alone where those three give no order or one under 0.5. The bar is `1.25 δ` where the ladder is
asymptotic: two triples or more, each with an order in [0.5, twice the element order + 0.5], their spread at most
0.5. Otherwise it is `3 δ`, on a ladder of three meshes among them; these are the two factors of Roache's grid
convergence index ([Roache (1994)][roache1994]). No bar is under the floor. The record holds the orders, the limit, the estimate, the factor,
the floor, the bar and a verdict: `asymptotic`, `not-asymptotic`, `no-order`, or `floor` where no difference is
read. A ladder with a member that failed, or whose element count grows by under 1.21 between neighbours, a tenth
in `h`, SHALL get no estimate and a note. `size_scale` does not scale the mesher's grading: on VER-17's pore a
grading of 0.1 for 0.2 moves the current by 4.2 × 10⁻⁴ at a wall of 0.5 nm, a sixth of that mesh's error, and by
5.0 × 10⁻⁶ at 0.0148 nm, so the bar is the error of the sizes at the grading the mesh was built with. Four meshes
at a ratio of 1.5 cost 7.5 to 12 times the case's run, three 4 to 5. VER-100 proves the estimate.

**NUM-33.** Where the loop of NUM-32 is provided, the error estimator SHOULD be built from the
linear Poisson–Boltzmann surrogate rather than the full coupled adjoint.

Rationale: the surrogate estimator is justified on heuristic grounds only, but empirically retains
the optimal O(h²) rate in the quantity of interest at a fraction of the cost of the full adjoint.

NOTE (NUM-33): the published results carry no discretisation error bar. The COMSOL model report gives
element counts and mesh quality but no convergence study, so the mesh convergence study of §7 is new
work, and small disagreements with published numbers may originate in the reference's own
discretisation error.

**NUM-34.** Where any wall correction is active, the discrete wall-distance field of NUM-31 — as the
corrections read it, after mollification where the smoothing pass is applied — SHALL satisfy
`min d̄ ≥ −1 × 10⁻³ nm` over the fluid domain. A field violating it SHALL abort the run with the
QR-12 diagnostic naming the gate, the measured minimum, its location and the fraction of samples
below zero, and the measured minimum SHALL be recorded in the provenance manifest. A configuration
activating no wall correction reads no distance field and SHALL NOT be gated.

Rationale: the threshold is bounded on both sides and chosen between them. It cannot be zero,
because interpolating the field projects element-wise and leaves an interior residual of a few times
`10⁻⁴` nm whose sign is platform-dependent, so a gate at zero would gate the rounding mode. It
cannot be `10⁻²` nm, which is the ion wall function's own root `−P₂`: a gate there admits a
diffusivity of exactly zero as its last passing state, and it would restate a fitted coefficient
outside the correction data. One order inside the root and one order outside the projection residual
leaves the PHY-02 clamp free to absorb round-off — worst effect `5.8 × 10⁻³` on a factor whose wall
value is `6.0 × 10⁻²` — while refusing a field that is genuinely negative. Such a field is
under-resolved at the wall rather than marginally inaccurate, which NUM-26's route disagreement
reports independently and which the measured transition confirms: the minimum steps from
`−9.6 × 10⁻¹` nm to `+7.9 × 10⁻³` nm across a single refinement, so this gate discriminates a regime
and does not shave a tolerance.

NOTE (NUM-34, a sweep): every solve gates the field of the mesh it reads. A plan of a sweep gates it
before any solve too, once for each distinct mesh and each way its points read the distance, on a supplied
mesh and, where the plan has a store, on one that stages 5 and 6 generate (§5.3.4; RUL-12.04-4; VER-162).

<!-- bibliography-refs:start -->
[bank1981]: ../docs/reference/bibliography.md#bank1981
[becker2001]: ../docs/reference/bibliography.md#becker2001
[bernardi1999]: ../docs/reference/bibliography.md#bernardi1999
[boffi2013]: ../docs/reference/bibliography.md#boffi2013
[brooks1982]: ../docs/reference/bibliography.md#brooks1982
[celik2008]: ../docs/reference/bibliography.md#celik2008
[chaudhry2014]: ../docs/reference/bibliography.md#chaudhry2014
[docarmo1991]: ../docs/reference/bibliography.md#docarmo1991
[galeao1988]: ../docs/reference/bibliography.md#galeao1988
[gummel1964]: ../docs/reference/bibliography.md#gummel1964
[hughes1986]: ../docs/reference/bibliography.md#hughes1986
[hughes2000]: ../docs/reference/bibliography.md#hughes2000
[kelley1998]: ../docs/reference/bibliography.md#kelley1998
[landau1984]: ../docs/reference/bibliography.md#landau1984
[mercier1982]: ../docs/reference/bibliography.md#mercier1982
[metti2016]: ../docs/reference/bibliography.md#metti2016
[mitschabaude2017]: ../docs/reference/bibliography.md#mitschabaude2017
[roache1994]: ../docs/reference/bibliography.md#roache1994
[shakib1991]: ../docs/reference/bibliography.md#shakib1991
[slotboom1973]: ../docs/reference/bibliography.md#slotboom1973
[taylor1973]: ../docs/reference/bibliography.md#taylor1973
[varadhan1967]: ../docs/reference/bibliography.md#varadhan1967
<!-- bibliography-refs:end -->
