"""Meso's Charge map: the map, the deployed charge and the residue link carry the walk's record."""

from __future__ import annotations

import math
import queue
import shutil
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from nanopnp import Case
from nanopnp.api.project import Project
from nanopnp.api.session import Session
from nanopnp.charge.stage import stored_lattice
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.errors import MissingFileError, Refusal
from nanopnp.gui.charge import ConservationView, charge_image
from nanopnp.gui.render import (
    CHARGE_ELEMENTS_FILENAME,
    CHI_ELEMENTS_FILENAME,
    VIEWER_DIRNAME,
    ChargeRequest,
    RenderProcess,
    RenderStep,
    render_charge_elements,
)
from nanopnp.gui.web import meso
from nanopnp.gui.web.meso import MesoLook, MesoModel
from nanopnp.gui.web.plane import DOMAINS, NO_SOLID_FRACTION, charge_plane, deployed_layer
from nanopnp.gui.workbench.interface import Context, Look
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.scenes import from_plane, grid_of
from nanopnp.gui.workbench.states import Workbench
from nanopnp.gui.workbench.suites.meso import STOPPED, MesoSide
from nanopnp.io.project import STORE_FOLDER
from nanopnp.io.store import Store
from nanopnp.pipeline.run import RunResult
from nanopnp.plot.data import ResidueCharges
from nanopnp.post.deployed import ElementMeans
from nanopnp.post.export import FIXED_CHARGE_ATTRIBUTE
from tests.tier1.post.test_deployed import DELTA_AND_SHELL, _volumes_m3

TRANSITION = "charge.dielectric_transition_nm"


@pytest.fixture(scope="module")
def charged(charged_tube, tmp_path_factory: pytest.TempPathFactory) -> tuple[MesoModel, RunResult]:
    work = tmp_path_factory.mktemp("meso-charge")
    case = charged_tube.write(work / "case")
    pqr = case.parent / "atoms.pqr"
    lines = pqr.read_text().splitlines()
    first, second = (n for n, line in enumerate(lines) if line.startswith("ATOM"))
    # The second atom in a residue of its own, so that a point on the map ranks one over the other.
    lines[second] = lines[second].replace("GLU A  18", "GLU A  19")
    assert lines[first] != lines[second]
    pqr.write_text("\n".join(lines) + "\n", encoding="utf-8")
    project = Project.create(work / "project")
    project.import_case(Case.load(case))
    (continuum,) = project.items("continuum")
    # The walk Meso's build runs: the continuum model's charge case, its record under the store.
    session = Session(Store(project.root / STORE_FOLDER))
    walked = session.run(project.models.charge_case(continuum), upto="charge")
    return MesoModel(project, continuum), walked


@pytest.fixture(scope="module")
def dielectric(
    charged_tube, tmp_path_factory: pytest.TempPathFactory
) -> tuple[MesoModel, RunResult]:
    work = tmp_path_factory.mktemp("meso-dielectric")
    project = Project.create(work / "project")
    project.import_case(Case.load(charged_tube.write(work / "case", charge_block=DELTA_AND_SHELL)))
    (continuum,) = project.items("continuum")
    session = Session(Store(project.root / STORE_FOLDER))
    walked = session.run(project.models.charge_case(continuum), upto="charge")
    return MesoModel(project, continuum), walked


def _charge_form(model: MesoModel, layer: str) -> dict[str, object]:
    side = MesoSide(Opened(Workbench("dielectric", project=model.project)))
    context = Context(project=model.project)
    item = f"continuum/{model.name}"
    side._read.held(side.model(context, item)).layer = layer  # type: ignore[assignment]
    form = side.pane(context, item, "meso:charge")
    assert isinstance(form, dict)
    (view,) = (section for section in form["sections"] if section.get("title") == "View")
    return view


@pytest.fixture(scope="module")
def walked(charged: tuple[MesoModel, RunResult]) -> RunResult:
    return charged[1]


def test_ver60_the_charge_map_shows_the_walks_record(walked, charged_tube) -> None:
    # A map, a mesh layer or a residue that disagrees with the record shows a charge the solve did
    # not assemble.
    recorded = walked.artefacts["charge"].summary["charge"]["conservation"]
    lattice = stored_lattice(walked.artefacts["charge"])
    assert lattice is not None
    assert charge_image(lattice).integral_e == pytest.approx(recorded["q_grid_e"], rel=1e-12)

    # The deployed charge, one r-weighted mean per element, keeps the charge the solve assembles.
    assert walked.directory is not None
    rendered = render_charge_elements(ChargeRequest(run=str(walked.directory)))
    layer = deployed_layer(Path(rendered.path))
    assert layer["colour"] == FIXED_CHARGE_ATTRIBUTE
    assert layer["largest"] == rendered.limit
    vertices = np.reshape(layer["vertices_nm"], (-1, 2))
    triangles = np.reshape(layer["triangles"], (-1, 3))
    assert len(layer["values"]) == len(triangles) == rendered.elements
    mesh_e = float(np.dot(layer["values"], _volumes_m3(vertices, triangles))) / ELEMENTARY_CHARGE
    assert mesh_e == pytest.approx(recorded["q_mesh_e"], rel=1e-12)

    # Each charged atom's residue ranks first at the atom, and its marker sits where it was put.
    charges = ResidueCharges.of(
        walked.artefacts["protonation"], walked.artefacts["charge"], walked.resolved
    )
    assert charges is not None
    assert [(key, name) for key, name, _, _ in charges.residues()] == [
        ("A:18", "GLU"),
        ("A:19", "GLU"),
    ]
    for key, (_, x_A, y_A, _, q_e) in zip(("A:18", "A:19"), charged_tube.atoms, strict=True):
        ((r_nm, z_nm, charge_e),) = charges.markers(key)
        assert (r_nm, charge_e) == (pytest.approx(math.hypot(x_A, y_A) / 10.0), q_e)
        ranked = charges.at(r_nm, z_nm)
        assert ranked[0][0] == key
        assert math.copysign(1.0, ranked[0][1]) == math.copysign(1.0, q_e)


def test_ver60_a_moved_projects_deployed_charge_is_read_from_its_own_store(
    charged_tube, tmp_path: Path
) -> None:
    # A record names the store it was written into; a project moved since would draw no deployed
    # charge, or one from another copy's store.
    project = Project.create(tmp_path / "built")
    project.import_case(Case.load(charged_tube.write(tmp_path / "case")))
    (continuum,) = project.items("continuum")
    walked = Session(Store(project.root / STORE_FOLDER)).run(
        project.models.charge_case(continuum), upto="charge"
    )
    recorded = walked.artefacts["charge"].summary["charge"]["conservation"]
    moved = Path(shutil.move(project.root, tmp_path / "moved"))
    model = MesoModel(Project.open(moved), continuum)
    record = model.charge_record()
    assert record is not None
    assert record.is_relative_to(moved)

    with pytest.raises(MissingFileError, match="was deleted"):
        render_charge_elements(ChargeRequest(run=str(record)))
    rendered = render_charge_elements(
        ChargeRequest(run=str(record), store=str(moved / STORE_FOLDER))
    )
    layer = deployed_layer(Path(rendered.path))
    vertices = np.reshape(layer["vertices_nm"], (-1, 2))
    triangles = np.reshape(layer["triangles"], (-1, 3))
    mesh_e = float(np.dot(layer["values"], _volumes_m3(vertices, triangles))) / ELEMENTARY_CHARGE
    assert mesh_e == pytest.approx(recorded["q_mesh_e"], rel=1e-12)


def test_ver60_the_charge_map_draws_the_stages_and_planes_the_walk_recorded(charged) -> None:
    # A model that keys its stages apart from its walk, or draws a worst plane the record does
    # not name, shows a charge other than the one its walk deposited.
    model, walked = charged
    stored = model.artefacts()
    assert set(stored) == set(model.walked())
    assert {stage: found.hash for stage, found in stored.items()} == {
        stage: walked.artefacts[stage].hash for stage in stored
    }
    assert model.charge_record() == walked.directory
    assert model.charges() is not None

    recorded = ConservationView.from_record(walked.artefacts["charge"].summary["charge"])
    shown = model.conservation()
    assert shown == recorded
    assert [leg.name for leg in recorded.legs][:3] == [
        "producer",
        "consumer",
        "quadrature agreement",
    ]

    drawing = charge_plane(model.charge_map(), shown, image_url="/map.png").json()
    (image,) = (layer for layer in drawing["layers"] if layer["kind"] == "image")
    assert image["bar"]["low"] == -image["bar"]["high"]
    rules = [layer for layer in drawing["layers"] if layer["id"].startswith("worst-")]
    assert recorded.planes, "the record names no worst plane to draw"
    assert [(rule["points_nm"][1], rule["points_nm"][3]) for rule in rules] == [
        (pytest.approx(z_nm, abs=1e-5), pytest.approx(z_nm, abs=1e-5))
        for _, z_nm in recorded.planes
    ]
    # The map writes each plane's side and height on its line, since the key draws the two alike,
    # and its key the plane's name alone (WB-127, WB-159).
    assert [rule["title"] for rule in rules] == [name.capitalize() for name, _ in recorded.planes]
    heights = [f"{z_nm:.4g}".replace("-", "\N{MINUS SIGN}") for _, z_nm in recorded.planes]
    assert [name for name, _ in recorded.planes] == ["worst plane (lattice)", "worst plane (mesh)"]
    assert [rule["label"] for rule in rules] == [
        f"Lattice, z = {heights[0]} nm",
        f"Mesh, z = {heights[1]} nm",
    ]
    plane = charge_plane(model.charge_map(), shown, image_url="/map.png")
    alone = tuple(layer for layer in plane.layers if layer["kind"] == "line")
    scene = from_plane(replace(plane, layers=alone), look=Look())
    assert [each["label"] for each in scene.head["layers"]] == [rule["label"] for rule in rules]
    assert drawing["point_pick"] is True


def test_ver60_the_maps_grid_spans_the_picture_and_carries_its_charge(charged) -> None:
    # A grid whose edges sit on the pixels' centres draws the charge half a block off its place.
    model, _ = charged
    shown = model.charge_map()
    assert shown is not None
    grid = grid_of(shown.image)
    low_r, high_r, low_z, high_z = shown.image.extent_nm
    assert (grid.r_nm[0], grid.r_nm[-1], grid.z_nm[0], grid.z_nm[-1]) == pytest.approx(
        (low_r, high_r, low_z, high_z), abs=1e-12
    )
    assert grid.values.shape == (len(grid.z_nm) - 1, len(grid.r_nm) - 1)
    areas_m2 = np.outer(np.diff(grid.z_nm), np.diff(grid.r_nm)) * 1e-18
    assert float(np.sum(grid.values * areas_m2)) == pytest.approx(shown.integral_C, rel=1e-9)


def test_ver60_a_failed_check_is_marked_where_it_failed(charged) -> None:
    # A mark away from the check's place sends the user to move the wrong part of the outline.
    model, _ = charged
    axis = Refusal(
        "ContourGateError",
        "The loop comes too close to the axis.",
        (),
        None,
        2,
        criterion="loop topology",
        numbers=(("clearance_nm", 0.01), ("h_c_nm", 0.05), ("r_nm", 0.01), ("z_nm", 1.5)),
    )
    unworded = replace(axis, criterion="no such check")
    plane = meso.plane(model, MesoLook(tool="outline", measured=(axis, unworded))).json()
    (points,) = (layer for layer in plane["layers"] if layer["id"] == "failed")
    (names,) = (layer for layer in plane["layers"] if layer["id"] == "failed-names")
    assert points["points_nm"] == [0.01, 1.5]
    assert names["names"] == [
        {"text": "The outline comes too close to the axis", "at_nm": [0.01, 1.5]}
    ]

    # A plane of the cumulative charge carries its height alone: it is marked on the axis.
    plane_z = Refusal(
        "ChargeFieldError",
        "The charge below a plane is wrong.",
        (),
        None,
        2,
        criterion="cumulative charge (mesh)",
        numbers=(("z_nm", -2.0), ("error", 0.01), ("tolerance", 0.001)),
    )
    drawing = meso.plane(model, MesoLook(tool="charge", measured=(plane_z,))).json()
    (points,) = (layer for layer in drawing["layers"] if layer["id"] == "failed")
    assert points["points_nm"] == [0.0, -2.0]
    assert drawing["point_pick"] is True


def test_ver116_o_the_dielectric_on_the_mesh_is_the_continuum_models_own_build(dielectric) -> None:
    # A width left in the study, or a chi drawn over the charge's file, shows the user a
    # dielectric other than the one the model's own build deposits beside its charge.
    model, walked = dielectric
    assert model.body()["charge"][TRANSITION.split(".")[1]] == 0.2
    record = model.solid_fraction()
    assert record is not None
    assert record == walked.artefacts["charge"].summary["eps_r"]
    assert record["transition_nm"] == 0.2
    assert model.charge_record() == walked.directory

    for quantity in ("charge", "chi"):
        render_charge_elements(ChargeRequest(run=str(walked.directory), quantity=quantity))
    viewer = walked.directory / VIEWER_DIRNAME
    assert model.elements("charge") == viewer / CHARGE_ELEMENTS_FILENAME
    assert model.elements("chi") == viewer / CHI_ELEMENTS_FILENAME
    assert ElementMeans.read(viewer / CHARGE_ELEMENTS_FILENAME).name == FIXED_CHARGE_ATTRIBUTE
    chi = ElementMeans.read(viewer / CHI_ELEMENTS_FILENAME)
    assert chi.name == "solid_fraction"
    # Each element's mean of a field in [0, 1], to the quadrature's rounding.
    assert float(np.min(chi.values)) >= -1e-12
    assert float(np.max(chi.values)) <= 1.0 + 1e-12

    drawing = meso.plane(model, MesoLook(tool="charge", layer="dielectric")).json()
    (mesh,) = (layer for layer in drawing["layers"] if layer["kind"] == "mesh")
    assert mesh["values"] == chi.values.tolist()
    assert mesh["scale"] == [0.0, 1.0]
    # The fraction's unit, 1, read after each end of the bar as 0 1 and 1 1.
    assert mesh["bar"] == {"quantity": "Solid fraction", "unit": ""}

    # The form lists the record's materials, each with its mean and the branch it must lean to.
    view = _charge_form(model, "dielectric")
    (width,) = (field for field in view["fields"] if field["id"] == TRANSITION)
    assert width["value"] == 0.2
    (materials,) = view["tables"]
    rows = [(row["label"], row["lines"][0]) for row in materials["rows"]]
    assert rows == [
        (DOMAINS[entry["material"]], Look().text(entry["mean"], ""))
        for entry in record["material_means"]
    ]
    assert {entry["material"] for entry in record["material_means"]} >= {"protein", "membrane"}


def test_ver116_o_a_charge_with_no_solid_fraction_holds_the_dielectrics_layer(charged) -> None:
    # A width of 0 deposits no chi: a layer that started a drawing would end in a refusal the
    # user cannot act on, where each material simply takes its constant.
    model, _ = charged
    assert model.solid_fraction() is None
    assert meso.start_render(model, "chi") is None
    assert meso.deployed_note(model, "dielectric") == NO_SOLID_FRACTION
    drawing = meso.plane(model, MesoLook(tool="charge", layer="dielectric")).json()
    assert not [layer for layer in drawing["layers"] if layer["kind"] == "mesh"]
    view = _charge_form(model, "lattice")
    (layer,) = (field for field in view["fields"] if field["id"] == "look.layer")
    held = {choice["value"]: choice.get("held") for choice in layer["choices"]}
    assert held == {"lattice": None, "deployed": None, "dielectric": NO_SOLID_FRACTION}


def test_ver117_j_the_deployed_drawing_posts_its_four_steps_in_order(walked) -> None:
    # A drawing that posted no step, or its steps out of order, would leave the form saying nothing
    # of how far it is.
    assert walked.directory is not None
    posted: list[RenderStep] = []
    render_charge_elements(ChargeRequest(run=str(walked.directory)), posted.append)
    assert [(step.index, step.count) for step in posted] == [(1, 4), (2, 4), (3, 4), (4, 4)]


class _Ended:
    # A child that has exited: the process a kill leaves.
    def is_alive(self) -> bool:
        return False

    def join(self, timeout: float | None = None) -> None:
        return None


def _killed_after_a_step(run: Path) -> RenderProcess:
    process = RenderProcess(ChargeRequest(run=str(run)))
    events: queue.Queue[object] = queue.Queue()
    events.put(RenderStep(1, 4, "Reading the run"))
    process._events = events  # type: ignore[assignment]
    process._process = _Ended()  # type: ignore[assignment]
    return process


def test_ver117_j_a_child_killed_after_its_first_step_is_not_answered(walked) -> None:
    assert walked.directory is not None
    process = _killed_after_a_step(walked.directory)
    assert process.drain() and not process.answered


def _side(model: MesoModel) -> tuple[MesoSide, Context, str]:
    side = MesoSide(Opened(Workbench("charged", project=model.project)))
    context = Context(project=model.project)
    item = f"continuum/{model.name}"
    side._writes.shown(context, str(model.project.root), item, "meso:charge")
    return side, context, item


def test_ver117_j_a_drawing_killed_after_a_step_is_said_stopped_and_not_restarted(
    charged,
) -> None:
    # The drawing another test wrote is moved aside: drawn, `start_render` keeps the record
    # whatever its child did.
    model, walked = charged
    side, _, _ = _side(model)
    drawn = walked.directory / VIEWER_DIRNAME / CHARGE_ELEMENTS_FILENAME
    kept = drawn.with_suffix(".kept")
    if drawn.is_file():
        drawn.replace(kept)
    process = _killed_after_a_step(walked.directory)
    meso._RENDERS[walked.directory, "charge"] = process
    try:
        side._writes._poll_render(str(model.project.root), model.name, "charge")
        said = side._read.held(model).drawing
        again = meso.start_render(model)
        assert (said, again) == (STOPPED, process)
    finally:
        left = meso._RENDERS.pop((walked.directory, "charge"), None)
        if left is not None and left is not process:
            left.terminate()
        if kept.is_file():
            kept.replace(drawn)


def test_ver117_j_cancel_drawing_ends_the_process_and_returns_to_the_lattice(charged) -> None:
    model, walked = charged
    side, context, item = _side(model)
    drawn = walked.directory / VIEWER_DIRNAME / CHARGE_ELEMENTS_FILENAME
    kept = drawn.with_suffix(".kept")
    if drawn.is_file():
        drawn.replace(kept)
    try:
        side.set(
            context,
            str(model.project.root),
            item,
            "meso:charge",
            field="look.layer",
            value="deployed",
        )
        process = meso.render_of(model)
        assert process is not None
        side.set(context, str(model.project.root), item, "meso:charge", action="cancel-drawing")
        assert (process.running, meso.render_of(model), side._read.held(model).layer) == (
            False,
            None,
            "lattice",
        )
    finally:
        meso.cancel_render(model)
        if kept.is_file():
            kept.replace(drawn)
