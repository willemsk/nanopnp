# WP7.02 hand-off

**Step.** Implement, item 1 done and ticked; item 2 started: its first group's worker (`io`) is handed back.

**Done.**

- `17202f6` feat: the error base and each class's exit code (WP7.02 item 1).
- This note's commit, with item 1's tick.

**Measured** (on `17202f6`, by `nanopnp.validation.errors`).

- Error classes 76: the 71, the base and the four general ones; `gate_classes` 43 (41, `ComputedValueError`,
  `StoreBusy`).
- `raise_findings().violations` 459: `ValueError` 288 (validators excluded), `KeyError` 51, `HTTPException` 36,
  `FileNotFoundError` 29, `TypeError` 16, `RuntimeError` 11, `NotImplementedError` 6, `ArgumentTypeError` 6,
  `AttributeError` 4, `AssertionError` 3, `IndexError` 2, `SystemExit` 1, helpers' returns 6.
- `case_path_findings` 83 raises of an own class.
- The commit hook's Tier 1: 168 s.

**Decided.**

- `validation/errors.py` holds `error_classes`, `gate_classes`, `class_findings`, `raise_findings(listed=)`,
  `case_path_findings(paths)` and an empty `BUILTIN_RAISES`. Item 3 adds its test and reviews the rows.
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

**Open.** None.

**Next.** Serve the `io` worker's reply: run `uv run pytest tests/tier1/test_errors.py tests/tier1/test_nan_gates.py
-q -p no:randomly` and `uv run python -c "from nanopnp.validation.errors import raise_findings; print([str(v) for v
in raise_findings().violations if v.path.startswith('io/')])"` (expect `[]`); then hand back the next group's
`WORKER` (plan, item 2's *Implementation details*: `pipeline` and `api`; then `structure`, `density`, `symmetry`,
`geometry`; `mesh`, `numerics`, `physics`, `solve`; `charge`, `materials`, `post`; `validation`, `sweep`, `core`;
`gui`, `cli`). Its prompt: the plan's item 2, its *Implementation details* and D4, D6 whole, the *Decided* bullets
above, the check commands above for its group, and *How the work lands* of `.claude/skills/np-implement/wp.md`.
After the last group, tick item 2 and go to item 3.
