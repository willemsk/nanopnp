# WP7.02 hand-off

**Step.** Implement, item 2: the groups `io`; `pipeline`/`api`; `structure` to `plot`; `mesh`/`numerics`/`physics`/`solve`;
`charge`/`materials`/`post` are committed and checked. The sixth group's worker (`validation`, `sweep`, `core`) is
handed back.

**Done.**

- `17202f6` feat: the error base and each class's exit code (WP7.02 item 1).
- `cee03eb`, `f8211b5`, `4791ea4`, `bcdecc9`, `0ff0bc9` feat: the io; pipeline and api; structure to plot; mesh,
  numerics, physics and solve; charge, materials and post groups' refusals classified (WP7.02 item 2).

**Measured** (on `0ff0bc9`, by `nanopnp.validation.errors`).

- `raise_findings().violations` 190 (gui 112, validation 48, core 18, cli 9, sweep 3), `stale` none.
- `case_path_findings([f.path for f in case_fields()])` 1: `sweep/plan.py:674` `build_plan`, `boundary_conditions.bias_V`.
  `case_fields` is `nanopnp.io.case_paths.case_fields`; the checker takes the paths as strings.
- `tests/tier1/test_errors.py` and `tests/tier1/test_nan_gates.py`: 29 passed, 6.0 s.

**Decided.**

- `validation/errors.py` holds `error_classes`, `gate_classes`, `class_findings`, `raise_findings(listed=)`,
  `case_path_findings(paths)` and `BUILTIN_RAISES`. Item 3 adds its test and reviews the rows.
- Each item-2 worker writes its own `BUILTIN_RAISES` rows with reasons and puts its change table in its commit body,
  exit-4 conversions marked `exit 4`.
- A `ComputedValueError` raise under an ordering comparison becomes a VER-70 gate: the comparison refuses a NaN
  (`not x >= tol`), or for integers a `NAN_EXEMPT` row goes in `validation/modularity.py` and
  `tests/tier1/test_nan_gates.py` `EXEMPT`; each listed in the commit body.
- The general classes keep a built-in parent until item 6. A worker that converts another built-in class widens
  the `except` and `pytest.raises` that reach it. Item 6 narrows the four widened (`test_extensions.py`,
  `test_stages.py`, `test_case.py` in `f8211b5`; `test_forces.py` in `0ff0bc9`) to `InvalidValueError`.
- `_rebuilt` makes the instance with the built-in class of its layout. `MissingExtraError` keeps its `name`.
- `cee03eb`'s body names `io/store.py:_read_entry`; the function is `Store.get`. Item 3's review reads this.
- `f8211b5` moved `check_referenced_files` to `pipeline/case.py` (MOD-13's bound); accepted.
- Accepted in `4791ea4`: a radius set's zero radius is `UnknownNameError`; a public function's argument check is
  `InvalidValueError` though only internal calls reach it; the contour gate's case paths. A raise that leads with a
  repr-quoted name keeps its words and passes no `file`; WP7.14 rewords `gui/web/tools.py` `_plain`'s prefix.
- Accepted in `bcdecc9`: a local `_refusal(error, message)` annotated to return the class (`numerics/measures.py`,
  `solve/state.py`), which item 3 may replace by a `type[<error class>]` parameter; the converted `TypeError`s;
  `InvalidValueError` for an extension's defect or an input clash; `UnsupportedCaseSection` for physics' two
  `NotImplementedError`s; case paths passed where the value is the field's though the words do not name it.
- Accepted in `0ff0bc9`, its five points: `charge/dielectric.py` `chi` and `chi_gradient` stay `BUILTIN_RAISES`
  rows (an abstract stub, a programmer's contract); `_angstrom`, `stored_lattice` and `export_charge`'s "no data
  file" exit 4 (the table and artefact are the program's own, and no handler catches their dropped `KeyError`);
  `_missing_derived` and `_missing_stage` `UnknownNameError`; post's borderline pairs as classified; the added
  case paths kept.

**Open.** None.

**Next.** Serve the sixth group's worker reply: run `uv run pytest tests/tier1/test_errors.py
tests/tier1/test_nan_gates.py tests/tier1/test_layering.py -q -p no:randomly` and the raise and case-path checks for
`src/nanopnp/{validation,sweep,core}/` (expect none); read its commit body's exit-4, `NAN_EXEMPT`, `BUILTIN_RAISES`
and widening rows; then hand back the last group's `WORKER` (`gui`, `cli`), its prompt built as the sixth's: the
plan's item 2, its *Implementation details*, D4 and D6 whole with their *Grounding*, the *Decided* bullets that bind
a worker, the checks for its prefixes, and *How the work lands* of `.claude/skills/np-implement/wp.md`; commit, not
push; reply with the sha and the checks. Item 4 rewrites `gui/`'s readers: the worker leaves them. After the last
group, tick item 2 and go to item 3.
