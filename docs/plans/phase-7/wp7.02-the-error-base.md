# WP7.02 — The error base

**Status: draft, 1 December 2026; two decisions are with the author (D2, D4), and the work items, the verification
and the amendments follow their rulings.** Written by Fable 5.2 at high effort on the code at `296a6e6`. It
inherits WP7.01's Python 3.12 and nothing else.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** Every refusal the program makes joins one family of errors. Each carries, as data beside its
sentence, the values of the case file it is about and the file it read. The workbench then finds the field to
correct from that data; today it searches the sentence for a name, so a reworded sentence can lead to the wrong
field. Each kind of error states its own exit status, so a new kind cannot be forgotten: four are forgotten today,
and one of them exits as an unexpected failure where the documentation says a refused case. No sentence is
reworded; that is a later package.

**Cost.** One carried session, 3 to 5 agent hours and four times you act: these answers and two merges. Nothing for
a user of the program.

**What could go wrong.** About 150 files change. A refusal that lost its place would show its card without the
button that leads to its field: a new check reads every refusal whose sentence names a case value, and the review
reads the others. A refusal the program handles today could stop a run instead; your second answer sets how large
that risk is. No stored number can move, and the thirteen stored runs are compared as after every package.

**Your call.** Should about 400 refusals that exit as unexpected failures get their proper exit status now?
*Recommendation:* yes, by one written rule: a job array retries an unexpected failure, and a refused case fails the
same way again. Should the program's errors stay Python's general error kinds too? *Recommendation:* yes: every
script that catches them today keeps working.

## Execution brief

**Scope.** One base for every error the library raises, with its case paths and its file as fields; the exit code
declared on the class; each `raise` of a built-in class converted, or listed with its reason; a Tier 1 guard read
from the syntax trees; every reader of a refusal's sentence moved onto the fields. No refusal's words change
(WP7.14).

**Dependencies.** WP7.01, merged. None on another stream.

**Pointers.** §8.2.50 AZ3; FR-35 and its NOTE on the words; QR-12; IF-02's exit-code NOTE and VER-32, both
amended here; VER-70, whose reader of the gate classes moves; VER-61 and `docs/project/modularity-layering.yaml`;
VER-72; VER-88, proposed here; REV-254's base and REV-242's fourth point; the phase's criterion 4 and its open
decision 13.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The base | `NanopnpError(Exception)` in `core/errors.py`, built as `Class(message, *, case_paths=(), file=None)`. `message` is the words less the file; `case_paths` the dotted paths the refusal is about, as the case writes them, the one to correct first; `file` the file read, or the label of a case built in memory. `str()` gives `<file>: <message>`, and the fields survive pickling. `Refusal`, a frozen record of the same fields with the exit code and the class's name, and `refusal_of(error)` carry them where no exception goes | AZ3 asks for the two fields. Five readers each take the first path their own model owns, so the path is a tuple (Grounding). Decided by the plan |
| D2. A class's built-in parent | **With the author.** Recommended: each class keeps the built-in parent it has today, after the base (`class PQRError(NanopnpError, ValueError)`), and a converted `raise` takes a class with the parent it raised. The other option: the base alone, each `except` of a built-in class re-read | 220 handlers and two `REFUSED` tuples catch by built-in class, and Pydantic collects only a `ValueError` from a validator (Grounding). To be ruled |
| D3. The exit code | Each class declares `exit_code` in its body or takes it from an own ancestor; the base declares none. `classify` reads the class, then `FOREIGN_EXIT_CODES` (Pydantic's `ValidationError`, `FileNotFoundError`, `KeyboardInterrupt`) along the MRO, then gives 1. `EXIT_CODES` and `EXCLUDED` go: an excluded class declares `EXIT_UNEXPECTED`, its docstring's line the reason. `SelectionError` exits 3 again; `EditError` 3; `NotBuilt` 1; `StoreBusy` 4, as it inherits | The phase entry. IF-02's NOTE is amended: the enumeration is the classes the tree holds, and VER-88 checks it in place of the two tables. Decided by the plan |
| D4. A `raise` of a built-in class | **With the author** (the phase's open decision 13). Recommended: classified now, by one rule. A value given by the case, a file, a command or the caller of a public function is refused with `InvalidValueError` (a `ValueError`), `UnknownNameError` (a `KeyError`) or `MissingFileError` (a `FileNotFoundError`), exit 3. A value the program computed is refused with `ComputedValueError` (a `ValueError`), exit 4, which VER-70 then reads. A `ValueError` in a Pydantic validator stays. The 43 raises of other built-in classes are read one by one: a refusal takes a named class; a programmer's wrong call or a Python protocol's own error stays, listed with its reason. The other options: exit 1 kept until WP7.14 classifies; or every one exit 3 unread | IF-02's NOTE gives each code its meaning, and a bare `ValueError` exits 1 today. To be ruled |
| D5. The guard, VER-88 | Tier 1, from the syntax trees of all of `src/nanopnp`: (a) every exception class descends from the base; (b) each resolves an exit code that the base does not give; (c) every `raise` names such a class, re-raises, or is a validator's `ValueError` or a row of `BUILTIN_RAISES`, keyed `path:function: Class` with its reason; (d) a `raise` whose literal text names a case field passes `case_paths`. A stale row fails | The phase's verification row; the form of VER-61's and VER-70's guards. Decided by the plan |
| D6. The fields at the sites | A site whose text names a case field passes it in `case_paths`. A site whose text leads with the file it read passes `file` and drops the prefix from its message, so `str()` is unchanged. A gate the shell maps by its words passes its path. `CaseValidationError` takes its paths from Pydantic's locations. No words change, but that a `KeyError`'s text loses the quotes Python adds | FR-35's NOTE keeps the path in the text; the field repeats it for a reader. Decided by the plan |
| D7. The readers | Each reader of a sentence goes: `_error_path`, `_PLACE`, `problem_path`'s scans, `refused_path` with its five patterns and two gate tables, the label strip. The shell holds a `Refusal`, and `Failed` carries one across the process boundary. No reader falls back to the sentence | AZ3: "moves the three readers onto them"; REV-242's fourth point names the gate tables. Settled |
| D8. Public names | `NanopnpError` joins `nanopnp.PUBLIC`; the general classes are imported from `nanopnp.core.errors`. `changelog.d/wp7.02.md` lists the removed `EXIT_CODES` and `EXCLUDED` and each exit status that moved. `Registrar.API_VERSION` stays: no door, record or argument changes | §8.2.6 F4; `.claude/rules/python.md`. Decided by the plan |

### Grounding

Each fact is measured on `296a6e6` by a syntax-tree survey of `src/nanopnp`.

**D1, the base**

- `core/errors.py` holds the exit constants, `EXIT_MEANINGS`, `EXIT_CODES` (62 rows keyed `module:Class`: 41 gate,
  17 case, 2 convergence, 2 cancellation), `EXCLUDED` (9 rows) and `classify`, and imports nothing. `io/` imports
  only `core` at run time, so the base lives there.
- 71 exception classes: 38 on `ValueError`, 22 on `RuntimeError`, 3 on `KeyError`, one each on `ImportError`,
  `LookupError`, `NotImplementedError` and `AssertionError`, 4 on an own class. Nine define `__init__`
  (`ChargeFieldError`, `ContourGateError`, `RegionGateError`, `PayloadError`, `CaseValidationError`,
  `WallSizeGateError`, `MeshQualityError`, `GateViolationError`, `GeometryToleranceError`) and two `__str__`
  (`UnknownCasePathError`, `UnknownStageError`, each to drop `KeyError`'s quotes): each passes the base's keywords
  on.
- A class on the base and on any of `ValueError`, `RuntimeError`, `KeyError`, `LookupError`, `ImportError`,
  `NotImplementedError`, `AssertionError`, `FileNotFoundError`, `OSError` and `TypeError` is built, caught by its
  built-in parent, and pickled with its fields by a `__reduce__` on the base: tried on Python 3.14.
- A refusal's place is not always a file: `api/case.py` `Case.loads` defaults `source` to `<string>`, and
  `api/project.py` builds labels such as `<study S with physics model P>`. `file` is a `str`.
- `gui/web/builds.py` `BuiltModel.refused_path` takes the first match of the model's own `paths` pattern, and
  `gui/web/physics.py` `PhysicsModel.refused_path` the first that is not `physics.model`: one message gives two
  models two paths. With `case_paths` each takes the first path `io/models.py` `owner_of` gives its kind.

**D2, the parents**

- `except` clauses name `ValueError` 106 times, `KeyError` 55 and `OSError` 59. `gui/web/builds.py` `REFUSED` and
  `api/project.py` `_REFUSED` are `(ValueError, KeyError, OSError)`, caught at 30 sites.
  `gui/web/states.py` `_charge_map` tests `isinstance(error, ValueError)`.
- 39 `raise ValueError` sit in functions decorated `field_validator` or `model_validator`, in 9 modules
  (`geometry/profile.py`, `io/case.py`, `validation/comsol.py`, `validation/probe.py`, `sweep/document.py`,
  `charge/fields.py`, `io/project.py`, `materials/corrections.py`, `io/variables.py`). Pydantic turns a
  `ValueError` or an `AssertionError` there into its `ValidationError`, and lets any other class through.

**D3, the exit code**

- `classify` looks up `module:Class` along the MRO. `post/outputs.py` `SelectionError` is listed as
  `nanopnp.post.stage:SelectionError`, so it exits 1 where the table says 3. `charge/edits.py` `EditError` and
  `core/stages.py` `NotBuilt` are in neither table and exit 1; `io/store.py` `StoreBusy` is in neither and exits 4
  through `StoreError`. No test holds VER-32's "in both directions".
- Readers of the tables: `cli/reference.py` `render_exit_codes` (both tables, into the generated *Exit codes*
  page); `validation/modularity.py` `gate_classes`, which parses `EXIT_CODES` out of the source for VER-70;
  `tests/tier1/test_nan_gates.py` (`len(names) == 41` and ten named classes);
  `tests/tier1/test_cli.py::test_ver32_classifying_imports_no_exception_module` (the table's modules);
  `tests/tier1/test_library_behaviour.py::test_cli_deferred_imports_and_hashing_duck_typing` (the keys' form, and
  a subclass of `FileNotFoundError` exiting 3).
- Callers of `classify`: `cli/__init__.py` `main`, `gui/solver.py` `failure_event`, `api/sweep.py` `_failed`,
  `gui/web/states.py`. None imports an exception module, and none needs to after the change.
- `docs/project/modularity-layering.yaml` holds 18 `string` edges from `core`, which the exit table, the stage
  registry and `PUBLIC` give together. `tests/tier1/test_layering.py` names each row that the table's removal
  leaves unmeasured, and each `core` edge a subpackage gains.

**D4, a built-in raise**

- 1,252 `raise` statements; 692 name an own class and 450 a built-in class, in 110 modules: `ValueError` 327,
  `KeyError` 51, `FileNotFoundError` 29, `TypeError` 16, `RuntimeError` 11, `NotImplementedError` 6,
  `AttributeError` 4, `AssertionError` 3, `IndexError` 2, `SystemExit` 1. `gui/` holds 76 of them and 36 of
  `HTTPException`; `cli/` raises `argparse.ArgumentTypeError` 6 times. The other raises name a variable or call a
  helper that returns the error.
- `builtins:FileNotFoundError` is in the table at 3; every other built-in class exits 1, and `cli/__init__.py`
  `main` then prints "unexpected ValueError; re-run with --traceback".
- With every `ValueError`, `KeyError` and `RuntimeError` raise read as a gate, `nan_permissive_gates` flags 24
  tests where it flags none today: 10 in `validation/`, 4 in `numerics/`, 3 each in `geometry/` and `solve/`, 2
  in `structure/`, one each in `api/` and `post/`. About half compare integers, which `NAN_EXEMPT` lists with a
  reason. It is the upper bound of what `ComputedValueError` adds to VER-70.

**D5, the guard**

- `validation/modularity.py` holds VER-61's and VER-70's readers and `parse_package`; `cli` already imports
  `validation` (a `static` row). The guard's reader is a module of `validation/`, and `gate_classes` and
  `render_exit_codes` read the classes through it.
- `NAN_EXEMPT` and `tests/tier1/test_nan_gates.py` are the form for `BUILTIN_RAISES`: a keyed table with reasons,
  a stale key reported, source snippets as fixtures.

**D6, the fields at the sites**

- 125 raises build their text as `<expression>: <words>`: 61 in `io/`, 24 in `validation/`, 8 in `mesh/`. The
  expression is `path` 43 times, `where` 21, `source` 15, `location` 13; `walk`, `setting.id`, `artefact.schema`
  and `gate` are no file and stay in the words.
- 125 raises name a case field in their literal text: `pipeline/checks.py` 57, `pipeline/case.py` 17,
  `structure/read.py` 13, `mesh/ingest.py` 10, `charge/stage.py` 5, 23 in 17 other modules.
- The gate words the shell maps: `structure/axis.py` and `structure/cavity.py` ("axis: z displacement gate", to
  `structure.symmetry.axis`), `structure/read.py` ("expects", to `structure.symmetry.point_group`),
  `geometry/contour.py` ("stage 4 contour gate", to `geometry.contour.isolevel`).
- `io/case.py` `render_problems` writes `<source>: <n> problems in the case document` and one line per Pydantic
  location, joined with dots; `api/project.py` `_error_path` reads the first location the same way.
- `str(KeyError("words"))` is `'words'` in quotes: a converted `KeyError` prints without them.

**D7, the readers**

- `api/project.py` `_error_path` and `_DOTTED`: the first dotted name that `field_at` accepts.
- `gui/web/tools.py` `_plain` strips `_PLACE`, the leading `X: ` prefixes; its `_POWER` and `_MINUS` typography
  stays.
- `gui/web/physics_tools.py` `problem_path`: `refused_path`, then a solid's name found in the words for
  `physics.solid_permittivities` (`pipeline/checks.py` raises it), then any key of `FIELDS` found in the words.
- `gui/web/builds.py` `BuiltModel.refused_path`, the `paths` patterns of `molecular.py`, `continuum.py`,
  `physics.py`, `study.py` and `meso.py`, and the `gate_paths` of `molecular.py` (4 rows) and `continuum.py` (1).
- `gui/web/physics.py` `PhysicsModel._built_case` strips `<label>: ` by pattern and prefixes `In study S: `.
- A build's refusal crosses a process: `gui/solver.py` `failure_event` makes `Failed(exit_code, error, message)`
  in the child, and `BuiltModel.poll` holds `(stage, message)` in `_Held.refusal`, less the project's root.
  `ToolModel.refusal()` is read at 14 sites of `gui/` and `problem()`, a `str`, at 10.
  `gui/run_model.py` and `gui/solver.py` build three more `Failed` events from no exception.
- A sweep member's `error` and `exit_class` (`api/sweep.py` `_failed`) are a stored file's fields, and no reader
  parses them.
- No test names a reader; `tests/tier1/test_gui_screens.py` opens the problems list on a refused project, and
  `tests/tier1/test_project.py` reads `Project.problems()`.

### Open questions

Both are put to the author before the plan is finished: D2, the built-in parents, and D4, the exit status of a
converted `raise`.
