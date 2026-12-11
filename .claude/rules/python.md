---
paths:
  - "src/**/*.py"
  - "tests/**/*.py"
  - ".claude/scripts/**/*.py"
  - "docs/scripts/**/*.py"
---

## Coding conventions

- **Restructuring (§8.4.4; §8.2.51 BA7).** A session may restructure any code it works with, beyond what its plan
  names, while the per-push selection passes: the push gate, and CI's legs for the `ci` tests. A change of specified behaviour edits its clause; a break of a public name or
  the case schema goes into `CHANGELOG.md`; a break of the extension interface, its doors, the records a door takes
  or the arguments passed to a function handed through one, goes into `CHANGELOG.md` and from v1.0 raises
  `Registrar.API_VERSION` (§5.5) and the `written_for` call of `docs/guide/extensions.md`; before v1.0 the version
  stays 0 (RUL-7.07-3); a moved edge edits `modularity-layering.yaml`. Name the restructure in
  the pull request. A package whose plan says it changes no code changes none.
- `from __future__ import annotations` in every module; type hints on every signature; `mypy --strict` clean.
- **In-code prose (§8.4.2; §8.2.11 L4).** A docstring on every public function, class and method of `src/` (no
  leading underscore; a dunder method is public): a summary line, with NumPy-style parameters only where the name and type do not say, and no derivation or history.
  A one-line docstring on every module. No docstring on a test or on private code. A comment only where the
  code cannot say why it is so. Requirement identifiers live in the names of in-scope tests and
  commit messages, not in prose, with one exception: the clause of a message a user reads.
- **Messages a user reads (RUL-p801-1, RUL-p801-2; WB-80, WB-81).** A refusal, a warning, a log
  record's message, a help text, an exit code's meaning and every text the workbench shows name no
  requirement, ruling or finding identifier and no section number. The clause moves beside the text:
  to the error's `rule` (`raise InvalidValueError("…", rule=("NUM-21",))`, or a class's own `rule`),
  to a Pydantic validator's `raise RuledValueError("…", rule=…)`, which the schema's refusal
  collects, to a log record's `extra={"rule": ("NUM-16",)}`, else to a comment at the line that
  builds the text. VER-88 (e) counts it. A message is plain
  words: no `{…}`, `[…]` or `!r` of a list, a tuple or a mapping, and no quoted key; join a list's
  items in words and state a constraint as a short formula, as `Value > 0.` or `0 < r ≤ R.` It still
  names the rule, the value, the case path and the remedy, in ASD-STE100 (FR-35's NOTE).
- SI internally; units in the name at the boundary (`radius_nm`, `bias_V`). No bare floats in interfaces.
- British spelling in prose and identifiers (`normalise`, `analyse`).
- `pathlib.Path`, never `os.path`. f-strings, never `%`/`.format()` (exceptions: one `%` over a whole
  numeric array as in `validation/apbs.py`'s `write_dx`; lazy `logging` arguments).
- Pydantic models at every serialisation boundary; never raw dicts across a stage boundary.
- `logging`, never `print()`, outside the CLI's own output. No `import *`.
- Cite the source (`knowledge/` file or specification section) of every physical constant and fit
  coefficient in a comment.
- **Imports at the top of the module.** Exceptions, imported inside the function that uses them:
  `ngsolve`, `netgen`, `numpy`, `scipy`, `meshio`, `h5py`, `pint` (import cost; stage modules are imported
  just to introspect), and an optional extra's package in a module that must work without it (a
  missing extra is refused naming it). A module reached only through `create()`, such as
  `structure/read.py`, imports its extra at the top. Defer nothing else; VER-72 (a) checks it.
