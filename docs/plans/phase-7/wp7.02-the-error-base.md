# WP7.02 — The error base

**Status: delivered, 2 December 2026.**
Every library error descends from `NanopnpError` alone, a public name, and carries its case paths and its file as
fields (§8.2.50 AZ3; RUL-7.02-2); each class declares its exit code, and `EXIT_CODES` and `EXCLUDED` are gone
(IF-02; VER-32). The 450 raises of a built-in class became `InvalidValueError` (241), `UnknownNameError` (50),
`MissingFileError` (29), `ComputedValueError` (39) or a listed row (RUL-7.02-1); VER-70 reads the last. The
workbench's readers take the field from `case_paths` (item 4; REV-242's fourth point and REV-254's readers fixed);
each catch of a built-in class names the own classes (item 6's Outcome). VER-88 guards it all in Tier 1
(`tests/tier1/test_error_base.py`). Live: a new error class descends from the base or an own class and declares
`exit_code`, one exiting 1 with its `Exit 1:` reason; a built-in raise needs a `BUILTIN_RAISES` row; a raise
naming a case field passes `case_paths`; a catch names the own class. The words are WP7.14's.
Planned 1 December 2026, drafted by Fable 5.2 at high effort on the code at `296a6e6`, finished by Opus 5.5 at high
effort. It inherits WP7.01's Python 3.12 and nothing else.

A package of [Phase 7's plan](phase-7-library-foundations.md). `SPECIFICATION.md` governs; the identifiers here
are pointers, and where this plan and the specification disagree, the plan is wrong.

## In brief

**What changes.** Every refusal the program makes joins one family of errors and stops being one of Python's general
kinds: a script catches the family, and the program's own catches move with it. Each error carries, as data beside
its sentence, the values of the case file it is about and the file it read; the workbench finds the field to correct
from that data, where today it searches the sentence for a name. Each kind states its own exit status: about 400
refusals that exit as unexpected failures today exit as a refused case or a failed check. No sentence is reworded;
that is a later package.

**Cost.** One carried session, 4 to 6 agent hours, and four times you act: these answers and two merges. Your
second answer adds about an hour: some 220 places that catch an error, and about 120 tests, are each read. A
user's script written for version 0.7 that catches a refusal by Python's kind must catch the family instead.

**What could go wrong.** About 170 files change. A catch that was not moved would let a refusal the program handles
today stop a command or a workbench screen: the tests that provoke a refusal show it, and the review reads each
catch. A refusal that lost its place would show its card without the button that leads to its field: a new check
reads every refusal whose sentence names a case value. No stored number can move, and the thirteen stored runs are
compared as after every package.

**Your call.** None now: you ruled both questions. Approve the plan by merging it.

**Outcome.** Reviewed by `np-reviewer` (report `docs/code_reviews/wp7.02.md`): eight findings, all fixed in
`50c0322`, none left. Measured cost: 1 plan session and 2 carried implement sessions, 9.0 agent hours to the review's
start, 9.7 agent hours over the whole package (37 sub-agents, 5 touches), against the estimate of 4 to 6 agent hours
and four touches; claude-fable-5-2 0.07 M out, claude-opus-5-5 0.60 M out, claude-sonnet-5-5 0.41 M out.

## Execution brief

**Scope.** One base for every library error, its case paths and file as fields, no built-in parent; the exit
code on the class; each built-in `raise` converted or listed; each catch by a built-in class re-read; a Tier 1
guard; every reader of a refusal's sentence moved onto the fields. No words change (WP7.14), but that a converted
`KeyError` loses its quotes and a message naming an error's class names the new one.

**Dependencies.** WP7.01, merged. None on another stream.

**Pointers.** §8.2.50 AZ3; RUL-7.02-1, RUL-7.02-2; FR-35's NOTE on the words; QR-12; IF-02's exit-code NOTE,
VER-32 and VER-70, amended here; VER-61; VER-72; VER-88, born here; REV-254; REV-242's fourth point; the phase's
criterion 4.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The base | `NanopnpError(Exception)` in `core/errors.py`, built as `Class(message, *, case_paths=(), file=None)`: `message` the words less the file; `case_paths` the dotted paths the refusal is about, as the case writes them, the one to correct first; `file` the file read, or a case's label. `str()` gives `<file>: <message>`; the fields survive pickling. `Refusal`, a frozen record of the fields, the exit code and the class's name, and `refusal_of(error)` carry them where no exception goes | AZ3 asks for the two fields; five readers each take the first path their model owns. Decided by the plan |
| D2. A class's parents | **The base alone.** Each class, the 71 and D4's four, descends from `NanopnpError` or an own class and from no built-in class; `UnknownCasePathError`'s and `UnknownStageError`'s `__str__` go. Each `except`, `isinstance` and `pytest.raises` of a built-in class is re-read: it names the own classes its body reaches, or `NanopnpError` where it catches any refusal, and keeps a built-in class only for a foreign raise its body reaches (Python's or a library's). The two `REFUSED` tuples become `(NanopnpError, ValueError, KeyError, OSError)`. A Pydantic validator, and each helper it calls, keeps `ValueError` | Ruled by the author, RUL-7.02-2. The handler rule, the tuples (a library's refusal of a user's file keeps its card) and the validators (Pydantic collects only a `ValueError`) decided by the plan |
| D3. The exit code | Each class declares `exit_code` in its body or takes it from an own ancestor; the base declares none. `classify` reads the class, then `FOREIGN_EXIT_CODES` (Pydantic's `ValidationError` 3, `FileNotFoundError` 3, `KeyboardInterrupt` 130) along the MRO, then gives 1. `EXIT_CODES` and `EXCLUDED` go: an excluded class declares `EXIT_UNEXPECTED` and an `Exit 1: <reason>` paragraph. `SelectionError` exits 3 again; `EditError` 3; `NotBuilt` 1; `StoreBusy` 4, as it inherits | The phase entry; IF-02's NOTE amended. Decided by the plan |
| D4. A `raise` of a built-in class | **Classified now, by one rule.** A value given by the case, a file, a command or the caller of a public function is refused with `InvalidValueError`, or its subclasses `UnknownNameError` (the `KeyError`s) and `MissingFileError` (the `FileNotFoundError`s): exit 3. A value the program computed is refused with `ComputedValueError`, exit 4, which VER-70 then reads. The 43 raises of other built-in classes are read one by one: a refusal takes a named class; a programmer's wrong call or a Python protocol's own error stays, listed with its reason, as does a framework's (`HTTPException`, `argparse.ArgumentTypeError`) | Ruled by the author, RUL-7.02-1. The names and the two subclasses decided by the plan |
| D5. The guard, VER-88 | Tier 1, from the syntax trees of `src/nanopnp`: (a) every exception class descends from the base and from no built-in class; (b) each resolves an exit code, and one of 1 has its `Exit 1:` paragraph; (c) every `raise` names such a class, re-raises, calls a function annotated to return one, or is a validator's `ValueError` or a row of `BUILTIN_RAISES` (`path:function: Class`, or `*: Class` for a framework's), each with its reason, a stale row failing; (d) a `raise` whose literal text names a path of `case_fields()` passes `case_paths` | The phase's verification row; the form of VER-61's and VER-70's guards. Decided by the plan |
| D6. The fields at the sites | A site naming a case field passes it in `case_paths`. A site whose text leads with the file it read passes `file` and drops the prefix from its message, so `str()` is unchanged. A gate the shell maps by its words passes its path. `CaseValidationError` takes its paths from Pydantic's locations | FR-35's NOTE keeps the path in the text; the field repeats it for a reader. Decided by the plan |
| D7. The readers | Each reader of a sentence goes (Grounding). The shell holds a `Refusal`, and `Failed` carries one across the process boundary. No reader falls back to the sentence | AZ3: "moves the three readers onto them"; REV-242's fourth point. Settled |
| D8. Public names | `NanopnpError` joins `nanopnp.PUBLIC`; the general classes are imported from `nanopnp.core.errors`. `changelog.d/wp7.02.md` lists the parents dropped, the tables removed and each exit status moved. `Registrar.API_VERSION` stays: no door, record or argument changes | §8.2.6 F4; `.claude/rules/python.md`. Decided by the plan |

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
  built-in parent, and pickled with its fields by a `__reduce__` on the base: tried on Python 3.14. Item 1's
  classes keep that second parent until item 6.
- A refusal's place is not always a file: `api/case.py` `Case.loads` defaults `source` to `<string>`, and
  `api/project.py` builds labels such as `<study S with physics model P>`. `file` is a `str`.
- `gui/web/builds.py` `BuiltModel.refused_path` takes the first match of the model's own `paths` pattern, and
  `gui/web/physics.py` `PhysicsModel.refused_path` the first that is not `physics.model`: one message gives two
  models two paths. With `case_paths` each takes the first path `io/models.py` `owner_of` gives its kind.

**D2, the parents**

- `except` clauses name `ValueError` 106 times, `KeyError` 55 and `OSError` 59, `RuntimeError` 4, `ImportError` 12
  and `FileNotFoundError` 10. `gui/web/builds.py` `REFUSED` and `api/project.py` `_REFUSED` are
  `(ValueError, KeyError, OSError)`, caught at 30 sites. 18 clauses name Pydantic's `ValidationError` and 3
  `json.JSONDecodeError`, both `ValueError`s.
- `isinstance` of a built-in error class: `gui/web/states.py` `_charge_map` (`ValueError`, then `classify`),
  `gui/web/analysis_tools.py` (`KeyError`, to choose the remedy), `mesh/meshers.py` `_missing_gmsh` (`OSError`, a
  library's).
- The twelve `except ImportError` wrap imports alone; `MissingExtraError` leaving `ImportError` moves none.
- 39 `raise ValueError` sit in functions decorated `field_validator` or `model_validator`, in 9 modules. Pydantic
  turns a `ValueError` or an `AssertionError` there into its `ValidationError`, and lets any other class through.
  Two helpers raise into a validator: `geometry/profile.py` `check_loop` (with `_check_no_repeats` and
  `_check_simple`), from `_check_polygon` and from `geometry/region.py`, which catches its `ValueError` into
  `RegionGateError`; and `validation/probe.py` `ProbeDocument._check_disjoint`. The validators' other calls raise
  nothing or Pydantic's own error.
- `tests/` holds 100 `pytest.raises` of `ValueError`, 15 of `KeyError` and 6 of other built-in classes, in 46
  files, and no `except` of one.
- 87 numpydoc `Raises` sections name a built-in class. No clause of `specification/` names one.
- `docs/guide/python.md` says a result's two quantity properties raise `KeyError`; `docs/guide/extensions.md`
  shows a refusal reading `ValueError: written for extension interface 2`, which `pipeline/registrar.py` raises and
  `core/extensions.py` prints by its class's name. `api/sweep.py` `_failed`, `mesh/meshers.py` and
  `charge/protonation.py` name a class the same way.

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
  registry and `PUBLIC` give together, and a `static` edge to `core` from every subpackage.
  `tests/tier1/test_layering.py` names each row that the table's removal leaves unmeasured.

**D4, a built-in raise**

- 1,252 `raise` statements; 692 name an own class and 450 a built-in class, in 110 modules: `ValueError` 327,
  `KeyError` 51, `FileNotFoundError` 29, `TypeError` 16, `RuntimeError` 11, `NotImplementedError` 6,
  `AttributeError` 4, `AssertionError` 3, `IndexError` 2, `SystemExit` 1. `gui/` holds 76 of them.
- Of the rest, 36 raise `HTTPException` and 6 `argparse.ArgumentTypeError`; 39 call a function annotated to return
  an error class, but `numerics/measures.py`'s and `solve/state.py`'s local `error` (unannotated) and
  `charge/stage.py` `_missing_derived` and `_missing_stage` (annotated `KeyError`); `geometry/contour.py` raises a
  stored failure and `core/extensions.py` a stored `_failure`; 25 re-raise bare and 4 a name.
- `builtins:FileNotFoundError` is in the table at 3; every other built-in class exits 1, and `cli/__init__.py`
  `main` then prints "unexpected ValueError; re-run with --traceback".
- With every `ValueError`, `KeyError` and `RuntimeError` raise read as a gate, `nan_permissive_gates` flags 24
  tests where it flags none today: 10 in `validation/`, 4 in `numerics/`, 3 each in `geometry/` and `solve/`, 2
  in `structure/`, one each in `api/` and `post/`. About half compare integers, which `NAN_EXEMPT` lists with a
  reason. It is the upper bound of what `ComputedValueError` adds to VER-70.

**D5, the guard**

- `validation/modularity.py` holds VER-61's and VER-70's readers, `parse_package` and `NAN_EXEMPT`; `cli` already
  imports `validation` (a `static` row). The guard's reader is a module of `validation/`, and `gate_classes` and
  `render_exit_codes` read the classes through it.
- `io/case_paths.py` `case_fields()` gives every leaf of the case schema; `NAN_EXEMPT` and
  `tests/tier1/test_nan_gates.py` are the form for `BUILTIN_RAISES`: a keyed table with reasons, a stale key
  reported, source snippets as fixtures.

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

### Implementation details

**Item 1.** In `core/errors.py`:

```python
class NanopnpError(Exception):
    exit_code: ClassVar[int]  # each class declares it; the base none

    def __init__(
        self, message: str = "", *, case_paths: Sequence[str] = (), file: str | None = None
    ) -> None:
        super().__init__(message)
        self.message, self.case_paths, self.file = message, tuple(case_paths), file

    def __str__(self) -> str:
        return f"{self.file}: {self.message}" if self.file else self.message

    def __reduce__(self) -> tuple[Callable[..., NanopnpError], tuple[object, ...]]:
        return _rebuilt, (type(self), self.args, self.__dict__)
```

`_rebuilt(cls, args, state)` makes `cls.__new__(cls, *args)`, sets `args` and updates `__dict__`, so no class's
own `__init__` runs. `Refusal(kind, message, case_paths, file, exit_code)` is a frozen dataclass; `refusal_of` of
a foreign error gives its class's name, `str(error)`, `()`, `None` and `classify(error)`. `InvalidValueError` and
`ComputedValueError` subclass the base, `UnknownNameError` and `MissingFileError` subclass `InvalidValueError`;
until item 6 each also takes the built-in parent of D4's rule (`ValueError`, `KeyError`, `FileNotFoundError`).
Each class's `exit_code` is its row of today's table; the nine excluded rows become their `Exit 1:` paragraphs.

`validation/errors.py` holds `ErrorClass(path, name, bases, exit_code, reason)`, `error_classes(root)`, read by
`parse_package`'s trees (an `exit_code = <constant of core/errors.py | int>` in the body, else the own base's),
and the checks of D5 as functions returning their findings in VER-70's `path:line: function: …` form.
`gate_classes(root)` keeps the classes whose code is 4; `nan_permissive_gates` and `test_nan_gates.py` pass it the
root. `render_exit_codes` writes, per code, its meaning and its classes, and the `Exit 1:` reasons.

**Item 2.** A sub-agent per group (`io`; `pipeline` and `api`; `structure`, `density`, `symmetry`,
`geometry`, `plot` and the package's `__init__.py`; `mesh`, `numerics`, `physics` and `solve`; `charge`, `materials` and `post`; `validation`, `sweep` and
`core`; `gui` and `cli`). Each, in its modules alone:

1. Lists each `raise` of a built-in class with `error_classes` and the reader's raise check.
2. Replaces it by D4's rule and adds the import from `nanopnp.core.errors`; leaves a validator's `ValueError`, a
   helper of a validator and each of D4's protocol and framework raises, and returns those as rows with reasons.
3. Passes D6's fields at each raise it touched and each own raise its group holds.
4. Moves each `Raises` section to the class raised.
5. Returns a table `path:function: Class` of each change, and runs `uv run pytest tests/tier1 -x -q -p no:randomly`.

Main reads each exit-4 row, each of the 43, and `nan_permissive_gates`' new findings, which become a fix or a
`NAN_EXEMPT` row.

**Item 6.** Main drops every built-in parent in one edit. The same groups as item 2 then read, in their modules,
each `except`, `isinstance` and `contextlib.suppress` of a built-in class by D2's rule, through the call's body to
the raises it reaches, and return `path:function: before → after`. A further sub-agent moves each `pytest.raises`
of a built-in class in `tests/` to the class the call raises. Main changes the two `REFUSED` tuples, `_charge_map`
and `cli/__init__.py` `main`.

### Work items

- [x] 1. The base, the general classes, `classify`, `Refusal` and the reader (D1, D3): `core/errors.py`, each
  class's statement and `exit_code`, the nine `__init__`s, `validation/errors.py`, `validation/modularity.py`,
  `cli/reference.py`, `docs/project/modularity-layering.yaml`; done when `tests/tier1/test_errors.py`,
  `tests/tier1/test_nan_gates.py`, `tests/tier1/test_cli.py`, `tests/tier1/test_library_behaviour.py` and
  `tests/tier1/test_layering.py` pass. **Executor:** main
  > **Outcome — the log readers moved.** `validation/findings.py` is loaded by path by the issue mirror and
  > imports nothing of the package, so `LogFormatError` and the readers that raise it, `read_item`, `read_items`
  > and `parse_log`, moved to `validation/logs.py`; `gate_classes` moved to `validation/errors.py`.
- [x] 2. The conversion and the fields (D4, D6): the 450 raises and the sites of D6, in about 120 modules; done when
  the land's push gate passes. **Executor:** `general-purpose` on Sonnet, high effort, a group each; main reads
  the tables
- [x] 3. The guard (D5): `BUILTIN_RAISES` in `validation/errors.py`; done when `tests/tier1/test_error_base.py`
  passes. **Executor:** main
- [x] 4. The readers (D7): `api/project.py`, `gui/web/tools.py`, `gui/web/physics_tools.py`, `gui/web/builds.py`,
  the five models' `paths`, `gui/web/physics.py`, `gui/solver.py`, `gui/run_model.py`; done when the code and
  review say so, with `tests/tier1/test_gui_screens.py` and `tests/tier1/test_project.py` passing.
  **Executor:** main
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. The parents dropped (D2): the class statements, then each catch of a built-in class in `src/` and
  `tests/`; done when the land's push gate passes. **Executor:** main, with `general-purpose` on
  Sonnet, high effort, a group each
  > **Outcome — the order turned round.** The catches were narrowed first, on the tree with the parents, so that
  > each group's commit passed the commit hook's Tier 1 and each narrowed catch held before and after; the eight
  > groups found the catches by dropping the parents on a scratch tree and running the tests. The class statements
  > were dropped last, in one commit that changes no catch. Left on a built-in class: the catches of foreign raises
  > (Pydantic, PDB2PQR, gmsh, the filesystem) and of `validation/modularity.py`'s exempt `ValueError`s.
- [x] 7. The public name and the notes (D8): `nanopnp/__init__.py` `PUBLIC`, `docs/guide/python.md` (a paragraph:
  catch `NanopnpError`), `docs/guide/extensions.md`, `changelog.d/wp7.02.md`; done when `uv run just docs` passes.
  **Executor:** main

### Verification

| Test | Tier | Identifier | Oracle, and how the test gets it | Tolerance |
|---|---|---|---|---|
| `tests/tier1/test_error_base.py`, new | 1 | VER-88 | `validation/errors.py`'s checks on `src/nanopnp`, each empty; on a synthetic package from source snippets, each failure found at its file and class or function: a class off the base, one on a built-in class, one with no code, a code of 1 with no `Exit 1:` paragraph, an unlisted raise, an unannotated helper's raise, a stale row, a raise naming `transport.stabilisation` with no `case_paths` | exact |
| `tests/tier1/test_errors.py`, new | 1 | VER-32 | `classify` of a declared class, of `StoreBusy` (inherits 4), of `ValidationError` and `FileNotFoundError` (3), `KeyboardInterrupt` (130) and `ZeroDivisionError` (1); `refusal_of` of an own and a foreign error; each of the nine `__init__` classes and a keyword-built error pickled and loaded, its class, fields and `str()` equal | exact |
| `tests/tier1/test_nan_gates.py` | 1 | VER-70 | `gate_classes` read from the classes, `ComputedValueError` and the ten named among them | exact |
| `tests/tier1/test_cli.py`, `tests/tier1/test_library_behaviour.py` | 1 | VER-32 | Their table checks read `error_classes`; `MissingFileError` exits 3 | exact |

D2's handlers, D6 and D7: the code and review (§8.2.13 N1).

### Out of scope

- The refusals' words: WP7.14.
- A sweep member's stored `error`, which keeps its form and names the new class: no reader parses it.
- A reader outside D7's list: none is known; the review records one it finds as a review item.

### Open questions

None: both of the author's questions are ruled (RUL-7.02-1, RUL-7.02-2).
