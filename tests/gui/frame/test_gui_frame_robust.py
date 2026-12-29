"""VER-102 (r), VER-78 (k): the frame over a cut stream, a restarted server and a rebuild."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from tests.gui.gui_frame import (
    NOTICE_SAYS,
    PANES_SITE,
    WAIT_MS,
    api,
    field,
    ready,
    reset_panes,
    served_form,
    state,
)
from tests.gui.gui_server import (
    _start,
    _stop,
    boot_of,
    change_front_end,
    change_source,
    checkout_site,
    dev_site,
    quiet,
    require_front_end,
    require_watch,
    until,
)

if TYPE_CHECKING:
    from playwright.sync_api import Page, Response, Route

    from tests.gui.gui_server import Served, Servers


@pytest.fixture
def robust(servers: Servers) -> Served:
    # The fixture's values are written to this file's server alone.
    served = servers.get("charged-tube", PANES_SITE, own="robust")
    reset_panes(served)
    return served


LOST = "The connection to the workbench's server is lost."
COUNT = f"{field('panes.count')} input"


def test_ver102_r_a_cut_stream_is_said_and_once_it_reopens_each_topic_is_read_again(
    robust: Served, page: Page
) -> None:
    cut: dict[str, int] = {"on": 1, "asked": 0}

    def events(route: Route) -> None:
        # The first stream opens and ends at once; the browser asks again, refused while cut.
        cut["asked"] += 1
        if cut["asked"] == 1:
            route.fulfill(
                status=200,
                headers={"Content-Type": "text/event-stream", "Cache-Control": "no-cache"},
                body="retry: 200\n: listening\n\n",
            )
        elif cut["on"]:
            route.abort()
        else:
            route.continue_()

    page.route("**/api/events*", events)
    reads: list[str] = []
    page.on("request", lambda request: reads.append(api(request.url)))
    served_form(page, robust.url)
    page.wait_for_function(NOTICE_SAYS, arg=LOST, timeout=WAIT_MS)
    root = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    written = page.evaluate(
        "async (root) => (await fetch('api/write/panes/set', {method: 'POST', headers: "
        "{'content-type': 'application/json'}, body: JSON.stringify({root, item: "
        "'study/charged-tube', tool: 'panes:served', field: 'panes.count', value: 7})})).ok",
        root,
    )
    quiet(page)
    while_cut = page.locator(COUNT).input_value()
    said = page.evaluate(NOTICE_SAYS, LOST)
    before = len(reads)
    cut["on"] = 0
    page.wait_for_function(
        f"() => document.querySelector(`{COUNT}`)?.value === '7'", timeout=WAIT_MS
    )
    page.wait_for_function(f"(text) => !({NOTICE_SAYS})(text)", arg=LOST, timeout=WAIT_MS)
    again = set(reads[before:])
    assert written
    assert while_cut != "7", "the stream was not cut"
    assert said
    frame = {f"api/read/frame/{name}" for name in ("project", "problems", "changes", "queue")}
    assert frame <= {read.split("?")[0] for read in again}
    assert "api/read/panes/form" in again


RESTARTED_ALONE = "The workbench's server restarted, so the page read everything again."
RESTART_WAIT_S = 60.0
"""How long a ``--dev`` server may take to answer, at its start and after a reload."""

RESTARTED = (
    "The workbench's server restarted, so the page read everything again. The queue went with "
    "it, so this did not finish: Run charged-tube. Queue it again to run it."
)

RUNNING = {
    "number": 1,
    "label": "charged-tube run",
    "status": "running",
    "cause": None,
    "suite": "study",
    "study": "charged-tube",
    "progress": "",
    "time": None,
    "item": "",
    "result": "",
    "tool": "",
    "steps": None,
}


def test_ver102_r_a_restarted_server_is_said_naming_the_run_its_queue_lost(
    page: Page, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Without the notice the page reconnects silently, and a run the old server held looks as if
    # it ran on, or vanishes from the queue unexplained.
    require_front_end()
    site = dev_site(tmp_path / "site")
    monkeypatch.setenv("PYTHONPATH", str(site))
    process, found = _start("--dev", "--port", "0", config=tmp_path / "config")
    try:
        url = found.group(1)
        until(lambda: boot_of(url) is not None, "the reloading server's answer", RESTART_WAIT_S)
        first = boot_of(url)

        # The page's queue holds a run, as the old server's did; the new one holds none.
        def queue(route: Route) -> None:
            route.fulfill(json={"value": {"entries": [RUNNING], "status": "Running"}})

        page.route("**/api/read/frame/queue*", queue)
        page.goto(url)
        ready(page)
        quiet(page)
        page.unroute("**/api/read/frame/queue*")
        reads: list[str] = []
        page.on("request", lambda request: reads.append(api(request.url)))
        change_source(site)
        until(lambda: boot_of(url) not in (None, first), "a new boot", RESTART_WAIT_S)
        page.wait_for_function(NOTICE_SAYS, arg=RESTARTED, timeout=WAIT_MS)
        quiet(page)
        # A notice that does not stay is shown for 8 s, so its text alone would pass here too.
        said = [notice for notice in state(page)["notices"] if notice["text"] == RESTARTED]
        assert [notice.get("stays") for notice in said] == [True]
        assert "api/read/frame/queue" in {read.split("?")[0] for read in reads}
        assert state(page)["problems"] == 0
    finally:
        _stop(process)


def test_ver78_k_a_page_reloads_onto_its_front_end_built_again(
    page: Page, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A page not told of a rebuild runs on the files it loaded at its start, the change unseen.
    require_watch()
    site = checkout_site(tmp_path / "site")
    monkeypatch.setenv("PYTHONPATH", str(site / "src"))
    process, found = _start("--dev", "--port", "0", config=tmp_path / "config")
    try:
        page.goto(found.group(1))
        ready(page)
        quiet(page)
        page.evaluate("() => { window.npBeforeRebuild = true; }")
        loaded: list[Response] = []
        # Playwright sets an attribute on the handler, which the built-in `loaded.append` refuses.
        page.on("response", lambda response: loaded.append(response))  # noqa: PLW0108
        probe = change_front_end(site)
        page.wait_for_function(
            "() => window.npBeforeRebuild === undefined", timeout=RESTART_WAIT_S * 1000
        )
        ready(page)
        quiet(page)
        about = [each for each in loaded if each.url.endswith("/plugins/about/index.js")]
        assert [probe in each.text() for each in about] == [True]
        assert state(page)["problems"] == 0
    finally:
        _stop(process)


def test_ver102_r_a_restart_notice_left_open_is_shown_again_after_a_rebuilds_reload(
    page: Page, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The rebuild's reload would otherwise wipe the notice, and with it the runs the queue lost.
    require_watch()
    site = checkout_site(tmp_path / "site")
    monkeypatch.setenv("PYTHONPATH", str(site / "src"))
    process, found = _start("--dev", "--port", "0", config=tmp_path / "config")
    try:
        url = found.group(1)
        page.goto(url)
        ready(page)
        quiet(page)
        first = boot_of(url)
        change_source(site / "src")
        until(lambda: boot_of(url) not in (None, first), "a new boot", RESTART_WAIT_S)
        page.wait_for_function(NOTICE_SAYS, arg=RESTARTED_ALONE, timeout=WAIT_MS)
        page.evaluate("() => { window.npBeforeRebuild = true; }")
        change_front_end(site)
        page.wait_for_function(
            "() => window.npBeforeRebuild === undefined", timeout=RESTART_WAIT_S * 1000
        )
        ready(page)
        page.wait_for_function(NOTICE_SAYS, arg=RESTARTED_ALONE, timeout=WAIT_MS)
        quiet(page)
        said = [notice for notice in state(page)["notices"] if notice["text"] == RESTARTED_ALONE]
        assert [notice.get("stays") for notice in said] == [True]
        assert state(page)["problems"] == 0
    finally:
        _stop(process)
