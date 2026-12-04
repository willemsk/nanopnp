"""The second kit spike's shared server: the fixture, run-time plugin discovery, and a built host.

Run, from the spike's directory, with the candidate's own environment:

    <candidate>/.venv/bin/python shared/server.py --dist <candidate>/dist --port <port>

A plugin is an installed Python package with an entry point in the group ``kitspike.plugins``. The
entry point resolves to a function returning ``{"name", "version", "path", "manifest"}``:
``path`` is
the directory of its prebuilt front-end files, served at ``/plugins/<name>/``, and ``manifest`` is
passed through to the page by ``/api/plugins``. The server knows nothing else about a plugin.

The fields are analytic functions, not solved physics.
"""

from __future__ import annotations

import argparse
import asyncio
import json
from collections.abc import AsyncIterator
from importlib.metadata import entry_points
from pathlib import Path

import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

R_MAX_NM, Z_MAX_NM = 10.0, 10.0
VOLTS = {"r1": 0.15, "r2": 0.05, "r3": -0.10}
QUANTITIES = [
    {"id": "potential", "label": "Electric potential", "unit": "V"},
    {"id": "cation", "label": "Cation concentration", "unit": "M"},
    {"id": "anion", "label": "Anion concentration", "unit": "M"},
    {"id": "speed", "label": "Water speed", "unit": "m/s"},
]
PROJECTS = [("p1", "ClyA pore (2WCD)"), ("p2", "Charged tube")]
RUNNING = "p2-r3"
FRAMES = 8

finished = False
listeners: set[asyncio.Queue[str]] = set()


def field(run: str, quantity: str, r: np.ndarray, z: np.ndarray, scale: float = 1.0) -> np.ndarray:
    """Return the synthetic field at arrays of r and z. Mirrors shared/web/fixture.ts."""
    project, _, key = run.partition("-")
    if project not in ("p1", "p2") or key not in VOLTS:
        raise HTTPException(404, f"no run {run}")
    volts = VOLTS[key] * (1.0 if project == "p1" else 0.6) * scale
    ramp = np.tanh(z / 3.0)
    well = np.exp(-((r - 2.5) ** 2 + z * z) / (4.0 if project == "p1" else 9.0))
    if quantity == "potential":
        return volts * (0.5 + 0.5 * ramp) - 0.04 * well
    if quantity == "cation":
        return 0.15 * (1.0 + 0.6 * well - 2.0 * volts * ramp)
    if quantity == "anion":
        return 0.15 * (1.0 - 0.5 * well + 2.0 * volts * ramp)
    if quantity == "speed":
        return 0.02 * abs(volts) / 0.15 * np.exp(-r * r / 8.0) / (1.0 + (z / 4.0) ** 2)
    raise HTTPException(404, f"no quantity {quantity}")


def unit(quantity: str) -> str:
    return next(q["unit"] for q in QUANTITIES if q["id"] == quantity)


def tree() -> dict:
    projects = []
    for pid, label in PROJECTS:
        runs = []
        for key, volts in VOLTS.items():
            run = f"{pid}-{key}"
            status = "running" if run == RUNNING and not finished else "solved"
            runs.append(
                {
                    "id": run,
                    "label": f"{volts * 1000:+.0f} mV",
                    "status": status,
                    "quantities": QUANTITIES,
                }
            )
        projects.append({"id": pid, "label": label, "runs": runs})
    return {"projects": projects}


def plugins() -> list[dict]:
    found = []
    for point in entry_points(group="kitspike.plugins"):
        info = point.load()()
        found.append(info)
    return sorted(found, key=lambda info: info["name"])


app = FastAPI()


@app.get("/api/tree")
def get_tree() -> dict:
    return tree()


@app.get("/api/map")
def get_map(run: str, quantity: str, nr: int = 250, nz: int = 400) -> dict:
    rs = np.linspace(0.0, R_MAX_NM, nr)
    zs = np.linspace(-Z_MAX_NM, Z_MAX_NM, nz)
    values = field(run, quantity, rs[None, :], zs[:, None])
    return {
        "r": rs.tolist(), "z": zs.tolist(), "values": values.tolist(), "unit": unit(quantity),
        "min": float(values.min()), "max": float(values.max()),
    }  # fmt: skip


@app.get("/api/cut")
def get_cut(run: str, quantity: str, z: float, n: int = 400) -> dict:
    rs = np.linspace(0.0, R_MAX_NM, n)
    values = field(run, quantity, rs, np.full(n, z))
    return {"r": rs.tolist(), "values": values.tolist(), "z": z, "unit": unit(quantity)}


@app.get("/api/field3d")
def get_field3d(run: str, quantity: str, n: int = 64, frame: int = FRAMES - 1) -> Response:
    """Return the field turned about the axis on an n-cubed grid, as little-endian float32.

    The grid spans -10 to 10 nm in x, y and z; values are ordered x fastest, then y, then z, as
    vtk.js's image data wants them. ``frame`` runs from 0 to 7 and scales the bias, for playback.
    """
    if not 8 <= n <= 160 or not 0 <= frame < FRAMES:
        raise HTTPException(422, "n is 8 to 160, frame 0 to 7")
    axis = np.linspace(-R_MAX_NM, R_MAX_NM, n)
    zz, yy, xx = np.meshgrid(axis, axis, axis, indexing="ij")
    values = field(run, quantity, np.hypot(xx, yy), zz, scale=(frame + 1) / FRAMES).astype("<f4")
    headers = {
        "X-Grid": str(n), "X-Min": repr(float(values.min())), "X-Max": repr(float(values.max())),
        "X-Unit": unit(quantity), "X-Frames": str(FRAMES),
    }  # fmt: skip
    return Response(values.tobytes(), media_type="application/octet-stream", headers=headers)


@app.get("/api/plugins")
def get_plugins() -> list[dict]:
    return [
        {
            "name": p["name"],
            "version": p["version"],
            "base": f"/plugins/{p['name']}/",
            **p["manifest"],
        }
        for p in plugins()
    ]


async def tell(event: str, data: dict) -> None:
    for queue in listeners:
        queue.put_nowait(f"event: {event}\ndata: {json.dumps(data)}\n\n")


@app.get("/api/events")
async def events() -> StreamingResponse:
    queue: asyncio.Queue[str] = asyncio.Queue()
    listeners.add(queue)

    async def stream() -> AsyncIterator[str]:
        try:
            yield ": open\n\n"
            while True:
                try:
                    yield await asyncio.wait_for(queue.get(), timeout=5.0)
                except TimeoutError:
                    yield ": heartbeat\n\n"
        finally:
            listeners.discard(queue)

    return StreamingResponse(
        stream(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"}
    )


@app.post("/api/dev/finish")
async def finish() -> dict:
    """Mark the running run solved and tell every page, as the solver's process would."""
    global finished
    finished = True
    await tell("run-finished", {"run": RUNNING})
    return {"run": RUNNING}


@app.post("/api/dev/reset")
def reset() -> dict:
    global finished
    finished = False
    return {"run": RUNNING}


@app.post("/api/dev/command")
async def command(request: Request) -> dict:
    """Ask every open page to run a named command, as a script or an assistant would."""
    body = await request.json()
    await tell("command", {"id": body["id"], "args": body.get("args", {})})
    return {"sent": len(listeners)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", type=Path, required=True)
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()
    for plugin in plugins():
        app.mount(
            f"/plugins/{plugin['name']}", StaticFiles(directory=plugin["path"]), name=plugin["name"]
        )
    app.mount("/", StaticFiles(directory=args.dist, html=True), name="dist")
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")
