"""Check that changed Python files differ from a git ref only in prose (§8.2.11 L5).

Usage: ``uv run .claude/scripts/same_tree.py <ref> [paths...]``, or
``uv run .claude/scripts/same_tree.py <ref> --moved <old file> <new folder>`` for a module split
into a package.

Every changed ``.py`` file is compared with its version at ``<ref>``. The syntax trees, after
deleting every bare string statement, ``pass`` and bare ``...``, must be equal, and the multiset
of directive comments must be unchanged. A module that reads ``__doc__`` keeps its first line. A
deleted, added or unparsable file fails. Exit status is 1 on any difference, with the file named
on standard output.

With ``--moved``, every statement of the old file at ``<ref>`` is looked for in the ``.py`` files
of the new folder, and each one missing, new, held twice or different is printed with its text or
its difference, then a count. Docstrings, comments, ``__all__`` and the order of the statements are
not compared. An import is compared only by what it binds: a name that a part takes from elsewhere
than the old file did is printed too. Exit status is 1 on any finding.
"""

from __future__ import annotations

import ast
import difflib
import io
import re
import subprocess
import sys
import tokenize
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

_DIRECTIVE = re.compile(r"#\s*(type:|noqa|pragma|fmt:|mypy:|ruff:)|^#!|coding[:=]")


def is_directive(comment: str) -> bool:
    """Return whether a comment token is a directive: a tool marker, a shebang or a coding line."""
    return _DIRECTIVE.search(comment) is not None


class _Strip(ast.NodeTransformer):
    def _body(self, nodes: list[ast.stmt]) -> list[ast.stmt]:
        kept: list[ast.stmt] = []
        for node in nodes:
            if isinstance(node, ast.Pass):
                continue
            if (
                isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Constant)
                and (isinstance(node.value.value, str) or node.value.value is Ellipsis)
            ):
                continue
            kept.append(node)
        return kept

    def generic_visit(self, node: ast.AST) -> ast.AST:
        super().generic_visit(node)
        for field in ("body", "orelse", "finalbody"):
            nodes = getattr(node, field, None)
            if isinstance(nodes, list) and nodes and isinstance(nodes[0], ast.stmt):
                setattr(node, field, self._body(nodes))
        return node


def normalised_tree(source: str) -> str:
    """Return the dump of ``source``'s syntax tree with docstrings, ``pass`` and ``...`` removed."""
    return ast.dump(_Strip().visit(ast.parse(source)), include_attributes=False)


def directives(source: str) -> Counter[str]:
    """Return the multiset of directive comments of ``source``."""
    found: Counter[str] = Counter()
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT and is_directive(token.string):
            found[token.string.strip()] += 1
    return found


def _summary(tree: ast.Module) -> str:
    return (ast.get_docstring(tree) or "").split("\n", 1)[0]


def _reads_doc(tree: ast.Module) -> bool:
    return any(isinstance(node, ast.Name) and node.id == "__doc__" for node in ast.walk(tree))


def differences(before: str | None, after: str | None) -> str | None:
    """Return why two versions of a file differ beyond prose, or ``None``."""
    if before is None or after is None:
        return "file added" if before is None else "file deleted"
    try:
        old, new = ast.parse(before), ast.parse(after)
        if normalised_tree(before) != normalised_tree(after):
            return "syntax tree changed"
        if directives(before) != directives(after):
            return "directive comments changed"
    except (SyntaxError, tokenize.TokenError):
        return "does not parse"
    # A module that reads its own __doc__ runs its summary line, as an argparse description.
    if (_reads_doc(old) or _reads_doc(new)) and _summary(old) != _summary(new):
        return "module docstring's first line changed, and the module reads __doc__"
    return None


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout


def check(root: Path, ref: str, paths: list[str] | None = None) -> dict[str, str]:
    """Return ``{file: reason}`` for every changed ``.py`` file that is not prose-only."""
    spec = ["--", *paths] if paths else []
    changed = _git(root, "diff", "--name-only", "--no-renames", ref, *spec).split("\n")
    changed += _git(root, "ls-files", "--others", "--exclude-standard", *spec).split("\n")
    failures: dict[str, str] = {}
    for name in sorted({n for n in changed if n.endswith(".py")}):
        shown = subprocess.run(
            ["git", "show", f"{ref}:{name}"],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        before = shown.stdout if shown.returncode == 0 else None
        path = root / name
        after = path.read_text(encoding="utf-8") if path.exists() else None
        reason = differences(before, after)
        if reason:
            failures[name] = reason
    return failures


_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


@dataclass(frozen=True)
class Held:
    """One statement of a module, or one method of a class, with the file that holds it.

    Parameters
    ----------
    name
        What it defines (``f``, ``A.f`` or ``A, B``), or its first line where it defines nothing.
    bare
        ``name`` without the class, by which a method is looked for in another class.
    text
        Its source without prose, written out from the syntax tree.
    """

    name: str
    bare: str
    text: str
    file: str


def _classes(tree: ast.Module) -> list[ast.ClassDef]:
    return [node for node in tree.body if isinstance(node, ast.ClassDef)]


def _methods(node: ast.ClassDef) -> set[str]:
    return {method.name for method in node.body if isinstance(method, _FUNCTIONS)}


def _names(node: ast.AST | None, classes: set[str]) -> bool:
    within = ast.walk(node) if node else ()
    return any(isinstance(n, ast.Name) and n.id in classes for n in within)


def _on_self(node: ast.expr) -> str | None:
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return node.attr if node.value.id == "self" else None
    return None


def part_attributes(
    trees: list[ast.Module], old: ast.Module
) -> tuple[set[str], set[str], set[str]]:
    """Return the classes a split adds, those with the cut-up ones, and how ``self`` reaches them.

    An attribute that the old module already used is none, so that no change of it is passed over.
    """
    before = {node.name: _methods(node) for node in _classes(old)}
    present = [node for tree in trees for node in _classes(tree)]
    parts = {node.name for node in present} - before.keys()
    # A part also reaches the class that was cut up, which keeps its name and holds the state. One
    # that names a part and lost no method, as a form that takes a part, was only moved.
    known = parts | {n.name for n in present if before.get(n.name, set()) - _methods(n)}
    found: set[str] = set()
    for owner in (node for node in present if node.name in known):
        inside = list(ast.walk(owner))
        typed = {n.arg for n in inside if isinstance(n, ast.arg) and _names(n.annotation, known)}
        for node in inside:
            if isinstance(node, ast.AnnAssign) and _names(node.annotation, known):
                target = node.target
                found |= {target.id if isinstance(target, ast.Name) else _on_self(target) or ""}
            elif isinstance(node, ast.Assign):
                value = node.value
                made = isinstance(value, ast.Call) and _names(value.func, known)
                if made or (isinstance(value, ast.Name) and value.id in typed):
                    found |= {_on_self(target) or "" for target in node.targets}
    used = {named for n in ast.walk(old) if isinstance(n, ast.expr) and (named := _on_self(n))}
    return parts, known, found - used - {""}


class _AsOne(ast.NodeTransformer):
    """Read a part's code as the old module's: ``self.<part>.x`` and ``<Part>.x`` as ``self.x``.

    A class that is neither a part nor cut up (not in ``known``) reaches no part by ``self``, so its
    ``self.<name>.x`` stays as written and shows as a difference.
    """

    def __init__(
        self, parts: set[str], known: set[str], attributes: set[str], places: dict[str, str]
    ) -> None:
        self.parts, self.known, self.places = parts, known, places
        self.attributes = attributes

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.AST:
        outside = self.attributes
        self.attributes = outside if node.name in self.known else set()
        self.generic_visit(node)
        self.attributes = outside
        return node

    def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
        self.generic_visit(node)
        within = node.value
        if (isinstance(within, ast.Name) and within.id in self.parts) or (
            _on_self(within) in self.attributes
        ):
            node.value = ast.Name("self", ast.Load())
        return node

    def visit_Name(self, node: ast.Name) -> ast.AST:
        node.id = self.places.get(node.id, node.id)
        return node


def _defines(node: ast.stmt) -> list[str]:
    if isinstance(node, (*_FUNCTIONS, ast.ClassDef)):
        return [node.name]
    if isinstance(node, ast.TypeAlias):
        return [node.name.id]
    targets = node.targets if isinstance(node, ast.Assign) else []
    if isinstance(node, ast.AnnAssign):
        targets = [node.target]
    flat = [e for t in targets for e in (t.elts if isinstance(t, ast.Tuple | ast.List) else [t])]
    return [e.id for e in flat if isinstance(e, ast.Name)]


def _is_type_checking(node: ast.stmt) -> bool:
    return isinstance(node, ast.If) and ast.unparse(node.test).endswith("TYPE_CHECKING")


def _is_exports(node: ast.stmt) -> bool:
    target = node.target if isinstance(node, ast.AugAssign) else None
    return _defines(node) == ["__all__"] or (
        isinstance(target, ast.Name) and target.id == "__all__"
    )


def held(tree: ast.Module, file: str) -> list[Held]:
    """Return every statement of a module that a split must carry over, a class by its methods."""
    found: list[Held] = []
    for node in _Strip().visit(tree).body:
        if isinstance(node, ast.Import | ast.ImportFrom):
            continue
        if _is_type_checking(node) or _is_exports(node):
            continue
        if isinstance(node, ast.ClassDef):
            methods = [n for n in node.body if isinstance(n, _FUNCTIONS)]
            node.body = [n for n in node.body if n not in methods]
            found += [Held(f"{node.name}.{m.name}", m.name, ast.unparse(m), file) for m in methods]
        text = ast.unparse(node)
        name = ", ".join(_defines(node)) or text.split("\n", 1)[0]
        found.append(Held(name, name, text, file))
    return found


def _likeness(one: Held, other: Held) -> float:
    return difflib.SequenceMatcher(None, one.text, other.text, autojunk=False).ratio()


def compare_moved(old: list[Held], new: list[Held], added: set[str]) -> tuple[Counter[str], str]:
    """Return a count of each outcome and the report of every statement that is not the same.

    Parameters
    ----------
    added
        The classes that the split adds, in which a method of a cut-up class is looked for.
    """

    def candidates(one: Held) -> list[Held]:
        method = "." in one.name and one.name != one.bare
        return [
            n
            for n in left
            if n.name == one.name
            or (method and n.bare == one.bare and n.name.rpartition(".")[0] in added)
        ]

    left, changed = list(new), []
    count: Counter[str] = Counter({"the same": 0})
    report: list[str] = []
    for one in old:
        same = [n for n in candidates(one) if n.text == one.text]
        if same:
            left.remove(min(same, key=lambda n: n.name != one.name))
            count["the same"] += 1
        else:
            changed.append(one)
    for one in changed:
        near = max(candidates(one), key=lambda n: _likeness(one, n), default=None)
        if near is None:
            count["missing"] += 1
            report.append(f"missing: {one.name}, of {one.file}")
            continue
        left.remove(near)
        count["different"] += 1
        lines = difflib.unified_diff(
            one.text.split("\n"),
            near.text.split("\n"),
            f"{one.file}: {one.name}",
            f"{near.file}: {near.name}",
            lineterm="",
        )
        report.append("\n".join([f"different: {one.name}, in {near.file}", *lines]))
    texts = {(one.bare, one.text) for one in old}
    for extra in left:
        kind = "held twice" if (extra.bare, extra.text) in texts else "new"
        count[kind] += 1
        body = "".join(f"\n    {line}" for line in extra.text.split("\n"))
        report.append(f"{kind}: {extra.name}, in {extra.file}{body}")
    return count, "\n".join(report)


def bindings(tree: ast.Module) -> dict[str, str]:
    """Return what each import at a module's top level, or under ``TYPE_CHECKING``, binds."""
    found: dict[str, str] = {}
    for node in tree.body:
        for inner in ast.walk(node) if isinstance(node, ast.If | ast.Try) else [node]:
            if isinstance(inner, ast.Import):
                for a in inner.names:
                    found[a.asname or a.name.split(".")[0]] = a.name if a.asname else "itself"
            elif isinstance(inner, ast.ImportFrom):
                source = "." * inner.level + (inner.module or "")
                found |= {a.asname or a.name: f"{source}.{a.name}" for a in inner.names}
    return found


def rebound(old: ast.Module, parts: dict[str, ast.Module], package: str) -> list[str]:
    """Return each name of the old module that a part imports from somewhere else."""
    before = bindings(old)
    defined = {name for node in old.body for name in _defines(node)}
    where = {
        f"{package}.{Path(file).stem}.{name}".replace(".__init__.", ".")
        for file, tree in parts.items()
        for node in tree.body
        for name in _defines(node)
    }
    found: list[str] = []
    for file, tree in parts.items():
        for name, source in bindings(tree).items():
            if name in before and source != before[name]:
                found.append(f"import: {name} is {source} in {file}, and was {before[name]}")
            elif name in defined and (source not in where or source.rpartition(".")[2] != name):
                found.append(f"import: {name} is {source} in {file}, and no part defines it there")
    return found


def moved(root: Path, ref: str, old_file: str, folder: str) -> tuple[Counter[str], str]:
    """Compare a module at ``ref`` with the package it was split into (WP0.1151 D2)."""
    old = ast.parse(_git(root, "show", f"{ref}:{old_file}"))
    files = sorted((root / folder).glob("*.py"))
    if not files:
        raise SystemExit(f"{folder} holds no Python file")
    trees = {
        path.relative_to(root).as_posix(): ast.parse(path.read_text("utf-8")) for path in files
    }
    package = ".".join(Path(folder).parts).removeprefix("src.")
    faults = rebound(old, trees, package)
    added, known, attributes = part_attributes(list(trees.values()), old)
    this, above = "<the module>", "<the package above>"
    before = held(
        _AsOne(set(), set(), set(), {"__name__": this, "__package__": above}).visit(old), old_file
    )
    after: list[Held] = []
    for file, tree in trees.items():
        places = {"__name__": this, "__package__": this}
        if Path(file).name != "__init__.py":
            places["__name__"] = "<the part>"
        # A folder is one level deeper, so a path taken from the file's place moves.
        places["__file__"] = "<a file one level deeper>"
        after += held(_AsOne(added, known, attributes, places).visit(tree), file)
    count, report = compare_moved(before, after, added)
    count["imported from elsewhere"] = len(faults)
    return count, "\n".join([report, *faults]).strip()


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    root = Path(_git(Path.cwd(), "rev-parse", "--show-toplevel").strip())
    if "--moved" in argv:
        if len(argv) != 4 or argv[1] != "--moved":
            print(__doc__, file=sys.stderr)
            return 2
        count, report = moved(root, argv[0], argv[2], argv[3].rstrip("/"))
        said = ", ".join(f"{n} {kind}" for kind, n in count.items() if n or kind == "the same")
        print(f"{report}\n{argv[2]}: {said}" if report else f"{argv[2]}: {said}")
        return 1 if count.total() > count["the same"] else 0
    failures = check(root, argv[0], argv[1:] or None)
    for name, reason in failures.items():
        print(f"{name}: {reason}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
