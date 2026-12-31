"""The options a case path takes from its registry, and the registered names a case gives."""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from nanopnp.charge.fields import CHARGE_FORMS
from nanopnp.core.errors import listed
from nanopnp.core.paths import available_corrections
from nanopnp.core.registry import Registry
from nanopnp.geometry.shapes import PORE_SHAPES
from nanopnp.io.case import CaseDocument, CaseValidationError, case_refusal
from nanopnp.io.case_paths import _literal_options, field_at, value_at
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.materials.models import CORRECTION_MODELS
from nanopnp.mesh.meshers import MESHERS
from nanopnp.numerics.linear import SOLVERS, rejection
from nanopnp.physics.registry import MODELS, TERMS, declaration
from nanopnp.physics.stabilisation import STABILISATIONS, inf_sup_problem
from nanopnp.physics.steric import STERIC_MODELS
from nanopnp.pipeline.checks.unknowns import case_unknowns
from nanopnp.post.outputs import OUTPUTS

REGISTRIES: tuple[Registry[Any], ...] = (
    MODELS,
    TERMS,
    MESHERS,
    STABILISATIONS,
    SOLVERS,
    STERIC_MODELS,
    CORRECTION_MODELS,
    OUTPUTS,
    PORE_SHAPES,
    CHARGE_FORMS,
)
"""Every registry a case names an entry of, each with its case paths and its door."""


def registry_options(path: str) -> tuple[str, ...] | None:
    """Return the values an installed registry admits at a dotted path, or None."""
    if path == "electrolyte.parameters":
        return available_corrections()
    for registry in REGISTRIES:
        if path in registry.case_paths:
            return registry.options()
    return None


def selected_values(document: CaseDocument, registry: Registry[Any]) -> list[tuple[str, str]]:
    """Return each path of ``registry`` with the value the case gives there, a list's one by one."""
    found: list[tuple[str, str]] = []
    for path in registry.case_paths:
        if not _block_present(document, path):
            continue
        value = value_at(document, path)
        if value is None:
            # An optional key left unset names no entry.
            continue
        found += [(path, str(each)) for each in (value if isinstance(value, list) else [value])]
    return found


def _block_present(document: CaseDocument, path: str) -> bool:
    # An optional block the case omits names no entry, so a path under it selects nothing.
    parts = path.split(".")
    return all(
        value_at(document, ".".join(parts[:depth])) is not None for depth in range(1, len(parts))
    )


def registered_terms() -> dict[str, tuple[tuple[str, str, str], ...]]:
    """Return each registered model's terms as name, clause and analytic case, empty where none."""
    return {
        model: tuple(
            (term.name, term.clause, term.verified_by) for term in declaration(model).kernel_terms
        )
        for model in MODELS.names()
    }


def check_document(document: CaseDocument, *, source: str | None = None) -> CaseDocument:
    """Check a schema-valid document against the registries and element orders."""
    problems: list[str] = []
    paths: list[str] = []
    for registry in REGISTRIES:
        if registry is CORRECTION_MODELS:
            # The schema checks a correction model's name against the installed files.
            continue
        options = registry.options()
        for path, value in selected_values(document, registry):
            if value in options:
                continue
            if path not in paths:
                paths.append(path)
            reason = rejection(value) if registry is SOLVERS else None
            problems.append(
                f"{path} {value!r} is not usable: {reason.rstrip('.')}."
                if reason is not None
                else _no_option(document, path, value, registry)
            )
    if problems:
        # Rendered as the schema renders a document-level refusal, which is how
        # these read when ``CaseDocument`` asked the registries itself: a caller
        # matching the text, or reading ``errors``, sees no difference.
        error = ValidationError.from_exception_data(
            title=CaseDocument.__name__,
            line_errors=[
                {
                    "type": "value_error",
                    "loc": (),
                    "input": document.model_dump(by_alias=True, mode="json"),
                    "ctx": {"error": ValueError(" ".join(problems))},
                }
            ],
        )
        name = source if source is not None else f"<{document.name}>"
        refusal = case_refusal(name, error)
        refusal.case_paths = tuple(paths)
        raise refusal
    element_orders(document)
    return document


def _no_option(document: CaseDocument, path: str, value: str, registry: Registry[Any]) -> str:
    verb = "names" if isinstance(value_at(document, path), list) else "is"
    # Without quotation marks, an empty value or one with a space would read as the sentence's own.
    shown = f"“{value}”" if not value or " " in value else value
    article = "an" if registry.noun[0] in "aeiou" else "a"
    return (
        f"{path} {verb} {shown}, which is not {article} {registry.noun}. "
        f"Use {listed(registry.options(), 'or')}."
    )


def element_orders(document: CaseDocument) -> tuple[int, int, int]:
    """Return the field, velocity and pressure orders, refusing a pair no solve can use."""
    elements = document.numerics.elements
    solved = case_unknowns(document)
    order = _order(solved.phi, "phi")
    concentration_order = _order(solved.c, "c")
    if concentration_order != order:
        raise CaseValidationError(
            f"numerics.elements.c is {solved.c!r} and numerics.elements.phi is "
            f"{solved.phi!r}. This release uses one order for phi and c_i, because the "
            "log branch and the steric term both assume it. Set the two to the "
            "same order.",
            case_paths=("numerics.elements.c", "numerics.elements.phi"),
            rule=("NUM-02", "PHY-05"),
        )
    # ``u`` is not folded into that equality. The mode `willems2020` of section
    # 6.4 runs phi and c at P2 with u and p at P1, so the velocity order is a third
    # order rather than a restatement of the first.
    velocity_order = _order(elements.u, "u")
    pressure_order = _order(elements.p, "p")
    model_name = document.physics.model
    model_unread = declaration(model_name).unread if model_name in MODELS.names() else frozenset()
    if "numerics.elements.u" not in model_unread and document.physics.flow:
        problem = inf_sup_problem(
            velocity_order=velocity_order,
            pressure_order=pressure_order,
            stabilisation=document.numerics.stabilisation,
        )
        if problem is not None:
            raise CaseValidationError(
                f"numerics.elements.u is {elements.u!r} and numerics.elements.p is "
                f"{elements.p!r}: {problem}",
                case_paths=("numerics.elements.u", "numerics.elements.p"),
            )
    return order, velocity_order, pressure_order


def options_at(path: str) -> tuple[str, ...] | None:
    """Return the values a case document is accepted with at path, or None if not enumerable."""
    if path.startswith("numerics.elements."):
        return ELEMENT_LABELS
    reference = field_at(path)
    literal = _literal_options(reference.annotation)
    registered = registry_options(path)
    if literal is None:
        return registered
    if registered is None:
        return literal
    admitted = set(registered)
    return tuple(value for value in literal if value in admitted)


_ORDERS: dict[str, int] = {"P1": 1, "P2": 2, "P3": 3}

ELEMENT_LABELS: tuple[str, ...] = tuple(_ORDERS)
"""The element labels ``numerics.elements`` accepts, lowest order first."""


def _order(label: str, field: str) -> int:
    try:
        return _ORDERS[label]
    except KeyError:
        raise CaseValidationError(
            f"numerics.elements.{field} {label!r} is not an element label. "
            f"Use one of: {', '.join(sorted(_ORDERS))}.",
            case_paths=(f"numerics.elements.{field}",),
        ) from None


def check_species(document: CaseDocument, electrolyte: Electrolyte) -> None:
    """Check species, steric diameters and temperature against the parameter file."""
    problems: list[str] = []
    paths: list[str] = []
    temperature_K = document.electrolyte.temperature_K
    if temperature_K != electrolyte.temperature_K:
        paths.append("electrolyte.temperature_K")
        problems.append(
            f"electrolyte.temperature_K is {temperature_K} K, but "
            f"{document.electrolyte.parameters!r} is fitted at {electrolyte.temperature_K} K. "
            "The solve takes every material property and V_T from the file. Set temperature_K: "
            f"{electrolyte.temperature_K}. Or supply a parameter file that is fitted at the "
            "temperature that you want."
        )
    for index, species in enumerate(document.electrolyte.species):
        valence = electrolyte.ion(species.name).valence
        if valence != species.z:
            paths.append(f"electrolyte.species.{index}.z")
            problems.append(
                f"electrolyte.species[{index}].z is {species.z:+d} for {species.name!r}, but "
                f"{document.electrolyte.parameters!r} gives {valence:+d}. Set z to {valence:+d}."
            )
    steric = document.electrolyte.corrections.steric
    if steric.a_ion_nm is not None:
        for index, ion in enumerate(electrolyte.species):
            given_m = steric.a_ion_nm * 1e-9
            if not abs(ion.steric_diameter - given_m) <= 1e-15:
                paths.append("electrolyte.corrections.steric.a_ion_nm")
                problems.append(
                    # FR-16
                    f"electrolyte.corrections.steric.a_ion_nm is {steric.a_ion_nm} nm, but "
                    f"{document.electrolyte.parameters!r} gives "
                    f"{ion.steric_diameter * 1e9} nm for {ion.name!r} "
                    f"(species[{index}]). The diameters are fitted parameters of the correction "
                    "file. The case file cannot override them. Remove a_ion_nm."
                )
    if steric.a_water_nm is not None:
        given_m = steric.a_water_nm * 1e-9
        if not abs(electrolyte.water_steric_diameter - given_m) <= 1e-15:
            paths.append("electrolyte.corrections.steric.a_water_nm")
            problems.append(
                f"electrolyte.corrections.steric.a_water_nm is {steric.a_water_nm} nm, but "
                f"{document.electrolyte.parameters!r} gives "
                f"{electrolyte.water_steric_diameter * 1e9} nm. Remove a_water_nm."
            )
    if problems:
        raise CaseValidationError(" ".join(problems), case_paths=tuple(dict.fromkeys(paths)))
