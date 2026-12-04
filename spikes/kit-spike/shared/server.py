"""The kit spike's shared server: a synthetic fixture over HTTP, and a candidate's built files.

Run, from this spike's directory:

    uv run --frozen python shared/server.py --dist react/dist --port 8801

The fields are analytic functions, not solved physics: the spike compares front ends, and every
candidate reads the same numbers. shared/web/fixture.ts holds the same functions for the demo build.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
from collections.abc import AsyncIterator
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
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

finished = False
listeners: set[asyncio.Queue[str]] = set()


def field(run: str, quantity: str, r: float, z: float) -> float:
    """One value of the synthetic field. Mirrors shared/web/fixture.ts exactly."""
    project, _, key = run.partition("-")
    if project not in ("p1", "p2") or key not in VOLTS:
        raise HTTPException(404, f"no run {run}")
    volts = VOLTS[key] * (1.0 if project == "p1" else 0.6)
    ramp = math.tanh(z / 3.0)
    well = math.exp(-((r - 2.5) ** 2 + z * z) / (4.0 if project == "p1" else 9.0))
    if quantity == "potential":
        return volts * (0.5 + 0.5 * ramp) - 0.04 * well
    if quantity == "cation":
        return 0.15 * (1.0 + 0.6 * well - 2.0 * volts * ramp)
    if quantity == "anion":
        return 0.15 * (1.0 - 0.5 * well + 2.0 * volts * ramp)
    if quantity == "speed":
        return 0.02 * abs(volts) / 0.15 * math.exp(-r * r / 8.0) / (1.0 + (z / 4.0) ** 2)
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


app = FastAPI()


@app.get("/api/tree")
def get_tree() -> dict:
    return tree()


@app.get("/api/map")
def get_map(run: str, quantity: str, nr: int = 250, nz: int = 400) -> dict:
    rs = [R_MAX_NM * i / (nr - 1) for i in range(nr)]
    zs = [-Z_MAX_NM + 2 * Z_MAX_NM * j / (nz - 1) for j in range(nz)]
    values = [[field(run, quantity, r, z) for r in rs] for z in zs]
    flat = [v for row in values for v in row]
    return {
        "r": rs,
        "z": zs,
        "values": values,
        "unit": unit(quantity),
        "min": min(flat),
        "max": max(flat),
    }


@app.get("/api/cut")
def get_cut(run: str, quantity: str, z: float, n: int = 400) -> dict:
    rs = [R_MAX_NM * i / (n - 1) for i in range(n)]
    return {
        "r": rs,
        "values": [field(run, quantity, r, z) for r in rs],
        "z": z,
        "unit": unit(quantity),
    }


@app.get("/api/probe")
def get_probe(run: str, quantity: str, r: float, z: float) -> dict:
    return {"value": field(run, quantity, r, z), "unit": unit(quantity)}


@app.get("/api/events")
async def events() -> StreamingResponse:
    queue: asyncio.Queue[str] = asyncio.Queue()
    listeners.add(queue)

    async def stream() -> AsyncIterator[str]:
        try:
            yield ": open\n\n"
            while True:
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=5.0)
                    yield message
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
    for queue in listeners:
        queue.put_nowait(f"event: run-finished\ndata: {json.dumps({'run': RUNNING})}\n\n")
    return {"run": RUNNING}


@app.post("/api/dev/reset")
def reset() -> dict:
    global finished
    finished = False
    return {"run": RUNNING}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", type=Path, required=True)
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()
    app.mount("/", StaticFiles(directory=args.dist, html=True), name="dist")
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")
