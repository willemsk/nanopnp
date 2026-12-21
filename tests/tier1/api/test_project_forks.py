"""Who uses a model, its forks, what a fork sends back, and the tidy of unused models (VER-119)."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from nanopnp.api.project import Project, ProjectError
from nanopnp.api.project.models import BuiltOn, ModelUsers
from nanopnp.io.models import SCHEMAS, ModelKind
from nanopnp.io.project import PROJECT_FILENAME, read_project
from tests.tier1.api.test_project import _named_project


def _bytes(project: Project) -> dict[Path, bytes]:
    return {path: path.read_bytes() for path in project.root.rglob("*") if path.is_file()}


def _write_fork(
    project: Project, kind: ModelKind, source: str, name: str, values: dict[str, object]
) -> None:
    # Written by hand, so that what reads forks is not tested by what makes them.
    body = {
        "schema": SCHEMAS[kind],
        "name": name,
        "variant_of": {"model": f"{source}.yaml", "linked": True},
        **values,
    }
    project.path(kind, name).write_text(yaml.safe_dump(body, sort_keys=False), encoding="utf-8")


def _library(tmp_path: Path) -> Project:
    # `_named_project`, whose study and sweep name the charged tube's models and `pore-copy`, with
    # a second study that names a fork of each kind, `paired` used by a pairing alone, and `spare`
    # and `alone`, which nothing in use names.
    project = _named_project(tmp_path)
    models = project.models
    models.derive("molecular", "pore", "paired", {})
    models.derive("molecular", "pore", "alone", {})
    models.derive("continuum", "charged-tube", "spare", {})
    models.derive("physics", "charged-tube", "salt", {})
    models.set_built_with("charged-tube", "paired")
    models.set_built_with("spare", "alone")
    edits = [{"residue": "GLU 18", "state": "neutral"}]
    _write_fork(project, "molecular", "charged-tube", "tube-edited", {"charge": {"edits": edits}})
    _write_fork(
        project, "continuum", "charged-tube", "tube-fine", {"numerics": {"mesh": {"size_scale": 4}}}
    )
    _write_fork(project, "physics", "salt", "salt-half", {"electrolyte": {"concentration_M": 0.5}})
    study = yaml.safe_load(project.path("study", "charged-tube").read_text("utf-8"))
    named = {"molecular": "tube-edited", "continuum": "tube-fine", "physics": "salt-half"}
    study["name"] = "forked"
    study["models"] = {kind: f"../models/{kind}/{name}.yaml" for kind, name in named.items()}
    project.path("study", "forked").write_text(yaml.safe_dump(study), encoding="utf-8")
    return Project.open(project.root)


USERS: dict[tuple[ModelKind, str], ModelUsers] = {
    ("molecular", "charged-tube"): ModelUsers(
        studies=("charged-tube",), sweeps=("charged-tube",), forks=("tube-edited",)
    ),
    ("molecular", "pore"): ModelUsers(forks=("pore-d21n",)),
    ("molecular", "pore-d21n"): ModelUsers(),
    ("molecular", "pore-copy"): ModelUsers(sweeps=("charged-tube",)),
    ("molecular", "paired"): ModelUsers(pairings=("charged-tube",)),
    ("molecular", "alone"): ModelUsers(pairings=("spare",)),
    ("molecular", "tube-edited"): ModelUsers(studies=("forked",)),
    ("continuum", "charged-tube"): ModelUsers(
        studies=("charged-tube",), sweeps=("charged-tube",), forks=("tube-fine",)
    ),
    ("continuum", "spare"): ModelUsers(),
    ("continuum", "tube-fine"): ModelUsers(studies=("forked",)),
    ("physics", "charged-tube"): ModelUsers(studies=("charged-tube",)),
    ("physics", "salt"): ModelUsers(forks=("salt-half",)),
    ("physics", "salt-half"): ModelUsers(studies=("forked",)),
}


def test_ver119_a_each_models_users_are_named_and_the_unused_ones_listed(tmp_path: Path) -> None:
    project = _library(tmp_path)
    models = project.models
    held = {(kind, name) for kind in SCHEMAS for name in project.items(kind)}
    assert held == USERS.keys()
    for (kind, name), users in USERS.items():
        assert models.used_by(kind, name) == users, (kind, name)
        if not users.any:
            continue
        with pytest.raises(ProjectError, match=f"{name} is used by"):
            models.delete(kind, name)
    assert set(models.unused()) == {
        ("molecular", "pore"),
        ("molecular", "pore-d21n"),
        ("molecular", "alone"),
        ("continuum", "spare"),
    }
    assert models.studies_of("molecular", "charged-tube") == ("charged-tube", "forked")
    assert models.studies_of("molecular", "pore-copy") == ("charged-tube",), "by its sweep alone"
    assert models.studies_of("physics", "salt") == ("forked",), "by a fork alone"
    assert models.studies_of("molecular", "paired") == ()
    assert models.built_on("molecular", "pore-d21n") == BuiltOn(source="pore")
    assert models.built_on("molecular", "pore-copy") == BuiltOn(copy_of="pore")
    assert models.built_on("continuum", "charged-tube") == BuiltOn(), "it draws its own outline"


def test_ver119_f_the_tidy_deletes_what_it_is_given_or_nothing(tmp_path: Path) -> None:
    project = _library(tmp_path)
    models = project.models
    before = _bytes(project)
    named_elsewhere: list[tuple[ModelKind, str]] = [
        ("molecular", "tube-edited"),
        ("molecular", "pore-copy"),
        ("molecular", "pore"),
        ("molecular", "alone"),
    ]
    for listed in named_elsewhere:
        with pytest.raises(ProjectError, match=f"{listed[1]} is used by"):
            models.tidy([listed, ("continuum", "tube-fine")])
    assert _bytes(project) == before, "a refused tidy writes nothing"

    unused = models.unused()
    models.tidy(unused)
    assert models.unused() == ()
    after = _bytes(project)
    gone = {project.path(kind, name) for kind, name in unused}
    assert before.keys() - after.keys() == gone
    # `pore-copy` keeps its values and loses the name of the model it was made from.
    copied = project.path("molecular", "pore-copy")
    written = {copied, project.root / PROJECT_FILENAME}
    assert {path for path in after if after[path] != before[path]} == written
    assert "variant_of" not in yaml.safe_load(copied.read_text("utf-8"))
    file = read_project(project.root)
    assert file.built_with == {"charged-tube": "paired"}
    assert Project.open(project.root).items("molecular") == project.items("molecular")


def test_ver119_f_a_stopped_tidy_leaves_no_model_whose_source_is_gone(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    project = _library(tmp_path)
    removed: list[str] = []
    monkeypatch.setattr(Path, "unlink", lambda self, missing_ok=False: removed.append(self.stem))
    project.models.tidy(project.models.unused())
    assert removed.index("pore-d21n") < removed.index("pore")
    assert removed.index("spare") < removed.index("alone")
