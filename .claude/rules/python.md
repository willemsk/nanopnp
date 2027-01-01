---
paths:
  - "src/**/*.py"
  - "tests/**/*.py"
  - ".claude/scripts/**/*.py"
  - "docs/scripts/**/*.py"
---

## Coding conventions

- **Restructuring (§8.4.4; §8.2.51 BA7).** A session may refactor code it works with beyond the
  explicit items in its plan, provided the per-push test selection passes (the push gate and CI's
  `ci`-marked legs). When refactoring, update the matching records in the same commit:
  - **Specified behaviour changes:** update the corresponding clause in `specification/`.
  - **Public symbol or case-schema break:** record it in `CHANGELOG.md`.
  - **Extension-interface break** (registration hooks, accepted record types, or callback
    signatures): record it in `CHANGELOG.md`; from `v1.0` onward, also bump `Registrar.API_VERSION`
    (§5.5) and `written_for` in `docs/guide/extensions.md` (keep the version at `0` before `v1.0`,
    RUL-7.07-3).
  - **Moved import edge:** update `modularity-layering.yaml`.
  - **PR note:** name the refactor in the pull request description.
  - **No-code plans:** if a work-package plan specifies no code changes, do not modify code.
- **File size (VER-134 (a); RUL-0.1151-2).** A `.py` file of `src/` holds at most 1,000 lines, and so
  does a `.ts` or `.tsx` file of `web/src/` or `web/plugins/`. The list `OVER` in
  `tests/tier1/architecture/test_file_sizes.py` holds three development tools over the limit. Never
  add a file to it or raise a count, and lower a file's count when the file shrinks.
- **Splitting a module (WP0.1151's plan, *How each split is made*).** Follow these steps when a
  module would pass the limit:
  - Make it a package of the same name, and move the file with `git mv` to its largest part.
  - Have `__init__.py` export every name that a file outside the package takes from it, private names
    included. A part imports its sibling parts directly and never the package, and the parts import
    each other in one direction.
  - Keep a long class's name, state, and every method that other code calls. Give the rest to parts,
    each a class that takes the state's holder, holds no state of its own, and is never a mixin.
  - Use `logging.getLogger(__package__)` in a part, so that the logger keeps its name.
  - Point each `monkeypatch` at the part that reads the name, because a patch on the package changes
    nothing and the test then passes without testing. Search `tests/` for a test that reads the
    module's source as a file, and have it read every part.
  - Run `uv run .claude/scripts/same_tree.py <ref> --moved <old file> <new folder>`, and name each
    difference that it lists in the commit body.
- **Splitting a TypeScript module (WP0.1151's plan, *How each TypeScript split is made*).** Follow
  these steps when a file of `web/` would pass the limit:
  - Make its parts files beside it, keep the file at its path with the function or class it is named
    after, and have each importer name the part that holds the name. No file re-exports one.
  - Leave a variable that is set again after its declaration with every function that sets it, because
    no module can set a variable that it imports.
  - Keep each statement that runs as its module loads, such as `store.subscribe(…)` or
    `window.addEventListener(…)`, in its place in the order in which modules load. In a part that
    another module imports earlier, it runs earlier. The compiler and Knip do not see this, and the
    script below names a moved statement but does not compare the order of files, so list the
    modules in the order that `web/src/main.tsx` loads them, before and after the split.
  - Share out one long function over a class that holds its variables, as `MapState` does in
    `web/plugins/views/map/state.ts`, and give each part that class as a parameter.
  - Run `node .claude/scripts/same_tree.mjs <ref> <old file>=<new file>,…`, with `--cut <function>`
    for a function that is shared out, and name each finding in the commit body.
  - Format with `npx biome check --write` and never with `--unsafe`, which renames a function `fit`
    to `it`.
- **Development tools (VER-134 (c)).** A tool that only this repository's tests, scripts, or
  documentation use goes in `src/nanopnp_dev/`, which is never installed. No module of
  `src/nanopnp/` imports or names it.
- **Typing.** Include `from __future__ import annotations` in every module, add type annotations to
  every function signature, and keep `mypy --strict` clean.
- **In-code prose (§8.4.2; §8.2.11 L4):**
  - Every module gets a one-line docstring.
  - Every public function, class, and method in `src/` (no leading underscore; dunder methods count
    as public) gets a docstring: a concise summary line, plus NumPy-style parameter descriptions
    only where the name and type are not self-explanatory, with no derivations or historical notes.
  - Do not write docstrings on tests or on private (`_`-prefixed) helpers.
  - Add comments only where the code itself cannot explain *why* something is done.
  - Keep requirement identifiers in in-scope test names and commit messages—not in prose—except for
    the structured rule metadata paired with user-facing messages below.
- **User-facing messages (RUL-p801-1, RUL-p801-2; WB-80, WB-81):**
  - Refusals, warnings, log messages, CLI help text, exit-code descriptions, and all workbench text
    must never include requirement, ruling, or finding identifiers or section numbers.
  - Attach the governing clause as metadata beside the text instead: via `rule=("NUM-21",)` on
    `InvalidValueError` (or a class-level `rule`), via `raise RuledValueError("…", rule=…)` inside
    Pydantic validators (collected by schema refusals), via `extra={"rule": ("NUM-16",)}` on log
    records, or in a code comment on the line constructing the message. VER-88 (e) verifies this.
  - Write messages in plain words (FR-35's NOTEs): a text built under `src/nanopnp/gui/` takes the
    voice of `.claude/skills/np-voice/SKILL.md`, and so does one that a module listed in
    `.claude/rules/gui-texts.md` builds for the page, where it is not raised and the command line
    does not show it. Any other follows ASD-STE100, even where the workbench shows it. Never
    interpolate raw `{…}`, `[…]`, or `!r` representations of lists, tuples, mappings, or quoted
    keys. Join list items in words and express constraints as short formulas such as `Value > 0.` or
    `0 < r ≤ R.`, while still naming the rule, actual value, case path, and remedy.
- **Units and spelling.** Use SI units internally and include unit suffixes in boundary parameter
  names (`radius_nm`, `bias_V`); never pass bare floats across interfaces. Use British spelling in
  prose and identifiers (`normalise`, `analyse`).
- **Standard library and formatting.** Use `pathlib.Path` rather than `os.path`. Use f-strings
  rather than `%` or `.format()` (exceptions: a single `%` formatting pass over a numeric array, as
  in `density/grid.py`'s `dx_text`, and lazy `logging` arguments).
- **Boundaries and logging.** Use Pydantic models at every serialisation boundary—never pass raw
  dicts across stage boundaries. Use `logging`, never `print()`, outside the CLI's own output. Never
  use `import *`.
- **Physical constants.** Cite the source (`knowledge/` file or specification section) for every
  physical constant and fitted coefficient in an adjacent comment.
- **Top-level imports.** Place all imports at the top of the module, with two exceptions imported
  inside the function that uses them (VER-72 (a) enforces this):
  - Heavy scientific packages (`ngsolve`, `netgen`, `numpy`, `scipy`, `meshio`, `h5py`, `pint`) so
    stage modules can be imported cheaply for introspection.
  - Optional-extra packages inside modules that must still import when the extra is absent (raise a
    clear refusal naming the missing extra when invoked). Modules reached only through `create()`,
    such as `structure/read.py`, should import their extra at the top.
