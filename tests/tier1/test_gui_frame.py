"""VER-102: the rebuilt workbench's frame loads, and keeps a state per tab and the workspace."""

from __future__ import annotations

import base64
import json
import os
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal
from urllib.parse import quote, unquote, urlsplit

import pytest
import yaml
from gui_physics import field as physics_field
from gui_physics import root as physics_root
from gui_physics import select_tool, show_physics
from gui_server import (
    CLI,
    STOP_WITHIN_S,
    _launch,
    _start,
    _status,
    _stop,
    require_front_end,
)

from nanopnp.gui.web.glossary import GLOSSARY
from nanopnp.gui.web.settings import SETTINGS_FILENAME
from nanopnp.gui.web.states import STATES
from nanopnp.io.project import PROJECT_FILENAME

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page, Route

READY_WAIT_MS = 90_000
READY = "() => document.body.dataset.ready === 'true' || document.body.dataset.ready === 'failed'"
IDLE_S = 10
VIEWS_DRAWN = (
    "() => [...document.querySelectorAll('[data-view-id]')]"
    ".every((node) => (window.__nanopnp.state().revs[node.dataset.viewId] ?? 0) >= 1)"
)
SAVED_WAIT_S = 2.0

PANES_PACKAGE = "nanopnp-fixture-panes"
PANES_SOURCE = r"""
import base64
from pathlib import Path

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.workbench.forms import (
    Action, Choice, FormField, FormNote, FormSection, FormTable, ServedForm, TableRow,
)
from nanopnp.io.variables import typed_number

VALUES = {}
WRITES = []
SHOWN = []


def form(context, item, tool):
    if tool == "panes:node":
        shown = FormField(id="panes.node", label="Node", kind="text", value=item or "none")
        return ServedForm(sections=[FormSection(fields=[shown])]).model_dump(mode="json")
    if tool == "panes:other":
        label = FormField(id="panes.label", label="Label", kind="text", value="a")
        shaped = [
            FormField(id=f"panes.{kind}", label=kind.title(), kind=kind,
                      value=VALUES.get(f"panes.{kind}", default), default=default, resets=True,
                      changed=None if VALUES.get(f"panes.{kind}", default) == default else "value",
                      **extra)
            for kind, default, extra in (
                ("slider", 2, {"min": 0, "max": 10, "unit": "nm"}),
                ("range", [1, 8], {"min": 0, "max": 10}),
                ("multi", ["a"], {"choices": [
                    Choice(value="a", label="A"), Choice(value="b", label="B"),
                    Choice(value="c", label="C", held="C needs flow."),
                ]}),
                ("code", "a: 1", {"lines": 4}),
                ("colour", "#5b3fd6", {}),
            )
        ]
        section = FormSection(fields=[label, *shaped])
        return ServedForm(sections=[section]).model_dump(mode="json")
    if tool == "panes:file":
        chosen = FormField(
            id="panes.file", label="Structure", kind="file", value=VALUES.get("panes.file"),
            accepts=[".pdb"], folder=str(context.project.root),
        )
        made = Action(id="make", label="Make")
        dropped = Action(id="discard", label="Discard…", confirm="The values set are lost.")
        moved = Action(id="show", label="Show")
        section = FormSection(fields=[chosen], actions=[made, dropped, moved])
        return ServedForm(sections=[section]).model_dump(mode="json")
    count = VALUES.get("panes.count")
    fields = [
        FormField(
            id="panes.count", label="Count", kind="number", value=count, unit="nm",
            hint=r"Empty: as $\lambda_D$.", resets=True,
            changed=None if count is None else "value",
        ),
        FormField(
            id="panes.salt", label="Salt", kind="number", value=VALUES.get("panes.salt"), unit="M",
        ),
        FormField(
            id="panes.held", label="Held", kind="toggle", value=True, held="The model holds it.",
        ),
        FormField(
            id="panes.mode", label="Mode", kind="choice", value="a",
            choices=[
                Choice(value="a", label="A"), Choice(value="b", label="B", held="B needs flow."),
            ],
        ),
        FormField(
            id="panes.aside", label="Aside", kind="text", value="x", aside="Not applied here.",
        ),
        FormField(id="panes.blocks", label="Blocks", kind="number", value=1, refusal="It blocks.",
                  tone="blocks"),
        FormField(id="panes.preview", label="Preview", kind="number", value=2, refusal="It warns.",
                  tone="preview"),
    ]
    note = FormNote(
        id="status", tone="warning", title="Changed", lines=["The value warns."],
        actions=[Action(id="undo", label="Undo"), Action(id="dismiss", label="Dismiss")],
    )
    rows = [
        TableRow(id="one", label="One", lines=["first"], pressed=True,
                 actions=[Action(id="pick:one", label="Pick")]),
        TableRow(id="two", label="Two", pressed=False,
                 actions=[Action(id="pick:two", label="Pick")]),
    ]
    table = FormTable(id="rows", title="Rows", columns=["Row"], rows=rows)
    parts = [
        TableRow(id=name, label=name.title(), group=group, fields=[
            FormField(id=f"panes.parts.{name}", label=f"{name.title()} size", kind="number",
                      value=1, unit="nm"),
        ])
        for name, group in (("alpha", "Domains"), ("beta", "Domains"), ("gamma", "Boundaries"))
    ]
    grouped = FormTable(id="parts", title="Parts", columns=["Part", "Size"], rows=parts)
    actions = [
        Action(id="build", label="Build", primary=True),
        Action(id="cancel", label="Cancel", held="Nothing is building."),
    ]
    notes = [note]
    if VALUES.get("verdict") == "ok":
        notes.append(FormNote(id="checks", tone="ok", verdict=True, title="Checks passed",
                              lines=["First line.", "Second line.", "Third line."]))
    elif VALUES.get("verdict") == "refused":
        notes.append(FormNote(
            id="checks", tone="error", verdict=True, title="Refused",
            lines=["A check refused the value."], detail=["The library's own words."],
            actions=[Action(id="see", label="Show the count", field="panes.count"),
                     Action(id="dismiss-checks", label="Dismiss")],
        ))
    if count is not None:
        notes.append(FormNote(id="counted", tone="info", title="Counted",
                              lines=[f"The count is {count} nm.", "A second line."]))
    section = FormSection(
        title="Values", notes=notes, fields=fields, tables=[table, grouped], actions=actions
    )
    return ServedForm(sections=[section]).model_dump(mode="json")


def states(context, item=""):
    if not item:
        return {f"study/{name}": states(context, f"study/{name}")
                for name in context.project.items("study")}
    state = VALUES.get("state", "empty")
    return {
        "panes:served": {"state": state, "word": f"word {state}"},
        "panes:other": {"state": "none", "word": "nothing built"},
    }


def set_state(context, value):
    VALUES["state"] = value
    context.changed("panes:form")


def set_verdict(context, value):
    VALUES["verdict"] = value
    context.changed("panes:form")


def set_value(
    context, root, item, tool, field=None, value=None, reset=False, action=None, file=None
):
    # A file sent is an upload, closed once the write returns: its bytes are kept as base64.
    sent = None if file is None else {
        "name": file.name, "data": base64.b64encode(file.open().read()).decode("ascii")
    }
    WRITES.append({"root": root, "item": item, "tool": tool, "field": field, "value": value,
                   "reset": reset, "action": action, "file": sent})
    if action == "make":
        return {"select": f"molecular/{context.project.items('molecular')[0]}"}
    if action == "show":
        return {"select": f"physics/{context.project.items('physics')[0]}",
                "tool": "physics:conditions"}
    if field in ("panes.slider", "panes.range", "panes.multi", "panes.code", "panes.colour"):
        if reset:
            VALUES.pop(field, None)
        else:
            VALUES[field] = value
    elif field == "panes.file":
        VALUES[field] = value if file is None else file.name
    elif field == "panes.salt" and value is None:
        VALUES.pop(field, None)
    elif field == "panes.salt":
        VALUES[field] = float(typed_number(str(value), "electrolyte.concentration_M"))
    elif field == "panes.count" and (reset or value is None):
        VALUES.pop(field, None)
    elif field == "panes.count":
        number = typed_number(str(value))
        if number is None or number < 0:
            raise InvalidValueError("A count is not negative.")
        VALUES[field] = int(number) if number.denominator == 1 else float(number)
    context.changed("panes:form")


def tree(context):
    nodes = [
        {"id": "panes/things:one", "label": "One", "icon": "run", "tool": "panes:node",
         "mark": "warning", "word": "two deviations",
         "actions": [{"id": "drop", "label": "Delete", "confirm": "One is lost."}],
         "nodes": [{"id": "panes/things:inner", "label": "Inner", "tool": "panes:node"}]},
    ]
    if VALUES.get("added"):
        nodes.append(
            {"id": "panes/things:two", "label": "Two", "icon": "map", "tool": "panes:node"}
        )
    if VALUES.get("dropped"):
        nodes = nodes[1:]
    return {
        "branches": [{"id": "things", "title": "Things", "nodes": nodes,
                      "add": {"id": "add", "label": "Add a thing"}}],
        "empty": None,
    }


def tree_act(context, root, node, action):
    WRITES.append({"root": root, "node": node, "action": action})
    if action == "add":
        VALUES["added"] = True
        context.changed("panes:tree")
        return {"select": "panes/things:two"}
    if action == "drop":
        VALUES["dropped"] = True
        context.changed("panes:tree")
    return None


def writes(context):
    return WRITES


def shown(context, root, item, tool):
    SHOWN.append({"root": root, "item": item, "tool": tool})


def shown_list(context):
    return SHOWN


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin(
        "panes", Path(__file__).parent / "panes_front", api=0,
        reads={
            "form": form, "writes": writes, "states": states, "shown": shown_list, "tree": tree,
        },
        writes={
            "set": set_value, "state": set_state, "shown": shown, "verdict": set_verdict,
            "act": tree_act,
        },
    )
"""
PANES_MODULE = """export default {
  name: "panes",
  api: 0,
  activate(workbench) {
    workbench.views.register({
      kind: "panes:pane",
      title: (context) =>
        context.subject.item
          ? `Pane ${context.subject.n}, ${context.subject.item.split("/")[1]}`
          : `Pane ${context.subject.n}`,
      mount(element, context) {
        element.textContent = `pane ${context.subject.n}`;
        return { dispose: () => element.replaceChildren() };
      },
    });
    workbench.commands.register({
      id: "panes:open",
      label: "Open a pane",
      run: (args) =>
        workbench.views.open(
          "panes:pane",
          args.item ? { n: String(args.n), item: String(args.item) } : { n: String(args.n) },
        ),
    });
    workbench.views.register({
      kind: "panes:board",
      title: () => "Board",
      mount(element) {
        element.textContent = "nothing said";
        const stop = workbench.bus.on("panes:said", (value) => {
          element.textContent = String(value);
        });
        return { dispose: stop };
      },
    });
    workbench.bottom.register({
      id: "panes:board", title: "Board", suite: "physics", view: { kind: "panes:board" },
    });
    window.__panesRun = [];
    workbench.commands.register({
      id: "panes:say",
      label: "Say on the board",
      menu: "help",
      run: () => workbench.bus.publish("panes:said", "said by the menu"),
    });
    workbench.commands.register({
      id: "panes:mark",
      label: "Mark this model",
      items: ["continuum"],
      run: (args) => void window.__panesRun.push(args.item),
    });
    workbench.commands.register({
      id: "panes:retitle",
      label: "Name a pane anew",
      hidden: true,
      run: (args) => workbench.views.retitle(String(args.view), String(args.title)),
    });
    workbench.trees.register({
      suite: "analysis", read: "tree", write: "act", topics: ["panes:tree"],
    });
    workbench.tools.register({
      id: "panes:node",
      suite: "analysis",
      title: "Node",
      topics: ["panes:tree"],
      served: { read: "form", write: "set" },
      views: (item) => [{ kind: "panes:pane", subject: { n: `node ${item}`, item: String(item) } }],
    });
    for (const [noun, title, paths] of [
      ["served", "Served", ["panes.count", "panes.held", "panes.mode", "panes.parts"]],
      ["other", "Other", ["panes.label"]],
      ["file", "File", ["panes.file"]],
    ]) {
      workbench.tools.register({
        id: `panes:${noun}`,
        suite: "study",
        title,
        paths,
        topics: ["panes:form"],
        served:
          noun === "file"
            ? { read: "form", write: "set", states: "states", shown: "shown" }
            : { read: "form", write: "set", states: "states" },
        views: (item) =>
          noun === "file"
            ? [
                { kind: "panes:pane", subject: { n: `file ${item}` } },
                { kind: "panes:pane", subject: { n: `beside ${item}` }, beside: "right" },
                { kind: "panes:pane", subject: { n: `under ${item}` }, beside: "down" },
              ]
            : [{ kind: "panes:pane", subject: { n: `${noun} ${item}` } }],
      });
    }
  },
};
"""


@dataclass(frozen=True)
class Served:
    url: str
    origin: str
    config: Path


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
        process, found = _start("--state", state, entry=CLI, config=config)
    parts = urlsplit(found.group(1))
    try:
        yield Served(found.group(1), f"{parts.scheme}://{parts.netloc}", config)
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
        page.locator(f".np-Row[data-item='{item}']").click()
        page.wait_for_function(f"() => window.__nanopnp.state().selection === '{item}'")
    for page in (first, second):
        page.reload()
        _ready(page)
    selections = (_state(first)["selection"], _state(second)["selection"])
    page = first
    page.wait_for_function(VIEWS_DRAWN, timeout=READY_WAIT_MS)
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


def test_ver102_d_the_refused_state_lists_its_refusal_among_the_problems(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "refused", tmp_path_factory) as served:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(served.url)
        _ready(page)
        listed = page.evaluate(
            "async () => (await (await fetch('api/read/frame/problems')).json()).value"
        )
        _execute(page, "app:show-problems")
        page.wait_for_selector("[data-problems]", timeout=5000)
        shown = page.locator("[data-problems] > li").count()
        page.close()
    assert len(listed) >= 1
    assert shown == len(listed)


def _open_settings_section(page: Page, title: str) -> None:
    _execute(page, "app:settings")
    page.get_by_role("button", name=title, exact=True).click()


def _theme(page: Page) -> str | None:
    found: str | None = page.evaluate("() => document.documentElement.dataset.theme ?? null")
    return found


def test_ver102_e_a_theme_chosen_in_the_settings_holds_after_a_reload_and_is_written(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "empty", tmp_path_factory) as served:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(served.url)
        _ready(page)
        _open_settings_section(page, "Appearance and accessibility")
        page.locator("[data-field='theme'] button").first.click()
        page.get_by_role("option", name="Dark", exact=True).click()
        page.wait_for_function("() => document.documentElement.dataset.theme === 'dark'")
        chosen = _theme(page)
        time.sleep(SAVED_WAIT_S)
        page.reload()
        _ready(page)
        kept = _theme(page)
        page.close()
        written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert chosen == "dark"
    assert kept == "dark"
    assert written["theme"] == "dark"


ACCENT = "() => getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()"


def test_ver102_x_a_duplicated_themes_colour_typed_colours_the_root_after_a_reload(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "empty", tmp_path_factory) as served:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(served.url)
        _ready(page)
        _open_settings_section(page, "Appearance and accessibility")
        page.locator("[data-field='theme'] button").first.click()
        page.get_by_role("option", name="Light", exact=True).click()
        page.get_by_role("button", name="Colours", exact=True).click()
        page.get_by_role("button", name="Duplicate this theme", exact=True).click()
        page.wait_for_function("() => document.documentElement.dataset.userTheme === 'light-copy'")
        before = page.evaluate(ACCENT)
        box = page.get_by_role("textbox", name="Accent", exact=True)
        box.fill("#123456")
        box.press("Enter")
        page.wait_for_function(f"() => ({ACCENT})() === '#123456'")
        time.sleep(SAVED_WAIT_S)
        page.reload()
        _ready(page)
        page.wait_for_function("() => document.documentElement.dataset.userTheme === 'light-copy'")
        kept = page.evaluate(ACCENT)
        based = _theme(page)
        page.close()
        written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert before != "#123456"
    assert kept == "#123456"
    assert based == "light"
    assert written["theme"] == "light-copy"


STORE_LINE = "() => document.querySelector('[data-store-usage]')?.textContent ?? null"


def _clean(page: Page, button: str) -> int:
    _open_settings_section(page, "Runs and storage")
    page.get_by_role("button", name=button, exact=True).click()
    asked = page.get_by_role("alertdialog").count()
    page.get_by_role("alertdialog").get_by_role("button", name="Remove", exact=True).click()
    return asked


def test_ver102_y_the_stores_clean_ups_ask_with_the_confirmations_off_and_write_once(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        (served.config / SETTINGS_FILENAME).write_text("confirm: false\n", encoding="utf-8")
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        writes: list[str] = []
        page.on(
            "request",
            lambda request: (
                writes.append(request.url)
                if "/api/write/frame/store-clean" in request.url
                else None
            ),
        )
        page.goto(served.url)
        _ready(page)
        _open_settings_section(page, "Runs and storage")
        page.wait_for_function(f"() => ({STORE_LINE})() !== null")
        before = page.evaluate(STORE_LINE)
        page.keyboard.press("Escape")
        unused = _clean(page, "Remove the unused results…")
        page.wait_for_function("() => window.__nanopnp.state().dialog === 'settings'")
        every = _clean(page, "Remove every result…")
        page.wait_for_function(f"() => ({STORE_LINE})()?.startsWith('0 B in 0 ')")
        after = page.evaluate(STORE_LINE)
        page.close()
    assert before is not None and " 0 results" not in before
    assert (unused, every) == (1, 1)
    assert len(writes) == 2
    assert after.startswith("0 B in 0 results")


LISTED_SETTINGS = (
    "() => [...document.querySelectorAll('.np-SettingRow [data-field]')]"
    ".map((e) => e.dataset.field)"
)


def test_ver102_w_about_says_the_licence(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    _execute(page, "app:help")
    page.get_by_role("button", name="About", exact=True).click()
    said = page.get_by_text("Open source under the BSD 3-Clause licence.", exact=True).count()
    page.close()
    assert said == 1


def test_ver102_w_modified_only_lists_the_setting_set_away_from_its_default_alone(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "empty", tmp_path_factory) as served:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(served.url)
        _ready(page)
        _open_settings_section(page, "Appearance and accessibility")
        page.locator("[data-field='density'] button").first.click()
        page.get_by_role("option", name="Compact", exact=True).click()
        page.wait_for_function(
            "() => document.querySelector('[data-field=density] [data-changed]') !== null"
        )
        every = page.evaluate(LISTED_SETTINGS)
        page.get_by_role("button", name="Modified only", exact=True).click()
        modified = page.evaluate(LISTED_SETTINGS)
        keys_shown = page.get_by_role("heading", name="Keyboard shortcuts").count()
        page.close()
    assert len(every) > 1
    assert modified == ["density"]
    assert keys_shown == 0


def test_ver102_w_a_suite_whose_plugin_did_not_load_says_so_and_shows_the_plugins(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.route("**/plugins/meso/index.js", lambda route: route.abort())
    page.goto(charged.url)
    _ready(page)
    _execute(page, "app:suite-meso")
    banner = page.locator("[data-no-tools]")
    banner.wait_for()
    said = banner.inner_text()
    banner.get_by_role("button", name="Show the plugins", exact=True).click()
    page.wait_for_function("() => document.querySelector('[data-view-id]') !== null")
    listed = page.evaluate(
        "() => [...document.querySelectorAll('[data-view-id]')].map((e) => e.textContent ?? '')"
    )
    page.close()
    assert "Meso has no tool: its plugin did not load." in said
    assert any("meso" in text for text in listed)


OPEN_DIALOG = "() => document.querySelectorAll('[role=dialog]').length"


def _opens(page: Page, chord: str) -> int:
    page.locator("body").click(position={"x": 1, "y": 1})
    page.keyboard.press(chord)
    page.wait_for_timeout(400)
    count: int = page.evaluate(OPEN_DIALOG)
    page.keyboard.press("Escape")
    page.wait_for_timeout(200)
    return count


def test_ver102_f_a_rebound_chord_runs_after_a_reload_and_the_old_and_an_unbound_run_nothing(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "empty", tmp_path_factory) as served:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(served.url)
        _ready(page)
        _open_settings_section(page, "Keyboard and editing guards")
        page.get_by_role("button", name="Change the keys of Help", exact=True).click()
        page.keyboard.press("Control+Alt+Y")
        page.get_by_role("button", name="Unbind Command palette", exact=True).click()
        time.sleep(SAVED_WAIT_S)
        page.reload()
        _ready(page)
        rebound = _opens(page, "Control+Alt+Y")
        old = _opens(page, "F1")
        unbound = _opens(page, "Control+K")
        page.close()
        written = yaml.safe_load((served.config / SETTINGS_FILENAME).read_text(encoding="utf-8"))
    assert written["keys"] == {"app:help": "Accel Alt Y", "app:palette": ""}
    assert rebound == 1
    assert old == 0
    assert unbound == 0


def test_ver102_g_the_server_says_ready_first_refuses_a_foreign_host_or_token_and_stops(
    tmp_path: Path,
) -> None:
    require_front_end()
    process, found = _start(entry=CLI, config=tmp_path)
    url = found.group(1)
    token = url.split("token=")[1]
    try:
        foreign = _status(url, f"/?token={token}", host="evil.example")[0]
        none = _status(url, "/api/health")[0]
        wrong = _status(url, "/api/health?token=wrong")[0]
        right = _status(url, f"/api/health?token={token}")[0]
        assert process.stdin is not None
        started = time.monotonic()
        process.stdin.close()
        code = process.wait(STOP_WITHIN_S)
        took = time.monotonic() - started
    finally:
        process.kill()
    assert found.string == f"nanopnp-gui ready {url}"
    assert (foreign, none, wrong, right) == (403, 403, 403, 200)
    assert code == 0
    assert took < IDLE_S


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


STALE = "This tab shows another project; reload it."
OPENED_WAIT_S = 10.0
SETTLE_S = 1.0
NOTICES = "() => [...document.querySelectorAll('.np-Notice')].map((e) => e.textContent ?? '')"


def _listed(changes: list[dict[str, Any]], item: str, change: dict[str, Any]) -> bool:
    return any(each["item"] == item and change in (each["changes"] or []) for each in changes)


def test_ver102_i_a_reset_from_a_tab_that_still_shows_the_first_project_leaves_the_second_untouched(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    errors: list[str] = []
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        api = context.request
        first, stale = context.new_page(), context.new_page()
        # The stale tab hears no event, so it does not reload when the first tab opens the copy.
        stale.route("**/api/events*", lambda route: None)
        stale.on("pageerror", lambda error: errors.append(str(error)))
        stale.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        stale.goto(served.url)
        _ready(stale)
        first.goto(served.url)
        _ready(first)
        read = f"{served.origin}/api/read/frame"
        write = f"{served.origin}/api/write/frame"
        root = api.get(f"{read}/project").json()["value"]["root"]
        item, change = next(
            (group["item"], group["changes"][0])
            for group in api.get(f"{read}/changes").json()["value"]
            if group["changes"]
        )
        copy = tmp_path_factory.mktemp("copy") / "b"
        exported = api.post(f"{write}/export", data={"path": str(copy), "root": root})
        # The first tab opens the copy. It is closed once the server holds the copy, not waited on
        # as it reloads on the event that says so: Chromium 1243 at times ends the page with a
        # SIGSEGV as a page reloads itself.
        first.evaluate(
            "(path) => void fetch('api/write/frame/open-project', {method: 'POST', "
            "headers: {'Content-Type': 'application/json'}, body: JSON.stringify({path})})",
            str(copy),
        )
        deadline = time.monotonic() + OPENED_WAIT_S
        while api.get(f"{read}/project").json()["value"]["root"] != str(copy):
            assert time.monotonic() < deadline, "the first tab's open-project did not act"
            time.sleep(0.1)
        first.close()
        # A write the first tab sent as it closed lands before the copy's file is read.
        time.sleep(SETTLE_S)
        held = api.get(f"{read}/project").json()["value"]["root"]
        before = (copy / PROJECT_FILENAME).read_bytes()
        _execute(stale, "app:show-changes")
        stale.locator(f"[data-path='{change['path']}'] button", has_text="Reset").first.click()
        stale.wait_for_selector(f".np-Notice:has-text('{STALE}')", timeout=5000)
        shown = stale.evaluate(NOTICES)
        listed = _state(stale)["notices"]
        kept = [notice["text"] for notice in listed]
        commands = [(notice.get("link") or {}).get("command") for notice in listed]
        link = stale.locator(".np-Notice .np-Link").first.text_content()
        after = (copy / PROJECT_FILENAME).read_bytes()
        untouched = _listed(api.get(f"{read}/changes").json()["value"], item, change)
        # The same reset, naming the project held, acts: the refusal was the root's alone.
        acted = api.post(
            f"{write}/reset", data={"item": item, "path": change["path"], "root": held}
        )
        reset = not _listed(api.get(f"{read}/changes").json()["value"], item, change)
        context.close()
    assert exported.ok
    assert held == str(copy)
    assert any(STALE in text for text in shown)
    assert kept
    assert set(kept) == {STALE}
    assert link == "Reload"
    assert set(commands) == {"app:reload"}
    assert after == before
    assert untouched
    assert acted.ok
    assert reset
    # The browser logs each refused request, the reset's and a workspace's, and nothing else.
    assert errors
    assert [error for error in errors if "status of 422" not in error] == []


SERVED = "[data-tool='panes:served']"
STUDY = "study/charged-tube"
WRITTEN_WAIT_S = 10.0


def _served(page: Page, url: str) -> None:
    page.goto(url)
    _ready(page)
    # Study's own tools stand before the fixture's under the study: its row is chosen by its tool.
    _execute(page, "app:show-tool", {"item": STUDY, "tool": "panes:served"})
    page.wait_for_selector(f"{SERVED} [data-field='panes.count']", timeout=10_000)


def _field(path: str) -> str:
    return f"{SERVED} [data-field='{path}']"


def test_ver102_j_a_served_form_draws_each_of_its_parts(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, charged.url)
    unset = page.locator(f"{_field('panes.count')} input").input_value()
    hint = page.locator(f"{_field('panes.count')} [data-hint]").text_content()
    page.wait_for_selector(f"{_field('panes.count')} [data-hint] math", timeout=10_000)
    mathml = page.locator(f"{_field('panes.count')} [data-hint] math").count()
    held = page.locator(f"{_field('panes.held')} [data-held]").text_content()
    held_disabled = page.locator(f"{_field('panes.held')} input").is_disabled()
    aside = page.locator(f"{_field('panes.aside')} [data-aside]").text_content()
    blocks = page.locator(f"{_field('panes.blocks')} .np-Refusal").get_attribute("data-tone")
    preview = page.locator(f"{_field('panes.preview')} .np-Refusal")
    preview_tone, preview_text = preview.get_attribute("data-tone"), preview.text_content()
    rows = page.locator(f"{SERVED} [data-table='rows'] [data-row]").count()
    pressed = page.locator(f"{SERVED} [data-table='rows'] [aria-pressed='true']")
    pressed_rows = pressed.all_text_contents()
    actions = page.locator(f"{SERVED} [data-note='status'] [data-action]").evaluate_all(
        "(each) => each.map((e) => e.dataset.action)"
    )
    page.locator(f"{_field('panes.mode')} button").first.click()
    option = page.locator("[role='option'][data-key='b']")
    option_disabled = option.get_attribute("aria-disabled")
    option_text = option.text_content()
    page.keyboard.press("Escape")
    page.close()
    assert unset == ""
    assert hint is not None
    assert hint.startswith("Empty: as")
    assert mathml == 1
    assert held == "The model holds it."
    assert held_disabled
    assert aside is not None
    assert "Not applied here." in aside
    assert blocks == "blocks"
    assert preview_tone == "preview"
    assert preview_text is not None
    assert "●" in preview_text
    assert "It warns." in preview_text
    assert rows == 2
    assert pressed_rows == ["One"]
    assert actions == ["undo", "dismiss"]
    assert option_disabled == "true"
    assert option_text is not None
    assert "B needs flow." in option_text


def _writes(page: Page, count: int) -> list[dict[str, Any]]:
    deadline = time.monotonic() + WRITTEN_WAIT_S
    while True:
        found: list[dict[str, Any]] = page.evaluate(
            "async () => (await (await fetch('api/read/panes/writes')).json()).value"
        )
        if len(found) >= count or time.monotonic() > deadline:
            return found
        time.sleep(0.1)


def test_ver102_j_a_served_forms_value_reset_and_action_reach_its_write_naming_the_project(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, charged.url)
    root = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    before = len(_writes(page, 0))
    count = page.locator(f"{_field('panes.count')} input")
    count.fill("3")
    count.press("Enter")
    reset = page.locator(f"{_field('panes.count')} button", has_text="Reset")
    reset.wait_for(timeout=10_000)
    reset.click()
    _writes(page, before + 2)
    page.locator(f"{SERVED} [data-note='status'] [data-action='undo']").click()
    _writes(page, before + 3)
    count.fill("-5")
    count.press("Enter")
    refusal = page.locator(f"{_field('panes.count')} .np-Refusal")
    refusal.wait_for(timeout=10_000)
    refused = refusal.text_content()
    written = _writes(page, before + 4)[before:]
    page.close()
    sent = [{k: v for k, v in each.items() if v not in (None, False)} for each in written]
    common = {"root": root, "item": STUDY, "tool": "panes:served"}
    assert len(sent) == 4
    assert sent[0] == {**common, "field": "panes.count", "value": "3"}
    assert sent[1] == {**common, "field": "panes.count", "reset": True}
    assert sent[2] == {**common, "action": "undo"}
    assert sent[3] == {**common, "field": "panes.count", "value": "-5"}
    assert refused == "A count is not negative."


PARTS = f"{SERVED} [data-table='parts']"
GROUPS = (
    "(table) => [...table.querySelectorAll('[data-group]')].map((group) => ({"
    "group: group.dataset.group, folded: group.dataset.folded !== undefined,"
    "expanded: group.querySelector('[data-fold]').getAttribute('aria-expanded'),"
    "rows: [...group.querySelectorAll('[data-row]')]"
    ".filter((row) => row.offsetParent !== null).map((row) => row.dataset.row)}))"
)


def _groups(page: Page) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = page.locator(PARTS).evaluate(GROUPS)
    return found


def _fold(page: Page, group: str, expanded: str) -> None:
    page.locator(f"{PARTS} [data-group='{group}'] [data-fold]").click()
    page.wait_for_selector(
        f"{PARTS} [data-group='{group}'] [data-fold][aria-expanded='{expanded}']", timeout=10_000
    )


def test_ver102_s_a_forms_table_draws_one_header_over_each_groups_rows(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, charged.url)
    groups = _groups(page)
    page.close()
    assert groups == [
        {"group": "Domains", "folded": False, "expanded": "true", "rows": ["alpha", "beta"]},
        {"group": "Boundaries", "folded": False, "expanded": "true", "rows": ["gamma"]},
    ]


def test_ver102_s_a_groups_header_pressed_folds_its_rows_and_shows_them_again(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, charged.url)
    _fold(page, "Domains", "false")
    folded = _groups(page)
    _fold(page, "Domains", "true")
    shown = _groups(page)
    page.close()
    assert folded[0] == {"group": "Domains", "folded": True, "expanded": "false", "rows": []}
    assert folded[1]["rows"] == ["gamma"]
    assert shown[0]["rows"] == ["alpha", "beta"]


def test_ver102_s_a_link_to_a_field_in_a_folded_group_unfolds_it(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, charged.url)
    _fold(page, "Boundaries", "false")
    _execute(page, "app:show-field", {"item": STUDY, "path": "panes.parts.gamma"})
    page.wait_for_function(f"() => ({FOCUSED})() === 'panes.parts.gamma'", timeout=10_000)
    groups = _groups(page)
    page.close()
    assert groups[1] == {
        "group": "Boundaries",
        "folded": False,
        "expanded": "true",
        "rows": ["gamma"],
    }


FOCUSED = "() => document.activeElement?.closest('[data-field]')?.dataset.field ?? null"
SELECTED_ROWS = (
    "() => [...document.querySelectorAll('[role=row][aria-selected=true] [data-tool-row]')]"
    ".map((e) => e.dataset.toolRow)"
)


def test_ver102_k_show_field_selects_the_row_of_the_tool_that_holds_the_path_and_focuses_it(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    _execute(page, "app:show-field", {"item": STUDY, "path": "panes.label"})
    page.wait_for_function(f"() => ({FOCUSED})() === 'panes.label'", timeout=10_000)
    suite = _state(page)["suite"]
    selected = page.evaluate(SELECTED_ROWS)
    shown = page.locator("[data-region='properties'] [data-tool]").evaluate_all(
        "(each) => each.map((e) => e.dataset.tool)"
    )
    focused = page.evaluate(FOCUSED)
    page.close()
    assert suite == "study"
    assert selected == [f"{STUDY}#panes:other"]
    # The tool's section and its footer each name the tool.
    assert set(shown) == {"panes:other"}
    assert focused == "panes.label"


def _shaped_writes(page: Page, count: int) -> list[tuple[str, Any]]:
    deadline = time.monotonic() + WRITTEN_WAIT_S
    while True:
        found = [
            (write["field"], "reset" if write["reset"] else write["value"])
            for write in _writes(page, 0)
            if str(write["field"]).split(".")[-1] in ("slider", "range", "multi", "code", "colour")
        ]
        if len(found) >= count or time.monotonic() > deadline:
            return found
        time.sleep(0.1)


def test_each_new_field_kind_sends_its_value_and_its_reset_and_a_code_box_lets_tab_move_on(
    charged: Served, browser: Browser
) -> None:
    # A slider sent at each move, a range of one thumb, a multiple choice that sends one value, a
    # code box that keeps Tab, or a colour box that sends what is no colour would each write a value
    # its plugin cannot read, or none.
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    _execute(page, "app:show-field", {"item": STUDY, "path": "panes.label"})
    field = "[data-region=properties] [data-field='panes.{}']"
    page.wait_for_selector(field.format("colour"), timeout=WAIT_MS)
    page.locator(f"{field.format('slider')} input[type=range]").focus()
    page.keyboard.press("ArrowRight")
    _shaped_writes(page, 1)
    page.locator(f"{field.format('range')} input[type=range]").nth(1).focus()
    page.keyboard.press("ArrowLeft")
    _shaped_writes(page, 2)
    page.locator(field.format("multi")).get_by_text("B", exact=True).click()
    _shaped_writes(page, 3)
    held = page.locator(f"{field.format('multi')} input[value=c]").is_disabled()
    code = page.locator(f"{field.format('code')} textarea")
    rows = code.get_attribute("rows")
    code.fill("a: 1\nb: 2")
    page.keyboard.press("Tab")
    moved = page.evaluate("() => document.activeElement?.tagName")
    _shaped_writes(page, 4)
    colour = page.locator(f"{field.format('colour')} input")
    colour.fill("#12")
    colour.press("Tab")
    page.wait_for_selector(f"{field.format('colour')} .np-Refusal", timeout=WAIT_MS)
    refused = page.locator(f"{field.format('colour')} .np-Refusal").inner_text()
    colour.fill("#00FF00")
    colour.press("Tab")
    _shaped_writes(page, 5)
    reset = page.locator(field.format("slider")).get_by_role(
        "button", name="Reset Slider", exact=True
    )
    reset.wait_for(timeout=WAIT_MS)
    shown = page.locator(f"{field.format('slider')} .np-SliderOutput").inner_text()
    reset.click()
    writes = _shaped_writes(page, 6)
    page.close()
    assert writes == [
        ("panes.slider", 3),
        ("panes.range", [1, 7]),
        ("panes.multi", ["a", "b"]),
        ("panes.code", "a: 1\nb: 2"),
        ("panes.colour", "#00ff00"),
        ("panes.slider", "reset"),
    ]
    assert held
    assert rows == "4"
    assert moved != "TEXTAREA"
    assert refused.startswith("#12 is not a colour.")
    assert shown == "3 nm"


GLYPHS = {"empty": "○", "building": "●", "built": "✓", "blocked": "✕", "none": "\u2013"}
SERVED_ROW = f"[data-tool-row='{STUDY}#panes:served']"


def test_ver102_l_a_tool_row_shows_its_states_glyph_and_word_and_a_bar_while_it_builds(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    # The study's tools stand under its row once Study's suite shows.
    _execute(page, "app:show-field", {"item": STUDY, "path": "panes.count"})
    page.wait_for_selector(SERVED_ROW, timeout=10_000)
    shown = {}
    for state in ("empty", "building", "built", "blocked"):
        page.evaluate(
            "async (state) => await fetch('api/write/panes/state', {method: 'POST', headers: "
            "{'content-type': 'application/json'}, body: JSON.stringify({value: state})})",
            state,
        )
        page.wait_for_selector(f"{SERVED_ROW}[data-state='{state}']", timeout=10_000)
        row = page.locator(SERVED_ROW)
        shown[state] = (
            row.locator(".np-ToolState").text_content(),
            row.get_attribute("title"),
            row.locator(".sr-only").all_text_contents(),
            row.locator(".np-ToolBar").count(),
        )
    other = page.locator(f"[data-tool-row='{STUDY}#panes:other'] .np-ToolState").text_content()
    page.close()
    for state in ("empty", "building", "built", "blocked"):
        glyph, title, said, bars = shown[state]
        assert glyph == GLYPHS[state], state
        assert title == f"Served: word {state}", state
        assert f", word {state}" in said, state
        assert bars == (1 if state == "building" else 0), state
    assert other == GLYPHS["none"]


def test_ver102_l_a_held_action_is_disabled_with_its_reason_and_a_primary_one_is_the_main(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, charged.url)
    build = page.locator(f"{SERVED} [data-action='build']")
    cancel = page.locator(f"{SERVED} [data-action='cancel']")
    primary = build.get_attribute("data-primary")
    build_class = build.get_attribute("class") or ""
    cancel_disabled = cancel.is_disabled()
    cancel_class = cancel.get_attribute("class") or ""
    # The reason's id is the form's own, so that two forms showing one action repeat no id.
    described = cancel.get_attribute("aria-describedby") or ""
    reason = page.locator(f"{SERVED} [id='{described}']").text_content()
    accent, plain = page.evaluate(
        "() => ['build', 'cancel'].map((id) => getComputedStyle("
        "document.querySelector(`[data-action='${id}']`)).backgroundColor)"
    )
    page.close()
    assert primary == "true"
    assert "np-Primary" in build_class
    assert "np-Primary" not in cancel_class
    assert cancel_disabled
    assert described.endswith("-cancel-held")
    assert reason == "Nothing is building."
    assert accent != plain


FILE_TOOL = "[data-tool='panes:file']"
FILE_FIELD = f"{FILE_TOOL} [data-field='panes.file']"


def _file_tool(page: Page, url: str) -> str:
    page.goto(url)
    _ready(page)
    _execute(page, "app:show-field", {"item": STUDY, "path": "panes.file"})
    page.wait_for_selector(FILE_FIELD, timeout=10_000)
    root: str = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    return root


def test_ver102_m_a_file_field_lists_its_suffixes_files_alone_and_writes_the_path_chosen(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    root = Path(_file_tool(page, charged.url)).resolve()
    (root / "a.pdb").write_text("ATOM\n", encoding="utf-8")
    (root / "b.txt").write_text("text\n", encoding="utf-8")
    before = len(_writes(page, 0))
    page.locator(f"{FILE_FIELD} [data-browse]").click()
    dialog = page.get_by_role("dialog")
    dialog.get_by_role("button", name="a.pdb").wait_for(timeout=10_000)
    listed = dialog.locator(".np-Folders button").all_text_contents()
    dialog.get_by_role("button", name="a.pdb").click()
    dialog.get_by_role("button", name="Choose", exact=True).click()
    page.wait_for_function(
        f"() => document.querySelector(\"{FILE_FIELD} [data-file-name]\")?.textContent === 'a.pdb'",
        timeout=10_000,
    )
    written = _writes(page, before + 1)[before:]
    page.close()
    assert any("a.pdb" in each for each in listed)
    assert not any("b.txt" in each for each in listed)
    assert written[-1]["field"] == "panes.file"
    assert written[-1]["value"] == str(root / "a.pdb")


def test_ver102_m_a_file_from_this_computer_reaches_the_write_with_its_bytes(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    before = len(_writes(page, 0))
    data = b"ATOM      1  N   GLU A  57\n\x00\xff"
    page.locator(f"{FILE_FIELD} [data-file-input]").set_input_files(
        files=[{"name": "c.pdb", "mimeType": "chemical/x-pdb", "buffer": data}]
    )
    written = _writes(page, before + 1)[before:]
    page.close()
    assert written[-1]["field"] == "panes.file"
    assert written[-1]["file"]["name"] == "c.pdb"
    assert base64.b64decode(written[-1]["file"]["data"]) == data


def test_ver102_m_a_writes_select_selects_its_item(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    page.locator(f"{FILE_TOOL} [data-action='make']").click()
    page.wait_for_function(
        "() => window.__nanopnp.state().selection?.startsWith('molecular/')", timeout=10_000
    )
    selection = _state(page)["selection"]
    page.close()
    assert selection == "molecular/charged-tube"


def _three_areas(served: Served, browser: Browser, width: int = 1440) -> list[dict[str, Any]]:
    page = browser.new_page(viewport={"width": width, "height": 900})
    _file_tool(page, served.url)
    page.wait_for_function(
        "() => window.__nanopnp.state().groups.some((g) => g.views.some((v) => "
        "decodeURIComponent(v).includes('under')))",
        timeout=10_000,
    )
    page.wait_for_timeout(300)
    boxes: list[dict[str, Any]] = _state(page)["boxes"]
    page.close()
    return [{**box, "views": [unquote(view) for view in box["views"]]} for box in boxes]


def _box(boxes: list[dict[str, Any]], name: str) -> dict[str, Any]:
    found = [box for box in boxes if any(f"n={name}" in view for view in box["views"])]
    assert len(found) == 1, f"{name} stands in {len(found)} areas: {boxes}"
    return found[0]


def test_ver102_m_a_view_named_beside_opens_in_a_second_area(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        boxes = _three_areas(served, browser)
    assert _box(boxes, "beside") != _box(boxes, "file")


def test_ver102_n_a_tools_three_views_beside_open_in_an_area_each(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        boxes = _three_areas(served, browser)
    assert len(boxes) == 3


def test_ver102_n_the_view_beside_right_stands_over_the_full_height(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        boxes = _three_areas(served, browser)
    first, right, under = (_box(boxes, name) for name in ("file", "beside", "under"))
    assert right["left"] > first["left"]
    assert right["top"] == pytest.approx(first["top"], abs=2)
    assert right["height"] == pytest.approx(under["top"] + under["height"] - first["top"], abs=2)


def test_ver102_n_the_view_beside_down_stands_under_the_first(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        boxes = _three_areas(served, browser)
    first, right, under = (_box(boxes, name) for name in ("file", "beside", "under"))
    assert under["left"] == pytest.approx(first["left"], abs=2)
    assert under["top"] > first["top"]
    assert under["left"] + under["width"] <= right["left"] + 2


def _shown(page: Page, count: int) -> list[dict[str, Any]]:
    deadline = time.monotonic() + WRITTEN_WAIT_S
    while True:
        found: list[dict[str, Any]] = page.evaluate(
            "async () => (await (await fetch('api/read/panes/shown')).json()).value"
        )
        if len(found) >= count or time.monotonic() > deadline:
            return found
        time.sleep(0.1)


def test_ver102_n_a_tools_shown_write_hears_its_row_selected(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    # The study's tools stand under its row once Study's suite shows, whatever suite the page
    # opened on.
    _execute(page, "app:show-field", {"item": STUDY, "path": "panes.count"})
    page.wait_for_selector(SERVED_ROW, timeout=10_000)
    before = len(_shown(page, 0))
    page.locator(f"[data-tool-row='{STUDY}#panes:file']").click()
    page.wait_for_selector(FILE_FIELD, timeout=10_000)
    root: str = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    found = _shown(page, before + 1)[before:]
    page.close()
    assert {"root": root, "item": STUDY, "tool": "panes:file"} in found


def _discard(page: Page, answer: str) -> None:
    page.locator(f"{FILE_TOOL} [data-action='discard']").click()
    dialog = page.get_by_role("alertdialog")
    dialog.wait_for(timeout=10_000)
    dialog.get_by_role("button", name=answer).click()
    dialog.wait_for(state="detached", timeout=10_000)


def test_ver102_n_an_action_that_names_confirm_writes_nothing_where_cancelled(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    before = len(_writes(page, 0))
    _discard(page, "Cancel")
    page.wait_for_timeout(500)
    written = _writes(page, 0)[before:]
    page.close()
    assert all(each["action"] != "discard" for each in written)


def test_ver102_n_an_action_that_names_confirm_writes_once_confirmed(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    before = len(_writes(page, 0))
    _discard(page, "Discard")
    written = _writes(page, before + 1)[before:]
    page.close()
    assert [each["action"] for each in written] == ["discard"]


SAID = "[data-region='properties'] [data-said='notes']"


def test_ver102_o_a_note_a_write_adds_is_said_by_the_panes_status_and_the_first_draw_is_silent(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, charged.url)
    page.wait_for_timeout(500)
    first = page.locator(SAID).text_content()
    count = page.locator(f"{_field('panes.count')} input")
    # Each value is typed once the form read after the one before stands, which redraws the box.
    for value in ("7", "8"):
        count.fill(value)
        count.press("Enter")
        page.wait_for_function(
            "([selector, value]) => document.querySelector(selector)?.textContent"
            ".includes(`${value} nm`)",
            arg=[SAID, value],
            timeout=10_000,
        )
    said = page.locator(SAID).text_content()
    regions = page.locator(SAID).count()
    role = page.locator(SAID).get_attribute("role")
    statuses = page.locator("[data-region='properties'] [aria-live]:not([role='status'])").count()
    page.close()
    assert first == ""
    assert said == "Note: Counted. The count is 8 nm."
    assert regions == 1
    assert role == "status"
    assert statuses == 0


def test_ver102_o_in_a_narrow_view_area_a_tools_views_beside_open_as_tabs_of_one_area(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        boxes = _three_areas(served, browser, width=600)
    assert len(boxes) == 1
    assert _box(boxes, "file") == _box(boxes, "beside") == _box(boxes, "under")


def test_ver102_p_a_writes_tool_shows_its_suite_and_selects_its_row(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _file_tool(page, charged.url)
    page.locator(f"{FILE_TOOL} [data-action='show']").click()
    page.wait_for_function(
        "() => window.__nanopnp.state().tool === 'physics:conditions'", timeout=10_000
    )
    found = _state(page)
    row = page.locator("[data-tool-row='physics/charged-tube#physics:conditions']")
    row.wait_for(timeout=10_000)
    selected = row.locator("xpath=ancestor::*[@role='row'][1]").get_attribute("aria-selected")
    page.close()
    assert (found["suite"], found["selection"]) == ("physics", "physics/charged-tube")
    assert selected == "true"


def _asked(page: Page, answer: str) -> bool:
    page.evaluate(
        "() => { window.__asked = window.__nanopnp.execute("
        "'app:ask', {question: 'The run is stopped.', label: 'Stop run'}); }"
    )
    dialog = page.get_by_role("alertdialog")
    dialog.wait_for(timeout=10_000)
    dialog.get_by_role("button", name=answer, exact=True).click()
    dialog.wait_for(state="detached", timeout=10_000)
    said: bool = page.evaluate("() => window.__asked")
    return said


def test_ver102_p_ask_resolves_true_once_confirmed(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    said = _asked(page, "Stop run")
    page.close()
    assert said is True


def test_ver102_p_ask_resolves_false_where_cancelled(charged: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    said = _asked(page, "Cancel")
    page.close()
    assert said is False


NEW_STUDY = "[role='dialog']"


def _new_study_dialog(page: Page, url: str, by: str) -> None:
    page.goto(url)
    _ready(page)
    if by == "plus":
        page.get_by_role("button", name="New study", exact=True).click()
    else:
        _execute(page, "app:new-study")
    page.locator(NEW_STUDY).get_by_role("heading", name="New study").wait_for(timeout=10_000)


@pytest.mark.parametrize("by", ["plus", "command"])
def test_ver102_p_the_plus_and_the_command_open_new_study(
    charged: Served, browser: Browser, by: str
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _new_study_dialog(page, charged.url, by)
    dialog = _state(page)["dialog"]
    page.close()
    assert dialog == "new-study"


def test_ver102_p_new_studys_labels_stand_beside_their_boxes(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _new_study_dialog(page, charged.url, "command")
    boxes = page.evaluate(
        """() => [...document.querySelectorAll('[role=dialog] .np-Pairs .np-Label')].map((label) =>
        {
          const box = label.nextElementSibling.getBoundingClientRect();
          const own = label.getBoundingClientRect();
          return {label: label.textContent, right: own.right, left: box.left,
                  own: own.top + own.height / 2, box: box.top + box.height / 2};
        })"""
    )
    page.close()
    assert [each["label"] for each in boxes] == [
        "Name",
        "Molecular model",
        "Continuum model",
        "Physics model",
    ]
    assert all(
        each["right"] <= each["left"] and abs(each["own"] - each["box"]) <= 2 for each in boxes
    ), boxes


def test_ver102_p_create_study_is_held_until_a_name_is_typed(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _new_study_dialog(page, charged.url, "command")
    create = page.locator(NEW_STUDY).get_by_role("button", name="Create study")
    held = create.is_disabled()
    why = page.locator(f"{NEW_STUDY} #np-ask-why").inner_text()
    page.locator(NEW_STUDY).get_by_role("textbox", name="Name").fill("second")
    page.close()
    assert held
    assert why == "Name the study."


def test_ver102_p_create_study_makes_its_file_over_the_models_and_the_tree_selects_it(
    site: Path, tmp_path_factory: pytest.TempPathFactory, browser: Browser
) -> None:
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        _new_study_dialog(page, served.url, "plus")
        page.locator(NEW_STUDY).get_by_role("textbox", name="Name").fill("second")
        page.locator(NEW_STUDY).get_by_role("button", name="Create study").click()
        page.wait_for_function(
            "() => window.__nanopnp.state().selection === 'study/second'", timeout=10_000
        )
        root: str = page.evaluate(
            "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
        )
        page.close()
        written = yaml.safe_load(Path(root, "studies", "second.yaml").read_text(encoding="utf-8"))
    assert {kind: Path(path).stem for kind, path in written["models"].items()} == {
        "molecular": "charged-tube",
        "continuum": "charged-tube",
        "physics": "charged-tube",
    }


@pytest.fixture(scope="module")
def tight(site: Path, tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    # The frame's folds and the fixture's verdict are written to this server alone.
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        yield served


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
    _ready(page)
    _execute(page, "workspace:reset-layout", {"asked": True})
    _execute(page, "app:show-tool", {"item": STUDY, "tool": "panes:served"})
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
    _execute(page, "app:toggle-rail")
    _frame_set(page, "f.rail_folded")
    folded = page.evaluate(SUITE_BUTTONS)
    rail = page.evaluate(REGION_WIDTH, "rail")
    widened = page.evaluate(VIEWS_WIDTH)
    _execute(page, "app:toggle-rail")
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
    _execute(page, "app:toggle-properties")
    _frame_set(page, "f.properties_folded")
    folded = page.locator("[data-region='properties']").is_hidden()
    _execute(page, "app:toggle-properties")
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
    # The module's server keeps the last test's verdict, so its note may already be drawn: wait for
    # this verdict's tone rather than for any checks note.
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


def _pane(n: str, item: str | None = None) -> str:
    subject = {"n": n, **({"item": item} if item else {})}
    pairs = "&".join(f"{key}={quote(value, safe='')}" for key, value in sorted(subject.items()))
    return f"panes:pane?{pairs}"


def _group_of_state(state: dict[str, Any], view: str) -> dict[str, Any]:
    found: dict[str, Any] = next(g for g in state["groups"] if view in g["views"])
    return found


def _group_of(page: Page, view: str) -> dict[str, Any]:
    return _group_of_state(_state(page), view)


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
        for b in _state(page)["boxes"]
    )


def _new_model(page: Page, kind: str, name: str) -> None:
    made = page.evaluate(
        "async ([kind, name]) => { const project = await (await fetch('api/read/frame/project'))"
        ".json(); return (await fetch('api/write/frame/new-model', {method: 'POST', headers: "
        "{'content-type': 'application/json'}, body: JSON.stringify({kind, name, root: "
        "project.value.root})})).ok; }",
        [kind, name],
    )
    assert made, f"the {kind} model {name} was not made"


def test_ver102_q_close_view_closes_the_active_view_and_its_area_shows_the_next(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    for n in ("1", "2", "3"):
        _execute(page, "panes:open", {"n": n})
    page.wait_for_function(f"() => window.__nanopnp.state().activeView === '{_pane('3')}'")
    page.keyboard.press("Control+Alt+W")
    page.wait_for_function(
        f"() => !window.__nanopnp.state().groups.some((g) => g.views.includes('{_pane('3')}'))"
    )
    after = _state(page)
    page.close()
    assert len(after["groups"]) == 1
    assert after["activeView"] == after["groups"][0]["active"]
    assert after["activeView"] in (_pane("1"), _pane("2"))


def test_ver102_q_next_group_activates_the_next_areas_view_and_comes_round(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    for n in ("1", "2"):
        _execute(page, "panes:open", {"n": n})
    _execute(page, "workspace:split-right")
    page.wait_for_function(GROUPS_ARE, arg=2)
    start = _state(page)
    page.keyboard.press("Control+Alt+G")
    page.wait_for_function(
        "(view) => window.__nanopnp.state().activeView !== view", arg=start["activeView"]
    )
    moved = _state(page)["activeView"]
    page.keyboard.press("Control+Alt+G")
    page.wait_for_function("(view) => window.__nanopnp.state().activeView !== view", arg=moved)
    back = _state(page)["activeView"]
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
        _execute(page, "panes:open", {"n": n})
    _area_menu(page, "Pane 2", "Split to the right")
    page.wait_for_function(GROUPS_ARE, arg=2)
    split = _state(page)
    before = _areas(page)
    _area_menu(page, "Pane 2", "Maximise the area")
    page.wait_for_function(GROUPS_ARE, arg=1)
    maximised = _state(page)
    views = page.evaluate(VIEWS_WIDTH)
    _area_menu(page, "Pane 2", "Restore the areas")
    page.wait_for_function(GROUPS_ARE, arg=2)
    restored = _areas(page)
    _area_menu(page, "Pane 1", "Close the other views")
    page.wait_for_function(
        f"() => window.__nanopnp.state().groups.find((g) => g.views.includes('{_pane('1')}'))"
        ".views.length === 1"
    )
    closed = _group_of(page, _pane("1"))
    page.close()
    assert _group_of_state(split, _pane("2"))["views"] == [_pane("2")]
    assert maximised["groups"] == [{"views": [_pane("2")], "active": _pane("2")}]
    assert maximised["boxes"][0]["width"] >= views - 2 * 8
    # The arrangement saved meanwhile is the whole one.
    assert "split" in maximised["shownDock"]
    assert restored == before
    assert closed == {"views": [_pane("1")], "active": _pane("1")}


def test_ver102_q_a_tab_names_no_item_while_one_items_views_are_open_and_each_its_own_after(
    tight: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport=WIDE)
    _at_defaults(page, tight.url)
    _new_model(page, "physics", "second")
    for n in ("a", "b"):
        _execute(page, "panes:open", {"n": n, "item": STUDY})
    page.wait_for_function(
        "() => document.querySelector(\".lm-TabBar-tab[title='Pane b, charged-tube']\")"
    )
    one = dict(page.evaluate(TABS))
    _execute(page, "panes:open", {"n": "c", "item": "physics/second"})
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


@pytest.fixture(scope="module")
def robust(site: Path, tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    # The fixture's values and the project's models are written to this server alone; no two of its
    # tests write one model.
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        yield served


LOST = "The connection to the workbench's server is lost."
NOTICE_SAYS = (
    "(text) => [...document.querySelectorAll('.np-Notice')]"
    ".some((e) => e.textContent.includes(text))"
)
COUNT = f"{_field('panes.count')} input"
WAIT_MS = 10_000


def _api(url: str) -> str:
    path = urlsplit(url).path
    return path[path.index("/api/") + 1 :] if "/api/" in path else ""


def test_ver102_r_a_cut_stream_is_said_and_once_it_reopens_each_topic_is_read_again(
    robust: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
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
    page.on("request", lambda request: reads.append(_api(request.url)))
    _served(page, robust.url)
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
    time.sleep(SETTLE_S)
    while_cut = page.locator(COUNT).input_value()
    said = page.evaluate(NOTICE_SAYS, LOST)
    before = len(reads)
    cut["on"] = 0
    page.wait_for_function(
        f"() => document.querySelector(`{COUNT}`)?.value === '7'", timeout=WAIT_MS
    )
    page.wait_for_function(f"(text) => !({NOTICE_SAYS})(text)", arg=LOST, timeout=WAIT_MS)
    again = set(reads[before:])
    page.close()
    assert written
    assert while_cut != "7", "the stream was not cut"
    assert said
    frame = {f"api/read/frame/{name}" for name in ("project", "problems", "changes", "queue")}
    assert frame <= {read.split("?")[0] for read in again}
    assert "api/read/panes/form" in again


def test_ver102_r_a_served_write_reads_its_form_once_and_the_tree_its_states_once_a_suite(
    robust: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, robust.url)
    time.sleep(SETTLE_S)
    reads: list[str] = []
    page.on("request", lambda request: reads.append(_api(request.url)))
    count = page.locator(COUNT)
    count.fill("4")
    count.press("Enter")
    page.wait_for_function(
        f"() => document.querySelector(`{SERVED} [data-note='counted']`)"
        "?.textContent.includes('The count is 4 nm.')",
        timeout=WAIT_MS,
    )
    time.sleep(SETTLE_S)
    page.close()
    writes = [n for n, read in enumerate(reads) if read == "api/write/panes/set"]
    after = reads[writes[0] :] if writes else []
    states = [read for read in after if read.startswith("api/read/") and read.endswith("/states")]
    assert len(writes) == 1
    assert after.count("api/read/panes/form") == 1
    assert "api/read/panes/states" in states
    assert sorted(states) == sorted(set(states)), states


def test_ver102_r_continuum_and_physics_models_hold_a_plus_and_molecular_models_none(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    heads = page.evaluate(
        "() => [...document.querySelectorAll('[data-region=rail] .np-RowHead')].map((head) => "
        "head.querySelector('.np-HeadAdd')?.getAttribute('aria-label') ?? null)"
    )
    page.close()
    assert heads == [None, "New continuum model", "New physics model", "New study"]


def _root(page: Page) -> Path:
    return Path(
        page.evaluate(
            "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
        )
    )


def _selected(page: Page, item: str) -> None:
    page.wait_for_function(
        "(item) => window.__nanopnp.state().selection === item", arg=item, timeout=WAIT_MS
    )


def _model_menu(page: Page, item: str, entry: str) -> None:
    page.locator(f"[data-item='{item}']").hover()
    page.locator(f"[data-model-menu='{item}']").click()
    page.get_by_role("menuitem", name=entry, exact=True).click()


def test_ver102_r_a_models_clone_and_rename_show_in_the_tree_and_the_study_follows(
    robust: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(robust.url)
    _ready(page)
    kept = _pane("kept", "continuum/charged-tube")
    _execute(page, "panes:open", {"n": "kept", "item": "continuum/charged-tube"})
    page.wait_for_function(
        "(id) => window.__nanopnp.state().groups.some((g) => g.views.includes(id))", arg=kept
    )
    _model_menu(page, "physics/charged-tube", "Clone…")
    dialog = page.locator("[role=dialog]")
    filled = dialog.get_by_role("textbox", name="Name").input_value()
    dialog.get_by_role("textbox", name="Name").fill("cloned")
    dialog.get_by_role("button", name="Clone", exact=True).click()
    _selected(page, "physics/cloned")
    page.wait_for_selector("[data-item='physics/cloned']", timeout=WAIT_MS)
    cloned = page.locator("[data-item='physics/cloned']").count()
    _model_menu(page, "continuum/charged-tube", "Rename…")
    dialog.get_by_role("textbox", name="Name").fill("renamed")
    dialog.get_by_role("button", name="Rename", exact=True).click()
    _selected(page, "continuum/renamed")
    page.wait_for_selector("[data-item='continuum/charged-tube']", state="detached")
    views = [view for group in _state(page)["groups"] for view in group["views"]]
    root = _root(page)
    page.close()
    study = yaml.safe_load((root / "studies" / "charged-tube.yaml").read_text(encoding="utf-8"))
    assert filled == "charged-tube-copy"
    assert cloned == 1
    assert Path(study["models"]["continuum"]).stem == "renamed"
    assert kept not in views


def test_ver102_r_deleting_a_model_in_use_is_refused_naming_its_study(
    robust: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(robust.url)
    _ready(page)
    _model_menu(page, "physics/charged-tube", "Delete…")
    refusal = "charged-tube is used by the study charged-tube."
    page.wait_for_function(NOTICE_SAYS, arg=refusal, timeout=WAIT_MS)
    asked = page.get_by_role("alertdialog").count()
    root = _root(page)
    page.close()
    assert asked == 0
    assert (root / "models" / "physics" / "charged-tube.yaml").is_file()


SETTING = (
    "async (value) => (await fetch('api/write/frame/setting', {method: 'POST', headers: "
    "{'content-type': 'application/json'}, body: JSON.stringify({id: 'confirm', value})})).ok"
)


def test_ver102_r_deleting_an_unused_model_asks_first_cancel_focused_with_the_questions_off(
    robust: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(robust.url)
    _ready(page)
    _new_model(page, "physics", "spare")
    off = page.evaluate(SETTING, False)
    try:
        page.reload()
        _ready(page)
        _model_menu(page, "physics/spare", "Delete…")
        dialog = page.get_by_role("alertdialog")
        dialog.wait_for(timeout=WAIT_MS)
        title = dialog.get_by_role("heading").inner_text()
        focused = page.evaluate("() => document.activeElement?.textContent ?? null")
        dialog.get_by_role("button", name="Delete", exact=True).click()
        page.wait_for_selector("[data-item='physics/spare']", state="detached", timeout=WAIT_MS)
        root = _root(page)
    finally:
        page.evaluate(SETTING, None)
        page.close()
    assert off
    assert title == "Delete the physics model spare?"
    assert focused == "Cancel"
    assert not (root / "models" / "physics" / "spare.yaml").exists()


SALT = f"{_field('panes.salt')} input"


def _field_writes(page: Page, field: str, after: int) -> list[Any]:
    # The values the fixture's write received for one field, after the first `after` writes.
    return [each["value"] for each in _writes(page, after)[after:] if each["field"] == field]


def _shows(page: Page, box: str, text: str) -> None:
    page.wait_for_function(
        "([box, text]) => document.querySelector(box)?.value === text",
        arg=[box, text],
        timeout=WAIT_MS,
    )


def test_ver102_r_numbers_typed_with_a_power_or_a_unit_reach_the_write_as_typed(
    robust: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, robust.url)
    before = len(_writes(page, 0))
    page.locator(COUNT).fill("1e-6")
    page.locator(COUNT).press("Enter")
    _shows(page, COUNT, "0.000001")
    page.locator(SALT).fill("100 mM")
    page.locator(SALT).press("Enter")
    _shows(page, SALT, "0.1")
    counts = _field_writes(page, "panes.count", before)
    salts = _field_writes(page, "panes.salt", before)
    page.close()
    assert counts == ["1e-6"]
    assert salts == ["100 mM"]


def test_ver102_r_an_optional_number_emptied_is_removed(robust: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, robust.url)
    page.locator(COUNT).fill("6")
    page.locator(COUNT).press("Enter")
    _shows(page, COUNT, "6")
    before = len(_writes(page, 0))
    page.locator(COUNT).fill("")
    page.locator(COUNT).press("Enter")
    # The note the count adds goes once the form is read again with no count.
    page.wait_for_selector(f"{SERVED} [data-note='counted']", state="detached", timeout=WAIT_MS)
    shown = page.locator(COUNT).input_value()
    sent = _field_writes(page, "panes.count", before)
    page.close()
    assert sent == [None]
    assert shown == ""


def test_ver102_r_enter_then_leaving_the_box_writes_once_and_escape_restores_it(
    robust: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, robust.url)
    before = len(_writes(page, 0))
    page.locator(COUNT).fill("8")
    page.locator(COUNT).press("Enter")
    page.locator(COUNT).press("Tab")
    _shows(page, COUNT, "8")
    page.locator(COUNT).fill("9")
    page.locator(COUNT).press("Escape")
    restored = page.locator(COUNT).input_value()
    page.locator(COUNT).press("Tab")
    time.sleep(SETTLE_S)
    sent = _field_writes(page, "panes.count", before)
    page.close()
    assert sent == ["8"]
    assert restored == "8"


def test_ver102_r_a_fields_label_focuses_its_box(robust: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _served(page, robust.url)
    page.locator(f"{_field('panes.count')} .np-Label").click()
    focused = page.evaluate(FOCUSED)
    tag = page.evaluate("() => document.activeElement?.tagName ?? null")
    page.close()
    assert focused == "panes.count"
    assert tag == "INPUT"


PALETTE_KEYS = "() => [...document.querySelectorAll('[role=option]')].map((e) => e.dataset.key)"


def test_ver102_r_the_palette_lists_no_internal_command_and_finds_a_setting_by_a_keyword(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    _execute(page, "app:palette")
    page.wait_for_selector("[role=option]", timeout=WAIT_MS)
    listed = page.evaluate(PALETTE_KEYS)
    page.keyboard.type("cache")
    page.wait_for_selector("[role=option][data-key='setting:store_cap_gb']", timeout=WAIT_MS)
    page.keyboard.press("Enter")
    page.wait_for_selector("[data-field='store_cap_gb']", timeout=WAIT_MS)
    searched = page.get_by_role("searchbox", name="Search the settings").input_value()
    page.close()
    assert not {"app:show-field", "app:show-tool", "app:ask"} & set(listed)
    assert "app:settings" in listed
    assert searched == "Store size cap (GB)"


def test_ver102_r_a_dialog_submits_on_enter(robust: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(robust.url)
    _ready(page)
    page.get_by_role("button", name="New continuum model", exact=True).click()
    page.locator("[role=dialog]").get_by_role("textbox", name="Name").fill("entered")
    page.keyboard.press("Enter")
    _selected(page, "continuum/entered")
    open_dialogs = page.evaluate(OPEN_DIALOG)
    root = _root(page)
    page.close()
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
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.add_init_script(CLIPBOARD)
    page.goto(charged.url)
    _ready(page)
    _execute(page, "app:show-log")
    page.wait_for_selector("[data-region=bottom] .np-LogLine", timeout=WAIT_MS)
    every = page.evaluate(LOG_ROWS)
    page.get_by_role("searchbox", name="Find in the log").fill("queued")
    page.wait_for_function(f"(n) => ({LOG_ROWS})().length < n", arg=len(every), timeout=WAIT_MS)
    found = page.evaluate(LOG_ROWS)
    page.get_by_role("button", name="Copy the lines shown").click()
    page.wait_for_function("() => window.__copied.length === 1", timeout=WAIT_MS)
    copied = page.evaluate("() => window.__copied[0]").split("\n")
    page.close()
    assert found
    assert all("queued" in row.lower() for row in found)
    assert copied == found


@pytest.fixture(scope="module")
def undoing(site: Path, tmp_path_factory: pytest.TempPathFactory) -> Iterator[Served]:
    # Physics' model is edited and its history walked on this server alone; each test types a
    # temperature of its own, so that no test's value is the one the file holds already.
    with _serve(site, "charged-tube", tmp_path_factory) as served:
        yield served


TEMPERATURE = "electrolyte.temperature_K"
TEMPERATURE_BOX = f"{physics_field('electrolyte', TEMPERATURE)} input"
UNDO_NAMES = "(label) => window.__nanopnp.state().history.undo === label"
REDO_NAMES = "(label) => window.__nanopnp.state().history.redo === label"
# Each Ctrl+Z and Ctrl+Shift+Z the page hears, and whether a handler took it from the browser.
KEYS_HEARD = (
    "window.__keys = [];"
    "window.addEventListener('keydown', (e) => { if (e.ctrlKey && e.code === 'KeyZ') "
    "window.__keys.push(e.defaultPrevented); });"
)


@dataclass(frozen=True)
class Edited:
    item: str
    file: Path
    before: bytes
    after: bytes
    label: str


def _physics(page: Page, url: str) -> tuple[str, Path]:
    page.goto(url)
    _ready(page)
    item = show_physics(page)
    select_tool(page, item, "electrolyte")
    return item, physics_root(page) / "models" / "physics" / f"{item.partition('/')[2]}.yaml"


def _becomes(file: Path, expected: bytes) -> bytes:
    deadline = time.monotonic() + WRITTEN_WAIT_S
    while file.read_bytes() != expected and time.monotonic() < deadline:
        time.sleep(0.1)
    return file.read_bytes()


def _type_temperature(page: Page, item: str, file: Path, value: str) -> Edited:
    # Typed and entered in its box, then the box left, so that the next chord reaches the frame.
    before = file.read_bytes()
    box = page.locator(TEMPERATURE_BOX)
    box.fill(value)
    box.press("Enter")
    label = f"Temperature of physics model {item.partition('/')[2]}"
    # The label is every temperature step's, so a test after another waits for the file too.
    deadline = time.monotonic() + WRITTEN_WAIT_S
    while file.read_bytes() == before and time.monotonic() < deadline:
        time.sleep(0.1)
    page.wait_for_function(UNDO_NAMES, arg=label, timeout=WAIT_MS)
    page.evaluate("() => document.activeElement?.blur()")
    return Edited(item, file, before, file.read_bytes(), label)


def _edit_menu(page: Page) -> dict[str, tuple[str, bool]]:
    page.get_by_role("button", name="Edit", exact=True).click()
    page.wait_for_selector("[role=menu][aria-label=Edit]", timeout=WAIT_MS)
    found: dict[str, tuple[str, bool]] = {
        key: (text, disabled)
        for key, text, disabled in page.evaluate(
            "() => [...document.querySelectorAll('[role=menu][aria-label=Edit] [role=menuitem]')]"
            ".map((e) => [e.dataset.key, e.querySelector('span').textContent, "
            "e.getAttribute('aria-disabled') === 'true'])"
        )
    }
    page.keyboard.press("Escape")
    return found


def test_ver102_t_ctrl_z_outside_a_box_undoes_a_typed_value_and_ctrl_shift_z_redoes_it(
    undoing: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "301.25")
    page.keyboard.press("Control+z")
    undone = _becomes(file, edited.before)
    page.wait_for_function(REDO_NAMES, arg=edited.label, timeout=WAIT_MS)
    page.keyboard.press("Control+Shift+z")
    redone = _becomes(file, edited.after)
    page.close()
    assert edited.after != edited.before
    assert undone == edited.before
    assert redone == edited.after


def test_ver102_t_the_edit_menu_after_file_names_the_step_and_holds_redo_where_none_is_undone(
    undoing: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    item, file = _physics(page, undoing.url)
    menus = page.evaluate(
        "() => [...document.querySelectorAll('.np-MenuButton')].map((e) => e.textContent)"
    )
    edited = _type_temperature(page, item, file, "302.25")
    after_edit = _edit_menu(page)
    page.get_by_role("button", name="Edit", exact=True).click()
    page.locator("[role=menuitem][data-key='app:undo']").click()
    undone = _becomes(file, edited.before)
    page.wait_for_function(REDO_NAMES, arg=edited.label, timeout=WAIT_MS)
    after_undo = _edit_menu(page)
    page.close()
    assert menus[:2] == ["File", "Edit"]
    assert after_edit["app:undo"] == (f"Undo: {edited.label}", False)
    assert after_edit["app:redo"] == ("Redo", True)
    assert undone == edited.before
    assert after_undo["app:redo"] == (f"Redo: {edited.label}", False)


def test_ver102_t_ctrl_z_in_a_text_box_is_left_to_the_box_and_undoes_no_step(
    undoing: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.add_init_script(KEYS_HEARD)
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "303.25")
    writes: list[str] = []
    page.on("request", lambda request: writes.append(_api(request.url)))
    box = page.locator(TEMPERATURE_BOX)
    box.click()
    box.press("End")
    page.keyboard.type("5")
    page.keyboard.press("Control+z")
    time.sleep(SETTLE_S)
    heard = page.evaluate("() => window.__keys")
    box.press("Escape")
    page.close()
    assert heard == [False]
    assert "api/write/frame/undo" not in writes
    assert file.read_bytes() == edited.after


def test_ver102_t_a_notice_says_what_was_undone_moving_nothing_and_show_opens_its_field(
    undoing: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "304.25")
    _execute(page, "app:suite-continuum")
    page.wait_for_function("() => window.__nanopnp.state().suite === 'continuum'")
    page.keyboard.press("Control+z")
    notice = page.locator(".np-Notice", has_text=f"Undone: {edited.label}")
    notice.wait_for(timeout=WAIT_MS)
    stayed = _state(page)["suite"]
    notice.get_by_role("button", name="Show", exact=True).click()
    page.wait_for_function(f"() => ({FOCUSED})() === '{TEMPERATURE}'", timeout=WAIT_MS)
    shown = _state(page)
    page.close()
    assert stayed == "continuum"
    assert shown["suite"] == "physics"
    assert shown["selection"] == item


def test_ver102_t_a_second_page_of_the_project_undoes_the_step_the_first_made(
    undoing: Served, browser: Browser
) -> None:
    first = browser.new_page(viewport={"width": 1440, "height": 900})
    second = browser.new_page(viewport={"width": 1440, "height": 900})
    item, file = _physics(first, undoing.url)
    second.goto(undoing.url)
    _ready(second)
    edited = _type_temperature(first, item, file, "305.25")
    second.wait_for_function(UNDO_NAMES, arg=edited.label, timeout=WAIT_MS)
    second.keyboard.press("Control+z")
    undone = _becomes(file, edited.before)
    first.wait_for_function(REDO_NAMES, arg=edited.label, timeout=WAIT_MS)
    first.close()
    second.close()
    assert undone == edited.before


def test_ver102_t_the_palette_lists_undo_and_redo_under_edit(
    undoing: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(undoing.url)
    _ready(page)
    _execute(page, "app:palette")
    page.wait_for_selector("[role=option]", timeout=WAIT_MS)
    sections = page.evaluate(
        "() => Object.fromEntries([...document.querySelectorAll('.np-PaletteSection')].map((s) => "
        "[s.querySelector('.np-PaletteHead').textContent, [...s.querySelectorAll('[role=option]')]"
        ".map((o) => o.dataset.key)]))"
    )
    page.close()
    assert sections.get("Edit") == ["app:redo", "app:undo"]


def test_ver102_u_a_forms_reset_writes_at_once_and_ctrl_z_puts_the_value_back(
    undoing: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "306.25")
    page.locator(physics_field("electrolyte", TEMPERATURE)).get_by_role(
        "button", name="Reset Temperature", exact=True
    ).click()
    deadline = time.monotonic() + WRITTEN_WAIT_S
    while file.read_bytes() == edited.after and time.monotonic() < deadline:
        time.sleep(0.1)
    reset = yaml.safe_load(file.read_text(encoding="utf-8"))
    asked = page.get_by_role("alertdialog").count()
    # The reset's button hides itself and leaves the focus in the field's box, where Ctrl+Z still
    # takes back the reset: nothing was typed there.
    page.wait_for_function(f"() => ({FOCUSED})() === '{TEMPERATURE}'", timeout=WAIT_MS)
    page.keyboard.press("Control+z")
    undone = _becomes(file, edited.after)
    page.close()
    assert "temperature_K" not in reset.get("electrolyte", {})
    assert asked == 0
    assert undone == edited.after


def test_ver102_u_a_changed_values_reset_writes_at_once(undoing: Served, browser: Browser) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    item, file = _physics(page, undoing.url)
    edited = _type_temperature(page, item, file, "307.25")
    _execute(page, "app:show-changes")
    page.locator(f"[data-path='{TEMPERATURE}'] button", has_text="Reset").first.click()
    deadline = time.monotonic() + WRITTEN_WAIT_S
    while file.read_bytes() == edited.after and time.monotonic() < deadline:
        time.sleep(0.1)
    reset = yaml.safe_load(file.read_text(encoding="utf-8"))
    asked = page.get_by_role("alertdialog").count()
    page.close()
    assert "temperature_K" not in reset.get("electrolyte", {})
    assert asked == 0


NODE_ROW = "[data-region='rail'] [data-node='{}']"


def _analysis_tree(page: Page, url: str) -> None:
    page.goto(url)
    _ready(page)
    _execute(page, "app:suite-analysis")
    page.wait_for_selector(NODE_ROW.format("panes/things:one"), timeout=10_000)


def _node_field(page: Page, node: str) -> None:
    page.wait_for_function(
        "(node) => document.querySelector(\"[data-region='properties'] [data-field='panes.node']"
        ' input")?.value === node',
        arg=node,
        timeout=10_000,
    )


def test_ver102_v_a_served_tree_stands_for_the_items_and_a_node_shows_its_tools_form_and_views(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _analysis_tree(page, charged.url)
    before = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.current"
    )
    items = page.locator("[data-region='rail'] [data-item]").count()
    one = page.locator(NODE_ROW.format("panes/things:one"))
    mark = one.locator("[data-mark='warning']").get_attribute("title")
    one.click()
    _node_field(page, "panes/things:one")
    page.wait_for_selector(
        "[data-view-id*='node%20panes%2Fthings%3Aone'], [data-view-id*='node panes/things:one']",
        timeout=10_000,
    )
    selected = _state(page)["selection"]
    # The keys reach the node under it: down, then Enter selects.
    one.focus()
    page.keyboard.press("ArrowDown")
    page.keyboard.press("Enter")
    _node_field(page, "panes/things:inner")
    after = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.current"
    )
    page.close()
    assert items == 0
    assert mark == "two deviations"
    assert selected == "panes/things:one"
    assert after == before


BOTTOM_TABS = "[data-region='bottom'] [role='tab']"


def _bottom_tabs(page: Page) -> tuple[list[str], str]:
    names = page.locator(BOTTOM_TABS).all_inner_texts()
    shown = page.locator(f"{BOTTOM_TABS}[aria-selected='true']").inner_text()
    return [name.strip() for name in names], shown.strip()


def test_ver112_k_analysis_lists_its_tables_in_the_bottom_panel_and_another_suite_the_queue(
    charged: Served, browser: Browser
) -> None:
    # A table tab left in every suite would read Analysis's results under Study; a saved tab the
    # suite does not list would leave the panel with no tab shown.
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _analysis_tree(page, charged.url)
    _execute(page, "app:show-queue")
    page.locator(BOTTOM_TABS, has_text="Probes").click()
    page.wait_for_selector(
        "[data-region='bottom'] .np-PanelView .np-ViewContent :is(table, p)", timeout=10_000
    )
    analysis = _bottom_tabs(page)
    _execute(page, "app:suite-study")
    page.wait_for_function(
        f'() => document.querySelectorAll("{BOTTOM_TABS}").length === 4', timeout=10_000
    )
    study = _bottom_tabs(page)
    saved = _state(page)["workspace"]["frame"]["bottom_tab"]
    _execute(page, "app:suite-analysis")
    page.wait_for_function(
        f'() => document.querySelectorAll("{BOTTOM_TABS}").length === 7', timeout=10_000
    )
    again = _bottom_tabs(page)
    page.close()
    assert analysis == (
        ["Queue", "Log", "Problems", "Changed values", "Probes", "Quantities", "Cut values"],
        "Probes",
    )
    assert study == (["Queue", "Log", "Problems", "Changed values"], "Queue")
    assert saved == "analysis:probes"
    assert again[1] == "Probes"


def _menu_items(page: Page, label: str) -> list[str]:
    page.wait_for_selector(f"[role=menu][aria-label='{label}']", timeout=WAIT_MS)
    return page.evaluate(
        "(label) => [...document.querySelector(`[role=menu][aria-label='${label}']`).children]"
        ".map((each) => each.getAttribute('role') === 'separator' ? '-' : each.textContent.trim())",
        label,
    )


def test_a_plugins_tab_menu_entry_row_command_bus_and_title_reach_the_frame(
    charged: Served, browser: Browser
) -> None:
    # A plugin's tab not listed, its menu entry or row command dropped, a row menu that only its
    # button opens or that Shift+F10 opens with no entry focused, a value the bus does not carry or
    # a title not taken: each leaves the plugin's part unreachable while the page loads with no
    # error.
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto(charged.url)
    _ready(page)
    _execute(page, "app:suite-physics")
    _execute(page, "app:show-queue")
    page.locator(BOTTOM_TABS, has_text="Board").click()
    board = "[data-region='bottom'] [data-bottom-tab='panes:board'] .np-ViewContent"
    page.wait_for_selector(f"{board}:has-text('nothing said')", timeout=WAIT_MS)
    tabs = _bottom_tabs(page)
    page.get_by_role("button", name="Help", exact=True).click()
    help_menu = _menu_items(page, "Help")
    page.get_by_role("menuitem", name="Say on the board").click()
    page.wait_for_selector(f"{board}:has-text('said by the menu')", timeout=WAIT_MS)

    row = page.locator("[data-item='continuum/charged-tube']")
    row.click(button="right")
    row_menu = _menu_items(page, "The continuum model charged-tube")
    page.get_by_role("menuitem", name="Mark this model").click()
    page.wait_for_function("() => window.__panesRun.length === 1", timeout=WAIT_MS)
    row.click()
    page.keyboard.press("Shift+F10")
    by_keys = _menu_items(page, "The continuum model charged-tube")
    focused = page.evaluate("() => document.activeElement?.textContent ?? null")
    page.keyboard.press("Escape")
    run = page.evaluate("() => window.__panesRun")

    _execute(page, "panes:open", {"n": "named"})
    _execute(page, "panes:retitle", {"view": _pane("named"), "title": "Named anew"})
    page.wait_for_function(
        f"() => ({TABS})().some(([label]) => label === 'Named anew')", timeout=WAIT_MS
    )
    titles = page.evaluate(TABS)
    page.close()
    assert tabs == (["Queue", "Log", "Problems", "Changed values", "Board"], "Board")
    assert help_menu[-2:] == ["-", "Say on the board"]
    assert row_menu == ["Clone…", "Rename…", "Delete…", "-", "Mark this model"]
    assert by_keys == row_menu
    assert focused == "Clone…"
    assert run == ["continuum/charged-tube"]
    assert ["Named anew", "Named anew"] in titles


def test_ver102_v_a_heads_add_selects_its_answer_and_a_node_deleted_closes_its_views(
    charged: Served, browser: Browser
) -> None:
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    _analysis_tree(page, charged.url)
    root: str = page.evaluate(
        "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
    )
    before = len(_writes(page, 0))
    page.locator("[data-branch='panes/things'] button[aria-label='Add a thing']").click()
    page.wait_for_function(
        "() => window.__nanopnp.state().selection === 'panes/things:two'", timeout=10_000
    )
    added = _writes(page, before + 1)[before:]
    page.locator(NODE_ROW.format("panes/things:one")).click()
    _node_field(page, "panes/things:one")
    opened = page.locator("[data-view-id*='things']").count()
    page.locator("[data-node-menu='panes/things:one']").click()
    page.get_by_role("menuitem", name="Delete").click()
    dialog = page.get_by_role("alertdialog")
    dialog.wait_for(timeout=10_000)
    dialog.get_by_role("button", name="Delete").click()
    page.wait_for_selector(NODE_ROW.format("panes/things:one"), state="detached", timeout=10_000)
    page.wait_for_function(
        "() => ![...document.querySelectorAll('[data-view-id]')]"
        ".some((node) => decodeURIComponent(node.dataset.viewId).includes('things:one'))",
        timeout=10_000,
    )
    page.close()
    assert {"root": root, "node": "panes/things", "action": "add"} in added
    assert opened >= 1
