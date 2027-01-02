"""HOLE's radius of a pore along its height, read from the program's own text."""

from __future__ import annotations

import logging
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from nanopnp.core.errors import EXIT_GATE, ComputedValueError, MissingFileError, NanopnpError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

__all__ = [
    "OFF_AXIS_NM",
    "PROGRAM_VARIABLE",
    "RETRY_NM",
    "SAMPLE_NM",
    "HoleError",
    "Spheres",
    "frame_spheres",
    "mean_radius",
    "program",
    "read_spheres",
]

logger = logging.getLogger(__name__)

PROGRAM_VARIABLE = "NANOPNP_HOLE"
"""The environment variable that names HOLE's program, before the PATH is searched."""

OFF_AXIS_NM = 0.5
"""How far a sphere's centre may stand off the axis in the pore. Farther out, HOLE has left it."""

RETRY_NM = (2.0, 9.0)
"""The heights that a refused frame is started from again, in turn."""

SAMPLE_NM = 0.05
"""The distance between HOLE's planes."""

# Above this radius HOLE ends, which must lie past the pore's two mouths.
_END_NM = 4.0
# HOLE prints a height to 0.0001 nm, so a plane at an end of the range may read as just past it.
_PRINTED_NM = 1e-4
_SEED = 1000
_SECONDS = 600
_A = 10.0

_COMPLETED = "HOLE: normal completion"
_SPHERE = re.compile(
    r"highest radius point found:\s*\n\s*at point\s+(\S+)\s+(\S+)\s+(\S+)\s*\n"
    r"\s*closest atom surface\s+(\S+)"
)


class HoleError(NanopnpError):
    """A run of HOLE that failed or that left the pore."""

    exit_code = EXIT_GATE


class Spheres(NamedTuple):
    """The largest sphere that HOLE found at each height, from the lowest up."""

    z_nm: np.ndarray
    radius_nm: np.ndarray


def program() -> Path | None:
    """Return HOLE's program, by its environment variable or on the PATH, or None.

    Raises
    ------
    MissingFileError
        If the variable names no program.
    """
    named = os.environ.get(PROGRAM_VARIABLE)
    found = shutil.which(named or "hole")
    if found is None and named:
        raise MissingFileError(f"${PROGRAM_VARIABLE} names no program that runs.", file=named)
    return None if found is None else Path(found).resolve()


def read_spheres(text: str, low_nm: float, high_nm: float) -> Spheres:
    """Read each height's sphere from HOLE's own text.

    Past its two ends the pore has no wall to hold a sphere, so there its centre is not checked.

    Parameters
    ----------
    low_nm, high_nm
        The lowest and the highest height at which a sphere must stand near the axis.

    Raises
    ------
    HoleError
        If HOLE did not end as it should, if it found no sphere between the two heights, or if the
        centre of one there stands off the axis.
    """
    import numpy as np

    rows = np.array(_SPHERE.findall(text), dtype=np.float64).reshape(-1, 4) / _A
    if _COMPLETED not in text or not len(rows):
        last = next((line.strip() for line in reversed(text.splitlines()) if line.strip()), "")
        raise HoleError(f"HOLE did not complete, and its last line is: {last or 'empty'}.")
    _, first = np.unique(rows[:, 2], return_index=True)
    rows = rows[first]
    inside = rows[(rows[:, 2] >= low_nm - _PRINTED_NM) & (rows[:, 2] <= high_nm + _PRINTED_NM)]
    if not len(inside):
        raise HoleError(
            f"HOLE found no sphere in the pore, from z = {low_nm:.2f} to {high_nm:.2f} nm."
        )
    off = np.hypot(inside[:, 0], inside[:, 1])
    worst = int(np.argmax(off))
    if not off[worst] <= OFF_AXIS_NM:
        raise HoleError(
            f"HOLE left the pore. At z = {inside[worst, 2]:.2f} nm its sphere's centre stands "
            f"{off[worst]:.2f} nm off the axis, past the limit of {OFF_AXIS_NM:g} nm."
        )
    return Spheres(rows[:, 2], rows[:, 3])


def _write_atoms(folder: Path, positions_nm: np.ndarray, radii_nm: np.ndarray) -> None:
    import numpy as np

    # Each atom is named by the class of its radius, so that HOLE's name patterns choose nothing.
    classes, member = np.unique(radii_nm, return_inverse=True)
    if len(classes) > 100:
        raise ComputedValueError(f"The atoms have {len(classes)} radii, and HOLE's names hold 100.")
    (folder / "radii.rad").write_text(
        "".join(f"VDWR R{c:02d}  ??? {_A * radius:.4f}\n" for c, radius in enumerate(classes)),
        encoding="ascii",
    )
    lines = [
        f"ATOM  {index % 100000:5d}  R{c:02d} ATM A{index // 10 % 10000:4d}    "
        f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00  0.00\n"
        for index, (c, (x, y, z)) in enumerate(
            zip(member.tolist(), (_A * np.asarray(positions_nm)).tolist(), strict=True)
        )
    ]
    (folder / "atoms.pdb").write_text("".join(lines), encoding="ascii")


def _run(executable: Path, folder: Path, start_nm: float) -> str:
    # HOLE reads 80 columns of a card, so each file is named without its folder.
    cards = (
        "coord atoms.pdb",
        "radius radii.rad",
        "cvect 0 0 1",
        f"cpoint 0 0 {_A * start_nm:.3f}",
        f"sample {_A * SAMPLE_NM:g}",
        f"endrad {_A * _END_NM:g}",
        f"raseed {_SEED}",
    )
    try:
        done = subprocess.run(
            [str(executable)],
            input="\n".join(cards) + "\n",
            capture_output=True,
            text=True,
            cwd=folder,
            timeout=_SECONDS,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise HoleError(f"HOLE did not run: {error}") from error
    return done.stdout


def frame_spheres(
    positions_nm: np.ndarray,
    radii_nm: np.ndarray,
    starts_nm: Sequence[float],
    executable: Path,
    *,
    low_nm: float,
    high_nm: float,
) -> tuple[Spheres, float]:
    """Return a frame's spheres, and the height that the run that gave them started from.

    Parameters
    ----------
    positions_nm
        The atoms of one frame, with the pore's axis on z.
    starts_nm
        The heights on the axis to start from, each tried once the one before it was refused.
    low_nm, high_nm
        The pore's lowest and highest height, between which a sphere must stand near the axis.

    Raises
    ------
    HoleError
        If HOLE is refused from every height.
    """
    refused = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as held:
        folder = Path(held)
        _write_atoms(folder, positions_nm, radii_nm)
        for start in starts_nm:
            try:
                return read_spheres(_run(executable, folder, start), low_nm, high_nm), start
            except HoleError as error:
                logger.warning("Started at z = %g nm: %s", start, error)
                refused.append(f"Started at z = {start:g} nm: {error}")
    raise HoleError(f"HOLE gives this frame no radius. {' '.join(refused)}")


def mean_radius(
    frames_nm: np.ndarray, radii_nm: np.ndarray, z_nm: np.ndarray, start_nm: float, executable: Path
) -> tuple[np.ndarray, tuple[float, ...]]:
    """Return the mean of the frames' radii at each height, and where each frame was started.

    A height that a frame's run does not reach has no radius (NaN).

    Parameters
    ----------
    frames_nm
        The atoms' places in each frame, with the pore's axis on z.
    z_nm
        The pore's heights, ``SAMPLE_NM`` apart, so that HOLE's planes are these where it starts at
        one. Between the lowest and the highest, each sphere must stand near the axis.

    Raises
    ------
    HoleError
        If a frame is refused from every start, naming it.
    """
    import numpy as np

    heights = np.asarray(z_nm, dtype=np.float64)
    wanted = (start_nm, *RETRY_NM)
    starts = tuple(float(heights[np.argmin(np.abs(heights - start))]) for start in wanted)
    total, used = np.zeros(len(heights)), []
    for number, positions in enumerate(frames_nm, start=1):
        try:
            found, start = frame_spheres(
                positions,
                radii_nm,
                starts,
                executable,
                low_nm=float(heights.min()),
                high_nm=float(heights.max()),
            )
        except HoleError as error:
            raise HoleError(f"Frame {number} of {len(frames_nm)}: {error}") from error
        total += np.interp(
            heights, found.z_nm, found.radius_nm, left=float("nan"), right=float("nan")
        )
        used.append(start)
        logger.info("frame %d of %d: started at z = %g nm", number, len(frames_nm), start)
    return total / len(frames_nm), tuple(used)
