"""The guided route as the server reads it: each step's control, state and refusal (VER-126)."""

from __future__ import annotations

import math
import shutil
from pathlib import Path
from typing import Any

import pytest

from nanopnp.api.project import Project
from nanopnp.core.errors import EXIT_CASE, EXIT_GATE, Refusal
from nanopnp.gui.run_model import RunModel
from nanopnp.gui.web import route as route_logic
from nanopnp.gui.web.molecular import Draft, MolecularModel, save_prepared
from nanopnp.gui.web.queue import Entry
from nanopnp.gui.web.route import BIAS, BUILDING, NO_BIAS, NOT_STARTED, RUNNING, SALT, STEPS
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.interface import Context, Look
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import SHARED, Workbench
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


def _of(route: Route, study: str, step: str) -> dict[str, Any]:
    found = route.side.route(Context(project=route.project), study=study)
    assert isinstance(found, dict)
    return next(each for each in found["steps"] if each["id"] == step)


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
    assert step["held"] == "The project has no study yet."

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
    assert _said(step["lines"][0]).startswith("Keep the salt concentration of 0.15 M or")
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
    # A run that waits builds what is missing, and the step does not say that it stands. One that
    # ended before any stage left the structure as it was, tilted.
    entry = _entry(clean, name)
    clean.at("queue")
    assert clean.step("structure")["lines"] == [
        "The run loads the structure and finds its axis, so there is nothing to build first."
    ]
    for cause in ("refused", "dropped"):
        entry.status, entry.cause = "failed", cause
        assert clean.at("structure")["target"]["action"] == "save-prepared"
        assert "is not aligned with it yet" in clean.step("structure")["lines"][1]
        assert clean.done() == ["salt", "bias", "run"]


@pytest.mark.parametrize(
    ("values", "said"),
    [
        ({}, "The element sizes are already set to those of the reference model"),
        (
            {"numerics.mesh.size_scale": 5.0},
            "The size scale is 5, so the elements are larger than those of the reference model.",
        ),
        (
            {"numerics.mesh.size_scale": 0.5},
            "The size scale is 0.5, so the elements are smaller than those of the reference model.",
        ),
        (
            {"numerics.mesh.maxh_nm": 5.0},
            "Some element sizes differ from those of the reference model.",
        ),
        (
            {"numerics.mesh.wall_h_nm": 0.1},
            "Some element sizes differ from those of the reference model.",
        ),
        (
            {"numerics.mesh.wall_h_nm": 0.05},
            "The element sizes are already set to those of the reference model",
        ),
        (
            {"numerics.mesh.wall_for_concentration_M": 0.5},
            "The element sizes are already set to those of the reference model",
        ),
        (
            {"numerics.mesh.wall_for_concentration_M": 3.0},
            "Some element sizes differ from those of the reference model.",
        ),
        (
            {"numerics.mesh.size_scale": 2.0, "numerics.mesh.sizes.protein_nm": 1.0},
            "The size scale is 2, and some element sizes differ from those of the reference model.",
        ),
    ],
    ids=[
        "defaults",
        "coarser",
        "finer",
        "global",
        "wall",
        "wall-as-default",
        "salt-as-default",
        "salt",
        "both",
    ],
)
def test_ver126_i_a_mesh_with_changed_sizes_is_said_to_have_the_reference_models(
    clean: Route, ring: Path, values: dict[str, float], said: str
) -> None:
    name = clean.project.first_study(ring)
    clean.project.models.set_values("continuum", name, values)
    lines = " ".join(_of(clean, name, "mesh")["lines"])
    assert said in lines
    assert ("already set" in lines) == ("already set" in said)


def test_ver126_i_a_study_with_no_structure_file_is_not_said_to_have_one(
    clean: Route, ring: Path
) -> None:
    # A step that calls a file loaded where there is none lights a button that cannot work.
    project = clean.project
    name = project.first_study(ring)
    item = f"molecular/{name}"
    field = (item, "molecular:prepare", "structure.source.path")
    (project.root / "inputs" / ring.name).unlink()
    step = clean.at("structure")
    assert _lit(step) == field
    assert step["held"] == f"The structure file {ring.name} does not exist."

    project.models.new("molecular", "blank")
    project.studies.new("needs", "blank", name, "epnp-ns-nacl")
    step = _of(clean, "needs", "structure")
    assert _lit(step) == ("molecular/blank", *field[1:])
    assert step["held"] == "The molecular model has no structure file."

    cylinder = project.library.take("presets", "continuum", "cylinder-2nm")
    project.studies.new("own", "blank", cylinder, "epnp-ns-nacl")
    for each in ("structure", "charges"):
        step = _of(clean, "own", each)
        assert step["done"] and step["held"] is None
        assert "uses no structure" in step["lines"][0]
    assert _of(clean, "own", "mesh")["held"] == "The mesh is not built yet."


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
    shown = f"{conductance * 1e9:#.3g}"
    assert _said(last["lines"][0]) == f"The conductance is {shown} nS at 50.0 mV."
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


@pytest.mark.parametrize("moment", ["before its record is seen", "after its state is read"])
def test_ver126_i_a_run_that_ends_while_the_route_is_read_is_not_said_to_have_failed(
    solved: Route, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, moment: str
) -> None:
    # The queue's thread ended the run between two looks of one read, and a run that was solved
    # was said to have failed, or never to have started.
    project, queue = solved.project, solved.opened.bench.queue
    study = "charged-tube"
    record = project.runs.standing(study)
    assert record is not None
    kept = record.rename(tmp_path / record.name)
    entry = _entry(solved, study, status="running", run=RunModel())

    # At the end of the call, whatever it answered.
    owner, name = (
        (type(project.runs), "standing")
        if moment == "before its record is seen"
        else (route_logic, "study_blocked")
    )
    real = getattr(owner, name)

    def ends(*args: Any, **given: Any) -> object:  # noqa: ANN401 - any call's own
        found = real(*args, **given)
        if not entry.ended:
            kept.rename(record)
            assert entry.run is not None
            entry.run.directory = record
            queue.set(entry, "done")
        return found

    with monkeypatch.context() as patched:
        patched.setattr(owner, name, ends)
        found = solved.side.route(Context(project=project), study=study)
    assert entry.status == "done"
    assert isinstance(found, dict)
    steps = {each["id"]: each for each in found["steps"]}
    assert found["at"] == "queue"
    assert steps["run"]["done"]
    assert steps["queue"]["held"] == steps["conductance"]["held"] == RUNNING
    assert "without a result" not in " ".join(steps["queue"]["lines"])
    found = solved.side.route(Context(project=project), study=study)
    assert isinstance(found, dict) and found["at"] == "conductance"


class Walked:
    """A server's route, walked by the write that each step's own control sends."""

    def __init__(self, served: gui_server.Served) -> None:
        assert served.root is not None
        self.served, self.root = served, served.root
        self.sent: list[tuple[str, str]] = []

    def read(self) -> dict[str, Any]:
        """Read the route over the project's first study."""
        found = gui_server.get(self.served, "frame", "route")
        assert isinstance(found, dict)
        return found

    def step(self, step: str) -> dict[str, Any]:
        """Return the step ``step`` as the route stands now."""
        return next(each for each in self.read()["steps"] if each["id"] == step)

    def write(self, item: str, tool: str, **values: Any) -> None:  # noqa: ANN401 - a form's own
        """Send a form's write, as the page does."""
        suite = tool.partition(":")[0]
        sent = {"root": str(self.root), "item": item, "tool": tool, **values}
        gui_server.post(self.served, suite, "set", sent)

    def use(self, step: str, value: object = None) -> None:
        """Press the control the step lights, or type ``value`` in the field it lights."""
        target = self.step(step)["target"]
        given = (
            {"action": target["action"]}
            if target["field"] is None
            else {"field": target["field"], "value": value}
        )
        self.sent.append((step, target["field"] or target["action"]))
        self.write(target["item"], target["tool"], **given)

    def reaches(self, step: str, timeout_s: float) -> None:
        """Wait until the route stands at ``step``; fail with what the step before it says.

        The end of the log follows it, which alone says why a run did not start.
        """

        def there() -> bool:
            found = self.read()
            at = next(each for each in found["steps"] if each["id"] == found["at"])
            if found["at"] != step and at["held"] not in {None, BUILDING, RUNNING}:
                pytest.fail(f"{at['held']} {gui_server.log_end(self.served)}")
            return bool(found["at"] == step)

        gui_server.until(there, f"the route at {step}", timeout_s)


@pytest.mark.ci
def test_ver126_k_the_route_leads_from_a_clean_project_to_its_runs_conductance(
    tmp_path_factory: pytest.TempPathFactory, ring: Path
) -> None:
    # A step whose control writes what the next one does not see strands a new user half-way.
    servers = gui_server.Servers(tmp_path_factory)
    with servers.private(gui_server.EMPTY_PROJECT) as served:
        walk = Walked(served)
        assert walk.step("structure")["target"]["panel"] == "first-study"
        first = {"root": str(walk.root), "path": str(ring)}
        gui_server.post(served, "frame", "first-study", first)

        walk.use("structure")
        gui_server.until(
            lambda: walk.step("structure")["target"]["action"] == "build", "the prepared structure"
        )
        walk.use("structure")
        walk.reaches("charges", 60)
        walk.use("charges")
        walk.reaches("mesh", 120)
        # No step asks for it: the published mesh is too fine for a test.
        mesh = walk.step("mesh")["target"]
        for field, value in (("geometry.reservoir.radius_nm", 30), ("numerics.mesh.size_scale", 5)):
            walk.write(mesh["item"], mesh["tool"], field=field, value=value)
        walk.use("mesh")
        walk.reaches("salt", 120)
        # The preset's salt stands, so *Next* goes on with nothing typed.
        assert walk.step("salt")["held"] is None
        walk.use("bias", 0.05)
        walk.reaches("run", 30)
        walk.use("run")
        walk.reaches("conductance", 300)

        assert walk.sent == [
            ("structure", "save-prepared"),
            ("structure", "build"),
            ("charges", "build"),
            ("mesh", "build"),
            ("bias", BIAS),
            ("run", "run"),
        ]
        last = walk.step("conductance")
        assert last["held"] is None
        record = held_record(walk.root / last["target"]["run"])
        assert record is not None
        conductance = record.quantities["conductance_S"]
        assert isinstance(conductance, float)
        assert math.isfinite(conductance) and conductance > 0
        shown = f"{conductance * 1e9:#.4g}"
        assert _said(last["lines"][0]) == f"The conductance is {shown} nS at 50.00 mV."


def test_ver126_i_a_project_of_models_and_no_study_leads_to_new_study(clean: Route) -> None:
    clean.project.models.new("molecular", "alone")
    step = clean.at("structure")
    assert step["target"]["panel"] == "new-study"
    assert step["link"]["command"] == "app:new-study"
