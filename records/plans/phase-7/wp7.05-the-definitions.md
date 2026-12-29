# WP7.05 — The definitions

**Status: delivered, 2 December 2026.**
A definition over a solved run, a constant or an expression of the run's fields by short symbols, `r`, `z`, the
record's numbers and the study's variables, is checked once from its names' units and evaluated on arrays at
`Located` points, NaN where no value is finite (§3.1's NOTE; RUL-7.05-1, RUL-7.05-3; D1 to D5). One walk,
`io/expressions.py`, serves the case's variables, exactly, and the definitions, its arithmetic in an `ops`. The
library's list holds `F`, `speed`, `space_charge` and each species' current density, sampled with the fields from
the residual's flux bracket, delivered as solved with its error at a wall stated (RUL-7.05-2, RUL-7.05-5; D9).
`api/results.py:RunData` reads a run's folder; the Analysis suite and the worker read through it (D6). VER-92:
`tests/tier1/test_definitions.py`, `tests/tier1/test_results.py`. Live: a field's symbol is made by
`post.definitions.symbol` alone; no current reads `j_<species>_A_m2`; a fields file without it is written again.

Planned on 2 December 2026 on the code at `70413af` by Fable 5.2 at high effort, under `/np-carry`: the draft, then
three later helpers on Fable 5.2 at high. It inherits WP7.03's catalogue of quantities and WP7.04's `Located`.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** The library learns to evaluate a formula you write over a finished run. At any point of a map
or a cut, a formula reads the solved fields by short names, such as phi for the potential and c_Na for sodium's
concentration, with the point's r and z, the run's reported numbers and its study's variables. Its units are
checked before any value is read. A ready-made list comes with it: the Faraday constant, the flow speed, the
space charge and each ion's current density, which a run's stored fields now hold. Nothing shows on screen yet:
the screens belong to the workbench's rebuild. No reported number moves.

**Cost.** One carried session, about two agent hours; your touches are this plan's merge and the package's. A
run's file of fields grows by a fifth and takes twice as long to write, 0.4 seconds for 3,000 cells.

**What could go wrong.** Near a charged wall on a coarse mesh, the map of an ion's current density shows current
entering the wall, where the true value is zero: 42% of the largest value in the shipped charged example, 3% on
a wall mesh of 0.1 nm. You would notice arrows pointing into the wall; a finer mesh cures it. You ruled it
shipped as solved, with this stated in the guide and beside the variable.

**Your call.** Nothing is open here. You ruled that a field's name may be changed in the physics model: that is
the next package, and its plan asks you how two runs with different names are compared. *Recommendation:* merge
this plan; it builds the names that package lets you change.

## Execution brief

**Scope.** AG2's evaluator of expressions is split. One walk reads the vetted tree; its arithmetic is exact for a
case's variables, as today, or runs on NumPy arrays for a **definition**: a constant with its unit, or an
expression of a run's fields, `r`, `z`, the run's numbers, its study's variables and other definitions (§5.3.5). A
definition is checked once, without a field value, then evaluated at the located points of a run's fields. Each
ion's current density is sampled with a run's fields, for the library's list (RUL-7.05-2). A facade in `api` reads
a run's record, fields and definitions from its folder. No results file and no screen (RUL-P7.1-1); no case's
resolved number, stage key or stored number moves.

**Dependencies.** WP7.04, merged. None on another stream.

**Pointers.** §8.2.31 AG2; §3.1's NOTE on a definition over a solved run, written with this plan; §5.3.1's NOTE
on `variables:`; §5.3.5's sentence on the results; WB-58; RUL-P7.1-1; RUL-7.05-1 to RUL-7.05-5; FR-32; FR-39;
NUM-23; QR-13; RSK-15; VER-45; VER-61; VER-88; VER-90; VER-92, born with this plan; the architecture survey's R4
and its targets for `post/definitions.py` and `api/results.py`. The word caps of a plan are exceeded by
RUL-7.05-2, which put a second package's work in this one.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The split | A new `io/expressions.py` holds the parser, the order of definitions and one `walk` over the vetted tree. The walk checks the dimensions; the magnitudes' arithmetic belongs to its `ops`, as `MathOps` has it: `ExactOps`, today's fractions and refusals; `CheckOps`, exact on constants and *varies* elsewhere; `ArrayOps`, NumPy. `io/variables.py:resolve` walks with `ExactOps`, and returns and refuses what it does today | The phase entry; R4; the semantics written once, as QR-13 asks of the forms. Decided by the plan |
| D2. The names an expression reads | Short symbols. A field, and a number of the run's record, is named by its stored key less its unit suffix, the characters a name cannot hold dropped: `phi`, `p`, `c_Na`, `c_Cl`, `bias`, `current`; a vector's two components by its symbol with `_r` and `_z`: `u_r`, `u_z`, `j_Na_r`, `j_Na_z`; the point by `r` and `z`. The library carries each unit. Two keys of one symbol are refused, naming both. A variable of the run's study is read by its own name, as a constant at the value and in the unit the run recorded; where a field, `r`, `z`, a number of the record, a library entry or a user's entry has that name, the variable is hidden and `Definitions.hidden` lists it. No name can be changed here: `symbol` is the one place a name is made, and WP7.18 sets a model's own names there | WB-58 names the fields, the constants, `r`, `z` and the run's quantities, and no spelling. A run stores `c_Na+_mol_m3`, which no expression can hold. A study may name a variable `r`, and its run must stay readable. Ruled by the author: RUL-7.05-1, "Short symbols"; RUL-7.05-3, "Yes, read them"; RUL-7.05-4, "In the physics model", a package of its own (RUL-P7.2-1) |
| D3. Checked once, then evaluated | The check needs each name's unit and no field value. It refuses a construct off AG2's whitelist, an unknown or reserved name, a cycle, unlike dimensions, a declared unit of another dimension, a base with a unit under an exponent that varies, and what the exact walk refuses among constants. Evaluation refuses nothing: a point with no finite value reads NaN, as a point outside a field's set does, and later operations carry it. The result is in the declared unit | §5.3.5: "parsed as a study's variables are". NaN: WP7.04's D2 and D3 show a gap where a field has no value, and a map must not fail on one point. Decided by the plan |
| D4. The library's list | Each entry is a definition a user can read: the Faraday constant `F`; `speed`, `sqrt(u_r**2 + u_z**2)` in m/s, on a run with a velocity; `space_charge`, `F` times the sum of each species' charge number and concentration, in C/m³, the charge numbers read from the run's case; and for each species whose current density the fields hold (D9), its size, `j_Na`, `sqrt(j_Na_r**2 + j_Na_z**2)` in A/m². The library gives each entry a sentence that describes it | WB-58 lists "space charge, flow speed, each ion's current density"; the phase entry named no list. Ruled by the author: RUL-7.05-2, "All three now", in "One larger package" |
| D5. The module | `post/definitions.py`: `check(entries, available, numbers)` returns a `Definitions`; `Definitions.evaluate(name, read)` takes a function from a name to its array; `for_fields(fields, entries, valences, numbers)` binds the names to a run's fields, and `Definitions.at(name, located)` reads through WP7.04's `Located`; `Definitions.description(name)` is the library's sentence. An entry is an `io.variables.Variable`. A refusal is a `DefinitionError`, an `InvalidValueError` naming the definition | §5.3.5; R4. A walk free of the mesh is what the test of arrays against scalars needs. Decided by the plan |
| D6. The facade | `api/results.py:RunData` reads one run's folder: `open` and `held`, `record`, `fields(write=False)`, `write_fields`, `valences` and `definitions(entries)`. The Analysis suite's model reads its records and its fields file through it, and the workbench's worker writes the file through it. It is no name of `nanopnp.PUBLIC`. `docs/project/modularity-layering.yaml` gains `api → post` | RUL-P7.1-1: "a facade that reads a run through `api` alone"; the survey's `api/results.py`. Phase 8's tree names the public results side. Decided by the plan |
| D7. The test, VER-92 | Tier 1. Arrays against the exact walk, point by point: fourteen well-conditioned expressions within 10⁻¹²; on special values, NaN exactly where the exact walk refuses; each refusal of the check with no field value. On the walked test pore, through the facade, each definition against the same arithmetic on `Located.read`, and each species' sampled current density, summed over a cross-section, against its recorded current | The phase's verification row. The bound: at most twelve operations, each within an ulp, none cancelling, about 10⁻¹⁴; two decades are left to a platform's `pow`, `exp` and `log`. Decided by the plan |
| D8. Public names | Nothing breaks: `resolve`, `Variable` and every name another module imports from `io.variables` stay there. `changelog.d/wp7.05.md` lists what is added. `Registrar.API_VERSION` and the case schema stay | F4. Decided by the plan |
| D9. Each ion's current density | Sampled with the fields. `post/export.py:fields_of` adds, for each species of a model that solves transport, `j_<species>_A_m2`, an `(n, 2)` array of `(r, z)` on the fluid's nodes: `z_i F D_0 c_0 / a` times the negated sum of the flux slot's contributions, the bracket the residual assembles, set into a carrier of the concentration's order as every field is. It carries every term in force, an extension's drift among them, and no stabilisation. It is a field for a map, an arrow and a cut: no current, conductance or transport number reads it (NUM-23). A fields file that holds a species' concentration and not its current density reads as absent, and is written again. It is delivered as solved: §3.1's NOTE, the guide and the descriptions of its entry and components state its error near a wall, and the library computes no caution for a run | QR-13: the bracket is written once, in `physics/`. The survey has it "sampled when the fields are exported". The file's header keeps its layout. Ruled by the author: RUL-7.05-2, in this package; RUL-7.05-5, "As solved, limits stated". Its form is decided by the plan, on the measurements below |

### Grounding

Each fact is read on `70413af`.

**D1.**

- `io/variables.py:_parse` vets a tree against the whitelist (`_admit`), at most `MAX_EXPRESSION_LENGTH`
  characters; `_names` gives the names read; `_order` sorts the variables and refuses a cycle.
- `io/variables.py:_Evaluator(env, units, where, text)` walks the tree over pint quantities in root units with
  `Fraction` magnitudes, checking dimensions and values in the one walk. `_carry` turns a fraction above
  `_EXACT_BITS` into a float and refuses a non-finite one; `_power` is exact for an integral exponent up to
  `_EXACT_POWER` and `float ** float` otherwise; `sqrt` is `_power(·, 0.5)`; `exp` and `log` are `math`'s.
- `resolve` is the evaluator's one caller, through `_variable_value` and the field sites. `io/models.py`,
  `api/project.py`, `gui/web/frame.py` and three test modules import `Resolution`, `Variable`,
  `expression_paths`, `field_unit`, `numeric_paths`, `resolve` and `SUFFIX_UNITS` from `io.variables`.
- Every refusal is `_Where.problem`, a `CaseValidationError` with `case_paths` and `file`; `_order` builds its
  own, on `variables.<name>` paths; an unknown name's sentence says "of the case". VER-88 (c) passes
  `raise x.problem(...)` by the return annotation of a function named `problem` in the raising module
  (`validation/errors.py:_returns_error`).
- `_registry()` is `pint.UnitRegistry(non_int_type=Fraction)`, pint 0.26.2. Its root unit of mass is the gram:
  1 V is 1000 root units, 1 Pa and 1 N 1000, 1 S 10⁻³; m/s, mol/m³, C/m³ and A are 1 (measured). `str()` of a
  root unit that has an exponent raises `ValueError` in this registry (measured), so a message names a unit by
  the text the user or the catalogue wrote.
- `np.power(nan, 0.0)` and `np.power(1.0, nan)` are 1.0, and `1/inf` is 0.0 (measured): a walk that maps
  non-finite values to NaN only at its end reads `1/(1/n)`, `(1/n)**0` and `1**(1/n)` finite at `n = 0`.
- Measured by a spike outside the repository, a NumPy walk of `_parse`'s trees against `_Evaluator` point by
  point: over the fourteen expressions of D7 at 2,000 points each, operands in [0.5, 2] times their unit, the
  largest relative difference is 9.7 × 10⁻¹⁶; over thirteen expressions on the 64 pairs of
  {0, −0, 1, −1, 2, −8, 0.5, 10³⁰⁸} the array is NaN exactly where the exact walk refuses. At a subnormal
  operand, 10⁻³²⁰, the array is NaN where the exact walk carries a fraction beyond a double's range and returns
  a number. 10⁶ points take 0.18 s; one exact evaluation takes 0.58 ms.

**D2.**

- `post/fields.py:_held` resolves a quantity through `FIELD_ALIASES` (`potential`, `u_r`, `u_z`), then as a key
  of `whole[2]` or `fluid[2]`. The keys are `post/export.py:attribute_name`'s: `phi_V`, `u_m_s`, an `(n, 2)`
  vector, `p_Pa` and `c_<species>_mol_m3`.
- A species takes its parameter file's name, `Na+` and `Cl-` in `data/corrections/willems2020_nacl.yaml`;
  `io/case.py:Species.name` is any string. Example 01 and the test pore hold `c_Na+_mol_m3` and `c_Cl-_mol_m3`,
  which `_NAME`, `[A-Za-z][A-Za-z0-9_]*`, refuses and `ast.parse` reads as a sum.
- `core/quantities.py:unit_of(key)` gives the `Unit` of a key's longest suffix, `None` for none; `Unit.pint` is
  the text pint parses.
- The test pore's `RunRecord.quantities` hold the floats `bias_V`, `conductance_S`, `current_A`, `eof_m3_s`
  and `transport_number`, the integer `clamp_activations`, and booleans, lists and mappings.
- `Located.points_nm` is `(n, 2)` in `(r, z)`; `Located.read(quantity)` returns an array of `Located.shape`,
  NaN outside the field's set.
- `io/variables.py:Variable` is frozen and strict: `value` or `expression`, and `unit`, `dimensionless` by
  default.
- `post/fields.py:_held` gives a vector's component only through `FIELD_ALIASES`, and refuses any other
  `(n, 2)` key. `gui/web/analysis.py:quantities_of` lists the keys of one dimension and the aliases;
  `plot/data.py`'s menu is written by hand. A new `(n, 2)` key enters no list of a view.
- A run's `manifest.json` holds `inputs.variables`, `None` for a case with no variable, else
  `{definitions, fields}`; `definitions[name]` is `{written, value, unit}`, the value a float in the declared
  unit (`io/models.py:VariableRecord.manifest`). `io/manifest.py:read(path)` returns the manifest as a mapping;
  `MANIFEST_FILENAME` names the file.

**D4.**

- `core/constants.py:FARADAY` is 96485.33212331001 C/mol.
- A run's charge numbers are in its `case.yaml` (`io/manifest.py:CASE_FILENAME`), which
  `pipeline/case.py:loads_case` reads: `electrolyte.species`, each a `name` and a `z`. `SolutionFields` holds
  none; its `bulk_mol_m3` is keyed by each species' attribute.
- No module computes a space charge or a speed of the solved fields.

**D9.**

- `physics/kernel.py:contributions(terms, slot, context)` returns a slot's summed contributions before its
  closing. For `coupled_slots`' `FLUX` slot of a species that is `D̃ ∇c̃` plus `c̃` times each term's drift, on
  either branch of NUM-02; the slot's closing, `_negated_flux`, is its negated product with the test function's
  gradient, so the dimensionless flux is the negated sum. `post/qoi.py:_indicator_integrals` builds the context
  it needs, with the indicator as each test function; without `tests` the context builds no permittivity.
  `physics/nernst_planck.py` and `physics/steric.py` read no measure.
- `core/scaling.py:Scales.flux_mol_m2_s` is `D_0 c_0 / a`. `ModelSolution` carries `wall_distance_nm`,
  `solid_fraction` and `solid_fraction_gradient`; `model.species` is empty for a model with no transport.
- `post/export.py:sample_at` sets an expression into an `H1` or `VectorH1` carrier over the whole mesh, on the
  fluid's materials, and reads it at the nodes. For a flux, which jumps between cells, that is a projection: the
  stored field is continuous.
- `post/export.py:fields_of` is the one maker of a `SolutionFields` from a state; `pipeline/run.py:write_fields`,
  `RunResult.fields` and `plot/figures.py` reach it through `solution_fields`. `export_fields`, the XDMF export,
  calls `sampled_fields` and stays as it is.
- `core/quantities.py:UNITS` has no `_A_m2`; `unit_of` takes the longest suffix. `post/qoi.py` imports nothing of
  `post/export.py`.
- `FieldsHeader` forbids a key it does not name; a field is an entry of its `fields`, so a new field changes no
  layout. `RunRecord.quantities` holds `currents_A`, each species' current by name.
- Measured by a spike outside the repository, the density sampled as D9 has it and read through `Located`. On
  the test pore, uncharged, its `j_z` summed over the cross-section at `z = 0`, 4,000 midpoints, is each
  species' `currents_A` within 1.6 × 10⁻⁴ for Na⁺ and 1.8 × 10⁻⁴ for Cl⁻. At wall sizes of 1, 0.5, 0.25 and
  0.125 nm the total is within 1.7 × 10⁻⁴, 6.2 × 10⁻⁵, 2.0 × 10⁻⁵ and 3.3 × 10⁻⁶ of the recorded current at
  `z = 0`, and 19%, 13%, 5% and 2% below it 0.1 nm inside the pore's mouth, where the flux turns the corner. The
  wall-normal part over the pore's middle two thirds is 6%, 0.9%, 0.1% and 0.01% of the axial one.
- On `examples/02-charged-pore/epnpns.case.yaml`, a charged wall under ePNP-NS, Na⁺'s wall-normal part at the
  wall, which is zero in the model, is 1.4 × 10⁶ A/m² at the shipped wall size of 0.35 nm, 1.0 × 10⁵ at 0.1 nm
  and 1.7 × 10⁴ at 0.05 nm: 42%, 3% and 0.5% of the fluid's largest, 3.2 × 10⁶. The diffusive part alone is
  3.3 × 10⁶ there, and migration cancels it. The cross-section's total at `z = 0` is within 2.7 × 10⁻³,
  7.9 × 10⁻⁴ and 2.0 × 10⁻⁴ of the recorded current.
- Sampling the two densities takes 0.21 s on 2,839 cells, where `fields_of` takes 0.18 s today; the file grows
  from 540 kB to 647 kB.

**D6.**

- `api/session.py:Session.open` returns `pipeline.run.open_run`'s `RunResult`, which needs the store and
  restores the fields through the backend; `Session.read` returns a `RecordedRun`, with no field.
- `gui/web/analysis.py:AnalysisModel.record` is `io.runs.held_record`, which `choices` and `solve_hash` call
  too. `AnalysisModel.fields(run)` reads `run / FIELDS_FILENAME` by `post.fields.read_solution_fields`, keeps
  the last four by path and modification time in a table of the class, and returns `None` where the file is
  absent, refused or of another solve than the record's. `gui/web/analysis_tools.py` reads through the model.
- `gui/render.py:render_fields`, a child process, calls `pipeline.run.write_fields(run)`, which opens the run
  with its store and writes `<run>/fields.npz`.
- `docs/project/modularity-layering.yaml` holds no `api → post` row. It holds `api → io`, `api → pipeline`,
  `post → io`, `gui → api`, `gui → io`, `gui → post` and `gui → pipeline`, each kept by other imports.
- Six more modules of `gui/` read a record through `held_record` or `read_record`, or name its file: `render.py`,
  `web/runs.py`, `web/study.py`, `web/study_tools.py`, `web/meso.py` and `web/pages.py`.
- `core/public.py:PUBLIC` holds twenty names; `tests/tier1/test_public_api.py` keeps `import nanopnp` free of
  the solver and of NumPy. `numpy` and `pint` are imported inside functions (`.claude/rules/python.md`).

**D7.**

- `tests/conftest.py:cylindrical_pore_case` is walked by
  `Session(Store(tmp_path / "store")).run(Case.load(case))` in 1.2 s (measured). Its run directory,
  `store/runs/run-probe-<hash>`, holds `case.yaml`, `manifest.json` and `run.json`; `write_fields` adds
  `fields.npz` in 0.03 s, with `phi_V` on `whole` and `c_Cl-_mol_m3`, `c_Na+_mol_m3`, `p_Pa` and `u_m_s` on
  `fluid`.
- The highest `VER-` identifier is VER-91.

### Implementation details

**Item 1, the walk.** A value is a magnitude and a pint unit in root units. `walk(tree, env, ops, site)` returns
one. Each refusal is raised through a method of the caller's site that is annotated to return an error, so that
VER-88 (c) reads it: `problem(message)`, `unknown(name)` and, for the order, `cycle(names)`. The unit rules are
the walk's, for every `ops`:

| Node | Unit rule |
|---|---|
| number | dimensionless |
| `+`, `-`, `min`, `max` | one dimension, else refused; the first operand's unit |
| `*`, `/` | the product, the quotient |
| `**`, `sqrt` | the exponent dimensionless, else refused. A dimensionless base gives dimensionless; a base with a unit takes `ops.scalar(exponent)`, refused where that is `None` |
| `exp`, `log` | the argument dimensionless, else refused |

| `ops` | Magnitudes | Where no value |
|---|---|---|
| `ExactOps` | `Fraction` or `float`, as `_Evaluator` computes them today, `_carry` after each node | refuses through `site` |
| `CheckOps` | an exact number, or `VARIES`, which any operation on it returns | as `ExactOps` on exact operands |
| `ArrayOps` | `float64` arrays, 0-d for a constant, under `np.errstate(all="ignore")` | NaN |

`ops.scalar` is the number itself, `None` for `VARIES`, and for an array its `float` where 0-d. `ArrayOps` maps
a non-finite result to NaN after each node, takes `min` and `max` by `np.minimum` and `np.maximum`, and sets a
power NaN where either operand is.

**Item 2, the names (D2, as ruled).** `symbol(key)` is `key` less `unit_of(key).suffix`, each character outside
`[A-Za-z0-9_]` dropped. `for_fields` offers every scalar field by its symbol, the two components of an `(n, 2)`
field as its symbol with `_r` and `_z` (`u_r`, `j_Na_z`), `r` and `z`, and each entry of `numbers` by its symbol.
A field's unit is its suffix's `Unit.pint`, dimensionless without one; `r` and `z` are in `nanometer`. A symbol
that is no name, or two keys of one symbol, is a `DefinitionError` naming the keys. A user's entry may not take a
symbol, a library entry, `r`, `z`, `auto` or a function's name. `Located.read(quantity, component=None)` gains
the component: with one, `quantity` is an `(n, 2)` key and the read is of that column; `_held` takes it, and an
alias reads as today.

**Item 2, the study's variables (D2).** `for_fields` takes `variables`, a mapping of a name to a `Variable` that
holds a `value` and a `unit`. One whose name is offered above, or is a library entry's or a user's entry's, is
left out, and `Definitions.hidden` lists the names left out, in the mapping's order. The others are entries, below
the library's: `entries = {**kept, **library, **user}`.

**Item 2, check and evaluate.**

```python
def check(
    entries: Mapping[str, Variable],
    available: Mapping[str, str],
    numbers: Mapping[str, tuple[float, str]] | None = None,
) -> Definitions: ...
def for_fields(
    fields: SolutionFields,
    entries: Mapping[str, Variable] | None = None,
    *,
    valences: Mapping[str, int] | None = None,
    numbers: Mapping[str, float] | None = None,
    variables: Mapping[str, Variable] | None = None,
) -> Definitions: ...
```

`available` maps a name to its unit as pint parses it; `for_fields` takes `numbers` by record key. `check`
parses each entry, orders them, and walks each with `CheckOps`: a `value:`
entry is exact, a name of `available` is `VARIES`, a name of `numbers`, `(value, unit)`, is exact. It keeps each
entry's tree, its root unit and, where exact, its value, and refuses a declared unit of another dimension and an
exact value that no `float` holds.
`Definitions.names` lists the entries, the library's among them, `unit(name)` is the declared unit, and
`constant(name)` the exact value in it, or `None`. `evaluate(name, read)` walks with
`ArrayOps`: `read(symbol)` is multiplied by the root factor of the symbol's unit, an entry it reads is evaluated
first, once, and the result goes to the declared unit by `scale` and `offset`, taken from the exact conversions
of 0 and 1 root unit. `at(name, located)`, of a `Definitions` that `for_fields` made, reads a field by `located.read`, `r` and `z`
from `located.points_nm`, and returns an array of `located.shape`.

**Item 2, the library (D4, as ruled).** `for_fields` adds `F`, `{value: FARADAY, unit: "C/mol"}`; `speed`,
`{expression: "sqrt(u_r**2 + u_z**2)", unit: "m/s"}`, where the fields hold `u_m_s`; and, where `valences` are
given and each species has its concentration, `space_charge`, `{expression: "F*((1)*c_Na + (-1)*c_Cl)", unit:
"C/m^3"}`, written from the species' charge numbers and symbols; and for each key `j_<species>_A_m2`, the
symbol itself, `j_Na`, `{expression: "sqrt(j_Na_r**2 + j_Na_z**2)", unit: "A/m^2"}`.

`Definitions.description(name)` is `None` but for the library's entries and the two components of a current
density, which take their entry's: `F`, "The Faraday constant."; `speed`, "The size of the flow velocity.";
`space_charge`, "The ions' charge per volume."; `j_<symbol>`, with the species' stored name, "The current density
of Na+, as the solver's flux gives it. Near a wall it is only as accurate as the wall's mesh: on a coarse mesh it
shows a current into a charged wall, 42% of the fluid's largest at a wall size of 0.35 nm in the charged example,
3% at 0.1 nm and 0.5% at 0.05 nm."

**Item 3, the sampling (D9).** `core/quantities.py:UNITS` gains
`Unit("_A_m2", "A/m²", "ampere / meter ** 2", None)`. In `post/qoi.py`:

```python
def current_densities(solution: ModelSolution) -> dict[str, Expression]:
    """Return each species' current density in A/m^2, by the flux bracket the residual assembles."""
```

It returns `{}` where `solution.model.species` is empty. Else it builds one context,
`model.context(mesh, AXISYMMETRIC.at_order(model.order), trial=_functions(solution),
wall_distance_nm=solution.wall_distance_nm, solid_fraction=solution.solid_fraction,
solid_fraction_gradient=solution.solid_fraction_gradient)`, and gives each species
`-(z_i * FARADAY * model.scales.flux_mol_m2_s) * kernel.contributions(context.terms, slot, context)`, `slot`
the species' `FLUX` slot of `coupled_slots(model.species, functions, None, ())`. `_indicator_integrals` builds
its context by the same private helper, with its `tests`. `post/export.py:fields_of` samples each expression by
`sample_at(mesh, expression, sampled.omega_w.points_nm, order=<the order of the species' concentration field>,
dimension=2, materials=ELECTROLYTE_DOMAINS, carriers=sampled.carriers)`, and adds it to the fluid's values under
`current_density_name(species)`, `f"j_{species}_A_m2"`, beside `attribute_name`, with
`FieldInfo(order, False)`.

**Item 4, `RunData`.** A frozen dataclass of `directory` and `record`.

| Member | Does |
|---|---|
| `open(directory)` | `io.runs.read_record`, with its refusals |
| `held(directory)` | The same, `None` where `held_record` gives `None` |
| `fields(*, write=False)` | The fields of `directory / FIELDS_FILENAME`; `None` where the file is absent, refused by its reader, of another solve than `record.artefacts["solve"]`, or holds a `c_<species>_mol_m3` with no `j_<species>_A_m2`. With `write`, such a file is written first |
| `write_fields(*, store=None)` | `pipeline.run.write_fields`, imported in the method |
| `valences()` | Each species' `z` by name, from `directory / CASE_FILENAME` through `loads_case` |
| `variables()` | Each `name: Variable(value=float(value), unit=unit)` of `inputs.variables.definitions` in `io.manifest.read(directory / MANIFEST_FILENAME)`; `{}` where the manifest holds none |
| `definitions(entries=None)` | `for_fields` on `fields()`, the valences, the variables and the record's finite top-level numbers that are no boolean; `MissingFileError` naming `write_fields` where `fields()` is `None` |

`AnalysisModel.record` is `RunData.held(run)`'s record, and `choices` and `solve_hash` read through it;
`AnalysisModel.fields` keeps its table of four, keyed by the file's path and modification time and the record's
solve hash, each value `RunData.fields()`'s. `render_fields` calls `RunData.open(run).write_fields()`.

**The parts of VER-92.** In `tests/tier1/test_definitions.py`, with no mesh:

- (a) The fourteen expressions, over `a` nm, `b` Å, `c` mM, `d` mol/m³, `p` mV, `q` V and `n`, `t` dimensionless,
  128 points each in [0.5, 2]: `a + b`, `a*b/(a + 3*b)`, `sqrt(a*a + b*b)`, `(a/b)**2.5`, `a**3/b`, `c/d + d/c`,
  `exp(-p/q) + log(1 + c/d)`, `abs(-a) + min(a, b, 2*a) + max(a, 3*b)`, `n**t`, `exp(n)*log(1 + t)/sqrt(n)`,
  `a**-2*b**2`, `2.5e-3*a/(b + 1e-3*a)`, `(c*a**3)**(1/3)`, `p*c*a/(q*d*b)`. `evaluate` on the arrays equals,
  at each point, `constant` of the same entry checked with the point's values as `numbers`.
- (b) Over the 64 pairs `(n, t)` of {0, −0, 1, −1, 2, −8, 0.5, 10³⁰⁸}: `1/n`, `log(n)`, `n**0.5`, `n**-1`,
  `1/(1/n)`, `exp(700*t)*exp(700*t)`, `n**t`, `0*log(n)`, `min(1/n, t)`, `(1/n)**0`, `1**(1/n)`, `n/(n - t)` and
  `sqrt(n)` are NaN exactly where the check with the pair as `numbers` raises, and elsewhere as (a).
- (c) With no value given, the check refuses, naming the definition: an unknown name, a reserved one, a cycle,
  `a + p`, `exp(a)`, a declared unit of another dimension, `a**n` with `n` a field, and `1/0`.
- (d) A result declared in `degC`, in `mV` and in `percent` is the root value converted.
- (e) In `tests/tier1/test_results.py`, on the walked test pore: `fields()` is `None` before `write_fields` and
  the written fields after. At 10⁴ points of the box, `at` gives `speed` as `hypot` of the two reads,
  `space_charge` as `FARADAY` times the difference of the two concentrations, and a typed `phi*r/L`, `L` 1 nm,
  in mV, as 10³ times the potential's read times `r_nm`. Each is NaN exactly where a field it reads is, in the
  membrane among them.
- (f) In the same file, `for_fields` on the run's fields with `variables` of `L`, 2 nm, and `r`, 5 nm: `phi*r/L`
  reads the point's `r` and the variable `L`, `hidden` is `("r",)`, and a user's entry `L` hides the variable too.
- (g) In `tests/tier1/test_results.py`, on the walked test pore: for each species, a typed `j_Na_z`, in A/m²,
  read by `at` at 4,000 midpoints of the cross-section `z = 0`, `r` from 0 to 2 nm, and summed with `2πr Δr`, is
  `record.quantities["currents_A"][species]` within 10⁻³; the library's `j_Na` is `hypot` of the two components,
  and its description and each component's name the wall.

### Work items

- [x] 1. `src/nanopnp/io/expressions.py`, new, and `src/nanopnp/io/variables.py` on it: the parser, the order,
  `walk` and `ExactOps` (D1, D8); done when `tests/tier1/test_variables.py`, with its one more test,
  `tests/tier1/test_models.py` and `tests/tier1/test_error_base.py` pass. **Executor:** main
- [x] 2. `src/nanopnp/post/definitions.py`, new: `CheckOps`, `ArrayOps`, `check`, `Definitions`, `for_fields`, the
  names, the study's variables, the library and its descriptions; `Located.read`'s component in
  `src/nanopnp/post/fields.py` (D2 to D5, D7); done when `tests/tier1/test_definitions.py`, new, parts (a) to
  (d), and `tests/tier1/test_analysis.py` pass. **Executor:** main
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. The row of `src/nanopnp/core/quantities.py:UNITS`, `src/nanopnp/post/qoi.py:current_densities` and
  `src/nanopnp/post/export.py:fields_of` on it (D9); done when `tests/tier1/test_quantities.py`,
  `tests/tier1/test_field_export.py`, `tests/tier1/test_analysis.py` and `tests/tier1/test_figures.py` pass.
  **Executor:** main
- [x] 5. `src/nanopnp/api/results.py`, new; `src/nanopnp/gui/web/analysis.py` and `src/nanopnp/gui/render.py` on
  it; the `api → post` row of `docs/project/modularity-layering.yaml` (D6); done when
  `tests/tier1/test_results.py`, new, parts (e) to (g), `tests/tier1/test_analysis.py`,
  `tests/tier1/test_gui_render.py`, `tests/tier1/test_layering.py` and `tests/tier1/test_public_api.py` pass.
  **Executor:** main
- [x] 6. The records: `changelog.d/wp7.05.md`, what is added; `docs/guide/python.md`, a section on a definition
  over a solved run, with the current density's limits and their numbers (RUL-7.05-5); in
  `knowledge/06-numerics-fem/`, a concept on the array walk's traps and one on the sampled current density's
  error at a wall, each `[tested: …]` by VER-92's tests, with the note `knowledge/log.d/<date>-wp7.05.md`; the
  `open: WP7.05` dropped from `specification/history/wp7.05-the-definitions.holds.yaml`; this plan's Outcome, the
  Phase 7 plan's entry and the stream's page. Done when the code and review say so, and `uv run just docs`
  passes. **Executor:** main

> **Outcome — built as planned; the signatures differ from the sketch, not the decisions.** `io/expressions.py`:
> `parse(text, site)` returns an `Expression` (text, tree, names); `walk(expression, env, ops, site)`;
> `Site.unknown(name)` returns the sentence the walk raises through `Fault.problem`; `order(uses, site)` raises
> `site.cycle(names)`. A unit's exponent within 10⁻¹² of a fraction of denominator at most 1000 is taken as that
> fraction, for every `ops`, or `(c*a**3)**(1/3)` has no dimension `mol**(1/3)` declares; no resolved number moves.
> `Definitions` is a frozen dataclass, and a constant entry is evaluated from its exact value. `RunData` keeps the
> record's numbers private. On the walked test pore each species' sampled axial current density, summed over
> `z = 0`, is its recorded current within 1.6 × 10⁻⁴ (Na⁺) and 1.8 × 10⁻⁴ (Cl⁻), the spike's figures; a fields file
> written without the current densities reads as not written and is written again, verified at review (§8.2.13 N1). The review fixed seven findings and left REV-7.05-2, which the ship then fixed: the array walk takes each constant subexpression's exact value from the check. Measured cost: 1 session, 15 sub-agents, 4.9 agent hours, against the estimate of about two agent hours; claude-fable-5-2 0.30 M out, claude-opus-5-5 0.30 M out, claude-sonnet-5-5 0.02 M out.

### Verification

| Test file | Tier | Identifiers | Oracle, and how the test gets it | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_definitions.py`, new | 1 | VER-92 | Parts (a) to (d): arrays drawn by a seeded generator and handed to `evaluate` through `read`; the exact walk through `check` and `constant` | (a) 10⁻¹² relative (D7); (b), (c) exact; (d) 10⁻¹² relative |
| `tests/tier1/test_results.py`, new | 1 | VER-92 | Parts (e) and (f): `cylindrical_pore_case` walked by `Session(Store(tmp_path / "store")).run(Case.load(case))`, opened by `RunData.open(result.directory)`, its fields written by `write_fields()`; each definition against the same arithmetic on `Located.read` | 10⁻¹² relative; the NaN pattern and `hidden` exact |
| The same file | 1 | VER-92 | Part (g): each species' recorded current, the indicator route's, which reads no sampled flux | 10⁻³ relative: six times the 1.6 × 10⁻⁴ and 1.8 × 10⁻⁴ measured on this mesh (Grounding, D9); a wrong sign, charge number, scale or 2π, a species swapped and a dropped diffusion or migration part are each of order one |
| `tests/tier1/test_variables.py` | 1 | FR-39 | Unchanged tests pass; one more: `0.1*a + 0.2*a` at `a` 1 nm resolves to 0.3, which float arithmetic gives as 0.30000000000000004 | exact |

Each item runs its own files, `uv run pytest <files>`; the land runs the rest. The Analysis model's and the
worker's move, the descriptions and the records: the code and review (§8.2.13 N1).

### Out of scope

- The results file, the tree's Definitions node and any screen of a definition: Phase 8 (RUL-P7.1-1).
- A field's name set in the physics model: WP7.18, next (RUL-7.05-4; RUL-P7.2-1).
- A definition on a map's grid, along a cut, in a difference of two runs or over a sweep: Phase 8's tree, on
  `Definitions.at`.
- Each ion's current density in the XDMF export, its entry in a view's list of fields, and its error at a wall
  estimated for a run: WP7.11 (REV-7.05-1).
- A total current density and a current through a cut: a user's expression, and Phase 8's tree.
- The six other modules of `gui/` that read a record, and the caches of a run's fields: Phase 8's rebuild
  (REV-270's placement).
- A gradient, an integral or a comparison in an expression: AG2's whitelist is unchanged.
- The shell's numbers: WP7.06.

### Open questions

None. The author ruled D2's names and D9's delivery (RUL-7.05-4, RUL-7.05-5).
