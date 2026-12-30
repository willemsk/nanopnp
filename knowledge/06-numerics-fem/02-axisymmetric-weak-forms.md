---
type: Numerics
title: 2. Axisymmetric weak forms
description: The axisymmetric weak forms, the axis and the quadrature order that avoids
  NaN.
tags:
- numerics
generated:
  by: claude-code/0.5.0-alpha.13
  at: '2026-10-14T00:00:00Z'
verified:
- by: process:tests/tier1/physics/test_stabilisation.py::test_ver41_element_size_is_about_93_per_cent_of_an_equilateral_edge
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier1/physics/test_stabilisation.py::test_ver41_element_size_is_the_square_root_of_twice_the_element_area
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/mesh/test_axis_weight_order.py::test_num07_weight_order_on_example_05
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/mesh/test_axis_weight_order.py::test_num07_weight_order_on_the_coupled_manufactured_solution
  at: '2026-10-16T00:00:00Z'
- by: process:tests/tier2/numerics/test_poisson_layers.py::test_ver56_poisson_reproduces_the_three_layer_capacitor_to_round_off
  at: '2026-10-16T00:00:00Z'
---

## 2. Axisymmetric weak forms

The forms are NUM-04 to NUM-07: the `r`-weighted Poisson, Nernst–Planck and Stokes forms (NUM-04),
the hoop-strain term `2η u_r v_r / r²`, whose omission is a silent correctness bug (NUM-05), and the
quadrature order of a `1/r` form (NUM-07). The published model's flow is the variable-density
formulation of PHY-07; the `r` weighting and the hoop term apply to it identically (derivation:
[Derivations of numerical methods and analytic benchmarks](derivations-of-numerical-methods.md)).

### 2.1 The axis, `r = 0`

NUM-06: `u_r = 0` is the only essential condition; the others are natural under the `r` weight
in the weighted space `H¹_1(Ω)` ([Mercier & Raugel (1982)][mercier1982];
[Bernardi, Dauge & Maday (1999)][bernardi1999]).

### 2.2 Quadrature — verified experimentally

It is tempting to assume Gauss rules on triangles never sample `r = 0`. **They do.** NGSolve's
order-2 triangle rule places all three points at edge midpoints — (0, ½), (½, 0), (½, ½) — so an
element with an edge on the axis is sampled exactly at `r = 0`. Reproduced on NGSolve 6.2.2606:

```
Integrate(gf*gf/(x*x)*x, mesh, order=2)  ->  nan
Integrate(gf*gf/(x*x)*x, mesh, order=3)  ->  correct
```

NUM-07 and NUM-08 state the requirement this measurement gives.

**The default order does not count the `r` weight [verified][^wp26][^wp711].** NGSolve
estimates an integrand's order from its trial and test functions, not from coefficient functions such
as `x`, so a non-singular `r`-weighted term is integrated one order below its degree. At P2 the stiffness
`eps grad(u).grad(v) r` (degree 3) and the source `rho v r` (degree 3) are integrated at order 2.
Measured with a bare `BilinearForm`/`LinearForm` pair on the WP26 three-layer capacitor
(`tests/tier2/numerics/test_poisson_layers.py`: `r` in [0, 3], `z` in [0, 10] nm, membrane on [4, 6] at eps
3.2/78.15, `rho_0 = -1e7 C m^-3`, 50 mV across, 130 triangles at `maxh = 0.7`), whose exact
piecewise-quadratic solution P2 contains, as the largest error over that test's 1,005 sample points
against the closed form. On NGSolve 6.2.2608, measured again at WP7.11 with the values of WP26 on
6.2.2606:

| Forms | Permittivity | Source | Order | Max error |
|---|---|---|---|---|
| `r`-weighted | layered | `rho_0` | default | 0.38 `V_T`, 3.0 % of the largest magnitude of `phi~`, 12.67; largest on the axis inside the membrane |
| `r`-weighted | layered | `rho_0` | `bonus_intorder=1` on both terms | 1.2 × 10⁻¹³ `V_T` |
| planar | layered | `rho_0` | default | 1.5 × 10⁻¹³ `V_T` |
| `r`-weighted | uniform, 78.15 | none | default | 2.4 × 10⁻¹⁵ `V_T` |
| `r`-weighted | layered | none | default | 1.6 × 10⁻¹⁵ `V_T` |
| `r`-weighted | uniform, 78.15 | `rho_0` | default | 3.4 × 10⁻² `V_T`, 0.56 % of the largest magnitude of `phi~`, 6.09 |
| `r`-weighted | uniform, 78.15 | `rho_0` | `bonus_intorder=1` | 2.7 × 10⁻¹⁴ `V_T` |

The planar forms, and a problem with no source, whose solution is linear in `z` in each layer, are
exact at the default to round-off. With uniform permittivity and the source the error is 3.4 × 10⁻²
`V_T`: the source is short too, and the layered permittivity adds the rest. `Measures.weight_extra_order = 1`, the
default for every model's axisymmetric forms (`SPECIFICATION.md` NUM-07 NOTE on the `r` weight; RUL-12.01-2)
**[tested: tests/tier1/physics/test_model_interface.py::test_num07_every_axisymmetric_integral_of_every_model_gains_one_order_for_the_weight]**, lets `poisson`
reproduce the capacitor to round-off **[tested: tests/tier2/numerics/test_poisson_layers.py::test_ver56_poisson_reproduces_the_three_layer_capacitor_to_round_off]**. The errors
above at the backend's own order are a recorded measurement, which no test asserts.

**What the extra order moves in the coupled models** **[tested: tests/tier2/mesh/test_axis_weight_order.py::test_num07_weight_order_on_the_coupled_manufactured_solution]** **[tested: tests/tier2/mesh/test_axis_weight_order.py::test_num07_weight_order_on_example_05]**. Measured through
`Measures.weight_extra_order` (0 against 1, added to every non-singular axisymmetric `volume` and
`surface` term) by `tests/tier2/mesh/test_axis_weight_order.py`, NGSolve 6.2.2606, stabilisation `none`:

| Case | At 0 → at +1 |
|---|---|
| VER-18 MMS, L2 error at `maxh` 0.1 nm | `c_Cl-` 4.61e-7 → 1.95e-7; `c_Na+` 6.33e-7 → 4.88e-7; `phi` 7.14e-6 → 7.03e-6; `u` 2.94e-6 → 2.88e-6; `p` 2.65e-4 → 2.41e-4. Finest-pair rates unchanged (about 3; `p` about 2.7); the coarse-pair rates of `c_Cl-` and `c_Na+` fall from 3.98 and 3.55 to 3.65 and 2.99, inflated at 0 by the quadrature error |
| Example 05, 0.5 M, +50 mV, reference mesh (WP34; a recorded measurement) | States differ by 4.9e-7 relative. `I` 2.414877e-10 A and `G` 4.829754e-9 S move by 1.7e-12 relative, `t+` 0.3746647 by 1.3e-10, `Q_EOF` 2.3335e-21 m³/s by 7.6e-8. In-pore (lumen within -1.85 ≤ z ≤ 12.25 nm, element centroids): `<c_Na+>` 0.50292 M, `<c_Cl->` 0.49632 M, mobile charge 1.530 e (1.098 e within 0.5 nm of the wall), all by ≤ 1e-9 |

On the reference mesh (WP34's recorded measurement, which no test reruns), the example-05 change is
real and not solver noise: each converged state is a root of its own form
(`|R|` 2.1e-11 and 1.8e-11 on the free dofs) and violates the other variant's at 7.3e-4. On the MMS
meshes (0.1–0.4 nm) the quadrature error is the same order as the discretisation error; on the
reference mesh (0.05 nm at the wall) it is invisible in every integrated quantity. The walks of VER-62 stand between: on
their coarse meshes the order alone moved the flow rate of example 02's classical case by 2.8e-4 and a current of the
2WCD walk with the shell by 2.6e-4, the largest of the fourteen walks **[verified][^wp1201]**. A run of
`nanopnp mesh` inside pytest calls `logging.basicConfig(force=True)` and silences `--log-cli-level`;
the test restored the root handlers while it ran the command. Source: WP34, 4 October 2026.

The test now solves example 05 on the reference region meshed at twice every size of section 5.2.2,
the wall's included: 14 511 elements against 44 316. On the reference mesh its two solves took
17 to 38 minutes on the Linux and Windows runners and 51 to over 120 on macOS, past the two-hour
per-test timeout on three of six macOS legs of the v0.8.0-alpha.19 and v0.8.0 release runs. On the
coarser mesh the separation it asserts holds wider: each state's own-form `|R|` is 3.3e-11 and 2.9e-11
against 1.5e-3 under the other form, the states differ by 1.5e-6 relative, the route agreement at 0 is
3.1e-9, and no compared number moves more than 1.7e-7 relative (`Q_EOF`). It ran in 353 s on a
four-core container against the reference mesh's 1 000 to 1 600 s on CI's Linux runners, which are
other machines; its time on macOS is expected to fit the bound and is shown only by the next
full-matrix run. The wall's 0.1 nm is coarser than NUM-30's `λ_D/5`, about 0.086 nm at 0.5 M, so the
quantities this mesh gives are not example 05's results. Source: PR #770, closing REV-p752-1,
6 December 2026.

### 2.3 `specialcf.mesh_size` is `sqrt(2|K|)`, and it evaluates pointwise **[tested: tests/tier1/physics/test_stabilisation.py::test_ver41_element_size_is_the_square_root_of_twice_the_element_area]** **[tested: tests/tier1/physics/test_stabilisation.py::test_ver41_element_size_is_about_93_per_cent_of_an_equilateral_edge]** {#23-specialcfmesh_size-is-sqrt2k-and-it-evaluates-pointwise}

On a 2D triangular element NGSolve's `specialcf.mesh_size` returns `√(2|K|)`, verified elementwise
against `Integrate(1, ...)` per element on a 14-element unstructured mesh of the unit square to a
maximum relative deviation of **2.4 × 10⁻¹⁵**. For the equilateral triangle of side `a` that is
`a√(√3/2) = 0.9306 a`, so the measure sits 7 % below the edge length — inside any stabilisation
tuning constant, and constant across element shapes to within the shape factor.

It also evaluates at a **located point**, `mesh(x, y)`, returning the containing element's value
rather than only working inside a quadrature loop. That is what lets a cell-Péclet diagnostic be a
sampler over the P2 nodal set rather than an element loop.

Both facts matter because every `τ` in `physics/stabilisation.py` is defined against this
convention: a change upstream would retune the whole stabilised mode with no diagnostic, which is
why `tests/tier1/physics/test_stabilisation.py` measures it rather than assuming it (VER-41).

---

[^wp26]: The WP26 implementation session, 30 September 2026: `records/plans/phase-3/wp26-physics-model-interface.md`.
[^wp711]: The WP7.11 build, 4 December 2026, NGSolve 6.2.2608: the seven solves of the table, each a bare
    `BilinearForm` and `LinearForm` on `tests/tier2/numerics/test_poisson_layers.py`'s `_capacitor()` mesh, Dirichlet at
    `cis` and `trans`, a direct solve, sampled where that file's VER-56 test samples:
    `records/plans/phase-7/wp7.11-the-tolerances-argued-and-the-exports.md`, *Outcome*.
[^wp1201]: WP12.01's walks recorded with the order alone, 30 December 2026, NGSolve 6.2.2608:
    `records/plans/phase-12/wp12.01-the-water-at-rest.md`, item 7's second *Outcome*.

<!-- bibliography-refs:start -->
[bernardi1999]: ../../docs/reference/bibliography.md#bernardi1999
[mercier1982]: ../../docs/reference/bibliography.md#mercier1982
<!-- bibliography-refs:end -->
