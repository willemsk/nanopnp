# Correction data files

In `nanopnp`, the empirical corrections of the ePNP-NS model are stored as **data, not code**. The
fitted coefficients for concentration- and wall-dependent diffusivity, mobility, viscosity,
permittivity, density, and steric ion sizes live in YAML files under `data/corrections/`. They are
bundled inside the installed package and listed by `nanopnp env`.

For the exact functional forms—and documented errata in earlier published tables—see the
[ePNP-NS physics notes](../_generated/model/knowledge/01-physics-epnpns/index.md) rather than
relying on summaries.

## Selecting a correction file

A case file configures electrolyte parameters in two places:

- `electrolyte.parameters` selects the YAML file supplying base electrolyte properties and fit
  coefficients.
- `electrolyte.corrections.<property>.model` chooses, for each property, either that file's fitted
  correction model or `none`. For diffusivity, mobility, viscosity, permittivity, and density, you
  can also enable or disable the `concentration` and `wall` components independently.

Setting a correction model to `none` invokes a registered identity model rather than branching to a
separate solver. Classical PNP-NS is simply ePNP-NS with its corrections turned off.

## Shipped parameter set

![NaCl correction factors for ions and solvent against salt concentration, and against distance from the pore wall](../assets/figures/correction-curves-light.svg#only-light)
![NaCl correction factors for ions and solvent against salt concentration, and against distance from the pore wall](../assets/figures/correction-curves-dark.svg#only-dark)

Salt and the pore wall both slow ions: mobility falls faster than diffusivity with concentration, and near the wall the water thickens as ions slow.
{ .np-caption }

`nanopnp` currently ships with one validated parameter file, `willems2020_nacl`, representing aqueous
NaCl at 298.15 K as used in [Willems et al. (2020)][willems2020]. Every coefficient is taken directly
from the reference COMSOL model report ([Willems (2020)][willems2020comsol]) rather than rounded
summary tables, with inline comments recording the provenance of each number (including the
underlying fits from [Gavish & Promislow (2016)][gavish2016], [Zhang & Han (1996)][zhang1996], and
[Simakov & Kurnikova (2010)][simakov2010]). The file also sets the ion and water sizes used by the
steric-exclusion model of [Borukhov et al. (1997)][borukhov1997]. You can inspect the complete file
verbatim on the [shipped parameter files](../_generated/reference/correction-files.md) page.

Each concentration fit carries a declared validity range; beyond that limit, the property value is
clamped at its endpoint, and the run's provenance manifest records how often clamping occurred.

## Supporting additional electrolytes

Supporting a new electrolyte requires adding a YAML parameter file following the same
`nanopnp/corrections/v0.5` schema—no changes to solver code are needed. Additional electrolytes are
not bundled yet, as fitting and validating a full set of transport and dielectric corrections is a
substantial scientific effort in its own right.

<!-- bibliography-refs:start -->
[borukhov1997]: bibliography.md#borukhov1997
[gavish2016]: bibliography.md#gavish2016
[simakov2010]: bibliography.md#simakov2010
[willems2020]: bibliography.md#willems2020
[willems2020comsol]: bibliography.md#willems2020comsol
[zhang1996]: bibliography.md#zhang1996
<!-- bibliography-refs:end -->
