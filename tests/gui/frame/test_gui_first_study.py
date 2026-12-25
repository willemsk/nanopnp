"""VER-126 (o): a structure dropped on a clean project, and the guided route after a reload."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.api.project import Project
from nanopnp.gui.web.route import STEPS
from nanopnp.io.models import MODEL_KINDS
from tests.gui.gui_frame import execute, ready
from tests.gui.gui_server import EMPTY_PROJECT, Servers, pore

if TYPE_CHECKING:
    from playwright.sync_api import Page

BUILD_WAIT_MS = 60_000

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
