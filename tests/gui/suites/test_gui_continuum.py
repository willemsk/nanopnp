"""VER-105: Continuum builds a region and a mesh through served tools, each value the library's."""

from __future__ import annotations

import math
from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

import numpy as np
import pytest
import yaml
from playwright.sync_api import expect

from nanopnp.api.project import Project
from nanopnp.gui.web.continuum import DOMAIN_FIELDS, ContinuumModel
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.plane import mesh_worst, parse_band
from nanopnp.gui.workbench.suites.continuum import GROUPS
from nanopnp.mesh.quality import in_band, quality_histogram
from nanopnp.plot.data import mesh_of, region_drawing, region_faces
from tests.gui.gui_continuum import (
    BUILD_WAIT_MS,
    TOOLS,
    choose,
    drawn,
    field,
    form,
    pixel,
    probe,
    root,
    row,
    row_state,
    select_tool,
    served,
    show_continuum,
    state,
    until,
    view_ids,
    write,
)
from tests.gui.gui_physics import SELECTED_ROWS, WRITTEN_WAIT_MS
from tests.gui.gui_server import quiet, reset
from tests.gui.gui_views import execute, read

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

THICKNESS = "geometry.membrane.thickness_nm"
CENTRE = "geometry.membrane.centre_z_nm"
RESERVOIR = "geometry.reservoir.radius_nm"
ARC = "numerics.mesh.sizes.arc_nm"
VIEW_REFUSAL = ".np-ViewRefusal:not([hidden])"
QUALITY_RTOL = 1e-12
"""VER-105 (g): a probe's qualities against the stored mesh's, relative."""


@pytest.fixture(scope="module")
def charged_tube(servers: Servers) -> Served:
    return served(servers, "charged-tube", own="continuum")


@pytest.fixture(scope="module")
def uncharged(servers: Servers) -> Served:
    return served(servers, "uncharged", own="continuum")


@pytest.fixture(scope="module")
def refused(servers: Servers) -> Served:
    return served(servers, "refused", own="continuum")


NAMES_IN = """(id) => {
  const view = [...document.querySelectorAll('[data-view-id]')]
    .find((n) => n.dataset.viewId === id);
  const box = (e) => { const { left, right, top, bottom } = e.getBoundingClientRect();
    return [left, top, right, bottom]; };
  return {
    frame: box(view.querySelector('.np-map-frame')),
    names: [...view.querySelectorAll('.np-map-label')].map((e) => [e.textContent, box(e)]),
    leaders: [...view.querySelectorAll('.np-map-leader')].map(box),
  };
}"""
"""A map's frame, its domains' names and their leaders, each box in the page's pixels."""


class Shown:
    def __init__(self, page: Page, errors: list[str], asked: list[str]) -> None:
        self.page = page
        self.errors = errors
        self.asked = asked
        self.item = show_continuum(page)
        self.name = self.item.removeprefix("continuum/")
        self.root = root(page)
        self.file = Project.open(self.root).path("continuum", self.name)

    def view(self, tool: str, k: int = 0) -> str:
        return view_ids(tool, self.item)[k]

    def body(self) -> dict[str, Any]:
        loaded = yaml.safe_load(self.file.read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
        return loaded

    def value(self, path: str) -> object:
        held: object = self.body()
        for part in path.split("."):
            if not isinstance(held, dict):
                return None
            held = held.get(part)
        return held

    def model(self) -> ContinuumModel:
        return ContinuumModel(Project.open(self.root), self.name)

    def write(self, name: str, **body: object) -> None:
        status = write(self.page, name, {"root": str(self.root), **body})
        assert status == 200, (name, body, status)

    def states(self) -> dict[str, str]:
        found = read(self.page, "continuum/states", {"item": self.item})
        return {tool.removeprefix("continuum:"): each["state"] for tool, each in found.items()}

    def entries(self, stage: str) -> list[dict[str, Any]]:
        label = f"{self.name} to {stage}"
        return [
            each for each in read(self.page, "frame/queue")["entries"] if each["label"] == label
        ]


def _open(page: Page, found: Served) -> tuple[Page, list[str], list[str]]:
    # The module's servers outlive each test: the project's files, its saved layout among them, are
    # put back first, so no view a test before left open, or a tab it brought forward, stands in.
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


@pytest.fixture
def shown(charged_tube: Served, page: Page) -> Iterator[Shown]:
    page, errors, asked = _open(page, charged_tube)
    found = Shown(page, errors, asked)
    # Every test leaves the model's file, and what the server shows of it, as it found them.
    text = found.file.read_text(encoding="utf-8")
    try:
        yield found
    finally:
        # The page's writes end first. A grip's rebuild starts 0.5 s after its last write: the
        # test that moves a grip waits for it (`_rebuilt`), so none starts after the restore.
        quiet(page)
        found.write("set", item=found.item, tool="continuum:region", action="cancel")
        found.file.write_text(text, encoding="utf-8")
        for tool in ("region", "mesh"):
            found.write("pick", model=found.name, tool=tool, id=None)
        found.write("clear", model=found.name, tool="mesh")
        # An element outlined drops the band; outlined again, it drops itself.
        for _ in range(2):
            found.write("set", item=found.item, tool="continuum:mesh", action="element:0")
        found.write("set", item=found.item, tool="continuum:mesh", field="colour", value="material")
        until(
            lambda: found.states()["region"] == found.states()["mesh"] == "built",
            "the model built again at its restored values",
        )


def _region_faces(shown: Shown) -> set[str]:
    held = shown.model().artefacts()
    assert "region" in held
    drawing = region_drawing(held["region"])
    assert drawing is not None
    return set(region_faces(drawing.record))


def _domains(found: dict[str, Any]) -> set[str]:
    return {
        layer.removeprefix("domain-") for layer in found["layers"] if layer.startswith("domain-")
    }


def _hundredths(value: float) -> bool:
    return abs(value * 100 - round(value * 100)) < 1e-9


def _form_fields(page: Page, tool: str) -> list[str]:
    found: list[str] = page.locator(form(tool, "[data-field]")).evaluate_all(
        "(each) => each.map((e) => e.dataset.field)"
    )
    return found


def _number(page: Page, tool: str, path: str) -> float:
    return float(
        page.locator(f"{field(tool, path)} input").input_value().replace("\N{MINUS SIGN}", "-")
    )


@pytest.mark.parametrize("state_name", ["charged_tube", "uncharged", "refused"])
def test_ver105_a_each_state_shows_each_tools_form_and_views_with_no_error_or_outside_request(
    state_name: str, request: pytest.FixtureRequest, page: Page
) -> None:
    found: Served = request.getfixturevalue(state_name)
    page, errors, asked = _open(page, found)
    try:
        shown = Shown(page, errors, asked)
        drawn_views: dict[str, int] = {}
        formed: dict[str, int] = {}
        for tool in TOOLS:
            select_tool(page, shown.item, tool)
            for view in view_ids(tool, shown.item):
                drawn(page, view)
                drawn_views[view] = state(page)["revs"][view]
            formed[tool] = page.locator(form(tool, "[data-field]")).count()
        banners = page.locator(".np-Banner").count()
        refusals = page.locator(VIEW_REFUSAL).all_text_contents()
    finally:
        page.close()
    # A blob of the page's own origin is a file the molecule read, swapped in memory.
    outside = [
        url for url in asked if not url.startswith((f"{found.origin}/", f"blob:{found.origin}/"))
    ]
    assert banners == 0
    assert len(drawn_views) == 4
    assert all(count >= 1 for count in drawn_views.values()), drawn_views
    assert all(count >= 1 for count in formed.values()), formed
    assert refusals == []
    assert errors == []
    assert outside == []


def test_ver105_b_a_typed_value_stands_in_the_file_unbuilds_both_rows_and_region_draws_its_lines(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("region")
    select_tool(page, shown.item, "region")
    drawn(page, view)
    entered = len(shown.entries("region"))
    box = page.locator(f"{field('region', THICKNESS)} input")
    box.fill("3.3")
    box.press("Enter")
    until(lambda: shown.value(THICKNESS) == 3.3, "typed")
    row_state(page, shown.item, "region", "empty")
    row_state(page, shown.item, "mesh", "empty")
    titles = [page.locator(row(shown.item, tool)).get_attribute("title") for tool in TOOLS]
    page.wait_for_function(
        "(id) => { const p = window.__nanopnp.probe(id); return p !== undefined"
        " && p.handles.some((h) => h.id === 'thickness:cis' && h.at_nm === 1.65)"
        " && !p.layers.some((l) => l.startsWith('domain-')); }",
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    found = probe(page, view)
    # A value typed starts no build: only a grip's move does (RUL-8.07-1).
    queued = len(shown.entries("region"))
    assert titles[:2] == ["Region: not built", "Mesh: not built"]
    assert {"membrane-cis", "membrane-trans", "reservoir"} <= set(found["layers"])
    assert _domains(found) == set()
    assert queued == entered
    assert shown.errors == []


def _build(shown: Shown, tool: str) -> None:
    page = shown.page
    select_tool(page, shown.item, tool)
    button = page.locator(form(tool, "button[data-action='build']"))
    button.wait_for(timeout=WRITTEN_WAIT_MS)
    button.click()


def test_ver105_c_build_region_then_build_mesh_run_through_the_queue_and_each_map_draws_the_store(
    shown: Shown,
) -> None:
    page = shown.page
    region_view, mesh_view = shown.view("region"), shown.view("mesh")
    select_tool(page, shown.item, "region")
    box = page.locator(f"{field('region', THICKNESS)} input")
    box.fill("3.1")
    box.press("Enter")
    until(lambda: shown.value(THICKNESS) == 3.1, "typed")
    row_state(page, shown.item, "region", "empty")
    _build(shown, "region")
    row_state(page, shown.item, "region", "built", BUILD_WAIT_MS)
    faces = _region_faces(shown)
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.probe(id)?.layers ?? [])"
        ".filter((l) => l.startsWith('domain-')).length === n",
        arg=[region_view, len(faces)],
        timeout=WRITTEN_WAIT_MS,
    )
    domains = _domains(probe(page, region_view))
    _build(shown, "mesh")
    row_state(page, shown.item, "mesh", "built", BUILD_WAIT_MS)
    stored = shown.model().artefacts()
    assert "mesh" in stored
    elements = mesh_of(stored["mesh"], None)
    assert elements is not None
    page.wait_for_function(
        "([id, n]) => window.__nanopnp.probe(id)?.triangles === n",
        arg=[mesh_view, len(elements.triangles)],
        timeout=WRITTEN_WAIT_MS,
    )
    statuses = [[each["status"] for each in shown.entries(stage)] for stage in ("region", "mesh")]
    assert domains == faces
    assert statuses == [["done"], ["done"]]
    assert shown.errors == []


def _choose_handle(page: Page, view: str, handle: str) -> None:
    page.locator(f"[data-view-id='{view}'] .np-map").focus()
    for _ in range(12):
        page.keyboard.press("]")
        chosen = probe(page, view)["chosen"]
        if chosen is not None and chosen["kind"] == "handle" and chosen["id"] == handle:
            return
    pytest.fail(f"] never chose the grip {handle}")


def _rebuilt(shown: Shown, view: str, before: int) -> set[str]:
    """Wait for the region's rebuild after a grip moved, and return the domains the map draws."""
    page = shown.page
    # Every grip's write answered, so the rebuild waited for follows the last.
    quiet(page)
    until(lambda: len(shown.entries("region")) > before, "a rebuild entered in the queue")
    until(
        lambda: [each["status"] for each in shown.entries("region")][-1] == "done",
        "the rebuild done",
    )
    row_state(page, shown.item, "region", "built", BUILD_WAIT_MS)
    faces = _region_faces(shown)
    page.wait_for_function(
        "([id, n]) => (window.__nanopnp.probe(id)?.layers ?? [])"
        ".filter((l) => l.startsWith('domain-')).length === n",
        arg=[view, len(faces)],
        timeout=WRITTEN_WAIT_MS,
    )
    drawn_domains = _domains(probe(page, view))
    assert drawn_domains == faces
    return drawn_domains


def test_ver105_d_a_grip_stepped_by_keys_and_one_dragged_write_their_values_and_rebuild_the_region(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("region")
    select_tool(page, shown.item, "region")
    drawn(page, view)
    entered = len(shown.entries("region"))
    _choose_handle(page, view, "thickness:cis")
    cis = next(each for each in probe(page, view)["handles"] if each["id"] == "thickness:cis")
    page.keyboard.press("Shift+ArrowUp")
    page.keyboard.press("ArrowUp")
    stepped = round(2 * (cis["at_nm"] + 0.11), 2)
    until(
        lambda: shown.value(THICKNESS) == stepped,
        "the stepped thickness written",
    )
    page.wait_for_function(
        "([selector, value]) => Number((document.querySelector(selector)?.value ?? '')"
        ".replace(/\\u2212/g, '-')) === value",
        arg=[f"{field('region', THICKNESS)} input", stepped],
        timeout=WRITTEN_WAIT_MS,
    )
    shown_by_keys = _number(page, "region", THICKNESS)
    _rebuilt(shown, view, entered)

    entered = len(shown.entries("region"))
    # The first view frames the pore: choosing the reservoir's grip brings it in, Escape leaves it.
    _choose_handle(page, view, "reservoir")
    page.keyboard.press("Escape")
    found = probe(page, view)
    grip = next(each for each in found["handles"] if each["id"] == "reservoir")
    low, high = grip["span_nm"]
    # Pressed off z = 0, where the membrane centre's grip ends on the reservoir's edge.
    along = low + 0.75 * (high - low)
    start = pixel(found, grip["at_nm"], along)
    end = pixel(found, grip["at_nm"] - 2.5, along)
    box = found["plot"]
    assert box["left"] < start[0] < box["left"] + box["width"], (start, box)
    page.mouse.move(*start)
    page.mouse.down()
    page.mouse.move(*end, steps=8)
    page.mouse.up()
    until(
        lambda: shown.value(RESERVOIR) != grip["at_nm"],
        "the dragged radius written",
    )
    dragged = float(str(shown.value(RESERVOIR)))
    page.wait_for_function(
        "([selector, value]) => Number((document.querySelector(selector)?.value ?? '')"
        ".replace(/\\u2212/g, '-')) === value",
        arg=[f"{field('region', RESERVOIR)} input", dragged],
        timeout=WRITTEN_WAIT_MS,
    )
    shown_dragged = _number(page, "region", RESERVOIR)
    _rebuilt(shown, view, entered)
    scale = found["camera"]["scale"]
    assert shown_by_keys == stepped
    assert _hundredths(stepped)
    assert shown_dragged == dragged
    assert _hundredths(dragged)
    assert abs(dragged - (grip["at_nm"] - 2.5)) <= 2 / scale
    assert shown.errors == []


def _picked(page: Page, view: str, domain: str) -> None:
    page.wait_for_function(
        "([id, layer]) => JSON.stringify(window.__nanopnp.probe(id)?.picked) "
        "=== JSON.stringify([layer])",
        arg=[view, f"domain-{domain}"],
        timeout=WRITTEN_WAIT_MS,
    )


def _first_fields(page: Page, domain: str) -> None:
    wanted = list(DOMAIN_FIELDS[domain])
    page.wait_for_function(
        "([selector, wanted]) => { const ids = [...document.querySelectorAll(selector)]"
        ".map((e) => e.dataset.field).filter((id) => id !== 'built-over' && id !== 'domain');"
        " return wanted.every((id, k) => ids[k] === id); }",
        arg=[form("region", "[data-field]"), [p for p in wanted if p in _region_paths()]],
        timeout=WRITTEN_WAIT_MS,
    )


CLEAR_OF_GRIPS_PX = 12
"""How far from a grip's or a line's place a click lands, in pixels: twice the reach of either."""


def _click_clear(page: Page, view: str, r: float, z: float, depth_nm: float) -> None:
    # A click within reach of a grip moves the grip: the wheel zooms in on the point first.
    page.mouse.move(*pixel(probe(page, view), r, z))
    for _ in range(20):
        scale = probe(page, view)["camera"]["scale"]
        if depth_nm * scale >= CLEAR_OF_GRIPS_PX:
            break
        page.mouse.wheel(0, -200)
        page.wait_for_function(
            "([id, scale]) => window.__nanopnp.probe(id)?.camera.scale > scale",
            arg=[view, scale],
            timeout=WRITTEN_WAIT_MS,
        )
    assert depth_nm * probe(page, view)["camera"]["scale"] >= CLEAR_OF_GRIPS_PX
    page.mouse.click(*pixel(probe(page, view), r, z))


def _region_paths() -> set[str]:
    return {THICKNESS, "geometry.membrane.centre_z_nm", RESERVOIR, "charge.exclusion_offset_nm"}


def test_ver105_e_a_domain_picked_by_keys_and_by_a_click_is_drawn_picked_its_values_first(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("region")
    select_tool(page, shown.item, "region")
    drawn(page, view)
    page.locator(f"[data-view-id='{view}'] .np-map").focus()
    chosen: dict[str, Any] | None = None
    for _ in range(12):
        page.keyboard.press("]")
        chosen = probe(page, view)["chosen"]
        if chosen is not None and chosen["kind"] == "pick":
            break
    assert chosen is not None and chosen["kind"] == "pick", chosen
    by_keys = chosen["id"]
    page.keyboard.press("Enter")
    _picked(page, view, by_keys)
    _first_fields(page, by_keys)
    fields_keys = _form_fields(page, "region")
    page.keyboard.press("Escape")

    # A point well inside another domain: the membrane between its centre's grip and its cis
    # face's, else the reservoir's water.
    case = shown.model().case()
    assert case is not None and case.geometry is not None
    quarter = case.geometry.membrane.thickness_nm / 4
    other, (r, z), depth = (
        ("membrane", (20.0, quarter), quarter)
        if by_keys != "membrane"
        else ("electrolyte", (20.0, 10.0), 5.0)
    )
    _click_clear(page, view, r, z, depth)
    _picked(page, view, other)
    _first_fields(page, other)
    fields_click = _form_fields(page, "region")
    picked_choice = page.locator(
        f"{field('region', 'domain')} button.np-SelectButton"
    ).text_content()
    first = [path for path in fields_keys if path in _region_paths()]
    then = [path for path in fields_click if path in _region_paths()]
    assert first[0] == DOMAIN_FIELDS[by_keys][0]
    assert then[0] == DOMAIN_FIELDS[other][0]
    assert picked_choice is not None and other.capitalize() in picked_choice
    assert shown.errors == []


def test_ver105_f_a_part_drawn_and_sized_in_its_row_a_band_outlined_and_the_histogram_tabled(
    shown: Shown,
) -> None:
    page = shown.page
    view, plot = shown.view("mesh"), shown.view("mesh", 1)
    select_tool(page, shown.item, "mesh")
    drawn(page, view)
    arc = form("mesh", "[data-table='parts'] [data-row='arc']")
    page.locator(f"{arc} [aria-pressed]").first.click()
    page.wait_for_selector(f"{arc} [aria-pressed='true']", timeout=WRITTEN_WAIT_MS)
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.picked ?? []).some((l) => l.startsWith('part'))",
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    part_drawn = probe(page, view)["picked"]
    size = page.locator(f"{arc} [data-field='{ARC}'] input")
    size.fill("20")
    size.press("Enter")
    until(
        lambda: shown.value(ARC) == 20,
        "the arc's size written",
    )
    # The size unbuilds the mesh: reset, the mesh stored for the values before is built again.
    shown.write("set", item=shown.item, tool="continuum:mesh", field=ARC, reset=True)
    row_state(page, shown.item, "mesh", "built", WRITTEN_WAIT_MS)

    choose(page, field("mesh", "colour"), "sicn")

    def banded() -> list[dict[str, Any]]:
        pane = read(page, "continuum/pane", {"item": shown.item, "tool": "continuum:mesh"})
        (bands,) = [t for s in pane["sections"] for t in s["tables"] if t["id"] == "bands"]
        rows: list[dict[str, Any]] = bands["rows"]
        return rows

    # The bands are tabled once the colour is chosen and the mesh is measured again.
    until(lambda: bool(banded()), "the bands tabled", WRITTEN_WAIT_MS)
    band = max(banded(), key=lambda each: int(each["lines"][0].split()[0]))
    measure, low, high = parse_band(band["id"])
    assert measure == "sicn"
    page.locator(
        form("mesh", f"[data-table='bands'] [data-row='{band['id']}'] [aria-pressed]")
    ).first.click()
    stored = shown.model().artefacts()["mesh"]
    elements = mesh_of(stored, None)
    assert elements is not None
    outlined = int(np.count_nonzero(in_band(elements.sicn, low, high)))
    page.wait_for_function(
        "([id, n]) => window.__nanopnp.probe(id)?.outlined === n",
        arg=[view, outlined],
        timeout=WRITTEN_WAIT_MS,
    )
    panel = f"[data-view-id='{plot}']"
    page.locator(f"[role='tab'][title='Mesh quality, {shown.name}']").click()
    page.locator(f"{panel} .np-views-strip button[data-tool='table']").click()
    page.wait_for_selector(f"{panel} .np-views-plot-table tbody tr", timeout=WRITTEN_WAIT_MS)
    counts = quality_histogram(elements.sicn).counts.tolist()
    # SICN's and gamma's steps and bars stand at their own x: each point is a row, named by its
    # series, and SICN's bars hold the counts.
    scene = read(page, "continuum/quality", {"model": shown.name})
    points = len(scene["table"]["rows"])
    page.wait_for_function(
        "([selector, n]) => document.querySelectorAll(selector).length === n",
        arg=[f"{panel} .np-views-plot-table tbody tr", points],
        timeout=WRITTEN_WAIT_MS,
    )
    (bars,) = [each["label"] for each in scene["series"] if each["id"] == "bars-sicn"]
    tabled = page.evaluate(
        """([selector, bars]) => [...document.querySelectorAll(selector)]
          .map((row) => [...row.querySelectorAll('td')])
          .filter((cells) => cells[0].textContent === bars)
          .map((cells) => Number(cells[2].dataset.value))""",
        [f"{panel} .np-views-plot-table tbody tr", bars],
    )
    assert part_drawn
    assert outlined > 0
    assert tabled == counts
    assert shown.errors == []


def _third_route(elements: Any, k: int) -> tuple[float, float]:  # noqa: ANN401 - MeshElements
    # SICN = 4√3·A / Σ ℓ², gamma = 2·r_in / R_circ, from the element's corners alone.
    a, b, c = (np.asarray(elements.vertices_m[i], dtype=float) for i in elements.triangles[k])
    ab, bc, ca = b - a, c - b, a - c
    area = 0.5 * float(ab[0] * (c - a)[1] - ab[1] * (c - a)[0])
    lengths = [float(np.hypot(*edge)) for edge in (ab, bc, ca)]
    sicn = 4 * math.sqrt(3) * area / sum(each**2 for each in lengths)
    inradius = abs(area) / (sum(lengths) / 2)
    circumradius = math.prod(lengths) / (4 * abs(area))
    return sicn, 2 * inradius / circumradius


def _holding(elements: Any, r_nm: float, z_nm: float) -> set[int]:  # noqa: ANN401 - MeshElements
    corners = np.asarray(elements.vertices_m)[np.asarray(elements.triangles)] * 1e9
    a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]

    def side(p: np.ndarray, q: np.ndarray) -> np.ndarray:
        return (q[:, 0] - p[:, 0]) * (z_nm - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r_nm - p[:, 0])

    signs = np.stack([side(a, b), side(b, c), side(c, a)])
    inside = np.all(signs >= -1e-12, axis=0) | np.all(signs <= 1e-12, axis=0)
    return {int(k) for k in np.flatnonzero(inside)}


def test_ver105_g_a_probe_placed_by_keys_says_its_elements_sicn_and_gamma_as_the_stored_mesh(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("mesh")
    select_tool(page, shown.item, "mesh")
    drawn(page, view)
    page.locator(f"[data-view-id='{view}'] .np-map").focus()
    page.keyboard.press("p")
    for _ in range(3):
        page.keyboard.press("Shift+ArrowRight")
    page.keyboard.press("ArrowUp")
    page.keyboard.press("Enter")
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.probes ?? []).length === 1",
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    (placed,) = probe(page, view)["probes"]
    stored = shown.model().artefacts()["mesh"]
    elements = mesh_of(stored, None)
    assert elements is not None
    words = placed["text"].replace(",", "").replace(":", "").split()
    assert words[0] == "Element", placed["text"]
    k = int(words[1])
    sicn, gamma = _third_route(elements, k)
    holding = _holding(elements, placed["r_nm"], placed["z_nm"])
    by_sicn = placed["value"]

    choose(page, field("mesh", "colour"), "gamma")
    page.wait_for_function(
        "([id, v]) => { const p = window.__nanopnp.probe(id)?.probes ?? [];"
        " return p.length === 1 && p[0].value !== v; }",
        arg=[view, by_sicn],
        timeout=WRITTEN_WAIT_MS,
    )
    by_gamma = probe(page, view)["probes"][0]["value"]
    assert k in holding
    assert placed["text"] == f"Element {k}: SICN {sicn:.3f}, gamma {gamma:.3f}"
    assert by_sicn == pytest.approx(sicn, rel=QUALITY_RTOL, abs=0.0)
    assert by_gamma == pytest.approx(gamma, rel=QUALITY_RTOL, abs=0.0)
    assert shown.errors == []


def test_ver105_h_a_value_exposed_stands_under_its_leaf_and_is_listed_under_its_label(
    shown: Shown,
) -> None:
    page = shown.page
    view = shown.view("exposed")
    select_tool(page, shown.item, "exposed")
    drawn(page, view)
    choose(page, field("exposed", "expose"), THICKNESS)
    leaf = THICKNESS.rpartition(".")[2]
    until(
        lambda: any(each.get("path") == THICKNESS for each in shown.body().get("exposes", [])),
        "exposed",
    )
    exposed_row = form("exposed", f"[data-table='exposed'] [data-row='{THICKNESS}']")
    page.wait_for_selector(exposed_row, timeout=WRITTEN_WAIT_MS)
    label = page.locator(f"{exposed_row} .np-TableLabel").text_content()
    named = page.locator(
        f"{exposed_row} [data-field='exposed:{THICKNESS}:name'] input"
    ).input_value()
    table = f"[data-view-id='{view}'] tbody tr"
    page.wait_for_function(
        "([selector, label]) => [...document.querySelectorAll(selector)]"
        ".some((row) => row.firstElementChild?.textContent === label)",
        arg=[table, label_of(THICKNESS)],
        timeout=WRITTEN_WAIT_MS,
    )
    listed = page.locator(table).evaluate_all(
        "(rows) => rows.map((row) => [...row.children].map((cell) => cell.textContent))"
    )
    (entry,) = [each for each in shown.body()["exposes"] if each["path"] == THICKNESS]
    (shown_row,) = [each for each in listed if each[0] == label_of(THICKNESS)]
    assert entry["name"] == leaf
    assert label is not None
    assert label.startswith(label_of(THICKNESS))
    assert named == leaf
    assert shown_row[1] == leaf


def test_ver105_i_refused_rows_read_blocked_and_the_problems_link_selects_regions_row(
    refused: Served, page: Page
) -> None:
    page, errors, asked = _open(page, refused)
    shown = Shown(page, errors, asked)
    row_state(page, shown.item, "region", "blocked")
    row_state(page, shown.item, "mesh", "blocked")
    execute(page, "app:suite-study")
    execute(page, "app:show-problems")
    link = page.locator(".np-Problems li .np-Link")
    link.first.wait_for(timeout=WRITTEN_WAIT_MS)
    link.first.click()
    page.wait_for_function(
        "() => window.__nanopnp.state().suite === 'continuum'", timeout=WRITTEN_WAIT_MS
    )
    page.wait_for_function(f"() => ({SELECTED_ROWS})().length === 1", timeout=WRITTEN_WAIT_MS)
    selected = page.evaluate(SELECTED_ROWS)
    assert selected == [f"{shown.item}#continuum:region"]
    assert errors == []


def test_a_word_in_the_file_shows_in_its_box_which_the_problems_link_reaches_and_a_number_corrects(
    shown: Shown,
) -> None:
    # A disabled box of the default hides what the file holds, and the link leaves it below the
    # fold, under the form's footer, until a second click.
    page = shown.page
    before = shown.file.read_bytes()
    body = shown.body()
    body["geometry"]["reservoir"]["radius_nm"] = "wide"
    shown.file.write_text(yaml.safe_dump(body), encoding="utf-8")
    execute(page, "app:suite-study")
    execute(page, "app:show-problems")
    problem = page.locator(".np-Problems li", has_text="“wide”")
    expect(problem).to_contain_text("a length in nm")
    problem.locator(".np-Link").first.click()
    box = page.locator(f"{field('region', RESERVOIR)} input")
    expect(box).to_be_focused()
    expect(box).to_have_value("wide")
    expect(box).to_be_enabled()
    foot = page.locator("[data-region='properties'] .np-Footer")
    bounds, under = box.bounding_box(), foot.bounding_box()
    assert bounds is not None and under is not None
    assert bounds["y"] + bounds["height"] <= under["y"]
    words = page.locator(field("region", RESERVOIR))
    expect(words).to_contain_text(f"models/continuum/{shown.name}.yaml holds “wide”")
    box.fill("30 nm")
    box.press("Enter")
    until(lambda: shown.value(RESERVOIR) == 30, "the word replaced")
    expect(problem).to_have_count(0)
    page.evaluate("() => document.activeElement?.blur()")
    page.keyboard.press("Control+z")
    until(lambda: shown.value(RESERVOIR) == "wide", "the word set back")
    shown.file.write_bytes(before)


CUT_WORDS = """(selector) => { const note = document.querySelector(selector);
  const cut = [];
  const walk = document.createTreeWalker(note, NodeFilter.SHOW_TEXT);
  for (let text = walk.nextNode(); text; text = walk.nextNode())
    for (const word of text.data.matchAll(/[^\\s/_-]+/g)) {
      const range = document.createRange();
      range.setStart(text, word.index);
      range.setEnd(text, word.index + word[0].length);
      if (new Set([...range.getClientRects()].map((box) => Math.round(box.top))).size > 1)
        cut.push(word[0]);
    }
  return cut; }"""
"""The words of a note that stand on two lines, a path's parts each a word."""


def test_physics_note_of_a_word_in_the_continuum_file_breaks_its_path_at_its_parts_and_links_there(
    shown: Shown,
) -> None:
    # A note of another model's value with no link leaves the user to look for the form that
    # holds it, and a path broken in a word reads as two names.
    page = shown.page
    before = shown.file.read_bytes()
    body = shown.body()
    execute(page, "app:suite-physics")
    page.locator("[data-region='properties'] section[data-tool^='physics:']").first.wait_for()
    try:
        body["geometry"]["reservoir"]["radius_nm"] = "wide"
        shown.file.write_text(yaml.safe_dump(body), encoding="utf-8")
        note = "[data-region='properties'] [data-note='problem']"
        expect(page.locator(note)).to_contain_text("Study blocked", timeout=WRITTEN_WAIT_MS)
        expect(page.locator(note)).to_contain_text(f"models/continuum/{shown.name}.yaml")
        assert page.evaluate(CUT_WORDS, note) == []
        page.locator(note).get_by_role("button", name="Go to Reservoir radius").click()
        expect(page.locator(f"{field('region', RESERVOIR)} input")).to_be_focused()
    finally:
        shown.file.write_bytes(before)


def test_ver105_j_a_blocked_builds_link_shows_its_field_and_the_full_message_unfolds(
    shown: Shown,
) -> None:
    page = shown.page
    select_tool(page, shown.item, "region")
    box = page.locator(f"{field('region', RESERVOIR)} input")
    box.fill("6")
    box.press("Enter")
    until(lambda: shown.value(RESERVOIR) == 6, "typed")
    _build(shown, "region")
    row_state(page, shown.item, "region", "blocked", BUILD_WAIT_MS)
    select_tool(page, shown.item, "mesh")
    note = form("mesh", "[data-note='refusal']")
    page.locator(f"{note} [data-field-link='{RESERVOIR}']").click()
    page.wait_for_function(
        "(path) => document.activeElement?.closest('[data-field]')?.dataset.field === path",
        arg=RESERVOIR,
        timeout=WRITTEN_WAIT_MS,
    )
    selected = page.evaluate(SELECTED_ROWS)
    shown_note = form("region", "[data-note='refusal']")
    title = page.locator(f"{shown_note} .np-FormNoteTitle").inner_text()
    folded = page.locator(f"{shown_note} details p").is_visible()
    page.locator(f"{shown_note} details summary").click()
    message = page.locator(f"{shown_note} details p").inner_text()
    page.locator(f"{shown_note} [data-action='dismiss']").click()
    page.locator(shown_note).wait_for(state="detached", timeout=WRITTEN_WAIT_MS)
    assert selected == [f"{shown.item}#continuum:region"]
    assert title.endswith("The pore reaches outside the reservoir")
    assert not folded
    assert message.startswith("Stage 5 junction gate, profile inside the reservoir")
    assert shown.errors == []


def test_ver118_n_mesh_quality_opens_under_mesh_and_its_last_sicn_bar_entered_outlines_its_elements(
    shown: Shown,
) -> None:
    # A plot opened as a tab hides the map it outlines on; a bar's key of the wrong measure or
    # ends outlines elements of another bar, which the map would still draw as plausible.
    page = shown.page
    view, plot = shown.view("mesh"), shown.view("mesh", 1)
    select_tool(page, shown.item, "mesh")
    drawn(page, view)
    drawn(page, plot)
    mapped = page.locator(f"[data-view-id='{view}']").bounding_box()
    plotted = page.locator(f"[data-view-id='{plot}']").bounding_box()
    scene = read(page, "continuum/quality", {"model": shown.name})
    ids = [each["id"] for each in scene["series"]]
    key = scene["picks"]["bars-sicn"][-1]
    measure, low, high = parse_band(key)
    page.locator(f"[data-view-id='{plot}'] [role='application']").focus()
    # From no point, down reaches the second series, SICN's bars, and End its last bar.
    page.keyboard.press("ArrowDown")
    page.keyboard.press("End")
    page.keyboard.press("Enter")
    elements = mesh_of(shown.model().artefacts()["mesh"], None)
    assert elements is not None
    outlined = int(np.count_nonzero(in_band(elements.sicn, low, high)))
    page.wait_for_function(
        "([id, n]) => window.__nanopnp.probe(id)?.outlined === n",
        arg=[view, outlined],
        timeout=WRITTEN_WAIT_MS,
    )
    row_pressed = form("mesh", f"[data-table='bands'] [data-row='{key}'] [aria-pressed='true']")
    page.wait_for_selector(row_pressed, timeout=WRITTEN_WAIT_MS)
    assert mapped is not None and plotted is not None
    assert plotted["y"] >= mapped["y"] + mapped["height"] - 1, (mapped, plotted)
    assert plotted["x"] < mapped["x"] + mapped["width"], (mapped, plotted)
    assert ids[1] == "bars-sicn"
    assert (measure, high) == ("sicn", 1.0)
    assert outlined > 0
    assert shown.errors == []


def test_ver118_n_the_edges_check_pressed_by_keys_hides_and_shows_the_cells_edges(
    shown: Shown,
) -> None:
    # A check that writes but leaves the cells' edges drawn, or one that cannot draw them again.
    page = shown.page
    view = shown.view("mesh")
    select_tool(page, shown.item, "mesh")
    drawn(page, view)
    check = page.locator(f"[data-view-id='{view}'] [data-chooser='edges:edges']")
    edged = "([id, n]) => (window.__nanopnp.probe(id)?.edged ?? []).length === n"
    page.wait_for_function(
        "(id) => (window.__nanopnp.probe(id)?.edged ?? []).length > 0",
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    before = probe(page, view)["edged"]
    try:
        check.focus()
        page.keyboard.press("Enter")
        page.wait_for_function(edged, arg=[view, 0], timeout=WRITTEN_WAIT_MS)
        expect(check).to_have_attribute("aria-pressed", "false", timeout=WRITTEN_WAIT_MS)
        check.focus()
        page.keyboard.press("Enter")
        page.wait_for_function(edged, arg=[view, len(before)], timeout=WRITTEN_WAIT_MS)
        expect(check).to_have_attribute("aria-pressed", "true", timeout=WRITTEN_WAIT_MS)
        after = probe(page, view)["edged"]
    finally:
        # What is shown is the server's, shared by every page: the edges are drawn again.
        quiet(page)
        if check.get_attribute("aria-pressed") == "false":
            shown.write("edges", model=shown.name, key="edges")
    assert after == before
    assert shown.errors == []


def _settled(page: Page, view: str) -> dict[str, Any]:
    # A camera read while the map still moves is no fit of the window chosen.
    page.wait_for_function(
        """(id) => new Promise((resolve) => {
          const key = () => {
            const p = window.__nanopnp.probe(id);
            return JSON.stringify([p.camera, p.plot]);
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
        arg=view,
        timeout=WRITTEN_WAIT_MS,
    )
    return probe(page, view)


def _zoom_to(page: Page, view: str, label: str) -> tuple[dict[str, Any], list[float]]:
    page.wait_for_function(
        "([id, label]) => (window.__nanopnp.probe(id)?.places ?? [])"
        ".some((each) => each.label === label)",
        arg=[view, label],
        timeout=WRITTEN_WAIT_MS,
    )
    (place,) = [each for each in probe(page, view)["places"] if each["label"] == label]
    page.locator(f"[data-view-id='{view}'] select[data-places]").select_option(label=label)
    page.wait_for_function(
        "([id, said]) => window.__nanopnp.probe(id)?.readout === said",
        arg=[view, f"Zoomed to {label}."],
        timeout=WRITTEN_WAIT_MS,
    )
    window: list[float] = place["window_nm"]
    return _settled(page, view), window


def _fit_misses(found: dict[str, Any], window: list[float]) -> list[str]:
    # The camera fits the window as the map frames one: the scale the tighter side allows, a
    # window right of the axis drawn from its left edge.
    r0, r1, z0, z1 = window
    plot, camera = found["plot"], found["camera"]
    pixel = 0.5 / camera["scale"]
    scale = min(plot["width"] / (r1 - r0), plot["height"] / (z1 - z0))
    centre_r = r0 + plot["width"] / (2 * camera["scale"]) if r0 >= 0 else (r0 + r1) / 2
    misses = []
    if camera["scale"] != pytest.approx(scale, rel=1e-3):
        misses.append(f"scale {camera['scale']} against {scale}")
    if camera["centre"][0] != pytest.approx(centre_r, abs=pixel):
        misses.append(f"r {camera['centre'][0]} against {centre_r}")
    if camera["centre"][1] != pytest.approx((z0 + z1) / 2, abs=pixel):
        misses.append(f"z {camera['centre'][1]} against {(z0 + z1) / 2}")
    return misses


def test_ver118_n_zoom_to_the_worst_element_and_the_whole_region_fit_the_servers_windows(
    shown: Shown,
) -> None:
    # A place fitted by the page's own window, or the worst element of another ranking, frames
    # elements the user did not ask for.
    page = shown.page
    view = shown.view("mesh")
    select_tool(page, shown.item, "mesh")
    drawn(page, view)
    worst = mesh_worst(shown.model())
    assert worst
    label = f"Worst element 1: {worst[0].index}"
    on_mesh, worst_window = _zoom_to(page, view, label)

    region = shown.view("region")
    select_tool(page, shown.item, "region")
    drawn(page, region)
    on_region, whole_window = _zoom_to(page, region, "Whole region")
    case = shown.model().case()
    assert case is not None and case.geometry is not None
    radius = case.geometry.reservoir.radius_nm
    assert worst_window == pytest.approx(list(worst[0].window_nm), rel=1e-12, abs=0.0)
    assert whole_window == [0.0, radius, -radius, radius]
    assert _fit_misses(on_mesh, worst_window) == []
    assert _fit_misses(on_region, whole_window) == []
    assert shown.errors == []


@pytest.mark.parametrize("tool", ["region", "mesh"])
def test_a_zoomed_maps_names_stay_in_its_frame_on_the_domains_in_view(
    shown: Shown, tool: str
) -> None:
    # A name kept at its own point runs out over the key as the map zooms in, its leader across the
    # elements past the map's edge.
    page = shown.page
    select_tool(page, shown.item, tool)
    view = shown.view(tool)
    drawn(page, view)
    names = page.locator(f"[data-view-id='{view}'] .np-map-label")
    expect(names).to_have_count(3)
    page.locator(f"[data-view-id='{view}'] .np-map").focus()
    # Zoomed about the map's middle, past the protein: the membrane and the electrolyte are left.
    for _ in range(3):
        page.keyboard.press("+")
    # A step short of the reservoir's edge at the map's left one the panning ends: past it no
    # domain is in view.
    case = shown.model().case()
    assert case is not None and case.geometry is not None
    edge = case.geometry.reservoir.radius_nm - 2.0
    steps, at_edge = 0, False
    while steps < 14 and not at_edge:
        page.keyboard.press("ArrowRight")
        settled = _settled(page, view)
        steps += 1
        found = page.evaluate(NAMES_IN, view)
        left, top, right, bottom = found["frame"]
        assert found["names"]
        for box in (*(each for _, each in found["names"]), *found["leaders"]):
            assert left - 1 <= box[0] and box[2] <= right + 1, found
            assert top - 1 <= box[1] and box[3] <= bottom + 1, found
        width = settled["plot"]["width"] / settled["camera"]["scale"]
        # A step pans a tenth of the map.
        at_edge = settled["camera"]["centre"][0] - 0.4 * width >= edge
    assert steps > 5
    expect(names.filter(has_text="Protein")).to_have_count(0)
    expect(names.filter(has_text="Membrane")).to_have_count(1)


def test_ver118_n_the_membrane_centre_grip_stepped_twice_by_keys_writes_the_centre_plus_both_steps(
    shown: Shown,
) -> None:
    # The grip stands at z = 0 whatever the centre: a step sent from the step before, not from
    # the grip's place, adds the first step twice.
    page = shown.page
    view = shown.view("region")
    select_tool(page, shown.item, "region")
    drawn(page, view)
    case = shown.model().case()
    assert case is not None and case.geometry is not None
    before = case.geometry.membrane.centre_z_nm
    entered = len(shown.entries("region"))
    _choose_handle(page, view, "centre")
    page.keyboard.press("ArrowUp")
    page.keyboard.press("ArrowUp")
    stepped = round(before + 0.02, 2)
    until(lambda: shown.value(CENTRE) == stepped, "the stepped centre written")
    _rebuilt(shown, view, entered)
    page.wait_for_function(
        "([selector, value]) => Number((document.querySelector(selector)?.value ?? '')"
        ".replace(/\\u2212/g, '-')) === value",
        arg=[f"{field('region', CENTRE)} input", stepped],
        timeout=WRITTEN_WAIT_MS,
    )
    assert shown.value(CENTRE) == stepped
    assert shown.errors == []


GROUPED = (
    "(table) => [...table.querySelectorAll('[data-group]')].map((group) => ({"
    "group: group.dataset.group,"
    "expanded: group.querySelector('[data-fold]').getAttribute('aria-expanded'),"
    "rows: [...group.querySelectorAll('[data-row]')]"
    ".filter((row) => row.offsetParent !== null).length}))"
)


def test_ver118_n_mesh_parts_is_one_table_whose_groups_fold_and_unfold_by_keys(
    shown: Shown,
) -> None:
    # Three tables, or a group header that folds another group's rows.
    page = shown.page
    select_tool(page, shown.item, "mesh")
    table = page.locator(form("mesh", "[data-table='parts']"))
    table.wait_for(timeout=WRITTEN_WAIT_MS)
    tables = page.locator(form("mesh", "[data-table^='parts']")).count()
    opened = table.evaluate(GROUPED)
    header = table.locator("[data-group='Boundaries'] [data-fold]")
    header.focus()
    page.keyboard.press("Enter")
    expect(header).to_have_attribute("aria-expanded", "false", timeout=WRITTEN_WAIT_MS)
    folded = table.evaluate(GROUPED)
    page.keyboard.press("Enter")
    expect(header).to_have_attribute("aria-expanded", "true", timeout=WRITTEN_WAIT_MS)
    unfolded = table.evaluate(GROUPED)
    counts = {each["group"]: each["rows"] for each in opened}
    assert tables == 1
    assert [each["group"] for each in opened] == list(GROUPS)
    assert all(each["expanded"] == "true" and each["rows"] > 0 for each in opened), opened
    assert {each["group"]: each["rows"] for each in folded} == {**counts, "Boundaries": 0}
    assert unfolded == opened
    assert shown.errors == []
