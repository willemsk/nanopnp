"""The project by study and the Library's Python side, over the state ``shared`` (VER-120)."""

from __future__ import annotations

import shutil
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.paths import PRESETS_DIR, library_root
from nanopnp.gui.web.runs import sweep_file
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.interface import Context, Look
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import SHARED, Workbench
from nanopnp.gui.workbench.suites.library import FORM_TOPICS, TOPICS, LibrarySide
from nanopnp.gui.workbench.suites.molecular import NO_STRUCTURE, PQR_HELD, SOURCE, MolecularSide
from nanopnp.gui.workbench.suites.study import StudySide
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.models import ModelKind
from nanopnp.io.runs import read_record
from nanopnp.io.store import LOCKS
from nanopnp.physics.registry import declaration
from tests import TESTS
from tests.gui.gui_heard import Call, redrawn
from tests.gui.gui_named import Named
from tests.gui.gui_server import fixture_project

SALT = "electrolyte.concentration_M"
TUBE = "charged-tube"
SHOWN = {
    TUBE: (TUBE, TUBE, TUBE),
    "second": ("blank", "cylinder-2nm", TUBE),
    "third": (TUBE, TUBE, "nacl-fork"),
}
"""Each study's molecular, continuum and physics models, as the state's list of calls names them."""


def _files(root: Path) -> dict[Path, bytes]:
    # A change holds the project's lock file, which no change of the project's files is.
    files = (path for path in root.rglob("*") if path.is_file())
    return {path: path.read_bytes() for path in files if path.parent.name != LOCKS}


@pytest.fixture(scope="module")
def shared(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fixture_project(tmp_path_factory, SHARED)


class Bench:
    def __init__(self, root: Path) -> None:
        self.project = Project.open(root)
        self.opened = Opened(Workbench("shared", project=self.project))
        self.frame = FrameSide(self.opened, lambda: None)
        self.library = LibrarySide(self.opened)
        self.root = str(self.project.root)

    def context(self) -> Context:
        return Context(project=self.project, tab="one")

    def rows(self, node: str = "library/sources:all") -> dict[tuple[str, str, str], list[str]]:
        """Return each row of a node's table by its source, kind and name."""
        scene = self.library.models(self.context(), item=node)
        assert isinstance(scene, dict)
        found: dict[tuple[str, str, str], list[str]] = {}
        for key, row in zip(scene["keys"], scene["rows"], strict=True):
            source, kind, name = key.split("/")
            found[source, kind, name] = row
        assert len(found) == len(scene["rows"])
        return found

    def counts(self) -> dict[str, int | None]:
        tree = self.library.tree(self.context())
        assert isinstance(tree, dict)
        return {node["id"]: node["count"] for each in tree["branches"] for node in each["nodes"]}

    def form(self, node: str) -> list[dict[str, Any]]:
        found = self.library.form(self.context(), node)
        assert isinstance(found, dict)
        sections: list[dict[str, Any]] = found["sections"]
        return sections

    def written(self, write: Callable[[Context], object]) -> object:
        """Run a write as the server does; its undo and redo put every file back as they say."""
        history, context = self.opened.history(), self.context()
        assert history is not None
        before, steps = _files(self.project.root), len(history.done)
        with history.recording(context):
            answer = write(context)
        after = _files(self.project.root)
        assert after != before
        assert len(history.done) == steps + 1, "one step"
        history.undo(self.opened, self.context())
        assert _files(self.project.root) == before
        history.redo(self.opened, self.context())
        assert _files(self.project.root) == after
        return answer

    def refused(self, write: Callable[[Context], object], match: str) -> None:
        """Run a write that is refused: it leaves no step, and every file as it was."""
        history, context = self.opened.history(), self.context()
        assert history is not None
        before, steps = _files(self.project.root), len(history.done)
        with (
            pytest.raises((InvalidValueError, UnknownNameError), match=match),
            history.recording(context),
        ):
            write(context)
        assert _files(self.project.root) == before
        assert len(history.done) == steps

    def tree(self) -> dict[str, Any]:
        found = self.frame.tree(self.context())
        assert isinstance(found, dict)
        return found

    def marks(self, look: Look | None = None) -> dict[str, Any]:
        found = self.frame.marks(Context(project=self.project, look=look or Look()))
        assert isinstance(found, dict)
        return found


@pytest.fixture
def bench(shared: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Bench]:
    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    monkeypatch.setenv("NANOPNP_LIBRARY", str(tmp_path / "library"))
    root = tmp_path / "project"
    shutil.copytree(shared, root)
    yield Bench(root)


def _users(tree: dict[str, Any]) -> dict[str, int | None]:
    return {
        model["item"]: model["users"]
        for study in tree["studies"]
        for model in study["models"].values()
        if model["item"] is not None
    }


def test_ver120_c_the_tree_lists_each_study_with_its_models_and_the_unused_count(
    bench: Bench,
) -> None:
    project = bench.project
    tree = bench.tree()
    assert (
        [study["name"] for study in tree["studies"]] == list(SHOWN) == list(project.items("study"))
    )
    for study in tree["studies"]:
        models = study["models"]
        names = tuple(models[kind]["name"] for kind in ("molecular", "continuum", "physics"))
        assert names == SHOWN[study["name"]]
        assert [kind for kind in models if models[kind]["fork"]] == (
            ["physics"] if study["name"] == "third" else []
        )
        assert not study["refused"]
    assert [study["sweep"] for study in tree["studies"]] == [True, False, False]
    assert all(study["paired"] for study in tree["studies"])
    assert _users(tree) == {
        f"molecular/{TUBE}": 2,
        f"continuum/{TUBE}": 2,
        # The third study names a fork of it.
        f"physics/{TUBE}": 3,
        "molecular/blank": 1,
        "continuum/cylinder-2nm": 1,
        "physics/nacl-fork": 1,
    }
    assert tree["unused"] == len(project.models.unused()) == 1
    project.models.set_built_with(TUBE, "blank")
    assert [study["paired"] for study in bench.tree()["studies"]] == [False, True, False]

    # A model of another folder is named by its file, and is no item.
    outside = project.root.parent / "elsewhere.yaml"
    outside.write_bytes(project.path("physics", TUBE).read_bytes())
    study = project.path("study", "second")
    body = yaml.safe_load(study.read_text("utf-8"))
    body["models"]["physics"] = str(outside)
    study.write_text(yaml.safe_dump(body, sort_keys=False), "utf-8")
    named = bench.tree()["studies"][1]["models"]["physics"]
    assert (named["name"], named["item"], named["users"]) == ("elsewhere.yaml", None, None)


@pytest.mark.parametrize("broken", ["study", "sweep"])
def test_ver120_c_a_file_that_is_not_yaml_leaves_every_study_listed_and_the_counts_unknown(
    bench: Bench, broken: str
) -> None:
    project = bench.project
    # The first study's sweep, or the second study, whose models then are unknown too.
    path = sweep_file(project, TUBE) if broken == "sweep" else project.path("study", "second")
    path.write_text("models: [\n", "utf-8")
    tree = bench.tree()
    assert [study["name"] for study in tree["studies"]] == list(SHOWN)
    assert tree["unused"] is None
    assert set(_users(tree).values()) == {None}
    if broken == "study":
        second = tree["studies"][1]
        assert (second["models"], second["refused"]) == ({}, True)


def test_ver120_c_a_project_with_no_study_counts_no_model_unused(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "models")
    project.models.new("physics", "one")
    tree = Bench(project.root).tree()
    assert (tree["studies"], tree["unused"]) == ([], None)


def test_ver120_c_the_marks_are_the_run_records_counts_and_the_newest_runs_current(
    bench: Bench,
) -> None:
    project, look = bench.project, Look(figures=5)
    before = bench.marks(look)
    every = [
        (kind, name)
        for kind in ("molecular", "continuum", "physics")
        for name in project.items(kind)
    ]
    assert before["models"].keys() == {f"{kind}/{name}" for kind, name in every}
    for kind, name in every:
        mark, impact = before["models"][f"{kind}/{name}"], project.models.impact(kind, name)
        assert mark["studies"] == list(project.models.studies_of(kind, name)), name
        assert mark["runs"] == len(impact.runs), name
    assert before["models"][f"physics/{TUBE}"]["runs"] == 3, "the run and its sweep's two points"
    assert before["models"]["physics/nacl-fork"]["runs"] == 0

    (run,) = project.runs.of(TUBE)
    current = read_record(run).quantities["current_A"]
    assert before["studies"][TUBE]["headline"] == look.text(current, "ampere")
    assert before["studies"][TUBE]["stale"] == 0
    assert before["studies"]["second"]["headline"] is None

    project.models.set_value("physics", TUBE, SALT, 0.7)
    after = bench.marks(look)
    assert after["studies"][TUBE]["stale"] == len(project.runs.stale(TUBE)) == 3
    assert after["models"][f"physics/{TUBE}"]["runs"] == 0, "a run already stale is not counted"
    assert after["studies"][TUBE]["headline"] == look.text(current, "ampere")

    # A run whose own files do not agree leaves its study, and the models it recorded, unmarked.
    manifest = run / MANIFEST_FILENAME
    manifest.write_text(manifest.read_text("utf-8").replace(TUBE, "changed"), "utf-8")
    broken = bench.marks(look)
    assert broken["studies"].keys() == {"second", "third"}
    assert "molecular/blank" in broken["models"]


def test_ver120_c_the_librarys_folder_is_held_while_the_variable_names_it(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    def held() -> str | None:
        rows = bench.frame.listed_settings(bench.context())
        assert isinstance(rows, list)
        found: str | None = next(row["held"] for row in rows if row["id"] == "library_folder")
        return found

    assert held() is not None
    with pytest.raises(InvalidValueError, match="NANOPNP_LIBRARY"):
        bench.frame.setting(bench.context(), "library_folder", "/elsewhere")
    monkeypatch.delenv("NANOPNP_LIBRARY")
    assert held() is None


SODIUM = [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}]
POTASSIUM = [{"name": "K+", "z": 1}, {"name": "Cl-", "z": -1}]
STRUCTURE = {"source": {"path": "../../inputs/pore.pdb"}, "symmetry": {"point_group": "C12"}}
LINES: Mapping[tuple[str, str], tuple[dict[str, Any], str]] = {
    ("physics", "salt"): (
        {
            "electrolyte": {"species": SODIUM, "concentration_M": 0.15},
            "physics": {"model": "epnp-ns"},
        },
        "ePNP-NS, NaCl, 0.15 M",
    ),
    ("physics", "other-salt"): (
        {
            "electrolyte": {"species": POTASSIUM, "concentration_M": 1.0},
            "physics": {"model": "pnp"},
        },
        "PNP, KCl, 1 M",
    ),
    ("physics", "two-to-one"): (
        {
            "electrolyte": {
                "species": [{"name": "Ca2+", "z": 2}, {"name": "Cl-", "z": -1}],
                "concentration_M": 1.0,
            },
        },
        "ePNP-NS, CaCl₂, 1 M",
    ),
    ("physics", "gradient"): (
        {
            "electrolyte": {
                "species": SODIUM,
                "concentration_M": 0.15,
                "trans_concentration_M": 1.0,
            },
            "physics": {"model": "pnp-ns"},
        },
        "PNP-NS, NaCl, 0.15 M cis, 1 M trans",
    ),
    ("physics", "no-ions"): (
        {
            "electrolyte": {"species": SODIUM, "concentration_M": 0.15},
            "physics": {"model": "poisson"},
        },
        "Poisson, NaCl",
    ),
    ("physics", "just-made"): ({}, "ePNP-NS, salt not set"),
    ("continuum", "built"): (
        {"numerics": {"mesh": {"maxh_nm": 1.5}}},
        "built on charged-tube, mesh 1.5 nm",
    ),
    ("continuum", "scaled"): (
        {"numerics": {"mesh": {"size_scale": 2.0}}},
        "built on charged-tube, mesh size \u00d7 2",
    ),
    ("continuum", "drawn"): (
        {"geometry": {"pore": {"shape": "cylinder", "radius_nm": 1.7}}},
        "own pore, cylinder, 1.7 nm, mesh size \u00d7 1",
    ),
    ("continuum", "outlined"): (
        {"inputs": {"profile": {"path": "../../inputs/wall.yaml"}}},
        "own profile, wall.yaml, mesh size \u00d7 1",
    ),
    ("molecular", "charged"): (
        {"structure": STRUCTURE, "charge": {"ph": 4.5}},
        "pore.pdb, pH 4.5",
    ),
    ("molecular", "neutral"): ({"structure": STRUCTURE}, "pore.pdb, no charge"),
    ("molecular", "atoms"): (
        {"inputs": {"pqr": {"path": "../../inputs/pore.pqr"}}},
        "pore.pqr, a PQR file",
    ),
    ("molecular", "none"): ({}, "no structure"),
}
"""A model's own values, and the line the Library writes of it, by its kind and name."""

VERSIONS = {"molecular": "v0.6", "continuum": "v0.6", "physics": "v0.10"}


def _add(root: Path, kind: str, name: str, body: Mapping[str, Any]) -> None:
    head = {"schema": f"nanopnp/{kind}-model/{VERSIONS[kind]}", "name": name}
    path = root / "models" / kind / f"{name}.yaml"
    path.write_text(yaml.safe_dump({**head, **body}, sort_keys=False), "utf-8")


def _plain(text: str) -> str:
    # A number stands a narrow space from its unit.
    return text.replace("\u202f", " ")


def test_ver120_e_the_table_says_what_each_model_is_from_its_own_values(bench: Bench) -> None:
    for (kind, name), (body, _) in LINES.items():
        _add(bench.project.root, kind, name, body)
    held = Bench(bench.project.root)
    rows = held.rows()
    assert {key: _plain(rows["project", *key][1]) for key in LINES} == {
        key: line for key, (_, line) in LINES.items()
    }
    assert rows["project", "physics", "nacl-fork"][1] == f"linked copy of {TUBE}, 1 value changed"
    held.project.models.fork("physics", TUBE, "warm", {SALT: 0.2, "boundary_conditions.bias_V": 0})
    warm = held.rows()["project", "physics", "warm"]
    assert warm[1] == f"linked copy of {TUBE}, 2 values changed"


def test_ver120_e_a_continuum_model_with_nothing_to_build_on_has_no_outline(tmp_path: Path) -> None:
    project = Project.create(tmp_path / "models")
    project.models.new("continuum", "alone")
    line = Bench(project.root).rows()["project", "continuum", "alone"][1]
    assert _plain(line) == "no outline yet, mesh size \u00d7 1"


def test_ver120_e_a_study_that_does_not_read_hides_no_continuum_models_own_line(
    bench: Bench,
) -> None:
    bench.project.models.new("continuum", "bare")
    before = bench.rows()
    bench.project.path("study", TUBE).write_text("models: [\n", "utf-8")
    after = bench.rows()
    drawn = ("project", "continuum", TUBE)
    assert after[drawn][1] == before[drawn][1], "a model with an outline is built on no other"
    assert _plain(after["project", "continuum", "bare"][1]).startswith("molecular model not known")


def test_ver120_e_the_table_holds_every_model_and_each_count_is_its_rows(bench: Bench) -> None:
    project = bench.project
    project.library.save("physics", TUBE)
    rows = bench.rows()
    assert set(rows) == {(m.source, m.kind, m.name) for m in project.library.models()}
    scene = bench.library.models(bench.context(), item="library/sources:all")
    assert isinstance(scene, dict)
    titles = ["Molecular models", "Continuum models", "Physics models"]
    assert list(dict.fromkeys(scene["groups"])) == titles
    assert scene["groups"] == sorted(scene["groups"], key=titles.index), "one run of rows a kind"

    counts = bench.counts()
    assert counts == {node: len(bench.rows(node)) for node in counts}
    assert counts["library/sources:project"] == 7
    assert counts["library/sources:user"] == 1
    assert set(bench.rows("library/use:unused")) == {("project", "physics", "spare")}

    assert rows["project", "physics", "nacl-fork"][2:] == ["third", "in use", "this project"]
    assert rows["project", "physics", TUBE][2:] == [
        "3 studies",
        "in use",
        "this project, from my library, version 1",
    ]
    assert rows["project", "physics", "spare"][2:4] == ["", "unused"]
    assert rows["presets", "continuum", "cylinder-2nm"][2:] == ["", "copied", "nanopnp, version 1"]
    assert rows["presets", "physics", "pnp-nacl"][3] == ""


def test_ver120_e_the_matrix_holds_a_dot_exactly_where_a_study_names_a_model(
    bench: Bench,
) -> None:
    found = bench.library.matrix(bench.context())
    assert isinstance(found, dict)
    assert found["studies"] == list(SHOWN)
    dots = {
        (group["kind"], model["name"], study)
        for group in found["groups"]
        for model in group["models"]
        for study in model["used"]
    }
    kinds = ("molecular", "continuum", "physics")
    assert dots == {
        (kind, name, study)
        for study, names in SHOWN.items()
        for kind, name in zip(kinds, names, strict=True)
    }
    listed = {model["item"] for group in found["groups"] for model in group["models"]}
    assert listed == {f"{kind}/{name}" for kind in kinds for name in bench.project.items(kind)}


def test_ver120_e_a_refused_library_leaves_the_project_and_the_shipped_models(
    bench: Bench, tmp_path: Path
) -> None:
    shelf = tmp_path / "library"
    shelf.mkdir()
    (shelf / "nanopnp-project.yaml").write_text("schema: something-else\n", "utf-8")
    assert {source for source, _, _ in bench.rows()} == {"project", "presets"}
    assert bench.counts()["library/sources:user"] is None
    scene = bench.library.models(bench.context(), item="library/sources:user")
    assert isinstance(scene, dict)
    assert scene["rows"] == [] and "My library is not listed" in scene["notes"][0]
    chooser = bench.library.choices(bench.context(), "second", "physics")
    assert isinstance(chooser, dict)
    refusals = {each["id"]: each["refusal"] for each in chooser["sources"]}
    assert refusals.pop("user")
    assert set(refusals.values()) == {None}
    assert {each["source"] for each in chooser["models"]} == {"project", "presets"}


def test_ver120_e_a_project_with_no_study_calls_no_model_unused(
    bench: Bench, tmp_path: Path
) -> None:
    bench.project.library.save("physics", TUBE)
    bench.frame.open_library(bench.context())
    held = Bench(tmp_path / "library")
    assert held.rows("library/sources:project")["project", "physics", TUBE][3] == ""
    assert held.counts()["library/use:unused"] is None
    assert held.rows("library/use:unused") == {}
    held.refused(
        lambda context: held.library.tidy(context, held.root, [f"physics/{TUBE}"]),
        "has no study",
    )


def test_ver120_e_the_chooser_lists_what_differs_and_that_continuation_stays_off(
    bench: Bench,
) -> None:
    project = bench.project

    def compared(study: str, source: str, name: str) -> dict[str, Any]:
        found = bench.library.differences(bench.context(), study, "physics", source, name)
        assert isinstance(found, dict)
        return found

    rows = compared("second", "project", "nacl-fork")
    assert [(row["path"], [_plain(v) for v in row["values"]]) for row in rows["rows"]] == [
        (SALT, ["1 M", "500 mM"])
    ]
    # Two values that differ past the figures shown never read alike.
    project.models.set_value("physics", "nacl-fork", SALT, 1.0004)
    [near] = compared("second", "project", "nacl-fork")["rows"]
    assert [_plain(value) for value in near["values"]] == ["1 M", "1.0004 M"]
    listed = project.library.differences("physics", TUBE, "epnp-ns-nacl", source="presets")
    shown = compared("second", "presets", "epnp-ns-nacl")
    assert [row["path"] for row in shown["rows"]] == [path for path, _, _ in listed]
    assert shown["ladder_off"] is None
    project.studies.set_value("second", "numerics.continuation", "none")
    assert compared("second", "presets", "epnp-ns-nacl")["ladder_off"]
    assert compared("second", "presets", "pnp-nacl")["ladder_off"] is None
    # The same candidate composed takes no ladder, so nothing is off for it (VER-127).
    assert compared("second", "project", "nacl-fork")["ladder_off"]
    model = str(project.models.physics_case("nacl-fork").physics.model)
    without = [term.name for term in declaration(model).terms if term.name != "Advection"]
    project.models.set_value("physics", "nacl-fork", "physics.terms", without)
    composed = compared("second", "project", "nacl-fork")
    assert composed["ladder_off"] is None
    (terms,) = [row for row in composed["rows"] if row["path"] == "physics.terms"]
    assert terms["values"] == ["not set", ", ".join(without)]


def test_ver120_e_the_choosers_sources_count_the_models_it_lists_and_one_is_in_use(
    bench: Bench,
) -> None:
    found = bench.library.choices(bench.context(), "second", "physics")
    assert isinstance(found, dict)
    models = bench.project.library.models()
    listed = {(m.source, m.name) for m in models if m.kind == "physics"}
    assert {(each["source"], each["name"]) for each in found["models"]} == listed
    counts = {each["id"]: each["count"] for each in found["sources"]}
    for source in ("project", "user", "presets"):
        assert counts[source] == len([each for each in listed if each[0] == source]), source
    assert counts["all"] == len(listed)
    assert counts["user"] == 0
    in_use = [each["key"] for each in found["models"] if each["current"]]
    assert in_use == [found["current"]["key"]] == [f"project/physics/{TUBE}"]


def test_ver120_f_the_ladder_turned_on_in_setup_is_one_step_and_its_note_says_it_is_off(
    bench: Bench,
) -> None:
    study, item = StudySide(bench.opened), "study/second"

    def said() -> list[str]:
        form = study.pane(bench.context(), item, "study:setup")
        assert isinstance(form, dict)
        notes = [note for section in form["sections"] for note in section["notes"]]
        return [line for note in notes if note["id"] == "ladder-off" for line in note["lines"]]

    def held() -> object:
        path = bench.project.path("study", "second")
        return yaml.safe_load(path.read_text("utf-8")).get("numerics", {}).get("continuation")

    assert said() == []
    # A model that admits no ladder turns continuation off, and nothing is said of it.
    bench.library.use(bench.context(), bench.root, "second", "physics", "presets", "pnp-nacl")
    assert (held(), said()) == ("none", [])
    # Given the first model again, the study keeps it off, and says so.
    bench.library.use(bench.context(), bench.root, "second", "physics", "project", TUBE)
    assert (held(), said()) == ("none", ["Continuation is off for this study."])
    bench.written(lambda c: study.set(c, bench.root, item, "study:setup", action="ladder-on"))
    assert (held(), said()) == (None, [])


def test_ver120_f_each_write_of_a_model_or_a_study_is_undone_and_redone_whole(
    bench: Bench,
) -> None:
    project, library, root = bench.project, bench.library, bench.root
    presets = _files(PRESETS_DIR)

    def act(key: str, action: str) -> None:
        def write(context: Context) -> object:
            library.pick(context, root, key)
            return library.act(context, root, action=action)

        bench.written(write)

    act(f"project/physics/{TUBE}", "fork")
    assert f"{TUBE}-copy" in project.items("physics")
    bench.written(lambda c: bench.frame.fork_for_study(c, "second", "physics", root=root))
    assert project.models.studies_of("physics", f"{TUBE}-second") == ("second",)

    act("project/physics/nacl-fork", "send-back")
    assert project.studies.case(TUBE).electrolyte.concentration_M == 0.5

    act("presets/physics/pnp-nacl", "take")
    assert "pnp-nacl" in project.items("physics")

    # The library's copy stays: the project alone is put back.
    act(f"project/physics/{TUBE}", "save")
    assert Project.open(library_root()).items("physics") == (TUBE,)

    bench.written(lambda c: library.assign(c, root, "second", "continuum/charged-tube"))
    assert project.models.studies_of("continuum", TUBE) == (TUBE, "second", "third")

    bench.written(lambda c: bench.frame.clone_study(c, "third", "fourth", root=root))
    assert project.items("study") == (*SHOWN, "fourth")
    assert _files(PRESETS_DIR) == presets


def test_ver120_f_tidy_deletes_the_ticked_models_in_one_step(bench: Bench) -> None:
    project, library, root = bench.project, bench.library, bench.root
    project.models.new("molecular", "alone")
    project.models.new("continuum", "over")
    project.models.set_built_with("over", "alone")
    project.models.new("physics", "kept")
    unused = [f"{kind}/{name}" for kind, name in project.models.unused()]
    assert set(unused) == {"molecular/alone", "continuum/over", "physics/spare", "physics/kept"}

    form = bench.form("library/use:unused")[-1]
    assert [row["id"] for row in form["tables"][0]["rows"]] == unused
    library.act(bench.context(), root, field="tick|physics/kept", value=False)
    asked = next(
        action
        for section in bench.form("library/use:unused")
        for action in section["actions"]
        if action["id"].startswith("tidy|")
    )
    tidy = asked["id"]
    assert asked["confirm"].startswith("Delete 3 models that no study uses: ")
    assert "kept" not in asked["confirm"]
    # Unused only since the question was asked, so not among the models it named.
    project.models.new("physics", "since")
    bench.written(lambda context: library.act(context, root, action=tidy))
    assert project.models.unused() == (("physics", "kept"), ("physics", "since"))
    bench.refused(lambda context: library.tidy(context, root, [f"physics/{TUBE}"]), "is used by")


def test_ver126_h_a_tidy_leaves_nothing_held_of_the_models_it_deletes(bench: Bench) -> None:
    project, named = bench.project, Named(bench.opened)
    gone: list[tuple[ModelKind, str]] = [("molecular", "alone"), ("physics", "spare")]
    project.models.new("molecular", "alone")
    for kind, name in gone:
        assert named.fill(project.root, kind, name)
    ticks = named.sides[LibrarySide]._shown[project.root, "one"].unticked
    ticks.add(f"physics/{TUBE}")
    bench.library.tidy(bench.context(), bench.root, [f"{kind}/{name}" for kind, name in gone])
    for kind, name in gone:
        assert named.held(project.root, kind, name) == set(), name
    kept = named.sides[LibrarySide]._shown[project.root, "one"].unticked
    assert kept == {f"physics/{TUBE}"}, "another model's tick stays"


def test_ver126_h_a_model_taken_or_forked_shows_nothing_of_an_earlier_one(bench: Bench) -> None:
    # Another program had deleted the earlier model while the project was not followed.
    root, library, named = bench.project.root, bench.library, Named(bench.opened)

    def act(key: str, action: str) -> None:
        library.pick(bench.context(), bench.root, key)
        library.act(bench.context(), bench.root, action=action)

    assert named.fill(root, "physics", "pnp-nacl")
    act("presets/physics/pnp-nacl", "take")
    assert "pnp-nacl" in bench.project.items("physics")
    assert named.held(root, "physics", "pnp-nacl") == set()
    # Taken again, the model is the one the project holds, and keeps what is held of it.
    before = named.fill(root, "physics", "pnp-nacl")
    act("presets/physics/pnp-nacl", "take")
    assert named.held(root, "physics", "pnp-nacl") == before
    named.fill(root, "physics", f"{TUBE}-copy")
    act(f"project/physics/{TUBE}", "fork")
    assert f"{TUBE}-copy" in bench.project.items("physics")
    assert named.held(root, "physics", f"{TUBE}-copy") == set()


def test_ver126_p_a_library_a_save_makes_keeps_nothing_held_of_an_earlier_one(
    bench: Bench, tmp_path: Path
) -> None:
    folder, named = (tmp_path / "library").resolve(), Named(bench.opened)
    assert named.fill(folder, "physics", TUBE)
    assert named.fill(bench.project.root, "physics", TUBE)
    bench.library.pick(bench.context(), bench.root, f"project/physics/{TUBE}")
    bench.library.act(bench.context(), bench.root, action="save")
    assert named.of_folder(folder) == set()
    assert named.of_folder(bench.project.root), "the open project keeps what is held for it"
    assert named.fill(folder, "physics", TUBE)
    bench.library.act(bench.context(), bench.root, action="save|replace")
    assert named.of_folder(folder), "the library stands, and what is held of it"


def test_ver120_f_a_model_the_library_came_to_hold_is_replaced_only_once_asked(
    bench: Bench,
) -> None:
    project, library, root = bench.project, bench.library, bench.root
    key = f"project/physics/{TUBE}"

    def save() -> dict[str, Any]:
        library.pick(bench.context(), root, key)
        listed = (
            each for part in bench.form("library/sources:project") for each in part["actions"]
        )
        return next(each for each in listed if each["id"].partition("|")[0] == "save")

    unasked = save()
    assert unasked["confirm"] is None
    project.library.save("physics", "nacl-fork", as_name=TUBE)
    before = _files(library_root())
    bench.refused(lambda c: library.act(c, root, action=unasked["id"]), "Nothing was saved")
    assert _files(library_root()) == before

    asked = save()
    assert asked["confirm"]
    bench.written(lambda c: library.act(c, root, action=asked["id"]))
    kept = Project.open(library_root()).path("physics", TUBE)
    assert _leaf(yaml.safe_load(kept.read_text("utf-8")), SALT) != 0.5


def test_ver120_f_an_update_is_taken_by_its_ticked_rows_and_whole(bench: Bench) -> None:
    project, library, root = bench.project, bench.library, bench.root
    project.library.save("physics", TUBE)
    source = Project.open(library_root())
    bias = "boundary_conditions.bias_V"
    source.models.set_values("physics", TUBE, {SALT: 0.3, bias: 0.02})
    item = f"physics/{TUBE}"
    assert bench.counts()["library/use:updates"] == 1

    form = bench.form("library/use:updates")[-1]
    assert {row["id"] for row in form["tables"][0]["rows"]} == {f"{item}|{SALT}", f"{item}|{bias}"}
    library.act(bench.context(), root, field=f"take-row|{item}|{bias}", value=False)
    bench.written(lambda context: library.act(context, root, action=f"update|{item}"))
    case = project.models.physics_case(TUBE)
    assert case.electrolyte.concentration_M == 0.3
    assert case.boundary_conditions.bias_V == 0.05
    bench.written(lambda context: library.take_update(context, root, item))
    assert project.models.physics_case(TUBE).boundary_conditions.bias_V == 0.02
    assert bench.counts()["library/use:updates"] == 0


def test_ver120_f_the_choosers_use_is_one_step_and_a_refused_one_leaves_no_copy(
    bench: Bench,
) -> None:
    project, library, root = bench.project, bench.library, bench.root
    queue = bench.opened.bench.queue
    bench.written(lambda c: library.use(c, root, "second", "physics", "project", "nacl-fork"))
    assert SHOWN["third"][2] == bench.tree()["studies"][1]["models"]["physics"]["name"]
    bench.written(lambda c: library.use(c, root, "second", "physics", "presets", "pnp-nacl"))
    assert "pnp-nacl" in project.items("physics")
    assert project.studies.case("second").numerics.continuation == "none"
    assert any("turned continuation off for study second" in line for line in queue.log)

    # The study overrides the pore the model taken does not draw, so the two form no case.
    project.library.save("continuum", TUBE, as_name="shelved")
    project.studies.set_value("second", "geometry.pore.radius_nm", 1.5)
    bench.refused(lambda c: library.use(c, root, "second", "continuum", "user", "shelved"), "Pore")
    assert "shelved" not in project.items("continuum")


def test_ver120_f_a_study_that_is_not_utf8_refuses_the_choosers_use(bench: Bench) -> None:
    # Text of another encoding is a file that does not read, as one that is not YAML is.
    study = bench.project.path("study", "second")
    study.write_bytes(b"# 0.05 \xb5m\n" + study.read_bytes())
    assert bench.tree()["studies"][1]["models"] == {}
    bench.refused(
        lambda c: bench.library.use(c, bench.root, "second", "physics", "project", "nacl-fork"),
        "not readable",
    )


def test_ver120_e_a_model_picked_from_elsewhere_shows_the_node_that_holds_it(bench: Bench) -> None:
    library, context = bench.library, bench.context()
    unused = "library/use:unused"
    library.pick(context, bench.root, "project/physics/spare", unused)
    tree = library.tree(context)
    assert isinstance(tree, dict)
    assert (tree["shown"], tree["picked"]) == (unused, True)
    # With none named, the node shown stays.
    library.pick(context, bench.root, f"project/physics/{TUBE}")
    assert library.tree(context)["shown"] == unused  # type: ignore[index]


FORKED = [
    ("prepare", "structure.symmetry.point_group", "C12", "C24"),
    ("prepare", "structure.source.chains", "A,B,C,D,E,F,G,H,I,J,K,L", None),
    ("ensemble", "structure.ensemble.frames.count", 3, None),
    ("protonation", "charge.ph", 6.0, 5.0),
]
"""A value of each of Molecular's three tools a fork sets, with its source's own, None for none."""


def _leaf(body: Mapping[str, Any], path: str) -> object:
    found: Any = body
    for part in path.split("."):
        found = found.get(part) if isinstance(found, Mapping) else None
    return found


def _fields(form: object) -> dict[str, dict[str, Any]]:
    assert isinstance(form, dict)
    return {field["id"]: field for section in form["sections"] for field in section["fields"]}


def _note_ids(form: object) -> list[str]:
    assert isinstance(form, dict)
    return [note["id"] for section in form["sections"] for note in section["notes"]]


@pytest.fixture
def structured(bench: Bench) -> MolecularSide:
    """Give ``blank`` a structure and a pH of 5, and fork it as ``forked``."""
    side = MolecularSide(bench.opened)
    entry = TESTS / "data" / "structures" / "2wcd.pdb.gz"
    side.set(
        bench.context(),
        bench.root,
        "molecular/blank",
        "molecular:prepare",
        field=SOURCE,
        value=str(entry),
    )
    bench.project.models.set_value("molecular", "blank", "charge.ph", 5.0)
    bench.project.models.fork("molecular", "blank", "forked")
    return side


@pytest.mark.parametrize(("tool", "path", "value", "sources"), FORKED)
def test_ver120_g_a_molecular_forks_value_is_its_own_and_its_reset_follows_its_source(
    bench: Bench, structured: MolecularSide, tool: str, path: str, value: object, sources: object
) -> None:
    source, fork = (bench.project.path("molecular", name) for name in ("blank", "forked"))
    before = source.read_bytes()

    def read(name: str) -> object:
        return _leaf(yaml.safe_load(bench.project.path("molecular", name).read_text()), path)

    def shown() -> dict[str, Any]:
        form = structured.pane(bench.context(), "molecular/forked", f"molecular:{tool}")
        assert "fork" in _note_ids(form)
        return _fields(form)[path]

    def write(value: object) -> None:
        structured.set(
            bench.context(),
            bench.root,
            "molecular/forked",
            f"molecular:{tool}",
            field=path,
            value=value,
        )

    follows = fork.read_bytes()
    assert (shown()["held"], shown()["changed"]) == (None, None)
    write(value)
    assert read("forked") == value
    assert (shown()["value"], shown()["changed"]) == (value, "value")
    if sources is not None:
        # What a reset gives is the source's value, which is said in place of the default.
        assert read("blank") == sources
        assert shown()["default"] is None
        assert str(sources).removesuffix(".0") in shown()["hint"]
        assert "Value in blank" in shown()["hint"]
    assert source.read_bytes() == before
    write(None)
    assert read("forked") is None
    assert shown()["changed"] is None
    assert source.read_bytes() == before
    assert yaml.safe_load(fork.read_bytes()) == yaml.safe_load(follows)


def test_ver120_g_a_forks_every_chain_is_its_own_over_a_source_that_names_some(
    bench: Bench, structured: MolecularSide
) -> None:
    # Every chain is the default, written as no value: over a source that leaves one out it is
    # the fork's own value, or the fork would follow its source and leave the chain out too.
    def toggle(name: str) -> None:
        structured.set(
            bench.context(),
            bench.root,
            f"molecular/{name}",
            "molecular:prepare",
            action="chain:A",
        )

    def chains(name: str) -> object:
        path = "structure.source.chains"
        case = bench.project.models.build_case("molecular", name)
        assert case.structure is not None
        return _leaf(case.structure.model_dump(), path.removeprefix("structure."))

    toggle("blank")
    assert "A" not in str(chains("blank")).split(",")
    assert chains("forked") == chains("blank")
    toggle("forked")
    assert chains("forked") == "all"
    assert "A" not in str(chains("blank")).split(",")


@pytest.mark.parametrize(("name", "held"), [(TUBE, PQR_HELD), ("blank", NO_STRUCTURE)])
def test_ver120_g_a_pqr_model_and_one_with_no_structure_still_refuse_a_value(
    bench: Bench, name: str, held: str
) -> None:
    side = MolecularSide(bench.opened)
    bench.project.models.fork("molecular", name, "forked")
    for model in (name, "forked"):
        for tool, path, value, _ in FORKED:

            def write(
                context: Context,
                model: str = model,
                tool: str = tool,
                path: str = path,
                value: object = value,
            ) -> object:
                return side.set(
                    context,
                    bench.root,
                    f"molecular/{model}",
                    f"molecular:{tool}",
                    field=path,
                    value=value,
                )

            bench.refused(write, held)


def test_ver120_f_each_write_names_the_topics_of_every_list_it_changes(bench: Bench) -> None:
    # A write that names too few leaves a model or a study out of the rail, the table or the
    # matrix until the page is loaded again.
    library, frame, root = bench.library, bench.frame, bench.root
    reads: dict[str, Call] = {
        "table": lambda c: library.models(c, item="library/sources:project"),
        "matrix": library.matrix,
        # The page names these reads' topics itself.
        "nodes": lambda c: {"topics": TOPICS, "tree": library.tree(c)},
        "form": lambda c: {
            "topics": FORM_TOPICS,
            "form": library.form(c, "library/sources:project"),
        },
        "project": lambda c: {"topics": ["frame:project"], "project": frame.project(c)},
        "rail": lambda c: {"topics": ["frame:project", "study:study"], "tree": frame.tree(c)},
    }
    named = {"matrix", "rail"}
    renamed = {"table", "matrix", "project"}
    made = {*renamed, "nodes"}
    writes: tuple[tuple[str, Call, set[str]], ...] = (
        ("show", lambda c: library.show(c, root, "library/use:unused"), {"nodes"}),
        ("pick", lambda c: library.pick(c, root, f"project/physics/{TUBE}"), {"table", "form"}),
        ("fork", lambda c: library.act(c, root, action="fork"), made),
        ("assign", lambda c: library.assign(c, root, "second", "continuum/charged-tube"), named),
        ("use", lambda c: library.use(c, root, "second", "physics", "presets", "pnp-nacl"), named),
        ("study's own", lambda c: frame.fork_for_study(c, "third", "physics", root=root), named),
        ("clone", lambda c: frame.clone_model(c, f"physics/{TUBE}", "second", root=root), made),
        ("rename", lambda c: frame.rename_model(c, "physics/second", "other", root=root), renamed),
        (
            "used renamed",
            lambda c: frame.rename_model(c, f"physics/{TUBE}", "own", root=root),
            renamed,
        ),
        ("delete", lambda c: frame.delete_model(c, "physics/other", root=root), made),
        ("new", lambda c: frame.new_model(c, "physics", "blank", root=root), made),
        ("tidy", lambda c: library.tidy(c, root, ["physics/blank"]), made),
        (
            "clone study",
            lambda c: frame.clone_study(c, "third", "fourth", root=root),
            {"matrix", "project", "rail"},
        ),
    )
    for name, write, changed in writes:
        assert redrawn(bench.context, reads, write) >= changed, name
