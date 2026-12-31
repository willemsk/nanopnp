"""The tool that makes the committed reference files from the author's archive, and checks them."""

from __future__ import annotations

import argparse
import json
import logging
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import yaml

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.charge.fields import FIELD_SCHEMA, default_planes, load_field
from nanopnp.charge.fields.balance import PLANE_SMOOTHING_NM, _mesh_charge_C, _smooth_mesh_C
from nanopnp.charge.kernel import SourceAtoms, sum_kernel
from nanopnp.charge.pqr import parse_pqr
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.errors import (
    ComputedValueError,
    InvalidValueError,
    MissingFileError,
    UnknownNameError,
    listed,
)
from nanopnp.core.hashing import file_hash
from nanopnp.core.threads import PINNING_VARIABLES, thread_count
from nanopnp.density.grid import RadialGrid
from nanopnp.geometry.profile import load_profile
from nanopnp.io.case.build import Smearing
from nanopnp.io.store import Store
from nanopnp.mesh.reference import REFERENCE_PROFILE
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.post.pore import innermost
from nanopnp.validation.runs import reopen
from nanopnp_dev.costs import environment_record, peak_rss_mb
from nanopnp_dev.paper import FRAMES, bundle_frames, reference_case, relabel_frame
from nanopnp_dev.reference_index import (
    CURRENT_COLUMNS,
    MEASURED_COLUMNS,
    MEASURED_FILE,
    PORE_COLUMNS,
    PROFILE_COLUMNS,
    PROFILE_MAP_COLUMNS,
    PUBLISHED_FILE,
    WALL_COLUMNS,
    Column,
    ReferenceFile,
    Source,
    column_names,
    read_table,
    write_entries,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

__all__ = [
    "CHARGE_FILE",
    "COUNTS",
    "LIMITS",
    "MAPS",
    "PLANE_LIMIT",
    "PROFILE_FILE",
    "PROFILE_LIMIT_V",
    "PROFILE_MAPS_FILE",
    "RECORD_FILE",
    "RECORD_SCHEMA",
    "TABLES",
    "check_case",
    "disc_average",
    "judge",
    "main",
    "make_charge",
    "make_tables",
    "measure",
    "missing",
    "shared",
]

logger = logging.getLogger(__name__)

_MODULE = "nanopnp_dev.reference_files"

FIGURES = "figure_data"
CONDUCTANCE = f"{FIGURES}/conductance"
MEASURED_SOURCE = f"{CONDUCTANCE}/fluxes_exp_25C.csv"
PORE_SOURCE = f"{FIGURES}/concentration/pa-allvar-NaCl_5mM_to_5M_-500mV_to_+500mV.csv"
WALL_SOURCE = f"{FIGURES}/charge_density/pa_surface-allvar-NaCl_5mM_to_5M_-500mV_to_+500mV.csv"
BULK_SOURCE = f"{FIGURES}/charge_density/pa_bulk-allvar-NaCl_5mM_to_5M_-500mV_to_+500mV.csv"
PROFILE_SOURCE = f"{FIGURES}/potential/ra-V-all_on.csv"
MAPS = {
    salt_mM: f"{FIGURES}/potential/gd-V-all_on-{salt_mM:04d}mM_+000mV.csv"
    for salt_mM in (5, 50, 150, 500, 5000)
}
"""The author's files, by their paths in the archive; the potential maps by their salt in mM."""

# Who collected the measured currents, as CITATION.cff spells the name (RUL-12.02-7).
COLLECTOR = "Florian L. R. Lucas"
_COLLECTED = "% Collected by: "
FRAMES_FOLDER = "md_data/prod5_trajectory_last_10ns/frames/"

PORE_FILE = "pore-integrals.csv"
WALL_FILE = "pore-wall-integrals.csv"
PROFILE_FILE = "radial-potential.csv"
PROFILE_MAPS_FILE = "radial-potential-maps.csv"
CHARGE_FILE = "clya-charge.yaml"
CHARGE_DATA = "clya-charge.npz"
RECORD_FILE = "clya-charge-file.json"
RECORD_SCHEMA = "nanopnp/clya-charge-file/v0.10"

# The paper's main text names the boundary: knowledge/09-comsol-reference-settings/
# 04-physics-settings.md, C.10.
_ELECTRODE = "the boundary of the cis reservoir, which is also the grounded electrode"
_PORE = (
    "the pore's inside: from z = -1.85 to 12.25 nm, nearer the axis than the pore's wall at each "
    "height"
)
_CURRENTS = {
    PUBLISHED_FILE: ("ePNP-NS", "the full model"),
    "currents-pnp-ns.csv": ("PNP-NS", "the classical model"),
    "currents-no-concentration.csv": (
        "ePNP-NS_no_CDF",
        "the model without the corrections that depend on the concentration",
    ),
    "currents-no-wall.csv": ("ePNP-NS_no_WDF", "the model without the corrections near the wall"),
    "currents-no-steric.csv": ("ePNP-NS_no_SMP", "the model without the ions' steric term"),
}
TABLES: dict[str, tuple[str, tuple[Column, ...]]] = {
    **{
        name: (
            f"{CONDUCTANCE}/fluxes_v8_NaCl_{label}_5mM_to_5M_-500mV_to+500mV.csv",
            CURRENT_COLUMNS,
        )
        for name, (label, _) in _CURRENTS.items()
    },
    PORE_FILE: (PORE_SOURCE, PORE_COLUMNS),
    WALL_FILE: (WALL_SOURCE, WALL_COLUMNS),
    MEASURED_FILE: (MEASURED_SOURCE, MEASURED_COLUMNS),
}
"""The tables that keep the author's rows: each one's source and columns."""

COUNTS = {
    **{source: 735 for source, columns in TABLES.values() if columns is CURRENT_COLUMNS},
    PORE_SOURCE: 1722,
    WALL_SOURCE: 1722,
    BULK_SOURCE: 1722,
    MEASURED_SOURCE: 305,
    PROFILE_SOURCE: 860139,
    **dict.fromkeys(MAPS.values(), 2003001),
}
"""How many rows each of the author's tables has."""

FRAME_ATOMS = 54075
"""How many atoms each of the author's frames has."""

NET_CHARGE_E = -72.0
"""The frames' net charge: knowledge/04-clya-geometry-and-charge/03-fixed-charge-pipeline.md."""

MARGIN_NM = 0.1
"""What the reference's average leaves out beside the wall (its ``ci.distance``)."""

BULK_TOL = 1e-12
END_TOL_V = 1e-3
PROFILE_LIMIT_V = 0.5e-3
"""How far our average of a potential map may lie from the reference's own at any height."""

FINE_NM = 0.005
COARSE_NM = 0.02
SMALLEST = 1e-7
"""The charge map's two spacings, and the share of its largest value under which it holds none."""

CONCENTRATION_M = 0.05
BIAS_V = 0.05
PLANE_LIMIT = 1e-3
LIMITS: dict[str, tuple[float, bool]] = {
    "current_A": (2e-4, True),
    "transport_number": (1e-4, False),
    "eof_m3_s": (5e-4, True),
    "cation_mean_M": (1e-3, True),
    "anion_mean_M": (1e-3, True),
    "pore_charge_e": (1e-3, True),
    "pore_wall_charge_e": (1e-3, True),
    "pore_bulk_charge_e": (1e-3, True),
    "pore_potential_peak_V": (1e-3, True),
}
"""The bounds of the charge file against the frames, set before any run, and whether each is
relative. The charge on the mesh, whole and below each height, takes ``PLANE_LIMIT`` of the
whole."""


def _source(archive: Path, name: str) -> Path:
    path = archive / name
    if not path.is_file():
        raise MissingFileError(f"The archive has no {name}.", file=str(path))
    return path


def _model(path: Path) -> str:
    # The table's own first lines: "% Model,<file>" and "% Version,<COMSOL and its number>".
    with path.open(encoding="utf-8") as handle:
        head = [line.lstrip("% ").strip() for _, line in zip(range(9), handle, strict=False)]
    held = dict(line.split(",", 1) for line in head if "," in line)
    if "Model" not in held or "Version" not in held:
        raise InvalidValueError("The table does not name its model and version.", file=str(path))
    return f"{held['Model']}, {held['Version']}"


def _file(
    folder: Path,
    name: str,
    archive: Path,
    sources: Iterable[str],
    *,
    within: str = "",
    **facts: object,
) -> ReferenceFile:
    return ReferenceFile.model_validate(
        {
            "name": name,
            "sources": [
                Source(path=f"{within}{source}", sha256=file_hash(_source(archive, source)))
                for source in sources
            ],
            "sha256": file_hash(folder / name),
            **facts,
        }
    )


def _copied(archive: Path, out: Path, name: str) -> ReferenceFile:
    source, columns = TABLES[name]
    path = _source(archive, source)
    raw = path.read_bytes()
    made = "a copy, byte for byte"
    if name == MEASURED_FILE:
        # The author's file gives the collector's first name alone.
        short = f"{_COLLECTED}{COLLECTOR.split()[0]}\n".encode()
        if raw.count(b"% Collected by") != 1 or raw.count(short) != 1:
            raise InvalidValueError(
                f"The measured table has not exactly one line '{short.decode().strip()}'. Read "
                "its first lines before it is made public.",
                file=str(path),
            )
        raw = raw.replace(short, f"{_COLLECTED}{COLLECTOR}\n".encode())
        made = "a copy whose line 'Collected by' gives the collector's full name"
    (out / name).write_bytes(raw)
    read_table(out / name, columns)
    facts: dict[str, Any]
    if name in _CURRENTS:
        facts = {
            "holds": f"The current, conductance and water flow of {_CURRENTS[name][1]}.",
            "model": _model(path),
            "taken_over": _ELECTRODE,
            "weight": "2 pi r",
        }
    elif name == MEASURED_FILE:
        facts = {
            "holds": (
                "The current measured through ClyA-AS in NaCl at 25 C, with its standard "
                "deviation; not corrected for the current at zero volts. A conductance is the "
                "current over the bias, and so its deviation is negative at a negative bias."
            ),
            "model": (
                f"Experiment, collected by {COLLECTOR}, analysed by Kherim Willems, 19 April 2018"
            ),
            "taken_over": "the whole pore, between the two electrodes",
            "weight": "none",
        }
    else:
        part = "" if name == PORE_FILE else ", within 0.5 nm of the wall"
        facts = {
            "holds": (
                f"Integrals over the pore{part}, of the full model where the six enable_ columns "
                "are 1 and of the classical model where they are 0. A mean is an integral over "
                "pore_volume."
            ),
            "model": _model(path),
            "taken_over": f"{_PORE}{part}",
            "weight": "2 pi r, by a rule of order 4",
        }
    return _file(out, name, archive, [source], made=made, columns=columns, **facts)


def _check_bulk(archive: Path) -> None:
    import numpy as np

    pore, wall, bulk = (
        read_table(_source(archive, source), columns)
        for source, columns in (
            (PORE_SOURCE, PORE_COLUMNS),
            (WALL_SOURCE, WALL_COLUMNS),
            (BULK_SOURCE, WALL_COLUMNS),
        )
    )
    for column in WALL_COLUMNS:
        whole, layer, rest = (table[column.quantity] for table in (pore, wall, bulk))
        if column.name in ("pore_volume", "cpos", "cneg", "scd_ions"):
            off = np.abs(rest - (whole - layer)) > BULK_TOL * (np.abs(rest) + np.abs(layer))
        else:
            off = (whole != layer) | (whole != rest)
        if np.any(off):
            raise InvalidValueError(
                f"The three pore tables do not agree in {column.name} at row "
                f"{int(np.argmax(off)) + 1}. The middle of the pore must be the pore less the "
                "layer at its wall.",
                file=str(archive / BULK_SOURCE),
            )


def _numbers(path: Path, columns: int) -> np.ndarray:
    import numpy as np

    found = np.loadtxt(path, delimiter=",", comments="%", ndmin=2, encoding="utf-8")
    if found.shape[1] != columns:
        raise InvalidValueError(
            f"The table has {found.shape[1]} columns, and {columns} are read.", file=str(path)
        )
    return found


def _own_profiles(archive: Path) -> dict[float, np.ndarray]:
    # The reference's averaged potential at 0 V inside the pore, by salt in mM, as (z, V) rows.
    import numpy as np

    pore = read_table(_source(archive, PORE_SOURCE), PORE_COLUMNS)
    full = pore["wall_correction"] == 1.0
    salts_mM, biases_V = 1e3 * pore["concentration_M"][full], pore["bias_V"][full]
    path = _source(archive, PROFILE_SOURCE)
    rows = _numbers(path, 2)
    if len(rows) % len(salts_mM):
        raise InvalidValueError(
            f"The averaged potential has {len(rows)} rows, which {len(salts_mM)} pairs of salt "
            "and bias do not share evenly.",
            file=str(path),
        )
    vertices = load_profile(REFERENCE_PROFILE).as_array()
    low, high = float(vertices[:, 1].min()), float(vertices[:, 1].max())
    found: dict[float, np.ndarray] = {}
    for salt, bias, profile in zip(
        salts_mM, biases_V, rows.reshape(len(salts_mM), -1, 2), strict=True
    ):
        held = profile[np.isfinite(profile[:, 1])]
        ends = (float(held[0, 1]), float(held[-1, 1])) if len(held) else (math.nan, math.nan)
        if not (abs(ends[0] - bias) <= END_TOL_V and abs(ends[1]) <= END_TOL_V):
            raise InvalidValueError(
                f"The profile taken for {salt:g} mM and {1e3 * bias:g} mV runs from "
                f"{1e3 * ends[0]:.4g} to {1e3 * ends[1]:.4g} mV, and must run from its bias to 0. "
                "The table is not in the order of the pore's table.",
                file=str(path),
            )
        if bias == 0.0:
            # The wall's top is no height of the pore: no edge crosses it.
            found[round(float(salt), 9)] = held[(held[:, 0] >= low) & (held[:, 0] < high)]
    return found


def _map(path: Path) -> RadialGrid:
    import numpy as np

    rows = _numbers(path, 3)
    r_nm = np.unique(rows[:, 0])
    z_nm = rows[:: len(r_nm), 1]
    if len(r_nm) * len(z_nm) != len(rows) or np.any(
        rows[:, 0].reshape(len(z_nm), -1) != r_nm[None, :]
    ):
        raise InvalidValueError("The map's rows are not a grid with r fastest.", file=str(path))
    return RadialGrid.from_axes(r_nm, z_nm, rows[:, 2].reshape(len(z_nm), -1))


def disc_average(r_nm: np.ndarray, values: np.ndarray, limit_nm: float) -> float:
    """Return ``∫ v r dr / ∫ r dr`` from the axis to a radius, v linear between its nodes."""
    import numpy as np

    if not r_nm[0] == 0.0 < limit_nm <= r_nm[-1]:
        raise InvalidValueError(
            f"The radius {limit_nm:.4g} nm is not in the map, which runs from {r_nm[0]:.4g} to "
            f"{r_nm[-1]:.4g} nm."
        )
    inside = r_nm < limit_nm
    r = np.append(r_nm[inside], limit_nm)
    v = np.append(values[inside], np.interp(limit_nm, r_nm, values))
    a, b, at_a, at_b = r[:-1], r[1:], v[:-1], v[1:]
    integral = np.sum((b - a) * (a * (2.0 * at_a + at_b) + b * (at_a + 2.0 * at_b)) / 6.0)
    return float(integral / (0.5 * limit_nm**2))


def _averages(grid: RadialGrid, z_nm: np.ndarray) -> np.ndarray:
    # Our average of a map at each height: less the margin beside the wall, and to the wall.
    import numpy as np

    vertices = load_profile(REFERENCE_PROFILE).as_array()
    edges = np.stack([vertices, np.roll(vertices, -1, axis=0)], axis=1)
    found = []
    for z, wall in zip(z_nm, innermost(edges, z_nm), strict=True):
        place = (z - grid.origin_nm[1]) / grid.spacing_nm[1]
        row = min(int(place), grid.values.shape[0] - 2)
        share = place - row
        line = (1.0 - share) * grid.values[row] + share * grid.values[row + 1]
        found.append([disc_average(grid.r_nm, line, wall - margin) for margin in (MARGIN_NM, 0.0)])
    return np.array(found)


def _write_rows(path: Path, columns: Sequence[Column], rows: Iterable[Iterable[float]]) -> None:
    lines = ["% " + ",".join(column_names(columns))]
    lines += [",".join(repr(float(value)) for value in row) for row in rows]
    path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def _profiles(archive: Path, out: Path) -> tuple[list[ReferenceFile], float]:
    import numpy as np

    own = _own_profiles(archive)
    _write_rows(
        out / PROFILE_FILE,
        PROFILE_COLUMNS,
        ((salt, *row) for salt in sorted(own) for row in own[salt]),
    )
    rows: list[tuple[float, ...]] = []
    worst = 0.0
    for salt, name in MAPS.items():
        if float(salt) not in own:
            raise InvalidValueError(f"The averaged potential has no profile at {salt} mM and 0 V.")
        z_nm, theirs = own[float(salt)].T
        ours = _averages(_map(_source(archive, name)), z_nm)
        off = np.abs(ours[:, 0] - theirs)
        # Not a maximum: a NaN must not pass.
        largest = float(off.max()) if np.all(np.isfinite(off)) else math.inf
        logger.info(
            "%d mM, 0 mV: our average of the map lies within %.3g mV of the reference's own at "
            "%d heights, the worst at z = %.4g nm",
            salt,
            1e3 * largest,
            len(z_nm),
            z_nm[int(np.argmax(off))],
        )
        worst = max(worst, largest)
        rows += [
            (float(salt), float(z), *map(float, pair)) for z, pair in zip(z_nm, ours, strict=True)
        ]
    _write_rows(out / PROFILE_MAPS_FILE, PROFILE_MAP_COLUMNS, rows)
    section = f"{_PORE}, less the {MARGIN_NM} nm beside the wall, at each height"
    entries = [
        _file(
            out,
            PROFILE_FILE,
            archive,
            [PROFILE_SOURCE],
            holds=(
                "The potential of the full model averaged over each cross-section of the pore by "
                f"the reference itself, at 0 mV and {len(own)} salts."
            ),
            made=(
                "The rows at 0 mV and inside the pore. The author's table names neither salt nor "
                "voltage; its profiles stand in the order of the pore's table, and each was "
                "checked to run from its own voltage to 0."
            ),
            model=_model(archive / PROFILE_SOURCE),
            taken_over=section,
            weight="2 pi r, over the area",
            columns=PROFILE_COLUMNS,
        ),
        _file(
            out,
            PROFILE_MAPS_FILE,
            archive,
            MAPS.values(),
            holds=(
                "Our own averages of the full model's maps of the potential at 0 mV: one less the "
                f"{MARGIN_NM} nm beside the wall, as the reference takes it, and one to the wall."
            ),
            made=(
                "Each map read linearly between its nodes and integrated exactly up to the wall "
                f"of {REFERENCE_PROFILE}, at the heights of {PROFILE_FILE}."
            ),
            model=_model(archive / next(iter(MAPS.values()))),
            taken_over=f"{_PORE}, at each height",
            weight="2 pi r, over the area",
            columns=PROFILE_MAP_COLUMNS,
        ),
    ]
    return entries, worst


def make_tables(archive: Path, out: Path, *, without: Sequence[str] = ()) -> bool:
    """Write the tables and the averaged potential into a folder, with their index entries.

    Parameters
    ----------
    without
        Committed names to leave out of the folder and its index.

    Returns
    -------
    bool
        Whether our average of every map lies within :data:`PROFILE_LIMIT_V` of the reference's
        own at every height.
    """
    unknown = sorted(set(without) - set(TABLES))
    if unknown:
        raise UnknownNameError(f"No table is named {listed(unknown)}. They are {listed(TABLES)}.")
    out.mkdir(parents=True, exist_ok=True)
    _check_bulk(archive)
    entries = [_copied(archive, out, name) for name in TABLES if name not in without]
    made, worst = _profiles(archive, out)
    write_entries(out, [*entries, *made])
    passes = worst <= PROFILE_LIMIT_V
    logger.info(
        "the averages differ by %.3g mV at most, and the limit is %.3g mV: %s",
        1e3 * worst,
        1e3 * PROFILE_LIMIT_V,
        "met" if passes else "missed",
    )
    return passes


def shared(grid: RadialGrid, spacing_nm: float) -> RadialGrid:
    """Return an areal map on a coarser lattice that holds the same charge.

    Each node's charge is split between the four coarse nodes round it, which keeps the whole
    charge and its first moments.

    Parameters
    ----------
    grid
        A map from the axis on, whose nodes lie at whole multiples of its spacing.
    spacing_nm
        The coarse spacing, a whole multiple of the map's.
    """
    import numpy as np

    fine_nm = grid.spacing_nm[0]
    step = round(spacing_nm / fine_nm)
    first = round(grid.origin_nm[1] / fine_nm)
    if (
        grid.origin_nm[0] != 0.0
        or not math.isclose(grid.spacing_nm[1], fine_nm)
        or not math.isclose(step * fine_nm, spacing_nm)
        or not math.isclose(first * fine_nm, grid.origin_nm[1], abs_tol=1e-9)
    ):
        raise InvalidValueError(
            f"A map of spacing {fine_nm:g} nm from r = {grid.origin_nm[0]:g} and "
            f"z = {grid.origin_nm[1]:g} nm has no coarser lattice of {spacing_nm:g} nm."
        )
    mass = np.outer(grid.trapezium_weights("z"), grid.trapezium_weights("r")) * grid.values
    # Padded so that both axes end, and the heights start, on a coarse node.
    below = first % step
    above = -(below + mass.shape[0] - 1) % step
    beyond = -(mass.shape[1] - 1) % step
    mass = np.pad(mass, ((below, above), (0, beyond)))

    def split(count: int) -> np.ndarray:
        fine = np.arange(count) / step
        coarse = np.arange((count - 1) // step + 1)
        shares: np.ndarray = np.maximum(0.0, 1.0 - np.abs(fine[:, None] - coarse[None, :]))
        return shares

    summed = split(mass.shape[0]).T @ mass @ split(mass.shape[1])
    held = RadialGrid(
        origin_nm=(0.0, (first - below) // step * spacing_nm),
        spacing_nm=(spacing_nm, spacing_nm),
        values=np.zeros_like(summed),
    )
    weights = np.outer(held.trapezium_weights("z"), held.trapezium_weights("r"))
    return replace(held, values=summed / weights)


def _frame_paths(folder: Path) -> list[Path]:
    return [_source(folder, name) for name in FRAMES]


def _source_atoms(paths: Sequence[Path]) -> SourceAtoms:
    import numpy as np

    rows: dict[str, list[np.ndarray]] = {key: [] for key in ("r", "z", "w", "q", "frame", "atom")}
    for number, path in enumerate(paths):
        atoms = [
            line
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.startswith(("ATOM", "HETATM"))
        ]
        (frame,) = parse_pqr("\n".join(relabel_frame(atoms)), source=path.name)
        charged = np.flatnonzero(frame.charge_e != 0.0)
        positions = frame.positions_A[charged] / 10.0
        rows["r"].append(np.hypot(positions[:, 0], positions[:, 1]))
        rows["z"].append(positions[:, 2])
        rows["w"].append(Smearing().sharpness * frame.radius_A[charged] / 10.0)
        rows["q"].append(frame.charge_e[charged] / len(paths))
        rows["frame"].append(np.full(charged.size, number, dtype=np.int64))
        rows["atom"].append(charged.astype(np.int64))
    joined = {key: np.concatenate(value) for key, value in rows.items()}
    return SourceAtoms(
        r_nm=joined["r"],
        z_nm=joined["z"],
        width_nm=joined["w"],
        weight_e=joined["q"],
        frame=joined["frame"],
        atom=joined["atom"],
        frames=len(paths),
        shift_z_nm=0.0,
    )


def make_charge(frames: Path, out: Path, *, q_net_e: float = NET_CHARGE_E) -> Path:
    """Write the charge file of a folder's 50 frames, with its index entries; return its header.

    Parameters
    ----------
    q_net_e
        The net charge that the frames must carry.
    """
    import numpy as np

    out.mkdir(parents=True, exist_ok=True)
    paths = _frame_paths(frames)
    atoms = _source_atoms(paths)
    if not math.isclose(atoms.q_net_e(), q_net_e, abs_tol=1e-6):
        raise InvalidValueError(
            f"The frames carry {atoms.q_net_e():.6f} e, and must carry {q_net_e:g} e."
        )
    grid = shared(sum_kernel(atoms, FINE_NM).grid, COARSE_NM)
    largest = grid.interior_maximum()
    single = np.where(np.abs(grid.values) < SMALLEST * largest, 0.0, grid.values).astype(np.float32)
    grid = replace(grid, values=single)
    data = out / CHARGE_DATA
    np.savez_compressed(
        data,
        r_nm=grid.r_nm,
        z_nm=grid.z_nm,
        origin_nm=np.asarray(grid.origin_nm),
        spacing_nm=np.asarray(grid.spacing_nm),
        values=single,
    )
    how = (
        f"The {len(paths)} frames' {atoms.count} charged atoms, each a Gaussian of half its "
        f"radius, summed at {FINE_NM} nm, each node's charge then shared between the four nodes "
        f"round it at {COARSE_NM} nm; values below {SMALLEST:g} of the largest set to zero, in "
        "single precision."
    )
    header = {
        "schema": FIELD_SCHEMA,
        "name": "ClyA-AS fixed charge",
        "quantity": "areal_charge_density",
        "units": "C/m^2",
        "provenance": {
            "source": "The 50 charge frames of the published ClyA-AS model",
            "citation": "Willems et al., Nanoscale 12, 16775-16795 (2020)",
            "notes": f"{how} Read it with inputs.charge.deposit: true.",
        },
        "data": {"path": CHARGE_DATA, "format": "npz", "sha256": file_hash(data)},
        "grid": {
            "origin_nm": list(grid.origin_nm),
            "spacing_nm": list(grid.spacing_nm),
            "shape": list(grid.shape),
        },
        "q_net_e": q_net_e,
        "model_frame_centre_z_nm": 0.0,
    }
    text = yaml.safe_dump(header, sort_keys=False, width=100)
    (out / CHARGE_FILE).write_bytes(text.encode("utf-8"))
    held = load_field(out / CHARGE_FILE)
    logger.info(
        "the charge file holds %.7g e on %d x %d nodes in %d bytes",
        held.planar_integral_C() / ELEMENTARY_CHARGE,
        *grid.shape,
        data.stat().st_size,
    )
    facts: dict[str, Any] = {
        "within": FRAMES_FOLDER,
        "made": how,
        "model": (
            "Molecular dynamics of ClyA-AS, its final 5 ns at 100 ps, the charges and radii by "
            "PDB2PQR 2.1.1 with PROPKA and CHARMM at pH 7.5"
        ),
        "taken_over": "the half-plane of r and z, in the model's frame",
        "weight": "none: an areal density, whose integral over r and z is the charge",
        "columns": (),
    }
    write_entries(
        out,
        [
            _file(out, CHARGE_FILE, frames, FRAMES, holds="The charge map's header.", **facts),
            _file(out, CHARGE_DATA, frames, FRAMES, holds="The charge map's values.", **facts),
        ],
    )
    return out / CHARGE_FILE


def check_case(bundle: Path, charge: Path | None) -> Case:
    """Return the case of the check: the frames' bundle, or the charge file in its place."""
    document = reference_case(bundle)
    if charge is not None:
        inputs = dict(cast(Mapping[str, object], document["inputs"]))
        del inputs["pqr"]
        inputs["charge"] = {"path": str(charge.resolve()), "format": "field1", "deposit": True}
        document["inputs"] = inputs
    electrolyte = dict(cast(Mapping[str, object], document["electrolyte"]))
    boundary = dict(cast(Mapping[str, object], document["boundary_conditions"]))
    document["electrolyte"] = electrolyte | {"concentration_M": CONCENTRATION_M}
    document["boundary_conditions"] = boundary | {"bias_V": BIAS_V}
    document["name"] = "clya-as-frames" if charge is None else "clya-as-charge-file"
    document["outputs"] = [
        "current",
        "transport_numbers",
        "eof_rate",
        "pore_averages",
        "pore_charge",
        "pore_potential",
    ]
    return Case.loads(yaml.safe_dump(document, sort_keys=False))


def _solve(case: Path, store: Path, facts: Path) -> None:  # pragma: no cover - a whole solve
    # One case in this process, whose peak memory is then the solve's own.
    started = time.perf_counter()
    result = Session(Store(store)).run(
        Case.load(case), progress=lambda share, text: logger.info("%5.1f %% %s", 100 * share, text)
    )
    held = {
        "directory": str(result.directory),
        "seconds": time.perf_counter() - started,
        "stage_seconds": {stage.name: stage.seconds for stage in result.stages},
        "peak_mb": peak_rss_mb(),
        "elements": result.manifest.geometry_and_mesh.get("elements"),
        "quantities": dict(result.quantities),
    }
    partial = facts.with_suffix(".partial")
    partial.write_text(json.dumps(held, indent=2) + "\n", encoding="utf-8")
    partial.replace(facts)


def stamped(case: Case, files: Sequence[Path], commit: object) -> str:
    """Return a case's text under the commit and the digest of each file that it names by path."""
    made = [f"# commit {commit}", *(f"# {path.name} {file_hash(path)}" for path in files)]
    return "\n".join([*made, case.dumps()])


def _solved(  # pragma: no cover - runs a whole solve
    name: str, text: str, store: Path, threads: int
) -> dict[str, object]:
    path, facts = store / f"{name}.case.yaml", store / f"{name}.json"
    # A command started again takes up a solve that ended.
    if not (facts.is_file() and path.is_file() and path.read_text(encoding="utf-8") == text):
        facts.unlink(missing_ok=True)
        path.write_text(text, encoding="utf-8")
        arguments = ["--case", str(path), "--store", str(store / "store"), "--out", str(facts)]
        pinned = os.environ | dict.fromkeys(PINNING_VARIABLES, str(threads))
        subprocess.run([sys.executable, "-m", _MODULE, "solve", *arguments], check=True, env=pinned)
    return cast(dict[str, object], json.loads(facts.read_text(encoding="utf-8")))


def _compared(quantities: Mapping[str, object]) -> dict[str, float]:
    means = cast(Mapping[str, float], quantities["pore_concentrations_M"])
    held = {**quantities, "cation_mean_M": means["Na+"], "anion_mean_M": means["Cl-"]}
    return {name: float(cast(float, held[name])) for name in LIMITS}


def judge(
    frames: Mapping[str, float],
    charge_file: Mapping[str, float],
    planes_nm: Sequence[float],
    frames_below_e: Sequence[float],
    file_below_e: Sequence[float],
) -> list[dict[str, object]]:
    """Return each quantity from both runs, its difference, its limit and its verdict.

    Parameters
    ----------
    frames, charge_file
        The quantities of :data:`LIMITS`.
    frames_below_e, file_below_e
        The whole charge on the mesh, then the charge below each height of ``planes_nm``.
    """
    rows = []
    for name, (limit, relative) in LIMITS.items():
        rows.append(_row(name, frames[name], charge_file[name], limit, relative=relative))
    whole = frames_below_e[0]
    names = ["charge_e", *(f"charge_below_{plane:.3f}_nm_e" for plane in planes_nm)]
    for name, one, other in zip(names, frames_below_e, file_below_e, strict=True):
        rows.append(_row(name, one, other, PLANE_LIMIT, relative=True, against=whole))
    return rows


def _row(
    name: str,
    frames: float,
    charge_file: float,
    limit: float,
    *,
    relative: bool,
    against: float | None = None,
) -> dict[str, object]:
    scale = abs(frames if against is None else against) if relative else 1.0
    difference = abs(charge_file - frames) / scale if scale else math.inf
    return {
        "quantity": name,
        "frames": frames,
        "charge_file": charge_file,
        "difference": difference,
        "relative": relative,
        "limit": limit,
        "passes": difference <= limit,
    }


def _charges_e(  # pragma: no cover - reopens a whole solve
    directory: Path, store: Path, planes_nm: Sequence[float]
) -> list[float]:
    solution = reopen(directory, store=Store(store / "store")).solution
    if solution.fixed_charge is None:
        raise ComputedValueError(f"The run {directory} holds no fixed charge.")
    density = solution.fixed_charge.density * solution.model.scales.charge_density_C_m3
    mesh = solution.space.mesh
    below = _smooth_mesh_C(density, mesh, AXISYMMETRIC, planes_nm, PLANE_SMOOTHING_NM)
    whole = _mesh_charge_C(density, mesh, AXISYMMETRIC)
    return [value / ELEMENTARY_CHARGE for value in (whole, *below)]


def measure(  # pragma: no cover - runs two whole solves
    frames: Path, charge: Path, store: Path
) -> dict[str, object]:
    """Solve one point from the frames and from the charge file at once; return the record."""
    store.mkdir(parents=True, exist_ok=True)
    bundle = store / "frames.pqr"
    with tempfile.TemporaryDirectory(dir=store) as folder:
        fresh = bundle_frames(_frame_paths(frames), Path(folder) / bundle.name)
        fresh.replace(bundle)
    planes = default_planes(load_field(charge))
    files = (charge, charge.with_suffix(".npz"))
    commit = (machine := environment_record())["commit"]
    cases = {
        "frames": stamped(check_case(bundle, None), [bundle], commit),
        "charge-file": stamped(check_case(bundle, charge), files, commit),
    }
    # Side by side, each on its share of the cores: a solve's factorisation takes one.
    threads = max(1, thread_count() // len(cases))
    with ThreadPoolExecutor(len(cases)) as pool:
        solving = {
            name: pool.submit(_solved, name, text, store, threads) for name, text in cases.items()
        }
    runs = {name: future.result() for name, future in solving.items()}
    quantities, charges = [], []
    for run in runs.values():
        quantities.append(_compared(cast(Mapping[str, object], run["quantities"])))
        charges.append(_charges_e(Path(str(run["directory"])), store, planes))
    rows = judge(quantities[0], quantities[1], planes, charges[0], charges[1])
    return {
        "schema": RECORD_SCHEMA,
        "commit": commit,
        "machine": machine | {"memory_gib": _memory_gib()},
        "charge_file": {path.name: file_hash(path) for path in files},
        "concentration_M": CONCENTRATION_M,
        "bias_V": BIAS_V,
        "elements": runs["frames"]["elements"],
        "solves_at_once": len(cases),
        "threads_per_solve": threads,
        "solves": {
            name: {key: run[key] for key in ("seconds", "stage_seconds", "peak_mb")}
            for name, run in runs.items()
        },
        "rows": rows,
        "passes": all(row["passes"] is True for row in rows),
    }


def _memory_gib() -> float | None:  # pragma: no cover - this machine's own number
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024.0**3
    except (AttributeError, ValueError, OSError):
        return None


def _unpack(archive: Path, name: str) -> None:  # pragma: no cover - runs py7zr through uvx
    # The author's packed copy of a table, into a folder of its own and then into its place.
    packed = archive / "packed" / f"{Path(name).stem}.7z"
    if (archive / name).is_file() or not packed.is_file():
        return
    with tempfile.TemporaryDirectory(dir=archive) as folder:
        subprocess.run(
            ["uvx", "--from", "py7zr", "py7zr", "x", str(packed.resolve()), folder], check=True
        )
        found = [path for path in Path(folder).rglob(Path(name).name) if path.is_file()]
        if len(found) != 1:
            raise InvalidValueError(
                f"The packed file does not hold {Path(name).name} once.", file=str(packed)
            )
        (archive / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.move(found[0], archive / name)
    logger.info("unpacked %s", name)


def _rows(path: Path) -> int:
    with path.open(encoding="utf-8") as handle:
        kept = [line[:2] for line in handle if line.strip() and not line.startswith("%")]
    # The pore's tables name their columns on a line that is no comment.
    return len(kept) - (1 if kept and re.match("[a-z]", kept[0]) else 0)


def missing(archive: Path, leg: str) -> list[str]:
    """Return what of the archive a leg needs and does not find whole, each in a sentence."""
    problems = []
    if leg == "tables":
        for name, expected in COUNTS.items():
            _unpack(archive, name)
            found = _rows(archive / name) if (archive / name).is_file() else None
            if found is None:
                problems.append(f"{name} is not there.")
            elif found != expected:
                problems.append(f"{name} has {found} rows, and must have {expected}.")
        return problems
    for name in FRAMES:
        path = archive / "frames" / name
        if not path.is_file():
            problems.append(f"frames/{name} is not there.")
            continue
        text = path.read_text(encoding="utf-8")
        atoms = sum(line.startswith(("ATOM", "HETATM")) for line in text.splitlines())
        if atoms != FRAME_ATOMS:
            problems.append(f"frames/{name} has {atoms} atoms, and must have {FRAME_ATOMS}.")
    return problems


def _write_record(record: Mapping[str, object], out: Path) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    path = out / RECORD_FILE
    path.write_bytes((json.dumps(record, indent=2, allow_nan=False) + "\n").encode("utf-8"))
    return path


def main(argv: Sequence[str] | None = None) -> int:
    """Check what was fetched, make the tables or the charge file, or check the charge file."""
    parser = argparse.ArgumentParser(prog=f"python -m {_MODULE}")
    legs = parser.add_subparsers(dest="leg", required=True)
    fetched = legs.add_parser("fetched")
    fetched.add_argument("--archive", type=Path, required=True)
    fetched.add_argument("--for", dest="needed", choices=("tables", "charge", "check"))
    tables = legs.add_parser("tables")
    tables.add_argument("--archive", type=Path, required=True)
    tables.add_argument("--without", action="append", default=[])
    charge = legs.add_parser("charge")
    charge.add_argument("--q-net-e", type=float, default=NET_CHARGE_E)
    check = legs.add_parser("check")
    check.add_argument("--store", type=Path, required=True)
    for leg in (charge, check):
        leg.add_argument("--frames", type=Path, required=True)
    solve = legs.add_parser("solve")
    solve.add_argument("--case", type=Path, required=True)
    solve.add_argument("--store", type=Path, required=True)
    for leg in (tables, charge, check, solve):
        leg.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.leg == "fetched":
        problems = [
            problem
            for leg in (("tables", "charge") if args.needed is None else (args.needed,))
            for problem in missing(args.archive, leg)
        ]
        for problem in problems:
            logger.error(problem)
        logger.info("%d files are missing or short", len(problems))
        return 1 if problems else 0
    if args.leg == "tables":
        return 0 if make_tables(args.archive, args.out, without=args.without) else 1
    if args.leg == "charge":
        logger.info("wrote %s", make_charge(args.frames, args.out, q_net_e=args.q_net_e))
        return 0
    if args.leg == "solve":  # pragma: no cover - a whole solve
        _solve(args.case, args.store, args.out)
        return 0
    record = measure(args.frames, args.out / CHARGE_FILE, args.store)  # pragma: no cover
    for row in cast(Sequence[Mapping[str, object]], record["rows"]):  # pragma: no cover
        logger.info(
            "%s: %.3g against %.3g, %s",
            row["quantity"],
            row["difference"],
            row["limit"],
            "met" if row["passes"] else "missed",
        )
    logger.info("wrote %s", _write_record(record, args.out))  # pragma: no cover
    return 0 if record["passes"] else 1  # pragma: no cover


if __name__ == "__main__":  # pragma: no cover - the module is run as a script
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    raise SystemExit(main())
