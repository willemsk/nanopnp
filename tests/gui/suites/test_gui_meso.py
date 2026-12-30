"""VER-107: Meso builds a model's density, outline and charge map through served tools."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.gui.geometry import ProfileEditor
from nanopnp.gui.web.meso import MesoModel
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
)
from tests.gui.gui_physics import WRITTEN_WAIT_MS
from tests.gui.gui_server import reset
from tests.gui.gui_views import measure, read

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

SHARPNESS = "geometry.density.sharpness"
SHARPER = 1.2
"""A kernel sharpness other than the default 0.93, at which the pore builds to its charge."""
VIEW_REFUSAL = ".np-ViewRefusal:not([hidden])"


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

    def marks(self) -> dict[str, Any]:
        found: dict[str, Any] = read(self.page, "meso/marks", {"model": PORE})
        return found

    def loop(self) -> list[tuple[float, float]]:
        held = self.marks()["vertices"]
        return [] if held is None else [(float(r), float(z)) for r, z in held["points"]]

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


def _type(page: Page, selector: str, value: str) -> None:
    box = page.locator(f"{selector} input")
    box.fill(value)
    box.press("Enter")


def _focus_map(shown: Shown) -> None:
    shown.page.locator(f"[data-view-id='{shown.map}'] .np-map").focus()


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
                # A term that a label names stands over its own meaning, and is no marker there.
                page.locator(form(tool, ":is([data-term], [data-meaning])")).evaluate_all(
                    "(found) => found.map(({ dataset }) => dataset.term ?? dataset.meaning)"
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


def _build(shown: Shown, tool: str) -> None:
    page = shown.page
    button = page.locator(action(tool, "build"))
    button.wait_for(timeout=WRITTEN_WAIT_MS)
    button.click()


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
