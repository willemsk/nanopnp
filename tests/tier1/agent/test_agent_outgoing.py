"""What is taken out of a text or an answer before it leaves the computer (VER-149)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from nanopnp import Project
from nanopnp.agent.chat.outgoing import (
    ANSWER_MOST,
    FOLDER,
    LEFT_OUT,
    PROJECT,
    Outgoing,
)
from nanopnp.core.errors import InvalidValueError
from tests.tier1.agent.test_agent_actions import asked
from tests.tier1.agent.test_agent_budget import base, config
from tests.tier1.api.test_project_preflight import TUBE

__all__ = ["base", "config"]

HOME = "/home/planted-user"
ROOT = f"{HOME}/Planted Lab/my project"
LINKED = "/mnt/Planted Group/structures"

PDB = """\
ATOM      1  N   MET A   1      27.340  24.430   2.614  1.00  9.67           N
ATOM      2  CA  MET A   1      26.266  25.413   2.842  1.00 10.38           C
HETATM10000  O   HOH A   2      26.913  26.639   3.531  1.00  9.62           O
"""
PQR = """\
ATOM 1 N MET 1 27.340 24.430 2.614 0.1592 1.8240
ATOM 2 CA MET 1 26.266 25.413 2.842 0.0221 1.9080
ATOM 3 C MET 1 26.913 26.639 3.531 0.6123 1.9080
"""
MMCIF = """\
data_2WCD
loop_
_atom_site.group_PDB
_atom_site.Cartn_x
"""


@pytest.fixture
def outgoing(monkeypatch: pytest.MonkeyPatch) -> Outgoing:
    monkeypatch.setattr(Path, "home", lambda: Path(HOME))
    return Outgoing(Path(ROOT), [Path(HOME), Path(LINKED)])


@pytest.mark.parametrize(
    ("text", "sent"),
    [
        (ROOT, PROJECT),
        (f"{ROOT}/", PROJECT),
        (f"{ROOT}/studies/first try.yaml", "studies/first try.yaml"),
        (f"The study {ROOT}/studies/a.yaml: no model.", "The study studies/a.yaml: no model."),
        (f"{ROOT} is not empty.", f"{PROJECT} is not empty."),
        ("~/Planted Lab/my project/studies/a.yaml", "studies/a.yaml"),
        # A folder whose name goes on from the project's is another one.
        (f"{ROOT}-2/studies/a.yaml", "…/a.yaml"),
        (f"{ROOT}/../planted/a.yaml", "…/a.yaml"),
        (f"Read {ROOT}/../planted-other now", f"Read {FOLDER} now"),
        (HOME, FOLDER),
        (f"{HOME}/", FOLDER),
        (f"in {HOME}, or {HOME}/.", f"in {FOLDER}, or {FOLDER}."),
        ("in ~/planted now", f"in {FOLDER} now"),
        ("in ~planted-user/x now", f"in {FOLDER} now"),
        (f"{HOME}/Planted Lab", FOLDER),
        (f"in {HOME}/Planted Lab now", f"in {FOLDER} now"),
        (f"in {HOME}/Planted Lab/ now", f"in {FOLDER} now"),
        (f"in {LINKED} now", f"in {FOLDER} now"),
        (f"in {LINKED}/ now", f"in {FOLDER} now"),
        (f"No file {LINKED}/2wcd.cif.gz.", "No file …/2wcd.cif.gz."),
        (f"{LINKED}/a pore.pqr", "…/a pore.pqr"),
        (f"No such file: '{LINKED}/a pore.pqr'", "No such file: '…/a pore.pqr'"),
        (f'No such file: "{HOME}/planted\'s/a.pqr"', 'No such file: "…/a.pqr"'),
        (f"file://{HOME}/a%20pore.pqr", "…/a pore.pqr"),
        ("../../../../../mnt/Planted Group/structures/2wcd.cif", "…/2wcd.cif"),
        ("../../../../../mnt/Planted Group/structures", FOLDER),
        ("in ../../../planted/structures now", f"in {FOLDER} now"),
        ("../../inputs/2wcd.cif", "../../inputs/2wcd.cif"),
        ("../../inputs/../../planted/2wcd.cif", "…/2wcd.cif"),
        # No list holds these.
        ("in /srv/planted/deep now", f"in {FOLDER} now"),
        ("in /planted now", f"in {FOLDER} now"),
        ("/srv/planted shelf/deep", FOLDER),
        ("Use /srv/planted/a.pdb at 0.1 mol/L.", "Use …/a.pdb at 0.1 mol/L."),
        (r"C:\Users\planted\a.pdb", "…/a.pdb"),
        (r"[WinError 3] 'C:\\Users\\planted name\\a.pdb'", "[WinError 3] '…/a.pdb'"),
        ("in C:/Users/planted now", f"in {FOLDER} now"),
        ("in C://Users//planted now", f"in {FOLDER} now"),
        (r"\\planted-server\share\a.pdb", "…/a.pdb"),
        ("//planted-server/planted/a.pdb", "…/a.pdb"),
        ("in //planted-server/planted now", f"in {FOLDER} now"),
        # A climb to another folder of that name.
        ("../../../../inputs/Planted Group/a.pdb", "…/a.pdb"),
        # A folder's name may hold a word that a sentence goes on with.
        ("No such file: '/srv/planted and planted/a.pdb'", "No such file: '…/a.pdb'"),
        (
            "No such file: '/srv/a.pdb' or '/srv/planted, x/b'",
            f"No such file: '…/a.pdb' or '{FOLDER}'",
        ),
        # The last name of a folder can end as a file's does.
        (f"{HOME}/planted-user.yaml/planted-user", FOLDER),
    ],
)
def test_ver149_b_no_folder_leaves_in_a_text_a_value_or_the_users_words(
    text: str, sent: str, outgoing: Outgoing
) -> None:
    assert outgoing.value({"path": [text]}) == {"path": [sent]}
    assert outgoing.value({text: 1}) == {sent: 1}
    for cleaned in (outgoing.words(text), outgoing.message(text), outgoing.words(sent)):
        assert cleaned == sent
    assert "planted" not in sent.lower()


def test_ver149_b_the_entries_of_two_folders_are_both_sent(outgoing: Outgoing) -> None:
    held = {"/srv/planted": 1, "/srv/other": 2, "a": 3}
    assert outgoing.value(held) == {FOLDER: 1, f"{FOLDER} (2)": 2, "a": 3}


@pytest.mark.parametrize(
    ("value", "sent"),
    [
        ("/srv/planted and planted/target.pdb", "…/target.pdb"),
        ("/srv/planted, planted/deep", FOLDER),
        (f"{HOME}/planted in planted/a.pdb: no atoms.", "…/a.pdb: no atoms."),
        ("/srv/planted/a.yaml is no case: numerics/x", "…/a.yaml is no case: numerics/x"),
        (f"{ROOT} is not empty. See /srv/planted/b.", f"{PROJECT} is not empty. See {FOLDER}."),
    ],
)
def test_ver149_b_a_value_that_begins_with_a_path_keeps_no_part_of_its_folders(
    value: str, sent: str, outgoing: Outgoing
) -> None:
    assert outgoing.value([value]) == [sent]


def test_ver149_b_a_folder_beside_the_project_is_none_of_its_inputs() -> None:
    outgoing = Outgoing(Path("/data/project"), [Path("/data/inputs/planted")])
    assert outgoing.value("../../inputs/planted/a.pdb") == "…/a.pdb"
    assert outgoing.value("../../inputs/planted") == FOLDER
    assert outgoing.value("../../inputs/own/a.pdb") == "../../inputs/own/a.pdb"


def test_ver149_b_the_letter_of_a_drive_is_found_only_as_a_path() -> None:
    outgoing = Outgoing(Path("C:/planted/project"))
    text = "Look at chain C: is it charged?"
    assert outgoing.message(text) == outgoing.value(text) == text
    assert outgoing.message(r"in C:\planted now") == f"in {FOLDER} now"


def test_ver149_b_a_folder_that_is_named_as_a_file_is_no_file() -> None:
    outgoing = Outgoing(Path("/data/planted.map/project"), [Path("/mnt/planted.gz")])
    for path in ("/data/planted.map", "/mnt/planted.gz/", "/srv/planted.map", "../../planted.gz"):
        assert outgoing.words(f"in {path} now") == f"in {FOLDER} now"
        assert outgoing.value(path) == FOLDER


@pytest.mark.parametrize(
    "text",
    [
        "The current is 1.2 nA at 0.1 mol/L, or 3 nA/V.",
        "See https://example.org/a/b and study/100mV.",
        "It is 1/2 of the flow, and/or 3 m/s.",
        "numerics.continuation.steps",
        "inputs/2wcd.cif and studies/a.yaml",
        r"$\epsilon_0 \nabla \cdot (\epsilon_r \nabla \phi)$",
        "Ratio: 3:1 … and so on…",
        "Is it about ~2/3 of the bulk, or ~5/6?",
        "https://example.org//a/b and a // b/c",
    ],
)
def test_ver149_b_a_text_without_a_folder_stays_as_it_is(text: str, outgoing: Outgoing) -> None:
    assert outgoing.value(text) == outgoing.words(text) == outgoing.message(text) == text


@pytest.mark.parametrize("file", [PDB, PQR, MMCIF], ids=["pdb", "pqr", "mmcif"])
def test_ver149_b_no_line_of_a_structure_file_is_sent(file: str, outgoing: Outgoing) -> None:
    asked = f"What is this?\n{file}Is it good?"
    with pytest.raises(InvalidValueError, match="structure file"):
        outgoing.message(asked)
    lines = len(asked.splitlines())
    line = f"{LEFT_OUT}{lines} lines of a structure file"
    assert outgoing.words(asked) == line
    assert outgoing.value({"rows": [asked], "n": 1}) == {"rows": [line], "n": 1}
    if file is not MMCIF:
        rows = file.splitlines()
        assert outgoing.value({"rows": rows}) == {"rows": f"{LEFT_OUT}3 lines of a structure file"}
    # A sentence about a file is none.
    assert outgoing.message("ATOM lines and HETATM lines") == "ATOM lines and HETATM lines"


def test_ver149_b_the_smallest_list_with_too_many_numbers_is_left_out(outgoing: Outgoing) -> None:
    most = [0.5] * 500
    assert outgoing.value({"field": most, "n": True}) == {"field": most, "n": True}
    assert outgoing.value({"a": 1, "field": [*most, 0.5]}) == {
        "a": 1,
        "field": f"{LEFT_OUT}501 numbers",
    }
    rows = [[0.1, 0.2, 0.3]] * 5000
    assert outgoing.value({"run": {"points": rows}, "of": "a"}) == {
        "run": {"points": f"{LEFT_OUT}15,000 numbers in 5,000 rows"},
        "of": "a",
    }
    third = {"r": [1.0] * 200, "z": [2.0] * 200, "V": [3.0] * 200}
    assert outgoing.value({"map": third, "of": "a"}) == {
        "map": f"{LEFT_OUT}600 numbers",
        "of": "a",
    }
    # Numbers as texts, one by one or a row in each.
    assert outgoing.value({"a": ["0.5 1e-9 nan"] * 167}) == {"a": f"{LEFT_OUT}501 numbers"}


def test_ver149_b_a_text_with_too_many_numbers_in_a_row_is_left_out(outgoing: Outgoing) -> None:
    def written(count: int) -> str:
        return ", ".join(["-1.5e-3"] * count)

    fits, over = f"Fit {written(500)} for me.", f"Fit {written(501)} for me."
    assert outgoing.value([fits]) == [fits]
    assert outgoing.words(over) == f"Fit {LEFT_OUT}501 numbers for me."
    assert outgoing.value([over]) == [f"Fit {LEFT_OUT}501 numbers for me."]
    assert outgoing.message(fits) == fits
    with pytest.raises(InvalidValueError, match="501 numbers"):
        outgoing.message(over)
    # A word between them ends the row.
    apart = f"{written(300)} and {written(300)}"
    assert outgoing.message(apart) == apart


def test_ver149_b_an_answer_that_is_too_long_is_replaced_by_its_length(outgoing: Outgoing) -> None:
    around = len(json.dumps({"text": ""}))
    fits = {"text": "é" * (ANSWER_MOST - around)}
    assert outgoing.value(fits) == fits
    over = outgoing.value({"text": "é" * (ANSWER_MOST - around + 1)})
    assert isinstance(over, str)
    assert over.startswith(f"{LEFT_OUT}an answer of 60,001 characters")


def test_ver149_b_the_answers_of_a_project_name_none_of_its_folders(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    home = tmp_path / "planted user"
    root = shutil.copytree(base / "solved", home / "Planted Lab" / "my project")
    shelf = home / "Planted Shelf"
    shelf.mkdir()
    shutil.copy(base / "ring.pdb", shelf / "ring.pdb")
    monkeypatch.setattr(Path, "home", lambda: home)
    project = Project.open(root)
    linked = project.inputs.add(shelf / "ring.pdb", link=True)
    project.models.set_values("molecular", "pore", {"structure.source.path": str(linked)})
    # A study's or a model's file can name it by a path that climbs, too.
    climbing = linked.relative_to(project.path("molecular", "pore").parent, walk_up=True)
    project.models.new("molecular", "climbing")
    project.models.set_values(
        "molecular",
        "climbing",
        {
            "structure.source.path": climbing.as_posix(),
            "structure.symmetry.point_group": "C12",
        },
    )
    outgoing = Outgoing.of(Project.open(root))
    listed = json.loads(json.dumps(asked(root, "list_project").payload))
    run = next(each["runs"][0]["run"] for each in listed["studies"] if each["name"] == TUBE)
    calls: list[tuple[str, dict[str, object]]] = [
        ("list_project", {}),
        ("read_item", {"item": "molecular/pore"}),
        ("read_item", {"item": "molecular/climbing"}),
        ("read_item", {"item": f"study/{TUBE}"}),
        ("read_run", {"run": run}),
        ("compare_runs", {"first": run, "second": run}),
        ("read_results", {}),
        ("forecast_study", {"study": TUBE}),
        ("read_schema", {}),
        ("read_item", {"item": "study/absent"}),
        ("read_run", {"run": str(shelf)}),
    ]
    named = 0
    for name, arguments in calls:
        outcome = asked(root, name, arguments)
        assert "inputs are not" not in (outcome.message or ""), outcome.message
        came = {"data": outcome.payload, "message": outcome.message}
        named += "lanted" in json.dumps(came)
        sent = json.dumps(outgoing.value(came), ensure_ascii=False)
        assert "lanted" not in sent, name
        assert str(tmp_path) not in sent, name
        assert LEFT_OUT not in sent, name
    assert named >= 5


def test_ver149_b_a_long_text_of_separators_is_cleaned_in_time(outgoing: Outgoing) -> None:
    # A search that begins again at each separator needs a minute for the first of these, and the
    # suite's bound on a test ends it.
    for text in ("/" * 60_000, "../" * 30_000, "a/" * 30_000, "'" * 60_000, "1" * 60_000):
        outgoing.words(text)
