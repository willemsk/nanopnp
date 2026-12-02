WP7.18: a field's name in the physics model (FR-32; FR-39; IF-03; VER-47; VER-71; VER-93; RUL-7.05-4; RUL-P7.2-1;
RUL-7.18-1, RUL-7.18-2). The [plan](../docs/plans/phase-7/wp7.18-a-fields-name-in-the-physics-model.md) records the work.

- **Changed** (schema): the case format is `nanopnp/case/v0.8` and a physics model's file
  `nanopnp/physics-model/v0.8`. A `v0.6` file of either reads as its upgrade, unchanged in every value; `v0.5` is
  refused, naming its migration. Every case's own key moves once, and the reported numbers of a stored run are
  worked out again from its stored solve on its next run; no solve is run again. A sweep plan made before this
  release is refused against its unchanged base case: re-plan it. The workbench writes a file it edits under the
  current identifier.
- **Added** (RUL-7.18-1): `physics.names`, the model's names of its solved fields, from the library's name (`phi`,
  `u`, `c_Na`, `j_Na`) to the model's, written in a physics model's file or in any case's `physics:` block. Every
  formula over the model's runs reads each field by it, a vector's components with `_r` and `_z`. A name held twice
  is refused when the file is read; a reserved name, one that `r`, `z` or a library entry holds, and one that two
  fields share are refused before anything is solved, naming `physics.names`; a Python keyword is reserved. A case
  whose fields clash under the library's own names, such as an installed model's field called `exp`, is now refused
  there too, where before only a formula over its run was. A key that is no field is listed by
  `Definitions.unused`. No stage key reads the table: a renamed case reuses every stored stage of its twin.
- **Added** (RUL-7.18-2): `RunData.names()` returns a run's table, and `RunData.definitions(names=...)` reads a run
  in another run's names, so that a formula over two runs is written in the first run's names.
- **Changed** (code): a run folder's key adds a table that is not empty, so a renamed case built in memory keeps off
  its twin's folder; a case with no table keeps its folder. `post.definitions.symbol` takes the table, and
  `post.definitions.field_names` and `post.export.field_keys` are new.
- **Changed** (code): a leaf checked alone, as a model file's values are when the workbench writes them, honours its
  field's declared constraints, such as a bound or a validator: a model file refuses such a value before it is
  written, not when a study reads it.
- **Added** (workbench): *Variable names*, a fifth Physics tool before *Exposed values*: a row per field the model
  solves, with what it is, its library name, a box for the model's name and a reset, and beside it the name a
  formula reads each field by. Maps and plot labels keep the library's names until Phase 8's rebuild (REV-7.18-1).
- **Added** (VER-93): a Tier 1 test that a renamed case and its study key every stage as their twin, that a renamed
  run reads its twin's arrays by the model's names, that each clash is refused naming `physics.names`, that the
  fields a model lists are those its fields file stores, that a `v0.6` case and physics model read as their `v0.8`
  twins, that a formula reads a second run in the first run's names, and that a renamed case built in memory keeps
  off its twin's run folder.
