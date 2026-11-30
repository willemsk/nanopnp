---
id: REV-6.17-4
title: N1's boundary is reworded at Phase 7's plan, from what an extension may express to what the project validates and ships
area: interface
severity: medium
status: deferred
ruling: 'RUL-6.17-4: ruled, the direction and its time; deferred to Phase 7''s plan, which words N1 and puts the wording to the author; WP6.17 takes the check of the registrar''s signatures alone'
---

# REV-6.17-4: N1's boundary is reworded at Phase 7's plan, from what an extension may express to what the project validates and ships

Left by [WP6.17's plan](../../plans/phase-6/wp6.17-the-installed-packages.md), D1, on the author's ruling
RUL-6.17-4 ([the record](../../../specification/history/wp6.17-the-installed-packages.md)).

The exclusion N1 (§3.5) reads: "A general-purpose PDE framework. A developer writes terms within electrolyte
transport, and a physics model may be swapped, extended or composed of them (FR-40); an unrelated multiphysics
problem may not be posed (§8.2.53 BC5)." §5.5 repeats it twice, in the row of its level 2, "within electrolyte
transport (N1)", and in its sentence on the boundary of the framework; ADR-005 rejects "a general symbolic PDE
framework" on it. With WP6.17 an installed package adds a term through the registrar, so N1 reads as a limit on
what an extension may express.

The author questioned that boundary on 30 November 2026: keeping the program as extensible as planned and yet no
general framework may be the harder path and draw artificial lines; electrolyte transport in nanopores is the
first use, and other nanoscale phenomena with other physics may follow.

## The direction the author took

1. **N1 says what the project validates and ships, not what an extension may express.** The kernel and the
   registrar are neutral to the physics.
2. **The shipped and validated domain is electrolyte transport in nanopores.**
3. **Each new physics brings its own tests.** RUL-6.17-2 already has every term state the case that verifies it,
   and one that states none reads `unverified`.
4. **Nothing is generalised ahead of need.** When a second domain arrives, the design is made against two real
   cases, and whether the project's own physics moves behind the registrar is revisited then.

## What Phase 7's plan does

It words N1 on that direction and puts the wording to the author in its round, with the clauses that repeat N1:
§5.5's row of level 2 and its sentence on the boundary, ADR-005's rejected alternative, and §8.2.53 BC5, which
the ruling on that wording amends. Until then N1 holds as written. WP6.17 amends none of it.

## What an extension is handed that assumes an electrolyte

Read at `a068233`, whose code is `b274836`'s. WP6.17's registrar adds no parameter or field of its own that
names an ion, a species or an electrolyte, and its build brings this list to the doors as built (the plan's
item 7). Each entry is kept by WP6.17: the six shipped models and VER-85's fixture read them.

**The doors.** Two of the eight are kinds of an electrolyte by their names, `correction_model` and `steric_model`.
`variant` takes as `of` a coupled model alone, and the three coupled models solve an electrolyte; the variant
inherits its `of`'s `classical` and `flow` from `physics/registry.py:_COUPLED_ARGUMENTS`, `classical` the
electrolyte's corrections switched off. `solver` and `mesher` take a builder with no argument and assume none.

**What a door takes.**

- `physics/interface.py:ModelBuilder`: `model`'s builder is called by `physics/registry.py:create` with
  `electrolyte` and `concentration_M` beside the options its declaration names.
- `materials/models.py:ModelBuilder`: a correction's builder is called with a property of an electrolyte
  (`PropertyKind`) and an ion's name for `SPECIES_PROPERTIES`.
- `physics/nernst_planck.py:StericForm`: the concentrations' variables, the corrected coefficients and a species.
- `physics/interface.py:ModelDeclaration`: `switches` states a value for every switch of `io/switches.py:SWITCHES`
  (`flow`, `variable_density`, `inertia`, `dielectric_gradient_forces`, `log_variables`); `coefficients` is held
  within `COEFFICIENTS` (`fixed_charge`, `solid_fraction`, `surface_charge`); `transport`, `solids` and
  `wall_distance` are flags of this physics.
- `physics/interface.py:PhysicsModel`: `species`, "the solved ionic species", and `solid_blend`.
  `TransportModel` adds `electrolyte`, `steric_form`, `concentration_variables` and `cell_peclet`.
- `post/outputs.py:Need` is `transport` or `flow`; `Extraction` carries `bias_V`, `band_nm` and `quantities`.
- `physics/stabilisation.py:StabilisationModel`: `transport_contributions`, for one species, and
  `flow_contributions`.

**The term interface**, `physics/kernel.py`.

- `KernelTerm.drift` is a `Drift`, called with a context, a side and a species; the kernel adds it to the family
  `FLUX`, "a species' flux slot", as `c~_i b`, reading `side.variables.values[species]`.
- `KernelTerm.force` is a `Force`, added to the family `FORCE`, `momentum.force`.
- `Context`: `species` and `require_species`, `steric`, `stabilisation` and `fluid`.
- `Side`: `given_variables`, the concentrations' variables; `given_coefficients`, the corrected coefficients;
  `density`.
- `Inputs`: `permittivity`, `solid`, `fixed_charge`, `surface_charge`, `surface_region` and `screening`.
- Neutral in their signatures: `KernelTerm`'s `name`, `clause`, `display` and `contributions`; `Contribution`,
  a slot's family and a `Build` of the context; `Slot`.

**Checked as built** (WP6.17, item 7; RUL-6.17-4): `pipeline/registrar.py:Registrar`'s doors take `name`,
`builder`, `declaration`, `of`, `add`, `form`, `needs`, `extract`, `parameters`, `export` and `refusal`, and
`core/extensions.py:Registration` holds `kind`, `name`, `package`, `version`, `entry_point` and `digest`: none
names an ion, a species or an electrolyte, so none is renamed. `post/outputs.py:KeyParameters`, called with the
mesh and the case, assumes none. The two entries above that cite `physics/interface.py:ModelBuilder` and
`_COUPLED_ARGUMENTS` are the check's additions.

*Recommendation:* Phase 7's plan rewords N1 as the direction has it and moves no entry of this list for its own
sake: an entry moves where a second domain needs it, with that domain's case in hand. `Contribution` is the
neutral way in for a term. Whether a model of another physics can be declared through `ModelDeclaration`, which
states every switch above, has not been tried.
