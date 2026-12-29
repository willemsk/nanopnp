# Code review wp7.02: the error base

2026-12-02 · PR #687, head `9f48d80` on base `2a478a0` · scope: the package's diff, `git diff 2a478a0...9f48d80`
(212 files), against the plan [`docs/plans/phase-7/wp7.02-the-error-base.md`](../plans/phase-7/wp7.02-the-error-base.md),
VER-88, VER-32, VER-70, VER-61, IF-02's exit-code NOTE, §8.2.50 AZ3, RUL-7.02-1, RUL-7.02-2, QR-13, CON-10 and
§8.2.13 N1 · reviewer: `np-reviewer`, Opus 5.5 at high effort, with the session's `/code-review` hunt (7 findings) as
input · status: completed.

Tests run: `test_charge_fields`, `test_contour`, `test_derived_dielectric`, `test_dielectric_field`, `test_error_base`,
`test_errors`, `test_gui_assess`, `test_gui_charge_protonation`, `test_gui_render`, `test_nan_gates`, `test_project`,
`test_protonation`, `test_qoi_stage`, `test_sweep_cli` and `test_sweep_plan` (227 passed), and `test_structure_axis`,
`test_structure_stage`, `test_meso_charge` and `test_gui_screens` (221 passed), all in `tests/tier1`, after the fixes.
No `gate.sh run`, `--nightly`, walk, benchmark or sweep. Line numbers are the reviewed head's.

## Findings

1 to 7 are the hunt's, in its order; 8 is this review's own.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | `src/nanopnp/geometry/contour.py:514`; `src/nanopnp/structure/cavity.py:146`, `:409`, `:447`, `:454`, `:461`, `:563` | Axis 2 (AZ3; the plan's D6: "a gate the shell maps by its words passes its path"). The seven failures `measure()` collects, which `gate()` raises as `failures[0]`, and the six channel gates passed no `case_paths`, so the card of a build refused at stage 4's spacing, topology, validity, feature-size or radius-profile criterion, or at stage 1's channel gates, named no field where `gate_paths` had marked `geometry.contour.isolevel` and `structure.symmetry.axis`. Confirmed. The hunt's `orient.py:138` is refuted: it is `nanopnp prepare`'s `orient_pore`, which has no case and was never mapped by a model's build | Fixed (`50c0322`): each failure of `measure()` passes `geometry.contour.isolevel`, and each channel gate `structure.symmetry.axis` |
| 2 | Important | `src/nanopnp/validation/errors.py:552` | Axis 2 (AZ3; D6, D7). VER-88 (d) built its pattern from the schema's leaves, so a raise naming a block (`inputs.profile`, `inputs.charge`, `inputs.eps_r`, `inputs.pqr`, `geometry.density`) went unflagged and carried no path, where `_error_path` (any dotted name `field_at` accepts, blocks included) and the models' `paths` patterns had recovered one. Measured with the blocks added: nine raises (`charge/dielectric.py:177`, `charge/fields.py:575`, `charge/protonation.py:371` and `:1037`, `charge/stage.py:294`, `density/radii.py:242`, `gui/assess.py:160`, `gui/render.py:690`, `gui/web/continuum.py:90`). Confirmed | Fixed (`50c0322`): the pattern adds every block below the top level that holds a leaf (a list index excluded); the nine raises pass their block; VER-88 (d) says so in `specification/07-verification/02-tier-1.md`; the synthetic test adds a raise naming `inputs.profile` |
| 3 | Nit | `src/nanopnp/sweep/plan.py:629`, `:709` | Axis 2 (AZ3). `SweepPlanError` re-raised `merged()`'s and `resolve()`'s refusals without the case paths they carried. Confirmed | Fixed (`50c0322`): both pass `case_paths=error.case_paths` |
| 4 | Nit | `src/nanopnp/gui/web/states.py:177` | Axis 1 (RUL-7.02-2: a catch names the classes its body reaches). `except NanopnpError` around `project.charge_case` swallowed `MissingExtraError`, `ExtensionLoadError`, `StoreError` and `Cancelled`, which `except ValueError` let through. Confirmed. The hunt's second half, the widened `REFUSED` and `_REFUSED` tuples, is refuted: D2 rules them `(NanopnpError, ValueError, KeyError, OSError)` so that any refusal of a model's file keeps its card | Fixed (`50c0322`): the catch re-raises an error whose class does not exit 3, as the run's catch below it does for 3 and 4 |
| 5 | Nit | `src/nanopnp/post/stage.py:245` | Axis 2 (RUL-7.02-1). A solve artefact without its `state` payload was an `UnknownNameError`, exit 3, "edit the case"; the artefact is stage 10's, a value the program computed. Confirmed | Fixed (`50c0322`): `ComputedValueError`, exit 4; the test is no ordering comparison, so VER-70 reads nothing new |
| 6 | Nit | `src/nanopnp/core/errors.py:102`, `:105`, `:139` | Axis 1 (`.claude/rules/python.md`: a dunder method is public and takes a docstring). `NanopnpError.__str__`, `__reduce__`, `Refusal.__str__`, and `ErrorFinding.__str__` in `validation/errors.py`, had none. Confirmed. The new `__init__`s are left as they are: their parameters are on the class's docstring, numpydoc's place | Fixed (`50c0322`): a one-line docstring each |
| 7 | Pre-existing | `src/nanopnp/api/project.py:391`, `:1458`, `:1493` | Axis 1 (FR-35's NOTE on the words). `_body` refuses a non-mapping as `"<path> must be a YAML mapping."`, and `comparison()`, `_comparison_problems` and the item problems' reader each prefixed the path again. Confirmed; the branch touched the first two catches | Fixed (`50c0322`): `comparison()` re-raises a `ProjectError` as it is, and the two problem readers take its words alone |
| 8 | Nit | `src/nanopnp/api/project.py:719` | Axis 1 (RUL-7.02-2; D2). `Project._verify` kept `except (CaseValidationError, FileNotFoundError, ValueError)` around `Case.load`, whose body reaches `InvalidValueError`, `MissingFileError`, `ProjectFormatError` and `UnsupportedCaseSection`, all caught by `ValueError` or `FileNotFoundError` before the parents were dropped; they now escaped as themselves instead of the `ProjectError` naming the written study. Confirmed; no refusal leaves the workbench, since its tuples catch the base | Fixed (`50c0322`): `except (NanopnpError, FileNotFoundError, ValueError)`, the built-in classes kept for the read's own `OSError` and `UnicodeDecodeError` |

The fix commit is `50c0322` (`fix: close the review gaps in WP7.02's refusal fields and catches`); this report is its
own commit. No test is outside the test scope, so none is dropped: `test_error_base.py` is VER-88's guard and
`test_errors.py` VER-32's exit-code contract and the error's pickling, both core mechanisms.

## Checked and found true

- **The catches (RUL-7.02-2; D2).** Every `except` of `src/` naming a built-in class was listed from the syntax trees
  (161 handlers) and those naming no own class read against the raises their body reaches: the rest catch a foreign
  raise (Pydantic's `ValidationError`, YAML, JSON, the filesystem, PDB2PQR, MDAnalysis, `importlib`, a dict lookup)
  or a validator's or `check_loop`'s kept `ValueError`; finding 8 was the one exception. The 80 handlers the diff
  changes were read from it, and the narrowed ones that guard a refusal the workbench or a command handles (the sweep
  plan's, the project's, `pages.py`'s, `analysis_tools.py`'s, `physics_tools.py`'s) traced to their callee's raises;
  none found narrower than what its body reaches. `sweep/plan.py:213` and `:605` keep `FileNotFoundError` for the base case's own read; a missing correction
  file the case names now exits 3 as itself rather than as "the base case is not there", the truer refusal. The
  `pytest.raises` of a built-in class left in `tests/` (25) each meet a Pydantic validator, a library, Python's call
  protocol or a `BUILTIN_RAISES` row.
- **The exit statuses (IF-02's NOTE; RUL-7.02-1).** `SelectionError` (a word of `outputs:`) and `EditError` (a
  `charge.edits` entry) are refusals of the case, 3. The `ComputedValueError` raises (39) read as values the program
  or a library computed (a singular factorisation, a zero total current, a NaN on the axis, the self-test's
  checks), and the `InvalidValueError` raises of `numerics/`, `physics/`, `solve/`, `post/`, `mesh/` and `geometry/`
  as a caller's or a registrar's arguments. `BUILTIN_RAISES`' 43 rows each give a programmer's wrong call, a
  protocol's own error or a framework's signal. `changelog.d/wp7.02.md` lists each moved status.
- **The fields through pickling.** `__reduce__` rebuilds through `Exception.__new__`, so no class's own `__init__`
  runs, and restores `args` and the whole `__dict__`: `case_paths`, `file` and a subclass's own fields
  (`ContourGateError.location_nm`, `MissingExtraError.name`) come back; `test_errors.py` holds it for the nine
  `__init__` classes and a keyword-built one.
- **The `Refusal` across the build process.** `failure_event` makes `Failed(refusal_of(error))` in the child; the
  frozen record holds only `str`, a tuple of `str`, `None` and `int`, so it crosses the queue as it is, and
  `BuiltModel.poll` keeps it with the project's root removed from both words and file. `refused_path` takes the
  first path `owner_of` gives the model's kind; Study and Meso own every path; Physics prefers its own non-switch
  path, then any. A child that ends with no word, and the drift, sweep-member and child-exit events, build a
  `Refusal` with no path.
- **The guard (VER-88).** (a) to (d) each find their synthetic violation at its file and class or function, and the
  package passes all four; a stale `BUILTIN_RAISES` row fails. `gate_classes` reads the classes that exit 4, so
  `ComputedValueError` joins VER-70's reader.
- **Constraints.** No `gmsh` import on the default path (CON-10); `physics/` gains no backend construct (QR-13); the
  layering file's removed `string` edges follow the removed exit table (VER-61). No form, flux, boundary condition
  or tolerance changes.

## Not assessed

- The thirteen stored walks, which the ship compares after the package; no stored number can move.
- The words of each refusal, WP7.14's.
