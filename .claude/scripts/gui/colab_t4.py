"""The page's frames on a Colab T4: the trial's static build, or the rebuilt workbench served.

``colab.sh`` uploads ``t4-build.tgz`` in parts beside the Jupyter root and runs this file in the
session's kernel by ``colab exec -f``. For the trial (WP8.01, D8) the archive holds ``static/`` (a
static build), ``frames.cjs`` and ``args.json``: ``{"machine": <name>, "frames": [<frames.cjs's
arguments after the URL>]}``. The steps: Google's guide (``vulkan-tools``, the
``libnvidia-gl-<major>`` of the driver ``nvidia-smi`` reports, ``google-chrome-stable``, Node 22
by ``n`` where the VM's is older), ``npm install playwright@1.63.0 axe-core@4.14.1``, the build
served by ``python3 -m http.server``, then ``frames.cjs --json`` with ``NANOPNP_CHROMIUM`` naming
Chrome and the guide's flags.

With ``args.json``'s ``workbench``, the rebuilt workbench is measured instead (WP8.15, D10), by its
own server, because a redraw is a write and a static build answers none. The archive then holds
``wheel/`` (the package's wheel), ``constraints.txt`` (the lock's versions, so that the projects'
artefacts keep their keys), ``repo/`` (this folder and the two pictures that
``render_workbench.py`` crops, each at its path from the repository's root) and ``cache/wp8.08/``
(the projects ``fine`` and ``pore``, built). ``uv`` makes a Python 3.12 environment of the wheel
with its ``gui`` and ``structure`` extras and ``playwright``, and ``render_workbench.py --frames``
runs once for each entry of ``RUNS``. The marks are criterion 7's: the drag within 33 ms, the zoom
within 33 ms where the empty page's zoom is, else reported, and the charge map's redraw within
200 ms, each at the 95th percentile. The redraw's line is of a click with the molecule drawn beside
the map, so a redraw whose molecule stopped drawing gates nothing: it is measured once more through
OpenGL, by ``EGL_FLAGS``, and the first is kept as ``meso-vulkan``. A renderer that is not the
card's fails the step ``renderer``, and a mark that timed nothing the step ``marks``, since
``frames.cjs`` exits 0 where one raised.

With ``NANOPNP_T4_DRY=1`` in the environment, as ``colab.sh``'s dry run sets it, ``NANOPNP_T4_ROOT``
names the parts' folder. The machine's own Chrome and Node are used, in software: a module, a file
or a ``git`` call that the pack lacks fails there and not on the card.

It writes ``t4.json`` beside the parts and prints it between ``T4-RESULT-BEGIN`` and
``T4-RESULT-END``: each step with its seconds and output's tail, ``failed_at`` naming the first step
that failed, the machine, and ``frames.cjs``'s object whole. A line every 20 s keeps the CLI's
silence timer from firing.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import subprocess
import tarfile
import time
from pathlib import Path
from typing import Any

PARTS = "t4-build.tgz.part*"
DRY = os.environ.get("NANOPNP_T4_DRY") == "1"
ROOTS = (
    (Path(os.environ["NANOPNP_T4_ROOT"]),)
    if "NANOPNP_T4_ROOT" in os.environ
    else (Path("/"), Path("/content"))
)
WORK = ROOTS[-1] / "t4"
PORT = 8830
PLAYWRIGHT = "playwright@1.63.0"
AXE = "axe-core@4.14.1"
CHROME_DEB = "https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb"
CHROME_FLAGS = (
    "--no-sandbox --headless=new --use-angle=vulkan --enable-features=Vulkan "
    "--disable-vulkan-surface"
)
EGL_FLAGS = "--no-sandbox --headless=new --use-gl=angle --use-angle=gl-egl --ignore-gpu-blocklist"
NODE_MAJOR = 22
HEARTBEAT_S = 20.0
TAIL = 1500
SOFTWARE_FLAGS = "--no-sandbox --enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader"
UV = "uv==0.11.32"
SCRIPTS = Path("repo") / ".claude" / "scripts" / "gui"
RUNS = {
    "continuum": ("continuum.states.json", "--measures fine --marks control,c2"),
    "meso": ("meso.states.json", "--marks redraw"),
}
"""Each run of ``render_workbench.py --frames``: its states file, and the options after it."""
GPU_FRAME_MS = 33


class StepFailedError(Exception):
    """A step's command exited non-zero; the results name it."""


def say(text: str) -> None:
    print(f"t4: {text}", flush=True)


def tail(text: str) -> str:
    return text[-TAIL:]


def shell(steps: list[dict[str, Any]], name: str, command: str, timeout_s: float = 1200.0) -> str:
    """Run ``command`` by bash as step ``name``, a heartbeat every 20 s; return its output."""
    say(f"{name}: {command[:120]}")
    start = time.monotonic()
    log = WORK / "logs" / f"{len(steps):02d}-{name}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w") as out:
        process = subprocess.Popen(
            ["bash", "-c", command], stdout=out, stderr=subprocess.STDOUT, cwd=WORK
        )
        while True:
            try:
                process.wait(timeout=HEARTBEAT_S)
                break
            except subprocess.TimeoutExpired:
                elapsed = time.monotonic() - start
                if elapsed > timeout_s:
                    process.kill()
                    process.wait()
                    break
                say(f"{name}: {elapsed:.0f} s")
    text = log.read_text(errors="replace")
    seconds = round(time.monotonic() - start, 1)
    steps.append(
        {"step": name, "ok": process.returncode == 0, "seconds": seconds, "tail": tail(text)}
    )
    if process.returncode != 0:
        say(f"{name}: exit {process.returncode} after {seconds} s")
        raise StepFailedError(name)
    return text


def unpack(steps: list[dict[str, Any]]) -> Path:
    """Join the uploaded parts, found at the Jupyter root or /content, and extract them."""
    start = time.monotonic()
    for root in ROOTS:
        parts = sorted(root.glob(PARTS))
        if parts:
            break
    else:
        steps.append({"step": "unpack", "ok": False, "seconds": 0.0, "tail": "no parts found"})
        raise StepFailedError("unpack")
    WORK.mkdir(parents=True, exist_ok=True)
    archive = WORK / "t4-build.tgz"
    with archive.open("wb") as out:
        for part in parts:
            out.write(part.read_bytes())
    with tarfile.open(archive) as tar:
        tar.extractall(WORK, filter="data")
    seconds = round(time.monotonic() - start, 1)
    steps.append(
        {"step": "unpack", "ok": True, "seconds": seconds, "tail": f"{len(parts)} parts in {root}"}
    )
    return root


def driver(steps: list[dict[str, Any]]) -> dict[str, str]:
    """Return the card and its driver, as nvidia-smi reports them."""
    query = "nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader"
    name, version, memory = (
        field.strip() for field in shell(steps, "nvidia-smi", query).split(",")
    )
    return {"name": name, "driver": version, "memory": memory}


def setup(steps: list[dict[str, Any]], card: dict[str, str]) -> dict[str, str]:
    """Google's guide: Vulkan's tools, the driver's GL libraries, Chrome and Node."""
    major = card["driver"].split(".")[0]
    apt = "DEBIAN_FRONTEND=noninteractive apt-get"
    shell(steps, "apt-update", f"{apt} update -q")
    gl = f"libnvidia-gl-{major}"
    try:
        shell(steps, "apt-vulkan", f"{apt} install -y -q vulkan-tools {gl}")
    except StepFailedError:
        gl = f"libnvidia-gl-{major}-server"
        shell(steps, "apt-vulkan-server", f"{apt} install -y -q vulkan-tools {gl}")
    installed = shell(steps, "gl-version", f"dpkg-query -W {gl}").split()[-1]
    # Recorded, not gated: a card Vulkan cannot reach shows as SwiftShader in the renderer.
    shell(steps, "vulkaninfo", "vulkaninfo --summary 2>&1; echo exit $?")
    deb = "/tmp/google-chrome-stable.deb"
    shell(steps, "chrome", f"curl -fsSL -o {deb} {CHROME_DEB} && {apt} install -y -q {deb}")
    chrome = shell(steps, "chrome-version", "google-chrome-stable --version").strip()
    node = shell(steps, "node-version", "node --version").strip()
    if int(re.sub(r"^v", "", node).split(".")[0]) < NODE_MAJOR:
        shell(steps, "node", f"npm install -g n && n {NODE_MAJOR} && hash -r")
        node = shell(
            steps, "node-version-after", "PATH=/usr/local/bin:$PATH node --version"
        ).strip()
    return {"gl_package": f"{gl} {installed}", "chrome": chrome, "node": node}


def measure(steps: list[dict[str, Any]], frames_args: list[str]) -> dict[str, Any]:
    """Serve the static build and run frames.cjs on the card; return its object."""
    path = "PATH=/usr/local/bin:$PATH"
    shell(
        steps,
        "npm",
        f"{path} PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --no-save --silent "
        f"{PLAYWRIGHT} {AXE}",
    )
    server = subprocess.Popen(
        ["python3", "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
        cwd=WORK / "static",
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(1.0)
        chrome = shutil.which("google-chrome-stable") or "google-chrome-stable"
        env = f"NANOPNP_CHROMIUM={chrome} NANOPNP_CHROMIUM_ARGS='{CHROME_FLAGS}'"
        arguments = " ".join(frames_args)
        url = f"http://127.0.0.1:{PORT}/"
        shell(
            steps,
            "frames",
            f"{path} {env} node frames.cjs {url} {arguments} --json > frames.json 2> frames.err; "
            "status=$?; tail -c 1500 frames.err; exit $status",
            timeout_s=3600.0,
        )
    finally:
        server.terminate()
    result: dict[str, Any] = json.loads((WORK / "frames.json").read_text())
    return result


def measure_workbench(steps: list[dict[str, Any]]) -> dict[str, Any]:
    """Install the wheel and run ``render_workbench.py --frames``; return each run's object."""
    path = "PATH=/usr/local/bin:$PATH"
    if shutil.which("uv") is None:
        shell(steps, "uv", f"python3 -m pip install -q {UV}")
    shell(steps, "environment", "uv venv -q --python 3.12 env")
    shell(
        steps,
        "wheel",
        "uv pip install -q --python env/bin/python -c constraints.txt "
        '"$(ls wheel/*.whl)[gui,structure]" playwright pillow',
    )
    shell(
        steps,
        "npm",
        f"{path} PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm install --no-save --silent {PLAYWRIGHT}",
    )
    chrome = os.environ.get("NANOPNP_CHROMIUM") or shutil.which("google-chrome-stable")
    flags = SOFTWARE_FLAGS if DRY else CHROME_FLAGS

    def run(name: str, as_name: str, flags: str) -> dict[str, Any]:
        states, options = RUNS[name]
        env = (
            f"NANOPNP_GUI_CACHE={WORK / 'cache'} NODE_PATH={WORK / 'node_modules'} "
            f"NANOPNP_CHROMIUM={chrome} NANOPNP_CHROMIUM_ARGS='{flags}'"
        )
        shell(
            steps,
            f"frames-{as_name}",
            f"{path} {env} env/bin/python {SCRIPTS}/render_workbench.py --frames out/{as_name} "
            f"--states {SCRIPTS}/{states} {options} --json > {as_name}.json 2> {as_name}.err; "
            f"status=$?; tail -c {TAIL} {as_name}.err; exit $status",
            timeout_s=1800.0,
        )
        result: dict[str, Any] = json.loads((WORK / f"{as_name}.json").read_text())
        return result

    found = {name: run(name, name, flags) for name in RUNS}
    if (found["meso"].get("redraw") or {}).get("beside_lost") and not DRY:
        first = found["meso"]
        said = {"step": "meso-egl", "ok": False, "seconds": 0.0}
        try:
            again = run("meso", "meso-egl", EGL_FLAGS)
        except Exception as error:  # the first run's object is kept whatever stopped the second
            steps.append({**said, "tail": repr(error)[:TAIL]})
            return found
        if of_card((again.get("gpu") or {}).get("renderer") or ""):
            found = {**found, "meso": again, "meso-vulkan": first}
        else:
            steps.append({**said, "tail": str(again.get("gpu"))[:TAIL]})
    return found


def workbench_summary(found: dict[str, Any]) -> dict[str, Any]:
    """Criterion 7's marks from the runs' objects; a mark that raised in ``frames.cjs`` misses."""

    def timed(entry: dict[str, Any] | None, line_ms: float) -> dict[str, Any]:
        entry = entry or {}
        p95 = entry.get("p95_ms")
        return {
            **{key: entry.get(key) for key in ("count", "median_ms", "p95_ms")},
            "line_ms": line_ms,
            "met": p95 is not None and p95 <= line_ms,
        }

    continuum, meso = found["continuum"], found["meso"]
    control, c2 = continuum.get("control") or {}, continuum.get("c2") or {}
    redraw = meso.get("redraw") or {}
    marks: dict[str, Any] = {
        "control": {each: timed(control.get(each), GPU_FRAME_MS) for each in ("drag", "zoom")},
        "drag": timed(c2.get("drag"), GPU_FRAME_MS),
        "zoom": timed(c2.get("zoom"), GPU_FRAME_MS),
        "redraw": timed(redraw, redraw.get("line_ms", 200)),
    }
    marks["drag"]["unchanged"] = marks["zoom"]["unchanged"] = c2.get("unchanged")
    marks["redraw"]["lost"] = redraw.get("lost")
    for name in ("drag", "zoom"):
        marks[name]["met"] = marks[name]["met"] and c2.get("unchanged") == 0
    marks["redraw"]["met"] = marks["redraw"]["met"] and redraw.get("lost") == 0
    # The line is of a click with the molecule drawn beside the map.
    marks["redraw"]["beside_lost"] = redraw.get("beside_lost")
    marks["redraw"]["gates"] = redraw.get("beside_lost") == 0
    # The zoom gates only where the empty page's own zoom is within the line (RUL-P8.3-7).
    empty = marks["control"]["zoom"]
    marks["zoom"]["gates"] = empty["met"] if empty["count"] else None
    for name in ("control", "c2"):
        if "error" in (continuum.get(name) or {}):
            marks[f"{name}_error"] = continuum[name]["error"]
    if "error" in redraw:
        marks["redraw"]["error"] = redraw["error"]
    return marks


def unmeasured(found: dict[str, Any]) -> list[str]:
    """Say of each mark that timed nothing why, as far as ``frames.cjs`` does."""
    said = []
    for run, name, parts in (
        ("continuum", "control", ("drag", "zoom")),
        ("continuum", "c2", ("drag", "zoom")),
        ("meso", "redraw", ()),
    ):
        mark = found[run].get(name) or {}
        timed = [mark.get(part) or {} for part in parts] or [mark]
        if not all(entry.get("count") for entry in timed):
            why = "its view drew nothing" if mark.get("drew") is False else "no step was timed"
            said.append(f"{name}: {mark.get('error', why)}")
    return said


def measure_card(
    steps: list[dict[str, Any]], result: dict[str, Any], frames_args: list[str]
) -> None:
    """Measure the static build and write its marks into ``result``."""
    frames = measure(steps, frames_args)
    renderer = (frames.get("gpu") or {}).get("renderer") or ""
    result.update(
        chromium=frames.get("chromium"),
        gpu=frames.get("gpu"),
        renderer=renderer,
        on_card=of_card(renderer),
        viewport=frames.get("viewport"),
        marks=summary(frames),
        page_errors=frames.get("page_errors", []),
        raw={"frames": frames},
    )


def measure_served(steps: list[dict[str, Any]], result: dict[str, Any]) -> None:
    """Measure the served workbench and write its marks into ``result``."""
    found = measure_workbench(steps)
    renderers = {(each.get("gpu") or {}).get("renderer") or "" for each in found.values()}
    result.update(
        chromium=found["continuum"].get("chromium"),
        gpu=found["continuum"].get("gpu"),
        renderer=", ".join(sorted(renderers)),
        on_card=all(of_card(renderer) for renderer in renderers),
        viewport=found["continuum"].get("viewport"),
        marks=workbench_summary(found),
        page_errors=[error for each in found.values() for error in each.get("page_errors", [])],
        raw=found,
    )
    if not result["on_card"] and not DRY:
        steps.append({"step": "renderer", "ok": False, "seconds": 0.0, "tail": result["renderer"]})
        raise StepFailedError("renderer")
    if said := unmeasured(found):
        steps.append({"step": "marks", "ok": False, "seconds": 0.0, "tail": tail("\n".join(said))})
        raise StepFailedError("marks")


def of_card(renderer: str) -> bool:
    """Whether a renderer's name is the card's, and not software's."""
    return "NVIDIA" in renderer and "SwiftShader" not in renderer


def summary(frames: dict[str, Any]) -> dict[str, Any]:
    """C1, C2 and P2 as kit.sh writes them, from frames.cjs's object."""
    routes = frames.get("routes") or []
    marks: dict[str, Any] = {}
    if routes and all("c1" in r for r in routes):
        marks["C1"] = {
            "routes": {r["route"]: r["c1"] for r in routes},
            "met": any(r["c1"].get("met") for r in routes),
        }
    if routes and all("c2" in r for r in routes):
        marks["C2"] = {
            "routes": {
                r["route"]: {k: v for k, v in r["c2"].items() if k not in ("drag_ms", "zoom_ms")}
                for r in routes
            },
            "chosen": frames.get("chosen"),
            "met": bool(frames.get("chosen")),
        }
    if frames.get("p2"):
        p2 = frames["p2"]
        marks["P2"] = {
            key: p2.get(key) for key in ("route", "median_ms", "p95_ms", "missed", "met")
        }
    return marks


def main() -> None:
    steps: list[dict[str, Any]] = []
    result: dict[str, Any] = {
        "machine": "t4",
        "when": datetime.datetime.now(datetime.UTC).isoformat(),
        "failed_at": None,
    }
    root = ROOTS[-1]
    try:
        root = unpack(steps)
        args = json.loads((WORK / "args.json").read_text())
        result["machine"] = args.get("machine", "t4")
        if not DRY:
            card = driver(steps)
            result["card"] = card
            result["software"] = setup(steps, card)
        if args.get("workbench"):
            measure_served(steps, result)
        else:
            measure_card(steps, result, args.get("frames", []))
    except StepFailedError as error:
        result["failed_at"] = str(error)
    except Exception as error:  # any fault is recorded with the step it stopped at
        result["failed_at"] = steps[-1]["step"] if steps else "start"
        result["error"] = f"{type(error).__name__}: {error}"[:TAIL]
    result["steps"] = steps
    text = json.dumps(result, indent=1)
    (root / "t4.json").write_text(text + "\n")
    print("T4-RESULT-BEGIN", flush=True)
    print(json.dumps(result), flush=True)
    print("T4-RESULT-END", flush=True)
    say(f"failed at {result['failed_at']}" if result["failed_at"] else "measured")


if __name__ == "__main__":
    main()
