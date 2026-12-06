"""WP8.01's server, restored by WP8.02: the fixture's two runs, plugin discovery, the built host.

Run with the trial's own environment (``env.sh``), from ``spikes/wp8.02``:

    .venv/bin/python server/server.py --fixture <git common dir>/wp8.01/fixture \
        --dist host/dist --port <port> [--freeze <dir>]

Every value a route returns is read from the solved fields by ``nanopnp.post.fields``; a binary
route packs float32 arrays for drawing, and ``/api/probe`` returns the float64 the basis gives.

A plugin is an installed Python package with an entry point in the group
``nanopnp_trial.plugins``. The entry point resolves to a function returning ``{"name", "version",
"path", "manifest"}``: ``path`` is the directory of its prebuilt front-end files, served at
``/plugins/<name>/``, and ``manifest`` is passed through to the page by ``/api/plugins``. The server
knows nothing else about a plugin. One whose entry point fails to load or to describe itself is
listed with its error and no files, and the page refuses it; the others are served.

``--freeze <dir>`` writes each answered GET of ``/api/`` under ``<dir>/frozen/``, named as
``shared/web/api.ts`` names it, so that a static build replays what a session asked for; a binary
answer is written as base64 text.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import logging
import math
import re
import struct
import threading
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from functools import cache, lru_cache
from importlib.metadata import entry_points
from pathlib import Path
from typing import Any

import numpy as np
import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from nanopnp.api.results import RunData
from nanopnp.io.store import Store
from nanopnp.plot.data import contour_polygon_m, fluid_outline_nm
from nanopnp.post.fields import (
    SolutionFields,
    field_at,
    field_grid,
    field_unit,
    field_values,
    quantity_name,
)

# The window the views open on, r then z, in nm: the pore and its mouths (C3's probes lie in it).
WINDOW_NM = (0.0, 10.0, -10.0, 15.0)
QUANTITIES = ("potential", "c_Na+_mol_m3", "c_Cl-_mol_m3", "p_Pa", "u_r", "u_z")
# Run id, its directory under the fixture, its label in the tree.
RUNS = (("trial", "run", "Size scale 0.6"), ("coarse", "coarse", "Size scale 4, example 07"))
PROJECT = ("clya", "ClyA pore (2WCD), +50 mV")
RUNNING = "coarse"
CUT_POINTS = 400
RASTER_CELLS = 250_000
VOLUME_N = 64
FRAMES = 8
# A frozen name's query keeps these characters alone; its ending names the answer's kind.
UNSAFE = re.compile(r"[^A-Za-z0-9._-]")
FROZEN_ENDINGS = {"json": ".json", "binary": ".b64.txt", "text": ".txt"}
_NM = 1e-9

log = logging.getLogger("trial")
finished = False
listeners: set[asyncio.Queue[str]] = set()
fixture_dir: Path | None = None
freeze_dir: Path | None = None
# Each frozen file's query: two queries that name one file would replay the wrong answer.
frozen_queries: dict[str, list[tuple[str, str]]] = {}


@dataclass(frozen=True)
class Run:
    """One solved run of the fixture, read once and held for the server's life."""

    id: str
    label: str
    data: RunData
    fields: SolutionFields


@cache
def runs() -> dict[str, Run]:
    """Read both runs' fields; ``field_split`` then keeps their splits by the arrays' identity."""
    if fixture_dir is None:
        raise RuntimeError("no --fixture")
    held = {}
    for run_id, directory, label in RUNS:
        data = RunData.open(fixture_dir / directory)
        fields = data.fields()
        if fields is None:
            raise RuntimeError(f"{directory}: no fields.npz; run fixture/fixture.sh")
        held[run_id] = Run(run_id, label, data, fields)
    return held


def run_of(run: str) -> Run:
    """Return the named run, or answer 404."""
    found = runs().get(run)
    if found is None:
        raise HTTPException(404, f"no run {run}")
    return found


def checked(quantity: str) -> str:
    """Return the quantity if the tree offers it, or answer 404."""
    if quantity not in QUANTITIES:
        raise HTTPException(404, f"no quantity {quantity}")
    return quantity


def finite(values: np.ndarray) -> list[float | None]:
    """Return the values as JSON numbers, None where a point lies outside the field's domain."""
    return [None if math.isnan(v) else float(v) for v in values.tolist()]


def span(values: np.ndarray) -> tuple[float, float]:
    """Return the finite values' least and greatest."""
    return float(np.nanmin(values)), float(np.nanmax(values))


def packed(meta: dict[str, Any], **arrays: np.ndarray) -> Response:
    """Answer with a JSON head and little-endian arrays, as ``shared/web/api.ts:unpack`` reads them.

    The body is the head's length as uint32, the head padded to a multiple of 8 bytes with its
    own length, then each array in the head's order.
    """
    columns = {name: np.ascontiguousarray(a) for name, a in arrays.items()}
    meta = {**meta, "arrays": [[n, a.dtype.str[1:], int(a.size)] for n, a in columns.items()]}
    head = json.dumps(meta).encode()
    head += b" " * (-(4 + len(head)) % 8)
    body = struct.pack("<I", len(head)) + head + b"".join(a.tobytes() for a in columns.values())
    return Response(body, media_type="application/octet-stream")


def tree() -> dict[str, Any]:
    """Return the one project, its two runs and the quantities each offers."""
    quantities = [{"id": q, "label": quantity_name(q), "unit": field_unit(q)} for q in QUANTITIES]
    listed = []
    for run in runs().values():
        _, cells, _ = field_values(run.fields, "potential")
        status = "running" if run.id == RUNNING and not finished else "solved"
        label = f"{run.label}, {len(cells):,} triangles"
        listed.append({"id": run.id, "label": label, "status": status, "quantities": quantities})
    r0, r1, z0, z1 = WINDOW_NM
    project = {"id": PROJECT[0], "label": PROJECT[1], "runs": listed}
    return {"projects": [project], "window": {"r": [r0, r1], "z": [z0, z1]}}


def plugins() -> list[dict[str, Any]]:
    """Return every installed plugin's description, by name; a failing one with its error."""
    found = []
    for point in entry_points(group="nanopnp_trial.plugins"):
        try:
            found.append(point.load()())
        except Exception as error:  # one plugin's fault refuses that plugin alone
            dist = getattr(point, "dist", None)
            version = dist.version if dist is not None else "?"
            reason = f"its entry point failed: {type(error).__name__}: {error}"
            log.warning("plugin %s refused: %s", point.name, reason)
            refused = {"name": point.name, "version": version, "path": None}
            found.append({**refused, "manifest": {"error": reason}})
    return sorted(found, key=lambda info: info["name"])


app = FastAPI()


def frozen_name(path: str, params: list[tuple[str, str]], kind: str) -> str:
    """Name a GET's file as ``api.ts:frozenName`` does: route, then the sorted query, plain.

    Every character of the query outside ``[A-Za-z0-9._-]`` is ``_``, and the name ends by the
    answer's kind, ``.json``, ``.b64.txt`` (base64 text of a binary answer) or ``.txt``: the
    artifact host refuses ``%`` in a path and serves only listed extensions (REV-8.01-1).
    """
    query = UNSAFE.sub("_", "&".join(f"{k}={v}" for k, v in sorted(params)))
    return f"{path.strip('/')}/{query or '_'}{FROZEN_ENDINGS[kind]}"


def frozen_kind(media_type: str) -> str:
    """Return an answer's kind by its media type: ``json``, ``binary`` or ``text``."""
    if media_type.startswith("application/json"):
        return "json"
    return "binary" if media_type.startswith("application/octet-stream") else "text"


@app.middleware("http")
async def freeze(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    """With ``--freeze``, keep each answered GET of the data routes as a file."""
    response = await call_next(request)
    path = request.url.path
    if freeze_dir is None or request.method != "GET" or not path.startswith("/api/"):
        return response
    if path == "/api/events" or response.status_code != 200:
        return response
    body = b"".join([chunk async for chunk in response.body_iterator])  # type: ignore[attr-defined]
    kind = frozen_kind(response.headers.get("content-type", ""))
    params = sorted(request.query_params.multi_items())
    name = frozen_name(path, params, kind)
    if frozen_queries.setdefault(name, params) != params:
        raise RuntimeError(f"frozen/{name} names both {frozen_queries[name]} and {params}")
    target = freeze_dir / "frozen" / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(base64.b64encode(body) if kind == "binary" else body)
    return Response(body, response.status_code, headers=dict(response.headers))


@app.get("/api/tree")
def get_tree() -> dict[str, Any]:
    return tree()


@app.get("/api/mesh")
def get_mesh(run: str, quantity: str) -> Response:
    """Return the corner triangles: vertices in nm, triangles by vertex, values at vertices."""
    points, cells, values = field_values(run_of(run).fields, checked(quantity))
    corners = cells[:, :3]
    used, triangles = np.unique(corners, return_inverse=True)
    vertices = (points[used] / _NM).astype("<f4")
    shown = values[used]
    low, high = span(shown)
    meta = {"unit": field_unit(quantity), "min": low, "max": high, "triangles": len(cells)}
    return packed(
        meta,
        vertices=vertices.ravel(),
        triangles=triangles.reshape(-1, 3).astype("<u4").ravel(),
        values=shown.astype("<f4"),
    )


# One slow read at a time: a page's request during warm() waits for the same grid rather than
# computing it again.
_slow = threading.Lock()


@cache
def _grid(run: str, quantity: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    return field_grid(run_of(run).fields, quantity, window_nm=WINDOW_NM, cells=RASTER_CELLS)


def grid(run: str, quantity: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return the quantity on a grid of 250,000 cells over the window, held for the server's life.

    ``field_at`` locates a quarter of a million points of the trial's pore in 10 to 30 s.
    """
    with _slow:
        return _grid(run, quantity)


def warm() -> None:
    """Compute what a map and a volume open on before a page asks: each run's potential."""
    for run in runs():
        start = time.perf_counter()
        grid(run, "potential")
        with _slow:
            revolved(run, "potential", VOLUME_N)
        log.warning("%s's potential held, %.1f s", run, time.perf_counter() - start)


@app.get("/api/raster")
def get_raster(run: str, quantity: str, cells: int = RASTER_CELLS) -> Response:
    """Return the quantity on a grid over the window, ``values[iz, ir]``, NaN outside."""
    if cells != RASTER_CELLS:
        raise HTTPException(422, f"cells is {RASTER_CELLS}")
    r, z, values = grid(run_of(run).id, checked(quantity))
    low, high = span(values)
    meta = {"unit": field_unit(quantity), "min": low, "max": high, "nr": r.size, "nz": z.size}
    return packed(meta, r=r.astype("<f4"), z=z.astype("<f4"), values=values.astype("<f4").ravel())


@app.get("/api/outline")
def get_outline(run: str) -> dict[str, Any]:
    """Return the fluid's boundary off the axis, rows ``(r0, z0, r1, z1)`` in nm."""
    return {"segments": fluid_outline_nm(run_of(run).fields).tolist()}


@app.get("/api/cut")
def get_cut(run: str, quantity: str, z: float) -> dict[str, Any]:
    """Return the quantity along r at z, at 400 points over the window; null outside."""
    r = np.linspace(WINDOW_NM[0], WINDOW_NM[1], CUT_POINTS)
    values = field_at(run_of(run).fields, checked(quantity), r, np.full(r.size, z))
    return {"r": r.tolist(), "values": finite(values), "z": z, "unit": field_unit(quantity)}


@app.get("/api/probe")
def get_probe(run: str, quantity: str, r: float, z: float) -> dict[str, Any]:
    """Return the quantity at one point, as its cell's basis reads it; null outside."""
    value = field_at(run_of(run).fields, checked(quantity), np.array([r]), np.array([z]))
    return {
        "run": run, "quantity": quantity, "r": r, "z": z,
        "value": finite(value)[0], "unit": field_unit(quantity),
    }  # fmt: skip


@app.get("/api/contour")
def get_contour(run: str) -> dict[str, Any]:
    """Return the protein's conditioned contour, rows ``(r, z)`` in nm."""
    data = run_of(run).data
    ref = data.record.artefacts["contour"]
    store = Store(data.record.store) if data.record.store else Store()
    artefact = store.get(ref.schema_, ref.hash)
    polygon = None if artefact is None else contour_polygon_m(artefact)
    if polygon is None:
        raise HTTPException(404, f"{run}: the store holds no contour")
    return {"points": (polygon / _NM).tolist()}


@app.get("/api/structure")
def get_structure(run: str) -> Response:
    """Return the prepared structure both runs read, as PDB text."""
    run_of(run)
    assert fixture_dir is not None
    text = (fixture_dir / "2wcd-prepared.pdb").read_text()
    return Response(text, media_type="chemical/x-pdb")


@lru_cache(maxsize=8)  # an n of 160 holds 33 MB
def revolved(run: str, quantity: str, n: int) -> np.ndarray:
    """Return the field turned about the axis on an n-cubed grid; outside its domain, its least."""
    axis = np.linspace(-10.0, 10.0, n)
    zz, yy, xx = np.meshgrid(axis, axis, axis, indexing="ij")
    values = field_at(run_of(run).fields, quantity, np.hypot(xx, yy).ravel(), zz.ravel())
    return np.where(np.isnan(values), np.nanmin(values), values)


@app.get("/api/field3d")
def get_field3d(run: str, quantity: str, n: int = VOLUME_N, frame: int = FRAMES - 1) -> Response:
    """Return the field turned about the axis on an n-cubed grid over -10 to 10 nm, x fastest.

    ``frame`` runs from 0 to 7 and scales the solved field by ``(frame + 1) / 8``: the spike's
    playback, kept for the volume's measures. Only the last frame is the solved field.
    """
    if not 8 <= n <= 160 or not 0 <= frame < FRAMES:
        raise HTTPException(422, "n is 8 to 160, frame 0 to 7")
    with _slow:
        solved = revolved(run, checked(quantity), n)
    values = (solved * (frame + 1) / FRAMES).astype("<f4")
    low, high = span(values)
    # The isosurface's level is the server's, as every value the page shows (D5; K8).
    iso = (low + high) / 2
    meta = {
        "n": n,
        "min": low,
        "max": high,
        "iso": iso,
        "unit": field_unit(quantity),
        "frames": FRAMES,
    }
    return packed(meta, values=values)


@app.get("/api/plugins")
def get_plugins() -> list[dict[str, Any]]:
    return [
        {
            "name": p["name"],
            "version": p["version"],
            "base": f"/plugins/{p['name']}/",
            **p["manifest"],
        }
        for p in plugins()
    ]


async def tell(event: str, data: dict[str, Any]) -> None:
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
async def finish() -> dict[str, str]:
    """Mark the running run solved and tell every page, as the solver's process would."""
    global finished
    finished = True
    await tell("run-finished", {"run": RUNNING})
    return {"run": RUNNING}


@app.post("/api/dev/reset")
def reset() -> dict[str, str]:
    global finished
    finished = False
    return {"run": RUNNING}


@app.post("/api/dev/command")
async def command(request: Request) -> dict[str, int]:
    """Ask every open page to run a named command, as a script or an assistant would."""
    body = await request.json()
    await tell("command", {"id": body["id"], "args": body.get("args", {})})
    return {"sent": len(listeners)}


def main() -> None:
    global fixture_dir, freeze_dir
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--dist", type=Path, required=True)
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--freeze", type=Path)
    args = parser.parse_args()
    fixture_dir = args.fixture.resolve()
    freeze_dir = args.freeze.resolve() if args.freeze else None
    runs()
    threading.Thread(target=warm, daemon=True).start()
    # A plugin whose files are missing is listed and not served: the page refuses it by its 404.
    for plugin in plugins():
        if plugin["path"] and Path(plugin["path"]).is_dir():
            files = StaticFiles(directory=plugin["path"])
            app.mount(f"/plugins/{plugin['name']}", files, name=plugin["name"])
    app.mount("/", StaticFiles(directory=args.dist, html=True), name="dist")
    uvicorn.run(app, host="127.0.0.1", port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
