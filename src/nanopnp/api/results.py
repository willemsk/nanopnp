"""A finished run read from its folder: its record, its fields and the definitions over them."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, TypeGuard

from nanopnp.core.errors import InvalidValueError, MissingFileError, NanopnpError, UnknownNameError
from nanopnp.core.hashing import decode_floats
from nanopnp.core.quantities import BY_ION, in_order
from nanopnp.io.case import SCHEMA, CaseValidationError, EarlierSchemaError
from nanopnp.io.earlier import solved_earlier
from nanopnp.io.manifest import CASE_FILENAME, GROUPS, MANIFEST_FILENAME, ManifestHashError, read
from nanopnp.io.runs import RunRecord, held_record, read_record
from nanopnp.io.variables import Variable
from nanopnp.physics.registry import declaration
from nanopnp.pipeline.case import loads_case
from nanopnp.pipeline.run import read_run
from nanopnp.post.definitions import Definitions, for_fields
from nanopnp.post.export import (
    OMEGA_STEM,
    current_density_name,
    read_export_metadata,
    wall_current_shares,
)
from nanopnp.post.fields import FIELDS_FILENAME, SolutionFields, read_solution_fields

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.hashing import Canonicalisable
    from nanopnp.io.case import CaseDocument
    from nanopnp.io.store import Store
    from nanopnp.pipeline.run import RecordedRun
    from nanopnp.plot.data import MeshElements
    from nanopnp.post.sections import SectionCurrents

__all__ = [
    "QuantityDifference",
    "QuantityRow",
    "RunComparison",
    "RunData",
    "compare_runs",
    "differences",
    "manifest_differences",
    "quantity_differences",
]


def _is_number(value: object) -> TypeGuard[int | float]:
    # A switch such as `routes_checked` is a bool, which Python counts as an int.
    return isinstance(value, int | float) and not isinstance(value, bool)


def _densities_held(fields: SolutionFields) -> bool:
    # The rule `fields_of` writes by: a density for each of the model's species and their currents
    # into the wall, where the model declares transport. A model no longer installed is read as
    # written: nothing could rewrite it.
    try:
        transport = declaration(fields.model).transport
    except UnknownNameError:
        return True
    held = fields.fluid[2]
    return not transport or (
        fields.wall_current_A is not None
        and all(
            current_density_name(concentration_key.removeprefix("c_").removesuffix("_mol_m3"))
            in held
            for concentration_key in fields.bulk_mol_m3
        )
    )


def _exported_wall_currents(folder: Path) -> dict[str, float] | None:
    for suffix in (".h5", ".json"):
        path = folder / f"{OMEGA_STEM}{suffix}"
        if path.is_file():
            return read_export_metadata(path).wall_current_A
    raise MissingFileError(f"{folder} holds no export of a run's fields.", file=str(folder))


@dataclass(frozen=True)
class RunData:
    """One finished run's folder, read through its record.

    Parameters
    ----------
    directory
        The run's folder.
    record
        Its run record.
    """

    directory: Path
    record: RunRecord

    @classmethod
    def open(cls, directory: str | Path) -> RunData:
        """Read the run of ``directory``.

        Raises
        ------
        MissingFileError
            The directory holds no run record.
        RunRecordError
            The record is not one this version reads.
        """
        return cls(Path(directory), read_record(directory))

    @classmethod
    def held(cls, directory: str | Path) -> RunData | None:
        """Read the run of ``directory``; None where it holds no record this version reads."""
        record = held_record(directory)
        return None if record is None else cls(Path(directory), record)

    def fields(self, *, write: bool = False) -> SolutionFields | None:
        """Return the run's fields from its fields file; None while no current file is written.

        A file of another solve than the record names, one its reader refuses, and one that holds
        a species' concentration and not its current density, or no currents into the wall, read
        as not written.

        Parameters
        ----------
        write
            Write the fields file first where it reads as not written.
        """
        fields = self._written()
        if fields is None and write:
            self.write_fields()
            fields = self._written()
        return fields

    def _written(self) -> SolutionFields | None:
        try:
            fields, solve = read_solution_fields(self.directory / FIELDS_FILENAME)
        except (OSError, InvalidValueError, ValueError, KeyError):
            return None
        named = self.record.artefacts.get("solve")
        if named is None or solve != named.hash:
            return None
        return fields if _densities_held(fields) else None

    def write_fields(self, *, store: Store | None = None) -> Path:
        """Write the run's fields file from its solved state; return its path.

        Parameters
        ----------
        store
            Artefact store overriding the one the run record names.
        """
        from nanopnp.pipeline.run import write_fields

        return write_fields(self.directory, store=store)

    def section_currents(
        self,
        z_nm: Sequence[float] | None = None,
        *,
        by_term: bool = False,
        store: Store | None = None,
    ) -> SectionCurrents:
        """Return the current through sections between the membrane's faces.

        Parameters
        ----------
        z_nm
            The sections' heights, each strictly between the faces; None takes nine evenly
            inside them.
        by_term
            Whether to give the current of each term of each species' flux too.
        store
            Artefact store overriding the one the run record names.

        Raises
        ------
        UnknownNameError
            The store no longer holds the run's solve, or the run holds no resolved case.
        InvalidValueError
            A section at or beyond a face, or a model that solves no transport.
        """
        from nanopnp.pipeline.run import open_run

        return open_run(self.directory, store=store).section_currents(z_nm, by_term=by_term)

    def mesh(self, *, store: Store | None = None) -> MeshElements | None:
        """Return the mesh the run solved on, each element's material named; None where unheld.

        Parameters
        ----------
        store
            Artefact store overriding the one the run record names.
        """
        from nanopnp.mesh.ingest import deployed_mesh
        from nanopnp.pipeline.run import open_run
        from nanopnp.plot.data import mesh_elements

        try:
            opened = open_run(self.directory, store=store)
            if opened.resolved is None:
                return None
            ingested = deployed_mesh(opened.resolved, opened.artefacts.get("mesh"), solved=True)
        except NanopnpError:
            # A mesh file gone, or one no longer read, leaves the run's mesh unheld.
            return None
        return mesh_elements(ingested.data, ingested.quality)

    def export(
        self, directory: str | Path | None = None, *, store: Store | None = None
    ) -> tuple[Path, ...]:
        """Export the run's solved fields, its case file and its own correction files.

        Returns the files written.

        Parameters
        ----------
        directory
            The folder written into; the run's ``export`` folder where None.
        store
            Artefact store overriding the one the run record names.
        """
        from nanopnp.pipeline.run import export_run

        return export_run(self.directory, directory, store=store)

    def wall_current_shares(self, *, export: str | Path | None = None) -> dict[str, float]:
        """Return each species' current into the pore's wall over the size of its recorded current.

        The model holds that current at zero, so the share measures the run's current density at
        the wall. Empty where the mesh names no wall, or the run recorded no current.

        Parameters
        ----------
        export
            A folder this run's export was written to, read in place of the fields file.

        Raises
        ------
        MissingFileError
            The run's fields file is not written, or the export folder holds no export.
        InvalidValueError
            The export folder's metadata are not an export of this version's schema.
        """
        if export is None:
            fields = self.fields()
            if fields is None:
                raise MissingFileError(
                    f"{self.directory} holds no fields file of its solve. Write it first with "
                    "RunData.write_fields()."
                )
            wall = fields.wall_current_A
        else:
            wall = _exported_wall_currents(Path(export))
        currents = self.record.quantities.get("currents_A")
        if wall is None or not isinstance(currents, Mapping):
            return {}
        return wall_current_shares(wall, currents)

    def valences(self) -> dict[str, int]:
        """Return each species' charge number by its name, from the run's case.

        Raises
        ------
        MissingFileError
            The run's folder holds no case file.
        CaseValidationError
            The case file is not one this version reads.
        """
        return {species.name: species.z for species in self._case().electrolyte.species}

    def names(self) -> dict[str, str]:
        """Return the run's ``physics.names``: each field's library name mapped to the model's.

        Raises
        ------
        MissingFileError
            The run's folder holds no case file.
        CaseValidationError
            The case file is not one this version reads.
        """
        return dict(self._case().physics.names)

    def _case(self) -> CaseDocument:
        path = self._held_file(CASE_FILENAME)
        try:
            return loads_case(path.read_text(encoding="utf-8"), source=str(path))
        except EarlierSchemaError as error:
            said = solved_earlier(error.declared, SCHEMA)
            raise CaseValidationError(said, file=str(path)) from None

    def variables(self) -> dict[str, Variable]:
        """Return the study's variables at the values and in the units the run recorded.

        Raises
        ------
        MissingFileError
            The run's folder holds no manifest.
        InvalidValueError
            The manifest is no JSON, or records a variable without a number and a unit.
        """
        path = self._held_file(MANIFEST_FILENAME)
        try:
            manifest = read(path)
        except ValueError:
            raise InvalidValueError("The manifest is not JSON.", file=str(path)) from None
        inputs = manifest.get("inputs")
        held = inputs.get("variables") if isinstance(inputs, Mapping) else None
        definitions = held.get("definitions") if isinstance(held, Mapping) else None
        if not isinstance(definitions, Mapping):
            return {}
        found: dict[str, Variable] = {}
        for name, entry in definitions.items():
            value = entry.get("value") if isinstance(entry, Mapping) else None
            unit = entry.get("unit") if isinstance(entry, Mapping) else None
            if (
                isinstance(value, bool)
                or not isinstance(value, int | float)
                or not math.isfinite(value)
                or not isinstance(unit, str)
            ):
                raise InvalidValueError(
                    f"The variable {name!r} is recorded without a finite number and a unit.",
                    file=str(path),
                )
            found[name] = Variable(value=float(value), unit=unit)
        return found

    def _held_file(self, name: str) -> Path:
        path = self.directory / name
        if not path.is_file():
            raise MissingFileError(f"The run's folder holds no {name}.", file=str(path))
        return path

    def _numbers(self) -> dict[str, float]:
        return {
            key: float(value)
            for key, value in self.record.quantities.items()
            if _is_number(value) and math.isfinite(value)
        }

    def definitions(
        self,
        entries: Mapping[str, Variable] | None = None,
        *,
        names: Mapping[str, str] | None = None,
    ) -> Definitions:
        """Return ``entries`` and the library checked over the run's fields, numbers and variables.

        Each field is read by the name ``names`` gives it, the run's own ``physics.names`` where
        ``names`` is None: another run's table reads this run in that run's names.

        Raises
        ------
        MissingFileError
            The run's fields file is not written, or its case or manifest is missing.
        CaseValidationError
            The run's case file is not one this version reads.
        InvalidValueError
            What ``variables`` refuses.
        DefinitionError
            What ``post.definitions.for_fields`` refuses.
        """
        fields = self.fields()
        if fields is None:
            raise MissingFileError(
                f"{self.directory} holds no fields file of its solve. Write it first with "
                "RunData.write_fields()."
            )
        return for_fields(
            fields,
            entries,
            valences=self.valences(),
            numbers=self._numbers(),
            variables=self.variables(),
            names=self.names() if names is None else names,
        )


def _flat(value: object, path: str, into: dict[str, object], *, split_lists: bool = False) -> None:
    inner: dict[object, object] = {}
    if isinstance(value, Mapping):
        inner = dict(value)
    elif split_lists and isinstance(value, list | tuple):
        inner = dict(enumerate(value))
    for key, each in inner.items():
        _flat(each, f"{path}.{key}" if path else str(key), into, split_lists=split_lists)
    if not inner:
        into[path] = value


def differences(first: RunData, second: RunData) -> tuple[tuple[str, object, object], ...]:
    """Return ``(path, first's, second's)`` for each path at which two runs' cases differ, sorted.

    Each case is the one its run's folder records, as the run read it; a path one case holds and
    the other does not gives None for the other. A list is one value.

    Raises
    ------
    MissingFileError
        A run's folder holds no case file.
    CaseValidationError
        A case file is not one this version reads.
    """
    return _differing(
        first._case().model_dump(mode="json", by_alias=True),
        second._case().model_dump(mode="json", by_alias=True),
    )


def manifest_differences(first: RunData, second: RunData) -> tuple[tuple[str, object, object], ...]:
    """Return ``(path, first's, second's)`` for each path at which two manifests differ, sorted.

    A path starts with its group of the manifest; the time, the hash and the recorded case are in
    none. A path one manifest holds and the other does not gives None for the other. A list is one
    value.

    Raises
    ------
    MissingFileError
        A run's folder holds no manifest.
    ManifestHashError
        A manifest does not read.
    """
    return _differing(_manifest_groups(first), _manifest_groups(second))


def _manifest_groups(run: RunData) -> dict[str, object]:
    path = run.directory / MANIFEST_FILENAME
    if not path.is_file():
        raise MissingFileError(f"{run.directory} holds no manifest.", file=str(path))
    try:
        document = decode_floats(read(path))
    except ValueError as error:
        raise ManifestHashError(f"{path} is not a run's manifest: {error}.") from None
    if not isinstance(document, dict):
        raise ManifestHashError(f"{path} is not a run's manifest. It holds no groups.")
    return {group: document[group] for group in GROUPS if group in document}


def _differing(
    first: Mapping[str, object], second: Mapping[str, object], *, split_lists: bool = False
) -> tuple[tuple[str, object, object], ...]:
    one: dict[str, object] = {}
    two: dict[str, object] = {}
    _flat(first, "", one, split_lists=split_lists)
    _flat(second, "", two, split_lists=split_lists)
    return tuple(
        (path, one.get(path), two.get(path))
        for path in sorted(one.keys() | two.keys())
        if one.get(path) != two.get(path)
    )


@dataclass(frozen=True)
class QuantityDifference:
    """One recorded number of two runs, their difference ``second - first`` and its share.

    Parameters
    ----------
    key
        The record's key, an ion's number as ``currents_A.<ion>``.
    share
        The difference over ``|first|``; None where ``first`` is zero.
    """

    key: str
    first: float
    second: float
    difference: float
    share: float | None


@dataclass(frozen=True)
class QuantityRow:
    """One quantity of either of two runs, as each records it.

    Parameters
    ----------
    key
        The record's key, one inside a mapping as ``<key>.<inner key>``.
    first, second
        Each run's value as recorded; None where the run lacks the key.
    difference
        ``second - first``; None where either is no number.
    share
        The difference over ``|first|``; None where there is none or ``first`` is zero.
    """

    key: str
    first: object
    second: object
    difference: float | None
    share: float | None


def _quantity_rows(
    first: Mapping[str, object], second: Mapping[str, object]
) -> tuple[QuantityRow, ...]:
    # The first record's keys in its order, then those the second alone holds in its own.
    one: dict[str, object] = {}
    two: dict[str, object] = {}
    _flat(first, "", one)
    _flat(second, "", two)
    rows: list[QuantityRow] = []
    for key in in_order(one | two):
        a, b = one.get(key), two.get(key)
        difference = share = None
        if _is_number(a) and _is_number(b):
            difference = float(b) - float(a)
            share = None if a == 0 else difference / abs(float(a))
        rows.append(QuantityRow(key=key, first=a, second=b, difference=difference, share=share))
    return tuple(rows)


def quantity_differences(first: RunData, second: RunData) -> tuple[QuantityDifference, ...]:
    """Return each number both runs record, and each ion's of :data:`BY_ION`, as the two differ.

    The order is the first run's record's, by :func:`~nanopnp.core.quantities.in_order`; a
    key one run lacks, or holds as no finite number, is left out. These are the rows of
    :func:`compare_runs` that hold two such numbers, read from the two records alone.
    """
    found: list[QuantityDifference] = []
    for row in _quantity_rows(first.record.quantities, second.record.quantities):
        a, b = row.first, row.second
        if (
            ("." not in row.key or row.key.partition(".")[0] in BY_ION)
            and (_is_number(a) and math.isfinite(a))
            and (_is_number(b) and math.isfinite(b))
            and row.difference is not None
        ):
            found.append(
                QuantityDifference(
                    key=row.key,
                    first=float(a),
                    second=float(b),
                    difference=row.difference,
                    share=row.share,
                )
            )
    return tuple(found)


@dataclass(frozen=True)
class RunComparison:
    """Two runs compared: what their cases differ in, each one's deviations, their quantities.

    Parameters
    ----------
    case
        ``(path, first's, second's)`` for each path at which the two cases differ, sorted; None
        for a case that lacks the path.
    deviations
        Each run's deviations from the validated defaults as its manifest records them, the
        switches and then those a package contributed.
    quantities
        A row for each quantity of either run, in the first record's order and then the second's, by
        :func:`~nanopnp.core.quantities.in_order`.
    """

    case: tuple[tuple[str, object, object], ...]
    deviations: tuple[
        tuple[Mapping[str, Canonicalisable], ...], tuple[Mapping[str, Canonicalisable], ...]
    ]
    quantities: tuple[QuantityRow, ...]


def compare_runs(first: RunData, second: RunData, *, split_lists: bool = False) -> RunComparison:
    """Return two runs compared, each read again from its folder and checked as a run is opened.

    An input that a moved project's run names is given where the project holds it now.

    Parameters
    ----------
    split_lists
        Compare a list of a case item by item, each at ``<path>.<index>``, and not as one value.

    Raises
    ------
    MissingFileError
        A run's folder lacks its record, its manifest or its case.
    RunRecordError
        A record is not one this version reads.
    ManifestHashError
        A run's files do not belong together, or one was edited after the run.
    CaseValidationError
        A run's case is of an earlier release.
    """
    one, two = read_run(first.directory), read_run(second.directory)
    return RunComparison(
        case=_differing(
            one.document.model_dump(mode="json", by_alias=True),
            two.document.model_dump(mode="json", by_alias=True),
            split_lists=split_lists,
        ),
        deviations=(_deviations(one), _deviations(two)),
        quantities=_quantity_rows(one.quantities, two.quantities),
    )


def _deviations(run: RecordedRun) -> tuple[Mapping[str, Canonicalisable], ...]:
    block = run.manifest.document()["deviations"]
    return (*block["switches"], *block["contributed"])
