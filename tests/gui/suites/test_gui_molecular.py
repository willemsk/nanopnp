"""VER-106 and VER-116: Molecular prepares, builds and edits a molecular model through its tools."""

from __future__ import annotations

import contextlib
from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from playwright.sync_api import expect

from nanopnp.api.project import Project
from nanopnp.gui.workbench.suites.molecular import EMPTY_MOLECULE
from nanopnp.structure.orient import PreparationRecord
from tests.gui.gui_molecular import (
    BUILD_WAIT_MS,
    PORE,
    PREPARED,
    TOOLS,
    drawn,
    field,
    form,
    pore,
    probe,
    reset_molecular,
    root,
    row_state,
    select_tool,
    served,
    show_molecular,
    state,
    until,
    view_ids,
)
from tests.gui.gui_physics import FORM_WAIT_MS, WRITTEN_WAIT_MS
from tests.gui.gui_server import EMPTY_PROJECT, post, reset
from tests.gui.gui_views import execute, read
from tests.tier1.structure.test_structure_fetch import databank

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

SOURCE = "structure.source.path"
POINT_GROUP = "structure.symmetry.point_group"
VIEW_REFUSAL = ".np-ViewRefusal:not([hidden])"
DRAFT_DEG = 5e-4
"""VER-106 (c): Prepare's draft holds an estimated angle to three decimal places."""


@pytest.fixture
def pore_served(servers: Servers) -> Served:
    found = served(servers, PORE)
    reset(found)
    reset_molecular(found)
    return found


@pytest.fixture
def charged_tube(servers: Servers) -> Served:
    found = served(servers, "charged-tube")
    reset(found)
    reset_molecular(found)
    return found


class Shown:
    def __init__(self, page: Page, errors: list[str], asked: list[str]) -> None:
        self.page = page
        self.errors = errors
        self.asked = asked
        show_molecular(page)
        self.root = root(page)

    def item(self, name: str) -> str:
        return f"molecular/{name}"

    def file(self, name: str) -> Any:  # noqa: ANN401 - the model's file
        return Project.open(self.root).path("molecular", name)

    def body(self, name: str) -> dict[str, Any]:
        loaded = yaml.safe_load(self.file(name).read_text(encoding="utf-8"))
        assert isinstance(loaded, dict)
        return loaded

    def value(self, name: str, path: str) -> object:
        held: object = self.body(name)
        for part in path.split("."):
            if not isinstance(held, dict):
                return None
            held = held.get(part)
        return held

    def entries(self, name: str, stage: str) -> list[dict[str, Any]]:
        label = f"{name} to {stage}"
        return [
            each for each in read(self.page, "frame/queue")["entries"] if each["label"] == label
        ]


def _open(page: Page, url: str) -> tuple[Page, list[str], list[str]]:
    errors: list[str] = []
    asked: list[str] = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: asked.append(request.url))
    page.goto(url)
    page.wait_for_function(
        "() => ['true', 'failed'].includes(document.body.dataset.ready)", timeout=90_000
    )
    assert page.evaluate("() => document.body.dataset.ready") == "true"
    return page, errors, asked


@contextlib.contextmanager
def _shown(page: Page, url: str) -> Iterator[Shown]:
    page, errors, asked = _open(page, url)
    yield Shown(page, errors, asked)


@pytest.fixture
def shown(pore_served: Served, page: Page) -> Iterator[Shown]:
    with _shown(page, pore_served.url) as found:
        yield found


@pytest.mark.parametrize("state_name", ["pore_served", "charged_tube"])
def test_ver106_a_each_state_shows_each_tools_form_and_views_with_no_error_or_outside_request(
    state_name: str, request: pytest.FixtureRequest, page: Page
) -> None:
    found: Served = request.getfixturevalue(state_name)
    page, errors, asked = _open(page, found.url)
    try:
        opened = show_molecular(page)
        item = f"molecular/{PREPARED}" if state_name == "pore_served" else opened
        drawn_views: dict[str, int] = {}
        formed: dict[str, int] = {}
        for tool in TOOLS:
            select_tool(page, item, tool)
            for view in view_ids(tool, item):
                drawn(page, view)
                drawn_views[view] = state(page)["revs"][view]
            formed[tool] = page.locator(form(tool, "[data-field], [data-table]")).count()
        banners = page.locator(".np-Banner").count()
        refusals = page.locator(VIEW_REFUSAL).all_text_contents()
    finally:
        page.close()
    # A blob of the page's own origin is a file the molecule read, swapped in memory.
    outside = [
        url for url in asked if not url.startswith((f"{found.origin}/", f"blob:{found.origin}/"))
    ]
    assert banners == 0
    # Orientation, Structure, Frames' RMSD, Titratable groups, Net charge against pH, Exposed.
    assert len(drawn_views) == 6
    assert all(count >= 1 for count in drawn_views.values()), drawn_views
    assert all(count >= 1 for count in formed.values()), formed
    assert refusals == []
    assert errors == []
    assert outside == []


def test_ver106_c_estimate_shows_the_records_tilt_and_save_prepared_builds_both_rows(
    shown: Shown,
) -> None:
    page = shown.page
    item = shown.item(PORE)
    select_tool(page, item, "prepare")
    page.locator(form("prepare", "button[data-action='estimate']")).click()
    tilt_box = f"{field('prepare', 'prepare.tilt')} input"
    page.wait_for_function(
        "(selector) => (document.querySelector(selector)?.value ?? '') !== ''",
        arg=tilt_box,
        timeout=WRITTEN_WAIT_MS,
    )
    estimated = float(page.locator(tilt_box).input_value().replace("\N{MINUS SIGN}", "-"))
    (record_file,) = (shown.root / "inputs").glob("pore-*.prepare.json")
    record = PreparationRecord.model_validate_json(record_file.read_text(encoding="utf-8"))
    before = shown.value(PORE, SOURCE)
    page.locator(form("prepare", "button[data-action='save-prepared']")).click()
    until(lambda: shown.value(PORE, SOURCE) != before, "the prepared file named")
    named = str(shown.value(PORE, SOURCE))
    written = (shown.file(PORE).parent / named).resolve()
    row_state(page, item, "prepare", "built", BUILD_WAIT_MS)
    row_state(page, item, "ensemble", "built", WRITTEN_WAIT_MS)
    statuses = [each["status"] for each in shown.entries(PORE, "structure")]
    assert estimated == pytest.approx(record.tilt_deg, rel=0.0, abs=DRAFT_DEG)
    assert written.parent == shown.root / "inputs"
    assert written.is_file()
    assert statuses[-1] == "done"
    assert shown.errors == []


# A file dropped on an element: the page builds the drag's data, as the browser hands a drop over.
DROP = """([selector, name, text]) => {
  const zone = document.querySelector(selector);
  const data = new DataTransfer();
  data.items.add(new File([text], name, {type: 'chemical/x-pdb'}));
  for (const kind of ['dragover', 'drop']) {
    zone.dispatchEvent(new DragEvent(kind, {dataTransfer: data, bubbles: true, cancelable: true}));
  }
}"""


def test_ver116_q_a_new_model_in_an_empty_project_draws_the_file_dropped_and_its_point_group(
    servers: Servers, page: Page
) -> None:
    # An empty project could take no structure: the Library makes a model, and the file dropped
    # on its empty molecule is its structure, written with C12 of the cut's twelve chains.
    sent = pore().cut((100, 110))
    with servers.private(EMPTY_PROJECT) as empty:
        page, errors, _ = _open(page, empty.url)
        execute(page, "app:suite-library")
        page.locator("[data-region='rail'] [data-node='library/sources:project']").click()
        page.get_by_role("button", name="New molecular model…", exact=True).click()
        page.locator("[role=dialog]").get_by_role("textbox", name="Name").fill("fresh")
        page.keyboard.press("Enter")
        item = "molecular/fresh"
        page.wait_for_function(
            "(item) => window.__nanopnp.state().selection === item",
            arg=item,
            timeout=FORM_WAIT_MS,
        )
        orientation = view_ids("prepare", item)[0]
        page.wait_for_function(
            "(id) => window.__nanopnp.probe(id)?.drop === true",
            arg=orientation,
            timeout=FORM_WAIT_MS,
        )
        said = probe(page, orientation)["empty"]
        held = page.locator(field("prepare", POINT_GROUP) + " input").is_disabled()
        page.evaluate(DROP, [".np-views-molecule-empty[data-drop]", "dropped.pdb", sent])
        page.wait_for_function(
            "(id) => { const p = window.__nanopnp.probe(id);"
            " return p?.drops === 1 && p.empty === null && !p.busy; }",
            arg=orientation,
            timeout=WRITTEN_WAIT_MS,
        )
        expect(page.locator(field("prepare", POINT_GROUP) + " input")).to_have_value(
            "C12", timeout=WRITTEN_WAIT_MS
        )
        copied = root(page) / "inputs" / "dropped.pdb"
        kept = copied.read_text(encoding="ascii")
    assert said == EMPTY_MOLECULE
    assert held
    assert kept == sent
    assert errors == []


def test_ver116_h_an_entry_fetched_from_opm_asks_for_its_citation_and_keeps_the_files_height(
    servers: Servers, page: Page, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A source chosen on the page and not sent with the fetch would take the entry from RCSB, whose
    # file has no place in a membrane, and Centre, z would be the default's.
    with databank(monkeypatch) as bank, servers.private(EMPTY_PROJECT) as empty:
        post(empty, "frame", "setting", {"id": "fetch_structures", "value": True})
        assert empty.root is not None
        post(
            empty,
            "frame",
            "new-model",
            {"kind": "molecular", "name": "fresh", "root": str(empty.root)},
        )
        page, errors, _ = _open(page, empty.url)
        select_tool(page, "molecular/fresh", "prepare")
        source = page.locator(field("prepare", "fetch.source"))
        assembly = page.locator(f"{field('prepare', 'fetch.assembly')} input")
        expect(assembly).to_be_enabled()
        source.locator("button.np-SelectButton").click()
        page.get_by_role("option", name="OPM database", exact=True).click()
        expect(source).to_contain_text("doi:10.1093/nar/gkr703", timeout=WRITTEN_WAIT_MS)
        expect(assembly).to_be_disabled()
        entry = page.locator(f"{field('prepare', 'fetch.id')} input")
        entry.fill("2WCD")
        entry.press("Enter")
        fetch = page.locator(form("prepare", "button[data-action='fetch']"))
        expect(fetch).to_be_enabled(timeout=WRITTEN_WAIT_MS)
        fetch.click()
        centre = page.locator(field("prepare", "prepare.centre"))
        expect(centre).to_contain_text("Kept from the OPM file", timeout=WRITTEN_WAIT_MS)
        copied = (empty.root / "inputs" / "2wcd.opm.pdb.gz").is_file()
        asked = list(bank.asked)
    assert copied
    assert asked == ["/opm/2wcd.pdb"]
    assert errors == []
