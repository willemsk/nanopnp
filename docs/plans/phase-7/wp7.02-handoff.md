# WP7.02 hand-off

**Step.** Implement, item 2: the `io` and the `pipeline`/`api` groups are committed and checked; the third
group's worker (`structure`, `density`, `symmetry`, `geometry`, `plot`, the package's `__init__.py`) is handed back.

**Done.**

- `17202f6` feat: the error base and each class's exit code (WP7.02 item 1).
- `cee03eb` feat: the io group's refusals classified (WP7.02 item 2).
- `f8211b5` feat: the pipeline and api groups' refusals classified (WP7.02 item 2).
- This note's commit, which also adds `plot/` and `nanopnp/__init__.py` to item 2's third group in the plan: no
  group held them.

**Measured** (on `f8211b5`, by `nanopnp.validation.errors`).

- `raise_findings().violations` 421, `stale` none; under `io/`, `pipeline/`, `api/` none.
- `case_path_findings([f.path for f in case_fields()])` (`case_fields` from `nanopnp.io.case_paths`) 28; under
  `pipeline/` and `api/` none.
- Third group: 43 raise findings, 16 case-path findings.
- `tests/tier1/test_errors.py` and `tests/tier1/test_nan_gates.py`: 29 passed, 6.7 s.

**Decided.**

- `validation/errors.py` holds `error_classes`, `gate_classes`, `class_findings`, `raise_findings(listed=)`,
  `case_path_findings(paths)` and `BUILTIN_RAISES`. Item 3 adds its test and reviews the rows.
- Each item-2 worker writes its own `BUILTIN_RAISES` rows, each with its reason, and puts its change table in its
  commit body; exit-4 conversions (`ComputedValueError`) are marked `exit 4` there.
- A `ComputedValueError` raise under an ordering comparison becomes a VER-70 gate: the comparison refuses a NaN, or
  for integers by meaning a `NAN_EXEMPT` row goes in `validation/modularity.py` and `tests/tier1/test_nan_gates.py`
  `EXEMPT`; each listed in the commit body.
- The general classes keep a built-in parent until item 6. A worker that converts another built-in class widens
  the `except` and `pytest.raises` that reach it. Item 6 narrows the three widened in `f8211b5`
  (`test_extensions.py`, `test_stages.py`, `test_case.py`) to `InvalidValueError`.
- `_rebuilt` makes the instance with the built-in class of its layout. `MissingExtraError` keeps its `name`.
- `cee03eb`'s body names `io/store.py:_read_entry`; the function is `Store.get`. Item 3's review reads this.
- `io/case.py` `case_refusal(source, error)` builds a `CaseValidationError` from a Pydantic error.
- `f8211b5` moved `check_referenced_files` from `pipeline/checks.py` to `pipeline/case.py` (MOD-13's bound);
  accepted.
- `f8211b5`'s body says `Project.choose_physics` names `KeyError`; its `Raises` says `UnknownNameError`, on the
  assumption that the physics group converts `declaration()`'s `KeyError` to it. The physics group's prompt says so.
- `api/sweep.py` `SweepResult.plot_iv`'s `Raises` names `plot/panels.py` `plot_iv`'s class; the third group
  updates it.

**Open.** None.

**Next.** Serve the third group's worker reply: run `uv run pytest tests/tier1/test_errors.py
tests/tier1/test_nan_gates.py -q -p no:randomly` and the raise and case-path checks of the worker's prompt for its
prefixes (expect `[]`); read its commit body's exit-4, `NAN_EXEMPT` and `BUILTIN_RAISES` rows; then hand back the
next group's `WORKER` (`mesh`, `numerics`, `physics`, `solve`; then `charge`, `materials`, `post`; `validation`,
`sweep`, `core`; `gui`, `cli`), its prompt built as the last one was: the plan's item 2, its *Implementation
details*, D4 and D6 whole with their *Grounding*, the *Decided* bullets that bind a worker, the checks for its
prefixes, and *How the work lands* of `.claude/skills/np-implement/wp.md`; commit, not push; reply with the sha
and the checks. The physics group converts `declaration()`'s `KeyError` to `UnknownNameError`. After the last
group, tick item 2 and go to item 3.
