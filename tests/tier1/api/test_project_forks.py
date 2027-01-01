"""Who uses a model, its forks, what a fork sends back, and the tidy of unused models (VER-119)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.api.case import Case
from nanopnp.api.project import Project, ProjectError
from nanopnp.api.project.models import BuiltOn, ModelUsers, SentBack
from nanopnp.io.case import CaseValidationError
from nanopnp.io.case_paths import schema_default
from nanopnp.io.models import SCHEMAS, ModelKind, leaves, read_model_file
from nanopnp.io.project import PROJECT_FILENAME, read_project
from nanopnp.validation.charged_tube import write_charged_tube
from tests.tier1.api.test_project import MOLECULAR, _identities, _named_project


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


def _body(project: Project, kind: str, name: str) -> dict[str, Any]:
    body: dict[str, Any] = yaml.safe_load(project.path(kind, name).read_text("utf-8"))
    return body


def _tube(tmp_path: Path) -> Project:
    project = Project.create(tmp_path / "project")
    project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    return project


FORKED: dict[ModelKind, str] = {
    "molecular": "tube-atoms",
    "continuum": "tube-fine",
    "physics": "tube-half",
}


def _forked_study(tmp_path: Path) -> Project:
    # The charged tube's study, named `charged-tube`, with a fork of each kind of its models.
    project = _tube(tmp_path)
    atoms = (project.root / "inputs" / "atoms.pqr").read_text("utf-8")
    (project.root / "inputs" / "moved.pqr").write_text(atoms.replace("GLU", "ASP"), "utf-8")
    for kind, name in FORKED.items():
        project.models.fork_for_study("charged-tube", kind, name)
    project.models.set_value("molecular", "tube-atoms", "inputs.pqr.path", "../../inputs/moved.pqr")
    project.models.set_value("continuum", "tube-fine", "numerics.mesh.size_scale", 4.0)
    project.models.set_value("physics", "tube-half", "electrolyte.concentration_M", 0.5)
    return project


def test_ver119_d_a_study_of_forks_keys_as_one_of_their_merged_values_and_follows_the_source(
    tmp_path: Path,
) -> None:
    project = _forked_study(tmp_path)
    models, studies = project.models, project.studies
    for kind, name in FORKED.items():
        body = _body(project, kind, name)
        assert body["variant_of"] == {"model": "charged-tube.yaml", "linked": True}, kind
    assert _body(project, "physics", "tube-half")["electrolyte"] == {"concentration_M": 0.5}
    keyed = _identities(project, studies.case("charged-tube"))
    assert {"mesh", "charge", "solve"} <= keyed.keys()
    for kind, name in FORKED.items():
        models.derive(kind, name, f"{name}-whole", {})
        assert "variant_of" not in _body(project, kind, f"{name}-whole")
        studies.set_value("charged-tube", f"models.{kind}", f"{name}-whole")
    assert _identities(project, studies.case("charged-tube")) == keyed
    for kind, name in FORKED.items():
        studies.set_value("charged-tube", f"models.{kind}", name)

    models.set_value("physics", "charged-tube", "boundary_conditions.bias_V", 0.1)
    models.set_value("physics", "charged-tube", "electrolyte.concentration_M", 2.0)
    case = studies.case("charged-tube")
    assert case.boundary_conditions.bias_V == 0.1, "the source's value reaches the fork's study"
    assert case.electrolyte.concentration_M == 0.5, "the fork's own value stays"


def test_ver119_d_a_refused_fork_for_a_study_leaves_no_fork(tmp_path: Path) -> None:
    project = _tube(tmp_path)
    study = project.path("study", "charged-tube")
    # The study is refused by its own value, whatever model it names.
    study.write_text(study.read_text("utf-8") + "numerics: {linear: nonsense}\n", "utf-8")
    before = _bytes(project)
    with pytest.raises(CaseValidationError):
        project.models.fork_for_study("charged-tube", "physics", "mine")
    assert _bytes(project) == before
    assert project.items("physics") == ("charged-tube",)


def test_ver119_d_a_forked_continuum_model_is_shown_with_its_sources_outline(
    tmp_path: Path,
) -> None:
    project = _tube(tmp_path)
    project.models.fork("continuum", "charged-tube", "tube-fine", {"numerics.mesh.size_scale": 4.0})
    project.window.open_item("continuum/tube-fine")
    case = project.models.physics_case("charged-tube")
    assert case.inputs.profile is not None, "the source's outline is drawn"
    assert case.inputs.pqr is None, "and no molecular model is read"
    assert case.numerics.mesh.size_scale == 4.0


def test_ver119_d_a_physics_model_chosen_on_a_fork_drops_the_sources_refused_corrections(
    tmp_path: Path,
) -> None:
    project = _tube(tmp_path)
    models = project.models
    corrected = "electrolyte.corrections.diffusivity.model"
    models.choose_physics("charged-tube", "epnp-ns")
    models.set_value("physics", "charged-tube", corrected, "willems2020_nacl")
    models.fork("physics", "charged-tube", "plain")
    source = project.path("physics", "charged-tube").read_bytes()
    earlier = models.choose_physics("plain", "poisson")
    project.studies.set_value("charged-tube", "models.physics", "plain")
    case = project.studies.case("charged-tube")
    assert case.physics.model == "poisson"
    assert case.electrolyte.corrections.diffusivity.model == "none"
    assert models.choose_physics("plain", "poisson") == {}, "nothing is left to change"
    assert project.path("physics", "charged-tube").read_bytes() == source

    models.set_values("physics", "plain", dict(earlier))
    assert _body(project, "physics", "plain").keys() == {"schema", "name", "variant_of"}


def test_ver119_d_a_forks_refused_value_with_no_default_of_its_own_is_written_as_none(
    tmp_path: Path,
) -> None:
    # The trans concentration's default is none, which the fork must hold itself: without it, it
    # reads the source's second reservoir under a model that has one.
    project = _tube(tmp_path)
    models, trans = project.models, "electrolyte.trans_concentration_M"
    models.set_value("physics", "charged-tube", trans, 0.5)
    for name, own in (("plain", {}), ("held", {trans: 0.25})):
        models.fork("physics", "charged-tube", name, own)
        earlier = models.choose_physics(name, "poisson")
        assert _body(project, "physics", name)["electrolyte"][trans.split(".")[1]] is None
        project.studies.set_value("charged-tube", "models.physics", name)
        assert project.studies.case("charged-tube").electrolyte.trans_concentration_M is None
        models.set_values("physics", name, dict(earlier))
        case = project.studies.case("charged-tube")
        assert case.electrolyte.trans_concentration_M == own.get(trans, 0.5)


def test_ver119_d_a_value_a_study_resets_through_a_fork_reads_its_default(tmp_path: Path) -> None:
    project = _tube(tmp_path)
    models, corrected = project.models, "electrolyte.corrections.diffusivity.model"
    models.set_value("physics", "charged-tube", corrected, "willems2020_nacl")
    models.fork_for_study("charged-tube", "physics", "plain")
    source = project.path("physics", "charged-tube").read_bytes()
    project.reset("study", "charged-tube", corrected)
    case = project.studies.case("charged-tube")
    assert case.electrolyte.corrections.diffusivity.model == "none"
    assert project.path("physics", "charged-tube").read_bytes() == source


@pytest.mark.parametrize(
    ("kind", "path", "given", "own"),
    [
        ("physics", "electrolyte.temperature_K", 310.0, 320.0),
        ("continuum", "numerics.mesh.size_scale", 4.0, 8.0),
    ],
)
def test_ver120_g_a_reset_drops_a_forks_own_value_and_defaults_the_one_it_reads(
    tmp_path: Path, kind: ModelKind, path: str, given: float, own: float
) -> None:
    project = _tube(tmp_path)
    models = project.models
    models.set_value(kind, "charged-tube", path, given)
    models.fork(kind, "charged-tube", "plain")
    follows = _body(project, kind, "plain")
    models.set_value(kind, "plain", path, own)
    models.set_values(kind, "plain", {}, resets=(path,))
    assert _body(project, kind, "plain") == follows, "it reads its source's again"
    models.set_values(kind, "plain", {}, resets=(path,))
    held = dict(leaves(read_model_file(kind, project.path(kind, "plain")).body))[path]
    assert held == schema_default(path)[1] != given


def test_ver119_j_a_fork_holds_only_what_differs_from_the_one_source_it_follows(
    tmp_path: Path,
) -> None:
    project = _tube(tmp_path)
    models = project.models
    bias, salt = "boundary_conditions.bias_V", "electrolyte.concentration_M"
    models.fork("physics", "charged-tube", "first", {bias: 0.2, salt: 0.5})
    models.fork("physics", "first", "second", {salt: 0.25})
    second = _body(project, "physics", "second")
    assert second["variant_of"] == {"model": "charged-tube.yaml", "linked": True}
    assert second["boundary_conditions"] == {"bias_V": 0.2}, "the first's own values"
    assert second["electrolyte"] == {"concentration_M": 0.25}

    models.set_value("physics", "second", bias, 0.05)
    assert "boundary_conditions" not in _body(project, "physics", "second"), "as its source's"
    models.set_value("physics", "second", salt, None)
    assert "electrolyte" not in _body(project, "physics", "second"), "it follows again"
    order = "numerics.elements.u"
    models.set_value("physics", "first", order, schema_default(order)[1])
    assert "numerics" not in _body(project, "physics", "first"), "the default its source reads"
    # An unset order of the ions follows a rule of the case, so a stated one is a choice.
    models.set_value("physics", "first", "numerics.elements.phi", "P2")
    assert _body(project, "physics", "first")["numerics"] == {"elements": {"phi": "P2"}}


def test_ver119_j_a_value_that_switches_on_a_block_its_source_lacks_is_kept(
    tmp_path: Path,
) -> None:
    project = _tube(tmp_path)
    bare = MOLECULAR.replace("charge: {ph: 7.5}\n", "").replace("name: pore", "name: bare")
    project.path("molecular", "bare").write_text(bare, "utf-8")
    project = Project.open(project.root)
    # The value is the pH's default, but a source with no charge block protonates nothing.
    default = schema_default("charge.ph")[1]
    project.models.fork("molecular", "bare", "charged", {"charge.ph": default})
    assert _body(project, "molecular", "charged")["charge"] == {"ph": default}


def test_ver119_j_a_block_set_whole_on_a_fork_reads_back_as_set(tmp_path: Path) -> None:
    project = _tube(tmp_path)
    models = project.models
    models.set_value("continuum", "charged-tube", "numerics.mesh.wall_h_nm", 0.5)
    models.fork("continuum", "charged-tube", "coarse")
    models.set_value("continuum", "coarse", "numerics.mesh", {"size_scale": 8.0})
    location = project.path("continuum", "coarse")
    mesh = read_model_file("continuum", location).body["numerics"]["mesh"]
    assert mesh == {"size_scale": 8.0, "wall_h_nm": schema_default("numerics.mesh.wall_h_nm")[1]}


def test_ver119_e_a_fork_sent_back_changes_its_source_alone_and_not_its_own_study(
    tmp_path: Path,
) -> None:
    project = _forked_study(tmp_path)
    models, studies = project.models, project.studies
    bias, salt = "boundary_conditions.bias_V", "electrolyte.concentration_M"
    models.choose_physics("charged-tube", "poisson")
    models.set_value("physics", "tube-half", bias, 0.1)
    # Beside the fork's study: one of the source, one of a fork that holds both values itself, and
    # one of a fork that holds one of them.
    models.fork("physics", "charged-tube", "both", {salt: 0.7, bias: 0.2})
    models.fork("physics", "charged-tube", "one", {salt: 0.7})
    named = {"source": "charged-tube", "both": "both", "one": "one"}
    runs = {}
    for name, physics in named.items():
        studies.new(name, "charged-tube", "charged-tube", physics)
    for name in ("charged-tube", *named):
        studies.set_value(name, "numerics.continuation", "none")
        studies.set_value(name, "outputs", ["fields"])
        run = project.session().run(studies.case(name)).directory
        runs[name] = run.relative_to(project.root).as_posix()
    keyed = _identities(project, studies.case("charged-tube"))
    before = _bytes(project)

    sent = models.send_back("physics", "tube-half", check=True)
    assert _bytes(project) == before
    assert set(sent.values) == {(salt, 1.0, 0.5), (bias, 0.05, 0.1)}
    assert sent.studies == ("source", "one")
    assert set(sent.runs) == {runs["source"], runs["one"]}

    assert models.send_back("physics", "tube-half") == sent
    after = _bytes(project)
    source, fork = (project.path("physics", name) for name in ("charged-tube", "tube-half"))
    assert before.keys() == after.keys()
    assert {path for path in after if after[path] != before[path]} == {source, fork}
    written = dict(leaves(yaml.safe_load(after[source])))
    earlier = dict(leaves(yaml.safe_load(before[source])))
    assert {path for path in written if written[path] != earlier.get(path)} == {salt, bias}
    assert earlier.keys() == written.keys()
    assert _body(project, "physics", "tube-half").keys() == {"schema", "name", "variant_of"}
    assert _identities(project, studies.case("charged-tube")) == keyed
    stale = {name for name, run in runs.items() if project.runs.staleness(run).stale}
    assert stale == {"source", "one"}, "as it was named before the write"
    assert models.send_back("physics", "tube-half") == SentBack(), "nothing is left to send"


def test_ver119_e_a_source_that_refuses_the_values_leaves_both_files(tmp_path: Path) -> None:
    project = _forked_study(tmp_path)
    models = project.models
    # The range the source lists its concentration with holds its own 1.0 M and not the fork's.
    salt = "electrolyte.concentration_M"
    models.set_exposed("physics", "tube-half", salt, True)
    models.set_exposed("physics", "charged-tube", salt, True, span=(0.9, 2.0))
    before = _bytes(project)
    for check in (True, False):
        with pytest.raises(CaseValidationError):
            models.send_back("physics", "tube-half", check=check)
    assert _bytes(project) == before


def test_ver119_e_a_fork_sends_back_a_value_only_its_own_range_holds(tmp_path: Path) -> None:
    # The fork's range holds its own 0.5 M and not its source's 1.0 M, which the send replaces.
    project = _forked_study(tmp_path)
    models, salt = project.models, "electrolyte.concentration_M"
    models.set_exposed("physics", "tube-half", salt, True, span=(0.1, 0.6))
    sent = models.send_back("physics", "tube-half", check=True)
    assert models.send_back("physics", "tube-half") == sent
    read = {
        name: read_model_file("physics", project.path("physics", name)).body
        for name in ("charged-tube", "tube-half")
    }
    assert read["tube-half"] == read["charged-tube"]
    assert read["charged-tube"]["electrolyte"]["concentration_M"] == 0.5


def test_ver119_j_an_edit_of_a_source_that_would_leave_a_fork_unreadable_writes_nothing(
    tmp_path: Path,
) -> None:
    project = _forked_study(tmp_path)
    models = project.models
    salt, bias = "electrolyte.concentration_M", "boundary_conditions.bias_V"
    models.set_exposed("physics", "charged-tube", salt, True)
    models.fork("physics", "charged-tube", "ranged")
    models.set_exposed("physics", "ranged", bias, True, span=(0.0, 0.1))
    before = _bytes(project)
    # The list the fork reads, against its own 0.5 M; and its own list, against the source's bias.
    with pytest.raises(CaseValidationError, match="The linked copy tube-half"):
        models.set_exposed("physics", "charged-tube", salt, True, span=(0.9, 2.0))
    with pytest.raises(CaseValidationError, match="The linked copy ranged"):
        models.set_value("physics", "charged-tube", bias, 0.2)
    models.set_value("physics", "tube-half", bias, 0.2)
    before[project.path("physics", "tube-half")] = _bytes(project)[
        project.path("physics", "tube-half")
    ]
    for check in (True, False):
        with pytest.raises(CaseValidationError, match="The linked copy ranged"):
            models.send_back("physics", "tube-half", check=check)
    assert _bytes(project) == before
