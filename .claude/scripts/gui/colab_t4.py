"""The frames of WP8.01's trial on a Colab T4 (D8): C1, C2 and P2 by ``frames.cjs``, on the card.

``colab.sh`` uploads ``t4-build.tgz`` in parts beside the Jupyter root and runs this file in the
session's kernel by ``colab exec -f``. The archive holds ``static/`` (a static build),
``frames.cjs``, ``redraw.cjs`` and ``args.json``: ``{"machine": <name>, "frames": [<frames.cjs's
arguments after the URL>]}``. The steps: Google's guide (``vulkan-tools``, the
``libnvidia-gl-<major>`` of the driver ``nvidia-smi`` reports, ``google-chrome-stable``, Node 22
by ``n`` where the VM's is older), ``npm install playwright@1.63.0 axe-core@4.14.1``, the build
served by ``python3 -m http.server``, then ``frames.cjs --json`` with ``NANOPNP_CHROMIUM`` naming
Chrome and the guide's flags.

It writes ``t4.json`` beside the parts and prints it between ``T4-RESULT-BEGIN`` and
``T4-RESULT-END``: each step with its seconds and output's tail, ``failed_at`` naming the first step
that failed, the machine, and ``frames.cjs``'s object whole. A line every 20 s keeps the CLI's
silence timer from firing.
"""

from __future__ import annotations

import datetime
import json
import re
import shutil
import subprocess
import tarfile
import time
from pathlib import Path
from typing import Any

PARTS = "t4-build.tgz.part*"
WORK = Path("/content/t4")
PORT = 8830
PLAYWRIGHT = "playwright@1.63.0"
AXE = "axe-core@4.14.1"
CHROME_DEB = "https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb"
CHROME_FLAGS = (
    "--no-sandbox --headless=new --use-angle=vulkan --enable-features=Vulkan "
    "--disable-vulkan-surface"
)
NODE_MAJOR = 22
HEARTBEAT_S = 20.0
TAIL = 1500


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
    for root in (Path("/"), Path("/content")):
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
    root = Path("/content")
    try:
        root = unpack(steps)
        args = json.loads((WORK / "args.json").read_text())
        result["machine"] = args.get("machine", "t4")
        card = driver(steps)
        result["card"] = card
        result["software"] = setup(steps, card)
        frames = measure(steps, args.get("frames", []))
        renderer = (frames.get("gpu") or {}).get("renderer") or ""
        result.update(
            chromium=frames.get("chromium"),
            gpu=frames.get("gpu"),
            renderer=renderer,
            on_card="NVIDIA" in renderer and "SwiftShader" not in renderer,
            viewport=frames.get("viewport"),
            marks=summary(frames),
            page_errors=frames.get("page_errors", []),
            raw={"frames": frames},
        )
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
