"""Render the rebuilt workbench's frame for the design round: its layouts and secondary screens.

    uv run python .claude/scripts/gui/render_workbench.py [--only <group> ...] [--try <dir>] <out>

Groups, each shot light and dark at 1440 x 900:

- ``layouts``: the frame in each layout of the page's ``layout`` parameter, ``a``, ``b`` and
  ``c``, on the charged tube with the boards' map and cut open side by side and Analysis shown
  (``workbench-layout-<layout>[-<what>]-<scheme>``);
- ``boards``: the settings, the palette and a typed query, the changed values, the bottom panel's
  queue, log and problems, each dialog, the help page, the start with no project and a suite not
  yet moved (``workbench-<board>-<scheme>``).

The ``boards`` plugin (``boards/index.js``) is installed as a fixture distribution into
``<out>/site`` with two pictures cropped from the trial's map renders, and put on the servers'
``PYTHONPATH``: it lists Analysis's two tools and opens two stand-in views, each a picture with a
form. One server runs per state, each with a configuration folder of its own, all at once;
``manifest.json`` is written and `shoot.cjs` run over it, and the servers are stopped by closing
their standard input.

With ``--try <dir>``, the page to try is written there as well: the built page and the plugins'
files, the answers of every read the page made while a browser walked the frame on the charged
tube, each renamed within ``[A-Za-z0-9._-]`` and ending ``.json``, and ``boards/try.js``, which
answers the page's reads from them and each write with nothing, since the page has no server
(REV-8.01-1). Exits with `shoot.cjs`'s status (2 if a page did not load), or 1 if a server did not
start.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit

from PIL import Image
from playwright.sync_api import Response, sync_playwright

from nanopnp.gui.web import server
from nanopnp.gui.workbench.app import STATIC

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHOOT = HERE / "shoot.cjs"
BOARDS = HERE / "boards"
MAP_RENDERS = ROOT / "docs" / "design" / "trial" / "map-renders"
VIEWPORT = [1440, 900]
READY = 'body[data-ready="true"]'
SCHEMES = ("light", "dark")
LAYOUTS = ("a", "b", "c")
GROUPS = ("layouts", "boards")
STOP_WITHIN_S = 30

# The views' boxes in the trial's 1440 x 900 shot of its map and cut, each cropped to a picture.
CROPS = {"map": (592, 236, 1008, 848), "cut": (1016, 136, 1438, 868)}
TRIAL_SHOT = "canvas-map-and-cut-in-two-groups-{scheme}.png"

PACKAGE = "nanopnp-fixture-boards"
MODULE = PACKAGE.replace("-", "_")
SOURCE = """from pathlib import Path


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin("boards", Path(__file__).parent / "boards_front", api=0)
"""

# Opens the boards' two views, then puts the cut in an area of its own beside the map.
OPEN_SPLIT: list[str | dict[str, Any]] = [
    {"execute": "app:suite-analysis"},
    {"execute": "boards:open"},
    {"execute": "workspace:split-right"},
]
OPEN: list[str | dict[str, Any]] = [{"execute": "app:suite-analysis"}, {"execute": "boards:open"}]
SIDE_PROPERTIES = '.np-SideBar [role="tab"]:nth-child(2)'

# A board: its name, its state and its steps once the page is ready.
BOARDS_SHOTS: list[tuple[str, str, list[str | dict[str, Any]]]] = [
    ("settings", "charged-tube", [{"execute": "app:settings"}]),
    ("palette", "charged-tube", [{"execute": "app:palette"}]),
    (
        "palette-query",
        "charged-tube",
        [{"execute": "app:palette"}, {"fill": ".np-Palette input", "value": "split"}],
    ),
    ("changes", "charged-tube", [{"execute": "app:show-changes"}]),
    ("queue", "charged-tube", [{"execute": "app:show-queue"}]),
    ("log", "charged-tube", [{"execute": "app:show-log"}]),
    ("problems", "refused", [{"execute": "app:show-problems"}]),
    ("open-project", "charged-tube", [{"execute": "app:open-project"}]),
    ("import-case", "charged-tube", [{"execute": "app:import-case"}]),
    ("export", "charged-tube", [{"execute": "app:export"}]),
    ("quit", "charged-tube", [{"execute": "app:quit"}]),
    ("help", "charged-tube", [{"execute": "app:help"}]),
    ("start", "empty", []),
    ("start-c", "empty", []),
    ("new-project", "empty", [{"execute": "app:new-project"}]),
    ("not-moved", "charged-tube", [{"execute": "app:suite-meso"}]),
]


def install_boards(site: Path) -> None:
    """Write the boards' fixture distribution into ``site``, with its pictures."""
    if site.exists():
        shutil.rmtree(site)
    site.mkdir(parents=True)
    (site / f"{MODULE}.py").write_text(SOURCE, encoding="utf-8")
    info = site / f"{MODULE}-1.0.dist-info"
    info.mkdir()
    (info / "METADATA").write_text(
        f"Metadata-Version: 2.1\nName: {PACKAGE}\nVersion: 1.0\n", encoding="utf-8"
    )
    (info / "entry_points.txt").write_text(
        f"[nanopnp.extensions]\n{MODULE} = {MODULE}:register\n", encoding="utf-8"
    )
    front = site / "boards_front"
    front.mkdir()
    shutil.copy(BOARDS / "index.js", front / "index.js")
    for scheme in SCHEMES:
        with Image.open(MAP_RENDERS / TRIAL_SHOT.format(scheme=scheme)) as shot:
            for noun, box in CROPS.items():
                shot.crop(box).save(front / f"{noun}-{scheme}.png")


def start(state: str, out: Path, site: Path) -> tuple[subprocess.Popen[str], str]:
    """Start the rebuilt workbench in ``state`` with the boards; return it and its address."""
    config = out / "config" / state
    config.mkdir(parents=True, exist_ok=True)
    paths = [str(site), *filter(None, [os.environ.get("PYTHONPATH")])]
    environment = {
        **os.environ,
        "NANOPNP_CONFIG": str(config),
        "PYTHONPATH": os.pathsep.join(paths),
    }
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "nanopnp.gui.web.server",
            "--no-browser",
            "--next",
            "--state",
            state,
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env=environment,
    )
    assert process.stdout is not None
    found = server.READY.match(process.stdout.readline().strip())
    if found is None:
        process.kill()
        raise SystemExit(f"the server in state {state} printed no ready line")
    return process, found.group(1)


def with_layout(address: str, layout: str) -> str:
    """Return the address with the page's ``layout`` parameter set."""
    parts = urlsplit(address)
    query = [*parse_qsl(parts.query), ("layout", layout)]
    return parts._replace(query=urlencode(query)).geturl()


def entry(
    identifier: str, address: str, layout: str, scheme: str, click: list[str | dict[str, Any]]
) -> dict[str, Any]:
    """One manifest entry: the frame in ``layout`` and ``scheme``, after ``click``."""
    shot: dict[str, Any] = {
        "id": f"workbench-{identifier}-{scheme}",
        "url": with_layout(address, layout),
        "ready": READY,
        "viewport": VIEWPORT,
        "scheme": scheme,
        "wait_ms": 500,
    }
    if click:
        shot["click"] = click
    return shot


def layout_entries(address: str) -> list[dict[str, Any]]:
    """Return the three layouts' shots; the first opens and splits the views the rest find."""
    entries: list[dict[str, Any]] = []
    for layout in LAYOUTS:
        for scheme in SCHEMES:
            entries.append(
                entry(
                    f"layout-{layout}", address, layout, scheme, OPEN_SPLIT if not entries else OPEN
                )
            )
    for scheme in SCHEMES:
        entries.append(entry("layout-c-properties", address, "c", scheme, [*OPEN, SIDE_PROPERTIES]))
    return entries


def board_entries(addresses: dict[str, str]) -> list[dict[str, Any]]:
    """Return the secondary screens' shots, in layout ``b``, the start's second in ``c``."""
    return [
        entry(name, addresses[state], "c" if name == "start-c" else "b", scheme, click)
        for name, state, click in BOARDS_SHOTS
        for scheme in SCHEMES
    ]


# What a frozen answer is named: its path under `api/` and its query, every other character `_`.
def frozen_name(address: str) -> str:
    parts = urlsplit(address)
    tail = parts.path.split("/api/", 1)[1]
    query = urlencode([(key, value) for key, value in parse_qsl(parts.query) if key != "token"])
    return re.sub(r"[^A-Za-z0-9._-]", "_", tail + ("_" + query if query else "")) + ".json"


TRY_SCRIPT = BOARDS / "try.js"

# The walk whose reads the page to try answers: each layout, the boards open, each dialog and tab.
TRY_WALK = [
    "app:suite-analysis",
    "boards:open",
    "workspace:split-right",
    "app:settings",
    "app:palette",
    "app:help",
    "app:open-project",
    "app:new-project",
    "app:import-case",
    "app:export",
    "app:show-queue",
    "app:show-log",
    "app:show-problems",
    "app:show-changes",
]
SERVED = {".html", ".js", ".css", ".json", ".txt", ".png"}


def write_try(address: str, folder: Path, site: Path) -> None:
    """Write the page to try into ``folder``, its reads frozen from a walk of ``address``."""
    frozen: dict[str, bytes] = {}
    with sync_playwright() as handle:
        browser = handle.chromium.launch(executable_path=os.environ.get("NANOPNP_CHROMIUM") or None)
        page = browser.new_page(viewport={"width": VIEWPORT[0], "height": VIEWPORT[1]})

        def keep(response: Response) -> None:
            url = response.url
            if (
                "/api/" in url
                and response.request.method == "GET"
                and "/api/events" not in url
                and response.ok
            ):
                frozen[frozen_name(url)] = response.body()

        page.on("response", keep)
        for layout in LAYOUTS:
            page.goto(with_layout(address, layout))
            page.wait_for_selector(READY, timeout=90_000)
            for command in TRY_WALK:
                page.evaluate(
                    "(id) => window.__nanopnp.execute(id).catch(() => undefined)", command
                )
                page.keyboard.press("Escape")
                page.wait_for_timeout(200)
        browser.close()
    if folder.exists():
        shutil.rmtree(folder)
    shutil.copytree(
        STATIC,
        folder,
        ignore=lambda _, names: [
            n for n in names if Path(n).suffix and Path(n).suffix not in SERVED
        ],
    )
    shutil.copytree(site / "boards_front", folder / "plugins" / "boards")
    (folder / "frozen").mkdir()
    for name, body in frozen.items():
        (folder / "frozen" / name).write_bytes(body)
    shutil.copy(TRY_SCRIPT, folder / "try.js")
    page_file = folder / "index.html"
    text = page_file.read_text(encoding="utf-8")
    page_file.write_text(
        text.replace("<head>", '<head>\n    <script src="./try.js"></script>', 1), encoding="utf-8"
    )


def main(argv: list[str]) -> int:
    """Shoot the frame into the directory named last in ``argv``."""
    groups = list(GROUPS)
    try_folder: Path | None = None
    if argv[:1] == ["--only"]:
        groups = []
        argv = argv[1:]
        while argv and argv[0] in GROUPS:
            groups.append(argv.pop(0))
    if argv[:1] == ["--try"] and len(argv) > 1:
        try_folder = Path(argv[1])
        argv = argv[2:]
    if len(argv) != 1 or not groups:
        print(__doc__)
        return 64
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    site = out / "site"
    install_boards(site)
    states = ["charged-tube"] + (["empty", "refused"] if "boards" in groups else [])
    servers: list[subprocess.Popen[str]] = []
    try:
        with ThreadPoolExecutor(len(states)) as pool:
            started = list(pool.map(lambda state: start(state, out, site), states))
        servers = [process for process, _ in started]
        addresses = {state: address for state, (_, address) in zip(states, started, strict=True)}
        manifest: list[dict[str, Any]] = []
        if "layouts" in groups:
            manifest += layout_entries(addresses["charged-tube"])
        if "boards" in groups:
            manifest += board_entries(addresses)
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        status = subprocess.run(
            ["node", str(SHOOT), str(out / "manifest.json"), str(out)]
        ).returncode
        if try_folder is not None:
            write_try(addresses["charged-tube"], try_folder, site)
        return status
    finally:
        for process in servers:
            if process.stdin is not None:
                process.stdin.close()
        for process in servers:
            try:
                process.wait(STOP_WITHIN_S)
            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
