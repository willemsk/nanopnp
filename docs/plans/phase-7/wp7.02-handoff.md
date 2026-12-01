# WP7.02 hand-off

**Step.** Implement, item 2: the `io`, `pipeline`/`api` and `structure`/`density`/`symmetry`/`geometry`/`plot`
groups are committed and checked; the fourth group's worker (`mesh`, `numerics`, `physics`, `solve`) is handed back.

**Done.**

- `17202f6` feat: the error base and each class's exit code (WP7.02 item 1).
- `cee03eb` feat: the io group's refusals classified (WP7.02 item 2).
- `f8211b5` feat: the pipeline and api groups' refusals classified (WP7.02 item 2).
- `4791ea4` feat: the structure, density, symmetry, geometry and plot groups' refusals classified (WP7.02 item 2).

**Measured** (on `4791ea4`, by `nanopnp.validation.errors`).

- `raise_findings().violations` 378, `stale` none; none under `io/`, `pipeline/`, `api/`, `structure/`,
  `density/`, `symmetry/`, `geometry/`, `plot/`, `__init__.py`. Fourth group: 118 (physics 61, numerics 32,
  solve 13, mesh 12).
- `case_path_findings` 12: mesh 8, charge 3, sweep 1.
- `tests/tier1/test_errors.py` and `tests/tier1/test_nan_gates.py`: 29 passed, 5.1 s.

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
- `io/case.py` `case_refusal(source, error)` builds a `CaseValidationError` from a Pydantic error.
- `f8211b5` moved `check_referenced_files` to `pipeline/case.py` (MOD-13's bound); accepted.
- `Project.choose_physics`'s `Raises` names `UnknownNameError`: the fourth group converts `physics/registry.py`
  `declaration()`'s `KeyError` to it.
- `4791ea4`, accepted: a radius set's zero radius is `UnknownNameError` (the name resolves no usable radius; its
  callers catch `KeyError`); a public function's argument check is `InvalidValueError` though only internal calls
  reach it; the contour simplification gate passes `geometry.contour.isolevel`, then `simplify_tol_nm`.
- A raise that leads with a repr-quoted name (`'<name>': `, the mmCIF and ensemble readers) keeps its words and
  passes no `file`, as `file` would change `str()`. Item 4's `gui/web/tools.py` `_plain` meets such a prefix;
  WP7.14 rewords it.

**Open.** None.

**Next.** Serve the fourth group's worker reply: run `uv run pytest tests/tier1/test_errors.py
tests/tier1/test_nan_gates.py -q -p no:randomly` and the worker prompt's raise and case-path checks for
`src/nanopnp/{mesh,numerics,physics,solve}/` (expect none); read its commit body's exit-4, `NAN_EXEMPT` and
`BUILTIN_RAISES` rows; then hand back the next group's `WORKER` (`charge`, `materials`, `post`; then `validation`,
`sweep`, `core`; `gui`, `cli`), its prompt built as the fourth's: the plan's item 2, its *Implementation details*,
D4 and D6 whole with their *Grounding*, the *Decided* bullets that bind a worker, the checks for its prefixes, and
*How the work lands* of `.claude/skills/np-implement/wp.md`; commit, not push; reply with the sha and the checks.
After the last group, tick item 2 and go to item 3.
