Messages, help and the workbench say no specification identifier, and say values in plain words.

- **Changed**: a refusal, a warning, a help text, an exit code's meaning and every text the workbench shows name no
  requirement, ruling or finding identifier and no section number. The clause is on the error's new `rule` field,
  which `Refusal` carries and `--traceback` prints; an error class with its own constructor takes `rule=`
  (RUL-p801-1).
- **Changed**: a refused case value is said as what the schema asks, as `charge.ph: Value ≤ 14.`, with no
  `Value error,` prefix; no message prints a Python list, tuple or mapping (RUL-p801-2).
- **Added**: `nanopnp.core.errors.listed` and `worded`, `nanopnp.io.case.asked` and `said`, and
  `nanopnp.charge.edits.check_edits`, which moved from the pipeline's checks.
- **Changed**: in the rebuilt workbench a row's reset, drop, stop and close are icon buttons with a tooltip; each
  level of the tree is set in with a guide line; a long name in a table stays on one line, whole in its tooltip, with
  a copy button; a plot of two series or more has a key; a section's title stands at its content's edge (WB-82 to
  WB-86).
