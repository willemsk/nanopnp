"""VER-126 (o), (q): a first study dropped, and a project made where an earlier one stood."""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING

import yaml
from playwright.sync_api import expect

from nanopnp.api.project import Project
from nanopnp.gui.web.route import STEPS
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import PROJECT_FILENAME
from tests.gui.gui_frame import execute, ready, state
from tests.gui.gui_server import EMPTY_PROJECT, Servers, pore, post, quiet

if TYPE_CHECKING:
    from playwright.sync_api import Page

BUILD_WAIT_MS = 60_000
# What the tab keeps of each project, by the plugin that keeps it, the frame among them.
KEPT = "Object.values(JSON.parse(sessionStorage.getItem('nanopnp/workbench/v0')).projects)"
# What the frame keeps of a project with no conversation: that the assistant has shown none of one.
UNSEEN = {"frame": {"assistant-seen": {"conversation": None, "entries": 0}}}
STALE = "This tab shows another project. Reload it."

# The file as the browser hands a drop over.
DROP = """([selector, name, text]) => {
  const zone = document.querySelector(selector);
  const data = new DataTransfer();
  data.items.add(new File([text], name, {type: 'chemical/x-pdb'}));
  for (const kind of ['dragover', 'drop']) {
    zone.dispatchEvent(new DragEvent(kind, {dataTransfer: data, bubbles: true, cancelable: true}));
  }
}"""


def test_ver126_o_a_structure_dropped_on_a_clean_project_is_its_study_and_the_route_goes_on(
    servers: Servers, page: Page
) -> None:
    # A study held by the page or the server alone would be lost to a reload, and the route would
    # start again from the structure.
    def at(step: str) -> None:
        page.locator(f"[data-route='{step}']").wait_for(timeout=BUILD_WAIT_MS)

    def press_lit(action: str) -> None:
        # The ring stands only where the control is in sight, so what is pressed is what is lit.
        page.locator("[data-route-ring]").wait_for()
        page.locator(f"[data-region='properties'] [data-action='{action}']").click()

    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    with servers.private(EMPTY_PROJECT) as empty:
        assert empty.root is not None
        page.goto(empty.url)
        ready(page)
        execute(page, "app:route")
        at("structure")
        page.locator("[data-route-ring]").wait_for()
        page.evaluate(
            DROP, ["[data-first-study] .np-FirstDrop p", "ring.pdb", pore().cut((100, 130))]
        )
        press_lit("save-prepared")
        press_lit("build")
        going_on = page.locator("[data-route-next]:not([disabled])")
        going_on.wait_for(timeout=BUILD_WAIT_MS)

        # Read apart from the server: what stands on the disk is the whole of the study.
        project = Project.open(empty.root)
        (study,) = project.items("study")
        assert study == "ring"
        assert all(len(project.items(kind)) == 1 for kind in MODEL_KINDS)
        assert project.path("study", study).is_file()

        page.reload()
        ready(page)
        at("charges")
        assert STEPS["charges"] in page.locator("[data-route-card]").inner_text()
        page.locator("[data-route-ring]").wait_for()
        assert page.locator(
            "[data-region='properties'] [data-tool='molecular:protonation']"
        ).count()
        page.locator("[data-route-leave]").click()
        page.locator("[data-route]").wait_for(state="detached")
        page.reload()
        ready(page)
        assert page.locator("[data-route]").count() == 0
    assert errors == []


def test_ver126_q_a_tab_shows_nothing_of_a_project_whose_folder_another_was_made_in(
    servers: Servers, page: Page
) -> None:
    # The page told projects apart by their folder alone, so the tab kept the earlier project's
    # study selected and its guided route, and saved its arrangement into the new project.
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    with servers.private("charged-tube") as served:
        assert served.root is not None
        page.goto(served.url)
        ready(page)
        # A plot's table shown is kept for the tab by the view's name, which the two may share.
        tool = {"item": "physics/charged-tube", "tool": "physics:electrolyte"}
        execute(page, "app:show-tool", tool)
        page.locator(".np-views-strip button[data-tool='table']:visible").first.click()
        page.wait_for_function(f"() => {KEPT}.some((each) => 'views' in each)")
        execute(page, "app:show-item", {"item": "study/charged-tube"})
        execute(page, "app:route")
        page.locator("[data-route]").wait_for()
        quiet(page)
        assert state(page)["selection"] == "study/charged-tube"
        page.evaluate("() => { window.__earlier = true }")
        for each in served.root.iterdir():
            shutil.rmtree(each) if each.is_dir() else each.unlink()
        post(served, "frame", "new-project", {"path": str(served.root), "name": "second"})
        page.wait_for_function("() => window.__earlier === undefined && window.__nanopnp?.ready")
        expect(page.locator("[data-first-study]")).to_be_visible()
        quiet(page)
        now = state(page)
        assert (now["project"], now["selection"]) == ("second", None)
        assert page.evaluate(f"() => {KEPT}") == [UNSEEN], "what the plugins kept went"
        assert page.locator("[data-route]").count() == 0
        saved = yaml.safe_load((served.root / PROJECT_FILENAME).read_text(encoding="utf-8"))
        assert "charged-tube" not in str(saved)
        # The new project's own tab stays through a reload, as any project's does.
        execute(page, "app:route")
        page.locator("[data-route]").wait_for()
        page.reload()
        ready(page)
        page.locator("[data-route]").wait_for()
    assert errors == []


def test_ver126_q_a_tab_that_hears_no_event_writes_nothing_into_a_project_made_in_its_folder(
    servers: Servers, page: Page
) -> None:
    # A write named its project by the folder alone, so a tab whose stream was cut set its value in
    # the new project's model of that name, and saved its arrangement into the new project's file.
    field = "[data-region='properties'] [data-field='electrolyte.temperature_K']"
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    with servers.private("charged-tube") as served:
        assert served.root is not None
        page.route("**/api/events*", lambda route: None)
        page.goto(served.url)
        ready(page)
        tool = {"item": "physics/charged-tube", "tool": "physics:electrolyte"}
        execute(page, "app:show-tool", tool)
        page.locator(f"{field} input").wait_for()
        quiet(page)
        for each in served.root.iterdir():
            shutil.rmtree(each) if each.is_dir() else each.unlink()
        root = str(served.root)
        post(served, "frame", "new-project", {"path": root, "name": "second"})
        model = {"root": root, "kind": "physics", "name": "charged-tube"}
        post(served, "frame", "new-model", model)
        files = sorted(served.root.rglob("*.yaml"))
        before = {path.name: path.read_bytes() for path in files}
        assert {PROJECT_FILENAME, "charged-tube.yaml"} <= set(before)
        page.locator(f"{field} input").fill("301.25")
        page.locator(f"{field} input").press("Enter")
        expect(page.locator(field)).to_contain_text(STALE)
        # What was typed stays in its box, so that it can be copied before the reload.
        expect(page.locator(f"{field} input")).to_have_value("301.25")
        execute(page, "app:toggle-rail")
        notice = page.locator(".np-Notice", has_text=STALE)
        expect(notice).to_be_visible()
        quiet(page)
        assert {path.name: path.read_bytes() for path in files} == before
        notice.get_by_role("button", name="Reload").click()
        page.wait_for_function("() => window.__nanopnp?.state?.().project === 'second'")
        ready(page)
        # The page laid out anew writes into the project that it shows.
        execute(page, "app:show-tool", tool)
        page.locator(f"{field} input").fill("301.25")
        page.locator(f"{field} input").press("Enter")
        quiet(page)
        [written] = [path for path in files if path.name == "charged-tube.yaml"]
        assert "301.25" in written.read_text(encoding="utf-8")
    assert errors == []
