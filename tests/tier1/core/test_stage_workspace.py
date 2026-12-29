"""Workspace locality: a stage that writes a payload is given its workspace (REV-25, REV-55)."""

from __future__ import annotations

import ast
import importlib.util
from pathlib import Path

import pytest

from nanopnp.core import stages as registry
from nanopnp.io.workspace import scratch_directory


def _workspace_stages() -> list[tuple[str, Path]]:
    found = []
    for description in registry.descriptions():
        if not description.takes_workspace:
            continue
        module = registry.STAGES.get(description.name).target.partition(":")[0]
        origin = importlib.util.find_spec(module).origin  # type: ignore[union-attr]
        found.append((description.name, Path(str(origin))))
    return found


def test_ver25_scratch_directory_is_the_workspace_created(tmp_path: Path) -> None:
    target = tmp_path / "a" / "b"
    assert scratch_directory(target, "mesh") == target
    assert target.is_dir()


@pytest.mark.parametrize(("name", "origin"), _workspace_stages(), ids=str)
def test_ver25_no_workspace_stage_picks_a_scratch_directory_of_its_own(
    name: str, origin: Path
) -> None:
    # A stage whose module is a package is read in every part of it.
    parts = sorted(origin.parent.rglob("*.py")) if origin.name == "__init__.py" else [origin]
    called = {
        node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "")
        for part in parts
        for node in ast.walk(ast.parse(part.read_text(encoding="utf-8")))
        if isinstance(node, ast.Call)
    }
    assert "scratch_directory" in called, f"stage {name!r} has no scratch_directory call"
    assert "mkdtemp" not in called, f"stage {name!r} makes a temporary directory of its own"
    assert "store_root" not in called, f"stage {name!r} reads the process-default store root"
