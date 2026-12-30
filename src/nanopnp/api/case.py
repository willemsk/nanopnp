"""The case document as a Python object: read, edited by copy, and built from presets."""

from __future__ import annotations

import copy
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from functools import cached_property
from pathlib import Path
from types import MappingProxyType
from typing import Any, Literal

import yaml
from pydantic import PrivateAttr

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.paths import names_a_path, store_root, structure_file
from nanopnp.io.case import (
    SCHEMA,
    CaseDocument,
    FieldValue,
    _model_of,
    dumps_case,
)
from nanopnp.io.case_paths import (
    UnknownCasePathError,
    _entry_annotation,
    case_json_schema,
    field_at,
    field_path,
    substitute,
    value_at,
)
from nanopnp.io.defaults import VALIDATED_DEFAULT_CASE
from nanopnp.io.models import Override, read_case_file, read_case_text, study_layer
from nanopnp.materials.corrections import CorrectionDocument, load_corrections
from nanopnp.mesh.defaults import (
    DEFAULT_CYLINDER_MEMBRANE_THICKNESS_NM,
    DEFAULT_CYLINDER_RESERVOIR_RADIUS_NM,
    DEFAULT_CYLINDER_WALL_H_NM,
    DEFAULT_MAXH_NM,
    DEFAULT_PORE_RADIUS_NM,
)
from nanopnp.pipeline.checks import check_document
from nanopnp.structure.orient import prepared_pore

__all__ = ["DEFAULT_OUTPUTS", "Case", "CaseSource", "case_schema", "field_at"]

DEFAULT_OUTPUTS: tuple[str, ...] = ("current", "transport_numbers", "eof_rate")

_ORIENT_KEYS = (
    "chains",
    "cis_end",
    "registration_residues",
    "centroid_z_nm",
    "keep_height",
    "axis",
)


@dataclass(frozen=True)
class CaseSource:
    """The text, file and base directory a run of a case records."""

    path: Path | None
    base: Path | None
    write: Callable[[], str] = field(repr=False, compare=False)
    """What gives the text of a case that keeps none."""

    @cached_property
    def text(self) -> str:
        """The case's text, written where it is first asked for: most ask for the folder alone."""
        return self.write()


class Case(CaseDocument):
    """A validated case file, edited by copy and run by a :class:`Session`.

    A ``Case`` holds the same blocks as the case file and refuses assignment: ``with_`` returns
    an edited copy. A field is named by its dotted case-file path (``boundary_conditions.bias_V``)
    or, where one field or block ends in the name, by that name alone (``bias_V``).
    """

    _path: Path | None = PrivateAttr(default=None)
    _text: str | None = PrivateAttr(default=None)
    _base: Path | None = PrivateAttr(default=None)

    @classmethod
    def load(cls, path: str | Path, *, base: str | Path | None = None) -> Case:
        """Read a case file; a relative path it names is read beside it.

        Parameters
        ----------
        base
            The directory to read relative paths against instead of the file's own.
        """
        given = Path(path)
        resolved = given.resolve()
        text = read_case_file(given)
        case = cls.loads(text, base=resolved.parent if base is None else base, source=str(given))
        case._path = resolved
        return case

    @property
    def source(self) -> CaseSource:
        """The text, file and base directory a run of this case records."""
        text = self._text
        return CaseSource(self._path, self._base, self.dumps if text is None else lambda: text)

    @classmethod
    def loads(cls, text: str, *, base: str | Path | None = None, source: str = "<string>") -> Case:
        """Read a case from its text.

        Parameters
        ----------
        base
            The directory a relative path of the case is read against; the working directory
            when ``None``.
        """
        case = check_document(
            read_case_text(text, base=base, source=source, model=cls), source=source
        )
        assert isinstance(case, cls)
        # A study is run as the one complete case it resolves to, so it keeps no text.
        case._text = text if case.models_record is None else None
        case._base = Path(base).resolve() if base is not None else None
        return case

    def dump(self, path: str | Path, *, study: bool = False) -> Path:
        """Write the case to ``path`` as YAML and return it; see :meth:`dumps`."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.dumps(study=study), encoding="utf-8")
        return target

    def dumps(self, *, study: bool = False, set_only: bool = False) -> str:
        """Return the case as YAML text, under the keys a case file writes.

        Parameters
        ----------
        study
            Write the study as it names its models: its own keys, its overrides and the model
            files by absolute path, instead of the one complete case it resolves to.
        set_only
            Leave out each value no file set, a default or an unset value, where ``study`` is
            not set.

        Raises
        ------
        InvalidValueError
            If ``study`` is set and the case names no model.
        """
        if not study:
            return dumps_case(self, set_only=set_only)
        record = self.models_record
        if record is None:
            raise InvalidValueError(
                f"The case {self.name!r} names no model, so it has no study form."
            )
        layer = study_layer(self, record)
        variables = self.variables_record
        if variables is not None:
            layer = variables.written(layer)
        ordered: dict[str, FieldValue] = {
            key: layer[key] for key in ("schema", "name", "models", "variables") if key in layer
        }
        ordered.update((key, value) for key, value in layer.items() if key not in ordered)
        return str(yaml.safe_dump(ordered, sort_keys=False))

    @property
    def overrides(self) -> Mapping[str, Override]:
        """The study's values over a named model: path to (model value, study value)."""
        record = self.models_record
        return MappingProxyType(dict(record.overrides) if record is not None else {})

    @property
    def variables(self) -> Mapping[str, Mapping[str, FieldValue]]:
        """The case's variables as written: name to ``{value|expression, unit}``."""
        record = self.variables_record
        found = {} if record is None else {n: v.written() for n, v in record.definitions.items()}
        return MappingProxyType(found)

    @property
    def expressions(self) -> Mapping[str, str]:
        """The expressions the case writes at its fields: dotted path to the text written."""
        record = self.variables_record
        return MappingProxyType(dict(record.expressions) if record is not None else {})

    def __getitem__(self, name: str) -> FieldValue:
        """Return the value of one field or block of the case."""
        return value_at(self, field_path(name))

    def with_(self, edits: Mapping[str, FieldValue] | None = None, /, **named: FieldValue) -> Case:
        """Return a copy with these fields set; CaseValidationError if one is refused.

        A value that is a block replaces the block whole. A mapping given for a block sets the
        leaves it names and creates the block if the case has none. The copy keeps no file of
        its own: a run of it records the case as text in memory.

        Parameters
        ----------
        edits
            Fields by dotted path or name, for a name that is not a Python identifier.
        """
        given = {**(edits or {}), **named}
        if len(given) != len(edits or {}) + len(named):
            repeated = ", ".join(sorted(set(edits or {}) & set(named)))
            raise InvalidValueError(f"{repeated} is given both in the mapping and by keyword.")
        assignments: dict[str, FieldValue] = {}
        for name, value in given.items():
            self._assign(field_path(name), value, assignments)
        edited = check_document(
            substitute(self, assignments, base=self._base), source=f"<{self.name} edited>"
        )
        assert isinstance(edited, Case)
        edited._base = self._base
        return edited

    def _absent(self, path: str) -> bool:
        try:
            return value_at(self, path) is None
        except UnknownCasePathError:
            return True

    def _assign(self, path: str, value: FieldValue, found: dict[str, FieldValue]) -> None:
        parts = path.split(".")
        for depth in range(1, len(parts)):
            prefix = ".".join(parts[:depth])
            if self._absent(prefix):
                nested = value
                for part in reversed(parts[depth:]):
                    nested = {part: nested}
                found[prefix] = _merged(found.get(prefix), nested)
                return
        reference = field_at(path)
        is_block = _entry_annotation(reference.annotation) is None and (
            _model_of(reference.annotation) is not None
        )
        if not (is_block and isinstance(value, Mapping)):
            found[path] = value
        elif self._absent(path):
            found[path] = _merged(found.get(path), dict(value))
        else:
            for key, item in value.items():
                self._assign(f"{path}.{key}", item, found)

    @classmethod
    def cylinder(  # noqa: PLR0913
        cls,
        *,
        concentration_M: float,
        bias_V: float,
        pore_radius_nm: float = DEFAULT_PORE_RADIUS_NM,
        membrane_thickness_nm: float = DEFAULT_CYLINDER_MEMBRANE_THICKNESS_NM,
        reservoir_radius_nm: float = DEFAULT_CYLINDER_RESERVOIR_RADIUS_NM,
        charge: str | Path | None = None,
        parameters: str = "willems2020_nacl",
        wall_charge_C_m2: float = 0.0,
        maxh_nm: float = DEFAULT_MAXH_NM,
        wall_h_nm: float | Literal["auto"] = DEFAULT_CYLINDER_WALL_H_NM,
        outputs: Sequence[str] = DEFAULT_OUTPUTS,
        name: str = "cylinder",
    ) -> Case:
        """Build a case of a cylindrical pore on the validated ePNP-NS model.

        Parameters
        ----------
        charge
            A field document (``field1``) of the fixed charge; an uncharged pore when ``None``.
        parameters
            The correction parameter file every correction and the membrane permittivity are
            read from.
        wall_charge_C_m2
            The surface charge of the pore wall.
        maxh_nm, wall_h_nm
            The element sizes of the mesh stage 6 makes; ``"auto"`` sizes the wall layer by the
            Debye length.
        """
        boundary: dict[str, Any] = {"bias_V": bias_V, "ground": "cis"}
        if wall_charge_C_m2:
            boundary["wall_charge_C_m2"] = wall_charge_C_m2
        inputs: dict[str, Any] = {}
        if charge is not None:
            inputs["charge"] = {"path": str(Path(charge).resolve()), "format": "field1"}
        corrections = load_corrections(parameters)
        document = {
            "schema": SCHEMA,
            "name": name,
            "inputs": inputs,
            "geometry": {
                "pore": {"shape": "cylinder", "radius_nm": pore_radius_nm},
                "membrane": {"thickness_nm": membrane_thickness_nm},
                "reservoir": {"radius_nm": reservoir_radius_nm},
            },
            "electrolyte": _electrolyte(parameters, concentration_M, corrections),
            "boundary_conditions": boundary,
            "physics": {
                "model": VALIDATED_DEFAULT_CASE.physics.model,
                "solid_permittivities": {"membrane": corrections.dielectrics.membrane},
            },
            "numerics": {"mesh": {"maxh_nm": maxh_nm, "wall_h_nm": wall_h_nm}},
            "outputs": list(outputs),
        }
        return _built(cls, document, name)

    @classmethod
    def from_structure(  # noqa: PLR0913
        cls,
        source: str | Path,
        *,
        point_group: str,
        concentration_M: float,
        bias_V: float,
        orient: Mapping[str, Any] | None = None,
        structures: str | Path | None = None,
        chains: str = "all",
        parameters: str = "willems2020_nacl",
        size_scale: float = 1.0,
        outputs: Sequence[str] = DEFAULT_OUTPUTS,
        name: str | None = None,
    ) -> Case:
        """Build a case of a structure's pore, charged from it, on the validated ePNP-NS model.

        Parameters
        ----------
        source
            A PDB or mmCIF file whose pore axis is z, or the name of a shipped structure.
        point_group
            The pore's symmetry, ``C<n>``.
        orient
            Keywords of ``orient_pore`` (``chains``, ``cis_end``, ``registration_residues``,
            ``centroid_z_nm``, ``keep_height``, ``axis``): the structure is oriented first, into
            ``structures``, and the case reads the oriented file.
        chains
            The chains the case reads, as the file it reads names them: an oriented file names
            each of its chains by one character.
        structures
            Where an oriented file is written; the store's ``structures`` directory when ``None``.
        parameters
            The correction parameter file every correction and both solid permittivities are
            read from.
        size_scale
            ``numerics.mesh.size_scale``: below 1 refines every element size.
        """
        unknown = sorted(set(orient or {}) - set(_ORIENT_KEYS))
        if unknown:
            raise InvalidValueError(
                f"The keywords of orient name {', '.join(unknown)}, which orient_pore does not "
                f"take. It takes {', '.join(_ORIENT_KEYS)}."
            )
        origin = Path(source)
        path = (origin if origin.is_file() else structure_file(str(source))).resolve()
        if orient is not None:
            path = prepared_pore(
                path,
                directory=Path(structures) if structures else store_root() / "structures",
                **orient,
            )
        label = name if name is not None else path.name.split(".")[0]
        corrections = load_corrections(parameters)
        dielectrics = corrections.dielectrics
        document = {
            "schema": SCHEMA,
            "name": label,
            "structure": {
                "source": {"path": str(path.resolve()), "chains": chains},
                "symmetry": {"point_group": point_group},
            },
            # The defaults, held as a block so that an edit can reach them (with_).
            "geometry": {},
            "charge": {},
            "electrolyte": _electrolyte(parameters, concentration_M, corrections),
            "boundary_conditions": {"bias_V": bias_V, "ground": "cis"},
            "physics": {
                "model": VALIDATED_DEFAULT_CASE.physics.model,
                "solid_permittivities": {
                    "protein": dielectrics.protein,
                    "membrane": dielectrics.membrane,
                },
            },
            "numerics": {"mesh": {"size_scale": size_scale}},
            "outputs": list(outputs),
        }
        return _built(cls, document, label)


def case_schema() -> dict[str, Any]:
    """Return the case's JSON Schema, its choices including what installed packages register."""
    from nanopnp.physics.steric import STERIC_MODELS
    from nanopnp.post.outputs import OUTPUTS

    # The export shares some of its nodes between calls, so a change to one would reach the next.
    schema = copy.deepcopy(case_json_schema())
    schema["$defs"]["Steric"]["properties"]["model"]["enum"] = list(STERIC_MODELS.options())
    schema["properties"]["outputs"]["items"]["enum"] = list(OUTPUTS.names())
    return schema


def _merged(first: FieldValue, second: FieldValue) -> FieldValue:
    if isinstance(first, dict) and isinstance(second, dict):
        merged = dict(first)
        for key, value in second.items():
            merged[key] = _merged(merged.get(key), value) if key in merged else value
        return merged
    return second


def _electrolyte(
    parameters: str, concentration_M: float, corrections: CorrectionDocument
) -> dict[str, Any]:
    # As the factory treats charge and source: resolved here, where the caller's working
    # directory is the one the name was written against, so the case runs from any folder.
    parameters = str(Path(parameters).resolve()) if names_a_path(parameters) else parameters
    validated = VALIDATED_DEFAULT_CASE.electrolyte
    # The validated model: each correction fitted in the validated file is read from this one.
    choices = validated.corrections.model_dump(by_alias=True, mode="json")
    for choice in choices.values():
        if choice["model"] == validated.parameters:
            choice["model"] = parameters
    return {
        "species": [{"name": key, "z": species.z} for key, species in corrections.species.items()],
        "concentration_M": concentration_M,
        "temperature_K": corrections.temperature_K,
        "parameters": parameters,
        "corrections": choices,
    }


def _built(cls: type[Case], document: dict[str, Any], name: str) -> Case:
    return cls.loads(json.dumps(document), source=f"<case {name!r}>")
