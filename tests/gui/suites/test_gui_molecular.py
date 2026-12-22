"""VER-106 and VER-116: Molecular prepares, builds and edits a molecular model through its tools."""

from __future__ import annotations

import contextlib
import re
from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from playwright.sync_api import expect

from nanopnp.api.project import Project
from nanopnp.gui.web.fields import label_of
from nanopnp.gui.web.molecular import PQR_REASON, MolecularModel
from nanopnp.gui.web.molview import residues, titration_states
from nanopnp.gui.web.settings import SETTINGS
from nanopnp.gui.workbench.interface import Look
from nanopnp.gui.workbench.suites.molecular import EMPTY_MOLECULE
from nanopnp.io.project import Layer
from nanopnp.structure.axis import SymmetryGateError
from nanopnp.structure.orient import PreparationRecord
from nanopnp.structure.protonated import parent_residue
from tests.gui.gui_molecular import (
    BUILD_WAIT_MS,
    PORE,
    PREPARED,
    TOOLS,
    choose,
    drawn,
    field,
    find,
    form,
    pore,
    probe,
    reset_molecular,
    root,
    row,
    row_state,
    select_tool,
    served,
    show_molecular,
    state,
    until,
    view_ids,
    write,
)
from tests.gui.gui_physics import FOCUSED, FORM_WAIT_MS, SELECTED_ROWS, WRITTEN_WAIT_MS
from tests.gui.gui_server import EMPTY_PROJECT, reset
from tests.gui.gui_views import click_residue, drawn_points, execute, measure, read, still

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

SOURCE = "structure.source.path"
POINT_GROUP = "structure.symmetry.point_group"
BUILDING = ("prepare", "ensemble", "protonation", "edit")
VIEW_REFUSAL = ".np-ViewRefusal:not([hidden])"
NEAR_BLACK = "#0d0f13"
WHITE = "#ffffff"
LOOK = Look(figures=int(str(SETTINGS["significant_figures"].default)))
"""How the test servers show numbers: the settings' defaults, each server's configuration empty."""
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

    def model(self, name: str) -> MolecularModel:
        return MolecularModel(Project.open(self.root), name)

    def write(self, name: str, **body: object) -> None:
        status = write(self.page, name, {"root": str(self.root), **body})
        assert status == 200, (name, body, status)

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


def _build(page: Page, item: str, tool: str) -> None:
    select_tool(page, item, tool)
    button = page.locator(form(tool, "button[data-action='build']"))
    button.wait_for(timeout=WRITTEN_WAIT_MS)
    button.click()


def _picked(page: Page, view: str) -> list[str]:
    found: list[str] = probe(page, view)["picked"]
    return found


def _file_reads(asked: list[str]) -> list[str]:
    return [url for url in asked if "api/read/molecular/file" in url]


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


def _refused(shown: Shown) -> SymmetryGateError:
    # The third route: the library's own walk of the deposited model, apart from the server.
    project = Project.open(shown.root)
    session = project.session()
    session.write = False
    with pytest.raises(SymmetryGateError) as raised:
        session.run(project.models.build_case("molecular", PORE), upto="structure")
    return raised.value


def test_ver106_b_the_deposited_build_is_blocked_by_the_orientation_check_in_plain_words(
    shown: Shown,
) -> None:
    page = shown.page
    item = shown.item(PORE)
    _build(page, item, "prepare")
    row_state(page, item, "prepare", "blocked", BUILD_WAIT_MS)
    row_state(page, item, "ensemble", "blocked", WRITTEN_WAIT_MS)
    error = _refused(shown)
    select_tool(page, item, "ensemble")
    note = form("ensemble", "[data-note='refusal']")
    title = page.locator(f"{note} .np-FormNoteTitle").inner_text()
    said = page.locator(note).inner_text()
    page.locator(f"{note} details summary").click()
    detail = page.locator(f"{note} details p").inner_text()
    page.locator(f"{note} [data-field-link='{SOURCE}']").click()
    page.wait_for_function(f"() => ({FOCUSED})() === '{SOURCE}'", timeout=WRITTEN_WAIT_MS)
    selected = page.evaluate(SELECTED_ROWS)
    numbers = dict(error.numbers)
    tilt, limit = numbers["tilt_deg"], numbers["limit_deg"]
    assert error.criterion == "orientation"
    assert title.endswith("The structure is tilted from the z axis")
    assert LOOK.text(float(tilt), "°") in said
    assert LOOK.text(float(limit), "°") in said
    assert detail == error.message.replace(f"{shown.root}/", "")
    assert selected == [f"{item}#molecular:prepare"]
    assert shown.errors == []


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


def test_ver106_d_structure_builds_its_viewer_once_through_four_tools_and_orientation_once(
    shown: Shown,
) -> None:
    page = shown.page
    item = shown.item(PREPARED)
    select_tool(page, item, "prepare")
    (orientation,) = view_ids("prepare", item)
    drawn(page, orientation)
    oriented = probe(page, orientation)["builds"]
    structure = view_ids("ensemble", item)[0]
    builds = []
    for tool in ("ensemble", "protonation", "edit", "view"):
        select_tool(page, item, tool)
        drawn(page, structure)
        builds.append(probe(page, structure)["builds"])
    assert oriented == 1
    assert builds == [1, 1, 1, 1]
    assert shown.errors == []


def test_ver106_e_a_residue_found_by_keys_and_one_clicked_are_drawn_selected_with_no_file_read(
    shown: Shown,
) -> None:
    page = shown.page
    # Protonation's curve stands under the molecule: a taller page keeps the molecule large
    # enough that a click lands on its atoms.
    page.set_viewport_size({"width": 1280, "height": 1200})
    item = shown.item(PREPARED)
    select_tool(page, item, "protonation")
    structure, curve, _ = view_ids("protonation", item)
    drawn(page, structure)
    # The curve below the molecule moves the molecule's box as it is laid out; clicks wait for it.
    drawn(page, curve)
    loads = probe(page, structure)["loads"]
    reads = len(_file_reads(shown.asked))
    box = page.locator(f"{field('protonation', 'look.find')} input")
    box.fill("GLU 129")
    box.press("Enter")
    page.wait_for_function(
        "(id) => JSON.stringify(window.__nanopnp.probe(id)?.picked) === '[\"A:129\"]'",
        arg=structure,
        timeout=WRITTEN_WAIT_MS,
    )
    by_keys = _picked(page, structure)

    # A residue is clicked where the fitted view draws one, once the view has stopped fitting. A
    # click on the residue typed unpicks it, and the next point is clicked.
    still(page, structure)
    points = drawn_points(page, structure)
    assert points
    for x, y in points:
        key = click_residue(page, structure, x, y)
        if key is not None and [key] != by_keys:
            break
    # The drawn pick is compared once it has caught up with the scene the server holds.
    page.wait_for_function(
        """async ([id, model]) => {
          const query = new URLSearchParams({model, part: "structure"}).toString();
          const answer = await fetch(`api/read/molecular/scene?${query}`);
          const held = (await answer.json()).value.picked;
          const drawn = window.__nanopnp.probe(id)?.picked;
          return JSON.stringify(drawn) === JSON.stringify(held);
        }""",
        arg=[structure, PREPARED],
        timeout=WRITTEN_WAIT_MS,
    )
    clicked = _picked(page, structure)
    scene = read(page, "molecular/scene", {"model": PREPARED, "part": "structure"})
    assert by_keys == ["A:129"]
    assert len(clicked) == 1
    assert clicked != by_keys
    assert scene["picked"] == clicked
    assert probe(page, structure)["loads"] == loads
    assert len(_file_reads(shown.asked)) == reads
    assert shown.errors == []


def _cells(page: Page, view: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = page.evaluate(
        """(id) => [...document.querySelectorAll(`[data-view-id="${id}"] tbody tr`)].map((row) => ({
          key: row.dataset.key ?? null, hidden: row.hidden,
          cells: [...row.children].map((cell) => cell.textContent)}))""",
        view,
    )
    return found


def test_ver106_f_the_groups_table_holds_each_group_as_its_text_picks_by_enter_and_filters(
    shown: Shown,
) -> None:
    page = shown.page
    item = shown.item(PREPARED)
    select_tool(page, item, "protonation")
    structure, _, groups = view_ids("protonation", item)
    drawn(page, structure)
    drawn(page, groups)
    page.wait_for_selector(f"[data-view-id='{groups}'] tbody tr[data-key]", timeout=FORM_WAIT_MS)
    model = shown.model(PREPARED)
    with model.keyed_once():
        listed = titration_states(model)
        summary = model.artefacts()["protonation"].summary
    rows = _cells(page, groups)

    def said(value: object) -> str:
        return "" if value is None else LOOK.text(float(str(value)), "")

    expected = [
        [
            str(each["group"]),
            str(each["kind"]),
            said(each["pka"]),
            said(each["lowest"]),
            said(each["highest"]),
            LOOK.text(float(each["applied_e"]), ""),
            "none" if each["expected_e"] is None else LOOK.text(float(each["expected_e"]), ""),
            "left unapplied" if each["unapplied"] else "applied",
        ]
        for each in listed
    ]

    page.locator(f"[data-view-id='{groups}'] .np-views-table-body").focus()
    for _ in range(3):
        page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    entered = rows[2]["key"]
    page.wait_for_function(
        "([id, key]) => JSON.stringify(window.__nanopnp.probe(id)?.picked)"
        " === JSON.stringify([key])",
        arg=[structure, entered],
        timeout=WRITTEN_WAIT_MS,
    )
    marked = page.locator(f"[data-view-id='{groups}'] tbody tr[data-picked]").count()

    word = "GLU"
    page.locator(f"[data-view-id='{groups}'] [data-filter]").fill(word)
    kept = [each["key"] for each in _cells(page, groups) if not each["hidden"]]
    count = page.locator(f"[data-view-id='{groups}'] [data-count]").text_content()
    page.locator(f"[data-view-id='{groups}'] [data-filter]").fill("")

    net = page.locator(
        form("protonation", "[data-table='built'] [data-row='Net charge per frame']")
    ).inner_text()
    charges = [
        float(each) for each in re.findall(r"-?\d+(?:\.\d+)?", net.replace("\N{MINUS SIGN}", "-"))
    ]
    keys = [str(each["key"]) for each in listed]
    filtered = [
        key
        for key, cells in zip(keys, expected, strict=True)
        if word.lower() in "".join(cells).lower()
    ]
    assert [each["key"] for each in rows] == keys
    assert [each["cells"] for each in rows] == expected
    assert marked == sum(1 for key in keys if key == entered)
    assert kept == filtered
    assert 0 < len(kept) < len(keys)
    assert count == f"{len(kept)} of {len(keys)} rows"
    assert charges == [float(each) for each in summary["q_net_e"]]
    assert shown.errors == []


def test_ver106_g_a_typed_ph_stands_in_the_file_unbuilds_protonation_and_a_build_builds_it(
    shown: Shown,
) -> None:
    page = shown.page
    item = shown.item(PREPARED)
    select_tool(page, item, "protonation")
    box = page.locator(f"{field('protonation', 'charge.ph')} input")
    box.fill("6.5")
    box.press("Enter")
    until(lambda: shown.value(PREPARED, "charge.ph") == 6.5, "typed")
    row_state(page, item, "protonation", "empty")
    title = page.locator(row(item, "protonation")).get_attribute("title")
    _build(page, item, "protonation")
    row_state(page, item, "protonation", "built", BUILD_WAIT_MS)
    statuses = [each["status"] for each in shown.entries(PREPARED, "protonation")]
    assert title == "Protonation: not built"
    assert statuses[-1] == "done"
    assert shown.errors == []


def test_ver106_h_an_edit_saved_as_a_linked_variant_is_selected_and_moves_the_charge_by_twelve(
    servers: Servers, page: Page
) -> None:
    # The variant it saves is a new item, so the test keeps a server of its own.
    with servers.private(PORE) as own, _shown(page, own.url) as shown:
        page = shown.page
        item = shown.item(PREPARED)
        select_tool(page, item, "edit")
        find(page, field("edit", "edit.residue"), "GLU 129", "GLU 129")
        choose(page, field("edit", "edit.kind"), "charge_change_e")
        number = page.locator(f"{field('edit', 'edit.number')} input")
        number.fill("1")
        number.press("Enter")
        page.wait_for_function(
            "(selector) => Number(document.querySelector(selector)?.value) === 1",
            arg=f"{field('edit', 'edit.number')} input",
            timeout=WRITTEN_WAIT_MS,
        )
        page.locator(form("edit", "button[data-action='add-edit']")).click()
        page.wait_for_selector(form("edit", "[data-note='staged']"), timeout=WRITTEN_WAIT_MS)
        staged = page.locator(form("edit", "[data-table='edits'] [data-row='0']")).inner_text()
        parent_edits = shown.value(PREPARED, "charge.edits")
        page.locator(form("edit", "button[data-action='save-variant']")).click()
        variant = f"{PREPARED}-variant"
        page.wait_for_function(
            "(item) => window.__nanopnp.state().selection === item",
            arg=f"molecular/{variant}",
            timeout=WRITTEN_WAIT_MS,
        )
        body = shown.body(variant)
        _build(page, f"molecular/{variant}", "protonation")
        row_state(page, f"molecular/{variant}", "protonation", "built", BUILD_WAIT_MS)
        charge = shown.model(variant).artefacts()["protonation"].summary["q_net_e"]
        parent = shown.model(PREPARED).artefacts()["protonation"].summary["q_net_e"]
        edit = {"residue": "GLU 129", "charge_change_e": 1}
        assert staged.startswith("GLU 129: charge change 1")
        assert parent_edits is None
        assert Path(body["variant_of"]["model"]).stem == PREPARED
        assert set(body) - {"schema", "name", "exposes", "variant_of"} == {"charge"}
        assert body["charge"] == {"edits": [edit]}
        assert [c - p for c, p in zip(charge, parent, strict=True)] == [12] * len(parent)
        assert shown.errors == []


def test_ver106_i_a_file_from_this_computer_stands_in_the_inputs_with_its_bytes_and_is_named(
    shown: Shown,
) -> None:
    page = shown.page
    item = shown.item(PORE)
    select_tool(page, item, "prepare")
    sent = pore().cut((100, 110)).encode("ascii")
    page.locator(field("prepare", SOURCE) + " [data-file-input]").set_input_files(
        files=[{"name": "sent.pdb", "mimeType": "chemical/x-pdb", "buffer": sent}]
    )
    until(
        lambda: str(shown.value(PORE, SOURCE)).endswith("sent.pdb"),
        "the sent file named",
        WRITTEN_WAIT_MS,
    )
    named = (shown.file(PORE).parent / str(shown.value(PORE, SOURCE))).resolve()
    page.wait_for_function(
        "(selector) => document.querySelector(selector)?.textContent === 'sent.pdb'",
        arg=field("prepare", SOURCE) + " [data-file-name]",
        timeout=WRITTEN_WAIT_MS,
    )
    assert named == shown.root / "inputs" / "sent.pdb"
    assert named.read_bytes() == sent
    assert shown.errors == []


def test_ver106_j_a_value_exposed_stands_under_its_leaf_and_is_listed_under_its_label(
    shown: Shown,
) -> None:
    page = shown.page
    item = shown.item(PREPARED)
    select_tool(page, item, "exposed")
    (view,) = view_ids("exposed", item)
    drawn(page, view)
    pane = read(page, "molecular/pane", {"item": item, "tool": "molecular:exposed"})
    (offer,) = [f for s in pane["sections"] for f in s["fields"] if f["id"] == "expose"]
    path = str(offer["choices"][0]["value"])
    choose(page, field("exposed", "expose"), path)
    leaf = path.rpartition(".")[2]
    until(
        lambda: any(each.get("path") == path for each in shown.body(PREPARED).get("exposes", [])),
        "exposed",
        WRITTEN_WAIT_MS,
    )
    exposed_row = form("exposed", f"[data-table='exposed'] [data-row='{path}']")
    page.wait_for_selector(exposed_row, timeout=WRITTEN_WAIT_MS)
    label = page.locator(f"{exposed_row} .np-TableLabel").text_content()
    table = f"[data-view-id='{view}'] tbody tr"
    page.wait_for_function(
        "([selector, label]) => [...document.querySelectorAll(selector)]"
        ".some((row) => row.firstElementChild?.textContent === label)",
        arg=[table, label_of(path)],
        timeout=WRITTEN_WAIT_MS,
    )
    listed = page.locator(table).evaluate_all(
        "(rows) => rows.map((row) => [...row.children].map((cell) => cell.textContent))"
    )
    (entry,) = [each for each in shown.body(PREPARED)["exposes"] if each["path"] == path]
    (shown_row,) = [each for each in listed if each[0] == label_of(path)]
    assert entry["name"] == leaf
    assert label is not None
    assert label.startswith(label_of(path))
    assert shown_row[1] == leaf
    assert label_of("charge.edits.0.charge_change_e") == "Charge change of edit 1"
    assert shown.errors == []


def test_ver106_k_a_pqr_models_building_rows_show_no_state_their_values_held_and_view_draws(
    charged_tube: Served, page: Page
) -> None:
    page, errors, _ = _open(page, charged_tube.url)
    item = show_molecular(page)
    titles = {}
    held: dict[str, list[object]] = {}
    for tool in BUILDING:
        row_state(page, item, tool, "none")
        titles[tool] = page.locator(row(item, tool)).get_attribute("title")
        pane = read(page, "molecular/pane", {"item": item, "tool": f"molecular:{tool}"})
        held[tool] = [
            each["held"]
            for section in pane["sections"]
            for each in section["fields"]
            if not each["id"].startswith("look.")
        ]
    select_tool(page, item, "view")
    structure = view_ids("view", item)[0]
    drawn(page, structure)
    loads = probe(page, structure)["loads"]
    refusals = page.locator(VIEW_REFUSAL).all_text_contents()
    names = {"prepare": "Prepare structure", "ensemble": "Ensemble"}
    for tool in BUILDING:
        assert titles[tool] is not None and titles[tool].endswith(f": {PQR_REASON}"), titles
        assert held[tool] and all(each for each in held[tool]), (tool, held[tool])
    assert titles["prepare"] == f"{names['prepare']}: {PQR_REASON}"
    assert loads >= 1
    assert refusals == []
    assert errors == []


def test_ver106_l_views_background_is_the_models_own_and_as_in_the_settings_restores_it(
    shown: Shown,
) -> None:
    page = shown.page
    item, other = shown.item(PREPARED), shown.item(PORE)
    select_tool(page, item, "view")
    structure = view_ids("view", item)[0]
    drawn(page, structure)
    choose(page, field("view", "look.background"), "white")
    page.wait_for_function(
        "([id, colour]) => window.__nanopnp.probe(id)?.background === colour",
        arg=[structure, WHITE],
        timeout=WRITTEN_WAIT_MS,
    )
    select_tool(page, other, "view")
    others = view_ids("view", other)[0]
    drawn(page, others)
    page.wait_for_function(
        "([id, colour]) => window.__nanopnp.probe(id)?.background === colour",
        arg=[others, NEAR_BLACK],
        timeout=WRITTEN_WAIT_MS,
    )
    beside = probe(page, others)["background"]
    select_tool(page, item, "view")
    drawn(page, structure)
    choose(page, field("view", "look.background"), "settings")
    page.wait_for_function(
        "([id, colour]) => window.__nanopnp.probe(id)?.background === colour",
        arg=[structure, NEAR_BLACK],
        timeout=WRITTEN_WAIT_MS,
    )
    restored = probe(page, structure)["background"]
    assert beside == NEAR_BLACK
    assert restored == NEAR_BLACK
    assert shown.errors == []


def test_ver106_m_with_the_front_half_cut_away_no_atom_is_drawn_in_front_of_the_cut(
    shown: Shown,
) -> None:
    page = shown.page
    item = shown.item(PREPARED)
    select_tool(page, item, "view")
    structure = view_ids("view", item)[0]
    drawn(page, structure)
    # The cut is the strip's switch, no longer a toggle of View's form.
    button = f"[data-view-id='{structure}'] [data-switches] button[data-tool='cut']"
    page.locator(button).click()
    page.wait_for_function(
        "(id) => window.__nanopnp.probe(id)?.cut === true",
        arg=structure,
        timeout=WRITTEN_WAIT_MS,
    )
    expect(page.locator(button)).to_have_attribute("aria-pressed", "true")
    still(page, structure)
    front = measure(page, structure, "front")
    shown.write("switch", model=PREPARED, id="cut", on=False)
    assert page.locator(f"{field('view', 'look.clip')}").count() == 0
    assert front["ahead"] == 0
    assert front["picks"] >= 1
    assert shown.errors == []


def _structure_reads(asked: list[str]) -> list[str]:
    return [url for url in _file_reads(asked) if "what=structure" in url]


def _drawn_layers(page: Page, view: str, count: int) -> None:
    page.wait_for_function(
        "([id, n]) => { const p = window.__nanopnp.probe(id);"
        " return p?.representations === n && !p.busy; }",
        arg=[view, count],
        timeout=WRITTEN_WAIT_MS,
    )


def test_ver116_r_a_layer_added_draws_with_the_camera_kept_no_structure_read_and_ctrl_z_drops_it(
    shown: Shown,
) -> None:
    # A changed list drawn anew from the files read again, or framed anew, would lose the
    # user's view at each change of a layer (D3); the list is the project's, so an undo takes it.
    page = shown.page
    item = shown.item(PREPARED)
    select_tool(page, item, "view")
    structure = view_ids("view", item)[0]
    drawn(page, structure)
    _drawn_layers(page, structure, 1)
    still(page, structure)
    camera = probe(page, structure)["camera"]
    reads = len(_structure_reads(shown.asked))
    page.locator(form("view", "button[data-action='add-layer']")).click()
    until(
        lambda: len(shown.model(PREPARED).project.models.layers(PREPARED)) == 2,
        "the layer added",
        WRITTEN_WAIT_MS,
    )
    # The layer added draws the tool's residues, none picked: drawn as everything, it shows.
    shown.write("set", item=item, tool="molecular:view", field="layers.1.draws", value="all")
    _drawn_layers(page, structure, 2)
    still(page, structure)
    kept = probe(page, structure)["camera"]
    added = len(_structure_reads(shown.asked))
    page.evaluate("() => document.activeElement?.blur()")
    page.keyboard.press("Control+z")
    page.keyboard.press("Control+z")
    _drawn_layers(page, structure, 1)
    assert added == reads
    for part in ("position", "target", "up"):
        assert kept[part] == pytest.approx(camera[part], rel=1e-6, abs=1e-6)
    assert shown.model(PREPARED).project.models.layers(PREPARED) == [Layer()]
    assert shown.errors == []


def test_ver116_s_a_typed_tilt_turns_orientation_with_no_save(shown: Shown) -> None:
    # A typed draft drawn nowhere until it is saved left the user guessing (REV-243): the file
    # the preparation reads is drawn moved as a save would move it, the ring's centre onto the
    # axis, and nothing is written.
    import math

    from nanopnp.structure.orient import read_pore

    page = shown.page
    item = shown.item(PREPARED)
    select_tool(page, item, "prepare")
    (orientation,) = view_ids("prepare", item)
    drawn(page, orientation)
    page.wait_for_function(
        "(id) => { const p = window.__nanopnp.probe(id); return p && !p.busy; }",
        arg=orientation,
        timeout=WRITTEN_WAIT_MS,
    )
    loads = probe(page, orientation)["loads"]
    before = shown.file(PREPARED).read_bytes()
    inputs = sorted(each.name for each in (shown.root / "inputs").iterdir())
    box = page.locator(f"{field('prepare', 'prepare.tilt')} input")
    box.fill("30")
    box.press("Enter")
    page.wait_for_function(
        "([id, n]) => { const p = window.__nanopnp.probe(id); return p?.loads > n && !p.busy; }",
        arg=[orientation, loads],
        timeout=WRITTEN_WAIT_MS,
    )
    centre = measure(page, orientation, "centroid")
    source = shown.model(PREPARED).raw_source()
    assert source is not None
    raw = read_pore(source).positions_a.mean(axis=0)
    assert math.hypot(centre[0], centre[1]) < 2.0
    assert math.hypot(raw[0], raw[1]) > 20.0
    assert shown.file(PREPARED).read_bytes() == before
    assert sorted(each.name for each in (shown.root / "inputs").iterdir()) == inputs
    assert page.locator(VIEW_REFUSAL).count() == 0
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


def test_ver116_s_residue_typed_into_lists_the_residues_that_match_and_takes_the_one_picked(
    shown: Shown,
) -> None:
    # A box that filtered nothing, or matched by the start of the name alone, would list another
    # set than the residues whose name holds the text typed.
    page = shown.page
    item = shown.item(PREPARED)
    select_tool(page, item, "edit")
    named = list(shown.model(PREPARED).residue_choices())
    typed = "12"
    matching = [label for label in named if typed in label]
    assert 0 < len(matching) < len(named)
    box = page.locator(f"{field('edit', 'edit.residue')} input")
    box.fill(typed)
    options = page.locator("[role='listbox'] [role='option']")
    expect(options).to_have_count(len(matching), timeout=FORM_WAIT_MS)
    assert options.evaluate_all("(found) => found.map((each) => each.dataset.key)") == matching
    options.filter(has_text=matching[-1]).click()
    expect(box).to_have_value(matching[-1], timeout=WRITTEN_WAIT_MS)

    def held() -> object:
        form = read(page, "molecular/pane", {"item": item, "tool": "molecular:edit"})
        return next(
            each["value"]
            for section in form["sections"]
            for each in section["fields"]
            if each["id"] == "edit.residue"
        )

    until(lambda: held() == matching[-1], "the residue picked held as the edit's", WRITTEN_WAIT_MS)
    assert shown.errors == []


def test_ver116_s_a_marker_of_the_curve_picks_its_residue_and_the_link_shows_charge_edit_with_it(
    shown: Shown,
) -> None:
    # A marker keyed to another group's residue, or a link that showed Charge edit with the edit
    # it held before, would each look plausible on the page.
    page = shown.page
    item = shown.item(PREPARED)
    select_tool(page, item, "protonation")
    structure, titration, _ = view_ids("protonation", item)
    drawn(page, structure)
    drawn(page, titration)
    scene = read(page, "molecular/titration", {"model": PREPARED})
    ids = [each["id"] for each in scene["series"]]
    key = scene["picks"]["groups"][0]
    chart = page.locator(f"[data-view-id='{titration}'] [role='application']")
    chart.focus()
    # From the first series, up wraps to the last, the groups' markers; Home their first.
    assert ids[-1] == "groups"
    page.keyboard.press("ArrowUp")
    page.keyboard.press("Home")
    page.keyboard.press("Enter")
    page.wait_for_function(
        "([id, key]) => JSON.stringify(window.__nanopnp.probe(id)?.picked)"
        " === JSON.stringify([key])",
        arg=[structure, key],
        timeout=WRITTEN_WAIT_MS,
    )
    named = dict(residues(shown.model(PREPARED)))
    note = page.locator(form("protonation", "[data-note='picked']"))
    expect(note).to_contain_text(named[key], timeout=WRITTEN_WAIT_MS)
    note.locator("[data-action='show-edit']").click()
    page.wait_for_selector(form("edit", "[data-table='built']"), timeout=FORM_WAIT_MS)
    resname, _, rest = named[key].partition(" ")
    label = f"{parent_residue(resname)} {rest.split(',')[0]}"
    box = page.locator(f"{field('edit', 'edit.residue')} input")
    expect(box).to_have_value(label, timeout=WRITTEN_WAIT_MS)
    assert page.evaluate("() => window.__nanopnp.state().selection") == item
    assert shown.errors == []
