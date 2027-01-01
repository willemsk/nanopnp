"""A measured file's columns read in SI, and a simulated line's residuals against them."""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError, MissingFileError, UnknownNameError
from nanopnp.io.expressions import quantity, registry

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.io.results import Column, ErrorColumn

__all__ = ["SI_UNITS", "Dataset", "Residuals", "read_dataset", "residuals"]

SI_UNITS = {"bias_V": "V", "current_A": "A", "conductance_S": "S"}
"""The SI unit of each record key a measured column may stand for."""

_DELIMITERS = (",", ";", "\t")

_RULE = ("§5.3.5",)

_END = "end\n"
# A line fed after the file's last: a quote still open there takes it into its cell.


@dataclass(frozen=True)
class Dataset:
    """A measured file's points in SI.

    Parameters
    ----------
    x_key, y_key
        The record keys ``x`` and ``y`` stand for; a bias is the cis-referenced one the run
        records, ``φ_trans - φ_cis``.
    error
        The error bar on each ``y``, in its unit; None where the file gives none.
    """

    x_key: str
    y_key: str
    x: np.ndarray
    y: np.ndarray
    error: np.ndarray | None


@dataclass(frozen=True)
class Residuals:
    """A simulated line less a measured file, at each measured point the line spans.

    Parameters
    ----------
    x, residual
        Each measured point within the line's ends, and the line's value there less the measured.
    rmse, mae, largest
        The root mean square, the mean and the largest size of the residuals; NaN for none.
    chi_square
        The sum of each residual over its error bar, squared; None where the file gives none.
    count, left_out
        How many measured points are summed, and how many lie beyond the line's ends.
    """

    x: np.ndarray
    residual: np.ndarray
    rmse: float
    mae: float
    largest: float
    chi_square: float | None
    count: int
    left_out: int


def _refused(path: Path, message: str) -> InvalidValueError:
    return InvalidValueError(f"{path.name}: {message}", rule=_RULE)


def _rows(path: Path) -> tuple[list[str], list[tuple[int, list[str]]]]:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise MissingFileError(f"{path} is not a file. Name the measured file.") from None
    except UnicodeDecodeError:
        raise _refused(path, "the file is not text. Save it as CSV.") from None
    lines = [
        (number, line)
        for number, line in enumerate(text.splitlines(), start=1)
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if not lines:
        raise _refused(path, "the file holds no header. Write the columns' names on its first row.")
    header = lines[0][1]
    cells = _cells(path, lines, max(_DELIMITERS, key=header.count))
    names, rows = cells[0][1], cells[1:]
    if not rows:
        raise _refused(path, "the file holds no rows under its header. Add the measured points.")
    return names, rows


def _cells(path: Path, lines: list[tuple[int, str]], delimiter: str) -> list[tuple[int, list[str]]]:
    # The csv module drops the quotes a spreadsheet or R's write.csv puts round a cell.
    texts = [f"{text}\n" for _, text in lines] + [_END]
    read = csv.reader(texts, delimiter=delimiter)
    cells: list[tuple[int, list[str]]] = []
    first = 0
    while first < len(lines):
        # A quoted cell can hold a line break, so a row starts where the one before it ended.
        number = lines[first][0]
        try:
            row = next(read)
            last = read.line_num
            if last - first > 1:
                # A quote left open takes the lines after it, up to the next quote or the end,
                # into one cell: their points would be left out with no message.
                next(csv.reader(texts[first:last], delimiter=delimiter, strict=True))
            torn = last > len(lines) or (
                last - first > 1 and bool(cells) and len(row) != len(cells[0][1])
            )
        except csv.Error:  # text follows a closed quote, or a cell is too long to read
            torn = True
        if torn:
            raise _refused(
                path,
                f"line {number} opens a quote that does not close in its cell. Close the quote, "
                "or remove it.",
            )
        cells.append((number, [cell.strip() for cell in row]))
        first = last
    return cells


def _column(
    path: Path,
    names: list[str],
    rows: list[tuple[int, list[str]]],
    column: str,
    unit: str,
    key: str,
) -> np.ndarray:
    import numpy as np

    if column not in names:
        raise UnknownNameError(
            f"{path.name} holds no column {column}. Its columns are {', '.join(names)}.",
            rule=_RULE,
        )
    if names.count(column) > 1:
        raise _refused(
            path,
            f"the header names the column {column} more than once. Give each column its own name.",
        )
    # Cells are read by their place, so a value past the last name shows that a row is shifted,
    # as decimal commas shift it. A short row can be shifted too, but is read: nothing tells it
    # from a row that leaves off a blank last cell.
    width = max((place for place, name in enumerate(names, start=1) if name), default=0)
    for number, cells in rows:
        if any(cells[width:]):
            raise _refused(
                path,
                f"line {number} holds a value past the header's last named column. Write decimals "
                "with a point, remove the extra delimiter, or name the column.",
            )
    index = names.index(column)
    target = SI_UNITS[key]
    try:
        factor = float(quantity(1, unit).to(registry().parse_units(target)).magnitude)
    except Exception:  # pint raises several types, and its DimensionalityError among them
        raise _refused(
            path, f"the column {column} is in {unit or 'no unit'}, which is not a unit of {target}."
        ) from None
    values = []
    for number, cells in rows:
        cell = cells[index] if index < len(cells) else ""
        try:
            value = float(cell)
        except ValueError:
            value = math.nan
        if not math.isfinite(value):
            raise _refused(
                path, f"line {number} of the column {column} holds {cell or 'nothing'}, no number."
            )
        values.append(value * factor)
    return np.asarray(values, dtype=np.float64)


def read_dataset(
    path: str | Path, x: Column, y: Column, error: ErrorColumn | None = None
) -> Dataset:
    """Read a measured file's ``x``, ``y`` and error columns by their headers, in SI.

    The first row that is not blank and does not start with ``#`` is the header; the delimiter is
    a comma, a semicolon or a tab, whichever the header holds most. The points keep the file's
    order.

    Raises
    ------
    MissingFileError
        The file is absent.
    UnknownNameError
        The file holds no column of a name given, naming the columns it holds.
    InvalidValueError
        The header names a column to read more than once, a cell holds no finite number, a unit
        is not one of its key's dimension, or an error bar is not above zero; each names the
        column. A row holds a value past the header's last named column, naming its line.
    """
    held = Path(path)
    names, rows = _rows(held)
    x_values = _column(held, names, rows, x.column, x.unit, x.key)
    y_values = _column(held, names, rows, y.column, y.unit, y.key)
    errors = None
    if error is not None:
        errors = _column(held, names, rows, error.column, error.unit, y.key)
        if (errors <= 0.0).any():
            raise _refused(
                held,
                f"the column {error.column} holds an error bar of zero or less. Error > 0.",
            )
    return Dataset(x_key=x.key, y_key=y.key, x=x_values, y=y_values, error=errors)


def residuals(dataset: Dataset, x_sim: np.ndarray, y_sim: np.ndarray) -> Residuals:
    """Return the simulated line less the measured at each measured point within its ends.

    The line is read straight between its points, sorted by x, a point not finite left out; a
    measured point beyond its ends is counted in ``left_out`` and in no sum.
    """
    import numpy as np

    x_line = np.asarray(x_sim, dtype=np.float64)
    y_line = np.asarray(y_sim, dtype=np.float64)
    finite = np.isfinite(x_line) & np.isfinite(y_line)
    order = np.argsort(x_line[finite], kind="stable")
    x_line, y_line = x_line[finite][order], y_line[finite][order]
    if len(x_line):
        # 350 mV in volts rounds to just past 0.35, which is the line's end, not beyond it.
        slack = 1e-9 * max(abs(x_line[0]), abs(x_line[-1]))
        inside = (dataset.x >= x_line[0] - slack) & (dataset.x <= x_line[-1] + slack)
    else:
        inside = np.zeros(len(dataset.x), dtype=bool)
    x = dataset.x[inside]
    found = np.interp(x, x_line, y_line) - dataset.y[inside] if len(x) else np.empty(0)
    count = int(inside.sum())
    chi_square = None
    if dataset.error is not None:
        chi_square = float(np.sum((found / dataset.error[inside]) ** 2))
    size = np.abs(found)
    return Residuals(
        x=x,
        residual=found,
        rmse=float(np.sqrt(np.mean(found**2))) if count else math.nan,
        mae=float(np.mean(size)) if count else math.nan,
        largest=float(size.max()) if count else math.nan,
        chi_square=chi_square,
        count=count,
        left_out=len(dataset.x) - count,
    )
