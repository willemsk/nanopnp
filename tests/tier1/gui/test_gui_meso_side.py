"""Meso's server with no browser: the outline's selection and tools, over a copy of `pore`."""

from __future__ import annotations

import contextlib
import math
import os
import sys
import tempfile
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.core.errors import InvalidValueError
from nanopnp.geometry.contour import ContourGateError, isolines, smooth_vertices, snap_to_lines
from nanopnp.geometry.profile import vertices_from_text
from nanopnp.gui.assess import (
    Assessed,
    AssessFailed,
    Assessment,
    AssessProcess,
    AssessRequest,
    assess,
)
from nanopnp.gui.geometry import EditorState, ProfileEditor
from nanopnp.gui.render import CHARGE_ELEMENTS_FILENAME, VIEWER_DIRNAME
from nanopnp.gui.web import meso as web_meso
from nanopnp.gui.web.checks import said
from nanopnp.gui.web.continuum import held_edits
from nanopnp.gui.web.meso import MesoLook, MesoModel
from nanopnp.gui.web.plane import ROUND_NM
from nanopnp.gui.workbench.held import move_model
from nanopnp.gui.workbench.interface import Arrays, Context, Look
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import Workbench
from nanopnp.gui.workbench.suites.meso import LOOK, ONE_RUN, TOPIC, MesoSide
from nanopnp.gui.workbench.suites.meso.read import _Held
from nanopnp.gui.workbench.suites.meso.words import _case_text, _float
from nanopnp.io.project import STORE_FOLDER
from nanopnp.plot.data import CLIP_PERCENTILE, reduced_map
from tests import REPOSITORY
from tests.gui.gui_heard import Call, formed, redrawn
from tests.gui.gui_record import recorded
from tests.gui.gui_server import until
from tests.tier1.gui.test_gui_history import (
    NAME,
    PORE,
    Bench,
    _held,
    _meso,
    bench,
    booted,
    pore_bench,
    pored,
)

__all__ = ["bench", "booted", "pore_bench", "pored"]

ISOLEVEL = "geometry.contour.isolevel"
TOOLS = ("density", "outline", "charge")
ABOVE_THE_MAP = 0.9
"""An isolevel above the largest value of the pore's stage 3 map, 0.847, and below 1."""
INSIDE_THE_PROBE = 0.01
"""An isolevel at which the pore's lumen lies inside the probe radius, at z = -0.375 nm."""
AXIS_R_NM = 0.05
WEDGE_RTOL = 1e-9
"""VER-107 (d): a wedge plane's azimuth against the chain's centre, to 10^-9."""
CHILD_WAIT_S = 120.0
"""How long a build, a measure or a drawing in a child process may take."""


@dataclass
class Edited:
    bench: Bench
    meso: MesoSide
    root: str

    def loop(self) -> tuple[tuple[float, float], ...]:
        state = held_edits(self.bench.root)[PORE]
        assert isinstance(state, EditorState)
        return state.vertices

    def held(self) -> tuple[int | None, tuple[int, ...]]:
        found = self.meso._read.held(self.meso.model(self.bench.context(), PORE))
        return found.chosen, found.selected

    def select(self, **values: object) -> None:
        self.meso._editing.select(self.bench.context(), self.root, PORE, **values)  # type: ignore[arg-type]

    def marks(self) -> dict[str, Any]:
        found = self.meso._shown.marks(self.bench.context(), PORE)
        assert isinstance(found, dict)
        return found

    def tools(self) -> dict[str, str | None]:
        return {tool["id"]: tool["held"] for tool in self.marks()["tools"]}


@pytest.fixture
def edited(pore_bench: Bench) -> Edited:
    meso = _meso(pore_bench)
    root = str(pore_bench.root)
    meso._writes.shown(pore_bench.context(), root, f"continuum/{PORE}", "meso:outline")
    pore_bench.written(
        lambda c: meso.set(c, root, f"continuum/{PORE}", "meso:outline", action="edit")
    )
    return Edited(pore_bench, meso, root)


# -- (f) the selection ---------------------------------------------------------------------------


def test_ver117_f_a_span_selects_the_shorter_run_not_the_longer(edited: Edited) -> None:
    count = len(edited.loop())
    edited.select(index=1)
    edited.select(index=count - 2, span=True)
    assert edited.held() == (1, (0, 1, count - 2, count - 1))


def test_ver117_f_a_span_forward_selects_each_vertex_between(edited: Edited) -> None:
    edited.select(index=2)
    edited.select(index=5, span=True)
    assert edited.held() == (2, (2, 3, 4, 5))


def test_ver117_f_a_box_selects_exactly_the_vertices_inside(edited: Edited) -> None:
    loop = np.asarray(edited.loop())
    corners = loop[3:6]
    box = [corners[:, 0].min(), corners[:, 0].max(), corners[:, 1].min(), corners[:, 1].max()]
    inside = tuple(
        int(k)
        for k in np.flatnonzero(
            (loop[:, 0] >= box[0])
            & (loop[:, 0] <= box[1])
            & (loop[:, 1] >= box[2])
            & (loop[:, 1] <= box[3])
        )
    )
    edited.select(box_nm=[box[1], box[0], box[3], box[2]])
    assert edited.held()[1] == inside


def test_ver117_f_all_selects_every_vertex(edited: Edited) -> None:
    edited.select(all=True)
    assert edited.held()[1] == tuple(range(len(edited.loop())))


def test_ver117_f_none_clears_the_selection_and_the_choice(edited: Edited) -> None:
    edited.select(index=2)
    edited.select()
    assert edited.held() == (None, ())


def test_ver117_f_extending_adds_one_vertex_at_each_end_of_the_run(edited: Edited) -> None:
    edited.select(index=2)
    edited.select(extend=1)
    edited.select(extend=-1)
    assert edited.held() == (2, (1, 2, 3))


def test_ver117_f_the_marks_draw_the_selection_the_server_holds(edited: Edited) -> None:
    edited.select(index=2)
    edited.select(index=4, span=True)
    vertices = edited.marks()["vertices"]
    assert (vertices["chosen"], vertices["selected"]) == (2, [2, 3, 4])


# -- (f) each tool one step ----------------------------------------------------------------------


def _press(edited: Edited, tool: str) -> Any:  # noqa: ANN401 - a write of the server
    if tool == "shift":
        return lambda c: edited.meso._editing.shift(c, edited.root, PORE, 0.05, -0.05)
    return lambda c: edited.meso.tool(c, edited.root, PORE, tool)


@pytest.mark.parametrize("tool", ["shift", "smooth", "snap", "align-r", "align-z", "delete"])
def test_ver117_f_each_tool_is_one_step_the_undo_restores(edited: Edited, tool: str) -> None:
    edited.select(index=4)
    edited.select(index=8, span=True)
    before, loop = _held(edited.bench), edited.loop()
    step = edited.bench.written(_press(edited, tool))
    assert step is not None
    assert edited.loop() != loop
    edited.bench.undo()
    assert _held(edited.bench) == before


def test_ver117_f_a_shift_moves_every_selected_vertex_and_no_other(edited: Edited) -> None:
    edited.select(index=4)
    edited.select(index=6, span=True)
    loop = np.asarray(edited.loop())
    edited.bench.written(_press(edited, "shift"))
    moved = np.asarray(edited.loop()) - loop
    expected = np.zeros_like(loop)
    expected[4:7] = (0.05, -0.05)
    assert np.allclose(moved, expected, rtol=0.0, atol=1e-12)


def test_ver117_f_smooth_gives_the_librarys_loop(edited: Edited) -> None:
    edited.select(index=4)
    edited.select(index=8, span=True)
    loop = np.asarray(edited.loop())
    edited.bench.written(_press(edited, "smooth"))
    assert np.array_equal(np.asarray(edited.loop()), smooth_vertices(loop, range(4, 9)))


def test_ver117_f_align_r_gives_each_selected_vertex_the_chosen_r(edited: Edited) -> None:
    edited.select(index=4)
    edited.select(index=6, span=True)
    loop = np.asarray(edited.loop())
    edited.bench.written(_press(edited, "align-r"))
    after = np.asarray(edited.loop())
    assert np.array_equal(after[4:7, 0], np.full(3, loop[4, 0]))
    assert np.array_equal(after[4:7, 1], loop[4:7, 1])


def test_ver117_f_a_snap_puts_each_selected_vertex_on_the_isolevel(edited: Edited) -> None:
    import shapely

    edited.select(index=4)
    edited.select(index=6, span=True)
    edited.bench.written(_press(edited, "snap"))
    model = edited.meso.model(edited.bench.context(), PORE)
    reduced = reduced_map(model.artefacts()["symmetry"])
    assert reduced is not None
    level = web_meso.isolevel(model)
    assert level is not None
    lines = shapely.MultiLineString(isolines(reduced.mean, reduced.r_nm, reduced.z_nm, level))
    snapped = shapely.points(np.asarray(edited.loop())[4:7])
    assert np.all(shapely.distance(snapped, lines) < 1e-9)


def test_ver117_f_an_insert_leaves_the_new_vertex_alone_selected(edited: Edited) -> None:
    edited.select(index=4)
    edited.select(index=6, span=True)
    edited.bench.written(_press(edited, "insert"))
    assert edited.held() == (5, (5,))


def test_ver117_f_a_delete_of_a_run_leaves_nothing_selected(edited: Edited) -> None:
    count = len(edited.loop())
    edited.select(index=4)
    edited.select(index=6, span=True)
    edited.bench.written(_press(edited, "delete"))
    assert (len(edited.loop()), edited.held()) == (count - 3, (None, ()))


def test_ver117_f_an_undo_that_changes_the_count_leaves_the_chosen_alone(edited: Edited) -> None:
    edited.select(index=4)
    edited.bench.written(_press(edited, "insert"))
    edited.select(index=2)
    edited.select(index=7, span=True)
    edited.bench.undo()
    assert edited.held() == (2, (2,))


def test_ver117_f_an_undo_that_keeps_the_count_keeps_the_selection(edited: Edited) -> None:
    edited.select(index=4)
    edited.select(index=6, span=True)
    edited.bench.written(_press(edited, "shift"))
    edited.bench.undo()
    assert edited.held() == (4, (4, 5, 6))


def test_ver117_f_snap_is_held_at_an_isolevel_above_the_maps_largest(edited: Edited) -> None:
    model = edited.meso.model(edited.bench.context(), PORE)
    reduced = reduced_map(model.artefacts()["symmetry"])
    assert reduced is not None
    level = 0.5 * (1.0 + float(np.max(reduced.mean)))
    assert level < 1.0, "the map reaches 1, so no isolevel lies above it"
    edited.bench.project.models.set_value("continuum", PORE, ISOLEVEL, level)
    edited.select(index=4)
    assert edited.tools()["snap"] == web_meso.NO_CONTOUR


# -- (g) the paste -------------------------------------------------------------------------------


def _paste(edited: Edited, text: str) -> Any:  # noqa: ANN401 - a write of the server
    return lambda c: edited.meso._editing.paste(c, edited.root, PORE, text)


def test_ver117_g_pasted_rows_replace_the_selected_run(edited: Edited) -> None:
    loop = edited.loop()
    edited.select(index=4)
    edited.select(index=6, span=True)
    rows = ((4.0, 1.0), (4.5, 1.5))
    step = edited.bench.written(_paste(edited, "r,z\n4.0,1.0\n4.5,1.5\n"))
    assert step is not None
    assert edited.loop() == (*loop[:4], *rows, *loop[7:])


def test_ver117_g_pasted_rows_are_then_selected(edited: Edited) -> None:
    edited.select(index=4)
    edited.select(index=6, span=True)
    edited.bench.written(_paste(edited, "4.0\t1.0\n4.5\t1.5\n"))
    assert edited.held() == (4, (4, 5))


def test_ver117_g_with_nothing_selected_the_rows_replace_the_loop(edited: Edited) -> None:
    rows = ((3.0, 0.0), (5.0, 0.0), (5.0, 2.0), (3.0, 2.0))
    edited.bench.written(_paste(edited, "\n".join(f"{k} {r} {z}" for k, (r, z) in enumerate(rows))))
    assert edited.loop() == rows


def test_ver117_g_a_run_across_the_first_vertex_is_replaced_whole(edited: Edited) -> None:
    loop = edited.loop()
    count = len(loop)
    edited.select(index=count - 1)
    edited.select(index=1, span=True)
    edited.bench.written(_paste(edited, "4.0,1.0\n"))
    assert edited.loop() == (*loop[2 : count - 1], (4.0, 1.0))


def test_ver117_g_two_runs_selected_hold_paste_vertices(edited: Edited) -> None:
    # A box across the loop twice selects two runs; the selection is held here directly.
    count = len(edited.loop())
    held = edited.meso._read.held(edited.meso.model(edited.bench.context(), PORE))
    held.choose(2, [index for index in range(count) if index not in (3, 6)])
    assert edited.tools()["paste"] == ONE_RUN


def test_ver117_g_a_bad_line_leaves_the_loop(edited: Edited) -> None:
    loop = edited.loop()
    with pytest.raises(InvalidValueError, match="Line 2"):
        edited.meso._editing.paste(
            Context(project=edited.bench.project), edited.root, PORE, "1,2\n3\n"
        )
    assert edited.loop() == loop


def _vertices(edited: Edited) -> dict[str, Any]:
    found = edited.meso._shown.vertices(edited.bench.context(), PORE)
    assert isinstance(found, dict)
    return found


def _csv(rows: list[list[str]]) -> str:
    # As `chrome.ts:csv` joins the rows the table's Copy CSV copies: commas, CRLF ends.
    def field(text: str) -> str:
        quoted = any(each in text for each in '",\r\n')
        return '"' + text.replace('"', '""') + '"' if quoted else text

    return "".join(",".join(field(cell) for cell in row) + "\r\n" for row in rows)


def test_ver126_j_with_outline_shown_a_button_leads_to_outline(pore_bench: Bench) -> None:
    # The button would show the tool that is shown, so a press of it does nothing.
    meso = _meso(pore_bench)
    root, item = str(pore_bench.root), f"continuum/{PORE}"

    def offered(tool: str) -> list[str | None]:
        meso._writes.shown(pore_bench.context(), root, item, f"meso:{tool}")
        found = []
        for read in (meso._shown.residues, meso._shown.vertices):
            table = read(pore_bench.context(), PORE)
            assert isinstance(table, dict)
            found.append(None if table["next"] is None else table["next"]["label"])
        return found

    assert offered("density")[1] == "Go to Outline"
    assert offered("outline") == [None, None]
    notes = [
        read(pore_bench.context(), PORE)["notes"]
        for read in (meso._shown.residues, meso._shown.vertices)
    ]
    assert notes == [
        ["Edit the outline to list the residues that it moves in or out of the protein."],
        ["Press Edit outline to list the vertices of the outline."],
    ]
    # Not built, the outline waits for the form's Build, which the button focuses.
    pore_bench.written(
        lambda c: meso.set(c, root, item, "meso:outline", field=ISOLEVEL, value="0.31")
    )
    assert offered("outline") == ["Go to Build", "Go to Build"]


@pytest.mark.parametrize("tool", TOOLS)
def test_ver126_j_the_button_of_an_unbuilt_picture_names_the_tool_that_is_shown(
    tmp_path: Path, tool: str
) -> None:
    # Structure, the map and Residues each follow the tool shown, whose own form builds them.
    project = Project.create(tmp_path / "project")
    name = project.first_study(REPOSITORY / "data" / "structures" / "clya-2wcd.pdb.gz")
    meso, context = MesoSide(Opened(Workbench("", project=project))), Context(project=project)
    meso._writes.shown(context, str(project.root), f"continuum/{name}", f"meso:{tool}")
    scene = meso.scene(context, name)
    table = meso._shown.residues(context, name)
    assert isinstance(scene, dict)
    assert isinstance(table, dict)
    assert scene["empty"].startswith(f"The molecule is not built yet. Build the {tool}")
    drawn = meso._shown.map(context, name)
    assert isinstance(drawn, Arrays)
    assert drawn.head["notes"]
    for step in (scene["next"], table["next"], drawn.head["next"]):
        assert step["label"] == "Go to Build"
        assert step["args"] == {
            "item": f"continuum/{name}",
            "tool": f"meso:{tool}",
            "focus": "action",
        }


def test_ver117_g_the_vertices_tables_copy_reads_back_as_the_loop(edited: Edited) -> None:
    # Cells written through the workbench's number text, or a unit beside each number, would read
    # back as no vertex or as another place.
    found = _vertices(edited)
    text = _csv([found["columns"], *found["rows"]])
    read = vertices_from_text(text)
    assert np.allclose(read, edited.loop(), rtol=0.0, atol=5e-7)


def test_ver117_g_a_typed_cell_of_vertices_moves_its_vertex_in_r_alone(edited: Edited) -> None:
    loop = edited.loop()
    context = edited.bench.context()
    edited.bench.written(
        lambda c: edited.meso._editing.edit_vertex(c, edited.root, PORE, "3", "r", "3.25")
    )
    assert edited.loop() == (*loop[:3], (3.25, loop[3][1]), *loop[4:])
    assert edited.meso._read.held(edited.meso.model(context, PORE)).chosen == 3


# -- (h) Charge map's probe ----------------------------------------------------------------------


@pytest.fixture
def charged(pore_bench: Bench) -> Edited:
    meso = _meso(pore_bench)
    root = str(pore_bench.root)
    meso._writes.shown(pore_bench.context(), root, f"continuum/{PORE}", "meso:charge")
    return Edited(pore_bench, meso, root)


def _charged_point(edited: Edited) -> tuple[float, float]:
    # A charged atom's place, mirrored to negative r: a probe read at the signed r would miss it.
    charges = edited.meso.model(edited.bench.context(), PORE).charges()
    assert charges is not None
    key = charges.residues()[0][0]
    r_nm, z_nm, _ = charges.markers(key)[0]
    return -r_nm, z_nm


def _probe(edited: Edited, point: tuple[float, float]) -> None:
    edited.meso._writes.probe(edited.bench.context(), edited.root, PORE, *point)


def test_ver117_h_the_charge_probe_mark_holds_the_point_as_placed(charged: Edited) -> None:
    point = _charged_point(charged)
    _probe(charged, point)
    (mark,) = charged.marks()["probes"]
    assert (mark["r_nm"], mark["z_nm"]) == point


def test_ver117_h_the_charge_probe_mark_holds_no_value_of_the_maps(charged: Edited) -> None:
    _probe(charged, _charged_point(charged))
    (mark,) = charged.marks()["probes"]
    assert mark["value"] is None


def test_ver117_h_the_charge_probe_text_says_its_density(charged: Edited) -> None:
    point = _charged_point(charged)
    _probe(charged, point)
    model = charged.meso.model(charged.bench.context(), PORE)
    charges = model.charges()
    assert charges is not None
    density = charged.bench.context().look.text(
        charges.probe(*point).density_e_nm3, web_meso.DENSITY_UNIT
    )
    (mark,) = charged.marks()["probes"]
    assert mark["text"] == f"\N{GREEK SMALL LETTER RHO} = {density}"


def _residues(edited: Edited) -> dict[str, Any]:
    found = edited.meso._shown.residues(edited.bench.context(), PORE)
    assert isinstance(found, dict)
    return found


def test_ver117_h_residues_at_the_probe_hold_the_probes_rows(charged: Edited) -> None:
    point = _charged_point(charged)
    _probe(charged, point)
    charges = charged.meso.model(charged.bench.context(), PORE).charges()
    assert charges is not None
    found = charges.probe(*point, web_meso.PROBE_LISTED)
    expected = [
        [density, None if share is None else 100.0 * share] for _, density, share in found.rows
    ]
    if found.others_share:
        expected.append([found.others_e_nm3, 100.0 * found.others_share])
    table = _residues(charged)
    values = [row[1:] for row in table["values"]]
    assert table["title"].startswith("Residues at the probe")
    assert np.allclose(np.asarray(values, dtype=float), expected, rtol=1e-12, atol=0.0)


def test_ver117_h_residues_at_the_probe_are_keyed_but_others(charged: Edited) -> None:
    point = _charged_point(charged)
    _probe(charged, point)
    charges = charged.meso.model(charged.bench.context(), PORE).charges()
    assert charges is not None
    found = charges.probe(*point, web_meso.PROBE_LISTED)
    keys = [key for key, _, _ in found.rows] + ([None] if found.others_share else [])
    assert _residues(charged)["keys"] == keys


def test_ver117_h_clear_probe_returns_every_charged_residue(charged: Edited) -> None:
    _probe(charged, _charged_point(charged))
    charged.meso.set(
        charged.bench.context(),
        charged.root,
        f"continuum/{PORE}",
        "meso:charge",
        action="clear-probe",
    )
    charges = charged.meso.model(charged.bench.context(), PORE).charges()
    assert charges is not None
    assert _residues(charged)["keys"] == [key for key, _, _, _ in charges.residues()]


# -- (i) the isolevel's line and the places ------------------------------------------------------


def _map(edited: Edited) -> tuple[dict[str, Any], dict[str, Any]]:
    found = edited.meso._shown.map(edited.bench.context(), PORE)
    return found.head, found.arrays


def test_ver117_i_the_isolevel_line_is_isolines_at_the_level_written(edited: Edited) -> None:
    edited.meso.set(
        edited.bench.context(),
        edited.root,
        f"continuum/{PORE}",
        "meso:outline",
        field=ISOLEVEL,
        value=0.3,
    )
    model = edited.meso.model(edited.bench.context(), PORE)
    reduced = reduced_map(model.artefacts()["symmetry"])
    assert reduced is not None
    lines = isolines(reduced.mean, reduced.r_nm, reduced.z_nm, 0.3)
    pairs = [point for line in lines for k in range(len(line) - 1) for point in line[k : k + 2]]
    head, arrays = _map(edited)
    (layer,) = [layer for layer in head["layers"] if layer["id"] == "isolevel"]
    assert layer["title"] == "Isolevel 0.3"
    expected = np.round(np.asarray(pairs), 5).astype(np.float32)
    assert np.array_equal(arrays[layer["points"]], expected)


def test_ver117_i_the_constriction_window_is_about_the_least_r_vertex(edited: Edited) -> None:
    loop = np.asarray(edited.loop())
    r_nm, z_nm = loop[np.argmin(loop[:, 0])]
    head, _ = _map(edited)
    (place,) = [place for place in head["places"] if place["id"] == "constriction"]
    window = (0.0, r_nm + 2.0, z_nm - 2.0, z_nm + 2.0)
    assert np.allclose(place["window_nm"], window, rtol=0.0, atol=1e-5)


# -- (h) Density's probe, and (j) the faults and the words ---------------------------------------


def _pane(edited: Edited, tool: str, item: str = PORE) -> list[dict[str, Any]]:
    found = edited.meso.pane(edited.bench.context(), f"continuum/{item}", f"meso:{tool}")
    assert isinstance(found, dict)
    return found["sections"]


def _field(sections: list[dict[str, Any]], identifier: str) -> dict[str, Any]:
    for section in sections:
        for field in section.get("fields", []):
            if field["id"] == identifier:
                return field
        for table in section.get("tables", []):
            for row in table.get("rows", []):
                for field in row.get("fields", []):
                    if field["id"] == identifier:
                        return field
    raise AssertionError(f"no field {identifier}")


def test_ver117_h_densitys_probe_at_negative_x_stays_where_placed(pore_bench: Bench) -> None:
    meso = _meso(pore_bench)
    edited = Edited(pore_bench, meso, str(pore_bench.root))
    meso._writes.probe(pore_bench.context(), edited.root, PORE, -3.0, 1.0)
    (mark,) = edited.marks()["probes"]
    assert (mark["r_nm"], mark["z_nm"]) == (-3.0, 1.0)


def test_ver117_h_densitys_probe_at_negative_x_lists_the_residues_of_x(
    pore_bench: Bench,
) -> None:
    meso = _meso(pore_bench)
    edited = Edited(pore_bench, meso, str(pore_bench.root))
    meso._writes.probe(pore_bench.context(), edited.root, PORE, 3.0, 1.0)
    mirrored = _residues(edited)["rows"]
    meso._writes.probe(pore_bench.context(), edited.root, PORE, -3.0, 1.0)
    assert _residues(edited)["rows"] == mirrored


def test_ver117_j_a_typed_overlay_level_reads_changed(charged: Edited) -> None:
    item, context = f"continuum/{PORE}", charged.bench.context()
    charged.meso.set(context, charged.root, item, "meso:charge", action="overlay:full")
    opened = _field(_pane(charged, "charge"), "overlay.full")
    charged.meso.set(
        context, charged.root, item, "meso:charge", field="overlay.full", value=2 * opened["value"]
    )
    assert (opened.get("changed"), _field(_pane(charged, "charge"), "overlay.full")["changed"]) == (
        None,
        "value",
    )


def test_ver117_j_outlines_picture_is_labelled_map(edited: Edited) -> None:
    assert _field(_pane(edited, "outline"), "look.image")["label"] == "Map"


def test_ver117_j_the_conservation_table_is_labelled_conservation_checks(charged: Edited) -> None:
    titles = [
        table["title"]
        for section in _pane(charged, "charge")
        for table in section.get("tables", [])
        if table.get("id") == "legs"
    ]
    assert titles == ["Conservation checks"]


def _shown_layers(edited: Edited, tool: str) -> dict[str, dict[str, Any]]:
    context, item = edited.bench.context(), f"continuum/{PORE}"
    edited.meso._writes.shown(context, edited.root, item, f"meso:{tool}")
    head, _ = _map(edited)
    return {layer["id"]: layer for layer in head["layers"]}


def test_ver142_e_a_built_outline_is_keyed_with_its_level_and_hides_the_isolevels_line(
    pore_bench: Bench,
) -> None:
    built = Edited(pore_bench, _meso(pore_bench), str(pore_bench.root))
    layers = _shown_layers(built, "outline")
    level = web_meso.isolevel(_model(built))
    assert layers["contour"]["title"] == f"Outline, isolevel {level:g}"
    assert "isolevel" not in layers


def test_ver142_e_the_isolevels_line_stands_while_an_edit_is_open(edited: Edited) -> None:
    head, _ = _map(edited)
    found = {layer["id"]: layer["title"] for layer in head["layers"]}
    level = web_meso.isolevel(_model(edited))
    assert found["isolevel"] == f"Isolevel {level:g}"
    assert "contour" in found


def test_ver142_e_the_isolevels_line_stands_alone_where_no_outline_is_built(
    pore_bench: Bench,
) -> None:
    pored = Edited(pore_bench, _meso(pore_bench), str(pore_bench.root))
    _shown_layers(pored, "outline")
    _set(pored, "outline", field=ISOLEVEL, value=0.3)
    layers = _shown_layers(pored, "outline")
    assert layers["isolevel"]["title"] == "Isolevel 0.3"
    assert "contour" not in layers


def test_ver142_e_the_charge_map_holds_the_outline_region_draws(charged: Edited) -> None:
    from nanopnp.gui.web.plane import _model_loop

    _shown_layers(charged, "charge")
    head, arrays = _map(charged)
    (layer,) = [layer for layer in head["layers"] if layer["id"] == "contour"]
    loop = _model_loop(_model(charged))
    assert loop is not None
    # Closed, and to the 10^-5 nm that every layer of a map is served in.
    expected = np.round(np.vstack([loop, loop[:1]]), 5).astype(np.float32)
    assert np.array_equal(arrays[layer["points"]], expected)


# The lines that each tool's map draws over its picture, at the least.
OVER = {
    "density": {"membrane-cis", "membrane-trans"},
    "outline": {"contour", "membrane-cis", "membrane-trans"},
    "charge": {"contour", "worst-lattice", "worst-mesh"},
}


@pytest.mark.parametrize("tool", TOOLS)
def test_ver142_n_every_line_over_a_picture_is_cased(charged: Edited, tool: str) -> None:
    drawn = _shown_layers(charged, tool).values()
    lines = {layer["id"]: layer.get("cased") for layer in drawn if layer["kind"] == "lines"}
    assert lines.keys() >= OVER[tool]
    assert set(lines.values()) == {True}


def test_ver142_n_no_line_is_cased_where_there_is_no_picture(pore_bench: Bench) -> None:
    pored = Edited(pore_bench, _meso(pore_bench), str(pore_bench.root))
    _shown_layers(pored, "density")
    _set(pored, "density", field="geometry.density.grid_spacing_nm", value=0.11)
    layers = _shown_layers(pored, "density")
    assert layers, "the map draws nothing, not even the membrane"
    assert not any("cased" in layer for layer in layers.values())


def test_ver117_j_a_supplied_outline_says_density_and_outline_do_not_run(edited: Edited) -> None:
    context, item = edited.bench.context(), f"continuum/{PORE}"
    r_nm, z_nm = edited.loop()[0]
    edited.meso.vertex(context, edited.root, PORE, 0, r_nm + 0.01, z_nm)
    edited.meso.set(context, edited.root, item, "meso:outline", field="edit.name", value="kept")
    edited.meso.set(context, edited.root, item, "meso:outline", action="save")
    lines = [
        line
        for section in _pane(edited, "outline", "kept")
        for note in section.get("notes", [])
        for line in note.get("lines", [])
    ]
    assert any("so Density and Outline are not used" in line for line in lines)


# -- VER-107: what each tool's views and forms hold ----------------------------------------------


def _text(edited: Edited, value: float | None, unit: str = "", *, exact: bool = False) -> str:
    return edited.bench.context().look.text(value, unit, exact=exact)


def _model(edited: Edited) -> MesoModel:
    return edited.meso.model(edited.bench.context(), PORE)


def _shown(edited: Edited, tool: str) -> None:
    edited.meso._writes.shown(
        edited.bench.context(), edited.root, f"continuum/{PORE}", f"meso:{tool}"
    )


def _set(edited: Edited, tool: str, **values: object) -> None:
    edited.meso.set(  # type: ignore[arg-type]
        edited.bench.context(), edited.root, f"continuum/{PORE}", f"meso:{tool}", **values
    )


def _scene(edited: Edited) -> dict[str, Any]:
    found = edited.meso.scene(edited.bench.context(), PORE)
    assert isinstance(found, dict)
    return found


def _points(edited: Edited, layer: str) -> list[tuple[float, float]]:
    head, arrays = _map(edited)
    (found,) = [each for each in head["layers"] if each["id"] == layer]
    return [(float(r), float(z)) for r, z in arrays[found["points"]]]


def _as_drawn(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    # The map sends each point rounded to its places, as float32.
    return [
        (float(np.float32(round(r, ROUND_NM))), float(np.float32(round(z, ROUND_NM))))
        for r, z in points
    ]


def _pumped(edited: Edited, done: Callable[[], bool], what: str) -> set[str]:
    # The queue moved on and the calls due run, as the server's pump does; the topics they named.
    named: set[str] = set()

    def pumped() -> bool:
        if done():
            return True
        edited.bench.opened.bench.queue.tick()
        named.update(edited.bench.opened.run_due())
        return False

    until(pumped, what, CHILD_WAIT_S)
    return named


@pytest.fixture
def dense(pore_bench: Bench) -> Edited:
    found = Edited(pore_bench, _meso(pore_bench), str(pore_bench.root))
    _shown(found, "density")
    return found


def test_ver107_b_each_tools_map_and_residues_are_the_librarys_and_no_two_tools_alike(
    dense: Edited,
) -> None:
    # A read that kept the tool shown before would draw one tool's map under another's form.
    model, seen = _model(dense), []
    for tool in TOOLS:
        look = MesoLook(tool=tool)
        with model.keyed_once():
            layers = [str(layer["id"]) for layer in web_meso.plane(model, look).layers]
            columns = list(web_meso.residues(model, look).columns)
        _shown(dense, tool)
        head, _ = _map(dense)
        assert [each["id"] for each in head["layers"]] == layers
        assert _residues(dense)["columns"] == columns
        seen.append(tuple(layers))
    assert len(set(seen)) == len(TOOLS)


def _nodes(node: object, kind: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(node, dict):
        if node.get("kind") == kind:
            found.append(node)
        for child in node.get("children", ()):
            found += _nodes(child, kind)
    return found


def test_ver142_b_a_layer_hidden_is_not_in_mesos_molecule_nor_is_its_colour_bar(
    charged: Edited,
) -> None:
    # Meso drawing a layer that Molecular hides would show one model two ways.
    _set(charged, "charge", action="add-layer")
    for part, value in (("draws", "all"), ("colour", "one")):
        _set(charged, "charge", field=f"layers.1.{part}", value=value)
    both = _scene(charged)
    assert both["bar"]["title"] == "Residue charge"
    _set(charged, "charge", field="layers.0.shown", value=False)
    hidden = _scene(charged)
    of_both = _nodes(both["document"]["root"], "component")
    assert len(of_both) == 2
    assert _nodes(hidden["document"]["root"], "component") == of_both[1:]
    assert hidden["bar"] is None


def _structure_part(edited: Edited) -> tuple[object, int]:
    (component,) = _nodes(_scene(edited)["document"]["root"], "component")
    return component["params"]["selector"], len(_nodes(component, "clip"))


def test_ver107_c_the_structure_is_cut_through_the_axis_on_the_side_its_camera_looks_from(
    dense: Edited,
) -> None:
    # A cut away from the axis, or one that kept the half in front, would hide the lumen.
    root = _scene(dense)["document"]["root"]
    (component,) = _nodes(root, "component")
    (cut,) = _nodes(component, "clip")
    (camera,) = _nodes(root, "camera")
    params = cut["params"]
    towards = np.subtract(camera["params"]["position"], camera["params"]["target"])
    assert params["type"] == "plane"
    assert params["point"] == [0.0, 0.0, 0.0]
    assert params["normal"][2] == 0.0
    assert towards[2] == 0.0
    # The viewer drops the side the plane's normal points into.
    assert not params.get("invert")
    assert np.allclose(np.asarray(params["normal"]), towards / np.linalg.norm(towards), atol=1e-12)
    # It stands at 1.2 times the larger of the pore's height and width, both read from the atoms.
    atoms = web_meso.held_atoms(_model(dense))
    assert atoms.table is not None
    xyz = np.asarray(atoms.table.positions_nm[: int(atoms.table.frame_offsets[1])]) * 10.0
    chains = np.asarray(atoms.table.chain[: len(xyz)])
    first = xyz[chains == chains[0]]
    size = max(float(np.ptp(xyz[:, 2])), 2.0 * float(np.hypot(*first[:, :2].T).max()))
    assert float(np.linalg.norm(towards)) == pytest.approx(1.2 * size, rel=1e-9)


def _chain_centre(model: MesoModel) -> tuple[float, int]:
    # The third route: the first chain's centre, from the atoms the molecule draws, apart from the
    # side view's own reading of them.
    atoms = web_meso.held_atoms(model)
    assert atoms.table is not None
    stop = int(atoms.table.frame_offsets[1])
    xyz = np.asarray(atoms.table.positions_nm[:stop])
    chains = [str(each) for each in atoms.table.chain[:stop]]
    order = list(dict.fromkeys(chains))
    first = np.array([each == order[0] for each in chains])
    centre = math.atan2(float(xyz[first, 1].mean()), float(xyz[first, 0].mean()))
    return centre, len(order)


def test_ver107_d_one_subunit_draws_the_first_chain_and_cuts_the_overlay_to_its_wedge(
    charged: Edited,
) -> None:
    context = charged.bench.context()
    ring = _structure_part(charged)
    charged.meso._writes.switch(context, charged.root, PORE, "subunit", True)
    switches = _scene(charged)["switches"]
    alone = _structure_part(charged)
    _set(charged, "charge", action="overlay:full")
    surfaces = _nodes(_scene(charged)["document"]["root"], "volume_representation")
    (wedge,) = [
        note
        for section in _pane(charged, "charge")
        for note in section["notes"]
        if note["id"] == "wedge"
    ]
    charged.meso._writes.switch(context, charged.root, PORE, "subunit", False)
    again = _structure_part(charged)

    centre, count = _chain_centre(_model(charged))
    half = math.pi / count
    towards = (math.cos(centre), math.sin(centre))
    planes = []
    for surface in surfaces:
        cuts = _nodes(surface, "clip")
        assert len(cuts) == 2, surface
        found = []
        for cut in cuts:
            params = cut["params"]
            normal = np.asarray(params["normal"], dtype=float)
            # The viewer drops the side a plane's normal points into, or keeps it where inverted.
            kept = normal if params.get("invert") else -normal
            assert params["point"] == [0.0, 0.0, 0.0]
            assert normal[2] == 0.0
            assert float(kept[0] * towards[0] + kept[1] * towards[1]) > 0.0
            # The plane through the axis at azimuth a has the normal (-sin a, cos a), either sign.
            azimuth = math.atan2(-normal[0], normal[1])
            found.append((azimuth - centre + math.pi / 2) % math.pi - math.pi / 2)
        planes.append(sorted(found))
    assert switches == [{"id": "subunit", "label": "One subunit", "on": True, "icon": "subunit"}]
    assert alone == ({"auth_asym_id": "A"}, 0)
    assert ring == ("all", 1)
    assert again == ring
    assert count == 12
    assert len(surfaces) == 2
    for low, high in planes:
        assert low == pytest.approx(-half, rel=WEDGE_RTOL, abs=0.0)
        assert high == pytest.approx(half, rel=WEDGE_RTOL, abs=0.0)
    assert wedge["lines"][0].startswith("Shows the charge in this subunit's wedge")


def _picks(edited: Edited, group: tuple[str, Any], markers: Any) -> None:  # noqa: ANN401
    # The molecule, the map and *Residues* each draw the residue `group` picked.
    assert _scene(edited)["picked"] == list(group[1])
    assert _residues(edited)["picked"] == [group[0]]
    assert _points(edited, "residue") == _as_drawn([(r, z) for r, z, _ in markers])


def test_ver107_e_densitys_probe_lists_its_five_nearest_and_a_row_picks_its_residue(
    dense: Edited,
) -> None:
    context, model = dense.bench.context(), _model(dense)
    dense.meso._writes.probe(context, dense.root, PORE, 2.5, -0.15)
    atoms, residue_atoms = model.density_atoms(), model.residue_atoms()
    assert atoms is not None and residue_atoms is not None
    nearest = atoms.nearest(2.5, -0.15, 5)
    table = _residues(dense)
    assert len(nearest) == 5
    assert table["keys"] == [key for key, _ in nearest]
    assert table["rows"] == [
        [f"{key} {residue_atoms.name(key)}".strip(), _text(dense, widths)]
        for key, widths in nearest
    ]
    dense.meso._writes.pick(context, dense.root, PORE, nearest[1][0])
    group = web_meso.group(model, "density", nearest[1][0])
    assert group is not None
    _picks(dense, group, residue_atoms.markers(group[0]))


def test_ver107_f_charge_maps_residues_are_the_charges_and_a_pick_marks_its_atoms(
    charged: Edited,
) -> None:
    context, charges = charged.bench.context(), _model(charged).charges()
    assert charges is not None
    listed = charges.residues()
    table = _residues(charged)
    assert table["keys"] == [key for key, _, _, _ in listed]
    assert table["rows"] == [
        [f"{key} {name}", _text(charged, float(charge_e), "e"), f"{copies:.0f}"]
        for key, name, charge_e, copies in listed
    ]
    # A click on another chain's copy picks the residue's group.
    chain_b = f"B:{listed[2][0].split(':')[1]}"
    assert charged.meso._writes.pick(context, charged.root, PORE, chain_b) == listed[2][0]
    group = web_meso.group(_model(charged), "charge", chain_b)
    assert group is not None
    _picks(charged, group, charges.markers(listed[2][0]))


def test_ver107_f_a_charge_probe_picks_what_adds_most_there_until_unlinked(
    charged: Edited,
) -> None:
    context, charges = charged.bench.context(), _model(charged).charges()
    assert charges is not None
    first, other = charges.residues()[0][0], charges.residues()[3][0]
    r_nm, z_nm, _ = charges.markers(first)[0]
    most = charges.group(charges.at(r_nm, z_nm)[0][0])
    assert charged.meso._writes.probe(context, charged.root, PORE, r_nm, z_nm) == most
    before = _scene(charged)["picked"]
    _set(charged, "charge", action="unlink")
    # Unlinked, the molecule takes no pick, and the map keeps its probe, which picks nothing.
    assert _scene(charged)["writes"].get("pick") is None
    r_nm, z_nm, _ = charges.markers(other)[0]
    assert charged.meso._writes.probe(context, charged.root, PORE, r_nm, z_nm) is None
    assert [(each["r_nm"], each["z_nm"]) for each in charged.marks()["probes"]] == [(r_nm, z_nm)]
    assert _scene(charged)["picked"] == before
    _set(charged, "charge", action="link")
    assert _scene(charged)["writes"]["pick"] == "meso/pick"


def test_ver117_n_residues_at_the_probe_says_each_density_and_share(charged: Edited) -> None:
    point = _charged_point(charged)
    _probe(charged, point)
    charges = _model(charged).charges()
    assert charges is not None
    found = charges.probe(*point, web_meso.PROBE_LISTED)
    unit = web_meso.DENSITY_UNIT
    cells = [
        [
            f"{key} {charges.name(key)}".strip(),
            _text(charged, density, unit),
            "" if share is None else _text(charged, 100.0 * share, "%"),
        ]
        for key, density, share in found.rows
    ]
    if found.others_share:
        others = _text(charged, found.others_e_nm3, unit)
        cells.append(["Others", others, _text(charged, 100.0 * found.others_share, "%")])
    table = _residues(charged)
    assert table["title"] == f"Residues at the probe, {PORE}"
    assert table["rows"] == cells


def _table(sections: list[dict[str, Any]], identifier: str) -> dict[str, Any]:
    (found,) = [
        table
        for section in sections
        for table in section.get("tables", [])
        if table["id"] == identifier
    ]
    return found


def test_ver107_g_conservation_leads_the_form_and_says_each_leg_and_figure(
    charged: Edited,
) -> None:
    view = _model(charged).conservation()
    assert view is not None
    sections = _pane(charged, "charge")
    legs = [
        (
            leg.name,
            [
                f"Relative error: {_text(charged, leg.value)}. Limit: "
                f"{_text(charged, leg.tolerance, exact=True)}. {leg.glyph}\u00a0{leg.word}"
                if leg.value is not None
                else leg.word,
                *([leg.location] if leg.location else []),
            ],
        )
        for leg in web_meso.conservation_rows(view)
    ]
    edge = "Largest value at the lattice's edge"
    figures = [
        (figure.name, [_text(charged, figure.value, figure.unit)])
        for figure in web_meso.conservation_figures(view)
        if figure.name != edge
    ]
    # The ring's figure is a share, and says of what after it, which its short name leaves out.
    ring: Any = view.figures["boundary_ring"]
    figures.insert(4, (edge, [f"{_text(charged, ring['ratio'])} of the largest on the lattice"]))
    titled = [each["title"] for each in sections if each["title"] is not None]
    assert titled[0] == "Conservation"
    assert [name for name, _ in legs] == [
        "Lattice compared to the net charge",
        "Mesh compared to the lattice",
        "Mesh compared to a finer quadrature",
        "Worst plane (lattice)",
        "Worst plane (mesh)",
    ]
    for identifier, title, expected in (
        ("legs", "Conservation checks", legs),
        ("figures", "Charges", figures),
    ):
        table = _table(sections, identifier)
        assert [(each["label"], each["lines"]) for each in table["rows"]] == expected
        # Each row's value stands under its name, so a head would stand over the names.
        assert (table["title"], table["columns"]) == (title, [])


def _range(edited: Edited) -> tuple[float, float]:
    head, _ = _map(edited)
    (bar,) = head["bars"].values()
    return bar["low"], bar["high"]


def test_ver107_h_the_scale_opens_on_the_percentile_and_a_typed_range_sets_it(
    charged: Edited,
) -> None:
    model = _model(charged)
    drawn = model.charge_map()
    assert drawn is not None
    sizes = np.abs(np.asarray(drawn.image.values, dtype=np.float64))
    sizes = sizes[np.isfinite(sizes) & (sizes > 0.0)]
    clip = float(np.percentile(sizes, CLIP_PERCENTILE))
    shown = web_meso.map_range(model, "lattice", None)
    assert shown is not None
    low, high = _range(charged)
    assert _text(charged, high) == _text(charged, clip)
    assert low == -high
    _set(charged, "charge", field="map.range", value="5")
    span = 5 * shown.factor
    assert _range(charged) == pytest.approx((-span, span), rel=1e-9, abs=0.0)


def _drawing(edited: Edited) -> list[str]:
    return [
        line
        for section in _pane(edited, "charge")
        for note in section["notes"]
        if note["id"] == "drawing"
        for line in note["lines"]
    ]


def test_ver107_h_the_deployed_layer_replaces_the_lattice_and_its_drawings_end_is_said(
    charged: Edited,
) -> None:
    _set(charged, "charge", field="look.layer", value="deployed")
    process = web_meso.render_of(_model(charged), "charge")
    assert process is not None
    named = _pumped(
        charged,
        lambda: _drawing(charged) == ["The deployed charge is drawn."] and not process.running,
        "the deployed charge drawn",
    )
    # Off the queue, the drawing's end is heard by these topics alone.
    named.update(charged.bench.opened.run_due(now=math.inf))
    assert {TOPIC, LOOK} <= named
    layers = [each["id"] for each in _map(charged)[0]["layers"]]
    assert "deployed" in layers
    assert "lattice" not in layers


def test_ver117_o_a_typed_overlay_level_is_shown_to_three_figures_and_reset_to_its_own(
    charged: Edited,
) -> None:
    def level() -> tuple[float, str | None]:
        found = _field(_pane(charged, "charge"), "overlay.full")
        return float(found["value"]), found.get("changed")

    _set(charged, "charge", action="overlay:full")
    opened, unchanged = level()
    _set(charged, "charge", field="overlay.full", value=repr(2.0 * opened))
    typed = level()
    _set(charged, "charge", field="overlay.full", reset=True)
    assert unchanged is None
    assert typed == (float(f"{2.0 * opened:.3g}"), "value")
    assert level() == (opened, None)


@contextlib.contextmanager
def _drawing_held(edited: Edited) -> Iterator[None]:
    # The drawing ends within a second of its start, which would race its cancelling. Its last
    # step writes the drawing through a partial file beside the drawn one; a pipe of that name
    # stands in its place, which the drawing opens for reading and writing alike and fills, so
    # that it waits at its fourth step until it is ended.
    record = _model(edited).charge_record()
    assert record is not None
    folder = record / VIEWER_DIRNAME
    folder.mkdir(exist_ok=True)
    drawn = folder / CHARGE_ELEMENTS_FILENAME
    drawn.unlink(missing_ok=True)
    partial = drawn.with_suffix(".partial.npz")
    os.mkfifo(partial)
    try:
        yield
    finally:
        # A drawing still waiting is ended, as the press would end it.
        _set(edited, "charge", action="cancel-drawing")
        partial.unlink(missing_ok=True)


@pytest.mark.skipif(sys.platform == "win32", reason="a named pipe holds the drawing")
def test_ver117_o_cancel_drawing_ends_the_deployed_drawing_and_returns_to_the_lattice(
    charged: Edited,
) -> None:
    with _drawing_held(charged):
        _set(charged, "charge", field="look.layer", value="deployed")
        process = web_meso.render_of(_model(charged), "charge")
        assert process is not None
        _pumped(
            charged,
            lambda: any("step 4 of 4" in line for line in _drawing(charged)),
            "the drawing's last step",
        )
        said_at = _drawing(charged)
        _set(charged, "charge", action="cancel-drawing")
        actions = [
            each["id"] for section in _pane(charged, "charge") for each in section["actions"]
        ]
        assert said_at == [
            "Drawing the deployed charge: step 4 of 4, writing the drawing\N{HORIZONTAL ELLIPSIS}"
        ]
        assert not process.running
        assert "cancel-drawing" not in actions
        assert _drawing(charged) == []
        assert _field(_pane(charged, "charge"), "look.layer")["value"] == "lattice"
        assert "lattice" in [each["id"] for each in _map(charged)[0]["layers"]]


# -- VER-107 and VER-117: the outline's edit -----------------------------------------------------


def test_ver107_i_a_vertex_typed_in_the_form_moves_and_one_inserted_stands_at_its_edges_middle(
    edited: Edited,
) -> None:
    loop = edited.loop()
    edited.meso._editing.choose(edited.bench.context(), edited.root, PORE, 0)
    count = len(loop)
    assert _field(_pane(edited, "outline"), "vertex.r")["label"] == f"Vertex 1 of {count}, r"
    _set(edited, "outline", field="vertex.r", value="3.5")
    _set(edited, "outline", field="vertex.z", value="-2.2")
    typed = ((3.5, -2.2), *loop[1:])
    assert edited.loop() == typed
    sections = _pane(edited, "outline")
    assert [_field(sections, f"vertex.{axis}")["value"] for axis in "rz"] == [3.5, -2.2]
    states = [n["lines"] for s in sections for n in s["notes"] if n["id"] == "state"]
    assert states == [[f"Editing the built outline: {count} vertices, not saved."]]
    edited.meso.insert(edited.bench.context(), edited.root, PORE, 0)
    middle = (0.5 * (typed[0][0] + typed[1][0]), 0.5 * (typed[0][1] + typed[1][1]))
    assert edited.loop() == (typed[0], middle, *typed[1:])
    assert edited.held() == (1, (1,))
    edited.bench.written(_press(edited, "delete"))
    assert edited.loop() == typed
    assert edited.held() == (None, ())


def test_ver117_k_align_z_and_snap_give_the_run_the_librarys_places_and_no_other_vertex(
    edited: Edited,
) -> None:
    edited.select(index=0)
    edited.select(index=2, span=True)
    start = np.asarray(edited.loop())
    lines = web_meso.isolevel_lines(_model(edited))
    assert not isinstance(lines, str)
    aligned, snapped = start.copy(), start.copy()
    aligned[:3, 1] = start[0, 1]
    snapped[:3] = snap_to_lines(start[:3], lines)
    for tool, expected in (("align-z", aligned), ("snap", snapped)):
        edited.bench.written(_press(edited, tool))
        assert np.allclose(edited.loop(), expected, rtol=0.0, atol=1e-12), tool
        edited.bench.undo()
        assert np.array_equal(np.asarray(edited.loop()), start)


def test_ver117_l_vertices_numbers_the_loops_rows_and_its_copy_pasted_puts_the_whole_loop_back(
    edited: Edited,
) -> None:
    start = edited.loop()
    count = len(start)
    found = _vertices(edited)
    copied = _csv([found["columns"], *found["rows"]])
    assert found["columns"] == ["Vertex", "r (nm)", "z (nm)"]
    assert found["keys"] == [str(k) for k in range(count)]
    assert [row[0] for row in found["rows"]] == [str(k + 1) for k in range(count)]
    edited.meso._editing.edit_vertex(edited.bench.context(), edited.root, PORE, "0", "z", "-3")
    edited.select()
    edited.bench.written(_paste(edited, copied))
    assert np.allclose(edited.loop(), start, rtol=0.0, atol=5e-7)
    assert edited.held()[1] == tuple(range(count))


def _marked(edited: Edited) -> tuple[list[tuple[float, float]], list[str]]:
    # Where the map marks each failed check, and the names beside the marks.
    head, _ = _map(edited)
    (names,) = [each for each in head["layers"] if each["id"] == "failed-names"]
    return _points(edited, "failed"), [each["text"] for each in names["labels"]]


def test_ver107_j_an_edit_on_the_axis_measured_lists_each_failed_check_marked_and_moved_residues(
    edited: Edited,
) -> None:
    # The last vertex stands on the pore's outer side: moved to the axis, the edit puts residues
    # out of the protein.
    start = edited.loop()
    last = len(start) - 1
    edited.meso._editing.choose(edited.bench.context(), edited.root, PORE, last)
    _set(edited, "outline", field="vertex.r", value=str(AXIS_R_NM))
    loop = edited.loop()
    assert loop == (*start[:last], (AXIS_R_NM, start[last][1]))

    def measured() -> dict[str, Any]:
        (found,) = [
            note
            for section in _pane(edited, "outline")
            for note in section["notes"]
            if note["id"] == "measure"
        ]
        return dict(found)

    assert "form" in _redrawn(edited, "outline", _setting(edited, "outline", action="measure"))
    named = _pumped(edited, lambda: measured()["tone"] != "info", "the measure's answer")
    # Off the queue, the measure's end is heard by these topics alone.
    assert {TOPIC, LOOK} <= named

    # The third route: the library's own measure of the loop, in this process.
    case = _model(edited).case()
    assert case is not None
    with tempfile.TemporaryDirectory() as folder:
        written = Path(folder) / f"{PORE}.case.yaml"
        written.write_text(case.dumps(), encoding="utf-8")
        store = str(edited.bench.root / STORE_FOLDER)
        answer = assess(AssessRequest(case=str(written), store=store, vertices=loop))
    look = edited.bench.context().look
    worded = [said(failure.refusal(), look) for failure in answer.failures]
    count = len(worded)
    assert count >= 1
    assert all(each is not None for each in worded)
    note = measured()
    assert (note["tone"], note["verdict"]) == ("error", True)
    assert note["title"] == f"{count} failed check{'s' if count != 1 else ''}"
    assert note["lines"] == [
        *[
            f"{each.title}: {each.lines[0]}" if each.lines else each.title
            for each in worded
            if each is not None
        ],
        "Move the outline at the marked point.",
    ]
    numbers = [dict(failure.numbers) for failure in answer.failures]
    places = [(each.get("r_nm", 0.0), each["z_nm"]) for each in numbers if "z_nm" in each]
    marked, names = _marked(edited)
    assert marked == _as_drawn(places)
    assert names == [each.title for each in worded if each is not None]

    atoms, outline = _model(edited).residue_atoms(), _model(edited).outline()
    assert atoms is not None and outline is not None
    built = np.asarray(ProfileEditor.from_profile(outline).vertices)
    moved = atoms.moved(built, np.asarray(loop))
    keys = [
        key
        for counted in (moved.out, moved.in_)
        for key, _ in sorted(counted.items(), key=lambda row: -row[1].atoms)
    ]
    assert keys
    assert _residues(edited)["keys"] == keys


def _built_to_contour(edited: Edited) -> ContourGateError:
    # The third route: the library's own walk of the model's file, in this process.
    session = edited.bench.project.session()
    session.write = False
    case = edited.bench.project.models.build_case("continuum", PORE)
    with pytest.raises(ContourGateError) as raised:
        session.run(case, upto="contour")
    return raised.value


def _refused(edited: Edited, level: float) -> dict[str, Any]:
    # The refusal's note of the outline built at the isolevel `level`.
    _set(edited, "outline", field=ISOLEVEL, value=str(level))
    assert "form" in _redrawn(edited, "outline", _setting(edited, "outline", action="build"))

    def state() -> str:
        found = edited.meso.states(edited.bench.context(), f"continuum/{PORE}")
        assert isinstance(found, dict)
        return str(found["meso:outline"]["state"])

    _pumped(edited, lambda: state() == "blocked", f"the outline blocked at {level}")
    (note,) = [
        note
        for section in _pane(edited, "outline")
        for note in section["notes"]
        if note["id"] == "refusal"
    ]
    return dict(note)


def _tip(edited: Edited, tool: str) -> str | None:
    found = edited.meso.states(edited.bench.context(), f"continuum/{PORE}")
    assert isinstance(found, dict)
    assert found[f"meso:{tool}"]["state"] == "blocked"
    tip = found[f"meso:{tool}"].get("tip")
    return None if tip is None else str(tip)


def test_ver142_f_a_refused_stages_mark_says_the_reason_that_its_form_says(dense: Edited) -> None:
    _shown(dense, "outline")
    note = _refused(dense, ABOVE_THE_MAP)
    assert _tip(dense, "outline") == " ".join([f"{note['title']}.", *note["lines"]])


def test_ver142_f_a_file_that_forms_no_case_blocks_each_tool_with_its_forms_reason(
    dense: Edited,
) -> None:
    location = dense.bench.project.path("continuum", PORE)
    body = yaml.safe_load(location.read_text("utf-8"))
    body.setdefault("geometry", {}).setdefault("contour", {})["isolevel"] = "wide"
    location.write_text(yaml.safe_dump(body), encoding="utf-8")
    for tool in TOOLS:
        (note,) = [
            note
            for section in _pane(dense, tool)
            for note in section["notes"]
            if note["id"] == "problem"
        ]
        assert [_tip(dense, tool)] == note["lines"], tool


def test_ver107_l_a_blocked_outline_is_said_with_its_numbers_linked_to_its_value_and_marked(
    dense: Edited,
) -> None:
    _shown(dense, "outline")
    note = _refused(dense, ABOVE_THE_MAP)
    above = _built_to_contour(dense)
    words, numbers = " ".join(note["lines"]), dict(above.numbers)
    assert above.criterion == "loop topology"
    assert note["verdict"] is True
    assert note["title"] == "No part of the map reaches the isolevel"
    for name in ("isolevel", "largest"):
        assert _text(dense, float(numbers[name]), exact=name == "isolevel") in words, name
    assert note["detail"] == [str(above).replace(f"{dense.root}/", "")]
    assert ISOLEVEL in [each["field"] for each in note["actions"]]

    note = _refused(dense, INSIDE_THE_PROBE)
    inside = _built_to_contour(dense)
    words, numbers = " ".join(note["lines"]), dict(inside.numbers)
    assert inside.criterion == "radius profile"
    assert note["title"] == "The outline cuts into the atoms"
    for name in ("inside_nm", "probe_nm", "h_c_nm", "r_nm", "z_nm"):
        assert _text(dense, float(numbers[name]), "nm", exact=name == "h_c_nm") in words, name
    marked, names = _marked(dense)
    assert marked == _as_drawn([(numbers["r_nm"], numbers["z_nm"])])
    assert names == ["The outline cuts into the atoms"]


def test_ver107_n_a_supplied_outlines_tools_hold_no_state_or_value_and_edit_opens_its_loop(
    bench: Bench,
) -> None:
    meso, root, item = _meso(bench), str(bench.root), f"continuum/{NAME}"
    states = meso.states(bench.context(), item)
    assert isinstance(states, dict)
    assert states["meso:charge"]["state"] == "built"
    for tool in ("density", "outline"):
        assert states[f"meso:{tool}"]["state"] == "none"
        # VER-142 (f): a stage that the model does not walk is drawn a dash, with this reason.
        assert states[f"meso:{tool}"]["word"] == "outline supplied"
        found = meso.pane(bench.context(), item, f"meso:{tool}")
        assert isinstance(found, dict)
        held = [
            each["held"]
            for section in found["sections"]
            for each in section["fields"]
            if not each["id"].startswith(("look.", "point.")) and each["id"] != "built-over"
        ]
        assert held and all(held), tool
    meso._writes.shown(bench.context(), root, item, "meso:outline")
    meso.set(bench.context(), root, item, "meso:outline", action="edit")
    marks = meso._shown.marks(bench.context(), NAME)
    assert isinstance(marks, dict)
    outline = meso.model(bench.context(), NAME).outline()
    assert outline is not None
    supplied = [(float(r), float(z)) for r, z in ProfileEditor.from_profile(outline).vertices]
    assert len(supplied) == 4
    assert [tuple(each) for each in marks["vertices"]["points"]] == supplied


def test_meso_the_value_under_the_pointer_is_the_density_maps_own_and_none_outside_it(
    dense: Edited,
) -> None:
    # A value read from another picture than the map's, its axes swapped or a quad off by one,
    # says a number the map does not draw under the pointer.
    context = dense.bench.context()
    drawn = dense.meso._shown.map(context, PORE)
    assert isinstance(drawn, Arrays)
    head, arrays = drawn.head, drawn.arrays
    assert head["values"] == "meso/value"
    r, z = arrays["density.r"], arrays["density.z"]
    values = np.asarray(arrays["density.values"], dtype=np.float64).reshape(len(z) - 1, len(r) - 1)
    k, i = np.unravel_index(int(np.nanargmax(values)), values.shape)
    centre = (0.5 * (r[i] + r[i + 1]), 0.5 * (z[k] + z[k + 1]))
    inside = dense.meso._shown.value(context, PORE, str(centre[0]), str(centre[1]))
    assert isinstance(inside, dict)
    (bar,) = head["bars"].values()
    assert math.isclose(inside["value"], float(values[k, i]), rel_tol=1e-6)
    assert inside["text"].startswith(bar["quantity"])
    outside = dense.meso._shown.value(context, PORE, str(r[-1] + 10.0), str(centre[1]))
    assert outside == {"value": None, "text": "No value here."}


# -- What each write changes and the topics it names ---------------------------------------------


def _reads(edited: Edited, tool: str) -> dict[str, Call]:
    # What the page keeps open of the pore in Meso: the form of ``tool`` and the views.
    meso = edited.meso
    return {
        "form": formed(meso, f"continuum/{PORE}", f"meso:{tool}"),
        "structure": lambda c: meso.scene(c, PORE),
        "map": lambda c: meso._shown.map(c, PORE),
        "marks": lambda c: meso._shown.marks(c, PORE),
        "residues": lambda c: meso._shown.residues(c, PORE),
        "vertices": lambda c: meso._shown.vertices(c, PORE),
    }


def _redrawn(edited: Edited, tool: str, write: Call) -> set[str]:
    return redrawn(edited.bench.context, _reads(edited, tool), write)


def _setting(edited: Edited, tool: str, **values: object) -> Call:
    return lambda c: edited.meso.set(c, edited.root, f"continuum/{PORE}", f"meso:{tool}", **values)


def test_ver107_each_write_of_what_is_shown_names_the_topics_of_every_view_it_changes(
    dense: Edited,
) -> None:
    # A write that names too few leaves the map, the molecule or the table on the tool, the
    # residue or the point before, until the page is loaded again.
    meso, root = dense.meso, dense.root
    near = _model(dense).density_atoms()
    assert near is not None
    picked = near.nearest(2.5, -0.15, 5)[1][0]
    views = {"structure", "map", "residues"}
    found = _redrawn(dense, "density", lambda c: meso._writes.probe(c, root, PORE, 2.5, -0.15))
    assert found >= {"form", "marks", *views}
    assert _redrawn(dense, "density", lambda c: meso._writes.pick(c, root, PORE, picked)) >= views
    found = _redrawn(
        dense, "charge", lambda c: meso._writes.shown(c, root, f"continuum/{PORE}", "meso:charge")
    )
    assert found >= {"map", "marks", "residues"}
    found = _redrawn(dense, "charge", lambda c: meso._writes.switch(c, root, PORE, "subunit", True))
    assert "structure" in found
    r_nm, z_nm = _charged_point(dense)
    found = _redrawn(dense, "charge", lambda c: meso._writes.probe(c, root, PORE, r_nm, z_nm))
    assert found >= {"marks", *views}
    for values, changed in (
        ({"action": "unlink"}, {"form", "structure"}),
        ({"action": "overlay:full"}, {"form", "structure"}),
        ({"field": "overlay.full", "value": "0.7"}, {"form", "structure"}),
        ({"field": "map.range", "value": "5"}, {"form", "map"}),
        ({"field": "look.layer", "value": "deployed"}, {"form"}),
        ({"action": "cancel-drawing"}, {"form"}),
    ):
        found = _redrawn(dense, "charge", _setting(dense, "charge", **values))
        assert found >= changed, values


def _recorded(edited: Edited, write: Call) -> Call:
    # The write kept as a step, as the server keeps each: the strip's Undo steps back over it.
    def call(context: Context) -> object:
        history = edited.bench.opened.history()
        assert history is not None
        with history.recording(context):
            return write(context)

    return call


def test_ver107_each_write_of_the_outlines_edit_names_the_topics_of_every_view_it_changes(
    dense: Edited,
) -> None:
    # The map's marks, *Vertices* and the form each draw the loop and the vertices selected.
    meso, root = dense.meso, dense.root
    _shown(dense, "outline")
    found = _redrawn(dense, "outline", _setting(dense, "outline", action="edit"))
    assert found >= {"form", "marks", "vertices"}
    count = len(dense.loop())
    selected = {"marks", "vertices"}
    moved = {"form", "marks", "vertices"}
    writes: tuple[tuple[str, Call, set[str]], ...] = (
        ("choose", lambda c: meso._editing.choose(c, root, PORE, 0), {"form", *selected}),
        ("select", lambda c: meso._editing.select(c, root, PORE, index=2, span=True), selected),
        ("extend", lambda c: meso._editing.select(c, root, PORE, extend=1), selected),
        ("align-r", _press(dense, "align-r"), {"marks", "vertices"}),
        ("shift", _press(dense, "shift"), moved),
        ("vertex", lambda c: meso.vertex(c, root, PORE, 0, 3.5, -2.2), moved),
        ("typed", _setting(dense, "outline", field="vertex.r", value="3.6"), moved),
        ("cell", lambda c: meso._editing.edit_vertex(c, root, PORE, "3", "r", "3.25"), moved),
        ("insert", lambda c: meso.insert(c, root, PORE, 0), moved),
        ("remove", lambda c: meso.remove(c, root, PORE, 1), moved),
        ("row", lambda c: meso._editing.pick_vertex(c, root, PORE, "4"), {"form", *selected}),
        ("paste", _recorded(dense, _paste(dense, "4.0\t1.0\n4.5\t1.5\n")), moved),
        ("undo", _press(dense, "undo"), moved),
        ("redo", _press(dense, "redo"), moved),
        ("all", _press(dense, "select-all"), selected),
        ("isolevel", _setting(dense, "outline", field=ISOLEVEL, value="0.3"), {"form", "map"}),
        ("discard", _setting(dense, "outline", action="discard"), moved),
    )
    for name, write, changed in writes:
        assert _redrawn(dense, "outline", write) >= changed, name
    assert count > 8


def test_ver117_k_an_edit_held_names_the_write_of_each_tool_and_cell_of_the_map_and_the_table(
    edited: Edited,
) -> None:
    # The page sends each press where the answer says: a write left out is a press that does
    # nothing, and a paste with no clipboard asked for sends no text.
    marks, table = edited.marks(), _vertices(edited)
    writes = edited.meso.writes()
    moves = {"vertex", "choose", "insert", "remove", "select", "shift", "tool", "paste"}
    assert marks["writes"] == {**dict.fromkeys(marks["writes"]), **{m: f"meso/{m}" for m in moves}}
    assert table["writes"] == {
        **dict.fromkeys(table["writes"]),
        "pick": "meso/pick-vertex",
        "edit": "meso/edit-vertex",
        "paste": "meso/paste",
    }
    named = [each for each in (*marks["writes"].values(), *table["writes"].values()) if each]
    assert {each.removeprefix("meso/") for each in named} <= set(writes)
    assert table["edits"] == [[None, "r", "z"]] * len(edited.loop())
    assert [each["id"] for each in marks["tools"] if each["clipboard"]] == ["paste"]
    strip = ["insert", "delete", "select-all", "smooth", "snap", "align-r", "align-z", "paste"]
    assert [each["id"] for each in marks["tools"]] == [*strip, "undo", "redo"]
    actions = {each["id"] for s in _pane(edited, "outline") for each in s["actions"]}
    assert actions >= {"measure", "discard"}


# -- the spline's switch -------------------------------------------------------------------------

SPLINE = "geometry.contour.spline"
TOLERANCE = "geometry.contour.simplify_tol_nm"
SMOOTHING = "geometry.contour.smoothing"


def _outline_set(bench: Bench, field: str, value: object) -> None:
    meso = _meso(bench)
    item = f"continuum/{PORE}"
    bench.written(
        lambda c: meso.set(c, str(bench.root), item, "meso:outline", field=field, value=value)
    )


def _outline_field(bench: Bench, identifier: str) -> dict[str, Any]:
    found: Any = _meso(bench).pane(bench.context(), f"continuum/{PORE}", "meso:outline")
    return _field(found["sections"], identifier)


def _none_held(bench: Bench) -> str | None:
    choices = _outline_field(bench, SMOOTHING)["choices"]
    (held,) = [each["held"] for each in choices if each["value"] == "none"]
    return held


def test_ver161_d_the_spline_holds_the_tolerance_and_no_smoothing_while_it_is_on(
    pore_bench: Bench,
) -> None:
    # Either one beside the spline is a case that the library refuses.
    assert _outline_field(pore_bench, TOLERANCE)["held"] is None
    assert _none_held(pore_bench) is None
    _outline_set(pore_bench, SPLINE, True)
    assert _outline_field(pore_bench, SPLINE)["value"] is True
    assert _outline_field(pore_bench, TOLERANCE)["held"] == "Not used while Spline is on."
    assert _none_held(pore_bench) == "Turn Spline off first."
    before = pore_bench.files()
    with pytest.raises(InvalidValueError, match="Not used while Spline is on"):
        _outline_set(pore_bench, TOLERANCE, 0.01)
    assert pore_bench.files() == before


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        (TOLERANCE, 0.01, "Reset Tolerance first."),
        (SMOOTHING, "none", "Set Smoothing to taubin first."),
    ],
)
def test_ver161_d_the_switch_is_held_beside_what_the_spline_cannot_stand_beside(
    pore_bench: Bench, field: str, value: object, reason: str
) -> None:
    _outline_set(pore_bench, field, value)
    assert _outline_field(pore_bench, SPLINE)["held"] == reason
    before = pore_bench.files()
    with pytest.raises(InvalidValueError, match=reason):
        _outline_set(pore_bench, SPLINE, True)
    assert pore_bench.files() == before
    _outline_set(pore_bench, field, None)
    assert _outline_field(pore_bench, SPLINE)["held"] is None


def test_ver161_d_a_file_that_holds_both_keeps_the_switch_and_the_tolerance_open(
    pore_bench: Bench,
) -> None:
    # Holding either one would leave no way in the form to put the file right.
    for field, value in ((SPLINE, True), (TOLERANCE, 0.01)):
        pore_bench.project.models.set_value("continuum", PORE, field, value)
    assert _outline_field(pore_bench, SPLINE)["held"] is None
    assert _outline_field(pore_bench, TOLERANCE)["held"] is None
    _outline_set(pore_bench, TOLERANCE, None)
    assert _outline_field(pore_bench, TOLERANCE)["held"] == "Not used while Spline is on."


# -- (c) what a stage recorded -------------------------------------------------------------------


def test_ver125_c_mesos_record_lists_density_and_its_reduction_each_under_its_own_hash(
    charged: Edited,
) -> None:
    gap = "\N{NARROW NO-BREAK SPACE}"
    context, item = charged.bench.context(), f"continuum/{PORE}"
    stored = charged.meso.model(context, PORE).artefacts()
    states: Any = charged.meso.states(context, item)

    def rows(tool: str, *stages: str) -> dict[str, dict[str, str]]:
        form = charged.meso.pane(context, item, f"meso:{tool}")
        # The tip names the stage the tool builds to, the last of those its build stores.
        assert states[f"meso:{tool}"]["tip"] == f"built, {stored[stages[-1]].short_hash}"
        return recorded(form, {stage: stored[stage] for stage in stages})

    density = rows("density", "density", "symmetry")
    assert stored["density"].hash != stored["symmetry"].hash
    grid: Any = stored["density"].summary["grid"]
    assert density["density"]["grid, shape zyx"] == ", ".join(map(str, grid["shape_zyx"]))
    assert density["density"]["grid, spacing"] == f"50.0{gap}pm"
    assert density["symmetry"]["maximum, cn variance, r"].endswith(f"{gap}nm")
    outline = rows("outline", "contour")["contour"]
    # The radius profile, of hundreds of values, is one row of its count and its ends.
    steps: Any = stored["contour"].summary["gate"]
    lumen = steps["radius_profile"]["lumen_nm"]
    assert len(lumen) > 24
    assert outline["gate, radius profile, lumen"].startswith(f"{len(lumen)} values, ")
    charge = rows("charge", "charge")["charge"]
    # The unit is named by the key above the material's own.
    assert charge["charge, material charge, protein"].endswith(f"{gap}e")


def test_ver125_f_the_charge_built_and_recorded_reads_in_coulombs_under_si(
    charged: Edited,
) -> None:
    # e under *Record* beside C under *Built* would read as two charges.
    context = replace(charged.bench.context(), look=Look(units="si"))
    form: Any = charged.meso.pane(context, f"continuum/{PORE}", "meso:charge")
    lines = {
        (table["id"], row["label"]): row["lines"][0]
        for section in form["sections"]
        for table in section["tables"]
        for row in table["rows"]
        if row["lines"]
    }
    built = next(line for (_, label), line in lines.items() if label == "Net charge")
    assert built == lines["record-charge", "charge, q net"]
    assert built.endswith("C")
    assert not [each for each in lines.values() if each.endswith("\N{NARROW NO-BREAK SPACE}e")]


def test_ver125_g_the_charges_overlay_and_probe_read_in_coulombs_under_si(charged: Edited) -> None:
    # A key in C m\N{SUPERSCRIPT MINUS}\N{SUPERSCRIPT THREE} beside a level typed in e nm
    # would store a level 1.6 x 10^8 times off.
    meso, context = charged.meso, charged.bench.context()
    si = replace(context, look=Look(units="si"))
    item, unit, factor = f"continuum/{PORE}", "C m\u207b\u00b3", 1.602176634e-19 * 1e27
    _set(charged, "charge", action="overlay:full")
    point = _charged_point(charged)
    _probe(charged, point)
    held = meso._read.held(meso.model(context, PORE)).overlay
    opened, peak = held.shown["full"], held.peaks["full"]  # type: ignore[index]

    def box(where: Context) -> dict[str, Any]:
        return _field(meso.pane(where, item, "meso:charge")["sections"], "overlay.full")

    assert box(si)["unit"] == unit
    assert box(si)["value"] == pytest.approx(opened * factor, rel=6e-3)
    assert box(si)["hint"] == f"Largest {web_meso.figures(peak * factor)} {unit}."
    scene: Any = meso.scene(si, PORE)
    said = web_meso.figures(opened * factor)
    keys = [key["text"].partition(", ")[2] for key in scene["keys"]]
    assert keys[-2:] == [f"+{said} {unit}", f"\N{MINUS SIGN}{said} {unit}"]
    charges = meso.model(context, PORE).charges()
    assert charges is not None
    density = charges.probe(*point).density_e_nm3
    marks: Any = meso._shown.marks(si, PORE)
    assert marks["probes"][0]["text"].endswith(si.look.text(density, "e nm\u207b\u00b3"))
    assert marks["probes"][0]["text"].endswith(unit)
    # The level typed in the unit shown, held in e nm^-3.
    typed = 1.25 * opened * factor
    meso.set(si, charged.root, item, "meso:charge", field="overlay.full", value=repr(typed))
    level = meso._read.held(meso.model(context, PORE)).overlay.shown["full"]
    assert level == pytest.approx(1.25 * opened, rel=1e-12)


def test_ver125_g_the_charge_map_is_one_map_in_both_modes(charged: Edited) -> None:
    context = charged.bench.context()
    maps: list[Any] = [
        charged.meso._shown.map(replace(context, look=Look(units=units)), PORE)  # type: ignore[arg-type]
        for units in ("natural", "si")
    ]
    assert maps[0].head["bars"] == maps[1].head["bars"]
    for name, values in maps[0].arrays.items():
        np.testing.assert_array_equal(maps[1].arrays[name], values, err_msg=name)


def test_ver125_g_a_residues_charge_column_reads_in_one_unit_under_si(charged: Edited) -> None:
    # Each cell at a prefix of its own would set \N{MINUS SIGN}160 zC beside 1.6 aC in one column.
    context = replace(charged.bench.context(), look=Look(units="si"))
    si: Any = charged.meso._shown.residues(context, PORE)
    natural = _residues(charged)
    for told, row, was in zip(si["rows"], si["values"], natural["values"], strict=True):
        assert row[1] == pytest.approx(0.1602176634 * was[1], rel=1e-12)
        assert told[1] == context.look.text(row[1], "aC")
        assert row[2] == was[2]


def test_ver125_h_a_level_with_another_unit_is_refused(charged: Edited) -> None:
    with pytest.raises(InvalidValueError, match="A level is a number, not 5 aC"):
        _float("5 aC", "A level")


class _Measuring:
    """A measure under way in no process: it answers once ``running`` is put to False."""

    def __init__(self, answer: Assessed | AssessFailed | None = None) -> None:
        self.running, self.terminated = True, False
        self.answer = answer or AssessFailed(error="ValueError", message="No outline.")

    def drain(self) -> tuple[Assessed | AssessFailed, ...]:
        return () if self.running else (self.answer,)

    def terminate(self) -> None:
        self.terminated = True


def test_ver126_h_a_measure_under_way_follows_its_model_and_ends_with_it(
    pore_bench: Bench, tmp_path: Path
) -> None:
    # Its poll is held by the model's name, so a rename left the measure unread for good.
    meso, root, opened = _meso(pore_bench), pore_bench.root, pore_bench.opened
    folder = tmp_path / "measure"
    folder.mkdir()
    process = _Measuring()
    meso.kept[str(root), PORE] = _Held(assess=cast("AssessProcess", process))
    move_model(opened, root, "continuum", PORE, "renamed")
    process.running = False
    assert opened.run_due(time.monotonic() + 1.0)
    held = meso.kept[str(root), "renamed"]
    assert (held.assess, held.assessed) == (None, "No outline.")

    process = _Measuring()
    held.assess, held.folder = cast("AssessProcess", process), folder
    move_model(opened, root, "continuum", "renamed", None)
    assert process.terminated
    assert not folder.exists()
    assert not [key for key in meso.kept if key[1] == "renamed"]


def test_ver126_h_a_measures_verdict_stays_with_its_model_under_a_new_name(
    pore_bench: Bench,
) -> None:
    # The case it was measured on holds the model's name, so a rename read as a change of it.
    meso, root, opened = _meso(pore_bench), pore_bench.root, pore_bench.opened
    verdict = Assessment(record={}, failures=())
    process = _Measuring(Assessed(verdict))
    measured = MesoModel(pore_bench.project, PORE, opened.bench.queue)
    meso.kept[str(root), PORE] = _Held(
        assess=cast("AssessProcess", process), judged=_case_text(measured)
    )

    def renamed(old: str, new: str) -> MesoModel:
        pore_bench.project.models.rename("continuum", old, new)
        move_model(opened, root, "continuum", old, new)
        return MesoModel(pore_bench.project, new, opened.bench.queue)

    model = renamed(PORE, "renamed")
    process.running = False
    assert opened.run_due(time.monotonic() + 1.0)
    assert meso._read.held(model).assessed is verdict, "renamed while it was measured"
    model = renamed("renamed", "again")
    meso._read.look(Context(project=pore_bench.project), model)
    assert meso._read.held(model).assessed is verdict, "renamed once it was measured"
    pore_bench.project.models.set_value("continuum", "again", ISOLEVEL, 0.3)
    changed = MesoModel(pore_bench.project, "again", opened.bench.queue)
    meso._read.look(Context(project=pore_bench.project), changed)
    assert meso._read.held(changed).assessed is None, "a change of the case still ends it"
