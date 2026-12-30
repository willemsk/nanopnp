# Adding a physics model

This page is about the registered model. A physics model file (`models.physics`,
`nanopnp/physics-model/v0.10`) names one of these models with its switches and values.

A physics model is a registered list of terms with a builder (FR-20, QR-14; §5.4.4). The geometry, mesh, charge,
solver, post-processing, sweep, provenance and interface layers read what the model declares and
nothing else, so a model added this way runs from a case file to the report with no other edit.
This page is for developers; the normative statement is §5.4.3 of the
[specification](https://github.com/willemsk/nanopnp/blob/main/SPECIFICATION.md) and its NOTE on
what a model declares. It walks `poisson`, the smallest shipped model, as the worked example.

Users do not write weak forms (N1). A new model is a change to the package, reviewed like any
other, or comes from an installed package through `nanopnp.Registrar`, whose `model` door takes the
builder and declaration below and whose `variant` door appends terms to a coupled model
([Extensions](../guide/extensions.md)). Either way it must be verified before it is trusted.

## The two halves

**The declaration** is a frozen `ModelDeclaration`, registered with the model's name. It is read
before anything is built, because case validation decides whether a case can run before a mesh is
read. It is per *name*, not per class: `epnp-ns`, `pnp-ns` and `pnp` share one class and differ in
their lists of terms and in what they admit.

| Field | What reads it | What it decides |
|---|---|---|
| `kernel_terms` | `create`, the workbench | The model's list of kernel terms, `physics.coupled.EPNP_NS`, `PNP_NS` or `PNP`, or `physics.poisson.POISSON`, `PB` or `PB_LINEAR`; `terms`, the equations a reader shows, is derived from it, and `create` refuses a built model whose `terms` are another list |
| `options` | `resolve` | Which of the case-derived keywords reach the builder (the resolved `model_options`) |
| `switches` | `resolve` | The values of each switch record of `io/switches.py` the model honours (`flow`, `variable_density`, `inertia`, `dielectric_gradient_forces`, `log_variables`); any other value is refused |
| `solids` | `resolve`, the mesh gate | Whether `physics.solid_permittivities` means anything, and whether a mesh may carry a solid domain |
| `coefficients` | `resolve`, the solve | Whether `inputs.charge` (`fixed_charge`) and `inputs.eps_r` (`solid_fraction`) are accepted and passed |
| `wall_distance` | the mesh gate, the solve | Whether the PHY-02 distance field is computed, gated and passed |
| `strategies` | `resolve` | The values of `numerics.continuation` the model admits; `default_ladder` only for `epnp-ns` and `pnp-ns`, the models NUM-18 ends at, which `MODELS.register` enforces |
| `transport` | stage 11, the ladder, the GUI | Whether it is reached as a `TransportModel` |
| `reports_newton` | stage 10 | Whether its `solve` takes a Newton `callback` |
| `unread` | `resolve`, `require_runnable` | The case paths the model does not read; setting any of these to a non-default value is refused (PHY-21, §5.4.3) |

The declaration names no outputs: an output states what it needs of a declaration, and
`provided` in `post/outputs.py` offers those whose needs it meets (§8.2.32 AH1).

**The built model** satisfies the `PhysicsModel` protocol: its `name` (the registered name), its
`fields`, `species` (empty for one field), `boundary_conditions`, `scales` (the NUM-09 scale set),
`provenance`, `terms`, `essential_boundaries(boundaries)`, `relative_permittivity(solution)`, `space`,
`cold_state`, `residual_form` and `solve`. A model declaring `transport` also satisfies
`TransportModel`, the members of the coupled models that QoI extraction, the NUM-18 ladder, the
IF-07 export and the MMS harness read. Consumers reach it through `transport_model(solution)`,
which consults the declaration and refuses a model that does not declare transport.

## What each model does not read

A model accepts only the case keys that affect its equations or provenance. Every other case leaf that has a default in the schema is declared in `ModelDeclaration.unread`; setting any of these to a non-default value is refused at case resolution (PHY-21, §5.4.3):

| Model | Unread leaves |
|---|---|
| `epnp-ns` | None (reads every leaf) |
| `pnp` | `electrolyte.corrections.viscosity.{model, concentration, wall}`, `electrolyte.corrections.density.{model, concentration, wall}`, `numerics.elements.u`, `numerics.elements.p` |
| `pnp-ns` | All fifteen correction leaves, `steric.model`, `electrolyte.driver`, `numerics.wall_distance.sources`, `numerics.wall_distance.max_distance_nm` |
| `pb` | `pnp-ns`'s unread leaves, `numerics.elements.u`, `numerics.elements.p`, `numerics.stabilisation` |
| `pb-linear` | `pb`'s unread leaves, `numerics.nonlinear.max_iter`, `numerics.nonlinear.rtol` |
| `poisson` | `pb-linear`'s unread leaves, `electrolyte.concentration_M` |

## The worked example: `poisson`

`poisson` solves `−∇·(ε₀ε_r∇φ) = ρ_pore` over the whole domain, with no mobile ions (the PHY-21
NOTE on the electrostatic models). It is the configuration VAL-06 compares with APBS ([Baker et al. (2001)][baker2001]).

**The equation, in the mesh's units.** On the NUM-09 scales, `φ̃ = φ/V_T` and
`ρ̃ = ρ a²/(ε₀ ε_r,f⁰ V_T)` with `a = 1 nm`, the weak form is

```text
∫ ε̃ ∇φ̃·∇v r dr dz = ∫ ρ̃_pore v r dr dz,    ε̃ = ε_r / ε_r,f⁰
```

`ε̃` is 1 in the fluid, which is ion-free water at `ε_r,f⁰` whatever the permittivity correction
says (author ruling 13), and `ε_s/ε_r,f⁰` in each solid. The material split and the §4.4 `χ` blend
are `relative_permittivity_field`, the same function the coupled models use, so the two cannot
assign a solid differently.

**The class.** `PoissonModel` is a frozen dataclass carrying the electrolyte (for `ε_r,f⁰` and the
temperature of the scale set), the concentration, the element order, the fluid pattern and
`solid_permittivities`. Its terms are `physics.poisson.POISSON`, one kernel term whose three
contributions are the stiffness, the fixed charge and the surface charge, each written in
`physics/poisson.py` against the kernel's context and naming no backend (§5.4.1). Its `residual_form`
builds the context and composes the terms over Poisson's slots. The snippet is abridged:
`PoissonModel.residual_form` in `physics/single_field.py` also checks the element order and the
fixed charge.

```python
def residual_form(
    self,
    space,
    measures,
    *,
    fixed_charge=None,
    solid_fraction=None,
    surface_charge=None,
    surface_charge_boundary="wall",
    state=None,
    **kwargs,
):
    _reject_unknown(kwargs, f"{self.name!r}.residual_form")
    inputs = Inputs(
        permittivity=self.permittivity(space.mesh, solid_fraction=solid_fraction),
        fixed_charge=fixed_charge,
        surface_charge=surface_charge,
        surface_region=None
        if surface_charge is None
        else surface_charge_region(space.mesh, surface_charge_boundary),
    )
    context = potential_context(space, measures, inputs)
    slots = potential_slots(None if fixed_charge is None else fixed_charge.rule_order)
    return compose(self.terms, slots, context)
```

Three conventions carry over to any model:

- **Refuse what you do not understand.** The protocol's `**kwargs` lets models with different
  vocabularies share one interface, and `_reject_unknown` stops that becoming silence: a keyword a
  model ignores would run a different problem from the one asked for.
- **Accept `state`.** A restore rebuilds every model's residual through one call and passes the
  state, which a stabilised coupled model needs and `poisson` ignores.
- **Say what the quadrature is.** NGSolve estimates an integrand's order from its trial and test
  functions and does not see the `r` weight, so at P2 an axisymmetric stiffness term is integrated
  one order short. The measure adds that order, `Measures.weight_extra_order`, to every axisymmetric integral that states
  no rule of its own and has no `1/r` factor, so a model does nothing for it. Without it `poisson`'s three-layer
  capacitor is 3 % off next to the axis, and with it the error is round-off. A slot states `singular=True` for a `1/r` factor,
  and `extra_order` only for what its own integrand needs besides.

`solve` assembles the Jacobian of that same residual and takes one exact step from the essential
data. The source is then integrated by the same form as the operator, as the coupled models carry
`ρ̃_pore` inside their residual.

**The builder and the declaration.** The live `poisson` registration in `physics/registry.py`:

```python
MODELS.register(
    "poisson",
    Model(
        _build_poisson,
        ModelDeclaration(
            options=("order", "solid_permittivities"),
            switches=_ELECTROSTATIC_SWITCHES,
            solids=True,
            coefficients=COEFFICIENTS,
            unread=ELECTROSTATIC | LINEAR | frozenset({"electrolyte.concentration_M"}),
            kernel_terms=POISSON,
        ),
    ),
)
```

Every builder receives `electrolyte` and `concentration_M` beside the declared options, and may
refuse a configuration by raising `InvalidValueError` (`nanopnp.core.errors`), `ValueError` or
`TypeError`: `resolve` builds the model once and
reports the refusal naming `physics.model`. The model it returns must answer to the name it is
registered by, because every consumer finds the declaration by that name, and hold the declaration's
list of terms; `create` refuses one that does not. A coupled variant needs no builder of its own:
`registry.coupled_builder(name, terms)` builds a `CoupledModel` on the list, and
`physics.coupled.variant` makes a list from another by leaving terms out, and
`registry.coupled_variant(name, of, add)` registers one with terms appended. Building must not import NGSolve, because resolving a
case is how the command line validates it. The declaration above then decides the rest without
further code:

- a case switching `flow` on, or supplying `outputs: [current]`, is refused naming `poisson`, the
  key and what is admitted;
- `physics.solid_permittivities` and `inputs.charge` are accepted, and the solve passes the charge
  as `fixed_charge` on the model's own `scales`. A charge deposited from a structure reaches the
  model the same way, as the element-wise field stage 7 deposited, and a structure case protonates
  only for a model that declares `fixed_charge` ([From a structure to a
  charge](../guide/charge.md#which-models-take-a-charge));
- the mesh gate asks for the potential's boundaries and the two electrodes, and not for the
  distance sources or any concentration boundary;
- `numerics.continuation` must be `none`, and stage 11 records the bias with an empty selection;
- the IF-07 export writes `φ` and `ε_r` from the model's `scales` and `relative_permittivity`.

## The rule, and its one exemption

No module outside `physics/` may name a model class, compare with a registered model name, or spell
one as a literal. `tests/tier1/physics/test_model_interface.py` walks the package source to enforce it and
shows the walk firing on the code that should trip it. The exemption is `default_ladder` in
`solve/continuation.py`: §6.5 defines the NUM-18 ladder as a path through named models, so the
ladder names them. It is a strategy a model admits, not a branch on the model. The schema's default
`physics.model` and the validated default case write the validated model down as data, and may
spell its name.

The same file proves the claim end to end. `pnp`'s list of terms, registered at run time under a
name of its own through `coupled_builder` with `pnp`'s declaration, runs stages 10 to 12 from a case
file and reproduces `pnp` bit for bit; and each registered model's declared terms are shown to be the
ones its built model assembles.

## Before a model is trusted

A registered model runs; that does not make it right. Each `KernelTerm` states in `verified_by`
the analytic case that verifies it; one that states none is marked `unverified` in a run's manifest
and beside the workbench's equations, and the [reference of
terms](../_generated/reference/terms.md) lists the shipped ones' cases. Verify a model the way the
shipped ones are:
an analytic benchmark that localises an error to a single term first (for `poisson`, the
three-layer capacitor in `tests/tier2/numerics/test_poisson_layers.py`, whose exact solution the P2 space
contains), then a comparison against an independent code. Anything that departs from the validated
model goes behind a switch, default off, and is recorded in the provenance of every result.

<!-- bibliography-refs:start -->
[baker2001]: ../reference/bibliography.md#baker2001
<!-- bibliography-refs:end -->
