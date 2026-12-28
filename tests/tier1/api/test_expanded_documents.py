"""Every file a user writes in YAML is refused, by name, where it is YAML and does not read."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from nanopnp import Case, Project
from nanopnp.charge.fields import load_document
from nanopnp.core.errors import NanopnpError
from nanopnp.geometry.profile import load_profile
from nanopnp.geometry.region import read_region
from nanopnp.io.models import SCHEMAS, read_model_file
from nanopnp.io.project import PROJECT_FILENAME, read_project
from nanopnp.sweep.document import load_sweep
from nanopnp.validation.comsol import loads_manifest

BOMB = "\n".join(
    ["a0: &a0 [1, 1, 1, 1, 1, 1, 1, 1, 1]"]
    + [f"a{n}: &a{n} [{', '.join([f'*a{n - 1}'] * 9)}]" for n in range(1, 14)]
)


NO_DATE = "made: 2020-13-45"
NO_SWITCH = "steric: !!bool maybe"


def _case(path: Path, text: str) -> object:
    path.write_text(f"schema: nanopnp/case/v0.10\n{text}\n", "utf-8")
    return Case.load(path)


def _model(path: Path, text: str) -> object:
    path.write_text(f"schema: {SCHEMAS['physics']}\n{text}\n", "utf-8")
    return read_model_file("physics", path)


def _parameters(path: Path, text: str) -> object:
    path.write_text(text, "utf-8")
    return Case.cylinder(concentration_M=0.1, bias_V=0.05, parameters=str(path))


def _outline(path: Path, text: str) -> object:
    path.write_text(text, "utf-8")
    return load_profile(path)


def _region(path: Path, text: str) -> object:
    path.write_text(text, "utf-8")
    return read_region(path)


def _field(path: Path, text: str) -> object:
    path.write_text(text, "utf-8")
    return load_document(path)


def _golden(path: Path, text: str) -> object:
    return loads_manifest(text, source=str(path))


def _project(path: Path, text: str) -> object:
    folder = Project.create(path.parent / "project").root
    (folder / PROJECT_FILENAME).write_text(text, "utf-8")
    return read_project(folder)


def _sweep(path: Path, text: str) -> object:
    path.write_text(text, "utf-8")
    return load_sweep(path)


@pytest.mark.parametrize(
    ("text", "said"),
    [
        (BOMB, "aliases of the document repeat"),
        (NO_DATE, "A value does not read: month"),
        (NO_SWITCH, "A value does not read as its tag says"),
    ],
    ids=["aliases", "no-date", "no-switch"],
)
@pytest.mark.parametrize(
    "read", [_case, _model, _parameters, _outline, _region, _field, _golden, _project, _sweep]
)
def test_a_file_that_is_yaml_and_does_not_read_is_refused_by_its_name(
    tmp_path: Path, read: Callable[[Path, str], object], text: str, said: str
) -> None:
    """Aliases in under 1 kB held the read for hours, and a date there is not was a fault."""
    with pytest.raises(NanopnpError, match=said) as refused:
        read(tmp_path / "unread.yaml", text)
    assert (PROJECT_FILENAME if read is _project else "unread.yaml") in str(refused.value)
