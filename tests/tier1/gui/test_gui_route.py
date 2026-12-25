"""The guided route as the server reads it: each step's control, state and refusal (VER-126)."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest

from nanopnp.api.project import Project
from nanopnp.core.errors import EXIT_CASE, EXIT_GATE, Refusal
from nanopnp.gui.run_model import RunModel
from nanopnp.gui.web.molecular import Draft, MolecularModel, save_prepared
from nanopnp.gui.web.queue import Entry
from nanopnp.gui.web.route import BIAS, NO_BIAS, NOT_STARTED, RUNNING, SALT, STEPS
from nanopnp.gui.web.states import SHARED, Workbench
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.interface import Context, Look
from nanopnp.gui.workbench.opened import Opened
from nanopnp.io.models import ModelKind
from nanopnp.io.runs import held_record
from tests.gui import gui_server

RESIDUES = (100, 130)


class Route:
    """The route's read over a project, and what of it a test asserts."""

    def __init__(self, project: Project) -> None:
        self.opened = Opened(Workbench("", project=project))
        self.side = FrameSide(self.opened, stop=lambda: None)
        self.project = project
        self.read: dict[str, Any] = {}

    def at(self, step: str) -> dict[str, Any]:
        """Read the route again; return the step ``step``, which it must stand at."""
        found = self.side.route(Context(project=self.project))
        assert isinstance(found, dict)
        self.read = found
        assert [each["id"] for each in found["steps"]] == list(STEPS)
        assert found["at"] == step
        return self.step(step)

    def step(self, step: str) -> dict[str, Any]:
        """Return a step of the last read."""
        return next(each for each in self.read["steps"] if each["id"] == step)

    def done(self) -> list[str]:
        """Return the steps done at the last read."""
        return [each["id"] for each in self.read["steps"] if each["done"]]


def _lit(step: dict[str, Any]) -> tuple[Any, ...]:
    target = step["target"]
    return target["item"], target["tool"], target["field"] or target["action"] or target["panel"]


def _said(text: str) -> str:
    # A number and its unit stand with a narrow space that does not break.
    return text.replace("\u202f", " ")


@pytest.fixture
def clean(tmp_path: Path) -> Route:
    return Route(Project.create(tmp_path / "project"))


@pytest.fixture
def ring(tmp_path: Path) -> Path:
    path = tmp_path / "2wcd.pdb"
    path.write_text(gui_server.pore().cut(RESIDUES), encoding="ascii")
    return path


def _entry(route: Route, study: str, **values: Any) -> Entry:  # noqa: ANN401 - an entry's own
    entry = Entry(len(route.opened.bench.queue.entries) + 1, f"{study} run", study=study, **values)
    entry.counted, entry.item = True, f"study/{study}"
    route.opened.bench.queue.entries.append(entry)
    return entry


def test_ver126_i_each_step_gives_its_control_and_why_next_waits(clean: Route, ring: Path) -> None:
    # A step read as done before its result is there would lead a new user past a build, and one
    # that lights another control would leave them with nothing to press.
    route, project = clean, clean.project
    step = route.at("structure")
    assert route.read["study"] is None
    assert step["target"]["panel"] == "first-study"
    assert step["held"] == "The project holds no study yet."

    name = project.first_study(ring)
    model = MolecularModel(project, name, route.opened.bench.queue)
    item = f"molecular/{name}"
    step = route.at("structure")
    assert _lit(step) == (item, "molecular:prepare", "save-prepared")
    assert step["held"] == "The structure is not prepared yet."
    # What the build said of the tilt is said in the place of the plain words.
    tilt = "Orientation gate: the detected axis is 22.98 degrees from the file's z."
    model._held.refusal = (
        "structure",
        Refusal("SymmetryGateError", tilt, (), None, EXIT_GATE, ("§5.2",)),
    )
    step = route.at("structure")
    assert _lit(step) == (item, "molecular:prepare", "save-prepared")
    assert step["held"].startswith("Orientation gate")
    model.dismiss()

    prepared = save_prepared(model, Draft())
    source = project.inputs.path_for("molecular", prepared)
    project.models.set_values("molecular", name, {"structure.source.path": source})
    step = route.at("structure")
    assert _lit(step) == (item, "molecular:prepare", "build")
    assert step["held"] == "The ensemble is not built yet."

    def build(kind: ModelKind, upto: str) -> None:
        # As a tool's build leaves the store and the queue: what is kept of a study's walk stands
        # until an entry of the queue ends.
        session = project.session()
        session.write = False
        session.run(project.models.build_case(kind, name), upto=upto)
        route.opened.bench.queue.add(f"{name} to {upto}", "done")

    build("molecular", "structure")
    step = route.at("charges")
    assert route.done() == ["structure"]
    assert _lit(step) == (item, "molecular:protonation", "build")
    assert step["held"] == "The charges are not built yet."

    build("molecular", "protonation")
    step = route.at("mesh")
    assert _lit(step) == (f"continuum/{name}", "continuum:mesh", "build")
    assert step["held"] == "The mesh is not built yet."

    coarse = {"geometry.reservoir.radius_nm": 30.0, "numerics.mesh.size_scale": 5.0}
    project.models.set_values("continuum", name, coarse)
    build("continuum", "mesh")
    step = route.at("salt")
    assert route.done() == ["structure", "charges", "mesh"]
    assert _lit(step) == ("physics/epnp-ns-nacl", "physics:electrolyte", SALT)
    assert step["held"] is None
    assert _said(step["lines"][0]).startswith("The study takes 0.15 M. Keep it")
    # The step after it waits: the preset's 0 V has no conductance.
    bias = route.step("bias")
    assert _lit(bias) == (f"study/{name}", "study:setup", BIAS)
    assert bias["held"] == NO_BIAS

    # The mesh is sized for the salt, so a salt to correct comes before the mesh it would build.
    project.models.set_values("physics", "epnp-ns-nacl", {SALT: 6.0})
    step = route.at("salt")
    assert _said(step["held"]) == "6 M is outside the range of the corrections. Set 0 < c ≤ 5.3 M."
    si = FrameSide.route(route.side, Context(project=project, look=Look(units="si")))
    assert "Set 0 < c ≤ 5300 mol m⁻³." in str(si)
    project.models.set_values("physics", "epnp-ns-nacl", {SALT: 0.15})

    project.studies.set_value(name, BIAS, 0.05)
    step = route.at("run")
    assert route.done() == ["structure", "charges", "mesh", "salt", "bias"]
    assert _lit(step) == (f"study/{name}", "study:runs", "run")
    assert step["held"] == NOT_STARTED

    entry = _entry(route, name)
    step = route.at("queue")
    assert _lit(step) == ("", "", "queue")
    assert step["held"] == RUNNING
    refused = Refusal("CaseValidationError", "The mesh is too coarse.", (SALT,), None, EXIT_CASE)
    entry.status, entry.cause, entry.run = "failed", "refused", RunModel(refusal=refused)
    step = route.at("queue")
    assert "The run failed." in step["held"]
    assert "too coarse" in step["held"]
    assert step["link"]["args"] == {"item": "physics/epnp-ns-nacl", "path": SALT}
    # Cleared from the queue, there is no line left to retry: the run is started again.
    entry.cleared = True
    assert route.at("run")["held"] == NOT_STARTED


def test_ver126_i_a_bias_set_with_nothing_built_skips_no_step(clean: Route, ring: Path) -> None:
    project = clean.project
    name = project.first_study(ring)
    project.studies.set_value(name, BIAS, 0.05)
    assert clean.at("structure")["target"]["action"] == "save-prepared"
    assert clean.done() == ["salt", "bias"]


@pytest.fixture
def solved(tmp_path: Path, tmp_path_factory: pytest.TempPathFactory) -> Route:
    root = tmp_path / "solved"
    shutil.copytree(gui_server.fixture_project(tmp_path_factory, SHARED), root)
    return Route(Project.open(root))


def test_ver126_i_a_finished_run_leads_to_its_conductance_until_the_study_changes(
    solved: Route,
) -> None:
    # The study's own bias moved after its run: the record of the old one is no answer to it.
    route, project = solved, solved.project
    study = "charged-tube"
    run = project.runs.standing(study)
    assert run is not None
    found = route.side.route(Context(project=project), study=study)
    assert isinstance(found, dict)
    assert found["study"] == study
    assert found["at"] == "conductance"
    last = found["steps"][-1]
    assert last["held"] is None
    assert last["target"]["run"] == run.relative_to(project.root).as_posix()
    assert last["target"]["panel"] == "analysis:quantities"
    record = held_record(run)
    assert record is not None
    conductance = record.quantities["conductance_S"]
    assert isinstance(conductance, float)
    shown = f"{conductance * 1e9:.3g}"
    assert _said(last["lines"][0]) == f"The conductance is {shown} nS, at 50 mV."
    assert all(step["done"] for step in found["steps"][:-1])
    # A model from a PQR file has no button to build with, but the field that the file sets.
    model = "molecular/charged-tube"
    prepare = (model, "molecular:prepare", "structure.source.path")
    assert _lit(found["steps"][0]) == prepare
    assert _lit(found["steps"][1]) == (model, "molecular:protonation", "charge.ph")

    before = project.path("study", study).read_bytes()
    project.studies.set_value(study, BIAS, 0.1)
    assert project.runs.standing(study) is None
    found = route.side.route(Context(project=project), study=study)
    assert isinstance(found, dict)
    assert found["at"] != "conductance"
    assert found["steps"][-1]["held"] == NOT_STARTED
    project.path("study", study).write_bytes(before)
    assert project.runs.standing(study) == run


def test_ver126_i_a_project_of_models_and_no_study_leads_to_new_study(clean: Route) -> None:
    clean.project.models.new("molecular", "alone")
    step = clean.at("structure")
    assert step["target"]["panel"] == "new-study"
    assert step["link"]["command"] == "app:new-study"
