"""Render the rebuilt workbench's frame for the design round: its layouts and secondary screens.

    uv run python .claude/scripts/gui/render_workbench.py [--only <group> ...] [--try <dir>] <out>
    uv run python .claude/scripts/gui/render_workbench.py --try <dir> <out> --states <file>
    uv run python .claude/scripts/gui/render_workbench.py --kit <out> [<kit.cjs's options>]

Groups, each shot light and dark at 1440 x 900 and at 2560 x 1440 (``-2560`` after the board's
name), the author's two sizes:

- ``layouts``: the frame in its one layout, ``a`` (WB-65), on the charged tube with the boards'
  map and cut open side by side, the map active and Analysis shown
  (``workbench-layout-a[-2560]-<scheme>``);
- ``boards``: the settings and their keys, the palette and a typed query, the changed values as a
  list and a table, the bottom panel's queue, log and problems, each dialog, the help page, the
  folded tree's counts on the suites' bar, the start with no project with and without recent
  projects, and a suite not yet moved
  (``workbench-<board>[-2560]-<scheme>``), each on Analysis with the boards open.

Each shot first runs ``workspace:reset-layout``, so that no shot finds the views another left. The
servers' home is ``<out>/home``, with two project folders, which the configuration lists as recent,
and a case file, so that the dialogs and the start list something, and ``measured.csv``, a measured
current against the bias in mV and pA with its error, which Analysis's state ``measured`` adds to
its plot as ``~/measured.csv``.

The ``boards`` plugin (``boards/index.js``) is installed as a fixture distribution into
``<out>/site`` with two pictures cropped from the trial's map renders, beside the gallery
(``gallery/gallery.py``), whose commands open the shared views, and put on the servers'
``PYTHONPATH``: it lists Analysis's two tools and opens two stand-in views, each a picture with a
form. One server runs per state, each with a configuration folder of its own, all at once;
``manifest.json`` is written and `shoot.cjs` run over it, and the servers are stopped by closing
their standard input.

With ``--try <dir>``, the page to try is written there as well: the built page and the plugins'
files, the answers of every read the page made while a browser walked the frame on the charged
tube, each renamed within ``[A-Za-z0-9._-]`` and ending ``.json``, and ``boards/try.js``, which
answers the page's reads from them and each write with nothing, since the page has no server
(REV-8.01-1). With ``--states <file>`` after ``<out>``, the page to try is all that is written: its
reads are frozen from a walk of that states file's states, each at its ``query``, on the server of
its first state, each node of the shown suite's tree selected in turn after the first; a state
whose ``query`` names a ``grouping`` other than the first state's is left out, since the page's
reads cannot tell two groupings apart.

With ``--kit <out>``, each server of ``frame.states.json`` that the options' states and marks ask
for starts, the states file is written to ``<out>/states.json`` with each state's address, and
``kit.cjs --phase frame`` measures K1, K2, cut, words, K3 and K11 over it, given the options after
(``--json``, ``--only``, ``--state-ids``, ``--shots``). ``--states <file>`` after ``<out>`` names
another states file, as the shared views' ``gallery/views.states.json``, whose ``measures`` add C3,
P1 and P3 to kit.cjs's marks, and K6 where its ``open`` names a cut. A state's ``query`` sets
parameters of its page's address, its ``layout`` among them, as Analysis's ``analysis.states.json``
picks the design round's layouts and groupings by them; a states file with ``"boards": false``
leaves out the boards' stand-in tools, which a suite's own tools would meet. A server marked
``fixture`` has the gallery read the trial's fixture run (``fixture.sh``); one marked ``terms`` has
a package's two single terms installed (``composer_terms.py``), which the composer's states add to
a model; one that names ``{"project": "pore"}`` in place of a state opens a fresh copy of its own
of the pore's whole project (``pore.py``), built once into ``<git dir>/wp8.08/pore-<digest>``, the
digest of its script, so that a changed script builds afresh; ``{"project": "empty"}`` a new project
with no item (``empty.py``); ``{"project": "asked", "variant": "three"}`` a project in which an
assistant's requests wait, built afresh as its variant says, with that variant's budget in the
server's settings folder (``asked.py``); ``{"project": "assisted", "variant": "talk", "live":
true}`` that project with the conversations of its variant, whose model service this process plays
until its servers stop, or, without ``live``, one that nothing answers (``assisted.py``);
``{"project": "fine"}`` a copy of the finely meshed tube
(``fine.py``); ``{"project": "big"}`` the one build of the big project (``big.py``), served where it
lies, about 17 minutes to build; ``{"project": "solved"}`` a project of its own solved as the state
``solved`` is (``solved.py``), which outlives the server under ``<out>/projects/<server>/solved``
for ``exact.py analysis``. With ``--frames <out>`` in place of ``--kit``, ``frames.cjs --states``
measures C1, C2, K7 and P2 over the states file's ``measures``, or, with ``--measures <name>`` after
the states file, over the entry of that name in its ``named_measures``, which has a server and steps
of its own. ``NANOPNP_GUI_CACHE`` names the folder that holds ``wp8.01/fixture`` and the built
projects' ``wp8.08/`` in place of the repository's common git folder. Exits with the script's
status, or 1 if a server did not start.
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit

from PIL import Image
from playwright.sync_api import Page, Response, sync_playwright

from nanopnp.gui.workbench import server
from nanopnp.gui.workbench.app import STATIC
from nanopnp.gui.workbench.interface import ARRAYS_MEDIA_TYPE
from nanopnp.io.project import Workspace
from nanopnp_dev.stand_in import StandIn

HERE = Path(__file__).resolve().parent
SHOOT = HERE / "shoot.cjs"
BOARDS = HERE / "boards"
VIEWPORT = [1440, 900]
SIZES = {"": VIEWPORT, "-2560": [2560, 1440]}
READY = 'body[data-ready="true"]'
SCHEMES = ("light", "dark")
LAYOUTS = ("a",)
GROUPS = ("layouts", "boards")
STOP_WITHIN_S = 30

# The frame's parts a digest card crops by name, beside its `data-region`s and the open dialog,
# menu or list box, which `shoot.cjs` boxes on every shot.
BOXES = {
    "menus": ".np-Menus",
    "changed": ".np-Changed",
    "commands": ".np-PaletteButton",
    "tree": ".np-Tree",
    # The folded tree's counts and states stand on the suites' bar (WB-103).
    "folded": ".np-ActivityBar",
    "status": ".np-StatusLine",
    "palette": ".np-Palette",
    "start": ".np-StartPage",
    "banner": ".np-Banner",
    "settings": ".np-Sheet",
}

# The views' inner boxes in the trial's 1440 x 900 shot of its map and cut, each cropped to a
# picture without the area's edge.
CROPS = {"map": (592, 236, 1008, 848), "cut": (1016, 136, 1433, 863)}
TRIAL_SHOT = "canvas-map-and-cut-in-two-groups-{scheme}.png"

PACKAGE = "nanopnp-fixture-boards"
MODULE = PACKAGE.replace("-", "_")
SOURCE = """from pathlib import Path


def register(registrar):
    registrar.written_for(0)
    registrar.workbench_plugin("boards", Path(__file__).parent / "boards_front", api=0)
"""

# The states and their servers, the boards' among them, are `frame.states.json`'s, which `kit.cjs`
# measures too. Each board's steps open the boards' two views on Analysis and put the cut in an
# area of its own beside the map; Analysis's tree is the results', which lists no model to open. A
# state that names its own `viewport` is the kit's alone, shot by `kit.cjs --shots` at that size,
# since a board is shot at the two sizes of `SIZES`.
STATES_FILE = HERE / "frame.states.json"
SPEC: dict[str, Any] = json.loads(STATES_FILE.read_text(encoding="utf-8"))


def expand(steps: list[Any]) -> list[str | dict[str, Any]]:
    """Return ``steps`` with each ``@<macro>`` replaced by its steps, themselves expanded."""
    out: list[str | dict[str, Any]] = []
    for step in steps:
        if isinstance(step, str) and step.startswith("@"):
            out += expand(SPEC["macros"][step[1:]])
        else:
            out.append(step)
    return out


OPEN_SPLIT = expand(["@open-split"])
SERVERS: tuple[str, ...] = tuple(SPEC["servers"])
# A state naming its `theme` chooses that theme in its steps, so it is shot in that scheme alone.
BOARDS_SHOTS: list[tuple[str, str, list[str | dict[str, Any]], tuple[str, ...]]] = [
    (
        state["id"],
        state["server"],
        expand(state["steps"]),
        (state["theme"],) if "theme" in state else SCHEMES,
    )
    for state in SPEC["states"]
    if not state["id"].startswith("layout-") and "viewport" not in state
]
# The boards whose steps change the project or the settings of their server, which each of their
# shots therefore needs afresh.
CHANGING = frozenset(state["id"] for state in SPEC["states"] if state.get("changes"))
KIT = HERE / "kit.cjs"

HOME_PROJECTS = ("pore-a", "pore-b")
TRIAL_CASE = HERE / "trial.case.yaml"
MEASURED = "bias,current,err\n-50,-1650,80\n-25,-830,50\n0,4,30\n25,870,50\n50,1760,90\n"
"""A measured current against the bias in the servers' home, near the charged tube's solved one."""

POINTS = "boundary_conditions.bias_V,electrolyte.concentration_M\n0.05,0.15\n0.1,0.15\n0.1,1.0\n"
"""Points of a sweep in the servers' home, a row each, which Sweep imports."""


def install_boards(site: Path, boards: bool = True) -> None:
    """Write the boards' distribution into ``site``, or only the gallery's if not ``boards``."""
    if site.exists():
        shutil.rmtree(site)
    site.mkdir(parents=True)
    if not boards:
        install_gallery(site)
        return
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
        with Image.open(BOARDS / TRIAL_SHOT.format(scheme=scheme)) as shot:
            for noun, box in CROPS.items():
                shot.crop(box).save(front / f"{noun}-{scheme}.png")
    install_gallery(site)


def install_gallery(site: Path) -> None:
    """Write the gallery's fixture distribution into ``site``, beside the boards'."""
    spec = importlib.util.spec_from_file_location(
        "gallery_fixture", HERE / "gallery" / "gallery.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.install(site)


def make_home(out: Path) -> Path:
    """Write the servers' home: two project folders, a case file, a measured file and points."""
    home = out / "home"
    if home.exists():
        shutil.rmtree(home)
    for name in HOME_PROJECTS:
        (home / "Projects" / name).mkdir(parents=True)
    shutil.copy(TRIAL_CASE, home / "charged-tube.case.yaml")
    (home / "measured.csv").write_text(MEASURED, encoding="utf-8")
    (home / "points.csv").write_text(POINTS, encoding="utf-8")
    return home


FIXTURE_VARIABLE = "NANOPNP_GALLERY_FIXTURE"
CACHE_VARIABLE = "NANOPNP_GUI_CACHE"
"""The variable that names the cache's folder, on a machine with no repository."""


def fixture_folder() -> Path:
    """Return the trial's fixture folder, which ``fixture.sh`` fills."""
    cache = os.environ.get(CACHE_VARIABLE)
    if cache:
        return Path(cache).resolve() / "wp8.01" / "fixture"
    common = subprocess.run(
        ["git", "-C", str(HERE), "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return Path(common) / "wp8.01" / "fixture"


PROJECTS = ("pore", "solved", "empty", "asked", "assisted", "fine", "big")
"""The projects a states file's server may open, each a kept script's of this folder."""

BUILT_IN_PLACE = ("solved", "empty", "asked", "assisted")
"""The projects built afresh for each server where it serves them, not copied from one built once:
their records name their folders whole (``solved.py``), or a budget's or a conversation's file is
named by the project's path (``asked.py``, ``assisted.py``)."""

SERVED_IN_PLACE = ("big",)
"""The projects built once, where every server serves them: too long a build to make afresh, and
their records name their folders whole. A measure puts back what it changes."""


HELD_S = 3600.0
"""How long the played service holds an answer that a state waits for, longer than a run."""

SERVICES: list[StandIn] = []
"""The model services that this process plays for its servers, which :func:`stop` ends."""

BUILDING = threading.Lock()
"""Held while a project is built, which the servers' threads start at once."""


def project_folder(name: str, out: Path, server: str, variant: str | None = None) -> Path:
    """Return the project ``name`` for ``server``, built once and then copied afresh under ``out``.

    One of ``BUILT_IN_PLACE`` is built afresh there, as its ``variant`` where the server names one,
    and one of ``SERVED_IN_PLACE`` is the build.
    """
    if name not in PROJECTS:
        raise SystemExit(f"no project {name}: the projects are {', '.join(PROJECTS)}")
    copy = out / "projects" / server / name
    if name in BUILT_IN_PLACE:
        shutil.rmtree(copy, ignore_errors=True)
        # One solve at a time: two threads of one process in NGSolve crash, or solve to NaN.
        with BUILDING:
            # An assisted project's variant is its conversations', held once its server is known.
            kept_script(name).build(
                copy, *([] if variant is None or name == "assisted" else [variant])
            )
        return copy
    digest = hashlib.sha256((HERE / f"{name}.py").read_bytes()).hexdigest()[:12]
    cache = fixture_folder().parent.parent / "wp8.08" / f"{name}-{digest}"
    if name in SERVED_IN_PLACE:
        with BUILDING:
            if not (cache / "built").is_file():
                shutil.rmtree(cache, ignore_errors=True)
                cache.parent.mkdir(parents=True, exist_ok=True)
                kept_script(name).build(cache)
        return cache
    with BUILDING:
        if not (cache / "nanopnp-project.yaml").is_file():
            build_project(name, cache)
    # Each server writes its own copy: servers that open one project share no folder.
    shutil.rmtree(copy, ignore_errors=True)
    shutil.copytree(cache, copy)
    return copy


def kept_script(name: str) -> Any:  # noqa: ANN401
    """Return the kept script ``<name>.py`` of this folder, loaded as a module."""
    spec = importlib.util.spec_from_file_location(f"{name}_fixture", HERE / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_project(name: str, cache: Path) -> None:
    """Build the project ``name`` by its kept script into ``cache``."""
    module = kept_script(name)
    staged = cache.with_name(f".{name}.{os.getpid()}")
    shutil.rmtree(staged, ignore_errors=True)
    module.build(staged)
    shutil.rmtree(cache, ignore_errors=True)
    staged.rename(cache)


def start(
    name: str,
    out: Path,
    site: Path,
    servers: dict[str, Any] | None = None,
    seat: str | None = None,
) -> tuple[subprocess.Popen[str], str]:
    """Start the server ``name`` of the rebuilt workbench with the boards; return it, its URL.

    ``seat`` names the folders of a server started again for one shot.
    """
    seat = seat or name
    listed = SPEC["servers"] if servers is None else servers
    state, recent = listed[name].get("state"), listed[name]["recent"]
    project, terms = listed[name].get("project"), listed[name].get("terms", False)
    variant, live = listed[name].get("variant"), listed[name].get("live", False)
    opened = (
        ["--state", state]
        if project is None
        else ["--project", str(project_folder(project, out, seat, variant))]
    )
    extra: dict[str, str] = {}
    if listed[name].get("fixture"):
        folder = fixture_folder()
        if not (folder / "run" / "fields.npz").is_file():
            raise SystemExit(f"no fixture run at {folder}: run .claude/scripts/gui/fixture.sh")
        extra[FIXTURE_VARIABLE] = str(folder)
    config = out / "config" / seat
    if config.exists():
        shutil.rmtree(config)
    config.mkdir(parents=True)
    home = out / "home"
    if recent:
        listed = [home / "Projects" / project for project in HOME_PROJECTS]
        (config / "recent-projects").write_text("".join(f"{p}\n" for p in listed), "utf-8")
    paths = [str(site), *filter(None, [os.environ.get("PYTHONPATH")])]
    if terms:
        # A folder of its own, so that no other server of the run offers the package's terms.
        paths.insert(0, str(kept_script("composer_terms").install(out / "terms" / seat)))
    environment = {
        **os.environ,
        "HOME": str(home),
        "NANOPNP_CONFIG": str(config),
        "PYTHONPATH": os.pathsep.join(paths),
        **extra,
    }
    if project == "asked":
        # In a process of its own, so that the budget goes to the server's settings folder.
        budget = [sys.executable, str(HERE / "asked.py"), "budget", opened[1], variant]
        subprocess.run(budget, env=environment, check=True)
    if project == "assisted":
        talk = [sys.executable, str(HERE / "assisted.py"), "converse", opened[1], variant]
        if live:
            service = StandIn(otherwise=kept_script("assisted").answer, hold_s=HELD_S)
            SERVICES.append(service.__enter__())
            talk += ["--address", service.address]
        subprocess.run(talk, env=environment, check=True)
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "nanopnp.gui.workbench.server",
            "--no-browser",
            *opened,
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
        raise SystemExit(f"the server {name} printed no ready line")
    return process, found.group(1)


def with_layout(address: str, layout: str, query: dict[str, str] | None = None) -> str:
    """Return the address with the page's ``layout`` parameter set, then each of ``query``'s."""
    parts = urlsplit(address)
    asked = {"layout": layout, **(query or {})}
    kept = [(key, value) for key, value in parse_qsl(parts.query) if key not in asked]
    return parts._replace(query=urlencode([*kept, *asked.items()])).geturl()


def entry(
    identifier: str,
    address: str,
    layout: str,
    scheme: str,
    click: list[str | dict[str, Any]],
    size: str = "",
) -> dict[str, Any]:
    """One manifest entry: the frame in ``layout``, ``scheme`` and ``size``, after ``click``."""
    shot: dict[str, Any] = {
        "id": f"workbench-{identifier}{size}-{scheme}",
        "url": with_layout(address, layout),
        "ready": READY,
        "viewport": SIZES[size],
        "scheme": scheme,
        "wait_ms": 500,
        "boxes": BOXES,
    }
    if click:
        shot["click"] = click
    return shot


def layout_entries(address: str) -> list[dict[str, Any]]:
    """Return the layout's shots, each opening and splitting the views itself."""
    return [
        entry(f"layout-{layout}", address, layout, scheme, OPEN_SPLIT, size)
        for size in SIZES
        for layout in LAYOUTS
        for scheme in SCHEMES
    ]


def seated(board: str, server_name: str, size: str, scheme: str) -> str:
    """Return the name of the server that serves one shot of ``board``."""
    return f"{server_name}.{board}{size}-{scheme}" if board in CHANGING else server_name


def board_seats() -> dict[str, str]:
    """Return each server that the boards' shots need, with the state it is started from."""
    return {
        seated(name, server_name, size, scheme): server_name
        for size in SIZES
        for name, server_name, _, schemes in BOARDS_SHOTS
        for scheme in schemes
    }


def board_entries(addresses: dict[str, str]) -> list[dict[str, Any]]:
    """Return the secondary screens' shots."""
    return [
        entry(name, addresses[seated(name, server_name, size, scheme)], "a", scheme, click, size)
        for size in SIZES
        for name, server_name, click, schemes in BOARDS_SHOTS
        for scheme in schemes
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
    "app:new-study",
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


# How long the walk of a states file waits after selecting each node of the tree, in milliseconds.
NODE_WAIT_MS = 2000


def walk_state(page: Page, steps: list[Any]) -> None:
    """Run a state's steps on ``page``: click a selector, execute a command, or wait (4 s)."""
    for step in steps:
        if isinstance(step, str):
            page.click(step, timeout=10_000)
        elif "execute" in step:
            page.evaluate(
                "([id, args]) => window.__nanopnp.execute(id, args).catch(() => undefined)",
                [step["execute"], step.get("args", {})],
            )
        elif "wait" in step:
            page.wait_for_timeout(min(int(step["wait"]), 4000))


def select_each_node(page: Page) -> None:
    """Select each node of the shown suite's tree in turn, so that its form and views are read."""
    nodes = page.eval_on_selector_all(
        '[data-region="rail"] [data-node]', "(each) => each.map((e) => e.dataset.node)"
    )
    for node in nodes:
        found = page.query_selector(f'[data-region="rail"] [data-node="{node}"]')
        if found is not None and found.is_visible():
            found.click()
            page.wait_for_timeout(NODE_WAIT_MS)


def write_try_states(spec: dict[str, Any], address: str, folder: Path, site: Path) -> None:
    """Write the page to try into ``folder``, its reads frozen from a walk of ``spec``'s states."""
    frozen: dict[str, bytes] = {}

    def expanded(steps: list[Any]) -> list[Any]:
        out: list[Any] = []
        for step in steps:
            if isinstance(step, str) and step.startswith("@"):
                out += expanded(spec["macros"][step[1:]])
            else:
                out.append(step)
        return out

    first = spec["states"][0].get("query", {})
    states = [
        state
        for state in spec["states"]
        if state.get("query", {}).get("grouping") == first.get("grouping")
    ]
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
                name = frozen_name(url)
                body = response.body()
                # A scene's arrays are binary, which the page's host serves only as base64 text.
                if response.headers.get("content-type", "").startswith(ARRAYS_MEDIA_TYPE):
                    frozen[name.removesuffix(".json") + ".b64.txt"] = base64.b64encode(body)
                else:
                    frozen[name] = body

        page.on("response", keep)
        for number, state in enumerate(states):
            page.goto(with_layout(address, LAYOUTS[0], state.get("query")))
            page.wait_for_selector(READY, timeout=90_000)
            walk_state(page, expanded(state["steps"]))
            # A node's form and views read alike under each layout: the first state selects each.
            if number == 0:
                select_each_node(page)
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
    for plugin in (site / f"{name}_front" for name in ("boards", "gallery")):
        if plugin.exists():
            shutil.copytree(plugin, folder / "plugins" / plugin.name.removesuffix("_front"))
    (folder / "frozen").mkdir()
    # The arrangement frozen is a new project's, not the one the walk left: each layout of the page
    # lays out its own views.
    frozen["read_frame_workspace.json"] = json.dumps(
        {"value": Workspace().model_dump(mode="json")}
    ).encode()
    for name, body in frozen.items():
        (folder / "frozen" / name).write_bytes(body)
    shutil.copy(TRY_SCRIPT, folder / "try.js")
    page_file = folder / "index.html"
    text = page_file.read_text(encoding="utf-8")
    page_file.write_text(
        text.replace("<head>", '<head>\n    <script src="./try.js"></script>', 1), encoding="utf-8"
    )


def resolve(
    addresses: dict[str, str], spec: dict[str, Any] | None = None, home: Path | None = None
) -> dict[str, Any]:
    """Return the states file with each state's address and its macros expanded, for ``kit.cjs``.

    With ``home``, a write's value ``@home/<name>`` is that file of the servers' home, by its path.
    """
    spec = SPEC if spec is None else spec

    def expanded(steps: list[Any]) -> list[Any]:
        out: list[Any] = []
        for step in steps:
            if isinstance(step, str) and step.startswith("@"):
                out += expanded(spec["macros"][step[1:]])
            elif isinstance(step, dict) and "values" in step:
                out.append({**step, "values": {k: at_home(v) for k, v in step["values"].items()}})
            else:
                out.append(step)
        return out

    def nested(value: Any) -> Any:  # noqa: ANN401
        # The measures hold lists of steps at any depth: `cold`, `redraw`, `screens`.
        if isinstance(value, dict):
            return {key: nested(each) for key, each in value.items()}
        if not isinstance(value, list):
            return value
        macros = any(isinstance(each, str) and each.startswith("@") for each in value)
        if macros or any(isinstance(each, dict) and "values" in each for each in value):
            return expanded(value)
        return [nested(each) for each in value]

    def at_home(value: object) -> object:
        if home is None or not isinstance(value, str) or not value.startswith("@home/"):
            return value
        return str((home / value.removeprefix("@home/")).resolve())

    def placed(entry: dict[str, Any]) -> dict[str, Any]:
        return {
            **entry,
            "url": with_layout(addresses[entry["server"]], LAYOUTS[0], entry.get("query")),
            "steps": expanded(entry["steps"]),
        }

    resolved: dict[str, Any] = {
        "states": [placed(state) for state in spec["states"]],
        "dock": placed(spec["dock"]),
        "keys": {**placed(spec["keys"]), "walk": expanded(spec["keys"].get("walk", []))},
    }
    if "views" in spec:
        resolved["views"] = spec["views"]
    if "measures" in spec:
        resolved["measures"] = nested(placed(spec["measures"]))
        resolved["fixture"] = str(fixture_folder())
    return resolved


def measure(out: Path, script_args: list[str], frames: bool = False) -> int:
    """Run ``kit.cjs --phase frame``, or ``frames.cjs``, over a states file; return its status."""
    spec = SPEC
    if script_args[:1] == ["--states"] and len(script_args) > 1:
        spec = json.loads(Path(script_args[1]).read_text(encoding="utf-8"))
        script_args = script_args[2:]
    if script_args[:1] == ["--measures"] and len(script_args) > 1:
        named = spec.get("named_measures", {})
        if script_args[1] not in named:
            held = ", ".join(named) or "none"
            raise SystemExit(f"no measures {script_args[1]}: the states file names {held}")
        spec = {**spec, "measures": named[script_args[1]]}
        script_args = script_args[2:]
    if not frames:
        spec = _asked(spec, script_args)
    out.mkdir(parents=True, exist_ok=True)
    site = out / "site"
    install_boards(site, spec.get("boards", True))
    home = make_home(out)
    used = {state["server"] for state in spec["states"]} | {
        spec[part]["server"] for part in ("dock", "keys", "measures") if part in spec
    }
    if frames:
        used = {spec["measures"]["server"]}
    names = [name for name in spec["servers"] if name in used]
    servers: list[subprocess.Popen[str]] = []
    try:
        with ThreadPoolExecutor(len(names)) as pool:
            started = list(pool.map(lambda name: start(name, out, site, spec["servers"]), names))
        servers = [process for process, _ in started]
        addresses = {name: address for name, (_, address) in zip(names, started, strict=True)}
        if frames:
            # Only the measures' server runs: the states, the dock and the keys are not measured.
            spec = {
                **spec,
                "states": [],
                "dock": {**spec["dock"], "server": names[0]},
                "keys": {**spec["keys"], "server": names[0]},
            }
        resolved = out / "states.json"
        resolved.write_text(
            json.dumps(resolve(addresses, spec, home), indent=2) + "\n", encoding="utf-8"
        )
        command = (
            ["node", str(HERE / "frames.cjs"), "--states", str(resolved)]
            if frames
            else ["node", str(KIT), "--phase", "frame", "--states", str(resolved)]
        )
        return subprocess.run([*command, *script_args], check=False).returncode
    finally:
        stop(servers)


def _asked(spec: dict[str, Any], script_args: list[str]) -> dict[str, Any]:
    # The part of a states file that kit.cjs's options ask for, so that no other server starts.
    def listed(option: str) -> set[str]:
        at = script_args.index(option) + 1 if option in script_args else len(script_args)
        return set(script_args[at].split(",")) if at < len(script_args) else set()

    states, marks = listed("--state-ids"), listed("--only")
    if states:
        spec = {**spec, "states": [state for state in spec["states"] if state["id"] in states]}
    if marks and not marks & {"c3", "k6", "p1", "p3"}:
        spec = {key: part for key, part in spec.items() if key != "measures"}
    return spec


def stop(servers: list[subprocess.Popen[str]]) -> None:
    """Close each server's input, kill one that outlives the wait, and end the played services."""
    for process in servers:
        if process.stdin is not None:
            process.stdin.close()
    for process in servers:
        try:
            process.wait(STOP_WITHIN_S)
        except subprocess.TimeoutExpired:
            process.kill()
    while SERVICES:
        SERVICES.pop().__exit__(None, None, None)


def main(argv: list[str]) -> int:
    """Shoot the frame into the directory named last in ``argv``, or measure it with ``--kit``."""
    if argv[:1] == ["--kit"] and len(argv) > 1:
        return measure(Path(argv[1]), argv[2:])
    if argv[:1] == ["--frames"] and len(argv) > 1:
        return measure(Path(argv[1]), argv[2:], frames=True)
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
    if try_folder is not None and argv[1:2] == ["--states"] and len(argv) == 3:
        return try_states(try_folder, Path(argv[0]), Path(argv[2]))
    if len(argv) != 1 or not groups:
        print(__doc__)
        return 64
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    site = out / "site"
    install_boards(site)
    make_home(out)
    seats = {"charged-tube": "charged-tube"}
    if "boards" in groups:
        seats |= {name: name for name in SERVERS} | board_seats()
    servers: list[subprocess.Popen[str]] = []
    try:
        with ThreadPoolExecutor(len(seats)) as pool:
            started = list(
                pool.map(lambda seat: start(seats[seat], out, site, seat=seat), list(seats))
            )
        servers = [process for process, _ in started]
        addresses = {seat: address for seat, (_, address) in zip(seats, started, strict=True)}
        manifest: list[dict[str, Any]] = []
        if "layouts" in groups:
            manifest += layout_entries(addresses["charged-tube"])
        if "boards" in groups:
            manifest += board_entries(addresses)
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        status = subprocess.run(
            ["node", str(SHOOT), str(out / "manifest.json"), str(out)], check=False
        ).returncode
        if try_folder is not None:
            write_try(addresses["charged-tube"], try_folder, site)
        return status
    finally:
        stop(servers)


def try_states(folder: Path, out: Path, states_file: Path) -> int:
    """Write the page to try of a states file's states, on the server of its first state."""
    spec = json.loads(states_file.read_text(encoding="utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    site = out / "site"
    install_boards(site, spec.get("boards", True))
    make_home(out)
    name = spec["states"][0]["server"]
    servers: list[subprocess.Popen[str]] = []
    try:
        process, address = start(name, out, site, spec["servers"])
        servers = [process]
        write_try_states(spec, address, folder, site)
        return 0
    finally:
        stop(servers)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
