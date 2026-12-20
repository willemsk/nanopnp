# 02 · A charged pore: ePNP-NS vs classical PNP-NS

**Audience:** Computational scientists modelling ion-selective pores and running model ablations.  
**Runtime:** Under a minute.  
**Requirements:** `nanopnp` installed (see the *Getting started* guide).

Fixed protein charges are what make biological nanopores selective for cations or anions. Building
on the cylindrical pore from [example 01](../01-quickstart/README.md), this example adds a
negative fixed-charge ring behind the pore wall and solves the same geometry twice: once with the
validated ePNP-NS model ([Willems et al. (2020)][willems2020]) and once with classical PNP-NS (all
electrolyte corrections turned off).

Run all commands from this directory (prefix each command with `uv run` if running from a source
checkout).

## Supplying a fixed-charge field

`ring.field.yaml` is a `nanopnp/field/v0.5` field header declaring an areal charge density in the
`(r, z)` plane, its net charge (`q_net_e`), and an analytic `gaussian_ring` form positioned inside
the membrane just behind the pore wall. Real protein charge maps work the same way, pointing
`data:` at an array file instead of `form:`.

Both case files reference this field under `inputs.charge` with `format: field1`. During stage 7,
`nanopnp` projects the field onto the finite-element mesh and verifies that total charge is
conserved before solving. See the *Charge and permittivity fields* guide for supported quantities
and why direct permittivity maps are rejected.

## Commands

<!-- example: run -->
```console
$ nanopnp run epnpns.case.yaml --store store --run-dir run-epnpns
$ nanopnp run classical.case.yaml --store store --run-dir run-classical
$ nanopnp inspect run-classical
```

Because both runs share the same geometry, mesh, and fixed-charge inputs, the second run reuses
those cached artefacts from `store/` and recomputes only the materials and solve stages.

The only difference between `classical.case.yaml` and `epnpns.case.yaml` is that every entry under
`electrolyte.corrections` is set to `none`—classical PNP-NS is simply a configuration of the same
solver, not a separate code path. Running `nanopnp inspect run-classical` highlights this in the
manifest's `deviations` section, listing every correction switched away from the validated ePNP-NS
default (while `run-epnpns` has zero deviations).

To compare both runs side by side, run `nanopnp inspect run-epnpns run-classical`, which shows the
differing case fields, each run's deviations, and relative differences for every quantity.

## Automated verification

`tests/tier2/examples/test_examples_02_epnpns.py` (every push) and `tests/tier2/examples/test_examples_02_classical.py`
(nightly) execute the commands above verbatim and verify physical and provenance invariants:

- **Cation selectivity:** in both runs, the cation transport number `t+` exceeds `0.5` because the
  negative fixed charge enriches Na⁺ inside the lumen (catching any sign error in charge deposition
  or Poisson assembly).
- **Deviation tracking:** the classical run's manifest lists all six disabled corrections as
  deviations, whereas the ePNP-NS run lists none.
- **Dual-route agreement:** both ionic-current extraction routes agree within tolerance.

## Next steps

- Continue to [Example 03](../03-iv-sweep/README.md) to run a full I–V sweep and measure current
  rectification in an asymmetrically charged pore.

<!-- bibliography-refs:start -->
[willems2020]: ../../docs/reference/bibliography.md#willems2020
<!-- bibliography-refs:end -->
