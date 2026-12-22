"""Every file a user writes in YAML is refused, by name, where its aliases expand without end."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from nanopnp import Case, Project
from nanopnp.core.errors import NanopnpError
from nanopnp.geometry.profile import load_profile
from nanopnp.io.models import SCHEMAS, read_model_file
from nanopnp.io.project import PROJECT_FILENAME, read_project
from nanopnp.sweep.document import load_sweep

BOMB = "\n".join(
    ["a0: &a0 [1, 1, 1, 1, 1, 1, 1, 1, 1]"]
    + [f"a{n}: &a{n} [{', '.join([f'*a{n - 1}'] * 9)}]" for n in range(1, 14)]
)


def _case(path: Path) -> object:
    path.write_text(f"schema: nanopnp/case/v0.8\n{BOMB}\n", "utf-8")
    return Case.load(path)


def _model(path: Path) -> object:
    path.write_text(f"schema: {SCHEMAS['physics']}\n{BOMB}\n", "utf-8")
    return read_model_file("physics", path)


def _parameters(path: Path) -> object:
    path.write_text(BOMB, "utf-8")
    return Case.cylinder(concentration_M=0.1, bias_V=0.05, parameters=str(path))


def _outline(path: Path) -> object:
    path.write_text(BOMB, "utf-8")
    return load_profile(path)


def _project(path: Path) -> object:
    folder = Project.create(path.parent / "project").root
    (folder / PROJECT_FILENAME).write_text(BOMB, "utf-8")
    return read_project(folder)


def _sweep(path: Path) -> object:
    path.write_text(BOMB, "utf-8")
    return load_sweep(path)


@pytest.mark.parametrize("read", [_case, _model, _parameters, _outline, _project, _sweep])
def test_a_file_of_nested_aliases_is_refused_and_does_not_hang(
    tmp_path: Path, read: Callable[[Path], object]
) -> None:
    """A case file of under 1 kB held the read, and with it the workbench, for hours."""
    with pytest.raises(NanopnpError, match="aliases of the document repeat") as refused:
        read(tmp_path / "bomb.yaml")
    assert (PROJECT_FILENAME if read is _project else "bomb.yaml") in str(refused.value)
