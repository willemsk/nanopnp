"""The frame's tests' fixture plugin, its server and their helpers.

The four ``test_gui_frame*.py`` files import from here. The fixture plugin ``panes`` registers
tools, a tree and views over values it holds in the server's memory; its write ``reset`` empties
them, and a test of a shared server sends it at its entry after ``gui_server.reset``.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import quote, urlsplit

import pytest

from tests.conftest import write_extension_distribution
from tests.gui.gui_server import Served, Servers, Site, post, reset, until

if TYPE_CHECKING:
    from playwright.sync_api import Page

READY_WAIT_MS = 90_000
READY = "() => document.body.dataset.ready === 'true' || document.body.dataset.ready === 'failed'"
WAIT_MS = 10_000
WRITTEN_WAIT_S = 10.0
"""How long a test waits for the fixture plugin's log, or a project's file, to hold a write."""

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
        return ServedForm(sections=[FormSection(fields=[label])]).model_dump(mode="json")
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
        notes.append(FormNote(id="progress", tone="info", title="Progress",
                              lines=[f"Step {count} of 100."], quiet=True))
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
    if field == "panes.file":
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


def reset(context):
    VALUES.clear()
    SHOWN.clear()
    context.changed("panes:form")
    context.changed("panes:tree")


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin(
        "panes", Path(__file__).parent / "panes_front", api=0,
        reads={
            "form": form, "writes": writes, "states": states, "shown": shown_list, "tree": tree,
        },
        writes={
            "set": set_value, "state": set_state, "shown": shown, "verdict": set_verdict,
            "act": tree_act, "reset": reset,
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


def _write_panes(folder: Path) -> None:
    write_extension_distribution(folder, package=PANES_PACKAGE, version="1.0", source=PANES_SOURCE)
    front = folder / "panes_front"
    front.mkdir()
    (front / "index.js").write_text(PANES_MODULE, encoding="utf-8")


PANES_SITE = Site("panes", _write_panes)
"""The fixture plugin ``panes``, written once per worker."""


def reset_panes(served: Served) -> None:
    """Empty the fixture plugin's values and the rows it heard shown; its log of writes grows."""
    post(served, "panes", "reset")


def shared(servers: Servers, state: str) -> Served:
    """Return the worker's server of ``state`` with the fixture plugin, reset for this test."""
    served = servers.get(state, PANES_SITE)
    reset(served)
    reset_panes(served)
    return served


@pytest.fixture
def charged(servers: Servers) -> Served:
    return shared(servers, "charged-tube")


def ready(page: Page) -> None:
    """Wait until the page says it is ready, and fail where it failed."""
    page.wait_for_function(READY, timeout=READY_WAIT_MS)
    error = page.evaluate("() => window.__nanopnp.error")
    assert page.evaluate("() => document.body.dataset.ready") == "true", error


def state(page: Page) -> dict[str, Any]:
    """Return the page's state, as its test hook gives it."""
    found: dict[str, Any] = page.evaluate("() => window.__nanopnp.state()")
    return found


def execute(page: Page, command: str, args: dict[str, Any] | None = None) -> None:
    """Run a command of the page, as the palette does, and wait for its end."""
    page.evaluate("([id, args]) => window.__nanopnp.execute(id, args)", [command, args or {}])


def frames(page: Page) -> None:
    """Wait for two of the page's animation frames, so that what a handler set is drawn."""
    page.evaluate(
        "() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))"
    )


def project_root(page: Page) -> Path:
    """Return the folder of the project the page shows."""
    return Path(
        page.evaluate(
            "async () => (await (await fetch('api/read/frame/project')).json()).value.root"
        )
    )


def api(url: str) -> str:
    """Return a request's path from ``api/`` on, or nothing where it is not the server's API."""
    path = urlsplit(url).path
    return path[path.index("/api/") + 1 :] if "/api/" in path else ""


SERVED = "[data-tool='panes:served']"
STUDY = "study/charged-tube"
FOCUSED = "() => document.activeElement?.closest('[data-field]')?.dataset.field ?? null"
OPEN_DIALOG = "() => document.querySelectorAll('[role=dialog]').length"
NOTICE_SAYS = (
    "(text) => [...document.querySelectorAll('.np-Notice')]"
    ".some((e) => e.textContent.includes(text))"
)


def field(path: str) -> str:
    """Return the selector of a field of the fixture's served form."""
    return f"{SERVED} [data-field='{path}']"


def served_form(page: Page, url: str) -> None:
    """Open the page and show the fixture's served form under the study."""
    page.goto(url)
    ready(page)
    # Study's own tools stand before the fixture's under the study: its row is chosen by its tool.
    execute(page, "app:show-tool", {"item": STUDY, "tool": "panes:served"})
    page.wait_for_selector(f"{SERVED} [data-field='panes.count']", timeout=WAIT_MS)


def _log(page: Page, read: str, count: int) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []

    def holds() -> bool:
        found[:] = page.evaluate(
            "async (read) => (await (await fetch(`api/read/panes/${read}`)).json()).value", read
        )
        return len(found) >= count

    until(holds, f"the fixture's {read} holding {count}", WRITTEN_WAIT_S)
    return found


def writes(page: Page, count: int) -> list[dict[str, Any]]:
    """Return the fixture's log of writes once it holds at least ``count``."""
    return _log(page, "writes", count)


def shown_rows(page: Page, count: int) -> list[dict[str, Any]]:
    """Return the rows the fixture heard shown once it holds at least ``count``."""
    return _log(page, "shown", count)


def pane(n: str, item: str | None = None) -> str:
    """Return the id of the fixture's pane ``n``, of ``item`` where it names one."""
    subject = {"n": n, **({"item": item} if item else {})}
    pairs = "&".join(f"{key}={quote(value, safe='')}" for key, value in sorted(subject.items()))
    return f"panes:pane?{pairs}"


def new_model(page: Page, kind: str, name: str) -> None:
    """Make a model of ``kind`` named ``name`` in the page's project, as its dialog does."""
    made = page.evaluate(
        "async ([kind, name]) => { const project = await (await fetch('api/read/frame/project'))"
        ".json(); return (await fetch('api/write/frame/new-model', {method: 'POST', headers: "
        "{'content-type': 'application/json'}, body: JSON.stringify({kind, name, root: "
        "project.value.root})})).ok; }",
        [kind, name],
    )
    assert made, f"the {kind} model {name} was not made"
