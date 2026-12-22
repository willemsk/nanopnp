"""VER-102 (r), VER-78 (k): the frame over a cut stream, restart or rebuild; reads, boxes, log."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml

from tests.gui.gui_frame import (
    FOCUSED,
    NOTICE_SAYS,
    OPEN_DIALOG,
    PANES_SITE,
    SERVED,
    WAIT_MS,
    api,
    charged,
    execute,
    field,
    new_model,
    pane,
    project_root,
    ready,
    reset_panes,
    served_form,
    state,
    writes,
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

__all__ = ["charged"]


@pytest.fixture
def robust(servers: Servers) -> Served:
    # The fixture's values and the project's models are written to this file's server alone; no
    # two of its tests write one model.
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
        page.on("response", lambda response: loaded.append(response))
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


def test_ver102_r_a_served_write_reads_its_form_once_and_the_tree_its_states_once_a_suite(
    robust: Served, page: Page
) -> None:
    served_form(page, robust.url)
    quiet(page)
    reads: list[str] = []
    page.on("request", lambda request: reads.append(api(request.url)))
    count = page.locator(COUNT)
    count.fill("4")
    count.press("Enter")
    page.wait_for_function(
        f"() => document.querySelector(`{SERVED} [data-note='counted']`)"
        "?.textContent.includes('The count is 4 nm.')",
        timeout=WAIT_MS,
    )
    quiet(page)
    sets = [n for n, read in enumerate(reads) if read == "api/write/panes/set"]
    after = reads[sets[0] :] if sets else []
    states = [read for read in after if read.startswith("api/read/") and read.endswith("/states")]
    assert len(sets) == 1
    assert after.count("api/read/panes/form") == 1
    assert "api/read/panes/states" in states
    assert sorted(states) == sorted(set(states)), states


def test_ver102_r_the_projects_name_holds_the_trees_one_plus_and_it_makes_a_study(
    charged: Served, page: Page
) -> None:
    # The models are made in the Library (WB-134), so the tree heads no kind of model.
    page.goto(charged.url)
    ready(page)
    heads = page.evaluate(
        "() => [...document.querySelectorAll('[data-region=rail] .np-RowHead')].map((head) => "
        "head.querySelector('.np-HeadAdd:not(.np-RowMenu)')?.getAttribute('aria-label') ?? null)"
    )
    assert heads == ["New study"]


def _selected(page: Page, item: str) -> None:
    page.wait_for_function(
        "(item) => window.__nanopnp.state().selection === item", arg=item, timeout=WAIT_MS
    )


def test_ver102_r_a_models_clone_and_rename_show_in_the_tree_and_the_study_follows(
    robust: Served, page: Page
) -> None:
    page.goto(robust.url)
    ready(page)
    kept = pane("kept", "continuum/charged-tube")
    execute(page, "panes:open", {"n": "kept", "item": "continuum/charged-tube"})
    page.wait_for_function(
        "(id) => window.__nanopnp.state().groups.some((g) => g.views.includes(id))", arg=kept
    )
    execute(page, "app:clone-model", {"item": "physics/charged-tube"})
    dialog = page.locator("[role=dialog]")
    filled = dialog.get_by_role("textbox", name="Name").input_value()
    dialog.get_by_role("textbox", name="Name").fill("cloned")
    dialog.get_by_role("button", name="Clone", exact=True).click()
    _selected(page, "physics/cloned")
    page.wait_for_selector("[data-item='physics/cloned']", timeout=WAIT_MS)
    cloned = page.locator("[data-item='physics/cloned']").count()
    execute(page, "app:rename-model", {"item": "continuum/charged-tube"})
    dialog.get_by_role("textbox", name="Name").fill("renamed")
    dialog.get_by_role("button", name="Rename", exact=True).click()
    _selected(page, "continuum/renamed")
    page.wait_for_selector("[data-item='continuum/charged-tube']", state="detached")
    page.wait_for_selector("[data-item='continuum/renamed']", timeout=WAIT_MS)
    views = [view for group in state(page)["groups"] for view in group["views"]]
    root = project_root(page)
    study = yaml.safe_load((root / "studies" / "charged-tube.yaml").read_text(encoding="utf-8"))
    assert filled == "charged-tube-copy"
    assert cloned == 1
    assert Path(study["models"]["continuum"]).stem == "renamed"
    assert kept not in views


def test_ver102_r_deleting_a_model_in_use_is_refused_naming_its_study(
    robust: Served, page: Page
) -> None:
    page.goto(robust.url)
    ready(page)
    execute(page, "app:delete-model", {"item": "physics/charged-tube"})
    refusal = "charged-tube is used by the study charged-tube."
    page.wait_for_function(NOTICE_SAYS, arg=refusal, timeout=WAIT_MS)
    asked = page.get_by_role("alertdialog").count()
    root = project_root(page)
    assert asked == 0
    assert (root / "models" / "physics" / "charged-tube.yaml").is_file()


SETTING = (
    "async (value) => (await fetch('api/write/frame/setting', {method: 'POST', headers: "
    "{'content-type': 'application/json'}, body: JSON.stringify({id: 'confirm', value})})).ok"
)


def test_ver102_r_deleting_an_unused_model_asks_first_cancel_focused_with_the_questions_off(
    robust: Served, page: Page
) -> None:
    page.goto(robust.url)
    ready(page)
    new_model(page, "physics", "spare")
    off = page.evaluate(SETTING, False)
    try:
        page.reload()
        ready(page)
        execute(page, "app:show-item", {"item": "physics/spare"})
        page.wait_for_selector("[data-item='physics/spare']", timeout=WAIT_MS)
        execute(page, "app:delete-model", {"item": "physics/spare"})
        dialog = page.get_by_role("alertdialog")
        dialog.wait_for(timeout=WAIT_MS)
        title = dialog.get_by_role("heading").inner_text()
        focused = page.evaluate("() => document.activeElement?.textContent ?? null")
        dialog.get_by_role("button", name="Delete", exact=True).click()
        page.wait_for_selector("[data-item='physics/spare']", state="detached", timeout=WAIT_MS)
        root = project_root(page)
    finally:
        page.evaluate(SETTING, None)
    assert off
    assert title == "Delete the physics model spare?"
    assert focused == "Cancel"
    assert not (root / "models" / "physics" / "spare.yaml").exists()


SALT = f"{field('panes.salt')} input"


def _field_writes(page: Page, field: str, after: int) -> list[Any]:
    # The values the fixture's write received for one field, after the first `after` writes.
    return [each["value"] for each in writes(page, after)[after:] if each["field"] == field]


def _shows(page: Page, box: str, text: str) -> None:
    page.wait_for_function(
        "([box, text]) => document.querySelector(box)?.value === text",
        arg=[box, text],
        timeout=WAIT_MS,
    )


def test_ver102_r_numbers_typed_with_a_power_or_a_unit_reach_the_write_as_typed(
    robust: Served, page: Page
) -> None:
    served_form(page, robust.url)
    before = len(writes(page, 0))
    page.locator(COUNT).fill("1e-6")
    page.locator(COUNT).press("Enter")
    _shows(page, COUNT, "0.000001")
    page.locator(SALT).fill("100 mM")
    page.locator(SALT).press("Enter")
    _shows(page, SALT, "0.1")
    counts = _field_writes(page, "panes.count", before)
    salts = _field_writes(page, "panes.salt", before)
    assert counts == ["1e-6"]
    assert salts == ["100 mM"]


def test_ver102_r_an_optional_number_emptied_is_removed(robust: Served, page: Page) -> None:
    served_form(page, robust.url)
    first = len(writes(page, 0))
    page.locator(COUNT).fill("6")
    page.locator(COUNT).press("Enter")
    _shows(page, COUNT, "6")
    # The box shows the text typed before its write ends.
    until(lambda: _field_writes(page, "panes.count", first) == ["6"], "the count written")
    before = len(writes(page, 0))
    page.locator(COUNT).fill("")
    page.locator(COUNT).press("Enter")
    # The note the count adds goes once the form is read again with no count.
    page.wait_for_selector(f"{SERVED} [data-note='counted']", state="detached", timeout=WAIT_MS)
    shown = page.locator(COUNT).input_value()
    sent = _field_writes(page, "panes.count", before)
    assert sent == [None]
    assert shown == ""


def test_ver102_r_enter_then_leaving_the_box_writes_once_and_escape_restores_it(
    robust: Served, page: Page
) -> None:
    served_form(page, robust.url)
    before = len(writes(page, 0))
    page.locator(COUNT).fill("8")
    page.locator(COUNT).press("Enter")
    page.locator(COUNT).press("Tab")
    _shows(page, COUNT, "8")
    page.locator(COUNT).fill("9")
    page.locator(COUNT).press("Escape")
    restored = page.locator(COUNT).input_value()
    page.locator(COUNT).press("Tab")
    quiet(page)
    sent = _field_writes(page, "panes.count", before)
    assert sent == ["8"]
    assert restored == "8"


def test_ver102_r_a_fields_label_focuses_its_box(robust: Served, page: Page) -> None:
    served_form(page, robust.url)
    page.locator(f"{field('panes.count')} .np-Label").click()
    focused = page.evaluate(FOCUSED)
    tag = page.evaluate("() => document.activeElement?.tagName ?? null")
    assert focused == "panes.count"
    assert tag == "INPUT"


PALETTE_KEYS = "() => [...document.querySelectorAll('[role=option]')].map((e) => e.dataset.key)"


def test_ver102_r_the_palette_lists_no_internal_command_and_finds_a_setting_by_a_keyword(
    charged: Served, page: Page
) -> None:
    page.goto(charged.url)
    ready(page)
    execute(page, "app:palette")
    page.wait_for_selector("[role=option]", timeout=WAIT_MS)
    listed = page.evaluate(PALETTE_KEYS)
    page.keyboard.type("cache")
    page.wait_for_selector("[role=option][data-key='setting:store_cap_gb']", timeout=WAIT_MS)
    page.keyboard.press("Enter")
    page.wait_for_selector("[data-field='store_cap_gb']", timeout=WAIT_MS)
    searched = page.get_by_role("searchbox", name="Search the settings").input_value()
    assert not {"app:show-field", "app:show-tool", "app:ask"} & set(listed)
    assert "app:settings" in listed
    assert searched == "Store size cap (GB)"


def test_ver102_r_a_dialog_submits_on_enter(robust: Served, page: Page) -> None:
    page.goto(robust.url)
    ready(page)
    execute(page, "app:new-model", {"kind": "continuum"})
    page.locator("[role=dialog]").get_by_role("textbox", name="Name").fill("entered")
    page.keyboard.press("Enter")
    _selected(page, "continuum/entered")
    open_dialogs = page.evaluate(OPEN_DIALOG)
    root = project_root(page)
    assert open_dialogs == 0
    assert (root / "models" / "continuum" / "entered.yaml").is_file()


LOG_ROWS = (
    "() => [...document.querySelectorAll('[data-region=bottom] .np-LogLine')]"
    ".map((e) => e.textContent.trim())"
)
# The page's clipboard, kept in the page: a copy writes its text there to be read back.
CLIPBOARD = (
    "window.__copied = [];"
    "Object.defineProperty(navigator, 'clipboard', {configurable: true, value: "
    "{writeText: async (text) => { window.__copied.push(text); }}});"
)


def test_ver102_r_the_log_finds_a_typed_word_and_copies_the_lines_shown(
    charged: Served, page: Page
) -> None:
    page.add_init_script(CLIPBOARD)
    page.goto(charged.url)
    ready(page)
    execute(page, "app:show-log")
    page.wait_for_selector("[data-region=bottom] .np-LogLine", timeout=WAIT_MS)
    every = page.evaluate(LOG_ROWS)
    page.get_by_role("searchbox", name="Find in the log").fill("queued")
    page.wait_for_function(f"(n) => ({LOG_ROWS})().length < n", arg=len(every), timeout=WAIT_MS)
    found = page.evaluate(LOG_ROWS)
    page.get_by_role("button", name="Copy the lines shown").click()
    page.wait_for_function("() => window.__copied.length === 1", timeout=WAIT_MS)
    copied = page.evaluate("() => window.__copied[0]").split("\n")
    assert found
    assert all("queued" in row.lower() for row in found)
    assert copied == found
