"""Molecular's Python side over the pore's project, no browser: a new model and its files."""

from __future__ import annotations

import copy
import dataclasses
import gzip
import hashlib
import io
import json
import math
import os
import re
import shutil
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.api.solver import Finished
from nanopnp.charge.protonation import ProtonationTable
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.gui.web import builds
from nanopnp.gui.web import molecular as molecular_logic
from nanopnp.gui.web.builds import refusals
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.layers import selector_of
from nanopnp.gui.web.molecular import (
    PQR_REASON,
    STRUCTURE_SUFFIXES,
    TRAJECTORY_SUFFIXES,
    MolecularModel,
    draft,
)
from nanopnp.gui.web.molview import NEUTRAL, residues, titration_states
from nanopnp.gui.web.molview import structure as molview_structure
from nanopnp.gui.web.molview import tables as molview_tables
from nanopnp.gui.web.screens import SUITES
from nanopnp.gui.workbench.frame import FrameSide
from nanopnp.gui.workbench.interface import Context, Look, Text, Upload
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import Workbench, boot
from nanopnp.gui.workbench.suites.meso import MesoSide
from nanopnp.gui.workbench.suites.molecular import (
    EMPTY_MOLECULE,
    HAS_STRUCTURE,
    NO_STRUCTURE,
    PQR_NO_OUTLINE,
    TOPIC,
    MolecularSide,
)
from nanopnp.gui.workbench.suites.molecular.words import _float
from nanopnp.io.artefact import Artefact
from nanopnp.io.case import Membrane
from nanopnp.io.project import INPUTS_FOLDER, Layer
from nanopnp.io.stamps import Stamped
from nanopnp.structure.axis import SymmetryGateError
from tests import TESTS
from tests.gui.gui_heard import Call, formed, redrawn
from tests.gui.gui_named import Named
from tests.gui.gui_record import recorded, unrecorded
from tests.gui.gui_server import PORE, fixture_project, until

STRUCTURES = TESTS / "data" / "structures"
SOURCE = "structure.source.path"
POINT_GROUP = "structure.symmetry.point_group"
TRAJECTORY = "structure.ensemble.trajectory"
FRESH = "fresh"
"""The name of the molecular model each test makes."""
DEPOSITED_CHAINS = 24
"""The protein chains of the deposited 2WCD entry: two rings of twelve."""


@pytest.fixture(scope="module")
def pored(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fixture_project(tmp_path_factory, PORE)


class Bench:
    def __init__(self, root: Path) -> None:
        self.opened = Opened(Workbench(PORE, project=Project.open(root)))
        self.root = root
        self.frame = FrameSide(self.opened, stop=lambda: None)
        self.molecular = MolecularSide(self.opened)
        self.meso = MesoSide(self.opened)

    @property
    def project(self) -> Project:
        project = self.opened.project
        assert project is not None
        return project

    def context(self) -> Context:
        return Context(project=self.opened.project)

    def new(self, name: str = FRESH) -> str:
        made = self.frame.new_model(self.context(), "molecular", name, str(self.root))
        assert made == {"select": f"molecular/{name}"}
        return f"molecular/{name}"

    def set(self, item: str, tool: str, **values: object) -> object:
        return self.molecular.set(
            self.context(), str(self.root), item, f"molecular:{tool}", **values
        )

    def model_file(self, name: str = FRESH) -> Path:
        return self.project.path("molecular", name)

    def body(self, name: str = FRESH) -> dict[str, Any]:
        loaded = yaml.safe_load(self.model_file(name).read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
        return loaded

    def named(self, value: object, name: str = FRESH) -> Path:
        # The file a model's path names: one relative to the model's own folder.
        return (self.model_file(name).parent / str(value)).resolve()

    def inputs(self) -> set[str]:
        return {each.name for each in (self.root / INPUTS_FOLDER).iterdir()}


@pytest.fixture
def bench(pored: Path, tmp_path: Path) -> Bench:
    shutil.copytree(pored, tmp_path / "pore")
    return Bench(tmp_path / "pore")


def _upload(name: str, data: bytes) -> Upload:
    return Upload(name, len(data), io.BytesIO(data))


def _value(body: dict[str, Any], path: str) -> object:
    found: object = body
    for part in path.split("."):
        if not isinstance(found, dict) or part not in found:
            return None
        found = found[part]
    return found


def test_ver116_h_the_suffixes_written_out_are_the_readers() -> None:
    # The workbench writes the reader's suffixes out, so that it imports no MDAnalysis: a
    # suffix the reader gained and the forms lacked would refuse a file the build reads.
    from nanopnp.structure.read import STRUCTURE_SUFFIXES as READS
    from nanopnp.structure.read import TRAJECTORY_FORMATS

    assert set(STRUCTURE_SUFFIXES) == {*READS, *(f"{suffix}.gz" for suffix in READS)}
    assert set(TRAJECTORY_SUFFIXES) == set(TRAJECTORY_FORMATS)


@pytest.mark.parametrize(
    ("tool", "values"),
    [
        ("prepare", {"action": "chain:A"}),
        ("prepare", {"field": "prepare.tilt", "value": 10}),
        ("prepare", {"field": POINT_GROUP, "value": "C12"}),
        ("prepare", {"action": "build"}),
        ("ensemble", {"field": TRAJECTORY, "file": _upload("frames.dcd", b"frames")}),
        ("ensemble", {"field": "structure.ensemble.frames.count", "value": 3}),
        ("protonation", {"field": "charge.ph", "value": 7.0}),
    ],
    ids=["chain", "tilt", "point-group", "build", "trajectory", "frames", "ph"],
)
def test_ver116_h_a_new_model_refuses_every_value_before_its_structure_file(
    bench: Bench, tool: str, values: dict[str, object]
) -> None:
    # A value written to a model with no structure would form no case, or be lost with a
    # draft no structure backs: each is refused, and nothing is written or copied.
    item = bench.new()
    before, inputs = bench.model_file().read_bytes(), bench.inputs()
    with pytest.raises(InvalidValueError, match=NO_STRUCTURE):
        bench.set(item, tool, **values)
    assert bench.model_file().read_bytes() == before
    assert bench.inputs() == inputs


def test_ver116_h_a_new_models_form_holds_every_field_but_its_structure_file(
    bench: Bench,
) -> None:
    # The structure file's field is the one way in: were it held as a PQR model's is, the
    # empty model could never take a file.
    item = bench.new()
    form = bench.molecular.pane(bench.context(), item, "molecular:prepare")
    assert isinstance(form, dict)
    fields = {
        field["id"]: field["held"]
        for section in form["sections"]
        for field in section.get("fields") or []
    }
    assert fields.pop(SOURCE) is None
    assert set(fields.values()) == {NO_STRUCTURE}
    notes = [note["id"] for section in form["sections"] for note in section.get("notes") or []]
    assert "pqr" not in notes


def test_ver116_h_prepare_puts_its_save_beside_build_in_the_footer(bench: Bench) -> None:
    # In the form's first section it scrolled out of view (WB-103).
    form = bench.molecular.pane(bench.context(), bench.new(), "molecular:prepare")
    assert isinstance(form, dict)
    actions = [each for section in form["sections"] for each in section.get("actions") or []]
    footer = {each["id"]: (each["primary"], each["beside"]) for each in actions}
    assert footer["save-prepared"] == (False, True)
    assert footer["build"] == (True, False)
    assert sum(beside for _, beside in footer.values()) == 1


def test_ver116_h_the_first_file_dropped_is_written_with_its_chains_point_group(
    bench: Bench,
) -> None:
    # The drop's write is the form's: a first file written alone forms no case, so its point
    # group comes with it, C*n* of its n protein chains (RUL-8.14-5); a `.cif.gz` is drawn as
    # the text it unzips to.
    item = bench.new()
    scene = bench.molecular._scenes.scene(bench.context(), FRESH)
    assert isinstance(scene, dict)
    assert scene["empty"] == EMPTY_MOLECULE
    drop = scene["drop"]
    assert drop["write"] == "molecular/set"
    assert drop["context"] == {
        "root": str(bench.root),
        "item": item,
        "tool": "molecular:prepare",
        "field": SOURCE,
    }
    deposited = STRUCTURES / "2wcd.cif.gz"
    context = drop["context"]
    bench.molecular.set(
        bench.context(), **context, file=_upload(deposited.name, deposited.read_bytes())
    )
    body = bench.body()
    assert _value(body, POINT_GROUP) == f"C{DEPOSITED_CHAINS}"
    copied = bench.root / INPUTS_FOLDER / deposited.name
    assert copied.read_bytes() == deposited.read_bytes()
    assert bench.named(_value(body, SOURCE)) == copied.resolve()
    drawn = bench.molecular._scenes.scene(bench.context(), FRESH)
    assert isinstance(drawn, dict)
    assert drawn["empty"] is None
    text = bench.molecular._scenes.file(bench.context(), FRESH, "structure")
    assert isinstance(text, Text)
    with gzip.open(deposited, "rt", encoding="utf-8") as unzipped:
        assert text.text == unzipped.read()


PQR = """\
REMARK written by hand
ATOM      1  N   GLY A   1       0.000   0.000   1.000 -0.3000 1.8240
ATOM      2  CA  GLY A   1       1.450   0.000   1.000  0.3000 1.9080
ATOM      3  N   LYS A   2       2.900   0.000   1.000  1.0000 1.8240
END
"""


@pytest.mark.parametrize("sent", ["set", "uploaded", "dropped"])
def test_ver126_f_a_pqr_file_starts_a_model_of_its_charges_and_radii(
    bench: Bench, tmp_path: Path, sent: str
) -> None:
    # No button took one, and a model given its path by hand opened on a form it cannot use.
    item = bench.new()
    before = bench.body()
    data = PQR.encode("utf-8")
    if sent == "set":
        file = tmp_path / "ring.pqr"
        file.write_bytes(data)
        answer = bench.set(item, "prepare", field=SOURCE, value=str(file))
    elif sent == "uploaded":
        answer = bench.set(item, "prepare", field=SOURCE, file=_upload("ring.pqr", data))
    else:
        scene = bench.molecular._scenes.scene(bench.context(), FRESH)
        assert isinstance(scene, dict)
        assert ".pqr" in scene["drop"]["accepts"]
        answer = bench.molecular.set(
            bench.context(), **scene["drop"]["context"], file=_upload("ring.pqr", data)
        )
    assert answer == {"select": item, "tool": "molecular:view"}
    body = bench.body()
    written = body.pop("inputs")
    assert body == before, "the PQR file's keys alone are written"
    assert written == {"pqr": {"path": written["pqr"]["path"], "format": "pqr"}}
    copied = bench.root / INPUTS_FOLDER / "ring.pqr"
    assert bench.named(written["pqr"]["path"]) == copied.resolve()
    assert copied.read_bytes() == data
    states = bench.molecular.states(bench.context(), item)
    assert isinstance(states, dict)
    assert states["molecular:prepare"]["held"] is True
    assert "held" not in states["molecular:view"]
    form = bench.molecular.pane(bench.context(), item, "molecular:view")
    assert isinstance(form, dict)
    notes = {note["id"]: note for each in form["sections"] for note in each["notes"]}
    assert PQR_NO_OUTLINE in notes["pqr"]["lines"]


@pytest.mark.parametrize(
    ("model", "data", "match"),
    [
        (FRESH, PQR.replace("1.8240", "wide").encode("utf-8"), "ring.pqr"),
        (FRESH, b"\xff\xfe\x00", "not UTF-8"),
        (PORE, PQR.encode("utf-8"), HAS_STRUCTURE),
    ],
    ids=["broken", "no-text", "structure"],
)
def test_ver126_f_a_pqr_file_refused_leaves_the_model_and_the_inputs(
    bench: Bench, model: str, data: bytes, match: str
) -> None:
    item = bench.new() if model == FRESH else f"molecular/{model}"
    before, inputs = bench.model_file(model).read_bytes(), bench.inputs()
    with pytest.raises(InvalidValueError, match=match) as refusal:
        bench.set(item, "prepare", field=SOURCE, file=_upload("ring.pqr", data))
    assert "nanopnp-upload" not in str(refusal.value), "a folder of the server's is not named"
    assert bench.model_file(model).read_bytes() == before
    assert bench.inputs() == inputs


def test_ver116_h_a_second_file_keeps_the_point_group_the_user_set(bench: Bench) -> None:
    # Once the model has a structure, its point group is the user's: a new file names the
    # path alone.
    item = f"molecular/{PORE}"
    group = _value(bench.body(PORE), POINT_GROUP)
    deposited = STRUCTURES / "2wcd.pdb.gz"
    bench.set(item, "prepare", field=SOURCE, file=_upload(deposited.name, deposited.read_bytes()))
    assert _value(bench.body(PORE), POINT_GROUP) == group
    assert str(_value(bench.body(PORE), SOURCE)).endswith(deposited.name)


@pytest.mark.parametrize("name", ["notes.txt.gz", "pore.gz"])
def test_ver116_h_a_gz_of_no_structure_suffix_is_refused_with_no_file_copied(
    bench: Bench, name: str
) -> None:
    # The reader takes a `.gz` only of a structure's suffix: one taken here would be copied
    # into the inputs and refused at the build.
    item = bench.new()
    before, inputs = bench.model_file().read_bytes(), bench.inputs()
    with pytest.raises(InvalidValueError, match="A structure file is"):
        bench.set(item, "prepare", field=SOURCE, file=_upload(name, gzip.compress(b"ATOM")))
    assert bench.model_file().read_bytes() == before
    assert bench.inputs() == inputs


@pytest.mark.parametrize("sent", ["upload", "path"])
def test_ver116_h_a_trajectory_sent_stands_in_the_inputs_and_in_the_model(
    bench: Bench, tmp_path: Path, sent: str
) -> None:
    # A trajectory named where it lies on the workbench's disk would leave the project with
    # an input outside it: both ways copy it into the inputs, as the structure is.
    item = f"molecular/{PORE}"
    data = b"a trajectory's bytes"
    if sent == "upload":
        bench.set(item, "ensemble", field=TRAJECTORY, file=_upload("frames.dcd", data))
    else:
        lying = tmp_path / "elsewhere" / "frames.dcd"
        lying.parent.mkdir()
        lying.write_bytes(data)
        bench.set(item, "ensemble", field=TRAJECTORY, value=str(lying))
    copied = bench.root / INPUTS_FOLDER / "frames.dcd"
    assert copied.read_bytes() == data
    named = _value(bench.body(PORE), TRAJECTORY)
    assert bench.named(named, PORE) == copied.resolve()
    form = bench.molecular.pane(bench.context(), item, "molecular:ensemble")
    assert isinstance(form, dict)
    field = next(
        field
        for section in form["sections"]
        for field in section.get("fields") or []
        if field["id"] == TRAJECTORY
    )
    assert field["kind"] == "file"
    assert field["accepts"] == list(TRAJECTORY_SUFFIXES)


PREPARED = "pore-prepared"
FRAMES = "pore-frames"


def _scene(bench: Bench, name: str) -> dict[str, Any]:
    drawn = bench.molecular._scenes.scene(bench.context(), name)
    assert isinstance(drawn, dict)
    return drawn


def _components(scene: dict[str, Any]) -> list[dict[str, Any]]:
    # The layers under the first frame's structure.
    download = scene["document"]["root"]["children"][0]
    assert download["kind"] == "download"
    found: list[dict[str, Any]] = download["children"][0]["children"][0]["children"]
    return found


def _structure_addresses(scene: dict[str, Any]) -> set[str]:
    return {address for address in scene["files"].values() if "what=structure" in address}


def test_ver116_i_the_opening_list_draws_everything_as_one_cartoon_the_tool_colours(
    bench: Bench,
) -> None:
    # The opening list is what was drawn before the layers: one component of everything,
    # coloured by the tool's colouring, the built pore's residue charge.
    (component,) = _components(_scene(bench, PREPARED))
    assert component["params"] == {"selector": "all"}
    (representation,) = component["children"]
    assert representation["params"] == {"type": "cartoon"}
    kinds = [child["kind"] for child in representation["children"]]
    assert kinds == ["color", "color_from_uri"]
    assert "by=charge" in representation["children"][1]["params"]["uri"]
    assert bench.project.models.layers(PREPARED) == [Layer()]


def test_ver116_i_each_layer_is_one_component_and_a_changed_list_keeps_the_structures_address(
    bench: Bench,
) -> None:
    # A layer drawn otherwise than its row says, or a structure read again for a changed list,
    # would each pass unseen on screen at a glance.
    item = f"molecular/{PREPARED}"
    before = _scene(bench, PREPARED)
    bench.set(item, "view", action="add-layer")
    label = residues(MolecularModel(bench.project, PREPARED))[0][1].partition(",")[0]
    for part, value in (
        ("draws", "named"),
        ("of", label),
        ("style", "spacefill"),
        ("colour", "one"),
        ("tint", "#5B3FD6"),
        ("opacity", "0.5"),
    ):
        bench.set(item, "view", field=f"layers.1.{part}", value=value)
    after = _scene(bench, PREPARED)
    first, second = _components(after)
    copies = [
        key
        for key, named_as in residues(MolecularModel(bench.project, PREPARED))
        if named_as.partition(",")[0] == label
    ]
    assert first == _components(before)[0]
    assert second["params"]["selector"] == [selector_of(key) for key in copies]
    assert len(copies) > 1
    (representation,) = second["children"]
    assert representation["params"] == {"type": "spacefill"}
    assert representation["children"] == [
        {"kind": "color", "params": {"color": "#5b3fd6"}},
        {"kind": "opacity", "params": {"opacity": 0.5}},
    ]
    assert _structure_addresses(after) == _structure_addresses(before)
    assert after["framing"] == before["framing"]
    kept = bench.project.models.layers(PREPARED)
    assert kept[1] == Layer(
        draws="named", of=label, style="spacefill", colour="one", tint="#5b3fd6", opacity=0.5
    )
    with pytest.raises(InvalidValueError, match="No residue matches"):
        bench.set(item, "view", field="layers.1.of", value="GLU 9999")
    bench.set(item, "view", action="reset-layers")
    assert _components(_scene(bench, PREPARED)) == _components(before)


def test_ver116_i_a_layer_of_the_tools_residues_draws_the_picked_residue(bench: Bench) -> None:
    # The layer *Add layer* appends draws what is picked: none drawn before a pick, every
    # picked residue's selector after it.
    item = f"molecular/{PREPARED}"
    bench.set(item, "view", action="add-layer")
    assert len(_components(_scene(bench, PREPARED))) == 1
    bench.molecular._writes.pick(bench.context(), str(bench.root), PREPARED, "A:110")
    _, picked = _components(_scene(bench, PREPARED))
    assert picked["params"]["selector"] == [selector_of("A:110")]
    assert picked["children"][0]["params"] == {"type": "ball_and_stick"}


def test_ver116_i_a_layer_coloured_by_variation_takes_residue_rmsf_nm(bench: Bench) -> None:
    # The variation's colours, one a residue, are viridis over the library's numbers from 0 to
    # the largest; the bar's ends are the server's text of 0 and that largest.
    import numpy as np

    from nanopnp.gui.geometry import lookup_table
    from nanopnp.structure.ensemble import PAYLOAD_NAME, AlignedEnsemble

    item = f"molecular/{FRAMES}"
    bench.set(item, "view", field="layers.0.colour", value="variation")
    scene = _scene(bench, FRAMES)
    (representation,) = _components(scene)[0]["children"]
    address = representation["children"][1]["params"]["uri"]
    assert "by=variation" in address
    shown = bench.molecular._scenes.file(bench.context(), FRAMES, "colours", by="variation")
    assert isinstance(shown, Text)
    rows = json.loads(shown.text)
    model = MolecularModel(bench.project, FRAMES)
    stored = model.artefacts()["structure"]
    keys, spread = AlignedEnsemble.read(Path(stored.payload[PAYLOAD_NAME])).residue_rmsf_nm()
    colours = lookup_table("viridis")
    last, most = len(colours) - 1, float(np.max(spread))
    expected = [
        "#{:02x}{:02x}{:02x}".format(*(int(c) for c in colours[round(last * value / most)]))
        for value in spread.tolist()
    ]
    assert len(rows) == len(keys)
    assert [row["auth_seq_id"] for row in rows] == [resid for _, resid, _ in keys]
    assert [row["color"] for row in rows] == expected
    assert most > 0
    bar = scene["bar"]
    assert bar is not None
    assert bar["high"] == Context(project=None).look.text(most, "nm")


def test_ver142_c_registration_residues_names_its_term_though_no_case_value_does(
    bench: Bench,
) -> None:
    form = bench.molecular.pane(bench.context(), f"molecular/{PREPARED}", "molecular:prepare")
    assert isinstance(form, dict)
    fields = {field["id"]: field for section in form["sections"] for field in section["fields"]}
    assert fields["prepare.registration"]["term"] == "registration-residues"
    assert fields["structure.symmetry.point_group"]["term"] == "point-group"
    assert "term" not in fields["prepare.centre"]


def test_ver142_b_a_hidden_layer_is_in_no_component_and_brings_the_view_no_colour_bar(
    bench: Bench,
) -> None:
    # A bar that stays for a layer nobody sees would name colours that the picture lacks.
    item = f"molecular/{PREPARED}"
    bench.set(item, "view", action="add-layer")
    for part, value in (("draws", "all"), ("colour", "one")):
        bench.set(item, "view", field=f"layers.1.{part}", value=value)
    both = _scene(bench, PREPARED)
    assert both["bar"]["title"] == "Residue charge"
    bench.set(item, "view", field="layers.0.shown", value=False)
    hidden = _scene(bench, PREPARED)
    assert _components(hidden) == _components(both)[1:]
    assert hidden["bar"] is None
    assert [layer.shown for layer in bench.project.models.layers(PREPARED)] == [False, True]
    bench.set(item, "view", field="layers.0.shown", value=True)
    assert _scene(bench, PREPARED)["bar"] == both["bar"]


def _layer_rows(bench: Bench) -> list[dict[str, Any]]:
    form = bench.molecular.pane(bench.context(), f"molecular/{PREPARED}", "molecular:view")
    assert isinstance(form, dict)
    (table,) = [
        table
        for section in form["sections"]
        for table in section["tables"]
        if table["id"] == "layers"
    ]
    rows: list[dict[str, Any]] = table["rows"]
    return rows


def test_ver116_i_a_layers_line_says_what_it_draws_and_opens_on_the_values_it_reads(
    bench: Bench,
) -> None:
    # A box that a layer does not read would be set with no effect; a line that named another
    # style or colour than the scene's would mislead.
    item = f"molecular/{PREPARED}"
    (row,) = _layer_rows(bench)
    read = ["draws", "style", "colour", "opacity"]
    assert row["folds"] and row["shown"]["value"] is True
    assert (row["label"], row["swatch"]) == ("Everything, cartoon", [])
    assert [field["id"] for field in row["fields"]] == [f"layers.0.{part}" for part in read]
    for part, value in (("draws", "chain"), ("of", "A"), ("style", "surface"), ("colour", "one")):
        bench.set(item, "view", field=f"layers.0.{part}", value=value)
    (row,) = _layer_rows(bench)
    tint = Layer().tint
    assert (row["label"], row["swatch"]) == ("Chain A, surface", [tint])
    read = ["draws", "of", "style", "colour", "tint", "opacity"]
    assert [field["id"] for field in row["fields"]] == [f"layers.0.{part}" for part in read]
    bench.set(item, "view", field="layers.0.colour", value="charge")
    (row,) = _layer_rows(bench)
    stops = _scene(bench, PREPARED)["bar"]["stops"]
    assert (row["swatch"][0], row["swatch"][-1]) == (stops[0], stops[-1])


def _drawn_as(components: list[dict[str, Any]]) -> list[tuple[object, object, list[object]]]:
    # Each layer's selector, style and own colour and opacity, the addresses and the cut aside.
    found = []
    for component in components:
        (representation,) = component["children"]
        own = [
            child
            for child in representation["children"]
            if child["kind"] in ("opacity", "color") and child["params"].get("color") != NEUTRAL
        ]
        found.append((component["params"]["selector"], representation["params"]["type"], own))
    return found


def test_ver116_i_meso_draws_the_list_molecular_draws_and_writes_the_same_list(
    bench: Bench,
) -> None:
    # Meso drawing a list of its own, or writing one Molecular does not read, would show the
    # same model two ways (RUL-8.14-4).
    molecular = bench.meso.model(bench.context(), PORE).molecular()
    assert molecular == PREPARED
    bench.set(f"molecular/{PREPARED}", "view", action="add-layer")
    bench.molecular._writes.pick(bench.context(), str(bench.root), PREPARED, "A:110")
    for part, value in (("draws", "charged"), ("style", "putty"), ("colour", "one")):
        bench.set(f"molecular/{PREPARED}", "view", field=f"layers.1.{part}", value=value)
    bench.meso.set(
        bench.context(),
        str(bench.root),
        f"continuum/{PORE}",
        "meso:density",
        field="layers.1.opacity",
        value=0.4,
    )
    meso = bench.meso.scene(bench.context(), PORE)
    assert isinstance(meso, dict)
    drawn = _drawn_as(_components(meso))
    assert drawn == _drawn_as(_components(_scene(bench, PREPARED)))
    assert len(drawn) == 2
    assert drawn[1][1] == "putty"
    assert {"kind": "opacity", "params": {"opacity": 0.4}} in drawn[1][2]
    assert bench.project.models.layers(PREPARED)[1].opacity == 0.4


@pytest.fixture(scope="module")
def charged_tube(tmp_path_factory: pytest.TempPathFactory) -> Opened:
    return Opened(boot("charged-tube", tmp_path_factory.mktemp("layers")))


def test_ver116_i_a_pqr_models_list_draws_its_cartoon_as_spheres(charged_tube: Opened) -> None:
    # A PQR model's atoms hold no backbone, so a cartoon would draw nothing at all.
    project = charged_tube.project
    assert project is not None
    meso = MesoSide(charged_tube)
    context = Context(project=project)
    name = project.items("continuum")[0]
    pqr = meso.model(context, name).molecular()
    assert pqr in project.items("molecular")
    assert project.models.layers(str(pqr)) == [Layer()]
    scene = meso.scene(context, name)
    assert isinstance(scene, dict)
    ((selector, style, _),) = _drawn_as(_components(scene))
    assert (selector, style) == ("all", "spacefill")


def _orientation(bench: Bench) -> dict[str, Any]:
    drawn = bench.molecular._scenes.scene(bench.context(), PREPARED, part="orientation")
    assert isinstance(drawn, dict)
    return drawn


def test_ver116_j_a_typed_draft_draws_the_source_where_a_save_would_place_it(
    bench: Bench,
) -> None:
    # Orientation drawing the built ensemble while a tilt is typed would show the pore where it
    # is, not where a save puts it (REV-243); the transform is the library's own placement.
    import numpy as np

    from nanopnp.structure.orient import axis_of_angles, placement, read_pore

    item = f"molecular/{PREPARED}"
    untyped = _orientation(bench)
    assert _structure_addresses(untyped)
    bench.set(item, "prepare", field="prepare.tilt", value=10)
    bench.set(item, "prepare", field="prepare.azimuth", value=30)
    typed = _orientation(bench)
    download = typed["document"]["root"]["children"][0]
    assert "what=source" in download["params"]["url"]
    structure = download["children"][0]["children"][0]
    transform = structure["children"][0]
    assert transform["kind"] == "transform"
    model = MolecularModel(bench.project, PREPARED)
    source = model.raw_source()
    assert source is not None
    held = draft(model)
    placed = placement(
        read_pore(source, "all"),
        cis_end=held.cis_end,
        centroid_z_nm=float(held.centre),
        axis=axis_of_angles(10.0, 30.0),
    )
    rotation = np.asarray(transform["params"]["rotation"]).reshape(3, 3).T
    assert np.array_equal(rotation, placed.rotation)
    assert transform["params"]["translation"] == [float(each) for each in placed.shift_a]
    shown = bench.molecular._scenes.file(bench.context(), PREPARED, "source")
    assert isinstance(shown, Text)
    assert shown.text == source.read_text(encoding="utf-8")
    assert typed["framing"] != untyped["framing"]
    bench.set(item, "prepare", field="prepare.tilt", value=20)
    assert _orientation(bench)["framing"] == typed["framing"]


def _stamp(scene: dict[str, Any], what: str) -> str:
    (stamp,) = {
        found.group(1)
        for address in scene["files"].values()
        if f"what={what}" in address and (found := re.search(r"[?&]v=([0-9a-f]+)", address))
    }
    return stamp


def test_ver124_d_a_molecules_text_is_built_once_while_what_it_is_made_of_stands(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Built anew at each read, a pick on a large pore formats every atom twice; kept past a
    # rebuild, the view draws the structure before it.
    molview_tables._TEXTS.clear()
    built: list[int] = []
    formats = molview_structure._pdb_text

    def counted(*args: Any) -> str:  # noqa: ANN401 - as the function counted takes them
        built.append(1)
        return formats(*args)

    for part in (molview_structure, molview_tables):
        monkeypatch.setattr(part, "_pdb_text", counted)
    first = _scene(bench, FRAMES)
    assert _scene(bench, FRAMES)["files"] == first["files"]
    shown = bench.molecular._scenes.file(bench.context(), FRAMES, "structure")
    assert isinstance(shown, Text)
    assert len(built) == 1
    assert _stamp(first, "structure") == hashlib.sha256(shown.text.encode()).hexdigest()[:12]
    other = bench.molecular._scenes.file(bench.context(), FRAMES, "structure", frame="1")
    assert isinstance(other, Text)
    assert (len(built), other.text != shown.text) == (2, True)

    stored = MolecularModel.artefacts

    def rebuilt(model: MolecularModel) -> Mapping[str, Artefact]:
        return {
            name: dataclasses.replace(each, parameters={**each.parameters, "rebuilt": True})
            for name, each in stored(model).items()
        }

    monkeypatch.setattr(MolecularModel, "artefacts", rebuilt)
    assert _stamp(_scene(bench, FRAMES), "structure") == _stamp(first, "structure")
    assert len(built) == 3


def test_ver124_d_a_rebuild_that_changes_a_later_frame_alone_moves_the_address_that_draws_it(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Stamped by the first frame's text, an overlay kept its addresses, and the viewer went on
    # drawing the frame that it read before.
    molview_tables._TEXTS.clear()
    root, item = str(bench.project.root), f"molecular/{FRAMES}"

    def drawn(*, overlay: bool) -> dict[str, Any]:
        bench.set(item, "view", field="look.overlay", value=overlay)
        return _scene(bench, FRAMES)

    def shown(frame: str) -> dict[str, Any]:
        bench.molecular._writes.frame(bench.context(), root, FRAMES, frame)
        return _scene(bench, FRAMES)

    def seen() -> tuple[str, dict[str, Any], str]:
        whole = drawn(overlay=True)
        drawn(overlay=False)
        return (_stamp(shown("1"), "structure"), whole, _stamp(shown("2"), "structure"))

    try:
        first, overlay, second = seen()
        texts = molview_tables._structure

        def moved(model: MolecularModel, frame: int) -> Any:  # noqa: ANN401 - as it returns
            found = texts(model, frame)
            if frame != 1:
                return found
            text = found.text + "REMARK moved\n"
            stamp = hashlib.sha256(text.encode()).hexdigest()[:12]
            return dataclasses.replace(found, text=text, stamp=stamp)

        monkeypatch.setattr(molview_tables, "_structure", moved)
        now, laid, later = seen()
        assert _stamp(laid, "structure") != _stamp(overlay, "structure")
        assert (now == first, later != second) == (True, True)
        assert laid["framing"] == overlay["framing"], "the camera stays"
    finally:
        shown("1")


def test_ver124_d_one_drawing_reads_its_atom_table_once_until_it_is_written_again(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Each of a drawing's texts, colours and counts read the whole ensemble's table again.
    read: list[Path] = []
    reads = ProtonationTable.read

    def counted(path: Path) -> ProtonationTable:
        read.append(path)
        return reads(path)

    monkeypatch.setattr(ProtonationTable, "read", staticmethod(counted))
    monkeypatch.setattr(molview_tables, "_TABLES", Stamped(most=2), raising=False)
    _scene(bench, FRAMES)
    _scene(bench, FRAMES)
    assert len(read) == 1
    stat = read[0].stat()
    os.utime(read[0], ns=(stat.st_atime_ns, stat.st_mtime_ns + 2_000_000_000))
    _scene(bench, FRAMES)
    assert len(read) == 2


def test_ver124_d_a_previewed_files_address_is_stamped_by_that_files_text(bench: Bench) -> None:
    # Stamped by the built structure's text, a source file written anew keeps its address, and the
    # viewer goes on drawing what it read from it before.
    molview_tables._TEXTS.clear()
    built = _stamp(_scene(bench, PREPARED), "structure")
    bench.set(f"molecular/{PREPARED}", "prepare", field="prepare.tilt", value=10)
    source = MolecularModel(bench.project, PREPARED).raw_source()
    assert source is not None

    def stamped() -> str:
        shown = bench.molecular._scenes.file(bench.context(), PREPARED, "source")
        assert isinstance(shown, Text)
        assert shown.text == source.read_text(encoding="utf-8")
        stamp = _stamp(_orientation(bench), "source")
        assert stamp == hashlib.sha256(shown.text.encode()).hexdigest()[:12]
        return stamp

    before = stamped()
    assert before != built
    text, moved = source.read_text(encoding="utf-8"), source.stat().st_mtime + 2.0
    # As many bytes, so that the time alone tells the file is another.
    assert "  1.00" in text
    source.write_text(text.replace("  1.00", "  0.90", 1), encoding="utf-8")
    os.utime(source, (moved, moved))
    assert stamped() != before


def test_ver116_j_another_structure_file_takes_no_turn_or_registration_of_the_one_before(
    bench: Bench, tmp_path: Path
) -> None:
    # A saved file was turned about the axis of the file before it, and nothing said so.
    item = f"molecular/{PREPARED}"
    for path, value in (("tilt", 7.0), ("azimuth", 30.0), ("registration", "105:110")):
        bench.set(item, "prepare", field=f"prepare.{path}", value=value)
    before = MolecularModel(bench.project, PREPARED)
    source = before.raw_source()
    assert source is not None
    assert draft(before).tilt == 7.0
    other = tmp_path / "other.pdb"
    other.write_bytes(source.read_bytes() + b"REMARK other\n")
    bench.set(item, "prepare", field="structure.source.path", value=str(other))
    after = MolecularModel(bench.project, PREPARED)
    held = draft(after)
    molecular_logic._DRAFTS.clear()
    assert held == draft(after), "a restarted server would prepare the file otherwise"
    assert (held.tilt, held.azimuth) == (None, None)
    # Named by another program, a file is as new, and what was typed was of the one before.
    bench.set(item, "prepare", field="prepare.tilt", value=7.0)
    named = Project.open(bench.root)
    path = named.inputs.path_for("molecular", source)
    named.models.set_value("molecular", PREPARED, SOURCE, path)
    turned = draft(MolecularModel(bench.project, PREPARED))
    assert (turned.tilt, turned.typed) == (None, False)


def test_ver116_l_a_number_that_is_not_finite_is_refused_and_not_held(bench: Bench) -> None:
    # Held, it stopped the pane that could correct it from opening.
    item = f"molecular/{PREPARED}"
    for value in ("nan", "inf"):
        with pytest.raises(InvalidValueError, match="finite"):
            bench.set(item, "prepare", field="prepare.centre", value=value)
    assert bench.molecular.pane(bench.context(), item, "prepare")


def test_gui_a_waiting_build_dropped_from_the_queue_is_cancelled_and_not_refused(
    bench: Bench,
) -> None:
    # It read as a build that crashed, and stood in the list of problems.
    queue = bench.opened.bench.queue
    queue.limit = 0
    item = f"molecular/{PORE}"
    bench.set(item, "prepare", action="build")
    entry = queue.entries[-1]
    assert entry.status == "waiting"
    bench.frame.drop(bench.context(), entry.number)
    model = bench.molecular._read.model(bench.context(), item)
    assert model.refusal() is None
    assert not model.building
    assert entry.cause == "dropped"
    assert not refusals(bench.project)


class _Child:
    # A build's process that ends when it is told to.
    ended = False

    def drain(self) -> list[Any]:
        return [Finished("")] if self.ended else []


@pytest.mark.parametrize("read_before", [False, True])
def test_gui_a_build_that_ends_while_its_states_are_read_is_running_or_built(
    bench: Bench, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, read_before: bool
) -> None:
    # The store was looked in before the build ended and the build after it, so that a stage just
    # built was said to be neither running nor built.
    model = bench.molecular._read.model(bench.context(), f"molecular/{PORE}")
    ticked = dataclasses.replace(model)
    child, queue = _Child(), bench.opened.bench.queue
    entry = queue.add(f"{PORE} to structure", "running", poll=ticked.poll)
    process: Any = child
    model._held.build = builds._Build(process, entry, tmp_path / "case", "structure", "structure")
    model._held.refusal = None

    def end() -> None:
        # As the queue's own thread does, by another object of the model.
        child.ended = True
        queue.tick()

    def stored() -> dict[str, Artefact]:
        found: Any = {"structure": None} if child.ended else {}
        if not child.ended and not read_before:
            end()
        return found

    monkeypatch.setattr(model, "_artefacts", stored)
    with model.keyed_once():
        if read_before:
            assert model.artefacts() == {}
            end()
            assert model.states()["structure"] == "built"
        else:
            assert model.states()["structure"] == "building"
            assert model.states()["structure"] == "built"
    assert entry.status == "done"


def test_ver116_i_another_charge_edit_gives_the_changed_colours_another_address(
    bench: Bench,
) -> None:
    # The viewer reads one address once, so it went on marking the first edit's residues.
    bench.set(f"molecular/{PREPARED}", "view", field="layers.0.colour", value="changed")
    model = bench.molecular._read.model(bench.context(), f"molecular/{PREPARED}")
    acids = [each for each in model.residue_choices() if each.startswith(("GLU", "ASP"))]
    addresses = []
    for held in (acids[:1], acids[:2]):
        edits = [{"residue": each, "state": "neutral"} for each in held]
        bench.project.models.set_value("molecular", PREPARED, "charge.edits", edits)
        scene = bench.meso.scene(bench.context(), PORE)
        assert isinstance(scene, dict)
        addresses.append({each for each in scene["files"] if "colour=changed" in each})
    assert all(addresses)
    assert addresses[0].isdisjoint(addresses[1])


def _held(bench: Bench) -> tuple[object, object, object]:
    side = bench.molecular
    with side.lock:
        return copy.deepcopy((side.looks, side.edits, side.dismissed))


def test_ver116_p_no_read_of_a_form_scene_table_or_plot_changes_what_the_side_holds(
    bench: Bench,
) -> None:
    # A read that held the tool would move the view's picks to every chain's copy while a
    # form of Charge edit was read under another tool shown.
    item = f"molecular/{PREPARED}"
    context = bench.context()
    root = str(bench.root)
    bench.molecular._writes.shown(context, root, item, "molecular:view")
    bench.set(item, "view", field="look.colour", value="chain")
    before = _held(bench)
    side = bench.molecular
    side.tools(context)
    for tool in next(suite for suite in SUITES if suite.id == "molecular").tools:
        side.pane(context, item, f"molecular:{tool.id}")
    # Last a tool other than the one shown, whichever the suite's order ends on.
    side.pane(context, item, "molecular:edit")
    side.states(context, item)
    side.states(context)
    side._scenes.scene(context, PREPARED)
    side._scenes.scene(context, PREPARED, part="orientation")
    side._scenes.file(context, PREPARED, "structure")
    side._scenes.groups(context, PREPARED)
    side._scenes.groups(context, FRAMES)
    side._scenes.titration(context, PREPARED)
    side._scenes.titration(context, FRAMES)
    side._scenes.rmsd(context, PREPARED)
    side._scenes.rmsd(context, FRAMES)
    side._scenes.exposed(context, PREPARED)
    assert _held(bench) == before


def test_ver116_p_the_shown_write_holds_the_tool_and_names_the_topic_only_where_it_changed(
    bench: Bench,
) -> None:
    item = f"molecular/{PREPARED}"
    root = str(bench.root)
    first = bench.context()
    bench.molecular._writes.shown(first, root, item, "molecular:edit")
    again = bench.context()
    bench.molecular._writes.shown(again, root, item, "molecular:edit")
    look = bench.molecular._read.look(MolecularModel(bench.project, PREPARED))
    assert look["tool"] == "edit"
    assert TOPIC in first.topics
    assert TOPIC not in again.topics


def test_ver116_k_frames_rmsd_draws_the_stages_numbers_and_a_points_pick_shows_its_frame(
    bench: Bench,
) -> None:
    # The plot's numbers are the stage's record; a third route, the aligned frames' C-alphas
    # against the first frame's, catches a record read from the wrong key or out of order.
    import numpy as np

    from nanopnp.structure.ensemble import PAYLOAD_NAME, AlignedEnsemble

    item = f"molecular/{FRAMES}"
    context = bench.context()
    root = str(bench.root)
    model = MolecularModel(bench.project, FRAMES)
    stored = model.artefacts()["structure"]
    recorded = stored.summary["superposition"]["rmsd_nm"]
    ensemble = AlignedEnsemble.read(Path(stored.payload[PAYLOAD_NAME]))
    carbons = ensemble.positions_nm[:, ensemble.name == "CA"].astype(np.float64)
    third = np.sqrt(np.mean(np.sum((carbons - carbons[0]) ** 2, axis=2), axis=1))

    scene = bench.molecular._scenes.rmsd(context, FRAMES)
    assert isinstance(scene, dict)
    (series,) = scene["series"]
    assert series["x"] == [1.0, 2.0, 3.0]
    assert scene["panels"][0]["x"]["ticks"] == [1.0, 2.0, 3.0]
    assert series["y"] == recorded
    # The first frame's fit on itself is zero to the superposition's rounding.
    assert abs(series["y"][0]) < 1e-12
    assert min(series["y"][1:]) > 1e-3
    np.testing.assert_allclose(series["y"], third, rtol=0, atol=1e-5)
    assert [rule["x"] for rule in scene["rules"]] == [1.0]
    assert scene["picks"] == {"rmsd": ["1", "2", "3"]}
    assert scene["writes"]["pick"] == "molecular/frame"

    moving = bench.context()
    picked = bench.molecular._writes.frame(moving, root, FRAMES, "3")
    assert picked == {"said": "Frame shown: 3."}
    assert bench.molecular._read.look(model)["frame"] == 2
    again = bench.molecular._scenes.rmsd(bench.context(), FRAMES)
    assert isinstance(again, dict)
    assert [rule["x"] for rule in again["rules"]] == [3.0]
    # The plot's mark, the molecule and the form follow the frame by this topic alone.
    assert set(moving.topics) & set(scene["topics"])
    form = bench.molecular.pane(bench.context(), item, "molecular:ensemble")
    (frame,) = [
        field
        for section in form["sections"]
        for field in section["fields"]
        if field["id"] == "look.frame"
    ]
    assert (frame["kind"], frame["value"], frame["min"], frame["max"]) == ("slider", 3, 1, 3)
    # A file of models records no time and each of its frames is kept: the slider's value is the
    # file's frame, so the form says nothing under it.
    assert frame["hint"] is None
    for refused in ("0", "4", "1.5", None):
        with pytest.raises(InvalidValueError):
            bench.molecular._writes.frame(bench.context(), root, FRAMES, refused)
    assert bench.molecular._read.look(model)["frame"] == 2


def test_ver116_k_one_frames_ensemble_holds_its_frame_and_draws_one_point(bench: Bench) -> None:
    item = f"molecular/{PREPARED}"
    form = bench.molecular.pane(bench.context(), item, "molecular:ensemble")
    (frame,) = [
        field
        for section in form["sections"]
        for field in section["fields"]
        if field["id"] == "look.frame"
    ]
    assert frame["kind"] == "number"
    assert frame["held"] == "The ensemble holds one frame."
    scene = bench.molecular._scenes.rmsd(bench.context(), PREPARED)
    assert isinstance(scene, dict)
    (point,) = scene["series"][0]["y"]
    assert abs(point) < 1e-12


def _edit_form(bench: Bench) -> tuple[list[str], list[list[str]], dict[str, Any]]:
    # Charge edit's sentence for the edit in hand, each listed edit's, and its residue field.
    form = bench.molecular.pane(bench.context(), f"molecular/{PREPARED}", "molecular:edit")
    notes = [
        line
        for section in form["sections"]
        for note in section["notes"]
        if note["id"] == "net-change"
        for line in note["lines"]
    ]
    rows = [
        row["lines"]
        for section in form["sections"]
        for table in section["tables"]
        if table["id"] == "edits"
        for row in table["rows"]
    ]
    (residue,) = [
        field
        for section in form["sections"]
        for field in section["fields"]
        if field["id"] == "edit.residue"
    ]
    return notes, rows, residue


def test_ver116_l_charge_edit_says_net_charge_changes_numbers_for_the_edit_in_hand_and_each_listed(
    bench: Bench,
) -> None:
    # The form's numbers are the library's, each edit counted after the ones listed before it:
    # a sentence from another table, or each edit counted alone, would read plausibly.
    from nanopnp.charge.edits import net_charge_change
    from nanopnp.charge.protonation import PAYLOAD_NAME, ProtonationTable
    from nanopnp.io.resolved import ResolvedEdit

    item = f"molecular/{PREPARED}"
    model = MolecularModel(bench.project, PREPARED)
    table = ProtonationTable.read(Path(model.artefacts()["protonation"].payload[PAYLOAD_NAME]))
    text = Context(project=None).look.text
    named = model.residue_choices()
    acid = next(label for label in named if label.startswith(("GLU ", "ASP ")))
    other = next(label for label in named if label != acid and label.startswith("LYS "))
    notes, rows, residue = _edit_form(bench)
    assert residue["search"] is True
    assert notes == []
    assert rows == []

    bench.set(item, "edit", field="edit.residue", value=acid)
    bench.set(item, "edit", field="edit.kind", value="state")
    bench.set(item, "edit", field="edit.state", value="neutral")
    resid = int(acid.split()[1])
    first = net_charge_change(table, [ResolvedEdit(acid[:3], resid, "", "state", "neutral")])
    net = table.q_net_e()
    (said,) = _edit_form(bench)[0]
    chains = len(set(table.residue_chain.tolist()))
    assert len(set(first.tolist())) == 1
    assert said == (
        f"{chains} copies: +{text(float(first[0]), 'e')}, the net charge from "
        f"{text(float(net[0]), 'e')} to {text(float(net[0] + first[0]), 'e')}."
    )

    bench.set(item, "edit", action="add-edit")
    bench.set(item, "edit", field="edit.residue", value=other)
    bench.set(item, "edit", field="edit.kind", value="charge_change_e")
    bench.set(item, "edit", field="edit.number", value="-1")
    notes, rows, _ = _edit_form(bench)
    assert rows == [[said]]
    second = -1.0 * chains
    assert notes == [
        f"{chains} copies: {text(second, 'e')}, the net charge from "
        f"{text(float(net[0] + first[0]), 'e')} to {text(float(net[0] + first[0] + second), 'e')}."
    ]


def _protonation(bench: Bench, name: str) -> tuple[Any, dict[str, Any]]:
    from nanopnp.charge.protonation import PAYLOAD_NAME, ProtonationTable

    stored = MolecularModel(bench.project, name).artefacts()["protonation"]
    return ProtonationTable.read(Path(stored.payload[PAYLOAD_NAME])), dict(stored.summary)


def test_ver116_m_titratable_groups_holds_the_frame_shown_with_each_groups_lowest_and_highest_pka(
    bench: Bench,
) -> None:
    # A table that read the first frame whatever the frame shown, or took its range from one
    # frame, reads plausibly: the frame shown here is the third, whose pKa differ from the first's.
    import numpy as np

    from nanopnp.charge.titration import titrated_groups
    from nanopnp.gui.charge import ProtonationView

    table, summary = _protonation(bench, FRAMES)
    text = Context(project=None).look.text
    root = str(bench.root)
    bench.molecular._writes.frame(bench.context(), root, FRAMES, "3")
    rows = ProtonationView.build(table, summary).frame(2).rows
    first = ProtonationView.build(table, summary).frame(0).rows
    pka = np.asarray(table.group_pka, dtype=np.float64)
    assert any(a.pka != b.pka for a, b in zip(rows, first, strict=True))

    scene = bench.molecular._scenes.groups(bench.context(), FRAMES)
    assert isinstance(scene, dict)
    assert scene["columns"][2:5] == ["pKa", "Lowest pKa", "Highest pKa"]
    assert len(scene["rows"]) == len(rows) == len(table.group_type)

    def said(value: float | None) -> str:
        return "" if value is None or value != value else text(round(value, 2), "")

    for index, (cells, row) in enumerate(zip(scene["rows"], rows, strict=True)):
        assert cells[2] == said(row.pka)
        assert cells[3] == said(float(np.nanmin(pka[:, index])))
        assert cells[4] == said(float(np.nanmax(pka[:, index])))
        assert cells[5] == text(round(row.applied_e, 3), "")
        assert cells[7] == ("left unapplied" if row.unapplied else "applied")
    # A third route to the range, over the groups the curve titrates.
    for index, _, lowest, highest in titrated_groups(table):
        assert scene["values"][index][3:5] == [round(lowest, 2), round(highest, 2)]


def test_ver116_m_net_charge_against_ph_draws_averaged_net_charge_and_its_markers_keys_residues(
    bench: Bench,
) -> None:
    # The curve's numbers are the library's at each pH of 0 to 14 by 0.1, each frame's and their
    # mean; a marker keyed to another group's residue would pick plausibly and wrongly.
    import numpy as np

    from nanopnp.charge.titration import averaged_net_charge, titrated_groups

    table, summary = _protonation(bench, FRAMES)
    ph = np.arange(141) / 10.0
    curves = averaged_net_charge(table, ph)
    scene = bench.molecular._scenes.titration(bench.context(), FRAMES)
    assert isinstance(scene, dict)
    drawn = {series["id"]: series for series in scene["series"]}
    for frame in range(table.frames):
        series = drawn[f"frame-{frame + 1}"]
        np.testing.assert_allclose(series["x"], ph, rtol=0, atol=1e-12)
        assert series["y"] == curves[frame].tolist()
    np.testing.assert_allclose(drawn["mean"]["y"], curves.mean(axis=0), rtol=0, atol=1e-12)
    assert drawn["lowest"]["y"] == curves.min(axis=0).tolist()
    assert drawn["highest"]["y"] == curves.max(axis=0).tolist()
    case_ph = float(table.header["ph"])
    assert [rule["x"] for rule in scene["rules"]] == [case_ph]
    assert drawn["at-ph"]["y"] == table.q_net_e().tolist()
    # Rounded at the case's pH, the curve is each frame's net charge (PHY-16 step 3's NOTE).
    np.testing.assert_allclose(
        averaged_net_charge(table, [case_ph], rounded=True)[:, 0], table.q_net_e(), atol=1e-9
    )

    titrated = titrated_groups(table)
    assert 0 < len(titrated) <= len(table.group_type)
    assert drawn["groups"]["x"] == [mean for _, mean, _, _ in titrated]
    # The table's pH is a round step, written without zeros, and a pKa is computed.
    text = bench.context().look.text
    rows = scene["table"]["rows"]
    assert [row[1]["text"] for row in rows[: len(ph)]] == [text(at, "", exact=True) for at in ph]
    assert [row[1]["text"] for row in rows if row[0]["text"] == "Groups' pKa"] == [
        text(mean, "") for _, mean, _, _ in titrated
    ]
    on_curve = averaged_net_charge(table, [mean for _, mean, _, _ in titrated]).mean(axis=0)
    np.testing.assert_allclose(drawn["groups"]["y"], on_curve, rtol=0, atol=1e-12)
    model = MolecularModel(bench.project, FRAMES)
    with model.keyed_once():
        keyed = [str(row["key"]) for row in titration_states(model)]
    assert scene["picks"] == {"groups": [keyed[index] for index, _, _, _ in titrated]}
    assert scene["writes"]["pick"] == "molecular/pick"
    assert summary["ph"] == case_ph


def test_ver116_s_a_marker_picked_names_its_residue_and_charge_edit_shown_takes_it(
    bench: Bench,
) -> None:
    item = f"molecular/{FRAMES}"
    context = bench.context()
    root = str(bench.root)
    bench.molecular._writes.shown(context, root, item, "molecular:protonation")
    scene = bench.molecular._scenes.titration(context, FRAMES)
    assert isinstance(scene, dict)
    key = scene["picks"]["groups"][0]
    assert bench.molecular._writes.pick(bench.context(), root, FRAMES, key) == key
    model = MolecularModel(bench.project, FRAMES)
    form = bench.molecular.pane(bench.context(), item, "molecular:protonation")
    (note,) = [
        note for section in form["sections"] for note in section["notes"] if note["id"] == "picked"
    ]
    named = dict(residues(model))
    assert note["lines"] == [named[key]]
    (link,) = note["actions"]
    assert (link["command"], link["args"]) == (
        "app:show-tool",
        {"item": item, "tool": "molecular:edit"},
    )
    bench.molecular._writes.shown(bench.context(), root, item, "molecular:edit")
    resname, _, rest = named[key].partition(" ")
    number = rest.split(",")[0]
    from nanopnp.structure.protonated import parent_residue

    assert bench.molecular._read.edit(model)["residue"] == f"{parent_residue(resname)} {number}"


CHAINS = "structure.source.chains"


def _ticked(bench: Bench, item: str) -> dict[str, bool]:
    form = bench.molecular.pane(bench.context(), item, "molecular:prepare")
    (chains,) = [t for s in form["sections"] for t in s["tables"] if t["id"] == "chains"]
    return {row["id"]: row["pressed"] for row in chains["rows"]}


def test_ver116_a_a_save_writes_the_models_chains_as_the_prepared_file_names_them(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The prepared file names each chain of an assembly by one character. A model left with the
    # names of the file before it would build other chains, here chain B, which was A-2, for B.
    from nanopnp.gui.web.route import _upright
    from nanopnp.structure.orient import angles_of_axis, protein_chains
    from nanopnp.structure.read import load_universe, select
    from tests.tier1.structure.test_structure_axis import assembly_cif

    monkeypatch.setattr(bench.molecular._writes, "_build", lambda *_args: None)
    source = assembly_cif(tmp_path / "dimer.cif", ("A", "A-2", "B", "B-2"))
    item = bench.new()
    bench.set(item, "prepare", field=SOURCE, value=str(source))
    grouped = {CHAINS: "A+A-2,B+B-2", POINT_GROUP: "C2"}
    bench.project.models.set_values("molecular", FRESH, grouped)

    bench.set(item, "prepare", action="save-prepared")
    body = bench.body()
    prepared = bench.named(_value(body, SOURCE))
    assert _value(body, CHAINS) == "A+B,C+D"
    selected = select(load_universe(prepared), selection="protein", chains="A+B,C+D", n=2)
    assert selected.groups == (("A", "B"), ("C", "D"))
    assert _upright(MolecularModel(bench.project, FRESH))

    # The form ticks the names of the file a preparation reads, and a tick writes a character.
    bench.project.models.set_value("molecular", FRESH, CHAINS, "A,B")
    assert _ticked(bench, item) == {"A": True, "A-2": True, "B": False, "B-2": False}
    bench.set(item, "prepare", action="chain:B")
    assert _value(bench.body(), CHAINS) == "A,B,C"
    assert _ticked(bench, item) == {"A": True, "A-2": True, "B": True, "B-2": False}

    # A second save starts from the original file, with the chains ticked in it, which show no
    # axis of their own.
    record = MolecularModel(bench.project, FRESH).record()
    assert record is not None
    for field, angle in zip(("tilt", "azimuth"), angles_of_axis(record.axis), strict=True):
        bench.set(item, "prepare", field=f"prepare.{field}", value=angle)
    bench.set(item, "prepare", action="save-prepared")
    body = bench.body()
    assert _value(body, CHAINS) == "A,B,C"
    assert bench.named(_value(body, SOURCE)) != prepared
    assert protein_chains(bench.named(_value(body, SOURCE))) == ("A", "B", "C")
    raw = MolecularModel(bench.project, FRESH).raw_source()
    assert raw is not None
    assert raw.name == "dimer.cif"
    # A chain left out has no name in a file that does not hold it.
    assert MolecularModel(bench.project, FRESH).renamed() == {"A-2": "B", "B": "C"}

    # Another file takes the names back, since no character of the prepared file is one of its.
    other = assembly_cif(tmp_path / "other.cif", ("A", "A-2", "B", "B-2"), residues=30)
    bench.set(item, "prepare", field=SOURCE, value=str(other))
    assert _value(bench.body(), CHAINS) == "A,A-2,B"


@pytest.mark.parametrize("names", [("A", "B", "C"), ("A", "A-2", "B")], ids=["short", "long"])
def test_ver116_a_a_chain_ticked_that_the_prepared_file_lacks_is_named_and_not_left_out(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, names: tuple[str, ...]
) -> None:
    # Written as all, every chain ticked was built as the prepared file's two, while the form
    # showed all three kept.
    from nanopnp.structure.orient import protein_chains
    from nanopnp.structure.read import load_universe, select
    from tests.tier1.structure.test_structure_axis import assembly_cif

    monkeypatch.setattr(bench.molecular._writes, "_build", lambda *_args: None)
    source = assembly_cif(tmp_path / "trimer.cif", names)
    item = bench.new()
    bench.set(item, "prepare", field=SOURCE, value=str(source))
    *_, last = names
    bench.set(item, "prepare", action=f"chain:{last}")
    # Any three chains stand on a ring, of which two show no axis.
    for field in ("tilt", "azimuth"):
        bench.set(item, "prepare", field=f"prepare.{field}", value=0.0)
    bench.set(item, "prepare", action="save-prepared")
    two = {name: name != last for name in names}
    assert _ticked(bench, item) == two
    prepared = bench.named(_value(bench.body(), SOURCE))
    assert protein_chains(prepared) == ("A", "B")

    # A model that keeps all of the prepared file keeps those two, and the form says so.
    bench.project.models.set_value("molecular", FRESH, CHAINS, None)
    assert _ticked(bench, item) == two

    bench.set(item, "prepare", action=f"chain:{last}")
    assert _ticked(bench, item) == dict.fromkeys(names, True)
    assert _value(bench.body(), CHAINS) == "A,B,C"
    with pytest.raises(NanopnpError, match="C"):
        select(load_universe(prepared), selection="protein", chains="A,B,C", n=3)

    # Saved again, the file holds the three, and every chain is all of it.
    bench.set(item, "prepare", action="save-prepared")
    assert protein_chains(bench.named(_value(bench.body(), SOURCE))) == ("A", "B", "C")
    for _ in range(2):
        bench.set(item, "prepare", action=f"chain:{last}")
    assert _value(bench.body(), CHAINS) is None
    assert _ticked(bench, item) == dict.fromkeys(names, True)


def test_ver116_a_a_linked_variants_own_chains_follow_its_parents_file(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The variant reads its parent's file. Left with the names of the file before it, its chain B
    # would be the prepared file's B, which was A-2, and the variant would build other chains.
    from tests.tier1.structure.test_structure_axis import assembly_cif

    monkeypatch.setattr(bench.molecular._writes, "_build", lambda *_args: None)
    names = ("A", "A-2", "B", "B-2")
    item = bench.new()
    first = assembly_cif(tmp_path / "dimer.cif", names)
    bench.set(item, "prepare", field=SOURCE, value=str(first))
    models = bench.project.models
    models.fork("molecular", FRESH, "part", {CHAINS: "A,B"})
    models.fork("molecular", FRESH, "follows")
    # A variant that names a file of its own keeps its own names.
    models.fork("molecular", FRESH, "apart", {CHAINS: "A,B"})
    own = assembly_cif(tmp_path / "own.cif", names, residues=20)
    bench.set("molecular/apart", "prepare", field=SOURCE, value=str(own))
    # One refused for another value would select other chains once that value is mended.
    models.fork("molecular", FRESH, "refused", {CHAINS: "A,B"})
    refused = bench.project.path("molecular", "refused")
    written = yaml.safe_load(refused.read_text(encoding="utf-8"))
    written["structure"]["symmetry"] = {"point_group": ["no group"]}
    refused.write_text(yaml.safe_dump(written, sort_keys=False), encoding="utf-8")
    assert MolecularModel(bench.project, "refused").case() is None

    # A variant that cannot be written leaves the model and the others as they were.
    files = {each: bench.project.path("molecular", each) for each in (FRESH, "part", "refused")}
    before = {each: path.read_bytes() for each, path in files.items()}
    replace = Path.replace

    def held(self: Path, target: Path) -> Path:
        if target == files["refused"]:
            raise PermissionError(f"{target} is open in another program")
        return replace(self, target)

    with monkeypatch.context() as busy:
        busy.setattr(Path, "replace", held)
        with pytest.raises(PermissionError):
            bench.set(item, "prepare", action="save-prepared")
    assert {each: path.read_bytes() for each, path in files.items()} == before

    bench.set(item, "prepare", action="save-prepared")
    assert _value(bench.body("part"), CHAINS) == "A,C"
    assert _value(bench.body("refused"), CHAINS) == "A,C"
    assert _ticked(bench, "molecular/part") == {"A": True, "A-2": False, "B": True, "B-2": False}
    assert _value(bench.body("apart"), CHAINS) == "A,B"
    assert _value(bench.body("follows"), CHAINS) is None

    other = assembly_cif(tmp_path / "other.cif", names, residues=30)
    bench.set(item, "prepare", field=SOURCE, value=str(other))
    assert _value(bench.body("part"), CHAINS) == "A,B"


def test_ver116_a_a_kept_height_is_the_drafts_the_views_and_the_files(
    bench: Bench, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A form that showed one height, a view drawn at another and a file saved at a third would
    # each pass for the membrane's place.
    from nanopnp.structure.orient import read_pore
    from tests.tier1.structure.test_structure_axis import opm_pdb

    monkeypatch.setattr(bench.molecular._writes, "_build", lambda *_args: None)
    # The name alone says that a file is OPM's, and this one, no .gz, is any other's.
    source = tmp_path / "2wcd.opm.pdb"
    source.write_bytes(opm_pdb(turned_deg=8.0))
    item = bench.new()
    bench.set(item, "prepare", field=SOURCE, value=str(source))

    def model() -> MolecularModel:
        return MolecularModel(bench.project, FRESH)

    def shown() -> float:
        value = _prepare_fields(bench, item)["prepare.centre"]["value"]
        assert isinstance(value, float)
        return value

    assert not draft(model()).keep_height
    draft(model()).update(keep_height=True, typed=True)
    _, placed, (low, high) = molecular_logic.draft_placement(model(), draft(model()))
    assert placed.height == "file"
    assert shown() == round(placed.centroid_z_nm, 4) != 0.0

    bench.set(item, "prepare", action="save-prepared")
    record = model().record()
    prepared = model().source()
    assert record is not None
    assert prepared is not None
    assert (record.height, record.centroid_z_nm) == ("file", placed.centroid_z_nm)
    z = read_pore(prepared).calpha_a[:, 2]
    assert (z.min(), z.max()) == pytest.approx((low, high), rel=0.0, abs=1e-2)

    # The draft follows the record, and a flip keeps the height of the file, now below.
    assert draft(model()).keep_height
    assert shown() == round(record.centroid_z_nm, 4)
    bench.set(item, "prepare", action="flip")
    assert shown() == round(-record.centroid_z_nm, 4)

    # A height typed takes the place of the file's, 0 as any other.
    bench.set(item, "prepare", field="prepare.centre", value=0)
    assert not draft(model()).keep_height
    assert shown() == 0.0
    bench.set(item, "prepare", action="save-prepared")
    record = model().record()
    assert record is not None
    assert (record.height, record.centroid_z_nm) == ("typed", 0.0)


def _prepare_fields(bench: Bench, item: str) -> dict[str, dict[str, Any]]:
    form = bench.molecular.pane(bench.context(), item, "molecular:prepare")
    return {field["id"]: field for section in form["sections"] for field in section["fields"]}


def test_ver116_n_the_fetch_is_offered_only_switched_on_and_its_download_becomes_the_structure(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A fetch that ran with the setting off would reach the network unasked; one whose download
    # was not written as the model's first file would leave the model with no case.
    from nanopnp.gui.web.settings import Settings
    from nanopnp.gui.workbench.suites.molecular import FETCH_OFF
    from tests.tier1.structure.test_structure_fetch import DEPOSITED_CIF, databank

    item = bench.new()
    with databank(monkeypatch) as served:
        bench.opened.settings = Settings().with_user("fetch_structures", False)
        assert "fetch.id" not in _prepare_fields(bench, item)
        with pytest.raises(InvalidValueError, match=FETCH_OFF):
            bench.set(item, "prepare", action="fetch")
        assert served.asked == []

        bench.opened.settings = Settings().with_user("fetch_structures", True)
        opened = _prepare_fields(bench, item)["fetch.id"]
        assert (opened["held"], opened["hint"]) == (None, None)
        before = bench.model_file().read_bytes()
        bench.set(item, "prepare", field="fetch.id", value="0XXX")
        with pytest.raises(InvalidValueError, match="no entry 0XXX"):
            bench.set(item, "prepare", action="fetch")
        assert bench.model_file().read_bytes() == before
        assert not any(name.startswith("0xxx") for name in bench.inputs())

        bench.set(item, "prepare", field="fetch.id", value=" 2wcd ")
        assert bench.set(item, "prepare", action="fetch") is True
        assert served.asked == ["/0XXX.cif.gz", "/2WCD.cif.gz"]
    body = bench.body()
    fetched = bench.root / INPUTS_FOLDER / "2wcd.cif.gz"
    assert fetched.read_bytes() == DEPOSITED_CIF.read_bytes()
    assert bench.named(_value(body, SOURCE)) == fetched.resolve()
    assert _value(body, POINT_GROUP) == f"C{DEPOSITED_CHAINS}"
    shown = _prepare_fields(bench, item)["fetch.id"]
    assert shown["value"] == "2wcd"
    # The three ways to give a file stand together, and the file a fetch replaces is named over
    # its button.
    form = bench.molecular.pane(bench.context(), item, "molecular:prepare")
    assert isinstance(form, dict)
    titles = [each["title"] for each in form["sections"]]
    at = titles.index("Structure file")
    section, fetching = form["sections"][at : at + 2]
    assert [field["id"] for field in section["fields"]][:2] == [SOURCE, "fetch.id"]
    assert (section["actions"], fetching["title"], fetching["fields"]) == ([], None, [])
    assert [note["lines"] for note in fetching["notes"]] == [["Fetch replaces 2wcd.cif.gz."]]
    assert [action["id"] for action in fetching["actions"]] == ["fetch"]


def test_ver116_n_a_file_fetched_from_opm_keeps_its_membranes_place_unless_a_height_is_typed(
    bench: Bench, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A save that put the centroid at the study's height would lose the membrane's place, which
    # is why the file was taken from OPM, and every result would be for a pore misplaced in it.
    from nanopnp.gui.web.settings import Settings
    from nanopnp.structure.fetch import OPM_CITE
    from tests.tier1.structure.test_structure_fetch import databank

    monkeypatch.setattr(bench.molecular._writes, "_build", lambda *_args: None)
    bench.opened.settings = Settings().with_user("fetch_structures", True)
    item = bench.new()

    def model() -> MolecularModel:
        return MolecularModel(bench.project, FRESH)

    def typed(field: str, value: object) -> None:
        bench.set(item, "prepare", field=field, value=value)

    def height() -> tuple[object, str]:
        record = model().record()
        assert record is not None
        return round(record.centroid_z_nm, 4), record.height

    typed("fetch.id", "2WCD")
    with pytest.raises(InvalidValueError, match="whole number"):
        typed("fetch.assembly", 1.5)
    typed("fetch.assembly", 1)
    with databank(monkeypatch) as served:
        bench.set(item, "prepare", action="fetch")
        typed("fetch.source", "opm")
        fields = _prepare_fields(bench, item)
        assert fields["fetch.source"]["hint"] == OPM_CITE
        assert fields["fetch.assembly"]["held"]
        bench.set(item, "prepare", action="fetch")
        assert served.asked == ["/2WCD-assembly1.cif.gz", "/opm/2wcd.pdb"]
    assert {"2wcd-assembly1.cif.gz", "2wcd.opm.pdb.gz"} <= bench.inputs()

    # The box shows the height a save gives, and the record says that it is the file's.
    kept = _prepare_fields(bench, item)["prepare.centre"]["value"]
    assert kept != 0.0
    bench.set(item, "prepare", action="save-prepared")
    assert height() == (kept, "file")

    # A study whose membrane is elsewhere would lose the place kept, with nothing said.
    def warned(centre_z_nm: float) -> list[str]:
        membrane = Membrane(centre_z_nm=centre_z_nm)
        with monkeypatch.context() as paired:
            paired.setattr(MolecularModel, "membrane", lambda _self: (membrane, "tube"))
            return [said for _, said in model().membrane_warning(Look().text)]

    assert warned(0.0) == []
    [said] = warned(1.5)
    assert "OPM" in said and "study tube's membrane is centred at 1.5" in said

    typed("prepare.centre", 1.0)
    bench.set(item, "prepare", action="save-prepared")
    assert height() == (1.0, "typed")

    # Emptied, the box gives the file's height back.
    typed("prepare.centre", None)
    assert _prepare_fields(bench, item)["prepare.centre"]["value"] == kept
    bench.set(item, "prepare", action="save-prepared")
    assert height() == (kept, "file")


def test_ver119_j_a_forks_last_edit_removed_reads_no_edit_of_its_edited_source(
    bench: Bench,
) -> None:
    models = bench.project.models
    edit = [{"residue": "ASP 64", "state": "neutral"}]
    other = [{"residue": "GLU 7", "state": "neutral"}]
    models.set_value("molecular", PREPARED, "charge.edits", edit)
    models.save_variant(PREPARED, "forked", other)
    bench.set("molecular/forked", "edit", action="remove-edit:0")
    assert bench.body("forked")["charge"] == {"edits": []}
    assert models.build_case("molecular", "forked").charge.edits == []
    assert bench.body(PREPARED)["charge"]["edits"] == edit
    # Over a source with no edit, a fork whose last edit goes holds nothing.
    models.set_value("molecular", PREPARED, "charge.edits", None)
    models.set_value("molecular", "forked", "charge.edits", other)
    bench.set("molecular/forked", "edit", action="remove-edit:0")
    assert bench.body("forked").keys() == {"schema", "name", "variant_of"}


# -- VER-106: what each tool's form, scene and table hold, and what each write changes ------------

BUILD_WAIT_S = 120.0
"""How long a build of the pore's model, in a child process, may take."""
NEAR_BLACK = "#0d0f13"


def _states(bench: Bench, name: str) -> dict[str, str]:
    found = bench.molecular.states(bench.context(), f"molecular/{name}")
    assert isinstance(found, dict)
    return {tool.removeprefix("molecular:"): each["state"] for tool, each in found.items()}


def _sections(bench: Bench, name: str, tool: str) -> list[dict[str, Any]]:
    found = bench.molecular.pane(bench.context(), f"molecular/{name}", f"molecular:{tool}")
    assert isinstance(found, dict)
    sections: list[dict[str, Any]] = found["sections"]
    return sections


def _form_field(sections: list[dict[str, Any]], identifier: str) -> dict[str, Any]:
    (found,) = [f for section in sections for f in section["fields"] if f["id"] == identifier]
    return dict(found)


def _built(bench: Bench, name: str, tool: str, state: str) -> None:
    # Start a tool's build and move the queue on, as the server's pump does, until the tool is
    # in ``state`` and the queue's entry has ended.
    queue = bench.opened.bench.queue
    bench.set(f"molecular/{name}", tool, action="build")
    entry = queue.entries[-1]

    def pumped() -> bool:
        if _states(bench, name)[tool] == state and entry.status not in {"waiting", "running"}:
            return True
        if state == "built" and entry.status == "failed":
            pytest.fail("\n".join([f"{tool} of {name} failed. The log ends:", *queue.log[-20:]]))
        queue.tick()
        bench.opened.run_due()
        return False

    until(pumped, f"{tool} of {name} {state}", BUILD_WAIT_S)
    assert entry.status == ("done" if state == "built" else "failed")


def test_ver106_b_the_deposited_build_is_blocked_by_the_orientation_check_with_its_numbers(
    bench: Bench,
) -> None:
    _built(bench, PORE, "prepare", "blocked")
    assert _states(bench, PORE)["ensemble"] == "blocked"
    # The third route: the library's own walk of the deposited model.
    session = bench.project.session()
    session.write = False
    with pytest.raises(SymmetryGateError) as raised:
        session.run(bench.project.models.build_case("molecular", PORE), upto="structure")
    error = raised.value
    numbers = dict(error.numbers)
    (note,) = [
        note
        for section in _sections(bench, PORE, "ensemble")
        for note in section["notes"]
        if note["id"] == "refusal"
    ]
    text = bench.context().look.text
    said = " ".join(note["lines"])
    assert error.criterion == "orientation"
    assert note["verdict"] is True
    assert note["title"] == "The structure is tilted from the z axis"
    for name in ("tilt_deg", "limit_deg"):
        exact = name == "limit_deg"
        assert text(float(numbers[name]), "\N{DEGREE SIGN}", exact=exact) in said, name
    assert note["detail"] == [error.message.replace(f"{bench.root}/", "")]
    assert SOURCE in [each["field"] for each in note["actions"]]


def test_ver106_e_a_residue_found_and_one_clicked_are_each_the_scenes_one_pick(
    bench: Bench,
) -> None:
    item, context, root = f"molecular/{PREPARED}", bench.context(), str(bench.root)
    bench.molecular._writes.shown(context, root, item, "molecular:protonation")
    bench.set(item, "protonation", field="look.find", value="GLU 129")
    assert _scene(bench, PREPARED)["picked"] == ["A:129"]
    before = _scene(bench, PREPARED)
    assert bench.molecular._writes.pick(context, root, PREPARED, "C:114") == "C:114"
    after = _scene(bench, PREPARED)
    assert after["picked"] == ["C:114"]
    # A pick changes no document and no file, so the page reads none again.
    assert (after["document"], after["files"]) == (before["document"], before["files"])
    assert bench.molecular._writes.pick(context, root, PREPARED, "C:114") is None
    assert _scene(bench, PREPARED)["picked"] == []


def test_ver106_f_the_groups_table_says_each_group_and_the_form_the_net_charge(
    bench: Bench,
) -> None:
    text = bench.context().look.text
    model = MolecularModel(bench.project, PREPARED)
    with model.keyed_once():
        listed = titration_states(model)
        summary = model.artefacts()["protonation"].summary

    def said(value: object) -> str:
        return "" if value is None else text(float(str(value)), "")

    scene = bench.molecular._scenes.groups(bench.context(), PREPARED)
    assert isinstance(scene, dict)
    assert listed
    assert scene["keys"] == [str(each["key"]) for each in listed]
    assert scene["rows"] == [
        [
            str(each["group"]),
            str(each["kind"]),
            said(each["pka"]),
            said(each["lowest"]),
            said(each["highest"]),
            text(float(each["applied_e"]), ""),
            "none" if each["expected_e"] is None else text(float(each["expected_e"]), ""),
            "left unapplied" if each["unapplied"] else "applied",
        ]
        for each in listed
    ]
    (built,) = [
        table
        for section in _sections(bench, PREPARED, "protonation")
        for table in section["tables"]
        if table["id"] == "built"
    ]
    # Each row's value stands under its name, so a head would stand over the names.
    assert (built["title"], built["columns"]) == ("Built", [])
    (net,) = [row["lines"] for row in built["rows"] if row["id"] == "Net charge per frame"]
    found = re.findall(r"-?\d+(?:\.\d+)?", net[0].replace("\N{MINUS SIGN}", "-"))
    assert [float(each) for each in found] == [float(each) for each in summary["q_net_e"]]


def test_ver106_g_a_typed_ph_stands_in_the_file_unbuilds_protonation_and_a_build_builds_it(
    bench: Bench,
) -> None:
    item = f"molecular/{PREPARED}"
    assert _states(bench, PREPARED)["protonation"] == "built"
    bench.set(item, "protonation", field="charge.ph", value="6.5")
    assert _value(bench.body(PREPARED), "charge.ph") == 6.5
    assert _states(bench, PREPARED)["protonation"] == "empty"
    _built(bench, PREPARED, "protonation", "built")


def test_ver106_h_an_edit_saved_as_a_linked_variant_moves_the_charge_by_twelve(
    bench: Bench,
) -> None:
    item, variant = f"molecular/{PREPARED}", f"{PREPARED}-variant"
    for field, value in (
        ("edit.residue", "GLU 129"),
        ("edit.kind", "charge_change_e"),
        ("edit.number", "1"),
    ):
        bench.set(item, "edit", field=field, value=value)
    bench.set(item, "edit", action="add-edit")
    sections = _sections(bench, PREPARED, "edit")
    (row,) = [
        row
        for section in sections
        for table in section["tables"]
        if table["id"] == "edits"
        for row in table["rows"]
    ]
    assert row["label"] == "GLU 129: charge change 1"
    assert "staged" in [note["id"] for section in sections for note in section["notes"]]
    assert _value(bench.body(PREPARED), "charge.edits") is None
    named = Named(bench.opened)
    assert named.fill(bench.root, "molecular", variant)
    assert bench.set(item, "edit", action="save-variant") == {"select": f"molecular/{variant}"}
    assert named.held(bench.root, "molecular", variant) == set(), "held of an earlier one"
    body = bench.body(variant)
    assert Path(body["variant_of"]["model"]).stem == PREPARED
    assert set(body) - {"schema", "name", "exposes", "variant_of"} == {"charge"}
    assert body["charge"] == {"edits": [{"residue": "GLU 129", "charge_change_e": 1}]}
    _built(bench, variant, "protonation", "built")
    charge, parent = (
        MolecularModel(bench.project, name).artefacts()["protonation"].summary["q_net_e"]
        for name in (variant, PREPARED)
    )
    assert [c - p for c, p in zip(charge, parent, strict=True)] == [12] * len(parent)


def test_ver106_i_a_file_from_this_computer_stands_in_the_inputs_with_its_bytes_and_is_named(
    bench: Bench,
) -> None:
    # The page's text lines may end as Windows writes them: the bytes are kept as they are.
    sent = b"HEADER    SENT\r\nEND\n"
    bench.set(f"molecular/{PORE}", "prepare", field=SOURCE, file=_upload("sent.pdb", sent))
    named = bench.named(_value(bench.body(PORE), SOURCE), PORE)
    assert named == bench.root / INPUTS_FOLDER / "sent.pdb"
    assert named.read_bytes() == sent


def test_ver106_j_a_value_exposed_is_written_under_its_leaf_and_listed_under_its_label(
    bench: Bench,
) -> None:
    offer = _form_field(_sections(bench, PREPARED, "exposed"), "expose")
    path = str(offer["choices"][0]["value"])
    leaf = path.rpartition(".")[2]
    bench.set(f"molecular/{PREPARED}", "exposed", field="expose", value=path)
    (entry,) = [each for each in bench.body(PREPARED)["exposes"] if each["path"] == path]
    assert entry["name"] == leaf
    rows = {
        row["id"]: row["label"]
        for section in _sections(bench, PREPARED, "exposed")
        for table in section["tables"]
        if table["id"] == "exposed"
        for row in table["rows"]
    }
    assert rows[path] == label_of(path)
    table = bench.molecular._scenes.exposed(bench.context(), PREPARED)
    assert isinstance(table, dict)
    assert [row[1] for row in table["rows"] if row[0] == label_of(path)] == [leaf]
    assert label_of("charge.edits.0.charge_change_e") == "Charge change of edit 1"


def test_ver106_k_a_pqr_models_building_tools_hold_no_state_and_every_value_held(
    charged_tube: Opened,
) -> None:
    project = charged_tube.project
    assert project is not None
    side, context = MolecularSide(charged_tube), Context(project=project)
    item = f"molecular/{project.items('molecular')[0]}"
    states = side.states(context, item)
    assert isinstance(states, dict)
    for tool in ("prepare", "ensemble", "protonation", "edit"):
        assert states[f"molecular:{tool}"] == {"state": "none", "word": PQR_REASON, "held": True}
        form = side.pane(context, item, f"molecular:{tool}")
        assert isinstance(form, dict)
        held = [
            field["held"]
            for section in form["sections"]
            for field in section["fields"]
            if not field["id"].startswith("look.")
        ]
        assert held and all(held), tool
    for tool in ("view", "exposed"):
        assert "held" not in states[f"molecular:{tool}"], "a model of its own opens on View"


def test_ver106_l_views_background_is_the_models_own_and_as_in_the_settings_restores_it(
    bench: Bench,
) -> None:
    item = f"molecular/{PREPARED}"
    bench.set(item, "view", field="look.background", value="white")
    assert _scene(bench, PREPARED)["background"] == "#ffffff"
    assert _scene(bench, PORE)["background"] == NEAR_BLACK
    bench.set(item, "view", field="look.background", value="settings")
    assert _scene(bench, PREPARED)["background"] == NEAR_BLACK


def test_ver106_m_the_cut_is_a_plane_through_the_axis_that_drops_the_cameras_half(
    bench: Bench,
) -> None:
    # A plane of the other sense, or one away from the axis, would leave atoms before the cut.
    import numpy as np

    context, root = bench.context(), str(bench.root)
    bench.molecular._writes.switch(context, root, PREPARED, "cut", True)
    scene = _scene(bench, PREPARED)
    (component,) = _components(scene)
    (cut,) = [each for each in component["children"][0]["children"] if each["kind"] == "clip"]
    (camera,) = [
        each["params"] for each in scene["document"]["root"]["children"] if each["kind"] == "camera"
    ]
    normal = np.asarray(cut["params"]["normal"], dtype=float)
    dropped = -normal if cut["params"].get("invert") else normal
    towards = np.subtract(camera["position"], camera["target"])
    assert scene["switches"] == [{"id": "cut", "label": "Cut", "on": True, "icon": "clip"}]
    assert cut["params"]["type"] == "plane"
    assert cut["params"]["point"] == [0.0, 0.0, 0.0]
    np.testing.assert_allclose(dropped, towards / np.linalg.norm(towards), atol=1e-12)
    # It stands 2.5 of the pore's heights away: the axis's tube runs 15 Å past the pore's ends.
    (tube,) = [
        each["children"][0]["params"]
        for each in scene["document"]["root"]["children"]
        if each["kind"] == "primitives" and each["children"][0]["params"]["kind"] == "tube"
    ]
    height = tube["end"][2] - tube["start"][2] - 2 * 15.0
    assert float(np.linalg.norm(towards)) == pytest.approx(2.5 * height, rel=1e-9)
    bench.molecular._writes.switch(context, root, PREPARED, "cut", False)
    kinds = [
        each["kind"] for each in _components(_scene(bench, PREPARED))[0]["children"][0]["children"]
    ]
    assert "clip" not in kinds


def test_ver116_s_a_typed_tilt_brings_the_source_onto_the_axis_and_writes_nothing(
    bench: Bench,
) -> None:
    # A typed draft drawn nowhere until it is saved left the user guessing (REV-243): the file
    # the preparation reads is drawn moved as a save would move it, the ring's centre onto the
    # axis, and nothing is written.
    import numpy as np

    from nanopnp.structure.orient import read_pore

    before, inputs = bench.model_file(PREPARED).read_bytes(), bench.inputs()
    bench.set(f"molecular/{PREPARED}", "prepare", field="prepare.tilt", value="30")
    download = _orientation(bench)["document"]["root"]["children"][0]
    (transform,) = [
        each
        for each in download["children"][0]["children"][0]["children"]
        if each["kind"] == "transform"
    ]
    source = MolecularModel(bench.project, PREPARED).raw_source()
    assert source is not None
    raw = read_pore(source).positions_a.mean(axis=0)
    rotation = np.asarray(transform["params"]["rotation"]).reshape(3, 3).T
    centre = rotation @ raw + np.asarray(transform["params"]["translation"])
    assert math.hypot(centre[0], centre[1]) < 2.0
    assert math.hypot(raw[0], raw[1]) > 20.0
    assert bench.model_file(PREPARED).read_bytes() == before
    assert bench.inputs() == inputs


def test_ver116_s_residue_offers_every_residue_and_holds_the_one_picked(bench: Bench) -> None:
    named = list(MolecularModel(bench.project, PREPARED).residue_choices())
    residue = _form_field(_sections(bench, PREPARED, "edit"), "edit.residue")
    assert named
    assert [each["value"] for each in residue["choices"]] == named
    assert [each["label"] for each in residue["choices"]] == named
    bench.set(f"molecular/{PREPARED}", "edit", field="edit.residue", value=named[-1])
    held = _form_field(_sections(bench, PREPARED, "edit"), "edit.residue")
    assert held["value"] == named[-1]


def test_ver106_each_write_names_the_topics_of_every_view_it_changes(bench: Bench) -> None:
    # A write that names too few leaves the molecule, a table or Meso, which draws the same
    # layers, on what it showed before, until the page is loaded again.
    side, meso, root, item = bench.molecular, bench.meso, str(bench.root), f"molecular/{PREPARED}"
    views: dict[str, Call] = {
        "structure": lambda c: side._scenes.scene(c, PREPARED),
        "orientation": lambda c: side._scenes.scene(c, PREPARED, part="orientation"),
        "groups": lambda c: side._scenes.groups(c, PREPARED),
        "titration": lambda c: side._scenes.titration(c, PREPARED),
        "exposed": lambda c: side._scenes.exposed(c, PREPARED),
    }
    in_meso: dict[str, Call] = {
        "meso": lambda c: meso.scene(c, PORE),
        "meso form": formed(meso, f"continuum/{PORE}", "meso:density"),
    }

    def setting(tool: str, **values: object) -> Call:
        return lambda c: side.set(c, root, item, f"molecular:{tool}", **values)

    path = str(_form_field(_sections(bench, PREPARED, "exposed"), "expose")["choices"][0]["value"])
    picked = {"structure", "groups"}
    layered = {"form", "structure", "meso", "meso form"}
    writes: tuple[tuple[str, str, Call, set[str]], ...] = (
        (
            "found",
            "protonation",
            setting("protonation", field="look.find", value="GLU 129"),
            picked,
        ),
        ("picked", "protonation", lambda c: side._writes.pick(c, root, PREPARED, "C:114"), picked),
        ("shown", "edit", lambda c: side._writes.shown(c, root, item, "molecular:edit"), {"form"}),
        (
            "cut",
            "view",
            lambda c: side._writes.switch(c, root, PREPARED, "cut", True),
            {"structure"},
        ),
        # It draws the tool's residues, of which Meso's Density holds none yet.
        ("layer added", "view", setting("view", action="add-layer"), layered - {"meso"}),
        ("layer set", "view", setting("view", field="layers.1.draws", value="all"), layered),
        (
            "layer set in Meso",
            "view",
            lambda c: meso.set(
                c, root, f"continuum/{PORE}", "meso:density", field="layers.1.style", value="putty"
            ),
            layered,
        ),
        (
            "background",
            "view",
            setting("view", field="look.background", value="white"),
            {"form", "structure"},
        ),
        (
            "tilt",
            "prepare",
            setting("prepare", field="prepare.tilt", value="30"),
            {"form", "orientation"},
        ),
        ("residue", "edit", setting("edit", field="edit.residue", value="GLU 129"), {"form"}),
        ("exposed", "exposed", setting("exposed", field="expose", value=path), {"form", "exposed"}),
        ("ph", "protonation", setting("protonation", field="charge.ph", value="6.5"), {"form"}),
    )
    for name, tool, write, changed in writes:
        reads = {"form": formed(side, item, f"molecular:{tool}"), **views}
        reads |= in_meso if changed & set(in_meso) else {}
        assert redrawn(bench.context, reads, write) >= changed, name


# -- (c) what a stage recorded -------------------------------------------------------------------


def test_ver125_c_moleculars_record_holds_every_figure_and_reads_an_angstrom_as_a_length(
    bench: Bench,
) -> None:
    # `_A` is the ampere's suffix elsewhere: a tolerance of 0.01 ångström read so is 10 mA.
    context, item = bench.context(), f"molecular/{PREPARED}"
    stored = bench.molecular._read.model(context, item).artefacts()
    states: Any = bench.molecular.states(context, item)
    for tool, stage in (
        ("prepare", "structure"),
        ("ensemble", "structure"),
        ("protonation", "protonation"),
        ("edit", "protonation"),
    ):
        form = bench.molecular.pane(context, item, f"molecular:{tool}")
        rows = recorded(form, {stage: stored[stage]})[stage]
        assert states[f"molecular:{tool}"]["tip"] == f"built, {stored[stage].short_hash}"
        if stage == "structure":
            assert rows["atoms"] == str(stored[stage].summary["atoms"])
            assert rows["gates, spacing, limit"] == "7.50°"
            assert rows["axis, checked"] == "yes"
        else:
            assert rows["registration, tolerance"] == "1.00\N{NARROW NO-BREAK SPACE}pm"
            summary: Any = stored[stage].summary
            net = summary["q_net_e"][0]
            assert rows["q net"] == f"\N{MINUS SIGN}{-net}\N{NARROW NO-BREAK SPACE}e"
    assert "tip" not in states["molecular:view"]
    assert unrecorded(bench.molecular.pane(context, item, "molecular:view"))
    fresh = bench.new()
    assert "tip" not in bench.molecular.states(context, fresh)["molecular:prepare"]  # type: ignore[index]
    assert unrecorded(bench.molecular.pane(context, fresh, "molecular:prepare"))


def _line(form: Any, table: str, label: str) -> str:  # noqa: ANN401 - a served form
    (found,) = (
        row["lines"][0]
        for section in form["sections"]
        for each in section["tables"]
        if each["id"] == table
        for row in each["rows"]
        if row["label"] == label
    )
    return str(found)


def test_ver125_f_the_net_charge_built_and_recorded_reads_in_one_unit(bench: Bench) -> None:
    # e under *Record* beside C under *Built* would read as two charges.
    summary: Any = bench.molecular._read.model(bench.context(), PREPARED).artefacts()["protonation"]
    (net, *_) = summary.summary["q_net_e"]
    for units, unit, factor in (("natural", "e", 1.0), ("si", "aC", 0.1602176634)):
        look = Look(figures=4, units=units)  # type: ignore[arg-type]
        context = replace(bench.context(), look=look)
        form = bench.molecular.pane(context, f"molecular/{PREPARED}", "molecular:protonation")
        built = _line(form, "built", "Net charge per frame")
        assert built == _line(form, "record-protonation", "q net")
        number, _, said = built.split(", ")[0].partition("\N{NARROW NO-BREAK SPACE}")
        assert said == unit
        assert float(number.replace("\N{MINUS SIGN}", "-")) == pytest.approx(net * factor, rel=5e-4)


def test_ver125_g_the_groups_charges_and_the_net_charge_curve_read_in_attocoulombs(
    bench: Bench,
) -> None:
    side, si = bench.molecular, replace(bench.context(), look=Look(units="si"))
    was: Any = side._scenes.groups(bench.context(), FRAMES)
    now: Any = side._scenes.groups(si, FRAMES)
    assert was["columns"][5:7] == ["Residue's charge (e)", "Expected charge (e)"]
    assert now["columns"] == [each.replace("(e)", "(aC)") for each in was["columns"]]
    for before, after, said in zip(was["values"], now["values"], now["rows"], strict=True):
        assert after[:5] == before[:5]
        for at in (5, 6):
            if before[at] is not None:
                assert after[at] == pytest.approx(0.1602176634 * before[at], rel=1e-12)
                assert said[at] == si.look.text(after[at], "")
    drawn: Any = side._scenes.titration(bench.context(), FRAMES)
    turned: Any = side._scenes.titration(si, FRAMES)
    axes = [scene["panels"][0]["y"]["label"] for scene in (drawn, turned)]
    assert axes == ["Net charge (e)", "Net charge (aC)"]
    assert len(turned["series"]) == len(drawn["series"])
    for before, after in zip(drawn["series"], turned["series"], strict=True):
        assert after["x"] == before["x"]
        expected = [0.1602176634 * y for y in before["y"]]
        assert after["y"] == pytest.approx(expected, rel=1e-12, abs=1e-12), after["id"]


def test_ver125_g_the_molecules_charge_bar_ends_at_one_charge_in_zeptocoulombs(
    bench: Bench,
) -> None:
    ends = []
    for units in ("natural", "si"):
        context = replace(bench.context(), look=Look(units=units))  # type: ignore[arg-type]
        bar = _charge_bar(bench, context)
        ends.append((bar["low"], bar["high"]))
    assert ends == [
        ("\u2264 \u22121\u202fe", "\u2265 +1\u202fe"),
        ("\u2264 \u2212160\u202fzC", "\u2265 +160\u202fzC"),
    ]


def _charge_bar(bench: Bench, context: Context) -> dict[str, Any]:
    root = str(bench.root)
    bench.molecular.set(
        context, root, f"molecular/{PREPARED}", "view", field="look.colour", value="charge"
    )
    scene: Any = bench.molecular._scenes.scene(context, PREPARED)
    found: dict[str, Any] = scene["bar"]
    return found


def test_ver125_h_a_charge_edits_box_keeps_e_and_its_whole_step_in_both_modes(
    bench: Bench,
) -> None:
    item = f"molecular/{PREPARED}"
    bench.set(item, "edit", field="edit.kind", value="charge_change_e")
    bench.set(item, "edit", field="edit.number", value="-1")
    boxes = []
    for units in ("natural", "si"):
        context = replace(bench.context(), look=Look(units=units))  # type: ignore[arg-type]
        form: Any = bench.molecular.pane(context, item, "molecular:edit")
        (box,) = [f for s in form["sections"] for f in s["fields"] if f["id"] == "edit.number"]
        boxes.append(box)
    assert boxes[0] == boxes[1]
    assert (boxes[1]["unit"], boxes[1]["step"], boxes[1]["reads"]) == ("e", 1.0, None)


def test_ver125_h_a_text_with_a_unit_is_refused_by_a_reader_of_a_bare_number() -> None:
    with pytest.raises(InvalidValueError, match="A place is a number, not 150 mol/m"):
        _float("150 mol/m^3", "A place")
