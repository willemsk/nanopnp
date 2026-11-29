"""VER-79: the written architecture and decisions stay equal to the tree."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

from nanopnp.validation.findings import REPOSITORY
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
    assert problems == [f"{item}: the front matter must hold {', '.join(decisions.ITEM_FIELDS)}"]
