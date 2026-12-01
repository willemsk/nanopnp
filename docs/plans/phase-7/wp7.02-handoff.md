# WP7.02 hand-off

**Step.** Implement, item 2: the `io` group is committed and checked; the second group's worker (`pipeline` and
`api`) is handed back.

**Done.**

- `17202f6` feat: the error base and each class's exit code (WP7.02 item 1).
- `cee03eb` feat: the io group's refusals classified (WP7.02 item 2).
- This note's commit.

**Measured** (on `cee03eb`, by `nanopnp.validation.errors`).

- `raise_findings().violations` 447 (459 before the `io` group), `stale` none; under `io/` none.
- `raise_findings()` under `pipeline/` and `api/`: 26.
- `case_path_findings([f.path for f in case_fields()])` 81; under `pipeline/` and `api/` 53.
- `tests/tier1/test_errors.py` and `tests/tier1/test_nan_gates.py`: 29 passed, 5.4 s.

**Decided.**

- `validation/errors.py` holds `error_classes`, `gate_classes`, `class_findings`, `raise_findings(listed=)`,
  `case_path_findings(paths)` (paths as strings: `[f.path for f in case_fields()]`) and `BUILTIN_RAISES`. Item 3
  adds its test and reviews the rows.
- **Each item-2 worker writes its own `BUILTIN_RAISES` rows** (`path:function: Class` or `*: Class`, each with its
  reason) into `validation/errors.py`, and **puts its change table in its commit body**: so the next helper needs
  no worker reply. Exit-4 conversions (`ComputedValueError`) are marked `exit 4` in that table.
- A `ComputedValueError` raise under an ordering comparison becomes a VER-70 gate: the worker makes a float
  comparison refuse a NaN (`not (x <= limit)`, or `not math.isfinite(x) or`), or, for integers by meaning, adds a
  `NAN_EXEMPT` row in `validation/modularity.py` and in `tests/tier1/test_nan_gates.py` `EXEMPT`; each is listed
  in the commit body for main to read.
- The general classes keep a built-in parent until item 6 (`InvalidValueError`, `ComputedValueError`:
  `ValueError`; `UnknownNameError`: `KeyError`; `MissingFileError`: `FileNotFoundError`). A worker that converts a
  `RuntimeError`, `TypeError` or another class checks the `except` of that class that reaches it and widens it to
  the new class, so its commit stays green.
- `_rebuilt` makes the instance with the built-in class of its layout (`MissingFileError` needs `OSError`'s
  `__new__`). `MissingExtraError` keeps its `name` keyword.
- `cee03eb`'s body names `io/store.py:_read_entry` for the `meta_path` raises; the function is `Store.get`. The
  body is not amended; item 3's review reads this line.
- The `io` group added `io/case.py` `case_refusal(source, error)`, a `CaseValidationError` with `case_paths` from
  Pydantic's locations and `file=source`; a later group that builds one from a Pydantic error calls it.

**Open.** None.

**Next.** Serve the `pipeline`/`api` worker's reply: run `uv run pytest tests/tier1/test_errors.py
tests/tier1/test_nan_gates.py -q -p no:randomly` and `uv run python -c "from nanopnp.validation.errors import
raise_findings; print([str(v) for v in raise_findings().violations if v.path.startswith(('pipeline/', 'api/'))])"`
(expect `[]`); read the commit body's exit-4 rows and `NAN_EXEMPT` rows; then hand back the next group's `WORKER`
(plan, item 2's *Implementation details*: `structure`, `density`, `symmetry`, `geometry`; then `mesh`, `numerics`,
`physics`, `solve`; `charge`, `materials`, `post`; `validation`, `sweep`, `core`; `gui`, `cli`). Its prompt: the
plan's item 2, its *Implementation details* and D4, D6 whole (the *Decisions* rows and the *Grounding*
paragraphs), the *Decided* bullets above, the check commands above for its group with `case_path_findings`, and
*How the work lands* of `.claude/skills/np-implement/wp.md`; it asks the worker to commit, not push, and to
reply with its commit's sha and the checks it ran. After the last group, tick item 2 and go to item 3.
