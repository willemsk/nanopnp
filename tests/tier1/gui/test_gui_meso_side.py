"""Meso's server with no browser: the outline's selection and tools, over a copy of `pore`."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pytest

from nanopnp.core.errors import InvalidValueError
from nanopnp.geometry.contour import isolines, smooth_vertices
from nanopnp.geometry.profile import vertices_from_text
from nanopnp.gui.geometry import EditorState
from nanopnp.gui.web import meso as web_meso
from nanopnp.gui.web.continuum import held_edits
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.suites.meso import FEWER_THAN_TWO, ONE_RUN, MesoSide
from nanopnp.plot.data import reduced_map
from tests.tier1.gui.test_gui_history import PORE, Bench, _held, _meso, pore_bench, pored

__all__ = ["pore_bench", "pored"]

ISOLEVEL = "geometry.contour.isolevel"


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
        found = self.meso.held(self.meso.model(self.bench.context(), PORE))
        return found.chosen, found.selected

    def select(self, **values: object) -> None:
        self.meso.select(self.bench.context(), self.root, PORE, **values)  # type: ignore[arg-type]

    def marks(self) -> dict[str, Any]:
        found = self.meso.marks(self.bench.context(), PORE)
        assert isinstance(found, dict)
        return found

    def tools(self) -> dict[str, str | None]:
        return {tool["id"]: tool["held"] for tool in self.marks()["tools"]}


@pytest.fixture
def edited(pore_bench: Bench) -> Edited:
    meso = _meso(pore_bench)
    root = str(pore_bench.root)
    meso.shown(pore_bench.context(), root, f"continuum/{PORE}", "meso:outline")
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
        return lambda c: edited.meso.shift(c, edited.root, PORE, 0.05, -0.05)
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


def test_ver117_f_align_is_held_with_one_vertex_selected(edited: Edited) -> None:
    edited.select(index=4)
    assert edited.tools()["align-r"] == FEWER_THAN_TWO


# -- (g) the paste -------------------------------------------------------------------------------


def _paste(edited: Edited, text: str) -> Any:  # noqa: ANN401 - a write of the server
    return lambda c: edited.meso.paste(c, edited.root, PORE, text)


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
    held = edited.meso.held(edited.meso.model(edited.bench.context(), PORE))
    held.choose(2, [index for index in range(count) if index not in (3, 6)])
    assert edited.tools()["paste"] == ONE_RUN


def test_ver117_g_a_bad_line_leaves_the_loop(edited: Edited) -> None:
    loop = edited.loop()
    with pytest.raises(InvalidValueError, match="Line 2"):
        edited.meso.paste(Context(project=edited.bench.project), edited.root, PORE, "1,2\n3\n")
    assert edited.loop() == loop


def _vertices(edited: Edited) -> dict[str, Any]:
    found = edited.meso.vertices(edited.bench.context(), PORE)
    assert isinstance(found, dict)
    return found


def _csv(rows: list[list[str]]) -> str:
    # As `chrome.ts:csv` joins the rows the table's Copy CSV copies: commas, CRLF ends.
    def field(text: str) -> str:
        quoted = any(each in text for each in '",\r\n')
        return '"' + text.replace('"', '""') + '"' if quoted else text

    return "".join(",".join(field(cell) for cell in row) + "\r\n" for row in rows)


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
    edited.bench.written(lambda c: edited.meso.edit_vertex(c, edited.root, PORE, "3", "r", "3.25"))
    assert edited.loop() == (*loop[:3], (3.25, loop[3][1]), *loop[4:])
    assert edited.meso.held(edited.meso.model(context, PORE)).chosen == 3


def test_ver117_g_vertices_marks_the_selection_picked(edited: Edited) -> None:
    edited.select(index=2)
    edited.select(index=4, span=True)
    assert _vertices(edited)["picked"] == ["2", "3", "4"]


# -- (h) Charge map's probe ----------------------------------------------------------------------


@pytest.fixture
def charged(pore_bench: Bench) -> Edited:
    meso = _meso(pore_bench)
    root = str(pore_bench.root)
    meso.shown(pore_bench.context(), root, f"continuum/{PORE}", "meso:charge")
    return Edited(pore_bench, meso, root)


def _charged_point(edited: Edited) -> tuple[float, float]:
    # A charged atom's place, mirrored to negative r: a probe read at the signed r would miss it.
    charges = edited.meso.model(edited.bench.context(), PORE).charges()
    assert charges is not None
    key = charges.residues()[0][0]
    r_nm, z_nm, _ = charges.markers(key)[0]
    return -r_nm, z_nm


def _probe(edited: Edited, point: tuple[float, float]) -> None:
    edited.meso.probe(edited.bench.context(), edited.root, PORE, *point)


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
    found = edited.meso.residues(edited.bench.context(), PORE)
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
    found = edited.meso.map(edited.bench.context(), PORE)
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
    meso.probe(pore_bench.context(), edited.root, PORE, -3.0, 1.0)
    (mark,) = edited.marks()["probes"]
    assert (mark["r_nm"], mark["z_nm"]) == (-3.0, 1.0)


def test_ver117_h_densitys_probe_at_negative_x_lists_the_residues_of_x(
    pore_bench: Bench,
) -> None:
    meso = _meso(pore_bench)
    edited = Edited(pore_bench, meso, str(pore_bench.root))
    meso.probe(pore_bench.context(), edited.root, PORE, 3.0, 1.0)
    mirrored = _residues(edited)["rows"]
    meso.probe(pore_bench.context(), edited.root, PORE, -3.0, 1.0)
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


def test_ver117_j_the_built_outline_is_keyed_outline(pore_bench: Bench) -> None:
    meso = _meso(pore_bench)
    meso.shown(pore_bench.context(), str(pore_bench.root), f"continuum/{PORE}", "meso:outline")
    head, _ = _map(Edited(pore_bench, meso, str(pore_bench.root)))
    (layer,) = [layer for layer in head["layers"] if layer["id"] == "contour"]
    assert layer["title"] == "Outline"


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
    assert any("so Density and Outline do not run" in line for line in lines)
