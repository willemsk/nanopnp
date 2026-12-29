"""VER-79: the written architecture and decisions stay equal to the tree."""

from __future__ import annotations

import ast
import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path
from types import ModuleType

import pytest

from nanopnp_dev.findings import ITEM_FIELDS, REPOSITORY
from nanopnp_dev.modularity import node_of, parse_package
from tests import TESTS

OVERVIEW = REPOSITORY / "specification" / "05-software-design" / "01-architectural-overview.md"
COMMAND = "uv run .claude/scripts/decisions.py"

TESTED = re.compile(r"\[tested:\s*([^\]]*)\]")
TEST_NAME = re.compile(r"\btest_\w+(?:\.py)?")
SPECIFIED_PATH = re.compile(r"\btests/[\w./-]+?\.py\b|\bweb/tests/[\w./-]+?\.tsx?\b")
COMPONENT_TITLE = re.compile(r"""\btest(?:\.\w+)*\(\s*["'`](test_\w+)["'`]""")
FEWEST_TAGS = 550
"""Fewer tags than this means the reader no longer reaches the knowledge base's tags."""
FEWEST_SPECIFIED = 70
"""Fewer paths than this means the reader no longer reaches the specification's test files."""
FEWEST_MODULES = 240
"""Fewer modules than this means the reader no longer reaches the test files."""


def _load(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(path.stem, module)
    spec.loader.exec_module(module)
    return module


architecture = _load(REPOSITORY / "docs" / "scripts" / "architecture.py")
decisions = _load(REPOSITORY / ".claude" / "scripts" / "decisions.py")


def _module_rows(text: str) -> set[str]:
    return {
        match.group(1)
        for line in text.splitlines()
        if (match := architecture.TABLE_ROW.match(line))
    }


def _subpackages() -> set[str]:
    return {node_of(module.name) for module in parse_package()} - {"nanopnp"}


@pytest.mark.records
def test_ver79_section_5_1_module_rows_equal_the_subpackages() -> None:
    text = OVERVIEW.read_text(encoding="utf-8")
    rows, subpackages = _module_rows(text), _subpackages()
    assert not subpackages - rows, f"subpackages without a §5.1 row: {sorted(subpackages - rows)}"
    assert not rows - subpackages, f"§5.1 rows without a subpackage: {sorted(rows - subpackages)}"
    without_plot = "\n".join(line for line in text.splitlines() if not line.startswith("| `plot/`"))
    assert "plot" in subpackages - _module_rows(without_plot)


def test_ver79_every_ruling_has_one_holds_now_entry_and_every_review_item_parses() -> None:
    assert decisions.main(["--check"]) == 0, f"`{COMMAND} --check` names the problem"


def test_ver79_a_review_item_without_its_status_fails_the_check(tmp_path: Path) -> None:
    item = tmp_path / "REV-1.md"
    item.write_text("---\nid: REV-1\ntitle: t\narea: a\nseverity: low\nruling: r\n---\n")
    problems = decisions.item_problems(tmp_path)
    assert problems == [f"{item}: the front matter must hold {', '.join(ITEM_FIELDS)}"]


@pytest.mark.parametrize("name", ["empty", "absent"])
def test_ver79_a_register_folder_without_an_item_fails_the_check(tmp_path: Path, name: str) -> None:
    (tmp_path / "empty").mkdir()
    folder = tmp_path / name
    problems = decisions.item_problems(folder)
    assert problems == [f"{folder}: the review register's folder holds no item"]


def test_ver79_a_unit_ruling_without_its_own_holds_line_fails_the_check(tmp_path: Path) -> None:
    (tmp_path / "01-lettered.md").write_text("#### 8.2.1 A, agreed 1 May 2026\n\n| A1 | a |\n")
    (tmp_path / "holds-now.yaml").write_text("A1: 'spent'\n")
    record = tmp_path / "wp7.03-scratch.md"
    record.write_text(
        "#### 8.2 7.03: B, agreed 1 May 2026\n\n| RUL-7.03-1 | b |\n| RUL-7.03-2 | c |\n"
    )
    (tmp_path / "wp7.03-scratch.holds.yaml").write_text("RUL-7.03-1: 'spent'\n")
    assert decisions.holds_now_problems(tmp_path) == [
        f"rulings without a line in {tmp_path / 'wp7.03-scratch.holds.yaml'}: ['RUL-7.03-2']"
    ]
    (tmp_path / "wp7.03-scratch.holds.yaml").write_text("RUL-7.03-1: 'spent'\nRUL-7.03-2: x\n")
    assert decisions.holds_now_problems(tmp_path) == []


# The names a test file defines: a Python file's functions and classes, a component test's titles.
def _names(path: Path) -> set[str]:
    if path.suffix != ".py":
        return set(COMPONENT_TITLE.findall(path.read_text(encoding="utf-8")))
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {
        node.name
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef)
    }


def _test_files() -> list[Path]:
    return [path for path in TESTS.rglob("*.py") if "__pycache__" not in path.parts]


def _component_files() -> list[Path]:
    return sorted((REPOSITORY / "web" / "tests").rglob("*.test.ts*"))


def _tag_misses(tag: str, defined: set[str], files: set[str]) -> list[str]:
    tag = tag.replace("`", "").strip()
    if tag.startswith(("tests/", "web/tests/")):
        path, *parts = tag.split()[0].rstrip(".,;").split("::")
        target = REPOSITORY / path
        if not target.is_file():
            return [f"{tag}: no file {path}"]
        names = _names(target)
        return [f"{tag}: no {part} in {path}" for part in parts if part not in names]
    return [
        f"{tag}: no test {name}"
        for name in TEST_NAME.findall(tag)
        if name not in (files if name.endswith(".py") else defined)
    ]


# VER-79 (d): a knowledge tag naming a test the tree no longer holds, by its path or by its bare
# name, is a claim no test makes any more (RUL-8.30-5).
@pytest.mark.records
def test_ver79_each_knowledge_tested_tag_names_a_test_the_tree_holds() -> None:
    components = _component_files()
    assert components
    defined = {name for path in (*_test_files(), *components) for name in _names(path)}
    files = {path.name for path in _test_files()}
    read, misses = 0, []
    for note in sorted((REPOSITORY / "knowledge").rglob("*.md")):
        if note.name == "log.md" or "log.d" in note.parts:
            continue
        for match in TESTED.finditer(note.read_text(encoding="utf-8")):
            tag = " ".join(match.group(1).split())
            if "test_" not in tag:
                continue
            read += 1
            where = note.relative_to(REPOSITORY)
            misses += [f"{where}: {miss}" for miss in _tag_misses(tag, defined, files)]
    assert read >= FEWEST_TAGS, f"read only {read} tags"
    assert misses == []


def test_ver79_a_tag_naming_a_component_test_passes_and_one_naming_no_title_fails() -> None:
    # A guard blind to web/tests/ would refuse a moved test's tag, or pass one whose test is gone.
    path = "web/tests/views/table.test.ts"
    title = "test_ver103_z_the_sort_keeps_each_row_under_its_parent"
    defined = _names(REPOSITORY / path)
    assert _tag_misses(title, defined, set()) == []
    assert _tag_misses(f"{path}::{title}", set(), set()) == []
    assert _tag_misses(f"{title}s", defined, set()) == [f"{title}s: no test {title}s"]
    assert _tag_misses(f"{path}::{title}s", set(), set()) == [
        f"{path}::{title}s: no {title}s in {path}"
    ]


@pytest.mark.records
def test_ver79_each_test_file_the_specification_names_stands() -> None:
    specification = REPOSITORY / "specification"
    named = {
        path
        for page in specification.rglob("*.md")
        if "history" not in page.relative_to(specification).parts
        for path in SPECIFIED_PATH.findall(page.read_text(encoding="utf-8"))
    }
    assert len(named) >= FEWEST_SPECIFIED, f"read only {len(named)} paths"
    assert sorted(path for path in named if not (REPOSITORY / path).is_file()) == []


@pytest.mark.records
def test_ver79_no_two_test_modules_share_a_name() -> None:
    modules = [path for path in _test_files() if path.name.startswith("test_")]
    assert len(modules) >= FEWEST_MODULES, f"read only {len(modules)} files"
    shared = Counter(path.name for path in modules)
    assert sorted(name for name, count in shared.items() if count > 1) == []
