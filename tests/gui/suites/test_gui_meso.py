"""VER-107: Meso builds a model's density, outline and charge map through served tools."""

from __future__ import annotations

import contextlib
import json
import math
import os
import re
import tempfile
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.geometry.contour import ContourGateError, isolines, smooth_vertices, snap_to_lines
from nanopnp.gui.assess import AssessRequest, assess
from nanopnp.gui.geometry import ProfileEditor
from nanopnp.gui.render import CHARGE_ELEMENTS_FILENAME, VIEWER_DIRNAME
from nanopnp.gui.web import meso
from nanopnp.gui.web.checks import said
from nanopnp.gui.web.meso import MesoLook, MesoModel
from nanopnp.gui.web.plane import ROUND_NM
from nanopnp.gui.web.settings import SETTINGS
from nanopnp.gui.workbench.interface import Look
from nanopnp.io.project import STORE_FOLDER
from nanopnp.plot.data import CLIP_PERCENTILE, reduced_map
from tests.gui.gui_meso import (
    BUILD_WAIT_MS,
    PORE,
    TOOLS,
    action,
    drawn,
    field,
    form,
    probe,
    row,
    row_state,
    select_tool,
    served,
    show_meso,
    until,
    view_ids,
    write,
)
from tests.gui.gui_physics import FOCUSED, WRITTEN_WAIT_MS
from tests.gui.gui_server import quiet, reset
from tests.gui.gui_views import click_residue, drawn_points, measure, read, still

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

ISOLEVEL = "geometry.contour.isolevel"
SHARPNESS = "geometry.density.sharpness"
ABOVE_THE_MAP = 0.9
"""An isolevel above the largest value of the pore's stage 3 map, 0.847, and below 1."""
INSIDE_THE_PROBE = 0.01
"""An isolevel at which the pore's lumen lies inside the probe radius, at z = -0.375 nm."""
SHARPER = 1.2
"""A kernel sharpness other than the default 0.93, at which the pore builds to its charge."""
AXIS_R_NM = 0.05
WEDGE_RTOL = 1e-9
"""VER-107 (d): a wedge plane's azimuth against the chain's centre, to 10^-9."""
VIEW_REFUSAL = ".np-ViewRefusal:not([hidden])"
CLICKED_POINTS = 64
"""VER-107 (f): the drawn points clicked, nearest the middle first, to find a charged residue."""
CLICKED_DEPTH = 1
"""VER-107 (f): the drawn pixels each side of a clicked point, which a side-on ribbon spans."""
LOOK = Look(figures=int(str(SETTINGS["significant_figures"].default)))
"""How the test servers show numbers: the settings' defaults, each server's configuration empty."""

MAP_POINTS = """async (model) => {
  const answer = await fetch(`api/read/meso/map?model=${encodeURIComponent(model)}`);
  const buffer = await answer.arrayBuffer();
  const length = new DataView(buffer).getUint32(0, true);
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, length)));
  const start = Math.ceil((4 + length) / 8) * 8;
  const points = {};
  for (const each of meta.arrays) {
    if (each.dtype !== "float32" || !each.name.endsWith(".points")) continue;
    const count = each.shape.reduce((a, b) => a * b, 1);
    points[each.name] = Array.from(new Float32Array(buffer, start + each.offset, count));
  }
  return { layers: meta.head.layers, points };
}"""
"""Read the map's scene from the page and return its layers and each points array, decoded."""


GRID_ARRAYS = """async (model) => {
  const answer = await fetch(`api/read/meso/map?model=${encodeURIComponent(model)}`);
  const buffer = await answer.arrayBuffer();
  const length = new DataView(buffer).getUint32(0, true);
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, length)));
  const start = Math.ceil((4 + length) / 8) * 8;
  const found = { head: meta.head };
  for (const each of meta.arrays) {
    if (!["density.r", "density.z", "density.values"].includes(each.name)) continue;
    const count = each.shape.reduce((a, b) => a * b, 1);
    found[each.name] = Array.from(new Float32Array(buffer, start + each.offset, count));
  }
  return found;
}"""
"""Read the density map's scene from the page and return its head and its grid's arrays."""


@pytest.fixture(scope="module")
def pore_served(servers: Servers) -> Served:
    return served(servers, PORE, own="meso")


@pytest.fixture(scope="module")
def charged_tube(servers: Servers) -> Served:
    return served(servers, "charged-tube", own="meso")


class Shown:
    def __init__(self, page: Page, errors: list[str], asked: list[str]) -> None:
        self.page = page
        self.errors = errors
        self.asked = asked
        show_meso(page)
        self.root = Path(read(page, "frame/project")["root"])
        self.item = f"continuum/{PORE}"
        self.structure, self.map, self.residues = view_ids(self.item)

    def project(self) -> Project:
        return Project.open(self.root)

    def file(self, name: str = PORE) -> Path:
        return self.project().path("continuum", name)

    def value(self, path: str) -> object:
        held: object = yaml.safe_load(self.file().read_text(encoding="utf-8"))
        for part in path.split("."):
            if not isinstance(held, dict):
                return None
            held = held.get(part)
        return held

    def model(self, name: str = PORE) -> MesoModel:
        return MesoModel(self.project(), name)

    def write(self, name: str, **body: object) -> None:
        status = write(self.page, name, {"root": str(self.root), **body})
        assert status == 200, (name, body, status)

    def set(self, tool: str, **body: object) -> None:
        self.write("set", item=self.item, tool=f"meso:{tool}", **body)

    def states(self) -> dict[str, str]:
        found = read(self.page, "meso/states", {"item": self.item})
        return {tool.removeprefix("meso:"): each["state"] for tool, each in found.items()}

    def marks(self) -> dict[str, Any]:
        found: dict[str, Any] = read(self.page, "meso/marks", {"model": PORE})
        return found

    def loop(self) -> list[tuple[float, float]]:
        held = self.marks()["vertices"]
        return [] if held is None else [(float(r), float(z)) for r, z in held["points"]]

    def scene(self) -> dict[str, Any]:
        found: dict[str, Any] = read(self.page, "meso/scene", {"model": PORE})
        return found

    def entries(self, stage: str) -> list[dict[str, Any]]:
        label = f"{PORE} to {stage}"
        return [
            each for each in read(self.page, "frame/queue")["entries"] if each["label"] == label
        ]


def _open(page: Page, found: Served) -> tuple[Page, list[str], list[str]]:
    # The module's servers outlive each test: the project's files, its saved layout and any model a
    # test saved among them, are put back first, so no tab a test before brought forward hides the
    # map whose keys a test presses.
    reset(found)
    errors: list[str] = []
    asked: list[str] = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: asked.append(request.url))
    page.goto(found.url)
    page.wait_for_function(
        "() => ['true', 'failed'].includes(document.body.dataset.ready)", timeout=90_000
    )
    assert page.evaluate("() => document.body.dataset.ready") == "true"
    return page, errors, asked


def _asked(served: Served, path: str, body: dict[str, Any] | None = None) -> Any:  # noqa: ANN401
    # The test speaks to the server itself, with no page whose views read again on each change.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    data = None if body is None else json.dumps(body).encode()
    token = urllib.parse.parse_qs(urllib.parse.urlsplit(served.url).query)["token"][0]
    joiner = "&" if "?" in path else "?"
    asked = urllib.request.Request(
        f"{urllib.parse.urljoin(served.url, path)}{joiner}token={token}",
        data=data,
        headers={"content-type": "application/json"},
        method="GET" if body is None else "POST",
    )
    with opener.open(asked, timeout=WRITTEN_WAIT_MS / 1000) as answer:
        return json.loads(answer.read())


def _restore(served: Served, root: Path, text: str) -> None:
    # What the server holds of the model, the held edit among it, is put back as each test found it.
    item = f"continuum/{PORE}"

    def write(name: str, **body: object) -> None:
        _asked(served, f"api/write/meso/{name}", {"root": str(root), **body})

    def act(tool: str, **body: object) -> None:
        write("set", item=item, tool=f"meso:{tool}", **body)

    query = urllib.parse.urlencode({"item": item, "tool": "meso:charge"})
    pane = _asked(served, f"api/read/meso/pane?{query}")["value"]
    pressed = [
        each["id"]
        for section in pane["sections"]
        for table in section.get("tables", [])
        if table["id"] == "volumes"
        for each in table["rows"]
        if each.get("pressed")
    ]
    act("outline", action="discard")
    write("switch", model=PORE, id="subunit", on=False)
    for which in pressed:
        act("charge", action=f"overlay:{which}")
    act("charge", action="link")
    act("charge", action="unpick")
    act("charge", action="clear-probe")
    act("charge", field="look.layer", value="lattice")
    act("charge", field="map.range", reset=True)
    act("density", action="cancel")
    Project.open(root).path("continuum", PORE).write_text(text, encoding="utf-8")
    act("density", action="dismiss")
    states = f"api/read/meso/states?{urllib.parse.urlencode({'item': item})}"
    until(
        lambda: {each["state"] for each in _asked(served, states)["value"].values()} == {"built"},
        "the model built again at its restored values",
    )


@pytest.fixture
def shown(pore_served: Served, page: Page) -> Iterator[Shown]:
    page, errors, asked = _open(page, pore_served)
    found = Shown(page, errors, asked)
    text = found.file().read_text(encoding="utf-8")
    try:
        yield found
    finally:
        _restore(pore_served, found.root, text)


def _show(shown: Shown, tool: str) -> None:
    select_tool(shown.page, shown.item, tool)
    for view in (shown.structure, shown.map, shown.residues):
        drawn(shown.page, view)


def _map_scene(shown: Shown) -> dict[str, Any]:
    found: dict[str, Any] = shown.page.evaluate(MAP_POINTS, PORE)
    return found


def _points(scene: dict[str, Any], layer: str) -> list[tuple[float, float]]:
    flat = scene["points"].get(f"{layer}.points", [])
    return [(flat[k], flat[k + 1]) for k in range(0, len(flat), 2)]


def _as_drawn(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    # The map sends each point rounded to its places, as float32.
    return [
        (float(np.float32(round(r, ROUND_NM))), float(np.float32(round(z, ROUND_NM))))
        for r, z in points
    ]


def _layers(shown: Shown) -> list[str]:
    found: list[str] = probe(shown.page, shown.map)["layers"]
    return found


def _wait_layers(shown: Shown, test: str, arg: object = None) -> None:
    shown.page.wait_for_function(
        f"([id, arg]) => {{ const layers = window.__nanopnp.probe(id)?.layers ?? [];"
        f" return {test}; }}",
        arg=[shown.map, arg],
        timeout=WRITTEN_WAIT_MS,
    )


def _until_layers(shown: Shown, expected: list[str]) -> None:
    until(lambda: _layers(shown) == expected, f"the map drawing {expected}", WRITTEN_WAIT_MS)


def _cells(page: Page, view: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = page.evaluate(
        """(id) => [...document.querySelectorAll(`[data-view-id="${id}"] tbody tr`)].map((row) => ({
          key: row.dataset.key ?? null, picked: row.dataset.picked !== undefined,
          cells: [...row.children].map((cell) => cell.textContent)}))""",
        view,
    )
    return found


def _wait_rows(shown: Shown, keys: list[str]) -> None:
    shown.page.wait_for_function(
        """([id, keys]) => JSON.stringify([...document.querySelectorAll(
          `[data-view-id="${id}"] tbody tr`)].map((row) => row.dataset.key))
          === JSON.stringify(keys)""",
        arg=[shown.residues, keys],
        timeout=WRITTEN_WAIT_MS,
    )


def _wait_picked(shown: Shown, keys: list[str]) -> None:
    shown.page.wait_for_function(
        "([id, keys]) => JSON.stringify(window.__nanopnp.probe(id)?.picked)"
        " === JSON.stringify(keys)",
        arg=[shown.structure, keys],
        timeout=WRITTEN_WAIT_MS,
    )


def _note(page: Page, tool: str, note: str) -> list[str]:
    selector = form(tool, f"[data-note='{note}']")
    page.wait_for_selector(selector, timeout=WRITTEN_WAIT_MS)
    return page.locator(f"{selector} .np-FormNoteLine").all_inner_texts()


def _type(page: Page, selector: str, value: str) -> None:
    box = page.locator(f"{selector} input")
    box.fill(value)
    box.press("Enter")


def _focus_map(shown: Shown) -> None:
    shown.page.locator(f"[data-view-id='{shown.map}'] .np-map").focus()


def _hundredths(value: float) -> float:
    # As the map rounds a vertex stepped by its arrows: half away from zero's floor, as JS rounds.
    return math.floor(value * 100.0 + 0.5) / 100.0


@pytest.mark.parametrize("state_name", ["pore_served", "charged_tube"])
def test_ver107_a_each_state_shows_each_tools_form_and_three_views_with_no_error_or_outside_request(
    state_name: str, request: pytest.FixtureRequest, page: Page
) -> None:
    found: Served = request.getfixturevalue(state_name)
    page, errors, asked = _open(page, found)
    try:
        item = show_meso(page)
        item = f"continuum/{PORE}" if state_name == "pore_served" else item
        structure, mapped, residues = view_ids(item)
        formed: dict[str, int] = {}
        terms: dict[str, set[str]] = {}
        boxes: dict[str, list[dict[str, float]]] = {}
        for tool in TOOLS:
            select_tool(page, item, tool)
            for view in (structure, mapped, residues):
                drawn(page, view)
            formed[tool] = page.locator(form(tool, "[data-field], [data-table]")).count()
            terms[tool] = set(
                page.locator(form(tool, "[data-term]")).evaluate_all(
                    "(found) => found.map((each) => each.dataset.term)"
                )
            )
            boxes[tool] = [
                page.locator(f"[data-view-id='{view}']").bounding_box() or {}
                for view in (structure, mapped, residues)
            ]
        banners = page.locator(".np-Banner").count()
        refusals = page.locator(VIEW_REFUSAL).all_text_contents()
    finally:
        page.close()
    # A blob of the page's own origin is a file the molecule read, swapped in memory.
    outside = [
        url for url in asked if not url.startswith((f"{found.origin}/", f"blob:{found.origin}/"))
    ]
    assert banners == 0
    assert all(count >= 1 for count in formed.values()), formed
    assert {"kernel-sharpness", "kernel-width"} <= terms["density"], terms
    assert "deployed-charge" in terms["charge"], terms
    for tool, (left, right, under) in boxes.items():
        assert right["x"] >= left["x"] + left["width"] - 1, (tool, left, right)
        assert under["y"] >= left["y"] + left["height"] - 1, (tool, left, under)
        assert abs(under["x"] - left["x"]) <= 1, (tool, left, under)
        assert right["height"] > left["height"], (tool, left, right)
    assert refusals == []
    assert errors == []
    assert outside == []


def test_ver107_b_structure_builds_its_viewer_once_and_map_its_canvas_once_each_drawing_its_tool(
    shown: Shown,
) -> None:
    page = shown.page
    model = shown.model()
    drawn_layers: dict[str, list[str]] = {}
    columns: dict[str, int] = {}
    expected_layers: dict[str, list[str]] = {}
    expected_columns: dict[str, int] = {}
    for tool in TOOLS:
        look = MesoLook(tool=tool)
        with model.keyed_once():
            expected_layers[tool] = [str(layer["id"]) for layer in meso.plane(model, look).layers]
            expected_columns[tool] = len(meso.residues(model, look).columns)
        _show(shown, tool)
        _until_layers(shown, expected_layers[tool])
        page.wait_for_function(
            "([id, n]) => window.__nanopnp.probe(id)?.columns === n",
            arg=[shown.residues, expected_columns[tool]],
            timeout=WRITTEN_WAIT_MS,
        )
        drawn_layers[tool] = _layers(shown)
        columns[tool] = probe(page, shown.residues)["columns"]
    builds = probe(page, shown.structure)["builds"]
    canvases = probe(page, shown.map)["canvasCreated"]
    assert builds == 1
    assert canvases == 1
    assert drawn_layers == expected_layers
    assert columns == expected_columns
    assert len({tuple(each) for each in drawn_layers.values()}) == len(TOOLS)
    assert shown.errors == []


def test_ver107_c_structure_opens_side_on_and_cut_with_no_atom_in_front_of_the_cut(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "density")
    page.wait_for_function(
        "(id) => window.__nanopnp.probe(id)?.cut === true",
        arg=shown.structure,
        timeout=WRITTEN_WAIT_MS,
    )
    still(page, shown.structure)
    front = measure(page, shown.structure, "front")
    assert front["ahead"] == 0
    assert front["picks"] >= 1
    assert shown.errors == []


def _nodes(node: object, kind: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(node, dict):
        if node.get("kind") == kind:
            found.append(node)
        for child in node.get("children", ()):
            found += _nodes(child, kind)
    return found


def _structure_part(scene: dict[str, Any]) -> tuple[object, int]:
    (component,) = _nodes(scene["document"]["root"], "component")
    return component["params"]["selector"], len(_nodes(component, "clip"))


def _chain_centre(model: MesoModel) -> tuple[float, int]:
    # The third route: the first chain's centre, from the atoms the molecule draws, apart from the
    # side view's own reading of them.
    atoms = meso.held_atoms(model)
    assert atoms.table is not None
    stop = int(atoms.table.frame_offsets[1])
    xyz = np.asarray(atoms.table.positions_nm[:stop])
    chains = [str(each) for each in atoms.table.chain[:stop]]
    order = list(dict.fromkeys(chains))
    first = np.array([each == order[0] for each in chains])
    centre = math.atan2(float(xyz[first, 1].mean()), float(xyz[first, 0].mean()))
    return centre, len(order)


def _press_switch(shown: Shown, on: bool) -> str | None:
    button = f"[data-view-id='{shown.structure}'] [data-switches] button[data-tool='subunit']"
    shown.page.locator(button).click()
    shown.page.wait_for_function(
        "([id, on]) => (window.__nanopnp.probe(id)?.switches ?? [])"
        ".some((each) => each.id === 'subunit' && each.on === on)",
        arg=[shown.structure, on],
        timeout=WRITTEN_WAIT_MS,
    )
    shown.page.wait_for_function(
        "([selector, on]) => document.querySelector(selector)?.getAttribute('aria-pressed')"
        " === String(on)",
        arg=[button, on],
        timeout=WRITTEN_WAIT_MS,
    )
    return shown.page.locator(button).get_attribute("aria-pressed")


def test_ver107_d_one_subunit_draws_the_first_chain_and_cuts_the_overlay_to_its_wedge(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "charge")
    ring = _structure_part(shown.scene())
    pressed = _press_switch(shown, on=True)
    alone = _structure_part(shown.scene())
    page.locator(
        form("charge", "[data-table='volumes'] [data-row='full'] button.np-TableToggle")
    ).click()
    until(
        lambda: bool(_nodes(shown.scene()["document"]["root"], "volume_representation")),
        "the overlay drawn",
        WRITTEN_WAIT_MS,
    )
    surfaces = _nodes(shown.scene()["document"]["root"], "volume_representation")
    wedge = _note(page, "charge", "wedge")
    released = _press_switch(shown, on=False)
    again = _structure_part(shown.scene())

    centre, count = _chain_centre(shown.model())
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
            offset = (azimuth - centre + math.pi / 2) % math.pi - math.pi / 2
            found.append(offset)
        planes.append(sorted(found))
    assert pressed == "true"
    assert alone == ({"auth_asym_id": "A"}, 0)
    assert ring == ("all", 1)
    assert released == "false"
    assert again == ring
    assert count == 12
    assert len(surfaces) == 2
    for low, high in planes:
        assert low == pytest.approx(-half, rel=WEDGE_RTOL, abs=0.0)
        assert high == pytest.approx(half, rel=WEDGE_RTOL, abs=0.0)
    assert wedge[0].startswith("The overlay shows the charge in this subunit's wedge")
    assert shown.errors == []


def test_ver107_e_a_point_probed_by_keys_lists_its_five_nearest_and_enter_picks_a_row(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "density")
    _focus_map(shown)
    page.keyboard.press("p")
    for _ in range(25):
        page.keyboard.press("Shift+ArrowRight")
    page.keyboard.press("Enter")
    until(lambda: bool(shown.marks()["probes"]), "the point probed", WRITTEN_WAIT_MS)
    (point,) = shown.marks()["probes"]
    r_nm, z_nm = float(point["r_nm"]), float(point["z_nm"])
    model = shown.model()
    with model.keyed_once():
        atoms = model.density_atoms()
        residue_atoms = model.residue_atoms()
        assert atoms is not None and residue_atoms is not None
        nearest = atoms.nearest(abs(r_nm), z_nm, 5)
        expected = [
            [f"{key} {residue_atoms.name(key)}".strip(), LOOK.text(widths, "")]
            for key, widths in nearest
        ]
    keys = [key for key, _ in nearest]
    _wait_rows(shown, keys)
    rows = _cells(page, shown.residues)
    inside = page.wait_for_function(
        "(id) => { const view = document.querySelector(`[data-view-id='${id}']`);"
        " const words = view?.querySelector('.np-map-probe text');"
        " const frame = view?.querySelector('.np-map-frame');"
        " if (!words || !frame || !words.textContent) return null;"
        " const a = words.getBoundingClientRect(), b = frame.getBoundingClientRect();"
        " return [a.left >= b.left, a.right <= b.right, a.top >= b.top, a.bottom <= b.bottom]; }",
        arg=shown.map,
        timeout=WRITTEN_WAIT_MS,
    ).json_value()

    page.locator(f"[data-view-id='{shown.residues}'] .np-views-table-body").focus()
    page.keyboard.press("ArrowDown")
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    entered = rows[1]["key"]
    with model.keyed_once():
        group = meso.group(model, "density", entered)
        assert group is not None
        markers = residue_atoms.markers(group[0])
    _wait_picked(shown, list(group[1]))
    _wait_layers(shown, "layers.includes('residue')")
    ringed = _points(_map_scene(shown), "residue")
    marked = [each["key"] for each in _cells(page, shown.residues) if each["picked"]]
    assert len(nearest) == 5
    assert inside == [True, True, True, True]
    assert [each["cells"] for each in rows] == expected
    assert probe(page, shown.structure)["picked"] == list(group[1])
    assert ringed == _as_drawn([(r, z) for r, z, _ in markers])
    assert marked == [group[0]]
    assert shown.errors == []


def _click_a_residue(
    shown: Shown, charged: Callable[[str], bool]
) -> tuple[list[str], tuple[float, float]]:
    page = shown.page
    still(page, shown.structure)
    # The side view draws the cut pore's helices apart, thin ribbons with little between them, so a
    # residue is clicked where the fitted view draws one. An uncharged residue picks too but has no
    # row to follow, and a residue clicked again unpicks, so the first point whose pick is a
    # charged residue is taken.
    points = drawn_points(page, shown.structure, count=CLICKED_POINTS, depth=CLICKED_DEPTH)
    for at in points:
        if click_residue(page, shown.structure, *at) is None:
            continue
        picked: list[str] = probe(page, shown.structure)["picked"]
        if charged(picked[0]):
            return picked, at
    pytest.fail("no click on the molecule picked a charged residue")


def _probe_by_keys(shown: Shown, target: tuple[float, ...]) -> tuple[float, float]:
    # The probe starts at the camera's centre, to hundredths; Shift and an arrow step it 0.1 nm,
    # an arrow alone 0.01 nm. Returns the point placed.
    page = shown.page
    camera = probe(page, shown.map)["camera"]["centre"]
    _focus_map(shown)
    page.keyboard.press("p")
    start = (_hundredths(camera[0]), _hundredths(camera[1]))
    steps = [round((target[k] - start[k]) / 0.01) for k in (0, 1)]
    for count, (plus, minus) in zip(
        steps, (("ArrowRight", "ArrowLeft"), ("ArrowUp", "ArrowDown")), strict=True
    ):
        coarse, fine = divmod(abs(count), 10)
        key = plus if count > 0 else minus
        for _ in range(coarse):
            page.keyboard.press(f"Shift+{key}")
        for _ in range(fine):
            page.keyboard.press(key)
    page.keyboard.press("Enter")
    return (round(start[0] + steps[0] * 0.01, 2), round(start[1] + steps[1] * 0.01, 2))


def _probed_at(shown: Shown, point: tuple[float, float]) -> bool:
    # The page rounds the keyed point to hundredths as JavaScript does, within a last bit of this.
    probes = shown.marks()["probes"]
    return len(probes) == 1 and math.dist((probes[0]["r_nm"], probes[0]["z_nm"]), point) < 1e-9


def test_ver107_f_charge_maps_residues_are_the_charges_and_picks_follow_until_unlinked(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "charge")
    model = shown.model()
    with model.keyed_once():
        charges = model.charges()
        assert charges is not None
        listed = charges.residues()
    keys = [key for key, _, _, _ in listed]
    _wait_rows(shown, keys)
    rows = _cells(page, shown.residues)
    expected = [
        [f"{key} {name}", LOOK.text(float(charge_e), "e"), f"{copies:.0f}"]
        for key, name, charge_e, copies in listed
    ]

    def charged(key: str) -> bool:
        with model.keyed_once():
            return charges.group(key) in keys

    picked, at = _click_a_residue(shown, charged)
    with model.keyed_once():
        clicked = charges.group(picked[0])
        markers = charges.markers(clicked)
    page.wait_for_function(
        '([id, key]) => document.querySelector(`[data-view-id="${id}"] tbody '
        'tr[data-key="${key}"]`)?.dataset.picked !== undefined',
        arg=[shown.residues, clicked],
        timeout=WRITTEN_WAIT_MS,
    )
    marked = [each["key"] for each in _cells(page, shown.residues) if each["picked"]]
    _wait_layers(shown, "layers.includes('residue')")
    ringed = _points(_map_scene(shown), "residue")

    # A point probed by keys on an atom of another charged residue picks what adds most there.
    other = next(key for key in keys if key != clicked)
    placed = _probe_by_keys(shown, charges.markers(other)[0])
    with model.keyed_once():
        at_point = charges.at(*placed)
        assert at_point
        probed = charges.group(at_point[0][0])
    page.wait_for_function(
        '([id, key]) => document.querySelector(`[data-view-id="${id}"] tbody '
        'tr[data-key="${key}"]`)?.dataset.picked !== undefined',
        arg=[shown.residues, probed],
        timeout=WRITTEN_WAIT_MS,
    )
    by_probe = [each["key"] for each in _cells(page, shown.residues) if each["picked"]]

    page.locator(action("charge", "unlink")).click()
    page.locator(action("charge", "link")).wait_for(timeout=WRITTEN_WAIT_MS)
    # Unlinked, the molecule takes no pick; the map keeps its probe, which then picks nothing.
    until(
        lambda: shown.scene()["writes"].get("pick") is None,
        "the molecule's pick unlinked",
        WRITTEN_WAIT_MS,
    )
    before = probe(page, shown.structure)["picked"]
    unlinked_pick = click_residue(page, shown.structure, *at)
    unlinked_rows = [each["key"] for each in _cells(page, shown.residues) if each["picked"]]
    unlinked_molecule = probe(page, shown.structure)["picked"]
    scene_pick = shown.scene()["writes"].get("pick")
    again = _probe_by_keys(shown, charges.markers(clicked)[0])
    until(lambda: _probed_at(shown, again), "the unlinked probe placed", WRITTEN_WAIT_MS)
    quiet(page)
    probed_unlinked = probe(page, shown.structure)["picked"]
    assert [each["key"] for each in rows] == keys
    assert [each["cells"] for each in rows] == expected
    assert marked == [clicked]
    assert ringed == _as_drawn([(r, z) for r, z, _ in markers])
    assert by_probe == [probed]
    assert unlinked_rows == [probed]
    assert unlinked_pick is None
    assert unlinked_molecule == before
    assert scene_pick is None
    assert probed_unlinked == before
    assert shown.errors == []


def _rows_at(charges: Any, found: Any) -> tuple[list[str | None], list[list[str]]]:  # noqa: ANN401
    # The rows *Residues at the probe* holds, from the library's probe, as the workbench says them.
    keys: list[str | None] = [key for key, _, _ in found.rows]
    cells = [
        [
            f"{key} {charges.name(key)}".strip(),
            LOOK.text(density, meso.DENSITY_UNIT),
            "" if share is None else LOOK.text(100.0 * share, "%"),
        ]
        for key, density, share in found.rows
    ]
    if found.others_share:
        keys.append(None)
        cells.append(
            [
                "Others",
                LOOK.text(found.others_e_nm3, meso.DENSITY_UNIT),
                LOOK.text(100.0 * found.others_share, "%"),
            ]
        )
    return keys, cells


def _camera_target_nm(shown: Shown) -> tuple[float, float, float]:
    # Mol* places the structure in angstroms.
    x, y, z = probe(shown.page, shown.structure)["camera"]["target"]
    return x / 10.0, y / 10.0, z / 10.0


def _within_ring(target: tuple[float, float, float], markers: list[tuple[float, ...]]) -> bool:
    # Every copy of a residue lies at its atoms' r and z about the axis, so the sphere about them
    # that Mol* frames is centred within their z and within their largest r of the axis.
    r_nm = [each[0] for each in markers]
    z_nm = [each[1] for each in markers]
    x, y, z = target
    return min(z_nm) <= z <= max(z_nm) and math.hypot(x, y) <= max(r_nm)


def test_ver117_n_a_charge_probe_shows_its_density_and_residues_at_the_probe(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "charge")
    model = shown.model()
    with model.keyed_once():
        charges = model.charges()
        assert charges is not None
        listed = [key for key, _, _, _ in charges.residues()]
    _wait_rows(shown, listed)
    placed = _probe_by_keys(shown, charges.markers(listed[0])[0])
    until(lambda: _probed_at(shown, placed), "the probe placed", WRITTEN_WAIT_MS)
    with model.keyed_once():
        found = charges.probe(*placed, meso.PROBE_LISTED)
    keys, cells = _rows_at(charges, found)
    _wait_rows(shown, keys)  # type: ignore[arg-type]
    words = page.wait_for_function(
        "(id) => document.querySelector(`[data-view-id='${id}'] .np-map-probe text`)"
        "?.textContent || null",
        arg=shown.map,
        timeout=WRITTEN_WAIT_MS,
    ).json_value()
    caption = page.locator(f"[data-view-id='{shown.residues}'] caption").inner_text()
    rows = _cells(page, shown.residues)
    assert (
        words == f"\N{GREEK SMALL LETTER RHO} = {LOOK.text(found.density_e_nm3, meso.DENSITY_UNIT)}"
    )
    assert caption == f"Residues at the probe, {PORE}"
    assert [each["cells"] for each in rows] == cells
    assert shown.errors == []


def test_ver117_n_focus_picked_moves_the_molecules_camera_onto_the_residue_the_probe_picked(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "charge")
    model = shown.model()
    with model.keyed_once():
        charges = model.charges()
        residue_atoms = model.residue_atoms()
        assert charges is not None and residue_atoms is not None
        listed = [key for key, _, _, _ in charges.residues()]
    _wait_rows(shown, listed)
    still(page, shown.structure)
    # The residue lying farthest along the axis from the structure's middle, which the fitted
    # camera faces, so that a camera left where it was cannot pass for one moved onto it.
    with model.keyed_once():
        heights = {key: charges.markers(key)[0][1] for key in listed}
    middle = float(np.median(list(heights.values())))
    target = max(listed, key=lambda key: abs(heights[key] - middle))
    placed = _probe_by_keys(shown, charges.markers(target)[0])
    with model.keyed_once():
        found = charges.probe(*placed, meso.PROBE_LISTED)
        group = meso.group(model, "charge", found.rows[0][0])
        assert group is not None
        markers = residue_atoms.markers(group[0])
    _wait_picked(shown, list(group[1]))
    still(page, shown.structure)
    before = _camera_target_nm(shown)
    page.locator(f"[data-view-id='{shown.structure}'] button[data-tool='focus']").focus()
    page.keyboard.press("Enter")
    page.wait_for_function(
        "([id, before]) => JSON.stringify(window.__nanopnp.probe(id)?.camera?.target)"
        " !== JSON.stringify(before)",
        arg=[shown.structure, [each * 10.0 for each in before]],
        timeout=WRITTEN_WAIT_MS,
    )
    still(page, shown.structure)
    after = _camera_target_nm(shown)
    assert not _within_ring(before, markers)
    assert _within_ring(after, markers)
    assert shown.errors == []


def test_ver107_g_conservation_leads_the_form_with_each_leg_and_figure_as_its_text(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "charge")
    sections = page.locator(form("charge", "section.np-FormSection")).evaluate_all(
        """(each) => each.map((section) => ({
          title: section.querySelector('h3.np-SubHead')?.textContent ?? null,
          build: section.querySelector("button[data-action='build']") !== null}))"""
    )
    legs = page.locator(form("charge", "[data-table='legs'] li.np-TableRow")).evaluate_all(
        """(each) => each.map((row) => [row.querySelector('.np-TableLabel').textContent,
          [...row.querySelectorAll('.np-TableLine')].map((line) => line.textContent)])"""
    )
    figures = page.locator(form("charge", "[data-table='figures'] li.np-TableRow")).evaluate_all(
        """(each) => each.map((row) => [row.querySelector('.np-TableLabel').textContent,
          row.querySelector('.np-TableLine').textContent])"""
    )
    model = shown.model()
    with model.keyed_once():
        view = model.conservation()
    assert view is not None
    expected_legs = [
        [
            leg.name,
            [
                f"{LOOK.text(leg.value, '')} against {LOOK.text(leg.tolerance, '')}: "
                f"{leg.glyph} {leg.word}"
                if leg.value is not None
                else leg.word,
                *([leg.location] if leg.location else []),
            ],
        ]
        for leg in meso.conservation_rows(view)
    ]
    expected_figures = [
        [figure.name, LOOK.text(figure.value, figure.unit)]
        for figure in meso.conservation_figures(view)
    ]
    titled = [each for each in sections if each["title"] is not None]
    footer = page.locator("[data-region='properties'] .np-Footer[data-tool='meso:charge']")
    assert footer.locator("button[data-action='build']").count() == 1
    assert not any(each["build"] for each in sections)
    assert titled[0]["title"] == "Conservation"
    assert sections[0]["title"] == "Conservation"
    assert [name for name, _ in legs] == [leg.name for leg in view.legs]
    assert legs == expected_legs
    assert figures == expected_figures
    assert shown.errors == []


def test_ver107_h_the_scale_opens_on_the_percentile_a_typed_range_sets_it_and_deployed_draws(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "charge")
    model = shown.model()
    with model.keyed_once():
        drawn_map = model.charge_map()
        assert drawn_map is not None
        sizes = np.abs(np.asarray(drawn_map.image.values, dtype=np.float64))
        sizes = sizes[np.isfinite(sizes) & (sizes > 0.0)]
        clip = float(np.percentile(sizes, CLIP_PERCENTILE))
        shown_range = meso.map_range(model, "lattice", None)
        assert shown_range is not None
    _wait_layers(shown, "layers.includes('lattice')")
    (opened,) = probe(page, shown.map)["range"]
    page.evaluate("() => { window.__mesoNotReloaded = true; }")

    _type(page, field("charge", "map.range"), "5")
    span = 5 * shown_range.factor
    page.wait_for_function(
        "([id, high]) => { const range = window.__nanopnp.probe(id)?.range ?? [];"
        " return range.length === 1 && Math.abs(range[0][1] - high) <= 1e-9 * high; }",
        arg=[shown.map, span],
        timeout=WRITTEN_WAIT_MS,
    )
    (typed,) = probe(page, shown.map)["range"]

    page.locator(f"{field('charge', 'look.layer')} button.np-SelectButton").click()
    page.locator("[role='option'][data-key='deployed']").click()
    _wait_layers(shown, "layers.includes('deployed')")
    deployed = _layers(shown)
    # The drawing runs off the queue: its end is said by the pane's status, as a note that changed.
    page.wait_for_function(
        "() => document.querySelector(\"[data-region='properties'] [data-said='notes']\")"
        "?.textContent.includes('The deployed charge is drawn.')",
        timeout=WRITTEN_WAIT_MS,
    )
    still_here = page.evaluate("() => window.__mesoNotReloaded === true")
    canvases = probe(page, shown.map)["canvasCreated"]
    assert LOOK.text(opened[1], "") == LOOK.text(clip, "")
    assert opened[0] == -opened[1]
    assert typed[0] == pytest.approx(-span, rel=1e-9, abs=0.0)
    assert typed[1] == pytest.approx(span, rel=1e-9, abs=0.0)
    assert "deployed" in deployed
    assert "lattice" not in deployed
    assert still_here
    assert canvases == 1
    assert shown.errors == []


def _charge_field(shown: Shown, path: str) -> dict[str, Any]:
    pane = read(shown.page, "meso/pane", {"item": shown.item, "tool": "meso:charge"})
    for section in pane["sections"]:
        for each in section.get("fields", []):
            if each["id"] == path:
                return dict(each)
        for table in section.get("tables", []):
            for line in table.get("rows", []):
                for each in line.get("fields", []):
                    if each["id"] == path:
                        return dict(each)
    raise AssertionError(f"Charge map's form has no field {path}")


def test_ver117_o_reset_shows_on_a_typed_overlay_level_and_resets_it(shown: Shown) -> None:
    page = shown.page
    _show(shown, "charge")
    _press(page, form("charge", "[data-table='volumes'] [data-row='full'] button.np-TableToggle"))
    box = field("charge", "overlay.full")
    page.locator(f"{box} input").wait_for(timeout=WRITTEN_WAIT_MS)
    opened = float(_charge_field(shown, "overlay.full")["value"])
    reset = page.locator(box).get_by_role("button", name=re.compile(r"^Reset "))
    unchanged = reset.count()
    _type(page, box, repr(2.0 * opened))
    reset.wait_for(timeout=WRITTEN_WAIT_MS)
    typed = float(_charge_field(shown, "overlay.full")["value"])
    reset.focus()
    page.keyboard.press("Enter")
    until(
        lambda: _charge_field(shown, "overlay.full").get("changed") is None,
        "the level reset",
        WRITTEN_WAIT_MS,
    )
    reset.wait_for(state="detached", timeout=WRITTEN_WAIT_MS)
    restored = float(_charge_field(shown, "overlay.full")["value"])
    assert unchanged == 0
    # The form shows a level to three figures.
    assert typed == float(f"{2.0 * opened:.3g}")
    assert restored == opened
    assert shown.errors == []


@contextlib.contextmanager
def _drawing_held(shown: Shown, model: MesoModel) -> Iterator[None]:
    # The drawing ends within a second of its start, which would race the press of *Cancel
    # drawing*. Its last step writes the drawing, of over a megabyte, through a partial file
    # beside the drawn one; a pipe of that name stands in its place, which the drawing opens for
    # reading and writing alike and fills, so that it waits at its fourth step until it is ended.
    # A drawing already drawn is put aside, as none would start, and put back on the way out.
    record = model.charge_record()
    assert record is not None
    folder = record / VIEWER_DIRNAME
    drawn_file = folder / CHARGE_ELEMENTS_FILENAME
    kept = drawn_file.with_name(f"{drawn_file.name}.kept")
    partial = drawn_file.with_suffix(".partial.npz")
    made = not folder.is_dir()
    folder.mkdir(exist_ok=True)
    if drawn_file.is_file():
        drawn_file.replace(kept)
    os.mkfifo(partial)
    try:
        yield
    finally:
        # A drawing still waiting is ended by the server, as the press would end it.
        shown.set("charge", action="cancel-drawing")
        partial.unlink(missing_ok=True)
        if kept.is_file():
            kept.replace(drawn_file)
        if made and not any(folder.iterdir()):
            folder.rmdir()


def test_ver117_o_cancel_drawing_stops_the_deployed_drawing_and_returns_to_the_lattice(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "charge")
    _wait_layers(shown, "layers.includes('lattice')")
    notes = form("charge", "[data-note='drawing'] .np-FormNoteLine")
    cancel = page.locator(action("charge", "cancel-drawing"))
    with _drawing_held(shown, shown.model()):
        page.locator(f"{field('charge', 'look.layer')} button.np-SelectButton").click()
        page.locator("[role='option'][data-key='deployed']").click()
        page.wait_for_function(
            "(selector) => document.querySelector(selector)?.textContent.includes('step 4 of 4')",
            arg=notes,
            timeout=WRITTEN_WAIT_MS,
        )
        step = page.locator(notes).inner_text()
        _press(page, action("charge", "cancel-drawing"))
        cancel.wait_for(state="detached", timeout=WRITTEN_WAIT_MS)
        _wait_layers(shown, "layers.includes('lattice')")
        layer = _charge_field(shown, "look.layer")["value"]
        left = page.locator(notes).count()
    assert (
        step
        == "Drawing the deployed charge: step 4 of 4, writing the drawing\N{HORIZONTAL ELLIPSIS}"
    )
    assert layer == "lattice"
    assert left == 0
    assert shown.errors == []


def test_ver117_o_a_typed_isolevel_draws_its_line_in_its_own_colour(shown: Shown) -> None:
    page = shown.page
    _show(shown, "outline")
    level = 0.3
    _type(page, field("outline", ISOLEVEL), str(level))
    until(lambda: shown.value(ISOLEVEL) == level, "typed", WRITTEN_WAIT_MS)
    _wait_layers(shown, "layers.includes('isolevel')")
    # The probe lists a layer once the scene is set; the key is drawn on a later frame.
    page.wait_for_function(
        """(id) => [...(document.querySelector(`[data-view-id='${id}']`)
            ?.querySelectorAll('.np-map-key li') ?? [])]
          .some((each) => each.textContent.trim() === 'Isolevel 0.3')""",
        arg=shown.map,
        timeout=WRITTEN_WAIT_MS,
    )
    model = shown.model()
    with model.keyed_once():
        reduced = reduced_map(model.artefacts()["symmetry"])
    assert reduced is not None
    lines = isolines(reduced.mean, reduced.r_nm, reduced.z_nm, level)
    pairs = [point for line in lines for k in range(len(line) - 1) for point in line[k : k + 2]]
    drawn_pairs = _points(_map_scene(shown), "isolevel")
    shown_layers = probe(page, shown.map)["shown"]
    key = page.evaluate(
        """(id) => { const view = document.querySelector(`[data-view-id='${id}']`);
          const row = [...view.querySelectorAll('.np-map-key li')]
            .find((each) => each.textContent.trim() === 'Isolevel 0.3');
          const line = row?.querySelector('.np-map-key-line');
          const probe = document.createElement('span');
          probe.style.color = 'var(--canvas-plot-isolevel)';
          view.append(probe);
          const token = getComputedStyle(probe).color;
          probe.remove();
          return line ? [getComputedStyle(line).borderTopColor, token] : null; }""",
        shown.map,
    )
    assert drawn_pairs == _as_drawn([(float(r), float(z)) for r, z in pairs])
    assert "isolevel" in shown_layers
    assert key is not None
    assert key[0] == key[1]
    assert shown.errors == []


def _edit(shown: Shown) -> list[tuple[float, float]]:
    page = shown.page
    _show(shown, "outline")
    page.locator(action("outline", "edit")).click()
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.vertices ?? []).length > 0",
        arg=shown.map,
        timeout=WRITTEN_WAIT_MS,
    )
    return shown.loop()


def _drawn_loop(shown: Shown) -> list[tuple[float, float]]:
    found = probe(shown.page, shown.map)["vertices"] or []
    return [(float(r), float(z)) for r, z in found]


def _agree(shown: Shown, loop: list[tuple[float, float]], chosen: int | None) -> None:
    """Wait until the server holds ``loop``, the map draws it and the form shows its vertex."""
    page = shown.page
    until(lambda: shown.loop() == loop, f"the server's loop {loop[:3]}", WRITTEN_WAIT_MS)
    page.wait_for_function(
        "([id, loop]) => JSON.stringify(window.__nanopnp.probe(id)?.vertices)"
        " === JSON.stringify(loop)",
        arg=[shown.map, [list(each) for each in loop]],
        timeout=WRITTEN_WAIT_MS,
    )
    state = f"{len(loop)} vertices, edited, not saved."
    page.wait_for_function(
        "([selector, said]) => (document.querySelector(selector)?.textContent ?? '')"
        ".includes(said)",
        arg=[form("outline", "[data-note='state']"), state],
        timeout=WRITTEN_WAIT_MS,
    )
    if chosen is None:
        page.locator(field("outline", "vertex.r")).wait_for(
            state="detached", timeout=WRITTEN_WAIT_MS
        )
        return
    for axis, value in zip("rz", loop[chosen], strict=True):
        # The form holds the vertex to four places and its box shows it to the field's step.
        until(
            lambda axis=axis, value=value: _pane_value(shown, f"vertex.{axis}") == round(value, 4),
            f"the form's vertex {axis}",
            WRITTEN_WAIT_MS,
        )
        page.wait_for_function(
            "([selector, value]) => Math.abs(Number((document.querySelector(selector)?.value ?? '')"
            ".replace(/\\u2212/g, '-'))"
            " - value) <= 0.005 + 1e-12",
            arg=[f"{field('outline', f'vertex.{axis}')} input", value],
            timeout=WRITTEN_WAIT_MS,
        )


def _pane_value(shown: Shown, path: str) -> object:
    pane = read(shown.page, "meso/pane", {"item": shown.item, "tool": "meso:outline"})
    for section in pane["sections"]:
        for each in section["fields"]:
            if each["id"] == path:
                return each["value"]
    return None


def _press(page: Page, selector: str) -> None:
    page.locator(selector).focus()
    page.keyboard.press("Enter")


def test_ver107_i_an_outlines_vertex_is_chosen_stepped_typed_inserted_and_deleted_by_keys(
    shown: Shown,
) -> None:
    page = shown.page
    start = _edit(shown)
    count = len(start)
    _focus_map(shown)
    page.keyboard.press("]")
    label = f"{field('outline', 'vertex.r')} label"
    page.wait_for_selector(label, timeout=WRITTEN_WAIT_MS)
    chosen_label = page.locator(label).inner_text()
    chosen_server = shown.marks()["vertices"]["chosen"]

    page.keyboard.press("ArrowUp")
    stepped = [(_hundredths(start[0][0]), _hundredths(start[0][1] + 0.01)), *start[1:]]
    _agree(shown, stepped, 0)

    _type(page, field("outline", "vertex.r"), "3.5")
    typed_r = [(3.5, stepped[0][1]), *stepped[1:]]
    _agree(shown, typed_r, 0)
    _type(page, field("outline", "vertex.z"), "-2.2")
    typed = [(3.5, -2.2), *stepped[1:]]
    _agree(shown, typed, 0)

    _focus_map(shown)
    page.keyboard.press("Insert")
    middle = (0.5 * (typed[0][0] + typed[1][0]), 0.5 * (typed[0][1] + typed[1][1]))
    inserted = [typed[0], middle, *typed[1:]]
    _agree(shown, inserted, 1)
    _focus_map(shown)
    page.keyboard.press("Delete")
    _agree(shown, typed, None)

    # Delete leaves no vertex chosen, and the strip's Undo and Redo choose none.
    _press(page, _strip_tool(shown, "undo"))
    _agree(shown, inserted, None)
    _press(page, _strip_tool(shown, "undo"))
    _agree(shown, typed, None)
    _press(page, _strip_tool(shown, "redo"))
    _agree(shown, inserted, None)
    _press(page, _strip_tool(shown, "redo"))
    _agree(shown, typed, None)
    assert chosen_label == f"Vertex 1 of {count}, r"
    assert chosen_server == 0
    assert len(inserted) == count + 1
    assert shown.errors == []


def _strip_tool(shown: Shown, id: str) -> str:
    return f"[data-view-id='{shown.map}'] .np-views-strip button[data-tool='marks:{id}']"


def _selected(shown: Shown) -> list[int]:
    found: list[int] = shown.marks()["vertices"]["selected"]
    return found


def _until_selected(shown: Shown, wanted: list[int]) -> None:
    until(lambda: _selected(shown) == wanted, f"the selection {wanted}", WRITTEN_WAIT_MS)
    shown.page.wait_for_function(
        "([id, wanted]) => JSON.stringify(window.__nanopnp.probe(id)?.selected)"
        " === JSON.stringify(wanted)",
        arg=[shown.map, wanted],
        timeout=WRITTEN_WAIT_MS,
    )


def _until_loop(shown: Shown, loop: list[tuple[float, float]]) -> None:
    """Wait until the server holds ``loop`` within 10^-12 nm and the map draws the server's."""

    def near() -> bool:
        held = shown.loop()
        return len(held) == len(loop) and np.allclose(held, loop, rtol=0.0, atol=1e-12)

    until(near, f"the server's loop {loop[:3]}", WRITTEN_WAIT_MS)
    shown.page.wait_for_function(
        "([id, loop]) => JSON.stringify(window.__nanopnp.probe(id)?.vertices)"
        " === JSON.stringify(loop)",
        arg=[shown.map, [list(each) for each in shown.loop()]],
        timeout=WRITTEN_WAIT_MS,
    )


def _settled_map(shown: Shown) -> dict[str, Any]:
    # A press aimed at a vertex lands only on a map whose camera and plot have stopped moving.
    shown.page.wait_for_function(
        """(id) => new Promise((resolve) => {
          const key = () => {
            const p = window.__nanopnp.probe(id);
            return JSON.stringify([p.camera, p.plot, p.vertices]);
          };
          let last = key();
          let held = 0;
          const tick = () => {
            const now = key();
            held = now === last ? held + 1 : 0;
            last = now;
            if (held >= 5) resolve(true);
            else requestAnimationFrame(tick);
          };
          requestAnimationFrame(tick);
        })""",
        arg=shown.map,
        timeout=WRITTEN_WAIT_MS,
    )
    return probe(shown.page, shown.map)


def _pixel(found: dict[str, Any], r: float, z: float) -> tuple[float, float]:
    camera, plot = found["camera"], found["plot"]
    (centre_r, centre_z), scale = camera["centre"], camera["scale"]
    return (
        plot["left"] + plot["width"] / 2 + (r - centre_r) * scale,
        plot["top"] + plot["height"] / 2 - (z - centre_z) * scale,
    )


def _plane(found: dict[str, Any], x: float, y: float) -> tuple[float, float]:
    camera, plot = found["camera"], found["plot"]
    (centre_r, centre_z), scale = camera["centre"], camera["scale"]
    return (
        centre_r + (x - plot["left"] - plot["width"] / 2) / scale,
        centre_z - (y - plot["top"] - plot["height"] / 2) / scale,
    )


def test_ver117_k_shift_click_and_shift_drag_select_and_ctrl_z_on_the_map_undoes_a_step(
    shown: Shown,
) -> None:
    # A Shift press that moved a vertex or panned, or a chord the map kept from the page, would
    # leave the selection unmade and the step not undone.
    page = shown.page
    start = _edit(shown)
    count = len(start)
    found = _settled_map(shown)
    page.mouse.click(*_pixel(found, *start[0]))
    _until_selected(shown, [0])
    # The click focuses the map and its readout says the vertex chosen, which can wrap and move
    # the plot: each press is aimed by the map as it stands after the one before.
    found = _settled_map(shown)
    page.keyboard.down("Shift")
    page.mouse.click(*_pixel(found, *start[3]))
    page.keyboard.up("Shift")
    _until_selected(shown, [0, 1, 2, 3])
    spanned = shown.loop()

    found = _settled_map(shown)
    plot = found["plot"]
    corners = [
        (plot["left"] + 4, plot["top"] + 4),
        (plot["left"] + plot["width"] - 4, plot["top"] + plot["height"] / 2),
    ]
    (r0, z0), (r1, z1) = (_plane(found, *corner) for corner in corners)
    boxed = [
        k
        for k, (r, z) in enumerate(start)
        if min(r0, r1) <= r <= max(r0, r1) and min(z0, z1) <= z <= max(z0, z1)
    ]
    page.keyboard.down("Shift")
    page.mouse.move(*corners[0])
    page.mouse.down()
    for k in range(1, 11):
        page.mouse.move(
            corners[0][0] + (corners[1][0] - corners[0][0]) * k / 10,
            corners[0][1] + (corners[1][1] - corners[0][1]) * k / 10,
        )
    page.mouse.up()
    page.keyboard.up("Shift")
    _until_selected(shown, boxed)
    boxed_loop = shown.loop()

    _focus_map(shown)
    page.keyboard.press("Escape")
    _until_selected(shown, [])
    page.keyboard.press("]")
    _until_selected(shown, [0])
    page.keyboard.press("ArrowUp")
    stepped = [(_hundredths(start[0][0]), _hundredths(start[0][1] + 0.01)), *start[1:]]
    _until_loop(shown, stepped)
    _focus_map(shown)
    page.keyboard.press("Control+z")
    _until_loop(shown, start)
    _focus_map(shown)
    page.keyboard.press("Control+Shift+z")
    _until_loop(shown, stepped)
    assert count > 8
    assert spanned == start
    assert 0 < len(boxed) < count
    assert boxed_loop == start
    assert shown.errors == []


def test_ver117_k_move_puts_the_chosen_vertex_at_a_click_and_an_empty_click_lets_it_go(
    shown: Shown,
) -> None:
    # Under *Move*, a click that panned or chose nothing would leave the vertex where it stood;
    # with no mode pressed, a click on empty canvas that moved the vertex would move it unasked.
    page = shown.page
    start = _edit(shown)
    _focus_map(shown)
    page.keyboard.press("]")
    _until_selected(shown, [0])
    page.keyboard.press("m")
    # A vertex chosen is brought into view, which may move the camera.
    found = _settled_map(shown)
    plot = found["plot"]
    aimed = (plot["left"] + 6, plot["top"] + 6)
    page.mouse.click(*aimed)
    until(lambda: shown.loop()[0] != start[0], "the chosen vertex moved", WRITTEN_WAIT_MS)
    moved = shown.loop()
    r_nm, z_nm = _plane(found, *aimed)
    page.mouse.click(plot["left"] + plot["width"] - 6, plot["top"] + 6)
    _until_selected(shown, [])
    quiet(page)
    kept = shown.loop()
    assert moved[0] == (_hundredths(r_nm), _hundredths(z_nm))
    assert moved[1:] == start[1:]
    assert kept == moved
    assert shown.errors == []


def test_ver117_k_each_reshaping_tool_of_the_strip_acts_on_the_selection_and_undoes(
    shown: Shown,
) -> None:
    # A tool that acted on the chosen vertex alone, or on every vertex, would leave the run's other
    # vertices where they stood, or move the rest of the loop.
    page = shown.page
    start = _edit(shown)
    _focus_map(shown)
    page.keyboard.press("]")
    page.keyboard.press("Shift+BracketRight")
    page.keyboard.press("Shift+BracketRight")
    _until_selected(shown, [0, 1, 2])
    run = [0, 1, 2]
    loop = np.asarray(start)
    model = shown.model()
    with model.keyed_once():
        lines = meso.isolevel_lines(model)
    assert not isinstance(lines, str)
    snapped = loop.copy()
    snapped[run] = snap_to_lines(loop[run], lines)
    expected = {
        "align-r": [(start[0][0], z) if k in run else (r, z) for k, (r, z) in enumerate(start)],
        "align-z": [(r, start[0][1]) if k in run else (r, z) for k, (r, z) in enumerate(start)],
        "smooth": [tuple(each) for each in smooth_vertices(loop, run).tolist()],
        "snap": [tuple(each) for each in snapped.tolist()],
    }
    acted: dict[str, list[tuple[float, float]]] = {}
    for id, wanted in expected.items():
        _press(page, _strip_tool(shown, id))
        _until_loop(shown, wanted)
        acted[id] = shown.loop()
        _press(page, _strip_tool(shown, "undo"))
        _until_loop(shown, start)
        _until_selected(shown, run)
    _press(page, _strip_tool(shown, "redo"))
    _until_loop(shown, expected["snap"])
    redone = shown.loop()
    for id, wanted in expected.items():
        assert np.allclose(acted[id], wanted, rtol=0.0, atol=1e-12), id
    assert np.allclose(redone, expected["snap"], rtol=0.0, atol=1e-12)
    assert shown.errors == []


def test_ver117_k_insert_delete_paste_and_select_all_on_the_strip_act_on_the_selection(
    shown: Shown,
) -> None:
    # A tool that changed the count and left an index naming another vertex selected, or a paste
    # that replaced the whole loop for a run, would edit vertices the user did not select.
    page = shown.page
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    start = _edit(shown)
    count = len(start)
    _focus_map(shown)
    page.keyboard.press("]")
    _until_selected(shown, [0])
    _press(page, _strip_tool(shown, "insert"))
    middle = (0.5 * (start[0][0] + start[1][0]), 0.5 * (start[0][1] + start[1][1]))
    _until_loop(shown, [start[0], middle, *start[1:]])
    _until_selected(shown, [1])
    _press(page, _strip_tool(shown, "undo"))
    _until_loop(shown, start)

    # Escape lets the chosen vertex go, so that ] chooses the first again.
    _focus_map(shown)
    page.keyboard.press("Escape")
    _until_selected(shown, [])
    page.keyboard.press("]")
    page.keyboard.press("Shift+BracketRight")
    page.keyboard.press("Shift+BracketRight")
    _until_selected(shown, [0, 1, 2])
    _press(page, _strip_tool(shown, "delete"))
    _until_loop(shown, start[3:])
    _press(page, _strip_tool(shown, "undo"))
    _until_loop(shown, start)

    _focus_map(shown)
    page.keyboard.press("Escape")
    _until_selected(shown, [])
    page.keyboard.press("]")
    page.keyboard.press("Shift+BracketRight")
    _until_selected(shown, [0, 1])
    rows = [(round(r + 0.01, 6), round(z, 6)) for r, z in start[:2]]
    text = "".join(f"{r:.6f}\t{z:.6f}\n" for r, z in rows)
    page.evaluate("(text) => navigator.clipboard.writeText(text)", text)
    _press(page, _strip_tool(shown, "paste"))
    _until_loop(shown, [*rows, *start[2:]])
    _until_selected(shown, [0, 1])
    _press(page, _strip_tool(shown, "undo"))
    _until_loop(shown, start)

    _press(page, _strip_tool(shown, "select-all"))
    _until_selected(shown, list(range(count)))
    assert shown.errors == []


def _vertices_view(shown: Shown) -> str:
    subject = {
        "item": shown.item,
        "model": PORE,
        "source": "meso/vertices",
        "title": f"Vertices, {PORE}",
    }
    query = "&".join(
        f"{key}={urllib.parse.quote(value, safe='')}" for key, value in sorted(subject.items())
    )
    return f"views:table?{query}"


def test_ver117_l_vertices_lists_the_loop_takes_a_typed_r_and_its_copy_pastes_back(
    shown: Shown,
) -> None:
    # Cells that were the workbench's text of a number, or a paste that read them as other
    # places, would bring the loop back moved.
    page = shown.page
    page.context.grant_permissions(["clipboard-read", "clipboard-write"])
    start = _edit(shown)
    view = _vertices_view(shown)
    panel = f"[data-view-id='{view}']"
    page.wait_for_function(
        "([selector, count]) => document.querySelectorAll(selector).length === count",
        arg=[f"{panel} tbody tr[data-key]", len(start)],
        timeout=WRITTEN_WAIT_MS,
    )
    rows = _cells(page, view)
    # *Vertices* opens as a tab behind *Residues*, which stays in front.
    behind = page.locator(f"{panel} tbody").is_visible()
    beside = (
        page.locator(
            ".lm-DockPanel-tabBar", has=page.locator(f".lm-TabBar-tab[title='Residues, {PORE}']")
        )
        .locator(".lm-TabBar-tab")
        .evaluate_all("(tabs) => tabs.map((tab) => tab.title)")
    )
    page.locator(f".lm-TabBar-tab[title='Vertices, {PORE}']").click()
    _type(page, f"{panel} tbody tr[data-key='3'] td:has(input[data-field='r'])", "3.25")
    typed = [*start[:3], (3.25, start[3][1]), *start[4:]]
    _until_loop(shown, typed)
    page.wait_for_function(
        "(selector) => document.querySelector(selector)?.value === '3.250000'",
        arg=f"{panel} tbody tr[data-key='3'] input[data-field='r']",
        timeout=WRITTEN_WAIT_MS,
    )

    page.evaluate("() => navigator.clipboard.writeText('')")
    page.locator(f"{panel} .np-views-strip button[data-tool='copy-csv']").click()
    clipboard = "() => navigator.clipboard.readText()"
    until(lambda: page.evaluate(clipboard) != "", "the rows on the clipboard", WRITTEN_WAIT_MS)
    copied: str = page.evaluate(clipboard)
    # The loop moved, and nothing selected, the copy pasted puts the whole loop back.
    _type(page, f"{panel} tbody tr[data-key='0'] td:has(input[data-field='z'])", "-3")
    _until_loop(shown, [(typed[0][0], -3.0), *typed[1:]])
    _focus_map(shown)
    page.keyboard.press("Escape")
    _until_selected(shown, [])
    page.locator(f"{panel} .np-views-table-body").focus()
    page.keyboard.press("Control+v")
    until(
        lambda: np.allclose(shown.loop(), typed, rtol=0.0, atol=5e-7),
        "the pasted loop",
        WRITTEN_WAIT_MS,
    )
    _until_selected(shown, list(range(len(start))))
    assert not behind
    assert beside == [f"Residues, {PORE}", f"Vertices, {PORE}"]
    assert [each["key"] for each in rows] == [str(k) for k in range(len(start))]
    assert [each["cells"][0] for each in rows] == [str(k + 1) for k in range(len(start))]
    assert copied.splitlines()[0] == "Vertex,r (nm),z (nm)"
    assert np.allclose(shown.loop(), typed, rtol=0.0, atol=5e-7)
    assert shown.errors == []


def test_ver117_m_zoom_to_constriction_fits_the_servers_window_and_squares_follow_the_edges(
    shown: Shown,
) -> None:
    # A place fitted by the page's own window, or a square of fixed size, would frame another part
    # of the pore or crowd the vertices of a long loop.
    page = shown.page
    _edit(shown)
    head = page.evaluate(GRID_ARRAYS, PORE)["head"]
    (constriction,) = [each for each in head["places"] if each["label"] == "Constriction"]
    page.locator(f"[data-view-id='{shown.map}'] select[data-places]").select_option(
        label="Constriction"
    )
    r0, r1, z0, z1 = constriction["window_nm"]
    page.wait_for_function(
        "(id) => window.__nanopnp.probe(id)?.readout === 'Zoomed to Constriction.'",
        arg=shown.map,
        timeout=WRITTEN_WAIT_MS,
    )
    found = _settled_map(shown)
    plot, camera = found["plot"], found["camera"]
    # The plot's box is read to 1/64 px: the camera fits the window within half a pixel.
    pixel = 0.5 / camera["scale"]
    scale = min(plot["width"] / (r1 - r0), plot["height"] / (z1 - z0))
    centre_r = r0 + plot["width"] / (2 * camera["scale"]) if r0 >= 0 else (r0 + r1) / 2
    points = found["vertices"]
    edges = [
        math.hypot(b[0] - a[0], b[1] - a[1]) * camera["scale"]
        for a, b in zip(points, [*points[1:], points[0]], strict=True)
    ]
    half = min(5.0, max(2.0, 0.35 * float(np.median(edges))))
    drawn_half = page.locator(f"[data-view-id='{shown.map}'] rect[data-vertex]").first.evaluate(
        "(square) => Number(square.getAttribute('width')) / 2"
    )
    assert camera["scale"] == pytest.approx(scale, rel=1e-3)
    assert camera["centre"][0] == pytest.approx(centre_r, abs=pixel)
    assert camera["centre"][1] == pytest.approx((z0 + z1) / 2, abs=pixel)
    assert found["vertexHalf"] == pytest.approx(half, rel=1e-12)
    assert drawn_half == pytest.approx(half, rel=1e-9)
    assert shown.errors == []


def _assessed(shown: Shown, loop: list[tuple[float, float]]) -> Any:  # noqa: ANN401
    # The third route: the library's own measure of the loop, apart from the server's process.
    model = shown.model()
    case = model.case()
    assert case is not None
    with tempfile.TemporaryDirectory() as folder:
        written = Path(folder) / f"{PORE}.case.yaml"
        written.write_text(case.dumps(), encoding="utf-8")
        return assess(
            AssessRequest(
                case=str(written),
                store=str(shown.root / STORE_FOLDER),
                vertices=tuple(loop),
            )
        )


def test_ver107_j_an_edit_on_the_axis_measured_lists_each_failed_check_marked_and_moved_residues(
    shown: Shown,
) -> None:
    page = shown.page
    start = _edit(shown)
    _focus_map(shown)
    # The last vertex, chosen by [, stands on the pore's outer side: moved to the axis, the edit
    # puts residues out of the protein.
    page.keyboard.press("[")
    page.wait_for_selector(field("outline", "vertex.r"), timeout=WRITTEN_WAIT_MS)
    _type(page, field("outline", "vertex.r"), str(AXIS_R_NM))
    last = len(start) - 1
    moved_loop = [*start[:last], (AXIS_R_NM, start[last][1])]
    _agree(shown, moved_loop, last)
    page.locator(action("outline", "measure")).click()
    page.wait_for_function(
        "(selector) => document.querySelector(selector)?.dataset.tone === 'error'",
        arg=form("outline", "[data-note='measure']"),
        timeout=BUILD_WAIT_MS,
    )
    note = page.locator(form("outline", "[data-note='measure']"))
    title = note.locator(".np-FormNoteTitle").inner_text()
    said_selector = "[data-region='properties'] [data-said='notes']"
    page.wait_for_function(
        "(selector) => document.querySelector(selector)?.textContent.includes('failed check')",
        arg=said_selector,
        timeout=WRITTEN_WAIT_MS,
    )
    status = page.locator(said_selector).text_content()
    # The footer shows a verdict's first two lines and folds the rest under *Details* (WB-103).
    if note.locator("details").count() > 0:
        note.locator("details > summary").click()
    lines = note.locator(".np-FormNoteLine").all_inner_texts()
    answer = _assessed(shown, moved_loop)
    worded = [said(failure.refusal(), LOOK.text) for failure in answer.failures]
    assert all(each is not None for each in worded)
    numbers = [dict(failure.numbers) for failure in answer.failures]
    places = [(each.get("r_nm", 0.0), each["z_nm"]) for each in numbers if "z_nm" in each]
    _wait_layers(shown, "layers.includes('failed')")
    scene = _map_scene(shown)
    marked = _points(scene, "failed")
    (names,) = [layer for layer in scene["layers"] if layer["id"] == "failed-names"]

    model = shown.model()
    with model.keyed_once():
        atoms = model.residue_atoms()
        outline = model.outline()
        assert atoms is not None and outline is not None
        moved = atoms.moved(
            np.asarray(ProfileEditor.from_profile(outline).vertices), np.asarray(moved_loop)
        )
    moved_keys = [
        key
        for counted in (moved.out, moved.in_)
        for key, _ in sorted(counted.items(), key=lambda row: -row[1].atoms)
    ]
    _wait_rows(shown, moved_keys)
    count = len(answer.failures)
    assert count >= 1
    assert title.endswith(f"{count} failed check{'s' if count != 1 else ''}")
    first = worded[0]
    assert first is not None
    first_line = f"{first.title}: {first.lines[0]}" if first.lines else first.title
    assert status is not None
    assert f"Error: {count} failed check" in status
    assert first_line.replace("$", "") in status
    assert lines == [
        *[
            f"{each.title}: {each.lines[0]}" if each.lines else each.title
            for each in worded
            if each is not None
        ],
        "Move the outline at the mark.",
    ]
    assert marked == _as_drawn(places)
    assert [label["text"] for label in names["labels"]] == [
        each.title for each in worded if each is not None
    ]
    assert moved_keys
    assert shown.errors == []


def test_ver107_k_discard_acts_at_once_ctrl_z_brings_the_edit_back_and_saved_it_is_a_model(
    shown: Shown,
) -> None:
    page = shown.page
    start = _edit(shown)
    page.locator(action("outline", "discard")).click()
    page.locator(action("outline", "edit")).wait_for(timeout=WRITTEN_WAIT_MS)
    asked = page.get_by_role("alertdialog").count()
    dropped = shown.marks()["vertices"]
    page.evaluate("() => document.activeElement?.blur()")
    page.keyboard.press("Control+z")
    until(lambda: shown.loop() == start, "the discarded edit brought back", WRITTEN_WAIT_MS)
    page.locator(action("outline", "discard")).wait_for(timeout=WRITTEN_WAIT_MS)

    _focus_map(shown)
    page.keyboard.press("]")
    page.wait_for_selector(field("outline", "vertex.r"), timeout=WRITTEN_WAIT_MS)
    # The bottom vertex moved down, away from its neighbours, leaves a loop that loads.
    lowered = round(start[0][1] - 0.05, 2)
    _type(page, field("outline", "vertex.z"), str(lowered))
    edited = [(start[0][0], lowered), *start[1:]]
    _agree(shown, edited, 0)
    name = f"{PORE}-saved"
    _type(page, field("outline", "edit.name"), name)
    page.wait_for_function(
        "([selector, name]) => document.querySelector(selector)?.value === name",
        arg=[f"{field('outline', 'edit.name')} input", name],
        timeout=WRITTEN_WAIT_MS,
    )
    page.locator(action("outline", "save")).click()
    page.wait_for_function(
        "(item) => window.__nanopnp.state().selection === item",
        arg=f"continuum/{name}",
        timeout=WRITTEN_WAIT_MS,
    )
    saved = shown.model(name)
    with saved.keyed_once():
        profile = saved.profile()
        outline = saved.outline()
    assert outline is not None
    held = list(ProfileEditor.from_profile(outline).vertices)
    assert asked == 0
    assert dropped is None
    assert profile is not None
    assert held == edited
    assert shown.errors == []


def _built_to(shown: Shown, upto: str) -> ContourGateError:
    # The third route: the library's own walk of the model's file, apart from the server.
    project = shown.project()
    session = project.session()
    session.write = False
    with pytest.raises(ContourGateError) as raised:
        session.run(project.models.build_case("continuum", PORE), upto=upto)
    return raised.value


def _build(shown: Shown, tool: str) -> None:
    page = shown.page
    button = page.locator(action(tool, "build"))
    button.wait_for(timeout=WRITTEN_WAIT_MS)
    button.click()


def test_ver107_l_a_blocked_outline_is_said_in_the_workbenchs_words_linked_and_marked(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "outline")
    _type(page, field("outline", ISOLEVEL), str(ABOVE_THE_MAP))
    until(lambda: shown.value(ISOLEVEL) == ABOVE_THE_MAP, "typed", WRITTEN_WAIT_MS)
    _build(shown, "outline")
    row_state(page, shown.item, "outline", "blocked", BUILD_WAIT_MS)
    above = _built_to(shown, "contour")
    note = form("outline", "[data-note='refusal']")
    page.wait_for_selector(note, timeout=WRITTEN_WAIT_MS)
    title = page.locator(f"{note} .np-FormNoteTitle").inner_text()
    words = page.locator(note).inner_text()
    page.locator(f"{note} details summary").click()
    detail = page.locator(f"{note} details p").inner_text()
    page.locator(f"{note} [data-field-link='{ISOLEVEL}']").click()
    page.wait_for_function(f"() => ({FOCUSED})() === '{ISOLEVEL}'", timeout=WRITTEN_WAIT_MS)
    numbers = dict(above.numbers)

    _type(page, field("outline", ISOLEVEL), str(INSIDE_THE_PROBE))
    until(lambda: shown.value(ISOLEVEL) == INSIDE_THE_PROBE, "typed", WRITTEN_WAIT_MS)
    _build(shown, "outline")
    page.wait_for_function(
        "([selector, said]) => (document.querySelector(selector)?.textContent ?? '')"
        ".includes(said)",
        arg=[f"{note} .np-FormNoteTitle", "The outline cuts into the atoms"],
        timeout=BUILD_WAIT_MS,
    )
    inside = _built_to(shown, "contour")
    inside_title = page.locator(f"{note} .np-FormNoteTitle").inner_text()
    inside_words = page.locator(note).inner_text()
    inside_numbers = dict(inside.numbers)
    _wait_layers(shown, "layers.includes('failed')")
    scene = _map_scene(shown)
    marked = _points(scene, "failed")
    (names,) = [layer for layer in scene["layers"] if layer["id"] == "failed-names"]
    assert above.criterion == "loop topology"
    assert title.endswith("Nothing of the map reaches the isolevel")
    assert LOOK.text(float(numbers["isolevel"]), "") in words
    assert LOOK.text(float(numbers["largest"]), "") in words
    assert detail == str(above).replace(f"{shown.root}/", "")
    assert inside.criterion == "radius profile"
    assert inside_title.endswith("The outline cuts into the atoms")
    for name in ("inside_nm", "probe_nm", "h_c_nm", "r_nm", "z_nm"):
        assert LOOK.text(float(inside_numbers[name]), "nm") in inside_words, name
    assert marked == _as_drawn([(inside_numbers["r_nm"], inside_numbers["z_nm"])])
    assert [label["text"] for label in names["labels"]] == ["The outline cuts into the atoms"]
    assert shown.errors == []


def test_ver107_m_a_typed_density_value_unbuilds_the_rows_and_build_charge_map_builds_them(
    shown: Shown,
) -> None:
    page = shown.page
    _show(shown, "density")
    _type(page, field("density", SHARPNESS), str(SHARPER))
    until(lambda: shown.value(SHARPNESS) == SHARPER, "typed", WRITTEN_WAIT_MS)
    for tool in TOOLS:
        row_state(page, shown.item, tool, "empty", WRITTEN_WAIT_MS)
    titles = [page.locator(row(shown.item, tool)).get_attribute("title") for tool in TOOLS]
    select_tool(page, shown.item, "charge")
    _build(shown, "charge")
    row_state(page, shown.item, "charge", "building", WRITTEN_WAIT_MS)
    loads = probe(page, shown.structure)["loads"]
    refused_while = page.locator(VIEW_REFUSAL).count()
    picks_while = measure(page, shown.structure, "front")["picks"]
    for tool in TOOLS:
        row_state(page, shown.item, tool, "built", BUILD_WAIT_MS)
    statuses = [each["status"] for each in shown.entries("charge")]
    assert titles == ["Density: not built", "Outline: not built", "Charge map: not built"]
    assert loads >= 1
    assert refused_while == 0
    assert picks_while >= 1
    assert statuses[-1] == "done"
    assert shown.errors == []


def test_ver107_n_a_supplied_outlines_rows_show_no_state_held_and_edit_opens_its_loop(
    charged_tube: Served, page: Page
) -> None:
    page, errors, _ = _open(page, charged_tube)
    item = show_meso(page)
    root = Path(read(page, "frame/project")["root"])
    name = item.removeprefix("continuum/")
    titles = {}
    held: dict[str, list[object]] = {}
    for tool in ("density", "outline"):
        row_state(page, item, tool, "none")
        titles[tool] = page.locator(row(item, tool)).get_attribute("title")
        pane = read(page, "meso/pane", {"item": item, "tool": f"meso:{tool}"})
        held[tool] = [
            each["held"]
            for section in pane["sections"]
            for each in section["fields"]
            if not each["id"].startswith(("look.", "point.")) and each["id"] != "built-over"
        ]
    row_state(page, item, "charge", "built")
    select_tool(page, item, "outline")
    _, mapped, _ = view_ids(item)
    drawn(page, mapped)
    page.locator(action("outline", "edit")).click()
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.vertices ?? []).length > 0",
        arg=mapped,
        timeout=WRITTEN_WAIT_MS,
    )
    loop = [(float(r), float(z)) for r, z in probe(page, mapped)["vertices"]]
    write(
        page,
        "set",
        {"root": str(root), "item": item, "tool": "meso:outline", "action": "discard"},
    )
    model = MesoModel(Project.open(root), name)
    with model.keyed_once():
        outline = model.outline()
    assert outline is not None
    supplied = [(float(r), float(z)) for r, z in ProfileEditor.from_profile(outline).vertices]
    for tool in ("density", "outline"):
        assert titles[tool] is not None and len(titles[tool].split(": ", 1)[1]) > 0, titles
        assert held[tool] and all(each for each in held[tool]), (tool, held[tool])
    assert len(loop) == 4
    assert loop == supplied
    assert errors == []


def test_meso_the_value_under_the_pointer_is_the_density_maps_own_and_none_outside_it(
    shown: Shown, pore_served: Served
) -> None:
    # A value read from another picture than the map's, its axes swapped or a quad off by one,
    # says a number the map does not draw under the pointer.
    _show(shown, "density")
    found = shown.page.evaluate(GRID_ARRAYS, PORE)
    assert found["head"]["values"] == "meso/value"
    r, z = found["density.r"], found["density.z"]
    values = np.asarray(found["density.values"], dtype=np.float64).reshape(len(z) - 1, len(r) - 1)
    k, i = np.unravel_index(int(np.nanargmax(values)), values.shape)
    centre = (0.5 * (r[i] + r[i + 1]), 0.5 * (z[k] + z[k + 1]))

    def value(r_nm: float, z_nm: float) -> dict[str, Any]:
        query = urllib.parse.urlencode({"model": PORE, "r_nm": r_nm, "z_nm": z_nm})
        answer: dict[str, Any] = _asked(pore_served, f"api/read/meso/value?{query}")["value"]
        return answer

    inside = value(*centre)
    (bar,) = found["head"]["bars"].values()
    assert math.isclose(inside["value"], float(values[k, i]), rel_tol=1e-6)
    assert inside["text"].startswith(bar["quantity"])
    assert value(r[-1] + 10.0, centre[1]) == {"value": None, "text": "No value here."}


def _representations(page: Page, view: str, count: int) -> None:
    page.wait_for_function(
        "([id, n]) => { const p = window.__nanopnp.probe(id);"
        " return p?.representations === n && !p.busy; }",
        arg=[view, count],
        timeout=WRITTEN_WAIT_MS,
    )


def test_ver116_r_a_layer_set_in_molecular_is_drawn_by_mesos_structure(shown: Shown) -> None:
    # Meso draws its molecular model's list: a layer Molecular adds is drawn here too, on the
    # topic both suites' molecules read again on (RUL-8.14-4).
    page = shown.page
    _show(shown, "density")
    _representations(page, shown.structure, 1)
    molecular = shown.model().molecular()
    assert molecular is not None
    item = f"molecular/{molecular}"
    try:
        for body in (
            {"action": "add-layer"},
            {"field": "layers.1.draws", "value": "all"},
        ):
            status = page.evaluate(
                """async (body) => (await fetch('api/write/molecular/set', {
                  method: 'POST', headers: {'content-type': 'application/json'},
                  body: JSON.stringify(body)})).status""",
                {"root": str(shown.root), "item": item, "tool": "molecular:view", **body},
            )
            assert status == 200, body
        _representations(page, shown.structure, 2)
        listed = len(shown.project().models.layers(molecular))
    finally:
        shown.set("density", action="reset-layers")
    _representations(page, shown.structure, 1)
    assert listed == 2
    assert shown.errors == []
