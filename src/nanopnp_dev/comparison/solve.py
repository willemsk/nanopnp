"""The solves of one shard of the comparison, and the file that they end in."""

from __future__ import annotations

import json
import logging
import tempfile
import time
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import cast

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.api.sweep import SweepResult
from nanopnp.core.errors import classify
from nanopnp.core.hashing import JSONValue, decode_floats
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.store import Store, atomic_write_bytes
from nanopnp.mesh.adapter import from_ngsolve
from nanopnp.pipeline.case import solved_element_order
from nanopnp.post.pore import radial_potential
from nanopnp.sweep.plan.checks import SIZE_SCALE
from nanopnp.sweep.run import refusal_by_gate
from nanopnp.validation.runs import reopen
from nanopnp_dev.comparison.cases import CLYA_AS, Pore, case
from nanopnp_dev.comparison.quantities import LOWEST, lowest_potentials
from nanopnp_dev.comparison.sets import LADDER_RATIO, SHARDS, Key, Run
from nanopnp_dev.comparison.shapes import SHARD_SCHEMA, Row, Shard
from nanopnp_dev.costs import environment_record
from nanopnp_dev.reference_files import MARGIN_NM

__all__ = ["solve", "solve_runs"]

logger = logging.getLogger(__name__)

_BIAS_PATH = "boundary_conditions.bias_V"

# The profile to the wall, which is not compared and is the longest part of a row.
_LEFT_OUT = "pore_potential_profile"


def _mapping(value: object) -> dict[str, object] | None:
    return dict(value) if isinstance(value, Mapping) else None


def _from_manifest(row: Mapping[str, object]) -> dict[str, object]:
    directory = row.get("directory")
    path = Path(str(directory)) / MANIFEST_FILENAME
    if directory is None or not path.is_file():
        return {}
    read = cast(
        Mapping[str, Mapping[str, object]],
        decode_floats(cast(JSONValue, json.loads(path.read_text(encoding="utf-8")))),
    )
    mesh = read["geometry_and_mesh"]
    return {
        "mesh_hash": mesh.get("content_hash"),
        "elements": mesh.get("elements"),
        "stabilisation": read["stabilisation"].get("mode"),
        "deviations": dict(read["deviations"]),
    }


def _lowest(directory: str, store: Store) -> list[float]:
    # The published profile leaves out a margin beside the wall, which the output word keeps.
    solution = reopen(directory, store=store).solution
    mesh = from_ngsolve(solution.space.mesh)
    profile = radial_potential(solution, mesh, margin_nm=MARGIN_NM)
    return lowest_potentials(profile.z_nm.tolist(), profile.potential_V.tolist())


def _assigned(row: Mapping[str, object], path: str) -> float:
    # A sweep gives its rows in the order of its waves, and not of its values, so each row's own
    # assignment says which solve it is.
    return float(cast(Mapping[str, float], row["assignments"])[path])


def _row(run: Run, bias_V: float, mesh: int, row: Mapping[str, object], store: Store) -> Row:
    quantities = _mapping(row["quantities"]) or {}
    quantities.pop(_LEFT_OUT, None)
    key = run.key(bias_V, mesh)
    if row["status"] == "ok" and bias_V == 0.0 and run.trans_M is None:
        quantities[LOWEST] = _lowest(str(row["directory"]), store)
    document = {
        **key._asdict(),
        **{name: row[name] for name in ("status", "exit_class", "error", "seconds", "iterations")},
        "refusal": _mapping(row.get("refusal")),
        "warm_start": _mapping(row.get("warm_start")),
        "quantities": quantities,
        **_from_manifest(row),
    }
    return Row.model_validate(document)


def _failed(key: Key, error: Exception) -> Row:
    return Row(
        **key._asdict(),
        status="failed",
        exit_class=classify(error),
        error=f"{type(error).__name__}: {error}",
        refusal=_mapping(decode_floats(cast(JSONValue, refusal_by_gate(error)))),
        seconds=0.0,
        iterations=None,
        warm_start=None,
        quantities={},
    )


def _filed(run: Run, bias_V: float, mesh: int, row: Mapping[str, object], store: Store) -> Row:
    # A solve that cannot be read back is lost alone, and not with the solves beside it.
    try:
        return _row(run, bias_V, mesh, row, store)
    except Exception as error:
        key = run.key(bias_V, mesh)
        logger.exception("The %s was not read back.", key.words())
        return _failed(key, error)


def _rows(result: SweepResult) -> list[Mapping[str, object]]:
    return [
        cast(Mapping[str, object], decode_floats(cast(JSONValue, dict(row)))) for row in result.rows
    ]


def _solved(run: Run, document: Case, session: Session) -> Iterator[Row]:
    def progress(fraction: float, message: str) -> None:
        logger.info("%5.1f %% of %g M: %s", 100 * fraction, run.concentration_M, message)

    if run.meshes == 1:
        swept = session.sweep(
            document,
            axis=_BIAS_PATH,
            values=list(run.biases_V),
            origin=run.origin,
            progress=progress,
        )
        for row in _rows(swept):
            yield _filed(run, _assigned(row, _BIAS_PATH), 0, row, session.store)
        return
    for bias in run.biases_V:
        ladder = session.mesh_error(
            document.with_(bias_V=bias), meshes=run.meshes, ratio=LADDER_RATIO, progress=progress
        )
        rows = sorted(_rows(ladder), key=lambda row: _assigned(row, SIZE_SCALE), reverse=True)
        for mesh, row in enumerate(rows):
            yield _filed(run, bias, mesh, row, session.store)


def solve(name: str, out: Path, *, pore: Pore = CLYA_AS, size_scale: float = 1.0) -> Path:
    """Solve a shard, and write its file into a folder once every solve has ended.

    Parameters
    ----------
    size_scale
        The factor on the default mesh's element sizes, for a trial that is not compared.
    """
    return solve_runs(name, SHARDS[name], out, pore=pore, size_scale=size_scale)


def solve_runs(
    name: str, runs: Sequence[Run], out: Path, *, pore: Pore, size_scale: float = 1.0
) -> Path:
    """Solve these runs, and write their file into a folder once every solve has ended.

    Parameters
    ----------
    name
        What the file is named, and the shard that it says it holds.
    size_scale
        As for :func:`solve`.
    """
    started = time.perf_counter()
    rows: list[Row] = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        session = Session(Store(Path(folder)))
        for run in runs:
            document = case(run, pore, size_scale=size_scale)
            ended: dict[Key, Row] = {}
            try:
                for row in _solved(run, document, session):
                    ended[row.point().key] = row
            except Exception as error:
                # What stops a sweep before its first solve, as the mesh's own gate does, stops
                # each solve of it, and no solve of another run.
                logger.exception("The run at %g M stopped.", run.concentration_M)
                rows += [_failed(key, error) for key in run.solves() if key not in ended]
            rows += ended.values()
    machine = environment_record()
    shard = Shard(
        schema=SHARD_SCHEMA,
        shard=name,
        commit=str(machine["commit"]),
        machine=machine,
        size_scale=size_scale,
        rtol=document.numerics.nonlinear.rtol,
        element_order=solved_element_order(document),
        seconds=time.perf_counter() - started,
        rows=tuple(rows),
    )
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{name}.json"
    atomic_write_bytes(path, (shard.model_dump_json(by_alias=True, indent=1) + "\n").encode())
    return path
