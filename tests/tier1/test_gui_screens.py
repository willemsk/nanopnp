"""VER-78: each state loads each screen of today's workbench, and its server keeps its contract."""

from __future__ import annotations

import contextlib
import hashlib
import http.client
import json
import os
import queue
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from nanopnp.api.project import Project
from nanopnp.gui.web import server
from nanopnp.gui.web.screens import SCREENS, Screen
from nanopnp.gui.web.states import STATES

if TYPE_CHECKING:
    from playwright.sync_api import Browser, Page, Playwright

BROWSER_ARGS = ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader"]
READY_WAIT_MS = 90_000
READY_WAIT_S = 120
STOP_WITHIN_S = 10
TAIL_CHARACTERS = 4000


# Returns (playwright, browser), or skips, or fails where the gate requires a browser.
def _launch() -> tuple[Playwright, Browser]:
    sync = pytest.importorskip("playwright.sync_api")
    required = os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1"
    handle = sync.sync_playwright().start()
    try:
        path = os.environ.get("NANOPNP_CHROMIUM")
        browser = handle.chromium.launch(args=BROWSER_ARGS, executable_path=path or None)
    except Exception as error:
        handle.stop()
        if required:
            pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and no browser launches: {error}")
        pytest.skip(f"no browser: {error}")
    return handle, browser


@pytest.fixture(scope="module")
def browser() -> Iterator[Browser]:
    handle, chromium = _launch()
    yield chromium
    chromium.close()
    handle.stop()


CLI = ["-c", "import sys; from nanopnp.cli import main; sys.exit(main(sys.argv[1:]))", "gui"]
MODULE = ["-m", "nanopnp.gui.web.server"]


def _start(
    *arguments: str, entry: list[str] = MODULE, config: Path | None = None
) -> tuple[subprocess.Popen[str], re.Match[str]]:
    # The settings and the last project are the user's, so a test server keeps its own.
    environment = {**os.environ, **({} if config is None else {"NANOPNP_CONFIG": str(config)})}
    command = [sys.executable, *entry, "--no-browser", *arguments]
    process, line = _launched(command, environment)
    found = server.READY.match(line)
    if found is None:
        process.kill()
        raise AssertionError(f"the first line of output is not the ready line: {line!r}")
    return process, found


# Starts the server and returns its first line of output. A server that prints none within
# READY_WAIT_S, or ends first, is killed, and the test fails with its command and the tail of
# its errors.
def _launched(
    command: list[str], environment: dict[str, str] | None = None
) -> tuple[subprocess.Popen[str], str]:
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace") as errors:
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=errors,
            text=True,
            env=environment,
        )
        stdout = process.stdout
        assert stdout is not None
        lines: queue.Queue[str] = queue.Queue()
        threading.Thread(target=lambda: lines.put(stdout.readline()), daemon=True).start()
        line: str | None
        try:
            line = lines.get(timeout=READY_WAIT_S)
        except queue.Empty:
            line = None
        if line:
            return process, line.strip()
        process.kill()
        with contextlib.suppress(subprocess.TimeoutExpired):
            process.wait(STOP_WITHIN_S)
        errors.seek(0)
        tail = errors.read()[-TAIL_CHARACTERS:]
        ended = f"within {READY_WAIT_S} s" if line is None else "before the server ended"
        pytest.fail(f"no ready line {ended} from {command}: {tail}")


# Closes the server's input, waits for it to stop, and kills it whatever the wait raised.
def _stop(process: subprocess.Popen[str]) -> None:
    assert process.stdin is not None
    process.stdin.close()
    try:
        process.wait(STOP_WITHIN_S)
    finally:
        process.kill()


@pytest.fixture(scope="module", params=STATES)
def running(
    request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[tuple[str, str]]:
    config = tmp_path_factory.mktemp(f"config-{request.param}")
    process, found = _start("--classic", "--state", request.param, entry=CLI, config=config)
    yield request.param, found.group(1)
    _stop(process)


@pytest.mark.parametrize("screen", SCREENS, ids=lambda screen: screen.id)
def test_ver78_every_state_loads_every_screen_with_its_controls(
    running: tuple[str, str], browser: Browser, screen: Screen
) -> None:
    state, url = running
    errors: list[str] = []
    foreign: list[str] = []
    origin = url.split("/?")[0]
    page = browser.new_page(viewport={"width": 1000, "height": 640})
    page.on("pageerror", lambda error: errors.append(f"page error: {error}"))
    page.on("console", lambda m: errors.append(f"console: {m.text}") if m.type == "error" else None)
    page.on(
        "request",
        lambda r: (
            foreign.append(r.url) if not r.url.startswith((origin, "data:", "blob:")) else None
        ),
    )
    page.goto(url)  # the token in the address sets the cookie every later request carries
    page.goto(origin + screen.path)
    page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
    hidden = [
        name
        for name in screen.controls
        if not page.locator(f"[data-control={name}]").first.is_visible()
    ]
    page.close()
    assert hidden == [], f"{state}/{screen.id}: controls not visible"
    assert errors == [], f"{state}/{screen.id}"
    assert foreign == [], f"{state}/{screen.id}: a request left the origin"


def test_ver78_a_refused_item_is_in_the_problems_list_and_opens_its_suite(
    browser: Browser, tmp_path: Path
) -> None:
    process, found = _start("--classic", "--state", "refused", entry=CLI, config=tmp_path)
    url = found.group(1)
    origin = url.split("/?")[0]
    page = browser.new_page(viewport={"width": 1000, "height": 640})
    try:
        page.goto(url)
        page.goto(origin + "/study?panel=problems")
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        entry = page.locator("[data-control=problem-item]", has_text="continuum/").first
        assert "radius_nm" in entry.inner_text()
        assert "1 problem" in page.locator("[data-control=problems-count]").inner_text()
        entry.click()
        page.wait_for_url(origin + "/continuum", timeout=READY_WAIT_MS)
    finally:
        page.close()
        _stop(process)


@pytest.fixture
def workbench(browser: Browser, tmp_path: Path) -> Iterator[tuple[Page, str, Path]]:
    process, found = _start("--classic", "--state", "empty", entry=CLI, config=tmp_path)
    url = found.group(1)
    page = browser.new_page(viewport={"width": 1000, "height": 640})
    page.goto(url)
    yield page, url.split("/?")[0], tmp_path
    page.close()
    _stop(process)


def _ready(page: Page, url: str) -> None:
    page.goto(url)
    page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)


def test_ver78_a_theme_chosen_in_the_settings_holds_after_a_reload(
    workbench: tuple[Page, str, Path],
) -> None:
    page, origin, config = workbench
    _ready(page, origin + "/settings")
    page.locator("[data-control=settings-theme]").click()
    page.get_by_role("option", name="Dark").click()
    page.wait_for_function("document.documentElement.dataset.theme === 'dark'")
    _ready(page, origin + "/molecular")
    assert page.evaluate("document.documentElement.dataset.theme") == "dark"
    assert "theme: dark" in (config / "workbench.yaml").read_text(encoding="utf-8")


def test_ver78_a_rebound_shortcut_runs_its_command_and_the_old_chord_nothing(
    workbench: tuple[Page, str, Path],
) -> None:
    page, origin, _ = workbench
    _ready(page, origin + "/settings")
    page.locator("[data-control=key-suite-molecular]").click()
    page.wait_for_function("window.frame.capturing")
    page.keyboard.press("Control+KeyW")  # a browser keeps it, so the settings refuse it
    page.get_by_text("kept by the browser").wait_for()
    assert "Alt+Shift+1" in page.locator("[data-control=key-suite-molecular]").inner_text()
    page.locator("[data-control=key-suite-study]").click()
    page.wait_for_function("window.frame.capturing")
    page.keyboard.press("Control+Alt+KeyY")
    page.wait_for_function(
        "document.querySelector('[data-control=key-suite-study]').innerText.includes('Ctrl+Alt+Y')"
    )
    _ready(page, origin + "/molecular")
    page.keyboard.press("Alt+Shift+Digit5")  # the old chord of the study suite
    page.wait_for_timeout(1000)
    assert page.url == origin + "/molecular"
    page.keyboard.press("Control+Alt+KeyY")
    page.wait_for_url(origin + "/study", timeout=READY_WAIT_MS)


def test_ver78_l_a_setting_found_by_its_word_sets_the_page_and_writes_its_file(
    workbench: tuple[Page, str, Path],
) -> None:
    page, origin, config = workbench
    _ready(page, origin + "/settings")
    page.locator("[data-control=settings-search]").fill("compact")
    page.locator("[data-control=setting-density]").wait_for()
    # The density row shows before the filter too: the theme row hiding says the filter ran.
    page.locator("[data-control=setting-theme]").wait_for(state="hidden", timeout=READY_WAIT_MS)
    page.locator("[data-control=settings-density]").get_by_text("Compact").click()
    page.wait_for_function("document.documentElement.dataset.density === 'compact'")
    assert "density: compact" in (config / "workbench.yaml").read_text(encoding="utf-8")
    _ready(page, origin + "/molecular?palette=compact")
    found = page.locator("[data-control=palette-item]", has_text="Settings: Density")
    assert found.is_visible()


def test_ver78_l_a_project_value_writes_the_project_file(browser: Browser, tmp_path: Path) -> None:
    project = Project.create(tmp_path / "project")
    process, found = _start("--classic", str(project.root), entry=CLI, config=tmp_path / "config")
    origin = found.group(1).split("/?")[0]
    page = browser.new_page(viewport={"width": 1000, "height": 640})
    try:
        page.goto(found.group(1))
        _ready(page, origin + "/settings?setting=significant_figures")
        page.locator("[data-control=settings-scope]").get_by_text("Project").click()
        # The scope rebuilds the page's fields; a user-only setting leaving shows the rebuild done.
        page.locator("[data-control=setting-theme]").wait_for(state="detached")
        figures = page.locator("[data-control=settings-significant_figures]")
        figures.fill("6")
        figures.press("Tab")
        page.locator("[data-control=reset-significant_figures]").wait_for()
        assert Project.open(project.root).window.settings == {"significant_figures": 6}
        assert not (tmp_path / "config" / "workbench.yaml").exists()
    finally:
        page.close()
        _stop(process)


def test_ver78_m_the_charge_map_shows_both_views_each_built_once(
    browser: Browser, tmp_path: Path
) -> None:
    process, found = _start("--classic", "--state", "charged-tube", entry=CLI, config=tmp_path)
    url = found.group(1)
    origin = url.split("/?")[0]
    page = browser.new_page(viewport={"width": 1000, "height": 640})
    try:
        page.goto(url)
        _ready(page, origin + "/meso/charge")
        page.evaluate("window.marker = 'kept'")
        assert page.locator("[data-control=molecule]").is_visible()
        assert page.locator("[data-control=plane]").is_visible()
        page.locator("[data-control=suite-molecular]").click()
        page.wait_for_url(origin + "/molecular/prepare", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        assert not page.locator("[data-control=plane]").is_visible()
        # The suite's icon opens the tool last used in it, both views as they were left.
        page.locator("[data-control=suite-meso]").click()
        page.wait_for_url(origin + "/meso/charge", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        assert page.evaluate("window.marker") == "kept"
        assert page.evaluate("window.nano.builds") == 1
        assert page.evaluate("window.nano.canvas.builds") == 1
        assert page.locator("[data-control=molecule]").is_visible()
        assert page.locator("[data-control=plane]").is_visible()
    finally:
        page.close()
        _stop(process)


def test_ver78_m_a_tool_change_keeps_the_window_and_builds_the_molecule_once(
    browser: Browser, tmp_path: Path
) -> None:
    process, found = _start("--classic", "--state", "empty", entry=CLI, config=tmp_path)
    url = found.group(1)
    origin = url.split("/?")[0]
    page = browser.new_page(viewport={"width": 1000, "height": 640})
    try:
        page.goto(url)
        _ready(page, origin + "/molecular/prepare")
        page.evaluate("window.marker = 'kept'")
        for tool in ("view", "prepare"):
            page.locator(f"[data-control=tool-link-{tool}]").click()
            page.wait_for_url(origin + f"/molecular/{tool}", timeout=READY_WAIT_MS)
            page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
            assert page.locator("[data-control=molecule]").is_visible()
        # The suite's icon opens the tool last used in it, in the same window.
        page.locator("[data-control=suite-study]").click()
        page.wait_for_url(origin + "/study/overview", timeout=READY_WAIT_MS)
        page.locator("[data-control=suite-molecular]").click()
        page.wait_for_url(origin + "/molecular/prepare", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        assert page.evaluate("window.marker") == "kept"
        assert page.evaluate("window.nano.builds") == 1
    finally:
        page.close()
        _stop(process)


def test_ver78_m_two_continuum_tools_build_the_canvas_once_and_keep_the_molecule(
    browser: Browser, tmp_path: Path
) -> None:
    process, found = _start("--classic", "--state", "charged-tube", entry=CLI, config=tmp_path)
    url = found.group(1)
    origin = url.split("/?")[0]
    page = browser.new_page(viewport={"width": 1000, "height": 640})
    try:
        page.goto(url)
        _ready(page, origin + "/molecular/prepare")
        page.evaluate("window.marker = 'kept'")
        page.locator("[data-control=suite-continuum]").click()
        page.wait_for_url(origin + "/continuum/region", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        page.locator("[data-control=tool-link-mesh]").click()
        page.wait_for_url(origin + "/continuum/mesh", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        assert page.locator("[data-control=plane]").is_visible()
        assert not page.locator("[data-control=molecule]").is_visible()
        assert page.evaluate("window.nano.canvas.builds") == 1
        page.locator("[data-control=suite-molecular]").click()
        page.wait_for_url(origin + "/molecular/prepare", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        assert page.evaluate("window.marker") == "kept"
        assert page.evaluate("window.nano.builds") == 1
        assert page.locator("[data-control=molecule]").is_visible()
        assert not page.locator("[data-control=plane]").is_visible()
    finally:
        page.close()
        _stop(process)


def test_ver78_m_continuum_and_physics_tools_share_the_canvas_and_keep_the_molecule(
    browser: Browser, tmp_path: Path
) -> None:
    process, found = _start("--classic", "--state", "charged-tube", entry=CLI, config=tmp_path)
    url = found.group(1)
    origin = url.split("/?")[0]
    page = browser.new_page(viewport={"width": 1000, "height": 640})
    try:
        page.goto(url)
        _ready(page, origin + "/molecular/prepare")
        page.evaluate("window.marker = 'kept'")
        page.locator("[data-control=suite-continuum]").click()
        page.wait_for_url(origin + "/continuum/region", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        # Equations draws its own view: the frame's region is hidden beside it.
        page.locator("[data-control=suite-physics]").click()
        page.wait_for_url(origin + "/physics/equations", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        assert page.locator("[data-control=tool-view]").is_visible()
        assert not page.locator("[data-control=plane]").is_visible()
        # Electrolyte's plots are a chart's; Conditions draws on the canvas.
        for tool, view in (("electrolyte", "chart"), ("conditions", "plane")):
            page.locator(f"[data-control=tool-link-{tool}]").click()
            page.wait_for_url(origin + f"/physics/{tool}", timeout=READY_WAIT_MS)
            page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
            assert page.locator(f"[data-control={view}]").is_visible()
            assert not page.locator("[data-control=molecule]").is_visible()
        page.locator("[data-control=suite-continuum]").click()
        page.wait_for_url(origin + "/continuum/region", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        assert page.evaluate("window.nano.canvas.builds") == 1
        page.locator("[data-control=suite-molecular]").click()
        page.wait_for_url(origin + "/molecular/prepare", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        assert page.evaluate("window.marker") == "kept"
        assert page.evaluate("window.nano.builds") == 1
        assert page.locator("[data-control=molecule]").is_visible()
    finally:
        page.close()
        _stop(process)


def test_ver78_n_the_settings_open_as_a_window_over_the_open_tool(
    browser: Browser, tmp_path: Path
) -> None:
    process, found = _start("--classic", "--state", "empty", entry=CLI, config=tmp_path)
    url = found.group(1)
    origin = url.split("/?")[0]
    page = browser.new_page(viewport={"width": 1000, "height": 640})
    try:
        page.goto(url)
        _ready(page, origin + "/molecular/view")
        page.evaluate("window.marker = 'kept'")
        page.locator("[data-control=tool-link-prepare]").click()
        page.wait_for_url(origin + "/molecular/prepare", timeout=READY_WAIT_MS)
        page.wait_for_selector('body[data-screen-ready="1"]', timeout=READY_WAIT_MS)
        page.keyboard.press("Control+Comma")
        page.locator("[data-control=settings-search]").wait_for(timeout=READY_WAIT_MS)
        assert page.url == origin + "/molecular/prepare"
        assert page.locator("[data-control=tool-pane]").count() == 1
        page.locator("[data-control=settings-close]").click()
        page.locator("[data-control=settings-search]").wait_for(
            state="hidden", timeout=READY_WAIT_MS
        )
        assert page.evaluate("window.marker") == "kept"
        assert page.evaluate("window.nano.builds") == 1
    finally:
        page.close()
        _stop(process)


def _status(
    url: str, path: str, *, host: str | None = None, cookie: str | None = None
) -> tuple[int, str | None]:
    port = int(re.search(r":(\d+)/", url).group(1))  # type: ignore[union-attr]
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    headers = {"Host": host} if host else {}
    if cookie:
        headers["Cookie"] = cookie
    connection.request("GET", path, headers=headers)
    response = connection.getresponse()
    return response.status, response.getheader("Set-Cookie")


def _outside_address() -> str | None:
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("192.0.2.1", 9))
        address: str = probe.getsockname()[0]
    except OSError:
        return None
    finally:
        probe.close()
    return None if address.startswith("127.") else address


def test_ver78_the_server_keeps_its_contract() -> None:
    process, found = _start("--classic")
    url = found.group(1)
    token = url.split("token=")[1]
    port = int(re.search(r":(\d+)/", url).group(1))  # type: ignore[union-attr]
    try:
        address = _outside_address()
        if address is not None:
            with pytest.raises(OSError), socket.create_connection((address, port), timeout=3):
                pass
        assert _status(url, "/api/health")[0] == 403
        assert _status(url, f"/api/health?token={token}", host="evil.example")[0] == 403
        assert _status(url, "/api/health?token=wrong")[0] == 403
        status, cookie = _status(url, f"/api/health?token={token}")
        assert status == 200
        assert cookie is not None and "HttpOnly" in cookie and "SameSite=Strict" in cookie
        assert cookie.startswith(f"{server.COOKIE}_")
        assert _status(url, "/api/health", cookie=cookie.split(";")[0])[0] == 200
        assert _status(url, "/api/health?token=%C3%A9")[0] == 403
        assert process.stdin is not None
        started = time.monotonic()
        process.stdin.close()
        assert process.wait(STOP_WITHIN_S) == 0
        assert time.monotonic() - started < STOP_WITHIN_S
    finally:
        process.kill()
    terminated, _ = _start("--classic")
    try:
        terminated.send_signal(signal.SIGTERM)
        terminated.wait(STOP_WITHIN_S)
    finally:
        terminated.kill()


def test_ver78_the_command_line_entry_writes_its_ready_line_as_json(tmp_path: Path) -> None:
    # The settings and the last project are the user's, so a test server keeps its own.
    environment = {**os.environ, "NANOPNP_CONFIG": str(tmp_path)}
    process, line = _launched(
        [sys.executable, *CLI, "--no-browser", "--classic", "--json"], environment
    )
    try:
        assert process.stdin is not None
        record = json.loads(line)
        assert server.READY.match(f"nanopnp-gui ready {record['ready']}")
        process.stdin.close()
        assert process.wait(STOP_WITHIN_S) == 0
    finally:
        process.kill()


def test_ver78_the_reloading_server_prints_its_line_and_stops_with_its_input() -> None:
    process, found = _start("--classic", "--dev", "--port", "0")
    try:
        token = found.group(1).split("token=")[1]
        for _ in range(60):
            try:
                if _status(found.group(1), f"/api/health?token={token}")[0] == 200:
                    break
            except OSError:
                pass
            time.sleep(0.5)
        else:
            raise AssertionError("the reloading server never answered")
        assert process.stdin is not None
        process.stdin.close()
        assert process.wait(STOP_WITHIN_S) == 0
    finally:
        process.kill()


def test_ver78_the_server_cancels_the_solves_it_started() -> None:
    class Solve:
        running = True
        cancelled = False

        def cancel(self) -> None:
            self.cancelled = True

    solve = Solve()
    server.track(solve)  # type: ignore[arg-type]
    server._stop_children()
    assert solve.cancelled


@pytest.mark.parametrize("library", ["molstar", "katex", "uplot"])
def test_con09_the_vendored_libraries_are_unmodified(library: str) -> None:
    folder = Path(server.__file__).parent / "assets" / library
    notice = (folder / "NOTICE.md").read_text(encoding="utf-8")
    shipped = [
        path
        for path in sorted(folder.rglob("*"))
        if path.is_file() and path.name != "NOTICE.md" and not path.name.startswith("LICENSE")
    ]
    assert shipped
    for path in shipped:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert digest in notice, f"{path.name} differs from the build NOTICE.md names"


@pytest.fixture(scope="module")
def solved(tmp_path_factory: pytest.TempPathFactory) -> Iterator[str]:
    # The charged tube solved, swept over its bias and compared: a server shared by the (o) tests.
    process, found = _start(
        "--classic", "--state", "solved", entry=CLI, config=tmp_path_factory.mktemp("config-solved")
    )
    yield found.group(1)
    _stop(process)


SOLVE_WAIT_MS = 180_000


def _opened(browser: Browser, url: str, path: str) -> tuple[Page, list[str], list[str]]:
    origin = url.split("/?")[0]
    errors: list[str] = []
    requests: list[str] = []
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.on("pageerror", lambda error: errors.append(f"page error: {error}"))
    page.on("console", lambda m: errors.append(f"console: {m.text}") if m.type == "error" else None)
    page.on("request", lambda r: requests.append(r.url))
    page.goto(url)
    _ready(page, origin + path)
    return page, errors, requests


def _viewer(page: Page, control: str) -> dict[str, object]:
    script = (
        "(control) => { const f = document.querySelector(`iframe[data-control=${control}]`);"
        " const v = f && f.contentWindow && f.contentWindow.__nanopnp_viewer;"
        " return v && (v.ready || v.error) ? v : null; }"
    )
    page.wait_for_function(script, arg=control, timeout=SOLVE_WAIT_MS)
    return dict(page.evaluate(script, control))


def test_ver78_o_the_explorer_draws_its_runs_map_and_a_two_point_iv(
    solved: str, browser: Browser
) -> None:
    page, errors, _ = _opened(browser, solved, "/analysis/explorer")
    try:
        page.wait_for_selector('#analysis-map[data-map-ready="1"]', timeout=SOLVE_WAIT_MS)
        iv = page.evaluate(
            "(() => { const c = nano.charts.get('analysis-iv-chart');"
            " return {x: c.spec.series[0].x, notes: c.notes.textContent}; })()"
        )
    finally:
        page.close()
    assert sorted(set(iv["x"])) == [-50.0, 50.0], iv
    assert re.search(r"recorded conductance, its current over its bias: [\d.]+ nS", iv["notes"]), iv
    assert errors == []


def test_ver78_o_on_the_mesh_fetches_the_scene_from_the_origin_and_draws_it(
    solved: str, browser: Browser
) -> None:
    origin = solved.split("/?")[0]
    page, errors, requests = _opened(browser, solved, "/analysis/explorer")
    try:
        page.wait_for_selector('#analysis-map[data-map-ready="1"]', timeout=SOLVE_WAIT_MS)
        page.locator("[data-control=analysis-on-mesh] button:has-text('Mesh')").click()
        page.wait_for_selector("iframe[data-control=analysis-scene]", timeout=SOLVE_WAIT_MS)
        viewer = _viewer(page, "analysis-scene")
    finally:
        page.close()
    assert viewer["ready"] is True, viewer
    assert origin + "/vendor/webgui/webgui.js" in requests
    assert any(url.startswith(origin + "/api/analysis/scene?") for url in requests)
    assert errors == []


def test_ver78_o_the_comparison_draws_its_difference_and_its_cuts_two_series(
    solved: str, browser: Browser
) -> None:
    page, errors, _ = _opened(browser, solved, "/analysis/compare")
    try:
        page.wait_for_selector(
            '#analysis-map-difference[data-map-ready="1"]', timeout=SOLVE_WAIT_MS
        )
        # The cut is drawn after the maps, and a map marks itself ready when its image loads.
        page.wait_for_function(
            "() => window.nano?.charts?.get('analysis-cut-chart')?.spec !== undefined",
            timeout=SOLVE_WAIT_MS,
        )
        series = page.evaluate(
            "nano.charts.get('analysis-cut-chart').spec.series"
            ".map((s) => s.y.filter((v) => v !== null).length)"
        )
    finally:
        page.close()
    assert len(series) == 2 and all(count > 0 for count in series), series
    assert errors == []


def test_ver78_o_the_pairs_scenes_take_one_colour_range(solved: str, browser: Browser) -> None:
    origin = solved.split("/?")[0]
    page, errors, requests = _opened(browser, solved, "/analysis/compare")
    try:
        page.locator("[data-control=analysis-view] button:has-text('Mesh')").click()
        for index in (0, 1):
            page.wait_for_selector(
                f"iframe[data-control=analysis-scene-{index}]", timeout=SOLVE_WAIT_MS
            )
            assert _viewer(page, f"analysis-scene-{index}")["ready"] is True
        fetched = sorted({url for url in requests if "/api/analysis/scene?" in url})
        scenes = [page.request.get(url).json() for url in fetched]
    finally:
        page.close()
    ranges = {(scene["funcmin"], scene["funcmax"]) for scene in scenes}
    assert len(scenes) == 2 and len(ranges) == 1, ranges
    assert all(url.startswith((origin, "data:", "blob:")) for url in requests)
    assert errors == []
