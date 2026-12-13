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

`nanopnp` currently ships with one validated parameter file, `willems2020_nacl`, representing aqueous
NaCl at 298.15 K as used in Willems *et al.* (2020). Every coefficient is taken directly from the
reference COMSOL model report (rather than rounded summary tables), with inline comments recording
the provenance of each number. You can inspect the complete file verbatim on the
[shipped parameter files](../_generated/reference/correction-files.md) page.

Each concentration fit carries a declared validity range; beyond that limit, the property value is
clamped at its endpoint, and the run's provenance manifest records how often clamping occurred.

## Supporting additional electrolytes

Supporting a new electrolyte requires adding a YAML parameter file following the same
`nanopnp/corrections/v0.5` schema—no changes to solver code are needed. Additional electrolytes are
not bundled yet, as fitting and validating a full set of transport and dielectric corrections is a
substantial scientific effort in its own right.
