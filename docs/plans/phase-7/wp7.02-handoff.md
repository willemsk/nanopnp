# WP7.02 hand-off

**Step.** Implement, item 2: six groups committed and checked (`io`; `pipeline`/`api`; `structure` to `plot`;
`mesh`/`numerics`/`physics`/`solve`; `charge`/`materials`/`post`; `validation`/`sweep`/`core`). The last group's
worker (`gui`, `cli`) is handed back.

**Done.**

- `17202f6` feat: the error base and each class's exit code (WP7.02 item 1).
- `cee03eb`, `f8211b5`, `4791ea4`, `bcdecc9`, `0ff0bc9`, `12c14d9` feat: the io; pipeline and api; structure to plot;
  mesh, numerics, physics and solve; charge, materials and post; validation, sweep and core groups' refusals
  classified (WP7.02 item 2).

**Measured** (on `12c14d9`, by `nanopnp.validation.errors`).

- `raise_findings().violations` 121 (gui 112, cli 9: `ValueError` 52, `HTTPException` 36, `FileNotFoundError` 10,
  `KeyError` 7, `ArgumentTypeError` 6, `RuntimeError` 4, `AssertionError` 3, `IndexError` 2, `TypeError` 1), `stale`
  none.
- `case_path_findings([f.path for f in case_fields()])` none. `case_fields` is `nanopnp.io.case_paths.case_fields`.
- `tests/tier1/test_errors.py`, `test_nan_gates.py` and `test_layering.py` with `-p no:randomly`: 58 passed, 32.9 s.

**Decided.**

- `validation/errors.py` holds `error_classes`, `gate_classes`, `class_findings`, `raise_findings(listed=)`,
  `case_path_findings(paths)` and `BUILTIN_RAISES`. Item 3 adds its test and reviews the rows.
- Each item-2 worker writes its own `BUILTIN_RAISES` rows with reasons and puts its change table in its commit body,
  exit-4 conversions marked `exit 4`.
- A `ComputedValueError` raise under an ordering comparison becomes a VER-70 gate: the comparison refuses a NaN
  (`not x >= tol`), or for integers a `NAN_EXEMPT` row goes in `validation/modularity.py` and
  `tests/tier1/test_nan_gates.py` `EXEMPT`.
- The general classes keep a built-in parent until item 6. A worker that converts another built-in class widens
  the `except` and `pytest.raises` that reach it. Item 6 narrows the four widened (`test_extensions.py`,
  `test_stages.py`, `test_case.py` in `f8211b5`; `test_forces.py` in `0ff0bc9`) to `InvalidValueError`.
- `_rebuilt` makes the instance with the built-in class of its layout. `MissingExtraError` keeps its `name`.
- `cee03eb`'s body names `io/store.py:_read_entry`; the function is `Store.get`. Item 3's review reads this.
- Accepted earlier: `check_referenced_files` in `pipeline/case.py` (`f8211b5`); `4791ea4`'s, `bcdecc9`'s and
  `0ff0bc9`'s points as their commit bodies give them; a raise leading with a repr-quoted name keeps its words and
  passes no `file`; local `_refusal` helpers annotated to return the class, which item 3 may replace.
- Accepted in `12c14d9`: `validation/modularity.py`'s 8 `BUILTIN_RAISES` rows and its `{path}: ` words with no
  `file=` (VER-61 allows it no import edge); item 3's review and VER-88's text name it as an accepted built-in site.
  `core/hashing.py` and `validation/stability.py` leads are no file and stay. `case_paths=(path,)` at
  `sweep/document.py` `merged` and the three `sweep/plan.py` axis checks. An extension's refusal now reads
  `InvalidValueError: ...` (`core/extensions.py` `_call`); item 7's `docs/guide/extensions.md` shows the new name.
- The `gui`/`cli` worker leaves item 4's readers' logic (D7's list) and `cli/__init__.py` `main` (item 6); it
  converts the raises in those files.

**Open.** None.

**Next.** Serve the `gui`/`cli` worker's reply: run `uv run pytest tests/tier1/test_errors.py
tests/tier1/test_nan_gates.py tests/tier1/test_layering.py tests/tier1/test_gui_screens.py tests/tier1/test_cli.py -q
-p no:randomly` and `raise_findings()` and `case_path_findings(...)` over the whole package (expect no violation, no
stale row, no case-path finding); read its commit body's exit-4, `NAN_EXEMPT`, `BUILTIN_RAISES` (the `*: HTTPException`
and `*: ArgumentTypeError` rows) and widening rows. Then tick item 2 in the plan,
`docs/plans/phase-7/wp7.02-the-error-base.md`, in its own commit, and start item 3 (main): `BUILTIN_RAISES` reviewed
and `tests/tier1/test_error_base.py` from the plan's *Verification* row for VER-88.
