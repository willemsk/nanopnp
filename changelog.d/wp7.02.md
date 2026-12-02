WP7.02: the error base; tag `v0.8.0-alpha.2` once merged (IF-02; VER-32; VER-70; VER-88; §8.2.50 AZ3;
RUL-7.02-1, RUL-7.02-2). The [plan](../docs/plans/phase-7/wp7.02-the-error-base.md) records the work.

- **Added** (§8.2.50 AZ3): `nanopnp.NanopnpError`, the base of every refusal. It carries, beside its message, the
  case fields the refusal is about (`case_paths`, the one to correct first) and the file it read (`file`), and
  keeps them through pickling. `nanopnp.core.errors` holds the general classes `InvalidValueError`,
  `UnknownNameError`, `MissingFileError` and `ComputedValueError`, and `Refusal` and `refusal_of`, the fields where
  no exception goes.
- **Changed** (breaking; RUL-7.02-2): no class of nanopnp descends from a built-in class. The 71 classes leave their
  second parent: 40 `ValueError`, 24 `RuntimeError` (`Cancelled` among them), 3 `KeyError` (`UnknownCasePathError`,
  `UnknownStageError`, `UnknownSwitchPathError`), and `MissingExtraError` its `ImportError`, `NotBuilt` its
  `LookupError`, `UnsupportedCaseSection` its `NotImplementedError` and `Val06Error` its `AssertionError`. A script
  written for `v0.7` that catches a refusal by Python's class catches `NanopnpError` or the named class instead.
- **Changed** (exit status, IF-02; RUL-7.02-1): a refusal raised as a built-in class is raised as an own one, by one
  rule: a value the case, a file, a command or a caller gave is an `InvalidValueError` (241 raises), a name that
  names nothing an `UnknownNameError` (50), both exiting `3`; a value the program computed is a
  `ComputedValueError` (39), exiting `4`, which VER-70's NaN check now reads. Each exited `1`, as unexpected. A
  missing file is a `MissingFileError` (29), exiting `3` as before. `SelectionError` exits `3` again and
  `EditError` `3`, both `1` before; a missing Matplotlib in the workbench is a `MissingExtraError`, `3`. The
  converted `KeyError`'s message loses its quotes, and a message that names the error's class names the new one
  (`InvalidValueError: written for extension interface 2`); no other words change.
- **Changed** (the workbench, §8.2.50 AZ3): a refusal's card finds the field to correct from the error's
  `case_paths`, never from its sentence, and a build's refusal crosses to the workbench as a `Refusal`.
- **Removed** (VER-32): `nanopnp.core.errors.EXIT_CODES` and `EXCLUDED`. Each class declares its `exit_code`, and
  one that exits `1` states why; `classify` reads the class, then `FOREIGN_EXIT_CODES` for Pydantic's
  `ValidationError`, `FileNotFoundError` and `KeyboardInterrupt`. The generated exit-code reference lists the
  classes by code.
- **Changed** (code): `LogFormatError`, `read_item`, `read_items` and `parse_log` move from
  `nanopnp.validation.findings` to `nanopnp.validation.logs`, and `gate_classes` from `nanopnp.validation.modularity`
  to `nanopnp.validation.errors`. VER-88, a Tier 1 guard, holds every class on the base with an exit code and every
  `raise` on such a class, a listed reason, or a validator's `ValueError`. `Registrar.API_VERSION` stays `1`: no
  door, record or argument of the extension interface changes.
