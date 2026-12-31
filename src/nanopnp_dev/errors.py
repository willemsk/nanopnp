"""Read the package's error classes and its raises from the source, for the error-base guard."""

from __future__ import annotations

import ast
import builtins
import re
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from nanopnp.core import errors as core_errors
from nanopnp_dev.modularity import Module, parse_package, source_place

BASE = (core_errors.__name__, core_errors.NanopnpError.__name__)

VALIDATORS: frozenset[str] = frozenset({"field_validator", "model_validator"})

BUILTIN_EXCEPTIONS: frozenset[str] = frozenset(
    name
    for name in dir(builtins)
    if isinstance(getattr(builtins, name), type)
    and issubclass(getattr(builtins, name), BaseException)
)

BUILTIN_BASES: dict[str, tuple[str, str]] = {
    f"{core_errors.__name__}:{core_errors.RuledValueError.__name__}": (
        "ValueError",
        "Pydantic turns a ValueError alone, raised in a validator, into a problem of the "
        "document, so a validator's refusal that carries its clauses must be one",
    ),
}
"""The classes on the base that may also descend from one built-in, keyed ``module:Class``, with
that built-in and why."""

EXIT_CONSTANTS: Mapping[str, int] = {
    name: value
    for name, value in vars(core_errors).items()
    if name.startswith("EXIT_") and isinstance(value, int)
}

_UNWALKABLE = (
    "the schema's author grew a mapping of blocks that the walk has no representative key "
    "for, which no case or caller gives"
)

_MODULE_ATTRIBUTE = (
    "a module's __getattr__ refuses an unknown attribute with AttributeError, which Python's "
    "attribute protocol (hasattr, getattr's default, import ... from) reads by its class"
)

_CALL_PROTOCOL = (
    "a model's method refused an argument of the wrong type or an unexpected keyword, which "
    "Python's call protocol reports as TypeError and which the case builder's catch of "
    "(TypeError, ValueError) reads by its class: a programmer's wrong call, no case value"
)

_UNWIRED_TERM = (
    "a term read what the assembler built its side or slot without, a programmer's broken wiring "
    "that no case or caller value reaches"
)

_LOOP_HELPER = (
    "a helper of check_loop, which raises into the model validator of PoreProfile, where "
    "Pydantic turns a ValueError into its ValidationError and lets any other class through, and "
    "into derive_region, which catches the ValueError into RegionGateError"
)

_ABSTRACT_METHOD = (
    "the unimplemented body of an abstract method of a private mixin, which each subclass "
    "overrides: a programmer's contract, no value is refused"
)

_MEASUREMENT = (
    "nanopnp_dev/modularity.py adds no import edge of its own (VER-61), so it cannot import the "
    "package's error classes and refuses a malformed record or argument with a built-in class"
)

_FRAMEWORK_ARGPARSE = (
    "argparse's type callables report a refused command-line value with ArgumentTypeError, "
    "which the parser turns into its usage error, exit 2, so the framework reads the class"
)

_UNREACHABLE = (
    "the unreachable end of a function whose loop always returns, which a type checker needs "
    "and no value reaches: a programmer's broken invariant"
)

_ONE_SHOT = (
    "a process object started twice is a programmer's wrong call of the object's protocol, "
    "which no case or caller value is refused for"
)

_VALIDATOR_HELPER = (
    "a helper of a validator of the module's document, where Pydantic turns a ValueError into its "
    "ValidationError and lets any other class through"
)

BUILTIN_RAISES: dict[str, str] = {
    "io/case/build.py:value: ValueError": "a charge edit its validator admitted sets none of its "
    "three kinds, a state no case can reach, so a programmer's broken invariant",
    "pipeline/registrar.py:_open: ValueError": "an extension that opens a door before it declares "
    "its interface version has made a wrong call in the order of the protocol, which no case or "
    "caller value is refused for, so a programmer's wrong call",
    "__init__.py:__getattr__: AttributeError": _MODULE_ATTRIBUTE,
    "structure/__init__.py:__getattr__: AttributeError": _MODULE_ATTRIBUTE,
    "plot/__init__.py:__getattr__: AttributeError": _MODULE_ATTRIBUTE,
    "geometry/profile.py:_check_no_repeats: ValueError": _LOOP_HELPER,
    "geometry/profile.py:_check_simple: ValueError": _LOOP_HELPER,
    "io/case_paths.py:_collect_leaves: NotImplementedError": _UNWALKABLE,
    "io/case_paths.py:_walk_fields: NotImplementedError": _UNWALKABLE,
    "io/keying.py:_walk: TypeError": "the schema's author marked a field keyed when set with no "
    "default, under a list or a mapping, or inside another marked field, which no case or caller "
    "gives",
    "io/manifest.py:build: ValueError": "a group of the manifest grew a field named stages, "
    "where the summaries of stages of one's own are filed, a programmer's clash that no case or "
    "caller value reaches",
    "io/manifest.py:merged: ValueError": "two stages of the pipeline record one manifest field, or "
    "two stages share a name, a programmer's clash that no case or caller value reaches",
    "physics/coupled.py:_hoop_of_test: RuntimeError": "the assembler closed the hoop slot of a "
    "geometry without a radial direction, a programmer's broken wiring that no case or caller "
    "value reaches",
    "physics/interface.py:_check_fixed_charge: TypeError": _CALL_PROTOCOL,
    "physics/interface.py:_reject_unknown: TypeError": _CALL_PROTOCOL,
    "physics/single_field.py:_refuse_concentrations: TypeError": _CALL_PROTOCOL,
    "charge/dielectric.py:chi: NotImplementedError": _ABSTRACT_METHOD,
    "charge/dielectric.py:chi_gradient: NotImplementedError": _ABSTRACT_METHOD,
    "charge/protonation/driver.py:_instance_annotations: AttributeError": "a replacement "
    "__getattr__ of PROPKA's Parameters refuses an unknown attribute with AttributeError, which "
    "Python's attribute protocol (hasattr, getattr's default) reads by its class",
    "post/forces.py:_density: RuntimeError": "a term was registered with no force density and "
    "the assembler asked it for one, a programmer's broken wiring that no case or caller "
    "value reaches",
    "nanopnp_dev/modularity.py:_rows: ValueError": _MEASUREMENT,
    "nanopnp_dev/modularity.py:accepted_relation: ValueError": _MEASUREMENT,
    "nanopnp_dev/modularity.py:_refuse_unplaced: ValueError": _MEASUREMENT,
    "nanopnp_dev/modularity.py:accepted_upward: ValueError": _MEASUREMENT,
    "nanopnp_dev/modularity.py:accepted_backend: ValueError": _MEASUREMENT,
    "nanopnp_dev/modularity.py:accepted_term_modules: ValueError": _MEASUREMENT,
    "io/case/solve.py:_names_are_names: ValueError": _VALIDATOR_HELPER,
    "validation/probe.py:_check_disjoint: ValueError": _VALIDATOR_HELPER,
    "nanopnp_dev/connections.py:hook: OSError": "the watch on connections refuses a call of "
    "Python's socket module, whose caller, in the standard library or a package above it, reads "
    "a connection that failed by this class",
    "nanopnp_dev/costs.py:<module>: SystemExit": "the cost-study script's exit through Python's "
    "process protocol, which reads the code main returns and a bare SystemExit's class",
    "nanopnp_dev/speedup.py:<module>: SystemExit": "the speed-up script's exit through Python's "
    "process protocol, which reads the code main returns and a bare SystemExit's class",
    "nanopnp_dev/paper.py:<module>: SystemExit": "the comparison script's exit through Python's "
    "process protocol, which reads the code main returns and a bare SystemExit's class",
    "physics/kernel.py:variables: RuntimeError": _UNWIRED_TERM,
    "physics/kernel.py:coefficients: RuntimeError": _UNWIRED_TERM,
    "physics/kernel.py:require_species: RuntimeError": _UNWIRED_TERM,
    "physics/kernel.py:require_field: RuntimeError": _UNWIRED_TERM,
    "*: ArgumentTypeError": _FRAMEWORK_ARGPARSE,
    "cli/common.py:_refuse: AssertionError": "ArgumentParser.error exits the process and returns "
    "no value, so the line after it is unreachable: a programmer's broken invariant",
    "cli/workbench.py:_size: AssertionError": _UNREACHABLE,
    "gui/web/numbers.py:size_text: AssertionError": _UNREACHABLE,
    "api/processes.py:start: RuntimeError": _ONE_SHOT,
    "api/solver.py:start: RuntimeError": _ONE_SHOT,
    "gui/workbench/selftest.py:_ready_address: RuntimeError": "the self-test's server printed no "
    "ready line in time, a failure of a process the self-test started, which its caller wraps "
    "into the payload's PayloadError and which no case or caller value reaches",
    "gui/run_model.py:_apply: TypeError": "an event of a variant the run model has no branch for, "
    "a programmer's broken wiring when a variant joins the RunEvent union, which no case or "
    "caller value reaches",
    "io/results.py:_unique: ValueError": _VALIDATOR_HELPER,
    "io/results.py:_relative: ValueError": _VALIDATOR_HELPER,
    "io/results.py:_check_group: ValueError": _VALIDATOR_HELPER,
    "gui/convergence.py:step: ValueError": "a Newton step reported before any rung, a "
    "programmer's wrong call order of the solve hook, which no case or caller value is refused "
    "for",
    "gui/workbench/console_worker.py:raised: KeyboardInterrupt": "the console's SIGINT handler "
    "raises Python's own interrupt into the user's source, which IPython, the plain prompt and "
    "the console's loop of sources read by its class, as they read Ctrl+C",
}
"""The raises of a class that is not the package's, keyed ``path:function: Class``, or
``*: Class`` for a framework's class raised anywhere, each with its reason."""

_EXIT_ONE = re.compile(r"^Exit 1: (.+)", re.MULTILINE | re.DOTALL)

Key = tuple[str, str]


@dataclass(frozen=True)
class ErrorClass:
    """One exception class of the package, read from its source.

    Parameters
    ----------
    bases
        Each direct base as ``module:Class`` for one of the package's, or a built-in class's name.
    exit_code
        The code its body declares or an ancestor of the package's declares; ``None`` if none.
    reason
        The words of its docstring's ``Exit 1:`` paragraph, if it has one.
    """

    module: str
    path: str
    line: int
    name: str
    bases: tuple[str, ...]
    exit_code: int | None
    reason: str | None

    @property
    def key(self) -> str:
        """Return ``module:Class``."""
        return f"{self.module}:{self.name}"


@dataclass(frozen=True)
class ErrorFinding:
    """One breach of the error base, at its file, line and class or function."""

    path: str
    line: int
    where: str
    what: str

    def __str__(self) -> str:
        """Return the finding as ``path:line: where: what``."""
        return f"{source_place(self.path)}:{self.line}: {self.where}: {self.what} (VER-88)"


@dataclass(frozen=True)
class RaiseFindings:
    """The raises that break the error base, and the rows of the table that name no raise."""

    violations: tuple[ErrorFinding, ...]
    stale: tuple[str, ...]


class _Index:
    """Name resolution over the parsed package: classes, functions and imports by module."""

    def __init__(self, modules: Iterable[Module]) -> None:
        self.modules = {module.name: module for module in modules}
        self.classes: dict[Key, ast.ClassDef] = {}
        self.functions: dict[str, dict[str, list[ast.FunctionDef | ast.AsyncFunctionDef]]] = {}
        self.imports: dict[str, dict[str, tuple[str, str | None]]] = {}
        by_name: dict[str, list[Key]] = {}
        for name, module in self.modules.items():
            functions: dict[str, list[ast.FunctionDef | ast.AsyncFunctionDef]] = {}
            imports: dict[str, tuple[str, str | None]] = {}
            for node in ast.walk(module.tree):
                if isinstance(node, ast.ClassDef):
                    self.classes.setdefault((name, node.name), node)
                    by_name.setdefault(node.name, []).append((name, node.name))
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    functions.setdefault(node.name, []).append(node)
                elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                    for alias in node.names:
                        imports[alias.asname or alias.name] = (node.module, alias.name)
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.asname:
                            imports[alias.asname] = (alias.name, None)
            self.functions[name] = functions
            self.imports[name] = imports
        self.unique = {name: keys[0] for name, keys in by_name.items() if len(keys) == 1}

    def _follow(self, module: str, name: str, depth: int = 0) -> Key | None:
        if (module, name) in self.classes:
            return (module, name)
        target = self.imports.get(module, {}).get(name)
        if target is None or depth > 8:
            return None
        source, attribute = target
        if attribute is None:
            return None
        if source in self.modules:
            return self._follow(source, attribute, depth + 1)
        child = f"{source}.{attribute}"
        return (child, "") if child in self.modules else None

    def resolve(self, node: ast.expr, module: str) -> Key | str | None:
        """Return the class ``node`` names: the package's as a key, a built-in's as its name."""
        if isinstance(node, ast.Name):
            found = self._follow(module, node.id)
            if found is not None and found[1]:
                return found
            if node.id in self.imports.get(module, {}):
                return None
            if node.id in BUILTIN_EXCEPTIONS:
                return node.id
            return self.unique.get(node.id)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
            target = self.imports.get(module, {}).get(node.value.id)
            if target is not None:
                source = target[0] if target[1] is None else f"{target[0]}.{target[1]}"
                if source in self.modules:
                    found = self._follow(source, node.attr)
                    if found is not None and found[1]:
                        return found
            if node.value.id == "builtins" and node.attr in BUILTIN_EXCEPTIONS:
                return node.attr
        return None

    def function(
        self, node: ast.expr, module: str, depth: int = 0
    ) -> tuple[str, ast.FunctionDef | ast.AsyncFunctionDef] | None:
        """Return the package's function a call's target names, with its module."""
        if isinstance(node, ast.Name):
            local = self.functions.get(module, {}).get(node.id)
            if local:
                return module, local[0]
            target = self.imports.get(module, {}).get(node.id)
            if target is not None and target[1] is not None and depth <= 8:
                # A package may export a function that one of its parts defines.
                return self.function(ast.Name(target[1]), target[0], depth + 1)
            return None
        if isinstance(node, ast.Attribute):
            if isinstance(node.value, ast.Name):
                target = self.imports.get(module, {}).get(node.value.id)
                if target is not None:
                    source = target[0] if target[1] is None else f"{target[0]}.{target[1]}"
                    found = self.function(ast.Name(node.attr), source)
                    if found:
                        return found
            local = self.functions.get(module, {}).get(node.attr)
            if local:
                return module, local[0]
        return None


@cache
def _index(root: Path | None, sources: tuple[tuple[str, str], ...], tools: bool) -> _Index:
    return _Index(parse_package(root, dict(sources), tools=tools))


def _index_of(root: Path | None, sources: Mapping[str, str] | None, tools: bool) -> _Index:
    return _index(root, tuple(sorted((sources or {}).items())), tools)


def _declared_code(node: ast.ClassDef, index: _Index, module: str) -> int | None:
    for statement in node.body:
        target: ast.expr | None = None
        value: ast.expr | None = None
        if isinstance(statement, ast.Assign) and len(statement.targets) == 1:
            target, value = statement.targets[0], statement.value
        elif isinstance(statement, ast.AnnAssign):
            target, value = statement.target, statement.value
        if not (isinstance(target, ast.Name) and target.id == "exit_code") or value is None:
            continue
        if isinstance(value, ast.Constant) and isinstance(value.value, int):
            return value.value
        name = value.attr if isinstance(value, ast.Attribute) else getattr(value, "id", None)
        if isinstance(name, str) and name in EXIT_CONSTANTS:
            return EXIT_CONSTANTS[name]
    return None


def _reason(node: ast.ClassDef) -> str | None:
    found = _EXIT_ONE.search(ast.get_docstring(node) or "")
    return " ".join(found.group(1).split()) if found else None


def error_classes(
    root: Path | None = None, sources: Mapping[str, str] | None = None, *, tools: bool = False
) -> tuple[ErrorClass, ...]:
    """Return every exception class of the package under ``root``, its exit code resolved.

    Parameters
    ----------
    sources
        ``{relative path: text}`` substituted for, or added to, the files on disk.
    tools
        Whether to read the development tools too, as ``modularity.parse_package`` does.
    """
    index = _index_of(root, sources, tools)
    bases: dict[Key, tuple[Key | str | None, ...]] = {
        key: tuple(index.resolve(base, key[0]) for base in node.bases)
        for key, node in index.classes.items()
    }
    errors: set[Key] = set()
    grew = True
    while grew:
        grew = False
        for key, resolved in bases.items():
            if key in errors:
                continue
            if any(
                (isinstance(base, str) and base in BUILTIN_EXCEPTIONS) or base in errors
                for base in resolved
            ):
                errors.add(key)
                grew = True

    codes: dict[Key, int | None] = {}

    def code_of(key: Key, seen: frozenset[Key] = frozenset()) -> int | None:
        if key in codes:
            return codes[key]
        code = _declared_code(index.classes[key], index, key[0])
        for base in bases[key]:
            if code is not None:
                break
            if isinstance(base, tuple) and base in errors and base not in seen:
                code = code_of(base, seen | {key})
        codes[key] = code
        return code

    found = []
    for key in sorted(errors, key=lambda k: (index.modules[k[0]].path, index.classes[k].lineno)):
        node = index.classes[key]
        found.append(
            ErrorClass(
                module=key[0],
                path=index.modules[key[0]].path,
                line=node.lineno,
                name=key[1],
                bases=tuple(
                    f"{base[0]}:{base[1]}" if isinstance(base, tuple) else str(base)
                    for base in bases[key]
                    if base is not None
                ),
                exit_code=code_of(key),
                reason=_reason(node),
            )
        )
    return tuple(found)


def gate_classes(
    root: Path | None = None, sources: Mapping[str, str] | None = None, *, tools: bool = False
) -> frozenset[str]:
    """Return the names of the package's exception classes whose exit code is the gate's."""
    return frozenset(
        error.name
        for error in error_classes(root, sources, tools=tools)
        if error.exit_code == core_errors.EXIT_GATE
    )


def class_findings(
    root: Path | None = None, sources: Mapping[str, str] | None = None, *, tools: bool = False
) -> tuple[ErrorFinding, ...]:
    """Return each class off the base, on a built-in class, with no exit code or no reason."""
    classes = error_classes(root, sources, tools=tools)
    by_key = {error.key: error for error in classes}
    base = f"{BASE[0]}:{BASE[1]}"
    found: list[ErrorFinding] = []

    def descends(error: ErrorClass, seen: frozenset[str] = frozenset()) -> bool:
        return any(
            parent == base
            or (
                parent in by_key
                and parent not in seen
                and descends(by_key[parent], seen | {parent})
            )
            for parent in error.bases
        )

    for error in classes:
        if error.key == base:
            continue

        def finding(what: str, error: ErrorClass = error) -> ErrorFinding:
            return ErrorFinding(error.path, error.line, f"class {error.name}", what)

        for parent in error.bases:
            allowed = BUILTIN_BASES.get(error.key, ("", ""))[0]
            if parent in BUILTIN_EXCEPTIONS and parent != allowed:
                found.append(finding(f"descends from the built-in {parent}"))
        if not descends(error):
            found.append(finding(f"does not descend from {BASE[1]}"))
        if error.exit_code is None:
            found.append(finding("resolves no exit code"))
        elif error.exit_code == core_errors.EXIT_UNEXPECTED and not error.reason:
            found.append(finding("exits 1 with no 'Exit 1:' paragraph"))
    return tuple(found)


@dataclass(frozen=True)
class _Raise:
    module: str
    path: str
    node: ast.Raise
    function: str
    validator: bool


def _decorator_name(node: ast.expr) -> str | None:
    if isinstance(node, ast.Call):
        node = node.func
    if isinstance(node, ast.Attribute):
        return node.attr
    return node.id if isinstance(node, ast.Name) else None


def _place(finding: ErrorFinding) -> tuple[str, int]:
    return finding.path, finding.line


@dataclass(frozen=True)
class _Site:
    module: str
    path: str
    node: ast.AST
    function: str
    validator: bool
    owner: str | None


def _walk(index: _Index) -> Iterator[_Site]:
    for name, module in sorted(index.modules.items(), key=lambda item: item[1].path):
        stack: list[tuple[ast.AST, str, bool, str | None]] = [
            (module.tree, "<module>", False, None)
        ]
        while stack:
            node, function, validator, owner = stack.pop()
            yield _Site(name, module.path, node, function, validator, owner)
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    is_validator = any(
                        _decorator_name(decorator) in VALIDATORS
                        for decorator in child.decorator_list
                    )
                    method_of = owner if isinstance(node, ast.ClassDef) else None
                    stack.append((child, child.name, is_validator, method_of))
                elif isinstance(child, ast.ClassDef):
                    stack.append((child, function, validator, child.name))
                else:
                    stack.append((child, function, validator, owner))


def _raises(index: _Index) -> Iterator[_Raise]:
    for site in _walk(index):
        if isinstance(site.node, ast.Raise):
            yield _Raise(site.module, site.path, site.node, site.function, site.validator)


def _returns_error(index: _Index, errors: set[Key], module: str, call: ast.Call) -> bool | None:
    target = index.function(call.func, module)
    if target is None:
        return None
    source, function = target
    if function.returns is None:
        return False
    resolved = index.resolve(function.returns, source)
    return isinstance(resolved, tuple) and resolved in errors


def _class_name(node: ast.expr) -> str:
    return node.attr if isinstance(node, ast.Attribute) else ast.unparse(node)


def raise_findings(
    root: Path | None = None,
    sources: Mapping[str, str] | None = None,
    *,
    listed: Mapping[str, str] | None = None,
    tools: bool = False,
) -> RaiseFindings:
    """Return each raise that names no class of the package's and is not listed, and stale rows.

    A raise passes where it names one of the package's error classes, re-raises, calls a
    function annotated to return one, raises ``ValueError`` in a Pydantic validator, or is a
    row of ``listed`` (``BUILTIN_RAISES`` where it is not given).
    """
    table = BUILTIN_RAISES if listed is None else listed
    index = _index_of(root, sources, tools)
    errors = {(error.module, error.name) for error in error_classes(root, sources, tools=tools)}
    found: list[ErrorFinding] = []
    matched: set[str] = set()
    for site in _raises(index):
        exc = site.node.exc
        if exc is None:
            continue
        call = exc if isinstance(exc, ast.Call) else None
        target = call.func if call is not None else exc
        resolved = index.resolve(target, site.module)
        if isinstance(resolved, tuple) and resolved in errors:
            continue
        if call is None and resolved is None:
            continue
        returns = None
        if call is not None and resolved is None:
            returns = _returns_error(index, errors, site.module, call)
            if returns:
                continue
        name = resolved if isinstance(resolved, str) else _class_name(target)
        if site.validator and name == "ValueError":
            continue
        row = f"{site.path}:{site.function}: {name}"
        if row in table or f"*: {name}" in table:
            matched.add(row if row in table else f"*: {name}")
            continue
        if returns is False:
            what = f"raises what {name} returns, annotated as no error class of the package"
        else:
            what = f"raises {name}, no error class of the package, and BUILTIN_RAISES lists none"
        found.append(ErrorFinding(site.path, site.node.lineno, site.function, what))
    stale = tuple(sorted(set(table) - matched))
    return RaiseFindings(tuple(sorted(found, key=_place)), stale)


def _leaf_pattern(paths: Iterable[str]) -> re.Pattern[str]:
    named: set[str] = set()
    for path in paths:
        components = path.split(".")
        # A block below the top names a field as a leaf does; a top-level word is prose.
        named.update(
            ".".join(components[:depth])
            for depth in range(2, len(components) + 1)
            if not components[depth - 1].isdigit()
        )
    parts = sorted(named, key=len, reverse=True)
    alternatives = (re.escape(path).replace(r"\.0\.", r"(?:\.\d+|\[\d+\])?\.") for path in parts)
    return re.compile(rf"(?<![\w.])({'|'.join(alternatives)})(?![\w])")


def _literal_text(call: ast.Call) -> str:
    texts: list[str] = []
    for argument in call.args:
        texts.extend(
            node.value
            for node in ast.walk(argument)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
        )
    return "".join(texts)


def case_path_findings(
    paths: Iterable[str],
    root: Path | None = None,
    sources: Mapping[str, str] | None = None,
    *,
    tools: bool = False,
) -> tuple[ErrorFinding, ...]:
    """Return each raise of the package's class whose literal text names a case path it omits.

    Parameters
    ----------
    paths
        The case schema's leaves, as ``nanopnp.io.case_paths.case_fields`` gives them; each
        block that holds one, below the top level, is a path too.
    """
    pattern = _leaf_pattern(paths)
    index = _index_of(root, sources, tools)
    errors = {(error.module, error.name) for error in error_classes(root, sources, tools=tools)}
    found: list[ErrorFinding] = []
    for site in _raises(index):
        call = site.node.exc
        if not isinstance(call, ast.Call):
            continue
        resolved = index.resolve(call.func, site.module)
        if not (isinstance(resolved, tuple) and resolved in errors):
            continue
        named = pattern.search(_literal_text(call))
        if named is None:
            continue
        if any(keyword.arg in ("case_paths", None) for keyword in call.keywords):
            continue
        what = f"names the case path {named.group(1)} and passes no case_paths"
        found.append(ErrorFinding(site.path, site.node.lineno, site.function, what))
    return tuple(sorted(found, key=_place))


_REFUSE_FRAGMENT = (
    "each raise passes refuse() the middle of a sentence, which refuse() opens with the "
    "expression and closes with its full stop, so the fragment has neither"
)

_PAYLOAD_NAME = (
    "the first argument is the name of the payload, which its template puts in a sentence"
)

_SOURCE = "a term's source lists the clauses it comes from, which no screen shows"

_QUESTION = "a sentence of the question before a deletion, as the page's own dialog says it"

STYLE_EXEMPT: dict[str, str] = {
    "gui/workbench/background.py:<module>: semicolon": "a line of Python that is run, no message",
    "gui/web/fields.py:<module>: code": "a pattern that takes the identifiers out of a message",
    "gui/web/fields.py:<module>: semicolon": "a pattern of the brackets round the identifiers",
    "gui/web/glossary.py:<module>: code": _SOURCE,
    "gui/web/glossary.py:<module>: semicolon": _SOURCE,
    "gui/workbench/server.py:with_cookie: semicolon": "an HTTP header, parted by semicolons",
    "gui/web/study/sweeps.py:_unread_words: repr": "the library's own words, found to be taken out",
    "gui/workbench/suites/assistant.py:_question: possessive": _QUESTION,
    "gui/workbench/suites/assistant.py:_stays: possessive": _QUESTION,
    "gui/workbench/selftest.py:_exercise_mesh: capital": _PAYLOAD_NAME,
    "gui/workbench/selftest.py:_exercise_mesh: stop": _PAYLOAD_NAME,
    "io/expressions.py:_admit: capital": _REFUSE_FRAGMENT,
    "io/expressions.py:_admit: stop": _REFUSE_FRAGMENT,
}
"""The texts that must break a counted rule of the style, keyed ``path:function: rule``, each with
its reason."""

STYLE_RULES: tuple[str, ...] = ("length", "semicolon", "modal", "capital", "stop", "code")

FRAGMENT_RULES: frozenset[str] = frozenset({"semicolon", "modal", "code"})
"""The rules a keyword fragment of a gate error holds: it stands mid-sentence in a template."""

FRAGMENT_KEYWORDS: frozenset[str] = frozenset(
    {"criterion", "measured", "threshold", "where", "gate", "quantity", "detail", "location"}
)
"""The keyword arguments of the package's error classes whose texts are fragments of a template."""

FORM_SENTENCES: frozenset[str] = frozenset(
    {"help", "held", "empty", "confirm", "aside", "refusal", "tip"}
)
"""The keyword arguments whose texts the workbench shows as sentences; ``FormNote`` adds its
``lines``."""

FORM_NAMES: frozenset[str] = frozenset({"label", "title"})
"""The keyword arguments whose texts the workbench shows as names, which hold ``NAME_RULES``."""

LITERAL_RULES: frozenset[str] = frozenset({"semicolon", "modal", "code", "possessive"})
"""The rules every other literal text of two words or more under ``gui/`` holds, whichever way it
reaches a form: through a constant, a variable or a position. One that ends as a sentence holds
``length`` too, and any other, which may be a name, ``clause``."""

NAME_RULES: frozenset[str] = frozenset({"semicolon", "modal", "code", "possessive", "clause"})
"""The rules a name holds: a noun phrase, neither a clause nor named by its owner."""

WORD_RULES: frozenset[str] = frozenset({"code"})
"""The rule a form's text of one word, or a formatted value alone, holds."""

MAX_WORDS = 25

_LOG_CALLS: frozenset[str] = frozenset({"warning", "error", "exception", "critical"})

_CLI_KEYWORDS: frozenset[str] = frozenset({"help", "description"})

_PRINTF = re.compile(r"%(?:\([^)]*\))?[-#0+]*\d*(?:\.\d+)?[sdirfgeEGxX]")

_SENTENCE_END = re.compile(r"(?<=[.?!])\s+")

_MODAL = re.compile(r"\b(may|might|should|shall|could|would)\b", re.IGNORECASE)

_CODE = re.compile(
    r"\b(?:FR|QR|CON|PHY|NUM|VER|VAL|IF|WB|ADR|RSK|OPN|REV|RUL|MOD)-[Pp]?\d+"
    r"|\b[Ss]ection \d|§|\bWP\d+(?:\.\d+)? D\d+\b|\(D\d+\)"
)

_POSSESSIVE = re.compile(r"\s*(Its|Their)\b")

_CLAUSE = re.compile(r"\s*(What|How|Where|Why|Which)\s")

_NAME_MARKS = frozenset("._/-`0123456789")

_FORMATTED = "{}"


def _text_of(node: ast.expr) -> str | None:
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else None
    if isinstance(node, ast.JoinedStr):
        parts = []
        for value in node.values:
            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                parts.append(value.value)
            else:
                parts.append(_FORMATTED)
        return "".join(parts)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = _text_of(node.left), _text_of(node.right)
        return None if left is None or right is None else left + right
    return None


def _argument(call: ast.Call, position: int) -> ast.expr | None:
    if len(call.args) <= position or isinstance(call.args[position], ast.Starred):
        return None
    return call.args[position]


def _call_name(call: ast.Call) -> str | None:
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return call.func.id if isinstance(call.func, ast.Name) else None


def _is_super_init(call: ast.Call) -> bool:
    func = call.func
    return (
        isinstance(func, ast.Attribute)
        and func.attr == "__init__"
        and isinstance(func.value, ast.Call)
        and isinstance(func.value.func, ast.Name)
        and func.value.func.id == "super"
    )


def _raise_text(
    index: _Index, site: _Site, call: ast.Call, listed: Mapping[str, str]
) -> ast.expr | None:
    resolved = index.resolve(call.func, site.module)
    name = resolved if isinstance(resolved, str) else _class_name(call.func)
    if f"{site.path}:{site.function}: {name}" in listed:
        return None
    return _argument(call, 0)


def _call_text(site: _Site, call: ast.Call, errors: set[Key]) -> ast.expr | None:
    name = _call_name(call)
    if _is_super_init(call):
        template = site.function == "__init__" and (site.module, site.owner or "") in errors
        return _argument(call, 0) if template else None
    if name in _LOG_CALLS:
        return _argument(call, 0)
    if name == "warn" and isinstance(call.func, ast.Attribute):
        owner = call.func.value
        return (
            _argument(call, 0) if isinstance(owner, ast.Name) and owner.id == "warnings" else None
        )
    return _argument(call, 1) if name == "_refuse" else None


def _meanings(node: ast.Assign | ast.AnnAssign) -> list[ast.expr]:
    targets = node.targets if isinstance(node, ast.Assign) else [node.target]
    named = any(isinstance(t, ast.Name) and t.id == "EXIT_MEANINGS" for t in targets)
    return list(node.value.values) if (named and isinstance(node.value, ast.Dict)) else []


def _fragments(index: _Index, site: _Site, call: ast.Call, errors: set[Key]) -> list[ast.expr]:
    resolved = index.resolve(call.func, site.module)
    if not (isinstance(resolved, tuple) and resolved in errors):
        return []
    return [k.value for k in call.keywords if k.arg in FRAGMENT_KEYWORDS]


def _branches(node: ast.expr) -> Iterator[ast.expr]:
    if isinstance(node, ast.IfExp):
        yield from _branches(node.body)
        yield from _branches(node.orelse)
    elif isinstance(node, ast.BoolOp):
        for value in node.values:
            yield from _branches(value)
    elif isinstance(node, (ast.List, ast.Tuple)):
        for element in node.elts:
            yield from _branches(element)
    elif isinstance(node, ast.Starred):
        yield from _branches(node.value)
    elif isinstance(node, (ast.ListComp, ast.GeneratorExp)):
        yield from _branches(node.elt)
    elif isinstance(node, ast.BinOp) and _text_of(node) is None:
        for side in (node.left, node.right):
            if _text_of(side) is None:
                yield from _branches(side)
    else:
        yield node


def _form_texts(call: ast.Call) -> Iterator[tuple[ast.expr, frozenset[str]]]:
    for keyword in call.keywords:
        if keyword.arg in FORM_NAMES:
            rules = NAME_RULES
        elif keyword.arg in FORM_SENTENCES or (
            keyword.arg == "lines" and _call_name(call) == "FormNote"
        ):
            rules = frozenset(STYLE_RULES)
        else:
            continue
        for node in _branches(keyword.value):
            text = _text_of(node)
            if text is not None:
                yield node, rules if len(text.split()) > 1 else WORD_RULES


def _literal_rules(text: str) -> frozenset[str]:
    if len(text.split()) < 2:
        return frozenset()
    sentence = text.rstrip().endswith((".", "?", "!"))
    return LITERAL_RULES | {"length" if sentence else "clause"}


def _texts(
    index: _Index, errors: set[Key], listed: Mapping[str, str]
) -> Iterator[tuple[_Site, ast.expr, frozenset[str]]]:
    # A node is walked before its parts, so a part read with its whole, and a docstring, is passed
    # over by its identity.
    read: set[int] = set()
    for placed in _placed_texts(index, errors, listed):
        read.update(id(part) for part in ast.walk(placed[1]))
        yield placed
    for site in _walk(index):
        node = site.node
        if not site.path.startswith("gui/"):
            continue
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            read.add(id(node.value))
        elif isinstance(node, (ast.JoinedStr, ast.Constant)) and id(node) not in read:
            if isinstance(node, ast.JoinedStr):
                read.update(id(part) for part in node.values)
            rules = _literal_rules(_text_of(node) or "")
            if rules:
                yield site, node, rules


def _placed_texts(
    index: _Index, errors: set[Key], listed: Mapping[str, str]
) -> Iterator[tuple[_Site, ast.expr, frozenset[str]]]:
    every = frozenset(STYLE_RULES)
    for site in _walk(index):
        node = site.node
        found: list[ast.expr | None] = []
        fragments: list[ast.expr] = []
        if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call):
            found.append(_raise_text(index, site, node.exc, listed))
        elif isinstance(node, ast.Call):
            found.append(_call_text(site, node, errors))
            fragments = _fragments(index, site, node, errors)
            if site.path.startswith("cli/"):
                found.extend(k.value for k in node.keywords if k.arg in _CLI_KEYWORDS)
            if site.path.startswith("gui/"):
                yield from ((site, text, rules) for text, rules in _form_texts(node))
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            found.extend(_meanings(node))
        yield from ((site, argument, every) for argument in found if argument is not None)
        yield from ((site, fragment, FRAGMENT_RULES) for fragment in fragments)


def _quoted(node: ast.expr) -> Iterator[tuple[str, str]]:
    for part in ast.walk(node):
        if isinstance(part, ast.FormattedValue) and part.conversion == ord("r"):
            yield "repr", f"quotes {ast.unparse(part.value)} as Python writes it"


def _style_breaks(text: str) -> Iterator[tuple[str, str]]:
    text = _PRINTF.sub(_FORMATTED, text).replace("%%", "%")
    sentences = [
        sentence
        for line in text.split("\n")
        for sentence in _SENTENCE_END.split(line.strip())
        if sentence
    ]
    for sentence in sentences:
        count = len(sentence.split())
        if count > MAX_WORDS:
            yield "length", f"a sentence of {count} words, over {MAX_WORDS}: {sentence[:60]!r}"
    if ";" in text:
        yield "semicolon", "a semicolon chains two clauses"
    for word in sorted({found.lower() for found in _MODAL.findall(text)}):
        yield "modal", f"the modal verb {word!r}"
    words = text.split()
    if words:
        first, last = words[0], words[-1]
        if not (
            first[0].isupper()
            or _FORMATTED in first
            or "nanopnp" in first
            or _NAME_MARKS & set(first)
        ):
            yield "capital", f"starts with the lower-case word {first!r}"
        if not (text.rstrip().endswith(".") or _FORMATTED in last):
            yield "stop", f"ends without a full stop, on {last!r}"
    for rule, pattern in (("possessive", _POSSESSIVE), ("clause", _CLAUSE)):
        opening = pattern.match(text)
        if opening:
            yield rule, f"opens with {opening.group(1)!r}, which no name does"
    for found in _CODE.finditer(text):
        yield "code", f"{found.group(0)!r} names a clause a user does not know"


def text_findings(
    root: Path | None = None,
    sources: Mapping[str, str] | None = None,
    *,
    exempt: Mapping[str, str] | None = None,
    listed: Mapping[str, str] | None = None,
    tools: bool = False,
) -> RaiseFindings:
    """Return each message text that breaks a counted rule of the plain style, and stale rows.

    A text is read at a raise, an error class's template, a parser's ``error``, ``_refuse``, a
    logged warning or error, ``warnings.warn``, a ``help=`` or ``description=`` of ``cli/`` and
    ``EXIT_MEANINGS``, where it is a string, an f-string or a ``+`` of them; a formatted value
    counts as one word. A keyword of ``FRAGMENT_KEYWORDS`` passed to one of the package's error
    classes is a fragment of its template and holds ``FRAGMENT_RULES`` alone. A break passes
    where ``exempt`` (``STYLE_EXEMPT`` where it is not given) lists it as ``path:function: rule``.
    A raise that ``listed`` names (``BUILTIN_RAISES`` where it is not given) is not read. Under
    ``gui/``, a keyword of ``FORM_SENTENCES`` and a note's ``lines`` are sentences, one of
    ``FORM_NAMES`` holds ``NAME_RULES``, and a text of one word there ``WORD_RULES`` alone; each
    text of a list and of a conditional is read. Every other literal text of two words or more
    there, outside a docstring, holds ``LITERAL_RULES``, so that one that reaches a form through a
    constant, a variable or a position is read too, and no text there quotes a value with ``!r``.
    """
    table = STYLE_EXEMPT if exempt is None else exempt
    index = _index_of(root, sources, tools)
    errors = {(error.module, error.name) for error in error_classes(root, sources, tools=tools)}
    found: list[ErrorFinding] = []
    matched: set[str] = set()
    skipped = BUILTIN_RAISES if listed is None else listed
    for site, node, held in _texts(index, errors, skipped):
        text = _text_of(node)
        if text is None:
            continue
        if site.path.startswith("gui/"):
            held |= {"repr"}
        for rule, detail in (*_style_breaks(text), *_quoted(node)):
            if rule not in held:
                continue
            row = f"{site.path}:{site.function}: {rule}"
            if row in table:
                matched.add(row)
                continue
            found.append(ErrorFinding(site.path, node.lineno, site.function, f"{rule}: {detail}"))
    stale = tuple(sorted(set(table) - matched))
    return RaiseFindings(tuple(sorted(found, key=_place)), stale)
