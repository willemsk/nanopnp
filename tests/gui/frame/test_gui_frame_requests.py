"""VER-145 (g): an assistant's request, approved in the page and solved by the workbench."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from playwright.sync_api import expect

from nanopnp.agent.actions import perform
from nanopnp.agent.requests import answered, leave_request, read_requests
from nanopnp.agent.solves import ServerSolves
from nanopnp.api.project import Project
from tests.gui.gui_frame import execute, ready
from tests.gui.gui_server import until

if TYPE_CHECKING:
    from pathlib import Path

    from playwright.sync_api import Page

    from tests.gui.gui_server import Servers

STUDY = "charged-tube"
SOLVE_WAIT_S = 120.0


def _reported(root: Path) -> list[dict[str, Any]]:
    # What a server started anew, which made no request itself, tells its assistant.
    answer = perform(root, "read_solves", {}, actor="a test", solves=ServerSolves())
    assert answer.payload is not None
    requests: list[dict[str, Any]] = answer.payload["requests"]
    return requests


def test_ver145_g_a_request_approved_in_the_page_ends_as_the_run_a_new_server_reports(
    servers: Servers, page: Page
) -> None:
    # A page whose key, budget or topics part from the server's would queue nothing, or solve
    # what no server then finds.
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    with servers.private(STUDY) as served:
        page.goto(served.url)
        ready(page)
        root = served.root
        assert root is not None
        request = leave_request(root, actor="a test 1.0", study=STUDY, what="study")

        # The open page hears of the file; the budget that it needs is set in the dialog.
        page.locator(".np-Notice", has_text=f"Run of {STUDY}").get_by_text("Answer").click()
        dialog = page.get_by_role("dialog")
        expect(dialog.locator(f"[data-request='{request.id}']")).to_contain_text("No budget is set")
        dialog.get_by_label("Time limit").fill("30min")
        dialog.get_by_label("Number of solves").fill("2")
        dialog.get_by_role("button", name="Set budget").click()
        expect(dialog.locator("[data-budget-left]")).to_contain_text("2 of 2 solves")
        dialog.get_by_role("button", name="Close").click()

        execute(page, "app:show-requests")
        row = page.locator(f"[data-region='bottom'] tr[data-request='{request.id}']")
        row.get_by_role("button", name="Approve").click()
        expect(row).to_have_count(0)
        assert read_requests(root) == ()

        def over() -> bool:
            answer = answered(root, request.id)
            return answer is not None and answer.state not in ("queued", "running")

        until(over, "the approved solve's end", SOLVE_WAIT_S)
        (run,) = Project.open(root).runs.of(STUDY)
        (reported,) = _reported(root)
        assert (reported["solve"], reported["state"]) == (request.id, "finished")
        assert reported["run"] == run.relative_to(root).as_posix()
        expect(page.locator("[data-region='bottom'] [data-budget-left]")).to_contain_text(
            "1 of 2 solves"
        )
    assert errors == []
