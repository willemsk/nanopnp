"""VER-120: the Library lists, makes and tidies models, and the chooser puts one into a study."""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from playwright.sync_api import Locator, expect

from nanopnp.api.project import Project
from nanopnp.core.paths import PRESETS_DIR
from nanopnp.gui.web.states import SHARED
from tests.gui.gui_physics import served
from tests.gui.gui_server import reset, until
from tests.gui.gui_views import execute, opened, read

if TYPE_CHECKING:
    from playwright.sync_api import Page

    from tests.gui.gui_server import Served, Servers

TUBE = "charged-tube"
WAIT_MS = 30_000
NODES = {
    "library/sources:all": "All models",
    "library/sources:project": "This project",
    "library/sources:user": "My library",
    "library/sources:presets": "Shipped",
    "library/use:in-use": "In use",
    "library/use:unused": "Unused",
    "library/use:updates": "Updates",
}
RAIL = '[data-region="rail"]'
PANE = '[data-region="properties"]'
TABLE = '.np-View[data-view-kind="views:table"]'
MATRIX = '.np-View[data-view-kind="library:matrix"]'
CHOOSER = '[data-view-kind="library:chooser"]'


class Shown:
    """A page over the state ``shared``, its Library shown."""

    def __init__(self, page: Page, found: Served) -> None:
        self.page, self.errors, self.asked = opened(page, found)
        self.origin = found.origin
        assert found.root is not None
        self.root = found.root

    @property
    def project(self) -> Project:
        return Project.open(self.root)

    def library(self) -> None:
        self.page.keyboard.press("Control+Alt+0")
        expect(self.page.locator(f"{RAIL} [data-suite-tree=library]")).to_be_visible(
            timeout=WAIT_MS
        )

    def node(self, node: str) -> None:
        self.page.locator(f'{RAIL} [data-node="{node}"]').click()
        expect(self.page.locator(f"{PANE} .np-HeadItem")).to_contain_text(NODES[node])

    def count(self, node: str) -> str | None:
        found = self.page.locator(f'{RAIL} [data-node="{node}"] .np-Count')
        return found.text_content() if found.count() else None

    def rows(self) -> Locator:
        return self.page.locator(f"{TABLE} tbody tr[data-key]")

    def pick(self, key: str) -> None:
        name = key.rpartition("/")[2]
        self.page.locator(f'{TABLE} tr[data-key="{key}"]').click()
        expect(self.page.locator(f"{PANE} h3", has_text=re.compile(f"^{name}$"))).to_be_visible(
            timeout=WAIT_MS
        )

    def act(self, name: str) -> None:
        self.page.locator(PANE).get_by_role("button", name=name, exact=True).click()

    def dialog(self) -> Locator:
        return self.page.get_by_role("dialog").or_(self.page.get_by_role("alertdialog")).last

    def named(self, study: str) -> dict[str, str]:
        body = yaml.safe_load(self.project.path("study", study).read_text("utf-8"))
        return {kind: Path(file).stem for kind, file in body["models"].items()}

    def files(self) -> dict[Path, bytes]:
        folders = (self.root / "studies", self.root / "models")
        return {path: path.read_bytes() for each in folders for path in each.rglob("*.yaml")}

    def quiet_errors(self) -> None:
        assert self.errors == []
        own = (f"{self.origin}/", f"blob:{self.origin}/")
        assert [address for address in self.asked if not address.startswith(own)] == []


@pytest.fixture
def shown(page: Page, servers: Servers) -> Shown:
    found = served(servers, SHARED)
    reset(found)
    return Shown(page, found)


def test_ver120_l_each_source_and_filter_keeps_exactly_the_rows_it_counts(shown: Shown) -> None:
    shown.library()
    page = shown.page
    for node in NODES:
        shown.node(node)
        listed = read(page, "library/models", {"item": node})
        expect(shown.rows()).to_have_count(len(listed["keys"]), timeout=WAIT_MS)
        assert shown.count(node) == str(len(listed["keys"])), node
        keys = shown.rows().evaluate_all("(rows) => rows.map((row) => row.dataset.key)")
        assert keys == listed["keys"], node
    # Ctrl+Alt+1 still shows the first suite that builds a model.
    page.keyboard.press("Control+Alt+1")
    expect(page.locator('[data-suite="molecular"]')).to_have_attribute("aria-current", "page")
    expect(page.locator(".np-SuitesToolbar [data-suite]").first).to_have_attribute(
        "data-suite", "library"
    )
    shown.quiet_errors()


def test_ver120_l_a_model_is_made_cloned_renamed_and_deleted_there(shown: Shown) -> None:
    page = shown.page

    def name(word: str, action: str) -> None:
        dialog = shown.dialog()
        dialog.get_by_role("textbox", name="Name").fill(word)
        dialog.get_by_role("button", name=action).click()

    shown.library()
    shown.node("library/sources:project")
    shown.act("New physics model…")
    name("fresh", "Create")
    # A model just made opens in the suite that edits it.
    expect(page.locator('[data-suite="physics"]')).to_have_attribute("aria-current", "page")
    until(lambda: "fresh" in shown.project.items("physics"), "the model made")

    shown.library()
    shown.node("library/sources:project")
    shown.pick("project/physics/fresh")
    shown.act("Clone…")
    name("second-fresh", "Clone")
    expect(page.locator(f"{PANE} h3", has_text=re.compile("^second-fresh$"))).to_be_visible()
    shown.act("Rename…")
    name("renamed", "Rename")
    expect(page.locator(f"{PANE} h3", has_text=re.compile("^renamed$"))).to_be_visible()
    assert "second-fresh" not in shown.project.items("physics")
    shown.act("Delete…")
    shown.dialog().get_by_role("button", name="Delete").click()
    expect(page.locator(f'{TABLE} tr[data-key="project/physics/renamed"]')).to_have_count(0)
    assert {"fresh"} == set(shown.project.items("physics")) - {TUBE, "nacl-fork", "spare"}
    shown.quiet_errors()


def test_ver120_l_tidy_asks_once_and_deletes_the_ticked_models_alone(shown: Shown) -> None:
    page = shown.page
    shown.library()
    shown.node("library/sources:project")
    shown.pick("project/physics/spare")
    shown.act("Clone…")
    shown.dialog().get_by_role("textbox", name="Name").fill("kept")
    shown.dialog().get_by_role("button", name="Clone").click()
    expect(page.locator(f"{PANE} h3", has_text=re.compile("^kept$"))).to_be_visible()

    shown.node("library/use:unused")
    expect(shown.rows()).to_have_count(2)
    field = page.locator(f'{PANE} [data-field="tick|physics/kept"]')
    field.locator(".np-Switch").click()
    expect(field.locator("input")).not_to_be_checked()
    before = shown.files()
    shown.act("Tidy unused")
    dialog = shown.dialog()
    expect(dialog).to_contain_text("Delete 1 model no study uses: spare?")
    dialog.get_by_role("button", name="Cancel").click()
    assert shown.files() == before
    shown.act("Tidy unused")
    shown.dialog().get_by_role("button", name="Tidy unused").click()
    expect(shown.rows()).to_have_count(1)
    assert set(shown.project.items("physics")) == {TUBE, "nacl-fork", "kept"}
    execute(page, "app:undo")
    expect(shown.rows()).to_have_count(2)
    assert "spare" in shown.project.items("physics")
    shown.quiet_errors()


def test_ver120_l_a_dot_of_the_matrix_asks_first(shown: Shown) -> None:
    page = shown.page
    shown.library()
    shown.node("library/sources:project")
    page.get_by_role("tab", name="Matrix").click()
    grid = page.locator(MATRIX)
    dots = grid.locator('button[aria-pressed="true"]')
    expect(dots).to_have_count(9, timeout=WAIT_MS)
    before = shown.files()
    place = grid.get_by_role("button", name="nacl-fork in second", exact=True)
    place.click()
    dialog = shown.dialog()
    expect(dialog).to_contain_text(f"Use nacl-fork in second instead of {TUBE}?")
    dialog.get_by_role("button", name="Cancel").click()
    assert shown.files() == before
    # The arrows reach the place, and Enter asks the same.
    grid.get_by_role("button", name=f"{TUBE} in second", exact=True).last.focus()
    page.keyboard.press("ArrowDown")
    expect(place).to_be_focused()
    page.keyboard.press("Enter")
    shown.dialog().get_by_role("button", name="Change the model").click()
    expect(place).to_have_attribute("aria-pressed", "true")
    expect(dots).to_have_count(9)
    assert shown.named("second")["physics"] == "nacl-fork"
    shown.quiet_errors()


def _choose(shown: Shown, study: str, kind: str) -> Locator:
    execute(shown.page, "library:choose", {"study": study, "kind": kind})
    chooser = shown.page.locator(CHOOSER)
    expect(chooser.locator(".np-library-source")).to_have_count(4, timeout=WAIT_MS)
    return chooser


def _compared(chooser: Locator) -> list[tuple[str, list[str]]]:
    rows: list[tuple[str, list[str]]] = chooser.locator(".np-library-values tbody tr").evaluate_all(
        """(rows) => rows.map((row) =>
          [row.dataset.path, [...row.querySelectorAll('td')].map((cell) => cell.textContent)])"""
    )
    return [(path, values) for path, values in rows]


def test_ver120_k_the_choosers_sources_count_their_models_and_a_pick_lists_what_differs(
    shown: Shown,
) -> None:
    page = shown.page
    project = shown.project
    chooser = _choose(shown, "second", "physics")
    listed = {
        source: [m.name for m in project.library.models(source) if m.kind == "physics"]
        for source in ("project", "presets")
    }
    counts = chooser.locator(".np-library-source").evaluate_all(
        "(all) => all.map((each) => [each.dataset.source, each.lastChild.textContent])"
    )
    own, shipped = len(listed["project"]), len(listed["presets"])
    assert dict(counts) == {
        "all": str(own + shipped),
        "project": str(own),
        "user": "0",
        "presets": str(shipped),
    }
    # An icon stands beside each source's name and the title, and a lock on what is read alone.
    marked = chooser.locator(".np-library-source:has(svg[aria-hidden='true'])").evaluate_all(
        "(all) => all.map((each) => each.dataset.source)"
    )
    assert marked == ["project", "user", "presets"]
    expect(page.locator("#np-view-title [data-icon='physics'] svg")).to_have_count(1)
    expect(chooser.locator(".np-library-candidate svg")).to_have_count(shipped)
    expect(chooser.locator('[data-key^="presets/"] svg')).to_have_count(shipped)
    candidates = chooser.locator(".np-library-candidate")
    expect(candidates).to_have_count(own + shipped)
    expect(chooser.locator(f'[data-key="project/physics/{TUBE}"] input')).to_be_disabled()
    chooser.locator('[data-source="presets"]').click()
    expect(candidates).to_have_count(shipped)

    chooser.locator('[data-key="presets/physics/epnp-ns-nacl"]').click()
    expect(chooser.locator(".np-library-values")).to_be_visible()
    wanted = project.library.differences("physics", TUBE, "epnp-ns-nacl", source="presets")
    assert [path for path, _ in _compared(chooser)] == [path for path, _, _ in wanted]
    shown_values = dict(_compared(chooser))
    assert [v.replace("\u202f", " ") for v in shown_values["electrolyte.concentration_M"]] == [
        "1 M",
        "150 mM",
    ]
    expect(chooser.get_by_role("button", name="Copy in and use")).to_be_enabled()

    chooser.locator('[data-source="all"]').click()
    chooser.get_by_role("searchbox", name="Find a model").fill("fork")
    expect(candidates).to_have_count(1)
    chooser.locator('[data-key="project/physics/nacl-fork"]').click()
    expect(chooser.get_by_role("button", name="Use", exact=True)).to_be_enabled()
    expect(chooser.locator(".np-library-values tbody tr")).to_have_count(1)
    assert page.locator(".np-AskView").bounding_box()["width"] == pytest.approx(900, abs=1)  # type: ignore[index]
    shown.quiet_errors()


@pytest.mark.parametrize(
    "leave",
    [
        lambda page: page.keyboard.press("Escape"),
        lambda page: page.locator(CHOOSER).get_by_role("button", name="Cancel").click(),
    ],
    ids=["escape", "cancel"],
)
def test_ver120_k_leaving_the_chooser_writes_nothing(
    shown: Shown, leave: Callable[[Page], Any]
) -> None:
    before = shown.files()
    chooser = _choose(shown, "second", "physics")
    chooser.locator('[data-key="presets/physics/pnp-nacl"]').click()
    expect(chooser.locator(".np-library-values")).to_be_visible()
    leave(shown.page)
    expect(chooser).to_have_count(0)
    assert shown.files() == before
    shown.quiet_errors()


def test_ver120_k_copy_in_and_use_names_the_copy_and_the_ladder_is_said_to_stay_off(
    shown: Shown,
) -> None:
    page = shown.page
    shipped = {path: path.read_bytes() for path in PRESETS_DIR.rglob("*.yaml")}
    chooser = _choose(shown, "second", "physics")
    chooser.locator('[data-key="presets/physics/pnp-nacl"]').click()
    expect(chooser.locator('[data-note="ladder-off"]')).to_have_count(0)
    chooser.get_by_role("button", name="Copy in and use").click()
    expect(chooser).to_have_count(0)
    until(lambda: shown.named("second")["physics"] == "pnp-nacl", "the study naming the copy")
    assert "pnp-nacl" in shown.project.items("physics")
    assert shown.project.studies.case("second").numerics.continuation == "none"

    chooser = _choose(shown, "second", "physics")
    chooser.locator('[data-key="presets/physics/epnp-ns-nacl"]').click()
    expect(chooser.locator('[data-note="ladder-off"]')).to_have_text(
        "Continuation stays off for this study."
    )
    page.keyboard.press("Escape")
    expect(chooser).to_have_count(0)
    execute(page, "app:undo")
    until(lambda: shown.named("second")["physics"] == TUBE, "the study's model put back")
    assert "pnp-nacl" not in shown.project.items("physics")
    assert {path: path.read_bytes() for path in PRESETS_DIR.rglob("*.yaml")} == shipped
    shown.quiet_errors()


def test_ver120_k_change_opens_the_chooser_from_the_models_row_and_from_its_cell(
    shown: Shown,
) -> None:
    page = shown.page
    chooser = page.locator(CHOOSER)
    tree = f"{RAIL} [data-project-tree]"
    page.locator(f"{tree} [data-item='study/second'] .np-Chevron").click()
    row = page.locator(f"{tree} [data-item='continuum/cylinder-2nm']")
    row.click(button="right")
    page.get_by_role("menuitem", name="Change…").click()
    expect(chooser.locator(".np-library-source")).to_have_count(4, timeout=WAIT_MS)
    in_use = chooser.locator('[data-key="project/continuum/cylinder-2nm"] input')
    expect(in_use).to_be_disabled()
    page.keyboard.press("Escape")
    expect(chooser).to_have_count(0)

    execute(page, "app:show-tool", {"item": "study/second", "tool": "study:setup"})
    study_map = page.locator('.np-View[data-view-kind="study:map"][data-view-id*="second"]')
    study_map.locator("[data-cell='physics@second'] [data-action='change']").click()
    expect(chooser.locator(".np-library-source")).to_have_count(4, timeout=WAIT_MS)
    chooser.locator('[data-key="project/physics/nacl-fork"]').click()
    chooser.get_by_role("button", name="Use", exact=True).click()
    expect(chooser).to_have_count(0)
    # The study's map and its setup both name the model chosen.
    expect(study_map.locator("[data-cell='physics@second'] .np-study-celltitle")).to_have_text(
        "nacl-fork"
    )
    setup = page.locator(f"{PANE} [data-tool='study:setup']")
    expect(setup.locator("[data-row='models.physics'] .np-TableLine")).to_have_text("nacl-fork")
    assert shown.named("second")["physics"] == "nacl-fork"
    # The second and the third study now share one cell of the project's map: each is offered.
    page.locator(f"{tree} [data-root] .np-RowLabel").click()
    cell = page.locator("[data-cell='physics@second']").filter(
        has=page.locator("[data-action='change'][data-study='third']")
    )
    expect(cell.locator("[data-action='change']")).to_have_text(
        ["Change in second…", "Change in third…"], timeout=WAIT_MS
    )
    cell.locator("[data-study='third']").click()
    expect(shown.dialog()).to_contain_text("third")
    page.keyboard.press("Escape")
    page.locator(f"{tree} [data-item='study/second'] .np-StudyName").click()
    execute(page, "app:show-tool", {"item": "study/second", "tool": "study:setup"})
    setup.locator("[data-row='models.physics']").get_by_role("button", name="Change…").click()
    expect(chooser.locator('[data-key="project/physics/nacl-fork"] input')).to_be_disabled()
    page.keyboard.press("Escape")
    shown.quiet_errors()


def test_ver120_k_study_setup_says_continuation_is_off_and_turns_the_ladder_on_in_one_step(
    shown: Shown,
) -> None:
    page = shown.page
    continuation = "numerics.continuation"

    def held(study: str) -> str | None:
        body = yaml.safe_load(shown.project.path("study", study).read_text("utf-8"))
        value: str | None = body.get("numerics", {}).get("continuation")
        return value

    note = page.locator(f"{PANE} [data-note='ladder-off']")
    execute(page, "app:show-tool", {"item": "study/second", "tool": "study:setup"})
    expect(page.locator(f"{PANE} [data-field='{continuation}']")).to_be_visible(timeout=WAIT_MS)
    expect(note).to_have_count(0)

    # A model that admits no ladder turns continuation off for the study, and the note is silent.
    chooser = _choose(shown, "second", "physics")
    chooser.locator('[data-key="presets/physics/pnp-nacl"]').click()
    chooser.get_by_role("button", name="Copy in and use").click()
    expect(chooser).to_have_count(0)
    until(lambda: held("second") == "none", "continuation off with the model")
    row = page.locator(f"{PANE} [data-row='models.physics'] .np-TableLine")
    expect(row).to_have_text("pnp-nacl")
    expect(note).to_have_count(0)

    # Given the first model again, the study keeps it off, and says so.
    chooser = _choose(shown, "second", "physics")
    chooser.locator(f'[data-key="project/physics/{TUBE}"]').click()
    expect(chooser.locator('[data-note="ladder-off"]')).to_be_visible()
    chooser.get_by_role("button", name="Use", exact=True).click()
    expect(row).to_have_text(TUBE)
    expect(note).to_contain_text("Continuation is off for this study.")
    note.get_by_role("button", name="Turn the ladder on").click()
    expect(note).to_have_count(0)
    until(lambda: held("second") is None, "the study's key removed")
    execute(page, "app:undo")
    expect(note).to_be_visible()
    assert held("second") == "none"
    shown.quiet_errors()
