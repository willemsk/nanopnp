"""FR-25, QR-08: a run records the files it read, and its points resolve from any directory."""

from __future__ import annotations

from pathlib import Path

import pytest

from nanopnp import Case, Session
from nanopnp.core.hashing import file_hash
from nanopnp.core.paths import correction_file
from nanopnp.pipeline.run import open_run


def _parameters(folder: Path) -> Path:
    path = folder / "fits.yaml"
    path.write_text(correction_file("willems2020_nacl").read_text(encoding="utf-8"), "utf-8")
    return path


def _beside(folder: Path, **values: object) -> Case:
    text = Case.cylinder(concentration_M=0.1, bias_V=0.05).with_(values).dumps()
    (folder / "case.yaml").write_text(text, encoding="utf-8")
    return Case.load(folder / "case.yaml")


def test_fr25_a_file_edited_during_the_run_is_recorded_as_the_run_read_it(tmp_path: Path) -> None:
    """Hashed after the solve, an edited file is recorded, and the next run overwrites this one."""
    parameters = _parameters(tmp_path)
    case = _beside(tmp_path, **{"electrolyte.parameters": "fits.yaml"})
    read = {
        "electrolyte.parameters": file_hash(parameters),
        "case": file_hash(tmp_path / "case.yaml"),
    }

    def edit(name: str, *_: object) -> None:
        if name == "materials":
            for path in (parameters, tmp_path / "case.yaml"):
                path.write_text(path.read_text(encoding="utf-8") + "\n# edited\n", "utf-8")

    session = Session(tmp_path / "store")
    first = session.run(case, upto="materials", on_artefact=edit)
    recorded = first.manifest.inputs["files"]
    assert {role: recorded[role]["sha256"] for role in read} == read
    hashes = first.manifest.materials["parameter_file_hashes"]
    assert hashes[str(parameters)] == read["electrolyte.parameters"]
    second = session.run(Case.load(tmp_path / "case.yaml"), upto="materials")
    assert second.directory != first.directory


def test_fr25_a_correction_file_edited_before_its_stage_does_not_key_the_solve(
    tmp_path: Path,
) -> None:
    """Hashed at its stage, the edited file keyed a solve made with the coefficients before it."""
    parameters = _parameters(tmp_path)
    case = _beside(tmp_path, **{"electrolyte.parameters": "fits.yaml"})
    session = Session(tmp_path / "store", write=False)
    before = session.run(case, upto="materials").artefacts["materials"].hash

    def edit(name: str, *_: object) -> None:
        if name == "case":
            parameters.write_text(parameters.read_text(encoding="utf-8") + "\n# edited\n", "utf-8")

    during = session.run(case, upto="materials", on_artefact=edit)
    assert during.artefacts["materials"].hash == before
    assert session.run(case, upto="materials").artefacts["materials"].hash != before


def test_fr25_a_file_edited_before_its_stage_reads_it_is_recorded_as_the_run_read_it(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    """Hashed at the run's start, the edit gave the new mesh's run the folder of the old one's."""
    text = cylindrical_pore_case.read_text(encoding="utf-8")
    source = cylindrical_pore_case.parent / "pore.vol"
    mesh = tmp_path / "pore.vol"
    mesh.write_bytes(source.read_bytes())
    (tmp_path / "case.yaml").write_text(text.replace(str(source), str(mesh)), encoding="utf-8")
    case = Case.load(tmp_path / "case.yaml")
    session = Session(tmp_path / "store")
    before = session.run(case, upto="mesh")

    def edit(name: str, *_: object) -> None:
        if name == "case":
            mesh.write_bytes(mesh.read_bytes() + b"\n")

    during = session.run(case, upto="mesh", on_artefact=edit)
    assert during.manifest.inputs["files"]["mesh"]["sha256"] == file_hash(mesh)
    assert during.directory != before.directory


def test_qr08_a_case_held_in_memory_reopens_from_any_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A sweep's point names no case file, so its relative paths were read where the user stood."""
    _parameters(tmp_path)
    member = _beside(tmp_path, **{"electrolyte.parameters": "fits.yaml"}).with_(
        {"boundary_conditions.bias_V": 0.1}
    )
    assert member.source.path is None
    ran = Session(tmp_path / "store").run(member, upto="materials")
    assert ran.manifest.inputs["base"] == str(tmp_path.resolve())
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    opened = open_run(ran.directory)
    assert opened.manifest.inputs["files"] == ran.manifest.inputs["files"]


@pytest.mark.parametrize(
    "correction",
    [
        {"electrolyte.corrections.permittivity.model": "fits.yaml"},
        {
            "electrolyte.corrections.viscosity.model": "fits.yaml",
            "electrolyte.corrections.viscosity.wall": False,
        },
    ],
    ids=["permittivity", "viscosity-without-its-wall"],
)
def test_fr16_the_checks_read_a_correction_file_beside_the_case(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, correction: dict[str, object]
) -> None:
    """The run checks opened the path as written, so another directory's file could answer."""
    _parameters(tmp_path)
    case = _beside(tmp_path, **correction)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    assert Session(tmp_path / "store", write=False).run(case, upto="materials").stages
