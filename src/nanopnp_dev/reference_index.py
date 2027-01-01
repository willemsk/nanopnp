"""The committed reference files: their index, and the readers that check a file against it."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, MissingFileError, UnknownNameError, listed
from nanopnp.core.hashing import file_hash
from nanopnp.core.paths import DATA_DIR
from nanopnp.io.store import atomic_write_bytes

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

__all__ = [
    "CURRENT_COLUMNS",
    "FOLDER",
    "INDEX_FILE",
    "INDEX_SCHEMA",
    "MEASURED_COLUMNS",
    "MEASURED_FILE",
    "PORE_COLUMNS",
    "PROFILE_COLUMNS",
    "PROFILE_MAP_COLUMNS",
    "PUBLISHED_FILE",
    "WALL_COLUMNS",
    "Column",
    "Point",
    "ReferenceFile",
    "ReferenceIndex",
    "Source",
    "Table",
    "column_names",
    "point",
    "read",
    "read_index",
    "read_measured",
    "read_published",
    "read_table",
    "write_entries",
]

FOLDER: Path = DATA_DIR / "reference" / "clya-as"
"""The folder of the published ClyA-AS model's files."""

INDEX_FILE = "index.yaml"
INDEX_SCHEMA: Literal["nanopnp/reference-files/v0.10"] = "nanopnp/reference-files/v0.10"

PUBLISHED_FILE = "currents-epnp-ns.csv"
MEASURED_FILE = "measured-currents.csv"

Text = Annotated[str, Field(min_length=1)]
Digest = Annotated[str, Field(pattern="^[0-9a-f]{64}$")]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Column(_Strict):
    """A table's column: what it holds, and what takes it to our unit and sign."""

    name: Text = Field(description="The column's name in the file's header.")
    quantity: Text = Field(description="What it holds, by our name, which ends in our unit.")
    unit: Text = Field(description="The unit of the file's numbers; 1 for a pure number.")
    factor: float = Field(gt=0.0, allow_inf_nan=False, description="The factor to our unit.")
    sign: Literal[-1, 1] = Field(description="The file's sign against ours.")


class Source(_Strict):
    """A file of the author's that a committed file was made from."""

    path: Text = Field(description="Its path in the author's archive.")
    sha256: Digest


class ReferenceFile(_Strict):
    """A committed file: where it comes from, and what it holds."""

    name: Text
    holds: Text = Field(description="What the file holds, in a sentence.")
    made: Text = Field(description="How it was made from its sources.")
    sources: Annotated[tuple[Source, ...], Field(min_length=1)]
    sha256: Digest
    model: Text = Field(description="The reference model's file and version, or the experiment.")
    taken_over: Text = Field(description="The surface or the volume that its numbers belong to.")
    weight: Text = Field(description="The weight of an integral or an average over it.")
    columns: tuple[Column, ...] = Field(description="Its columns in order; none for a charge map.")


class ReferenceIndex(_Strict):
    """What a folder of committed reference files holds."""

    schema_id: Literal["nanopnp/reference-files/v0.10"] = Field(alias="schema")
    files: tuple[ReferenceFile, ...]

    @model_validator(mode="after")
    def _names_once(self) -> ReferenceIndex:
        names = [entry.name for entry in self.files]
        twice = sorted({name for name in names if names.count(name) > 1})
        if twice:
            raise ValueError(f"The index names {listed(twice)} more than once.")
        return self


@dataclass(frozen=True)
class Table:
    """A committed table: its entry of the index, and each quantity in our unit and sign."""

    entry: ReferenceFile
    values: Mapping[str, np.ndarray]


def _columns(*rows: tuple[str, str, str, float]) -> tuple[Column, ...]:
    # The reference model's signs are ours: its current and its water flow are positive at a
    # positive bias (section 6.7's NOTE), and its potential is against the same grounded electrode.
    return tuple(
        Column(name=name, quantity=quantity, unit=unit, factor=factor, sign=1)
        for name, quantity, unit, factor in rows
    )


CURRENT_COLUMNS = _columns(
    ("c_salt (mM)", "concentration_M", "mM", 1e-3),
    ("V_bias (mV)", "bias_V", "mV", 1e-3),
    ("current (pA)", "current_A", "pA", 1e-12),
    ("current_cation (pA)", "cation_current_A", "pA", 1e-12),
    ("current_anion (pA)", "anion_current_A", "pA", 1e-12),
    ("conductance (nS)", "conductance_S", "nS", 1e-9),
    ("conductance_cation (nS)", "cation_conductance_S", "nS", 1e-9),
    ("conductance_anion (nS)", "anion_conductance_S", "nS", 1e-9),
    ("current_water (nm^3/ns)", "eof_m3_s", "nm^3/ns", 1e-18),
    ("conductance_water (nm^3/(ns*V))", "water_conductance_m3_Vs", "nm^3/(ns V)", 1e-18),
)

MEASURED_COLUMNS = _columns(
    ("c_salt (mM)", "concentration_M", "mM", 1e-3),
    ("V_bias (mV)", "bias_V", "mV", 1e-3),
    ("Current (pA)", "measured_A", "pA", 1e-12),
    ("Current SD (pA)", "sd_A", "pA", 1e-12),
    ("Conductance (nS)", "conductance_S", "nS", 1e-9),
    ("Conductance SD (nS)", "conductance_sd_S", "nS", 1e-9),
)

_POINT_COLUMNS = (
    ("enable_cdf_rho", "density_correction", "1", 1.0),
    ("enable_cdf_epsr", "permittivity_correction", "1", 1.0),
    ("enable_cdf_eta", "viscosity_correction", "1", 1.0),
    ("enable_cdf_mob", "mobility_correction", "1", 1.0),
    ("enable_wdf", "wall_correction", "1", 1.0),
    ("enable_smp", "steric_correction", "1", 1.0),
    ("csalt", "concentration_M", "mM", 1e-3),
    ("vbias", "bias_V", "mV", 1e-3),
    ("pore_volume", "volume_nm3", "m^3", 1e27),
    ("cpos", "cation_mol", "mol", 1.0),
    ("cneg", "anion_mol", "mol", 1.0),
)
_CHARGE_COLUMN = ("scd_ions", "charge_e", "C", 1.0 / ELEMENTARY_CHARGE)

PORE_COLUMNS = _columns(
    *_POINT_COLUMNS,
    ("D_cpos", "cation_diffusivity_m5_s", "m^5/s", 1.0),
    ("D_cneg", "anion_diffusivity_m5_s", "m^5/s", 1.0),
    ("mu_cpos", "cation_mobility_m5_Vs", "m^5/(V s)", 1.0),
    ("mu_cneg", "anion_mobility_m5_Vs", "m^5/(V s)", 1.0),
    ("epsr", "permittivity_m3", "m^3", 1.0),
    _CHARGE_COLUMN,
)

WALL_COLUMNS = _columns(*_POINT_COLUMNS, _CHARGE_COLUMN)

_HEIGHT_COLUMNS = (
    ("c_salt (mM)", "concentration_M", "mM", 1e-3),
    ("z (nm)", "z_nm", "nm", 1.0),
)

PROFILE_COLUMNS = _columns(*_HEIGHT_COLUMNS, ("V (V)", "potential_V", "V", 1.0))

PROFILE_MAP_COLUMNS = _columns(
    *_HEIGHT_COLUMNS,
    ("V less 0.1 nm at the wall (V)", "potential_V", "V", 1.0),
    ("V to the wall (V)", "potential_to_wall_V", "V", 1.0),
)


def column_names(columns: Iterable[Column]) -> tuple[str, ...]:
    """Return the names that a file's header gives its columns."""
    return tuple(column.name for column in columns)


def read_index(folder: Path = FOLDER) -> ReferenceIndex:
    """Read a folder's index.

    Raises
    ------
    MissingFileError
        If the folder has none.
    InvalidValueError
        If it does not read, as where a column has no unit or no sign.
    """
    path = folder / INDEX_FILE
    if not path.is_file():
        raise MissingFileError(f"{path} is absent, so nothing says what the files beside it hold.")
    try:
        return ReferenceIndex.model_validate(load_yaml(path.read_text(encoding="utf-8")))
    except ValidationError as error:
        problems = [
            f"{'.'.join(str(part) for part in problem['loc'])}: {problem['msg']}"
            for problem in error.errors()
        ]
        message = f"The index is not valid: {listed(problems)}."
        raise InvalidValueError(message, file=str(path)) from error


def write_entries(folder: Path, entries: Iterable[ReferenceFile]) -> Path:
    """Set entries of a folder's index, each in the place of one of its name; return its path."""
    path = folder / INDEX_FILE
    held = {entry.name: entry for entry in read_index(folder).files} if path.is_file() else {}
    held |= {entry.name: entry for entry in entries}
    index = ReferenceIndex(schema=INDEX_SCHEMA, files=tuple(held[name] for name in sorted(held)))
    text = yaml.safe_dump(
        index.model_dump(mode="json", by_alias=True), sort_keys=False, width=100, allow_unicode=True
    )
    atomic_write_bytes(path, text.encode("utf-8"))
    return path


def _fields(line: str) -> list[str]:
    return [field.strip() for field in line.split(",")]


def _numeric(fields: Iterable[str]) -> bool:
    try:
        return all(isinstance(float(field), float) for field in fields)
    except ValueError:
        return False


def read_table(path: Path, columns: tuple[Column, ...]) -> dict[str, np.ndarray]:
    """Read a table by its columns, each quantity in our unit and sign.

    Its header is the first line that is no comment, or, where that is a row, the last comment.

    Raises
    ------
    InvalidValueError
        If the header is another, or a row has another number of fields.
    """
    import numpy as np

    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = [_fields(line) for line in lines if not line.startswith("%")]
    comments = [line for line in lines if line.startswith("%")]
    if rows and not _numeric(rows[0]):
        names = rows.pop(0)
    else:
        names = _fields(comments[-1].lstrip("% ")) if comments else []
    declared = column_names(columns)
    if tuple(names) != declared:
        raise InvalidValueError(
            f"The file's columns are {listed(names)}, and its index declares {listed(declared)}. "
            "A column read under another name gives another quantity's number.",
            file=str(path),
        )
    for row in rows:
        if len(row) != len(names):
            raise InvalidValueError(
                f"A row has {len(row)} fields under a header of {len(names)}.", file=str(path)
            )
    numbers = np.array([[float(field) for field in row] for row in rows], dtype=np.float64)
    return {
        column.quantity: column.sign * column.factor * numbers[:, place]
        for place, column in enumerate(columns)
    }


def read(name: str, folder: Path = FOLDER) -> Table:
    """Read a committed table, each quantity in our unit and sign.

    Raises
    ------
    UnknownNameError
        If the index names no such table.
    MissingFileError
        If the folder has no index, or not the file.
    InvalidValueError
        If the index does not read, the file is not the one that the index describes, or its
        header is another.
    """
    index = read_index(folder)
    found = [entry for entry in index.files if entry.name == name and entry.columns]
    if not found:
        tables = [entry.name for entry in index.files if entry.columns]
        raise UnknownNameError(f"The index has no table {name}. It has {listed(tables)}.")
    entry, path = found[0], folder / name
    if not path.is_file():
        raise MissingFileError(f"The index names {name}, which is not in {folder}.")
    digest = file_hash(path)
    if digest != entry.sha256:
        raise InvalidValueError(
            f"The file's SHA-256 is {digest}, and its index states {entry.sha256}, so this is not "
            "the file that the index describes. Restore the file.",
            file=str(path),
        )
    return Table(entry=entry, values=read_table(path, entry.columns))


Point = tuple[float, float]
"""A salt in M and a bias in V."""


def point(concentration_M: float, bias_V: float) -> Point:
    """Return the key of a point, a salt and a bias read to 10⁻⁹."""
    # The paper's biases carry rounding (-175.00000000000003 mV).
    return (round(concentration_M, 9), round(bias_V, 9))


def _by_point(table: Table, quantities: Iterable[str]) -> dict[Point, dict[str, float]]:
    values = table.values
    return {
        point(float(salt), float(bias)): {name: float(values[name][row]) for name in quantities}
        for row, (salt, bias) in enumerate(
            zip(values["concentration_M"], values["bias_V"], strict=True)
        )
    }


def read_published(
    folder: Path = FOLDER, name: str = PUBLISHED_FILE
) -> dict[Point, dict[str, float]]:
    """Return a model's published results by point, the full model's unless another is named.

    The rows at zero bias are left out: their conductance is undefined and their transport
    number a ratio of two round-off currents.
    """
    kept = ("current_A", "conductance_S", "eof_m3_s", "cation_current_A")
    published = {}
    for at, values in _by_point(read(name, folder), kept).items():
        if at[1] != 0.0:
            cation = values.pop("cation_current_A")
            published[at] = {**values, "transport_number": cation / values["current_A"]}
    return published


def read_measured(folder: Path = FOLDER) -> dict[Point, dict[str, float]]:
    """Return the measured currents and their standard deviations by point."""
    return _by_point(read(MEASURED_FILE, folder), ("measured_A", "sd_A"))
