"""VER-32 — the command-line surface, and the exit code as a contract (IF-02)."""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from nanopnp import Case, Session
from nanopnp.cli import build_parser, main
from nanopnp.core.errors import (
    EXIT_CANCELLED,
    EXIT_CASE,
    EXIT_GATE,
    EXIT_OK,
    EXIT_PIPE,
    EXIT_USAGE,
)
from nanopnp.mesh.defaults import DEFAULT_CYLINDER_WALL_H_NM, DEFAULT_MAXH_NM
from nanopnp.pipeline.run import (
    RUN_RECORD_FILENAME,
)
from nanopnp_dev.errors import error_classes
from tests.gui.gui_server import require_front_end
from tests.tier1.api.test_project_results import _Solved, solved
from tests.tier1.structure.test_structure_axis import _tilted_ring_pdb, assembly_cif, opm_pdb

__all__ = ["solved"]  # a fixture, shared with this module

IDEALISED_CASE = """\
schema: nanopnp/case/v0.10
name: idealised
geometry:
  pore: {{shape: cylinder, radius_nm: 2}}
  membrane: {{thickness_nm: 6}}
  reservoir: {{radius_nm: 10}}
electrolyte:
  species: [{{name: Na+, z: 1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.1
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.05}}
physics: {{solid_permittivities: {{membrane: 3.2}}}}
numerics: {{mesh: {{maxh_nm: {maxh}, wall_h_nm: {wall}}}}}
"""


def test_ver32_classifying_imports_no_exception_module() -> None:
    listed = sorted(
        {error.module for error in error_classes()}
        - {"nanopnp.core.errors", "nanopnp.core.hashing"}
    )
    code = (
        "import sys, json\n"
        "import nanopnp.cli, nanopnp.core.errors\n"
        f"print(json.dumps([m for m in {listed!r} if m in sys.modules]))\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert json.loads(result.stdout) == []


# IF-02, FR-25
def test_ver32_no_flag_changes_what_is_solved() -> None:
    physics = {
        "bias",
        "voltage",
        "concentration",
        "temperature",
        "salt",
        "species",
        "correction",
        "corrections",
        "model",
        "stabilisation",
        "stabilization",
        "ladder",
        "rtol",
        "tolerance",
        "outputs",
        "permittivity",
        "ground",
        "maxh",
        "order",
    }
    parser = build_parser()

    def nested(group: argparse.ArgumentParser) -> list[argparse.ArgumentParser]:
        found: list[argparse.ArgumentParser] = []
        for action in group._actions:
            if isinstance(action, argparse._SubParsersAction):
                for name, choice in action.choices.items():
                    if group is parser and name == "mesh":
                        continue
                    found += [choice, *nested(choice)]
        return found

    named = {
        option.lstrip("-").replace("-", "_")
        for group in (parser, *nested(parser))
        for action in group._actions
        for option in action.option_strings
    }
    # `--tolerance` on `reproduce` is the exception, and it is not physics: it
    # is how closely the *comparison* must agree, not what is solved.
    assert named & physics == {"tolerance"}


# VER-25
def test_ver32_stage_list_imports_no_stage_module(tmp_path: Path) -> None:
    code = (
        "import sys, json\n"
        "from nanopnp.cli import main\n"
        "main(['stage', '--list'])\n"
        "loaded = sorted(m for m in sys.modules if m.startswith(('ngsolve', 'netgen')) "
        "or m in {'nanopnp.mesh.ingest', 'nanopnp.charge.stage', 'nanopnp.solve.stage', "
        "'nanopnp.post.stage', 'nanopnp.materials.stage', 'nanopnp.io.stage', "
        "'nanopnp.structure.stage', 'nanopnp.structure.read', 'MDAnalysis', 'gemmi', "
        "'nanopnp.density.stage', 'nanopnp.symmetry.stage', 'nanopnp.geometry.contour', "
        "'nanopnp.geometry.region', 'nanopnp.mesh.generate', 'skimage', 'shapely', "
        "'nanopnp.charge.protonation', 'nanopnp.charge.pqr', 'pdb2pqr', 'propka'})\n"
        "sys.stderr.write(json.dumps(loaded))\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert json.loads(result.stderr) == []
    numbers = [line.split()[0] for line in result.stdout.splitlines()]
    # Stage 7 is two stages, protonation and then charge, sharing the number so
    # that stages 8 to 12 keep theirs.
    assert numbers == ["1", "2", "3", "4", "5", "6", "7", "7", "8", "9", "10", "11", "12"]
    names = [line.split()[1] for line in result.stdout.splitlines()]
    assert names[6:8] == ["protonation", "charge"]


# FR-27, IF-02, VER-35
def test_ver32_a_run_exits_zero_and_writes_where_run_dir_says(
    cylindrical_pore_case: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    where = tmp_path / "somewhere" / "else"
    code = main(
        [
            "run",
            str(cylindrical_pore_case),
            "--upto",
            "mesh",
            "--store",
            str(tmp_path / "store"),
            "--run-dir",
            str(where),
            "--json",
        ]
    )
    assert code == EXIT_OK
    record = json.loads(capsys.readouterr().out)
    assert record["directory"] == str(where)
    assert [entry["stage"] for entry in record["stages"]] == ["case", "mesh"]
    assert (where / RUN_RECORD_FILENAME).is_file()
    assert json.loads((where / RUN_RECORD_FILENAME).read_text())["manifest"] == record["manifest"]


def test_val01_validate_export_grid_prints_the_hash_a_golden_declares(
    capsys: pytest.CaptureFixture[str],
) -> None:
    from nanopnp.validation.probe import load_probe

    probe = Path("docs/validation/probes/clya-reference.probe.yaml")
    assert main(["validate", "export-grid", str(probe), "--json"]) == 0
    record = json.loads(capsys.readouterr().out)
    assert record["probe_hash"] == load_probe(probe).hash
    assert record["points"] == sum(patch["n_r"] * patch["n_z"] for patch in record["patches"])


def test_val03_validate_case_hash_matches_every_rung_of_the_ladder(
    capsys: pytest.CaptureFixture[str],
) -> None:
    from nanopnp.pipeline.case import load_case, resolve
    from nanopnp.validation.comsol import case_identity

    case = Path("docs/validation/cases/clya-0.5M-plus50mV.case.yaml")
    assert main(["validate", "case-hash", str(case), "--json"]) == 0
    record = json.loads(capsys.readouterr().out)
    assert record["case_hash"] == case_identity(resolve(load_case(case)))


# VER-27, FR-25
def test_ver32_mesh_of_a_geometry_file_writes_the_mesh_a_case_declaring_it_records(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    geometry = tmp_path / "pore.yaml"
    assert main(["geometry", "cylinder", "--out", str(geometry), "--json"]) == EXIT_OK
    assert json.loads(capsys.readouterr().out)["pore"] == {"shape": "cylinder", "radius_nm": 2.0}
    out = tmp_path / "pore.msh"
    assert main(["mesh", str(geometry), "--out", str(out), "--json"]) == EXIT_OK
    printed = json.loads(capsys.readouterr().out)
    assert out.is_file()
    assert printed["groups"] == {}
    assert printed["min_sicn"] > 0.3 and printed["min_gamma"] > 0.3
    assert not list(tmp_path.glob(".*partial*")), "the staging file was left behind"

    case = tmp_path / "case.yaml"
    case.write_text(
        IDEALISED_CASE.format(maxh=DEFAULT_MAXH_NM, wall=DEFAULT_CYLINDER_WALL_H_NM),
        encoding="utf-8",
    )
    from nanopnp.io.store import Store

    result = Session(Store(tmp_path / "store")).run(Case.load(case), upto="mesh")
    assert result.manifest.geometry_and_mesh["content_hash"] == printed["content_hash"]


def test_ver32_a_geometry_file_plots_and_a_structures_region_is_not_meshed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    geometry = tmp_path / "pore.yaml"
    assert main(["geometry", "cylinder", "--out", str(geometry)]) == EXIT_OK
    figure = tmp_path / "pore.png"
    assert main(["plot", str(geometry), "--out", str(figure)]) == EXIT_OK
    assert figure.stat().st_size > 0
    capsys.readouterr()

    from nanopnp.geometry.profile import load_profile
    from nanopnp.geometry.region import derive_region, write_region
    from nanopnp.io.case import Membrane, Reservoir

    region = tmp_path / "region.yaml"
    profile = Path("data/geometry/clya_reference_profile.yaml")
    write_region(derive_region(load_profile(profile), Membrane(), Reservoir()), region)
    with pytest.raises(SystemExit) as refused:
        main(["mesh", str(region), "--out", str(tmp_path / "x.msh")])
    assert refused.value.code == EXIT_USAGE
    assert "structure" in capsys.readouterr().err


def test_ver32_an_interrupted_command_says_so(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Ctrl-C carries no words, so the line ended after the command's name.
    def interrupted(args: object) -> int:
        raise KeyboardInterrupt

    monkeypatch.setattr("nanopnp.cli._env", interrupted)
    assert main(["--env"]) == EXIT_CANCELLED
    assert capsys.readouterr().err == "nanopnp --env: The command was interrupted.\n"


@pytest.mark.parametrize("name", ["pore.vol", "pore"])
def test_ver32_mesh_refuses_a_name_of_another_format(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    # Gmsh's text in a file named as a Netgen one is refused by whatever reads it next.
    geometry = tmp_path / "pore.yaml"
    assert main(["geometry", "cylinder", "--out", str(geometry)]) == EXIT_OK
    capsys.readouterr()
    with pytest.raises(SystemExit) as refused:
        main(["mesh", str(geometry), "--out", str(tmp_path / name)])
    assert refused.value.code == EXIT_USAGE
    said = capsys.readouterr().err
    assert f"--out {name}:" in said and "ends in .msh" in said
    assert not (tmp_path / name).exists()


# VER-10
def test_ver32_mesh_failing_the_quality_gate_exits_four_and_leaves_no_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    geometry = tmp_path / "sliver.yaml"
    assert (
        main(["geometry", "cylinder", "--membrane-thickness-nm", "0.01", "--out", str(geometry)])
        == EXIT_OK
    )
    capsys.readouterr()
    out = tmp_path / "sliver.msh"
    code = main(["mesh", str(geometry), "--out", str(out)])
    assert code == EXIT_GATE
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "SICN" in captured.err or "gamma" in captured.err
    assert "Traceback" not in captured.err
    assert sorted(path.name for path in tmp_path.iterdir()) == ["sliver.yaml"]


def test_prepare_writes_the_oriented_pore_and_its_record(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A command that wrote the file but not its record would leave a preparation nobody can audit.
    pytest.importorskip("MDAnalysis")
    source = tmp_path / "ring.pdb"
    _tilted_ring_pdb(source)
    out = tmp_path / "oriented.pdb"
    code = main(["prepare", str(source), "--cis-end", "wider", "--out", str(out), "--json"])
    assert code == EXIT_OK
    printed = json.loads(capsys.readouterr().out)
    record = json.loads((tmp_path / "oriented.prepare.json").read_text())
    assert out.is_file()
    assert printed == record
    assert record["method"] == "covariance"
    # The ring is turned 160 degrees about (1, 1, 0): its axis lies 20 degrees from the file's z.
    assert abs(record["tilt_deg"] - 20.0) < 0.5


def test_prepare_says_which_character_each_renamed_chain_has(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A case reads the prepared file by its new names, so a renaming left unsaid picks the wrong
    # chains without a word.
    pytest.importorskip("MDAnalysis")
    source = assembly_cif(tmp_path / "dimer.cif", ("A", "A-2", "B"))
    out = tmp_path / "oriented.pdb"
    assert main(["prepare", str(source), "--cis-end", "wider", "--out", str(out)]) == EXIT_OK
    said = [line.split() for line in capsys.readouterr().out.splitlines()]
    assert [line[1:] for line in said if line[0] == "chain"] == [
        ["B", "is", "the", "source's", "A-2"],
        ["C", "is", "the", "source's", "B"],
    ]


def test_prepare_keeps_the_height_of_the_source_or_takes_one(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    pytest.importorskip("MDAnalysis")
    source = tmp_path / "2wcd.opm.pdb"
    source.write_bytes(opm_pdb())
    out = tmp_path / "oriented.pdb"
    command = ["prepare", str(source), "--cis-end", "wider", "--out", str(out), "--keep-height"]
    assert main(command) == EXIT_OK
    assert "by the height of the source" in capsys.readouterr().out
    record = json.loads(out.with_suffix(".prepare.json").read_text())
    # The ring's centre stands 1.2 nm up the file's z, on an axis turned 2 degrees.
    assert record["centroid_z_nm"] == pytest.approx(1.2 / math.cos(math.radians(2)), abs=1e-3)
    with pytest.raises(SystemExit):
        main([*command, "--centroid-z-nm", "0"])
    assert "Give one of the two" in capsys.readouterr().err


@pytest.mark.parametrize("command", [["geometry", "cylinder"], ["mesh"]])
def test_ver32_geometry_and_mesh_help_import_no_netgen(command: list[str]) -> None:
    code = (
        "import sys, json\n"
        "from nanopnp.cli import main\n"
        "try:\n"
        f"    main([*{command!r}, '--help'])\n"
        "except SystemExit:\n"
        "    pass\n"
        "loaded = sorted(m for m in sys.modules if m.startswith(('ngsolve', 'netgen')))\n"
        "sys.stderr.write(json.dumps(loaded))\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert json.loads(result.stderr) == []
    assert "--out" in result.stdout


def test_ver32_stage_export_help_imports_no_stage_module() -> None:
    code = (
        "import sys, json\n"
        "from nanopnp.cli import main\n"
        "try:\n"
        "    main(['stage', '--help'])\n"
        "except SystemExit:\n"
        "    pass\n"
        "loaded = sorted(m for m in sys.modules if (m.startswith(('ngsolve', 'netgen', 'numpy', "
        "'MDAnalysis', 'nanopnp.structure', 'nanopnp.density')) "
        "or (m.startswith('nanopnp.mesh') and "
        "m not in ('nanopnp.mesh', 'nanopnp.mesh.defaults'))))\n"
        "sys.stderr.write(json.dumps(loaded))\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert json.loads(result.stderr) == []
    assert "--export" in result.stdout and ".mrc" in result.stdout


def test_gui_with_no_page_built_leaves_no_project_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # The command made the folder's project and then stopped on the page that was never built.
    from nanopnp.core.paths import last_project

    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    monkeypatch.setattr("nanopnp.gui.workbench.app.require_built.__defaults__", (tmp_path,))
    folder = tmp_path / "new"
    assert main(["gui", "--no-browser", str(folder)]) != EXIT_OK
    assert "front end is not built" in capsys.readouterr().err
    assert not folder.exists()
    assert last_project() is None


# FR-32, IF-02
def test_gui_starts_with_no_project_where_the_last_one_is_of_an_earlier_release(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Reopened by a setting that is on, the refused project kept the workbench from starting.
    from nanopnp.api.project import Project
    from nanopnp.core.paths import remember_project

    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    monkeypatch.setattr("nanopnp.gui.workbench.app.require_built", lambda: None)
    started: list[object] = []
    monkeypatch.setattr(
        "nanopnp.gui.workbench.server.serve", lambda **given: started.append(given["project"]) or 0
    )
    project = Project.create(tmp_path / "old")
    remember_project(project.root)
    assert main(["gui", "--no-browser"]) == EXIT_OK
    assert started == [project.root]
    file = project.root / "nanopnp-project.yaml"
    earlier = file.read_text("utf-8").replace("project/v0.10", "project/v0.9")
    file.write_text(earlier, "utf-8")
    assert main(["gui", "--no-browser"]) == EXIT_OK
    assert started == [project.root, None]
    assert f"{file}: The schema is 'nanopnp/project/v0.9'" in capsys.readouterr().err
    assert main(["gui", "--no-browser", str(project.root)]) == EXIT_CASE
    assert len(started) == 2 and file.read_text("utf-8") == earlier


GUI_ENTRY = ["-c", "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))", "gui"]


# VER-78: the command a desktop wrapper starts makes a project in an empty folder it is given.
def test_ver78_nanopnp_gui_opens_or_creates_a_project(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    require_front_end()
    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    folder = tmp_path / "fresh"
    folder.mkdir()
    process = subprocess.Popen(
        [sys.executable, *GUI_ENTRY, "--no-browser", str(folder)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    assert process.stdin is not None and process.stdout is not None
    try:
        ready = process.stdout.readline().strip()
        assert ready.startswith("nanopnp-gui ready http://127.0.0.1:"), ready
        assert "name: fresh" in (folder / "nanopnp-project.yaml").read_text(encoding="utf-8")
    finally:
        process.stdin.close()
        process.wait(30)
        process.stdout.close()
    recent = (tmp_path / "config" / "recent-projects").read_text(encoding="utf-8")
    assert recent.splitlines()[0] == str(folder.resolve())

    case = tmp_path / "idealised.case.yaml"
    case.write_text(IDEALISED_CASE.format(maxh=2, wall=0.3), encoding="utf-8")
    with pytest.raises(SystemExit) as refused:
        main(["gui", "--no-browser", str(case)])
    assert refused.value.code == EXIT_USAGE


def test_ver32_project_and_store_commands_import_export_and_prune(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    case = tmp_path / "idealised.case.yaml"
    case.write_text(IDEALISED_CASE.format(maxh=2, wall=0.3), encoding="utf-8")
    project = tmp_path / "project"
    assert main(["project", "import", str(case), str(project), "--json"]) == EXIT_OK
    assert json.loads(capsys.readouterr().out)["study"] == "idealised"
    copy = tmp_path / "copy"
    assert main(["project", "export", str(project), str(copy)]) == EXIT_OK
    capsys.readouterr()
    assert (copy / "studies" / "idealised.yaml").is_file()
    assert main(["store", "prune", "--store", str(project / "store"), "--json"]) == EXIT_OK
    assert json.loads(capsys.readouterr().out)["count"] == 0


def test_project_figure_and_data_save_a_groups_figure_and_numbers(
    solved: _Solved, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # A smoke test of the two commands over a line group of a solved run.
    from nanopnp.api.project import Project
    from nanopnp.io.results import Cut, LineGroup, ResultsFile, RunNode

    project = Project.open(solved.root)
    project.results.write(
        ResultsFile(
            data=[RunNode(id="one", run=solved.relative(solved.first))],
            cuts=[Cut(id="c1", axis="r", at_nm=0.0)],
            plot_groups=[LineGroup(id="line", data="one", cut="c1")],
        )
    )
    figure = tmp_path / "line.svg"
    arguments = ["project", "figure", str(solved.root), "line", "--out", str(figure)]
    assert main([*arguments, "--width-mm", "175", "--json"]) == EXIT_OK
    assert json.loads(capsys.readouterr().out)["figure"] == str(figure)
    assert b"<svg" in figure.read_bytes()
    data = tmp_path / "line.csv"
    assert main(["project", "data", str(solved.root), "line", "--out", str(data)]) == EXIT_OK
    assert "line.csv" in capsys.readouterr().out
    assert data.read_text(encoding="utf-8").startswith("# nanopnp ")


def test_model_commands_change_a_file_only_where_they_say_they_do(
    solved: _Solved,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # A smoke test of each action. One that writes where it only shows, or shows where it is to
    # write, changes a study with no word of it.
    from nanopnp.api.project import Project
    from nanopnp.cli import models as commands
    from nanopnp.io.models import LIBRARY_SOURCES, MODEL_KINDS

    assert (commands._KINDS, commands._LIBRARIES) == (MODEL_KINDS, LIBRARY_SOURCES)
    monkeypatch.setenv("NANOPNP_LIBRARY", str(tmp_path / "shelf"))
    root = tmp_path / "project"
    shutil.copytree(solved.root, root)
    study = solved.study
    [physics] = Project.open(root).items("physics")
    salt = "electrolyte.concentration_M"

    def ran(action: str, *arguments: str) -> dict[str, Any]:
        assert main(["model", action, str(root), *arguments]) == EXIT_OK
        assert capsys.readouterr().out.strip(), action
        assert main(["model", action, str(root), *arguments, "--json"]) == EXIT_OK
        found: dict[str, Any] = json.loads(capsys.readouterr().out)
        return found

    def once(action: str, *arguments: str) -> dict[str, Any]:
        assert main(["model", action, str(root), *arguments, "--json"]) == EXIT_OK
        found: dict[str, Any] = json.loads(capsys.readouterr().out)
        return found

    def files() -> dict[Path, bytes]:
        return {path: path.read_bytes() for path in root.rglob("*.yaml")}

    listed = ran("list")
    assert {model["source"] for model in listed["models"]} == {"project", "presets"}
    assert listed["refused"] == {}
    # A library of an earlier release hides itself alone, unless it is the one asked for.
    shelf = tmp_path / "shelf" / "nanopnp-project.yaml"
    shelf.parent.mkdir()
    shelf.write_text("schema: nanopnp/project/v0.9\nname: library\n", "utf-8")
    beside = ran("list")
    assert beside["models"] == listed["models"] and set(beside["refused"]) == {"user"}
    assert "nanopnp/project/v0.9" in beside["refused"]["user"]
    assert main(["model", "list", str(root), "--source", "user"]) == EXIT_CASE
    assert "nanopnp/project/v0.9" in capsys.readouterr().err
    shelf.unlink()
    users = ran("users", "physics", physics)
    assert users["used_by"]["studies"] == [study]
    runs = {solved.relative(solved.first), solved.relative(solved.second)}
    assert set(users["impact"]["runs"]) <= runs
    assert ran("stale")["runs"] == []

    assert once("fork", "physics", physics, "mine", "--study", study)["study"] == study
    again = ["model", "fork", str(root), "physics", physics, "again", "--study", study]
    assert main(again) == EXIT_CASE
    assert "names no physics model" in capsys.readouterr().err
    Project.open(root).models.set_value("physics", "mine", salt, 0.7)

    before = files()
    shown = ran("send-back", "physics", "mine")
    assert (shown["written"], [value["path"] for value in shown["values"]]) == (False, [salt])
    assert files() == before
    assert set(shown["runs"]) == runs
    assert once("send-back", "physics", "mine", "--yes")["written"]
    stale = ran("stale", study)["runs"]
    assert {run["run"] for run in stale} == runs
    assert {change["path"] for run in stale for change in run["changes"]} == {salt}

    assert once("save", "physics", physics, "--as", "shared")["saved_as"] == "shared"
    assert once("take", "physics", "shared", "--from", "user")["taken_as"] == "shared"
    assert once("take", "physics", "pnp-nacl", "--from", "presets")["taken_as"] == "pnp-nacl"
    unchanged = ran("updates")
    assert unchanged["models"] == [] and unchanged["refused"] == {}
    Project.open(tmp_path / "shelf").models.set_value("physics", "shared", salt, 0.9)
    assert "shared" in {model["name"] for model in ran("updates")["models"]}
    # Refused, the library cannot say that its model changed, which would read as no update.
    today = shelf.read_text("utf-8")
    shelf.write_text(today.replace("project/v0.10", "project/v0.9"), "utf-8")
    unread = ran("updates")
    assert unread["models"] == [] and set(unread["refused"]) == {"user"}
    assert "nanopnp/project/v0.9" in unread["refused"]["user"]
    assert main(["model", "updates", str(root)]) == EXIT_OK
    said = capsys.readouterr().out
    assert "refused: " in said and "nanopnp/project/v0.9" in said
    assert "no update is offered" not in said
    shelf.write_text(today, "utf-8")
    before = files()
    offered = ran("update", "physics", "shared")
    assert [row["path"] for row in offered["update"]["rows"]] == [salt]
    assert files() == before
    assert once("update", "physics", "shared", "--yes")["written"]
    assert ran("update", "physics", "shared")["update"] is None

    before = files()
    unused = {model["name"] for model in ran("tidy")["unused"]}
    assert unused == {"shared", "pnp-nacl"}
    assert {model["name"] for model in ran("list", "--unused")["models"]} == unused
    assert files() == before
    assert once("tidy", "--yes")["written"]
    assert not set(Project.open(root).items("physics")) & unused


def test_stage_export_writes_the_stored_region_and_the_solid_fraction_the_solve_read(
    parallelogram_profile: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # An export that rebuilds the region or chi in place of copying the stored artefact, or a
    # derived chi's document that drops the solids it holds at 1, hands a tool another field.
    from nanopnp.charge.dielectric import load_solid_fraction
    from nanopnp.density.grid import read_grid
    from nanopnp.io.store import Store
    from tests.tier1.charge.test_derived_dielectric import DELTA_NM, case_text

    case = tmp_path / "chi.case.yaml"
    case.write_text(
        case_text(parallelogram_profile, f"dielectric_transition_nm: {DELTA_NM}"),
        encoding="utf-8",
    )
    store = tmp_path / "store"
    region = tmp_path / "region.yaml"
    arguments = ["--store", str(store)]
    assert main(["stage", "region", str(case), "--export", str(region), *arguments]) == EXIT_OK
    chi = tmp_path / "chi.yaml"
    solid = ["--export", str(chi), "--field", "solid_fraction"]
    assert main(["stage", "charge", str(case), *solid, *arguments]) == EXIT_OK
    capsys.readouterr()

    walked = Session(Store(store), write=False).run(Case.load(case), upto="charge")
    stored = walked.artefacts["region"].payload["region"]
    assert region.read_bytes() == Path(stored).read_bytes()
    field = load_solid_fraction(chi)
    held = read_grid(walked.artefacts["charge"].payload["eps_r"], format="npz")
    assert field.grid.digest() == held.digest()
    notes = field.document.provenance.notes
    assert notes is not None and "held_at_one: membrane" in notes and str(DELTA_NM) in notes


def test_ver116_e_project_fetch_prints_the_path_and_hash_of_the_fetched_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    import hashlib

    from tests.tier1.structure.test_structure_fetch import DEPOSITED_CIF, databank

    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    project = tmp_path / "project"
    assert main(["project", "new", str(project)]) == EXIT_OK
    capsys.readouterr()
    with databank(monkeypatch):
        assert main(["project", "fetch", str(project), "2wcd", "--json"]) == EXIT_OK
    found = json.loads(capsys.readouterr().out)
    expected = hashlib.sha256(DEPOSITED_CIF.read_bytes()).hexdigest()
    assert found == {
        "id": "2WCD",
        "path": str((project / "inputs" / "2wcd.cif.gz").resolve()),
        "sha256": expected,
    }
    with databank(monkeypatch):
        assert main(["project", "fetch", str(project), "2wcd"]) == EXIT_OK
    assert capsys.readouterr().out.strip().endswith(f"SHA-256 {expected}")


def test_ver116_e_project_fetch_from_opm_asks_for_its_paper_to_be_cited(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from nanopnp.structure.fetch import OPM_CITE
    from tests.tier1.structure.test_structure_fetch import databank

    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    project = tmp_path / "project"
    assert main(["project", "new", str(project)]) == EXIT_OK
    capsys.readouterr()
    fetch = ["project", "fetch", str(project), "2wcd"]
    with databank(monkeypatch):
        assert main([*fetch, "--source", "opm", "--json"]) == EXIT_OK
        assert json.loads(capsys.readouterr().out)["cite"] == OPM_CITE
        assert main([*fetch, "--source", "opm"]) == EXIT_OK
        assert capsys.readouterr().out.splitlines()[-1] == OPM_CITE
        assert main([*fetch, "--assembly", "1"]) == EXIT_OK
    assert "cite" not in capsys.readouterr().out.lower()
    assert "doi:10.1093/nar/gkr703" in OPM_CITE
    assert (project / "inputs" / "2wcd-assembly1.cif.gz").is_file()


@pytest.mark.skipif(sys.platform == "win32", reason="a closed pipe is another error there")
@pytest.mark.parametrize("command", [["stage", "--list"], ["--env"], ["--help"]])
def test_ver32_output_into_a_closed_pipe_is_no_internal_error(command: list[str]) -> None:
    # `nanopnp stage --list | head -1` could exit 1 and call its closed pipe unexpected.
    code = f"import sys; from nanopnp.cli import main; sys.exit(main({command!r}))"
    child = subprocess.Popen(
        [sys.executable, "-c", code],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**os.environ, "PYTHONUNBUFFERED": ""},  # what is buffered is met at the exit
    )
    assert child.stdout is not None
    child.stdout.close()
    _, said = child.communicate(timeout=60)
    assert (child.returncode, said) == (EXIT_PIPE, b"")


@pytest.mark.skipif(sys.platform == "win32", reason="a shell there cannot close the output")
def test_ver32_a_command_started_without_an_output_ends_as_it_does_with_one() -> None:
    # A job's wrapper may close it, and a finished solve then ended with 1.
    code = "import sys; from nanopnp.cli import main; sys.exit(main(['stage', '--list']))"
    child = subprocess.run(
        ["sh", "-c", 'exec "$0" -c "$1" >&-', sys.executable, code],
        stderr=subprocess.PIPE,
        timeout=60,
        check=False,
    )
    assert (child.returncode, child.stderr) == (EXIT_OK, b"")


# QR-12, IF-02
@pytest.mark.parametrize("command", [["inspect"], ["sweep", "run"], ["sweep", "plan"]])
def test_ver32_a_file_that_does_not_read_is_wrong_input_and_no_internal_error(
    tmp_path: Path, command: list[str]
) -> None:
    torn = tmp_path / "run.json"
    torn.write_bytes(b'{"schema": \xff')
    assert main([*command, str(torn)]) == EXIT_CASE
