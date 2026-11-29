"""VER-79: the written architecture and decisions stay equal to the tree."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

from nanopnp.validation.findings import ITEM_FIELDS, REPOSITORY
from nanopnp.validation.modularity import node_of, parse_package

OVERVIEW = REPOSITORY / "specification" / "05-software-design" / "01-architectural-overview.md"
COMMAND = "uv run .claude/scripts/decisions.py"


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
