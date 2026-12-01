# WP7.02 hand-off

**Step.** Implement, item 2: the groups `io`; `pipeline`/`api`; `structure` to `plot`; `mesh`/`numerics`/`physics`/`solve`
are committed and checked. The fifth group's worker (`charge`, `materials`, `post`) is handed back.

**Done.**

- `17202f6` feat: the error base and each class's exit code (WP7.02 item 1).
- `cee03eb`, `f8211b5`, `4791ea4`, `bcdecc9` feat: the io; pipeline and api; structure to plot; mesh, numerics,
  physics and solve groups' refusals classified (WP7.02 item 2).

**Measured** (on `bcdecc9`, by `nanopnp.validation.errors`).

- `raise_findings().violations` 260 (gui 112, validation 48, post 35, charge 18, core 18, materials 17, cli 9,
  sweep 3), `stale` none.
- `case_path_findings([f.path for f in case_fields()])` 4: charge 3, sweep 1. It takes the paths as strings.
- `tests/tier1/test_errors.py` and `tests/tier1/test_nan_gates.py`: 29 passed, 5.3 s.

**Decided.**

- `validation/errors.py` holds `error_classes`, `gate_classes`, `class_findings`, `raise_findings(listed=)`,
  `case_path_findings(paths)` and `BUILTIN_RAISES`. Item 3 adds its test and reviews the rows.
- Each item-2 worker writes its own `BUILTIN_RAISES` rows with reasons and puts its change table in its commit body,
  exit-4 conversions marked `exit 4`.
- A `ComputedValueError` raise under an ordering comparison becomes a VER-70 gate: the comparison refuses a NaN
  (`not x >= tol`), or for integers a `NAN_EXEMPT` row goes in `validation/modularity.py` and
  `tests/tier1/test_nan_gates.py` `EXEMPT`; each listed in the commit body.
- The general classes keep a built-in parent until item 6. A worker that converts another built-in class widens
  the `except` and `pytest.raises` that reach it. Item 6 narrows the three widened in `f8211b5`
  (`test_extensions.py`, `test_stages.py`, `test_case.py`) to `InvalidValueError`.
- `_rebuilt` makes the instance with the built-in class of its layout. `MissingExtraError` keeps its `name`.
- `cee03eb`'s body names `io/store.py:_read_entry`; the function is `Store.get`. Item 3's review reads this.
- `f8211b5` moved `check_referenced_files` to `pipeline/case.py` (MOD-13's bound); accepted.
- Accepted in `4791ea4`: a radius set's zero radius is `UnknownNameError`; a public function's argument check is
  `InvalidValueError` though only internal calls reach it; the contour gate passes `geometry.contour.isolevel`,
  then `simplify_tol_nm`. A raise that leads with a repr-quoted name keeps its words and passes no `file`; item 4's
  `gui/web/tools.py` `_plain` meets such a prefix, and WP7.14 rewords it.
- Accepted in `bcdecc9`: a parameter named `error` raises through a local `_refusal(error, message)` annotated to
  return the class (`numerics/measures.py`, `solve/state.py`), which item 3 may replace by reading a
  `type[<error class>]` parameter; the converted `TypeError`s of `transport_model` and `Solution.concentration`
  (each caller's catch still holds them through `ValueError`); `InvalidValueError` for an extension's defect or an
  input clash (`sizing_parameters`, `registry.create`, `_read_stabilisation_entry`, `_in_force`,
  `wall_distance`); `UnsupportedCaseSection` for physics' two `NotImplementedError`s; case paths passed where
  the value is the field's though the words do not name it.

**Open.** None.

**Next.** Serve the fifth group's worker reply: run `uv run pytest tests/tier1/test_errors.py
tests/tier1/test_nan_gates.py -q -p no:randomly` and the raise and case-path checks for
`src/nanopnp/{charge,materials,post}/` (expect none); read its commit body's exit-4, `NAN_EXEMPT`, `BUILTIN_RAISES`
and widening rows; then hand back the next group's `WORKER` (`validation`, `sweep`, `core`; then `gui`, `cli`), its
prompt built as the fifth's: the plan's item 2, its *Implementation details*, D4 and D6 whole with their
*Grounding*, the *Decided* bullets that bind a worker, the checks for its prefixes, and *How the work lands* of
`.claude/skills/np-implement/wp.md`; commit, not push; reply with the sha and the checks. After the last group,
tick item 2 and go to item 3.
