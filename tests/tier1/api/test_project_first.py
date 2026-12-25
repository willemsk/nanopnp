"""A project's first study, made of a structure file, or refused with nothing written (VER-126)."""

from __future__ import annotations

import gzip
from collections.abc import Callable
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
import yaml

from nanopnp import Project
from nanopnp.api.case import Case
from nanopnp.api.project import ProjectError
from nanopnp.api.project.first import FIRST_PHYSICS, PQR_NO_OUTLINE
from nanopnp.core.errors import NanopnpError
from nanopnp.core.paths import PRESETS_DIR, structure_file
from nanopnp.io.models import HEADER_KEYS, leaves
from nanopnp.structure.orient import chain_group, protein_chains
from tests import REPOSITORY
from tests.conftest import write_tube_pdb
from tests.gui import gui_server
from tests.tier1.api.test_project_deleted import GONE, Made, copy, made

__all__ = ["copy", "made"]

RESIDUES = (100, 130)
PQR = "ATOM      1  N   ALA A   1       0.000   0.000   0.000  0.1000 1.8500\nEND\n"


@pytest.fixture(scope="module")
def pore() -> ModuleType:
    return gui_server.pore()


@pytest.fixture(scope="module")
def ring(pore: ModuleType, tmp_path_factory: pytest.TempPathFactory) -> Path:
    path: Path = tmp_path_factory.mktemp("ring") / "2wcd.pdb"
    path.write_text(pore.cut(RESIDUES), encoding="ascii")
    return path


def _files(project: Project) -> dict[str, bytes]:
    return {
        path.relative_to(project.root).as_posix(): path.read_bytes()
        for path in project.root.rglob("*")
        if path.is_file() and ".locks" not in path.parts
    }


def _values(case: Case) -> dict[str, Any]:
    return dict(leaves(case.model_dump(by_alias=True, mode="json")))


def test_ver126_a_a_first_study_departs_from_the_preset_and_the_defaults_in_its_structure_alone(
    ring: Path, tmp_path: Path
) -> None:
    # A value written beside the structure would be a departure that no screen marks.
    project = Project.create(tmp_path / "project")
    assert project.first_study(ring) == "2wcd"
    held = {kind: project.items(kind) for kind in ("molecular", "continuum", "physics", "study")}
    assert held == {
        "molecular": ("2wcd",),
        "continuum": ("2wcd",),
        "physics": (FIRST_PHYSICS,),
        "study": ("2wcd",),
    }
    assert (project.root / "inputs" / ring.name).read_bytes() == ring.read_bytes()
    assert project.problems() == ()

    # The reference is a case file of the preset's own text, over the schema's defaults.
    preset = yaml.safe_load(
        (PRESETS_DIR / "models" / "physics" / f"{FIRST_PHYSICS}.yaml").read_text("utf-8")
    )
    body = {key: value for key, value in preset.items() if key not in HEADER_KEYS}
    study = yaml.safe_load(project.path("study", "2wcd").read_text("utf-8"))
    alone = tmp_path / "alone.yaml"
    alone.write_text(
        yaml.safe_dump({"schema": study["schema"], "name": "2wcd", **body}), encoding="utf-8"
    )
    case, reference = project.studies.case("2wcd"), Case.load(alone)
    first, default = _values(case), _values(reference)
    apart = {path for path in first.keys() | default.keys() if first.get(path) != default.get(path)}
    assert apart
    assert all(path.partition(".")[0] == "structure" for path in apart), apart
    assert first["structure.symmetry.point_group"] == "C12"


@pytest.mark.parametrize(
    ("file", "named"),
    [
        ("-_ (model) 1.pdb", "model--1"),
        (f"{'a' * 70}.pdb.gz", "a" * 64),
        ("(_).pdb", "structure"),
        ("4.2-fold.PDB.GZ", "4.2-fold"),
    ],
)
def test_ver126_a_every_file_gives_its_study_a_name(
    ring: Path, tmp_path: Path, file: str, named: str
) -> None:
    # A name that no item admits would refuse a file that reads.
    given = tmp_path / file
    text = ring.read_bytes()
    given.write_bytes(gzip.compress(text) if file.lower().endswith(".gz") else text)
    project = Project.create(tmp_path / "project")
    assert project.first_study(given) == named
    assert project.items("molecular") == project.items("study") == (named,)


def _water(folder: Path) -> Path:
    path = write_tube_pdb(folder / "water.pdb")
    path.write_text(path.read_text("utf-8").replace(" ALA ", " HOH "), encoding="utf-8")
    return path


def _charges(folder: Path) -> Path:
    path = folder / "pore.PQR"
    path.write_text(PQR, encoding="ascii")
    return path


def _words(folder: Path) -> Path:
    path = folder / "notes.txt"
    path.write_text("no structure", encoding="ascii")
    return path


def _bytes(name: str, content: bytes) -> Callable[[Path], Path]:
    def make(folder: Path) -> Path:
        path = folder / name
        path.write_bytes(content)
        return path

    return make


@pytest.mark.parametrize(
    ("make", "words"),
    [
        # Each reader raises an error of its own for these, none a ValueError.
        (_bytes("empty.cif", b""), "empty.cif does not read as a structure"),
        (_bytes("empty.pdb", b""), "empty.pdb does not read as a structure"),
        (_bytes("two.cif", b"data_a\n_a.b 1\ndata_b\n_a.b 1\n"), "exactly one structure"),
        (_bytes("cut.pdb.gz", gzip.compress(PQR.encode() * 99)[:60]), "cut short or damaged"),
        (_water, "holds no protein chain"),
        (_charges, PQR_NO_OUTLINE),
        (_words, "is not a structure file"),
        (lambda folder: folder / "absent.pdb", "is not a file"),
    ],
)
def test_ver126_a_a_file_that_makes_no_study_is_refused_with_nothing_written(
    tmp_path: Path, make: Callable[[Path], Path], words: str
) -> None:
    project = Project.create(tmp_path / "project")
    before = _files(project)
    with pytest.raises(NanopnpError, match=words.replace(".", r"\.")):
        project.first_study(make(tmp_path))
    assert _files(project) == before


def test_ver126_a_a_project_that_holds_a_model_or_a_study_is_refused_as_it_was(
    ring: Path, tmp_path: Path
) -> None:
    for kind in ("molecular", "continuum", "physics"):
        project = Project.create(tmp_path / kind)
        project.models.new(kind, "mine")
        before = _files(project)
        with pytest.raises(ProjectError, match="already holds a model or a study"):
            project.first_study(ring)
        assert _files(project) == before
    # A study whose models are gone is one too.
    project = Project.create(tmp_path / "study")
    project.first_study(ring)
    for kind in ("molecular", "continuum", "physics"):
        for file in (project.root / "models" / kind).glob("*.yaml"):
            file.unlink()
        document = project.root / "nanopnp-project.yaml"
        body = yaml.safe_load(document.read_text("utf-8"))
        body["library"][kind] = []
        document.write_text(yaml.safe_dump(body), encoding="utf-8")
    project = Project.open(project.root)
    before = _files(project)
    with pytest.raises(ProjectError, match="already holds a model or a study"):
        project.first_study(ring)
    assert _files(project) == before


def test_ver126_a_a_change_that_ends_partway_leaves_the_project_as_it_was(
    ring: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Each part writes its own file: one that failed after three would leave three.
    project = Project.create(tmp_path / "project")
    before = _files(project)

    def stopped(*_: object) -> None:
        raise ProjectError("stopped")

    monkeypatch.setattr(project.studies, "new", stopped)
    with pytest.raises(ProjectError, match="stopped"):
        project.first_study(ring)
    assert _files(project) == before
    assert not any(project.items(kind) for kind in ("molecular", "continuum", "physics", "study"))

    other = project.root / "inputs" / ring.name
    other.parent.mkdir(exist_ok=True)
    other.write_text("another file", encoding="ascii")
    before = _files(project)
    with pytest.raises(ProjectError, match="is a different file"):
        project.first_study(ring)
    assert _files(project) == before


def test_ver126_a_a_deleted_studys_name_is_refused_while_its_runs_are_kept(
    copy: Made, ring: Path
) -> None:
    # The first study would show the deleted one's runs as its own.
    project = copy.project
    for study in project.items("study"):
        project.studies.delete(study)
    project.models.tidy(
        [
            (kind, name)
            for kind in ("continuum", "molecular", "physics")
            for name in project.items(kind)
        ]
    )
    before = _files(project)
    with pytest.raises(ProjectError, match=f"The runs of the deleted study {GONE} "):
        project.first_study(ring, name=GONE)
    assert _files(project) == before


def test_ver126_a_the_shipped_example_is_one_ring_and_makes_a_study(
    pore: ModuleType, tmp_path: Path
) -> None:
    # The entry holds two dodecamers: with both, the example's model would be of 24 chains.
    example = structure_file("clya-2wcd.pdb.gz")
    assert example.is_relative_to(REPOSITORY / "data" / "structures")
    assert gzip.decompress(example.read_bytes()).decode("ascii") == pore.example()
    assert protein_chains(example) == tuple("ABCDEFGHIJKL")
    assert chain_group(example) == "C12"
    project = Project.create(tmp_path / "project")
    assert project.first_study(example) == "clya-2wcd"
    assert project.studies.case("clya-2wcd").structure.symmetry.point_group == "C12"
