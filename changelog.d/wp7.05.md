WP7.05: the definitions (FR-32; FR-39; VER-92; §8.2.31 AG2; RUL-P7.1-1; RUL-7.05-1 to RUL-7.05-5). The
[plan](../docs/plans/phase-7/wp7.05-the-definitions.md) records the work.

- **Added** (RUL-7.05-1, RUL-7.05-3): a definition over a solved run, a constant with its unit or an expression in the
  grammar of a study's variables, given the unit of its result. It names a field, and a number of the run's record,
  by its stored key less its unit suffix, the characters a name cannot hold dropped (`phi`, `c_Na`, `bias`), a
  vector's components with `_r` and `_z` (`u_r`, `j_Na_z`), the point by `r` and `z` in nm, and the study's
  variables by their own names, a variable that another name hides listed in `Definitions.hidden`. It is checked
  once, from each name's unit, and evaluated on arrays at a run's located points, NaN where no value is finite:
  `nanopnp.post.definitions.check`, `for_fields`, `Definitions.evaluate`, `Definitions.at` and `DefinitionError`.
- **Added** (RUL-7.05-2): the library's list, each entry with a sentence that describes it: the Faraday constant `F`,
  the flow `speed`, the `space_charge` and each species' current density's size, `j_Na`.
- **Added** (RUL-7.05-2, RUL-7.05-5): each species' current density, `j_<species>_A_m2` in A/m², an `(n, 2)` field of
  `(r, z)` sampled with a run's fields from the flux bracket the residual assembles,
  `nanopnp.post.qoi.current_densities`. No current reads it. Near a wall it is only as accurate as the wall's
  mesh: on the charged example's 0.35 nm wall it shows a current into the wall 42% of the fluid's largest, 3% at
  0.1 nm. A run's fields file grows by about a fifth; a file that holds a species' concentration and not its
  current density reads as not written, and is written again. The unit `_A_m2` joins `core.quantities.UNITS`.
- **Added** (RUL-P7.1-1): `nanopnp.api.results.RunData` reads one run's folder: its record, its fields file, which it
  writes on request, its charge numbers, its study's variables and the definitions over them. The Analysis suite
  and the workbench's worker read a run through it. It is no name of `nanopnp`.
- **Changed** (code): `nanopnp.io.expressions` holds the parser, the order of definitions and one walk over the vetted
  tree, its arithmetic in an `ops`; `nanopnp.io.variables` resolves a case's variables on it and keeps every name
  it exported. A unit's exponent near a fraction of denominator at most 1000 is taken as that fraction, so
  `(c*a**3)**(1/3)` has the unit `mol**(1/3)` declares; no resolved number moves. `post.fields.Located.read`
  takes a vector's component.
- **Added** (VER-92): a Tier 1 test of the array walk against the exact one, point by point within 10⁻¹² and NaN exactly
  where the exact walk refuses, of the check's refusals with no field value, and, on the walked test pore, of each
  definition against the same arithmetic on the reads and of each species' sampled current density, summed over a
  cross-section, against its recorded current within 10⁻³.
