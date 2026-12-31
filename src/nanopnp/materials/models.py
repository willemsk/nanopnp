"""The correction-model registry (FR-16, ADR-005, section 5.4.2)."""

from __future__ import annotations

import threading
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Literal, Protocol, TypeAlias

from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.paths import available_corrections, names_a_path, reads_a_file
from nanopnp.core.registry import Registry
from nanopnp.io.case import CORRECTION_PROPERTIES
from nanopnp.materials.corrections import (
    CorrectionDocument,
    FitBlock,
    PropertyBlock,
    load_corrections,
    species_block,
)
from nanopnp.materials.forms import NUMPY_OPS, MathOps, Numeric, get_form

PropertyKind: TypeAlias = Literal["diffusivity", "mobility", "viscosity", "density", "permittivity"]

SPECIES_PROPERTIES: frozenset[str] = frozenset({"diffusivity", "mobility"})


class CorrectionModel(Protocol):
    """One property's correction; immutable, carrying its provenance.

    A model may also declare ``use_wall``, a bool: whether ``evaluate`` reads the wall distance.
    It must equal the case's ``wall`` switch for the property, which the builder receives. A model
    without it is taken to read the distance, so the solver computes and passes it.
    """

    @property
    def name(self) -> str:
        """Registered name of the model."""

    @property
    def parameters(self) -> Mapping[str, float]:
        """Fit coefficients in force, flattened for reporting."""

    @property
    def provenance(self) -> Mapping[str, str]:
        """Where the coefficients came from."""

    def evaluate(
        self, c_avg_M: Numeric, wall_distance_nm: Numeric, ops: MathOps = NUMPY_OPS
    ) -> Numeric:
        """Return the dimensionless correction factor from the driver and the wall distance."""


@dataclass(frozen=True)
class NoCorrection:
    """The ``none`` model: the property keeps its reference value."""

    property_kind: PropertyKind
    species: str | None = None

    @property
    def name(self) -> str:
        """Registered name of the model."""
        return "none"

    @property
    def parameters(self) -> Mapping[str, float]:
        """Fit coefficients in force; none."""
        return {}

    @property
    def provenance(self) -> Mapping[str, str]:
        """Where the coefficients came from; nowhere, as there are none."""
        return {"model": "none", "note": "correction disabled; factor is identically 1"}

    def evaluate(
        self, c_avg_M: Numeric, wall_distance_nm: Numeric, ops: MathOps = NUMPY_OPS
    ) -> Numeric:
        """Return the factor 1 everywhere."""
        del c_avg_M, wall_distance_nm, ops
        return 1.0


@dataclass(frozen=True)
class FittedCorrection:
    """A correction read from a versioned parameter file."""

    name: str
    property_kind: PropertyKind
    species: str | None
    concentration_form: str | None
    concentration_params: Mapping[str, float]
    wall_form: str | None
    wall_params: Mapping[str, float]
    validity_M: tuple[float, float]
    use_concentration: bool = True
    use_wall: bool = True
    source: str = ""
    _extra_provenance: Mapping[str, str] = field(default_factory=dict)

    @property
    def parameters(self) -> Mapping[str, float]:
        """Fit coefficients in force, flattened for reporting."""
        flat: dict[str, float] = {}
        if self.use_concentration:
            flat.update({f"fc.{k}": v for k, v in self.concentration_params.items()})
        if self.use_wall:
            flat.update({f"fw.{k}": v for k, v in self.wall_params.items()})
        return flat

    @property
    def provenance(self) -> Mapping[str, str]:
        """Where the coefficients came from: the parameter file and its content hash."""
        # The form in force, not the one the file offers, or an ablated run reads as the full one.
        record = {
            "model": self.name,
            "property": self.property_kind,
            "source": self.source,
            "concentration_form": self._active_form(
                self.concentration_form, self.use_concentration
            ),
            "wall_form": self._active_form(self.wall_form, self.use_wall),
            "concentration_enabled": str(self.use_concentration).lower(),
            "wall_enabled": str(self.use_wall).lower(),
            "validity_M": f"{self.validity_M[0]:g}-{self.validity_M[1]:g}",
        }
        if self.species is not None:
            record["species"] = self.species
        record.update(self._extra_provenance)
        return record

    @staticmethod
    def _active_form(form: str | None, enabled: bool) -> str:
        return form if enabled and form is not None else "off"

    def evaluate(
        self, c_avg_M: Numeric, wall_distance_nm: Numeric, ops: MathOps = NUMPY_OPS
    ) -> Numeric:
        """Return the dimensionless correction factor from the fits."""
        factor: Numeric = 1.0
        if self.use_concentration and self.concentration_form is not None:
            # clamping the driver applies the cap and keeps sqrt away from negatives
            lower, upper = self.validity_M
            clamped = ops.clip(c_avg_M, lower, upper)
            factor = get_form(self.concentration_form)(self.concentration_params, clamped, ops)
        if self.use_wall and self.wall_form is not None:
            # a negative distance sample reverses D_i's sign (SPECIFICATION PHY-02); the
            # driver is floored, not the factor, which would be a degenerate operator
            floored = ops.clip(wall_distance_nm, 0.0, None)
            factor = factor * get_form(self.wall_form)(self.wall_params, floored, ops)
        return factor


ModelBuilder: TypeAlias = Callable[[PropertyKind, str | None, bool, bool], CorrectionModel]

CORRECTION_MODELS: Registry[ModelBuilder] = Registry(
    "correction model",
    door="correction_model",
    case_paths=tuple(f"electrolyte.corrections.{p}.model" for p in CORRECTION_PROPERTIES),
    first="none",
    found=available_corrections,
)
"""The correction models a case names, beside the shipped parameter files (FR-16)."""


_SHIPPED_LOCK = threading.RLock()


def _resolve(name: str, property_kind: PropertyKind) -> ModelBuilder:
    builder = CORRECTION_MODELS.find(name)
    if builder is not None:
        return builder
    if names_a_path(name):
        # A file read by path is read afresh, never held under its name for the process.
        return _file_backed_builder(name)
    if name in available_corrections():
        # Two threads resolving one file first would both register it, and the second be refused.
        with _SHIPPED_LOCK:
            builder = CORRECTION_MODELS.find(name)
            if builder is None:
                builder = _file_backed_builder(name)
                CORRECTION_MODELS.register(name, builder)
        return builder
    try:
        return CORRECTION_MODELS.get(name)
    except UnknownNameError as unknown:
        raise UnknownNameError(
            unknown.message, case_paths=(f"electrolyte.corrections.{property_kind}.model",)
        ) from None


def create(
    name: str,
    property_kind: PropertyKind,
    species: str | None = None,
    *,
    concentration: bool = True,
    wall: bool = True,
) -> CorrectionModel:
    """Build the model registered as ``name`` for one property.

    Parameters
    ----------
    name
        Registered model name; ``none`` disables the correction.
    species
        Ion name for ``diffusivity`` and ``mobility``; None otherwise.
    """
    if (species is not None) != (property_kind in SPECIES_PROPERTIES):
        expected = "an ion name" if property_kind in SPECIES_PROPERTIES else "no species"
        raise InvalidValueError(
            f"The property {property_kind!r} takes {expected}, and it got species={species!r}."
        )
    return _resolve(name, property_kind)(property_kind, species, concentration, wall)


def _build_none(
    property_kind: PropertyKind, species: str | None, concentration: bool, wall: bool
) -> CorrectionModel:
    del concentration, wall
    return NoCorrection(property_kind=property_kind, species=species)


def _document(model_name: str) -> CorrectionDocument:
    return load_corrections(model_name)


def validity_range(document: CorrectionDocument) -> tuple[float, float]:
    """Return a parameter file's concentration validity range, in mol/L, read from that file."""
    return document.concentration_validity_M


def applied_parts(model_name: str, property_kind: PropertyKind) -> frozenset[str]:
    """Return the parts ('concentration', 'wall') that a model applies to a property."""
    if model_name == "none":
        return frozenset()
    if not reads_a_file(model_name):
        # An installed package's model declares no parts, so it may apply either.
        return frozenset({"concentration", "wall"})
    document = _document(model_name)
    parts: set[str] = set()
    if property_kind in SPECIES_PROPERTIES:
        has_fc = any(
            (ion.diffusivity.fc if property_kind == "diffusivity" else ion.mobility.fc) is not None
            for ion in document.species.values()
        )
        if has_fc:
            parts.add("concentration")
        if document.ion_wall_function is not None:
            parts.add("wall")
    else:
        solvent = {
            "viscosity": document.solvent.viscosity,
            "density": document.solvent.density,
            "permittivity": document.solvent.permittivity,
        }
        node = solvent[property_kind]
        if node.fc is not None:
            parts.add("concentration")
        if node.fw is not None:
            parts.add("wall")
    return frozenset(parts)


def applies_part(model_name: str, property_kind: PropertyKind, part: str) -> bool:
    """Return whether ``model_name`` applies the given part for ``property_kind``."""
    return part in applied_parts(model_name, property_kind)


def applies_any(
    model_name: str, property_kind: PropertyKind, *, concentration: bool, wall: bool
) -> bool:
    """Return whether ``model_name`` applies one of the parts asked for to ``property_kind``."""
    asked = {name for name, on in (("concentration", concentration), ("wall", wall)) if on}
    return bool(asked) and bool(asked & applied_parts(model_name, property_kind))


def _property_node(
    document: CorrectionDocument, kind: PropertyKind, species: str | None, source: str
) -> PropertyBlock:
    if kind not in SPECIES_PROPERTIES:
        solvent: dict[str, PropertyBlock] = {
            "viscosity": document.solvent.viscosity,
            "density": document.solvent.density,
            "permittivity": document.solvent.permittivity,
        }
        return solvent[kind]
    ion = species_block(document, species, source)
    return ion.diffusivity if kind == "diffusivity" else ion.mobility


def _file_backed_builder(model_name: str) -> ModelBuilder:

    def build(
        property_kind: PropertyKind, species: str | None, concentration: bool, wall: bool
    ) -> CorrectionModel:
        document = _document(model_name)
        node = _property_node(document, property_kind, species, model_name)
        fc = node.fc
        # diffusivity and mobility share one ion wall function (PHY-11)
        if property_kind in SPECIES_PROPERTIES:
            fw: FitBlock | None = document.ion_wall_function
        else:
            fw = node.fw
        return FittedCorrection(
            name=model_name,
            property_kind=property_kind,
            species=species,
            concentration_form=None if fc is None else fc.form,
            concentration_params={} if fc is None else fc.coefficients,
            wall_form=None if fw is None else fw.form,
            wall_params={} if fw is None else fw.coefficients,
            validity_M=validity_range(document),
            use_concentration=concentration,
            use_wall=wall,
            source=document.name,
        )

    return build


CORRECTION_MODELS.register("none", _build_none)
