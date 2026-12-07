"""VER-102: the rebuilt workbench's frame loads, and keeps a state per tab and the workspace."""

from __future__ import annotations

import json
import os
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlsplit

import pytest
import yaml
from test_gui_screens import CLI, _launch, _start, _stop
from test_gui_workbench import require_front_end

from nanopnp.gui.web.glossary import GLOSSARY
from nanopnp.gui.web.states import STATES
from nanopnp.io.project import PROJECT_FILENAME

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page

READY_WAIT_MS = 90_000
READY = "() => document.body.dataset.ready === 'true' || document.body.dataset.ready === 'failed'"
IDLE_S = 10
SAVED_WAIT_S = 2.0

PANES_PACKAGE = "nanopnp-fixture-panes"
PANES_SOURCE = """
from pathlib import Path


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin("panes", Path(__file__).parent / "panes_front", api=0)
"""
PANES_MODULE = """export default {
  name: "panes",
  api: 0,
  activate(workbench) {
    workbench.views.register({
      kind: "panes:pane",
      title: (context) => `Pane ${context.subject.n}`,
      mount(element, context) {
        element.textContent = `pane ${context.subject.n}`;
        return { dispose: () => element.replaceChildren() };
      },
    });
    workbench.commands.register({
      id: "panes:open",
      label: "Open a pane",
      run: (args) => workbench.views.open("panes:pane", { n: String(args.n) }),
    });
  },
};
"""


@dataclass(frozen=True)
class Served:
    url: str
    origin: str


@pytest.fixture(scope="module")
def site(
    tmp_path_factory: pytest.TempPathFactory, extension_distribution: Callable[..., Path]
) -> Path:
    require_front_end()
    folder = tmp_path_factory.mktemp("site")
    extension_distribution(folder, package=PANES_PACKAGE, version="1.0", source=PANES_SOURCE)
    front = folder / "panes_front"
    front.mkdir()
    (front / "index.js").write_text(PANES_MODULE, encoding="utf-8")
    return folder


@contextmanager
def _serve(site: Path, state: str, tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    paths = [str(site), *filter(None, [os.environ.get("PYTHONPATH")])]
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("PYTHONPATH", os.pathsep.join(paths))
        config = tmp_path_factory.mktemp(f"config-{state}")
        process, found = _start("--next", "--state", state, entry=CLI, config=config)
    parts = urlsplit(found.group(1))
    try:
        yield Served(found.group(1), f"{parts.scheme}://{parts.netloc}")
    finally:
        _stop(process)


@pytest.fixture(scope="module")
def charged(site: Path, tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        yield served


@pytest.fixture(scope="module")
def browser() -> Iterator[Browser]:
    handle, chromium = _launch()
    yield chromium
    chromium.close()
    handle.stop()


def _ready(page: Page) -> None:
    page.wait_for_function(READY, timeout=READY_WAIT_MS)
    error = page.evaluate("() => window.__nanopnp.error")
    assert page.evaluate("() => document.body.dataset.ready") == "true", error


def _state(page: Page) -> dict[str, Any]:
    found: dict[str, Any] = page.evaluate("() => window.__nanopnp.state()")
    return found


def _execute(page: Page, command: str, args: dict[str, Any] | None = None) -> None:
    page.evaluate("([id, args]) => window.__nanopnp.execute(id, args)", [command, args or {}])


@pytest.mark.parametrize("state", STATES)
def test_ver102_a_each_state_loads_the_frame_with_no_error_and_no_request_outside(
    state: str, site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    errors: list[str] = []
    requests: list[str] = []
    with _serve(site, state, tmp_path_factory) as served:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("request", lambda request: requests.append(request.url))
        page.goto(served.url)
        _ready(page)
        regions = page.evaluate(
            "() => [...document.querySelectorAll('[data-region]')].map((e) => e.dataset.region)"
        )
        page.close()
        assert errors == []
        assert {"title", "suites", "views", "properties", "bottom"} <= set(regions)
        assert [url for url in requests if not url.startswith(f"{served.origin}/")] == []


def test_ver102_b_two_tabs_keep_their_selections_over_a_reload_and_idle_send_nothing(
    charged: Served, browser: Browser
) -> None:
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    first, second = context.new_page(), context.new_page()
    for page, item in ((first, "study/charged-tube"), (second, "molecular/charged-tube")):
        page.goto(charged.url)
        _ready(page)
        page.locator(f"[data-item='{item}']").click()
        page.wait_for_function(f"() => window.__nanopnp.state().selection === '{item}'")
    for page in (first, second):
        page.reload()
        _ready(page)
    selections = (_state(first)["selection"], _state(second)["selection"])
    page = first
    page.wait_for_timeout(1000)
    sent: list[str] = []
    page.on("request", lambda request: sent.append(request.url))
    page.wait_for_timeout(IDLE_S * 1000)
    context.close()
    assert selections == ("study/charged-tube", "molecular/charged-tube")
    assert sent == []


def test_ver102_c_splits_a_moved_tab_and_a_moved_separator_come_back_and_stand_in_the_file(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    for n in (1, 2, 3, 4):
        _execute(page, "panes:open", {"n": n})
    _execute(page, "workspace:split-right")
    _execute(page, "panes:open", {"n": 2})
    _execute(page, "workspace:split-down")
    _execute(page, "panes:open", {"n": 1})
    _execute(page, "workspace:move-to-next")
    separator = page.locator("#workspace > .lm-DockPanel-handle[role='separator']:visible").first
    separator.focus()
    separator.press("ArrowRight")
    separator.press("ArrowRight")
    time.sleep(SAVED_WAIT_S)
    before = _state(page)
    root = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    page.reload()
    _ready(page)
    after = _state(page)
    page.close()
    saved = yaml.safe_load((Path(root) / PROJECT_FILENAME).read_text(encoding="utf-8"))

    def areas(state: dict[str, Any]) -> list[tuple[tuple[str, ...], float, float, float, float]]:
        return sorted(
            (tuple(b["views"]), b["left"], b["top"], b["width"], b["height"])
            for b in state["boxes"]
        )

    assert len(before["groups"]) == 3
    assert any(len(group["views"]) >= 2 for group in before["groups"])
    assert areas(after) == areas(before)
    assert after["groups"] == before["groups"]
    shown = json.loads(json.dumps(before["shownDock"]))
    assert saved["workspace"]["dock"][before["suite"]] == shown


TERMS = "() => [...document.querySelectorAll('[data-term]')].map((e) => e.dataset.term)"
MARKED_SCREENS = (
    ("empty", None),
    ("charged-tube", "app:help"),
    ("charged-tube", "app:settings"),
    ("charged-tube", "app:import-case"),
    ("charged-tube", "app:export"),
    ("charged-tube", "app:show-problems"),
)


def test_ver102_h_each_glossary_marker_names_a_listed_term_and_opens_its_entry(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    listed = {term.id for term in GLOSSARY}
    found: dict[tuple[str, str | None], list[str]] = {}
    pressed: dict[str, str | None] = {}
    opened: dict[str, str | None] = {}
    for state in ("empty", "charged-tube"):
        with _serve(site, state, tmp_path_factory) as served:
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.goto(served.url)
            _ready(page)
            for shown, command in MARKED_SCREENS:
                if shown != state:
                    continue
                if command is not None:
                    page.keyboard.press("Escape")
                    _execute(page, command)
                    page.wait_for_timeout(300)
                found[(state, command)] = page.evaluate(TERMS)
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)
            marker = page.locator("[data-term]:visible").first
            pressed[state] = marker.get_attribute("data-term")
            marker.click()
            page.wait_for_selector("[data-glossary].np-At", timeout=5000)
            opened[state] = page.locator("[data-glossary].np-At").get_attribute("data-glossary")
            page.close()
    assert {term for terms in found.values() for term in terms} <= listed
    assert [screen for screen, terms in found.items() if not terms] == []
    assert opened == pressed
    assert None not in pressed.values()
