"""VER-102 (q): the frame's regions at each width, its folds, its footer and its dock's areas."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

import pytest
from gui_frame import (
    FOCUSED,
    PANES_SITE,
    SERVED,
    STUDY,
    execute,
    new_model,
    pane,
    ready,
    reset_panes,
    state,
)

if TYPE_CHECKING:
    from gui_server import Served, Servers
    from playwright.sync_api import Browser, Page


@pytest.fixture
def tight(servers: Servers) -> Served:
    # The frame's folds and the project's models are written to this file's server alone.
    served = servers.get("charged-tube", PANES_SITE, own="tight")
    reset_panes(served)
    return served


WIDE = {"width": 1280, "height": 800}
SUITE_BUTTONS = (
    "() => [...document.querySelectorAll('[data-region=suites] [data-suite]')].map((e) => "
    "({suite: e.dataset.suite, name: e.getAttribute('aria-label'), "
    "keys: e.getAttribute('aria-keyshortcuts')}))"
)
VIEWS_WIDTH = "() => document.querySelector('[data-region=views]').getBoundingClientRect().width"
REGION_WIDTH = (
    "(name) => document.querySelector(`[data-region=${name}]`)?.getBoundingClientRect().width ?? 0"
)
FOOTER = "[data-region='properties'] .np-Footer"


def _at_defaults(page: Page, url: str, state: Literal["attached", "visible"] = "visible") -> None:
    # In the drawer's widths the properties are drawn hidden until the drawer opens.
    page.goto(url)
    ready(page)
    execute(page, "workspace:reset-layout", {"asked": True})
    execute(page, "app:show-tool", {"item": STUDY, "tool": "panes:served"})
    page.wait_for_selector(f"{SERVED} [data-field='panes.count']", state=state, timeout=10_000)


def _frame_set(page: Page, test: str) -> None:
    page.wait_for_function(
        f"() => {{ const f = window.__nanopnp.state().workspace.frame; return {test}; }}"
    )


def test_ver102_q_at_1280_the_suite_bar_is_52_px_and_the_views_keep_760_px(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    bar = page.evaluate(REGION_WIDTH, "suites")
    rail, properties = (page.evaluate(REGION_WIDTH, name) for name in ("rail", "properties"))
    views = page.evaluate(VIEWS_WIDTH)
    buttons = page.evaluate(SUITE_BUTTONS)
    drawers = page.locator("[data-drawer]").count()
    page.close()
    assert bar == 52
    assert (rail, properties) == (188, 230)
    assert views >= 760
    assert drawers == 0
    assert [each["keys"] for each in buttons] == [f"Control+Alt+{n}" for n in range(1, 7)]


def test_ver102_q_focus_gives_the_views_1200_px_and_a_second_press_undoes_it(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    before = page.evaluate(VIEWS_WIDTH)
    page.keyboard.press("Control+Shift+F")
    _frame_set(page, "f.focus")
    focused = page.evaluate(VIEWS_WIDTH)
    hidden = [page.locator(f"[data-region={name}]").is_hidden() for name in ("rail", "properties")]
    bottom = page.locator("[data-region=bottom]").get_attribute("data-folded")
    page.keyboard.press("Control+Shift+F")
    _frame_set(page, "!f.focus")
    after = page.evaluate(VIEWS_WIDTH)
    page.close()
    assert focused >= 1200
    assert hidden == [True, True]
    assert bottom == "true"
    assert after == before


def test_ver102_q_the_tree_folded_leaves_no_strip_and_four_suites_name_its_counts(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    items: dict[str, list[Any]] = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.items"
    )
    unfolded = page.evaluate(SUITE_BUTTONS)
    views = page.evaluate(VIEWS_WIDTH)
    execute(page, "app:toggle-rail")
    _frame_set(page, "f.rail_folded")
    folded = page.evaluate(SUITE_BUTTONS)
    rail = page.evaluate(REGION_WIDTH, "rail")
    widened = page.evaluate(VIEWS_WIDTH)
    execute(page, "app:toggle-rail")
    _frame_set(page, "!f.rail_folded")
    page.close()
    titles = ["Molecular", "Meso", "Continuum", "Physics", "Study", "Analysis"]

    def counted(kind: str, one: str, more: str) -> str:
        n = len(items.get(kind, []))
        changed = ", changed" if any(each["changed"] for each in items.get(kind, [])) else ""
        blocked = ", blocked" if any(each["refused"] for each in items.get(kind, [])) else ""
        return f", {n} {one if n == 1 else more}{changed}{blocked}"

    assert [each["name"] for each in unfolded] == titles
    assert rail == 0
    assert widened == views + 188 + 4
    assert [each["name"] for each in folded] == [
        f"Molecular{counted('molecular', 'model', 'models')}",
        "Meso",
        f"Continuum{counted('continuum', 'model', 'models')}",
        f"Physics{counted('physics', 'model', 'models')}",
        f"Study{counted('study', 'study', 'studies')}",
        "Analysis",
    ]


def test_ver102_q_the_properties_fold_and_unfold_and_hold_one_head(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    # The form's own sections and tables keep their titles; the pane's heads are its h2 and the
    # item's and tool's heads it held before.
    head = page.locator("[data-region='properties'] h2").all_inner_texts()
    others = page.locator("[data-region='properties'] :is(h1, .np-ItemHead, .np-ToolHead)").count()
    execute(page, "app:toggle-properties")
    _frame_set(page, "f.properties_folded")
    folded = page.locator("[data-region='properties']").is_hidden()
    execute(page, "app:toggle-properties")
    _frame_set(page, "!f.properties_folded")
    unfolded = page.locator("[data-region='properties']").is_visible()
    page.close()
    assert len(head) == 1
    assert others == 0
    assert "charged-tube" in head[0]
    assert "Served" in head[0]
    assert folded
    assert unfolded


def _verdict(page: Page, value: str, tone: str) -> None:
    # Wait for this verdict's tone rather than for any checks note.
    page.evaluate(
        "async (value) => await fetch('api/write/panes/verdict', {method: 'POST', headers: "
        "{'content-type': 'application/json'}, body: JSON.stringify({value})})",
        value,
    )
    page.wait_for_selector(f"{FOOTER} [data-note='checks'][data-tone='{tone}']", timeout=10_000)


IN_PANE = (
    "(selector) => { const pane = document.querySelector('[data-region=properties]')"
    ".getBoundingClientRect();"
    " const box = document.querySelector(selector).getBoundingClientRect();"
    " return box.top >= pane.top && box.bottom <= pane.bottom + 0.5; }"
)


def test_ver102_q_the_primary_action_and_a_passed_verdict_stand_in_the_footer_in_view(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    _verdict(page, "ok", "ok")
    in_form = page.locator(
        f"{SERVED}.np-Tool [data-action='build'], {SERVED}.np-Tool [data-note='checks']"
    )
    moved = in_form.count()
    primary = page.locator(f"{FOOTER} [data-action='build']").get_attribute("data-primary")
    tone = page.locator(f"{FOOTER} [data-note='checks']").get_attribute("data-tone")
    shown = page.locator(f"{FOOTER} [data-note='checks'] > .np-FormNoteBody > .np-FormNoteLine")
    lines = shown.all_inner_texts()
    folded = page.locator(f"{FOOTER} [data-note='checks'] details").text_content() or ""
    last = page.evaluate(
        "() => { const pane = document.querySelector('[data-region=properties]');"
        " return pane.lastElementChild.classList.contains('np-Footer'); }"
    )
    overflows = page.evaluate(
        "() => { const p = document.querySelector('[data-region=properties]');"
        " return p.scrollHeight > p.clientHeight; }"
    )
    at_top = page.evaluate(IN_PANE, f"{FOOTER} [data-action='build']")
    page.evaluate(
        "() => { const p = document.querySelector('[data-region=properties]');"
        " p.scrollTop = p.scrollHeight; }"
    )
    at_end = page.evaluate(IN_PANE, f"{FOOTER} [data-action='build']")
    page.close()
    assert moved == 0
    assert primary == "true"
    assert tone == "ok"
    assert lines == ["First line.", "Second line."]
    assert "Third line." in folded
    assert last
    assert overflows
    assert at_top
    assert at_end


def test_ver102_q_a_refused_verdict_in_the_footer_keeps_its_actions(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    _verdict(page, "refused", "error")
    note = page.locator(f"{FOOTER} [data-note='checks']")
    tone = note.get_attribute("data-tone")
    actions = note.locator("[data-action]").evaluate_all(
        "(each) => each.map((e) => e.dataset.action)"
    )
    note.locator("[data-action='see']").click()
    page.wait_for_function(FOCUSED.replace("?? null", "=== 'panes.count'"), timeout=10_000)
    page.close()
    assert tone == "error"
    assert actions == ["see", "dismiss-checks"]


DRAWER = "[role=dialog][aria-label='Project and properties']"
IN_DRAWER = f"() => document.activeElement?.closest(`{DRAWER}`) !== null"
BOX = (
    "(selector) => { const b = document.querySelector(selector).getBoundingClientRect();"
    " return {left: b.left, right: b.right, top: b.top, bottom: b.bottom, width: b.width}; }"
)


def test_ver102_q_at_900_the_drawer_holds_the_tree_and_properties_over_the_views(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 900, "height": 800})
    _at_defaults(page, tight.url, "attached")
    views = page.evaluate(BOX, "[data-region=views]")
    shut = [page.locator(f"[data-region={name}]").is_visible() for name in ("rail", "properties")]
    page.locator("[data-drawer]").click()
    page.wait_for_selector(DRAWER, timeout=10_000)
    # Measured once the drawer has slid in: a box read under its moving transform is off by a
    # float's last bits.
    page.wait_for_selector(".np-Drawer:not([data-entering])", timeout=10_000)
    held = [
        page.locator(f"{DRAWER} [data-region={name}]").count() for name in ("rail", "properties")
    ]
    drawer = page.evaluate(BOX, DRAWER)
    tree, form = (
        page.evaluate(BOX, f"{DRAWER} [data-region={name}]") for name in ("rail", "properties")
    )
    kept = []
    for _ in range(12):
        page.keyboard.press("Tab")
        kept.append(page.evaluate(IN_DRAWER))
    # The tree would keep Escape to clear its selection; from its selected row Escape still
    # closes the drawer.
    page.locator(f"{DRAWER} [role=row][aria-selected=true]").first.focus()
    page.keyboard.press("Escape")
    page.wait_for_selector(DRAWER, state="detached", timeout=10_000)
    back = page.evaluate("() => document.activeElement?.hasAttribute('data-drawer') ?? false")
    page.close()
    assert views["width"] == 900 - 52
    assert shut == [False, False]
    assert held == [1, 1]
    assert drawer["left"] < views["right"]
    assert drawer["right"] > views["left"]
    # Compared in Chromium's layout unit, 1/64 px: a box's float edges differ below it.
    assert round(tree["right"] * 64) <= round(form["left"] * 64)
    assert (tree["width"], form["width"]) == (188, 230)
    assert all(kept)
    assert back


def test_ver102_q_at_700_the_frame_stacks_with_no_drawer(tight: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 700, "height": 800})
    _at_defaults(page, tight.url)
    boxes = {
        name: page.evaluate(BOX, f"[data-region={name}]")
        for name in ("suites", "rail", "properties", "views")
    }
    drawers = page.locator("[data-drawer]").count()
    wide = page.evaluate("() => document.documentElement.scrollWidth")
    page.close()
    assert boxes["suites"]["width"] == 700
    assert boxes["rail"]["top"] >= boxes["suites"]["bottom"]
    assert boxes["properties"]["top"] >= boxes["rail"]["bottom"]
    assert boxes["views"]["top"] >= boxes["properties"]["bottom"]
    assert boxes["views"]["width"] == 700
    assert drawers == 0
    assert wide <= 700


GROUPS_ARE = "(n) => window.__nanopnp.state().groups.length === n"
TABS = (
    "() => [...document.querySelectorAll('#workspace .lm-TabBar-tab')].map((t) => "
    "[t.querySelector('.lm-TabBar-tabLabel').textContent, t.title])"
)


def _group_of_state(state: dict[str, Any], view: str) -> dict[str, Any]:
    found: dict[str, Any] = next(g for g in state["groups"] if view in g["views"])
    return found


def _group_of(page: Page, view: str) -> dict[str, Any]:
    return _group_of_state(state(page), view)


def _area_menu(page: Page, view_title: str, entry: str) -> None:
    bar = page.locator(
        ".lm-DockPanel-tabBar", has=page.locator(f".lm-TabBar-tab[title='{view_title}']")
    )
    bar.locator(".np-TabMenu").click()
    page.locator(f"[data-area-menu] [role=menuitem]:has-text('{entry}')").click()
    page.wait_for_selector("[data-area-menu]", state="detached", timeout=10_000)


def _areas(page: Page) -> list[tuple[tuple[str, ...], float, float, float, float]]:
    return sorted(
        (tuple(b["views"]), b["left"], b["top"], b["width"], b["height"])
        for b in state(page)["boxes"]
    )


def test_ver102_q_close_view_closes_the_active_view_and_its_area_shows_the_next(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    for n in ("1", "2", "3"):
        execute(page, "panes:open", {"n": n})
    page.wait_for_function(f"() => window.__nanopnp.state().activeView === '{pane('3')}'")
    page.keyboard.press("Control+Alt+W")
    page.wait_for_function(
        f"() => !window.__nanopnp.state().groups.some((g) => g.views.includes('{pane('3')}'))"
    )
    after = state(page)
    page.close()
    assert len(after["groups"]) == 1
    assert after["activeView"] == after["groups"][0]["active"]
    assert after["activeView"] in (pane("1"), pane("2"))


def test_ver102_q_next_group_activates_the_next_areas_view_and_comes_round(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    for n in ("1", "2"):
        execute(page, "panes:open", {"n": n})
    execute(page, "workspace:split-right")
    page.wait_for_function(GROUPS_ARE, arg=2)
    start = state(page)
    page.keyboard.press("Control+Alt+G")
    page.wait_for_function(
        "(view) => window.__nanopnp.state().activeView !== view", arg=start["activeView"]
    )
    moved = state(page)["activeView"]
    page.keyboard.press("Control+Alt+G")
    page.wait_for_function("(view) => window.__nanopnp.state().activeView !== view", arg=moved)
    back = state(page)["activeView"]
    page.close()
    other = next(g for g in start["groups"] if start["activeView"] not in g["views"])
    assert moved == other["active"]
    assert back == start["activeView"]


def test_ver102_q_a_tab_bars_menu_splits_maximises_restores_and_closes_the_others(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    for n in ("1", "2"):
        execute(page, "panes:open", {"n": n})
    _area_menu(page, "Pane 2", "Split to the right")
    page.wait_for_function(GROUPS_ARE, arg=2)
    split = state(page)
    before = _areas(page)
    _area_menu(page, "Pane 2", "Maximise the area")
    page.wait_for_function(GROUPS_ARE, arg=1)
    maximised = state(page)
    views = page.evaluate(VIEWS_WIDTH)
    _area_menu(page, "Pane 2", "Restore the areas")
    page.wait_for_function(GROUPS_ARE, arg=2)
    restored = _areas(page)
    _area_menu(page, "Pane 1", "Close the other views")
    page.wait_for_function(
        f"() => window.__nanopnp.state().groups.find((g) => g.views.includes('{pane('1')}'))"
        ".views.length === 1"
    )
    closed = _group_of(page, pane("1"))
    page.close()
    assert _group_of_state(split, pane("2"))["views"] == [pane("2")]
    assert maximised["groups"] == [{"views": [pane("2")], "active": pane("2")}]
    assert maximised["boxes"][0]["width"] >= views - 2 * 8
    # The arrangement saved meanwhile is the whole one.
    assert "split" in maximised["shownDock"]
    assert restored == before
    assert closed == {"views": [pane("1")], "active": pane("1")}


def test_ver102_q_a_tab_names_no_item_while_one_items_views_are_open_and_each_its_own_after(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    new_model(page, "physics", "second")
    for n in ("a", "b"):
        execute(page, "panes:open", {"n": n, "item": STUDY})
    page.wait_for_function(
        "() => document.querySelector(\".lm-TabBar-tab[title='Pane b, charged-tube']\")"
    )
    one = dict(page.evaluate(TABS))
    execute(page, "panes:open", {"n": "c", "item": "physics/second"})
    page.wait_for_function(
        "() => document.querySelector(\".lm-TabBar-tab[title='Pane c, second']\")"
    )
    page.wait_for_function(
        "() => [...document.querySelectorAll('.lm-TabBar-tabLabel')]"
        ".some((e) => e.textContent === 'Pane a, charged-tube')"
    )
    two = dict(page.evaluate(TABS))
    page.close()
    # Study's own view of the study stands beside the panes: every view shown is of one item.
    assert one == {
        "Case": "Case, charged-tube",
        "Pane served study/charged-tube": "Pane served study/charged-tube",
        "Pane a": "Pane a, charged-tube",
        "Pane b": "Pane b, charged-tube",
    }
    assert two == {
        "Case, charged-tube": "Case, charged-tube",
        "Pane served study/charged-tube": "Pane served study/charged-tube",
        "Pane a, charged-tube": "Pane a, charged-tube",
        "Pane b, charged-tube": "Pane b, charged-tube",
        "Pane c, second": "Pane c, second",
    }
