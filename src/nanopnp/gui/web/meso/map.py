"""Meso's scene and its map: the pore's picture, the charge's layers and the record."""

from __future__ import annotations

import dataclasses
import hashlib
import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.core.errors import InvalidValueError, listed
from nanopnp.gui.charge import ConservationView, Leg
from nanopnp.gui.web.builds import MODEL_BLOCKED
from nanopnp.gui.web.checks import said
from nanopnp.gui.web.layers import components
from nanopnp.gui.web.layers import drawn as drawn_layers
from nanopnp.gui.web.look import Look
from nanopnp.gui.web.meso.atoms import (
    MesoLook,
    annotation,
    colouring,
    held_atoms,
    layer_sets,
    layers_of,
    scene_stamp,
)
from nanopnp.gui.web.meso.model import VOLUMES, MesoModel, figures, kept, power
from nanopnp.gui.web.meso.overlay import render_of
from nanopnp.gui.web.molview import (
    Isosurfaces,
    has_backbone,
    overlaid,
    study_side_view,
    wedge_planes,
)
from nanopnp.gui.web.molview import scene as molecule_scene
from nanopnp.gui.web.plane import (
    DOMAINS,
    DRAWING_DEPLOYED,
    DRAWING_DIELECTRIC,
    IMAGES,
    NO_DEPLOYED,
    NO_DIELECTRIC,
    NO_SOLID_FRACTION,
    STAGE_THREE,
    UNDRAWN_DEPLOYED,
    UNDRAWN_DIELECTRIC,
    Failed,
    Plane,
    _model_loop,
    charge_ends,
    charge_plane,
    unit_text,
)
from nanopnp.gui.web.plane import plane as section_plane
from nanopnp.io.case import Contour
from nanopnp.plot.data import CLIP_PERCENTILE, reduced_map
from nanopnp.post.deployed import ChargeQuantity

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

LAYER_QUANTITIES: dict[str, ChargeQuantity] = {"deployed": "charge", "dielectric": "chi"}
"""The quantity each layer drawn on the mesh reads from the run."""
IMAGE_TITLES = {
    "density": "Density section",
    "mean": "Mean",
    "cn_variance": "Cn variance",
    "raw_variance": "Raw variance",
}
"""Each picture Density and Outline draw, as a form names it."""

_SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


@dataclass(frozen=True)
class Scene:
    """A Meso molecule's MolViewSpec document, and the addresses of the files it names.

    ``ring`` says whether the structure holds two chains or more, of which one may be drawn
    alone; ``extent_a`` is the side view's lowest and highest z, in Å; ``colourings`` what the
    layers are coloured by, the tool's resolved.
    """

    document: dict[str, Any]
    files: tuple[str, ...]
    ring: bool = False
    extent_a: tuple[float, float] | None = None
    colourings: tuple[str, ...] = ()


_LOOK = Look()
"""The numbers of a check as the workbench opens, where no user's settings are at hand."""
Address = Callable[[str, Mapping[str, str]], str]
"""Where a shell serves one of a scene's files: ``structure``, ``annotation`` or ``volume``,
with its query."""


def scene(model: MesoModel, look: MesoLook, address: Address) -> Scene | None:
    """Return the molecule from the side, cut at the axis, or one subunit with its wedge.

    The structure is drawn in its molecular model's layers. Each overlay volume of ``look`` is
    drawn as two isosurfaces at plus and minus its level, cut as the structure is, or to the
    subunit's wedge of the ring. None where no atom is held.
    """
    atoms = held_atoms(model)
    seen = study_side_view(atoms.table, atoms.frame)
    if seen is None:
        return None
    key = scene_stamp(model, look)
    colour, edit = colouring(model, look)
    alone = look.subunit and seen.chain is not None
    structure_url = address("structure", {"v": key})
    layers = drawn_layers(layers_of(model))
    used = tuple(
        dict.fromkeys(
            colour if layer.colour == "tool" else layer.colour
            for layer in layers
            if layer.colour != "one"
        )
    )
    # A charge edit changes the residues listed where no atom moves: another list, another address.
    changed = annotation(model, "changed") if "changed" in used else None
    tint = hashlib.sha256(repr(changed).encode()).hexdigest()[:12]
    colours: dict[str, str | None] = {
        each: address(
            "annotation",
            {
                "colour": each,
                "positive": look.positive,
                "v": f"{key}-{tint}" if each == "changed" else key,
                "edit": edit,
            },
        )
        for each in used
    }
    drawn = molecule_scene(
        None,
        structure_url=structure_url,
        components=components(
            layers,
            backbone=has_backbone(atoms.table, atoms.frame),
            sets=layer_sets(model, look, layers),
            colours={**colours, "tool": colours.get(colour)},
        ),
        # A pore of two chains or more is cut at its axis; fewer are seen whole.
        clip=not alone and seen.chain is not None,
        side_on=dataclasses.replace(seen, alone=alone),
    )
    ends = charge_ends(look.positive)
    volumes = [
        Isosurfaces(address("volume", {"which": which, "v": key}), level, *ends)
        for which, level in look.overlay
        if which in VOLUMES and level > 0.0
    ]
    wedge = wedge_planes(seen.cut_deg, seen.chain_deg) if alone and volumes else None
    # The document reads the structure's first frame, its address the frame's.
    joiner = "&" if "?" in structure_url else "?"
    return Scene(
        overlaid(drawn, volumes, wedge),
        (
            f"{structure_url}{joiner}frame=0",
            *(address for address in colours.values() if address is not None),
            *(volume.url for volume in volumes),
        ),
        ring=seen.chain is not None,
        extent_a=seen.extent_a,
        colourings=used,
    )


# -- the map --------------------------------------------------------------------------------------


def failed_places(model: MesoModel, look: MesoLook, own: Look = _LOOK) -> tuple[Failed, ...]:
    """Return the places where a check of the tool's stage failed, each with its title.

    The last build's refusal at the outline, for Density and Outline, or at the charge, and the
    held edit's measure. A check the workbench does not word, or one with no place, marks none;
    a place at a height alone, as a cumulative charge's plane, is marked on the axis.
    """
    refusals = list(look.measured)
    found = model.refusal()
    stage = "charge" if look.tool == "charge" else "contour"
    if found is not None and found[0] == stage:
        refusals.append(found[1])
    places = []
    for refusal in refusals:
        worded = said(refusal, own)
        numbers = dict(refusal.numbers)
        if worded is None or "z_nm" not in numbers:
            continue
        places.append(Failed(worded.title, numbers.get("r_nm", 0.0), numbers["z_nm"]))
    return tuple(places)


CONSTRICTION_MARGIN_NM = 2.0
"""How far *Zoom to*'s *Constriction* shows past the narrowest vertex in r and either side in z."""
FAILED_MARGIN_NM = 1.0
"""How far *Zoom to* shows about a failed check's place."""


@dataclass(frozen=True)
class Place:
    """A place of the map *Zoom to* lists: its id, its label and its window in nm."""

    id: str
    label: str
    window_nm: tuple[float, float, float, float]


def places(model: MesoModel, look: MesoLook, drawn: Plane, own: Look = _LOOK) -> tuple[Place, ...]:
    """Return the places *Zoom to* lists on a Meso tool's map, each with its window.

    Outline's first is *Constriction*: the shown outline's vertex of least r, from the axis to
    past it and either side in z. Each tool then lists each failed check's place, about it.
    """
    found = []
    shown = next((layer for layer in drawn.layers if layer["id"] == "contour"), None)
    if look.tool == "outline" and shown is not None and len(shown["points_nm"]) >= 2:
        flat = shown["points_nm"]
        r_nm, z_nm = min(zip(flat[0::2], flat[1::2], strict=True), key=lambda point: point[0])
        margin = CONSTRICTION_MARGIN_NM
        found.append(
            Place(
                "constriction", "Constriction", (0.0, r_nm + margin, z_nm - margin, z_nm + margin)
            )
        )
    margin = FAILED_MARGIN_NM
    found += [
        Place(
            f"failed-{k}",
            each.title,
            (each.r_nm - margin, each.r_nm + margin, each.z_nm - margin, each.z_nm + margin),
        )
        for k, each in enumerate(failed_places(model, look, own))
    ]
    return tuple(found)


def plane(model: MesoModel, look: MesoLook, own: Look = _LOOK) -> Plane:
    """Return what a Meso tool's map draws, the residue picked marked and each failed check's place.

    Density and Outline draw in stage 1's frame; Charge map draws the lattice or the deployed
    charge in the model's frame, under the pore's outline. Each line over a picture is marked
    ``cased``. ``own`` is how the user has the numbers of a check shown.

    Raises
    ------
    InvalidValueError
        If the picture is not one the tool draws.
    """
    failed = failed_places(model, look, own)
    if look.tool != "charge":
        if look.picture not in (STAGE_THREE if look.tool == "outline" else IMAGES):
            raise InvalidValueError(
                f"The {look.tool} tool draws {', '.join(IMAGE_TITLES)}, not {look.picture}."
            )
        atoms = model.residue_atoms() if look.residue else None
        markers = [] if atoms is None else atoms.markers(look.residue)
        level = isolevel(model) if look.tool == "outline" else None
        lines = isolevel_lines(model) if level is not None else NO_CONTOUR
        return _cased(
            section_plane(
                model,
                look.tool,
                image=look.picture,
                marked=(atoms.group(look.residue), markers) if atoms and markers else None,
                failed=failed,
                isolevel=(
                    None if level is None else (level, () if isinstance(lines, str) else lines)
                ),
            )
        )
    charge = model.artefacts().get("charge")
    charges = model.charges()
    markers = (
        charges.markers(look.residue)
        if charges is not None and look.residue and look.residue in charges
        else []
    )
    digest = "" if charge is None else charge.hash[:12]
    spanned = "" if look.span is None else f"&span={look.span:.6g}"
    drawn = charge_plane(
        model.charge_map(),
        model.conservation(),
        image_url=(
            f"/api/meso/{model.name}/charge/image?positive={look.positive}&v={digest}{spanned}"
        ),
        positive=look.positive,
        deployed=(
            model.elements(LAYER_QUANTITIES[look.layer]) if look.layer in LAYER_QUANTITIES else None
        ),
        missing=deployed_note(model, look.layer),
        layer=look.layer,
        picked=(look.residue, markers) if markers else None,
        span=look.span,
        failed=failed,
        outline=_model_loop(model),
    )
    return _cased(drawn)


def _cased(drawn: Plane) -> Plane:
    # Over a picture a line stands on every colour of its map, so it takes a casing (WB-24).
    layers: list[dict[str, Any]] = []
    pictured = False
    for layer in drawn.layers:
        over = pictured and layer["kind"] in ("line", "polygon")
        layers.append({**layer, "cased": True} if over else layer)
        pictured = pictured or (
            layer["kind"] == "image" or (layer["kind"] == "mesh" and not layer["categorical"])
        )
    return dataclasses.replace(drawn, layers=tuple(layers))


def deployed_note(model: MesoModel, layer: str = "deployed") -> str:
    """Say why the map draws no layer on the mesh: no record, no solid fraction, or no drawing."""
    dielectric = layer == "dielectric"
    if model.charge_record() is None:
        return NO_DIELECTRIC if dielectric else NO_DEPLOYED
    if dielectric and model.solid_fraction() is None:
        return NO_SOLID_FRACTION
    process = render_of(model, "chi" if dielectric else "charge")
    if process is not None and process.running:
        return DRAWING_DIELECTRIC if dielectric else DRAWING_DEPLOYED
    return UNDRAWN_DIELECTRIC if dielectric else UNDRAWN_DEPLOYED


@dataclass(frozen=True)
class Dielectric:
    """The solid fraction stage 7 recorded, as Charge map's form lists it.

    Parameters
    ----------
    source
        Where the solid fraction comes from, as a sentence.
    means
        Each material's mean solid fraction, as ``(material, mean, branch)``: the branch,
        ``solid`` or ``fluid``, is the permittivity the material's mean must lean to.
    """

    source: str
    means: tuple[tuple[str, float, str], ...]


def dielectric(record: Mapping[str, object]) -> Dielectric:
    """Return the dielectric stage 7's ``eps_r`` record describes: its source and its means."""
    if record.get("source") == "derived":
        width = record.get("transition_nm")
        held = [
            DOMAINS.get(str(name), str(name)).lower() for name in _listed(record, "held_at_one")
        ]
        source = (
            "Derived from the outline. The solid fraction falls from 1 to 0 over "
            f"{figures(float(width)) if isinstance(width, int | float) else width} nm at the "
            "protein's surface."
        )
        if held:
            has = "has" if len(held) == 1 else "have"
            source += f" The {listed(held, 'and')} {has} a solid fraction of 1."
    else:
        source = "Uses the supplied solid fraction."
    means = tuple(
        (
            DOMAINS.get(str(entry.get("material")), str(entry.get("material"))),
            float(entry["mean"]),
            str(entry.get("branch", "")),
        )
        for entry in _listed(record, "material_means")
        if isinstance(entry, dict) and isinstance(entry.get("mean"), int | float)
    )
    return Dielectric(source=source, means=means)


def _listed(record: Mapping[str, object], key: str) -> list[object]:
    found = record.get(key)
    return list(found) if isinstance(found, list | tuple) else []


def plane_note(model: MesoModel | None, *, project: bool = True) -> str:
    """Say why the map draws nothing, where it has no drawing to ask for."""
    if model is None:
        return "No continuum model is open." if project else "No project is open."
    if model.problem() is not None:
        return f"{MODEL_BLOCKED}, so nothing is drawn. The reason is in the properties panel."
    if model.running_stage() is not None:
        return "A build is running. The model appears when it is ready."
    return "The charge map is not built yet. Build it to see the charge."


@dataclass(frozen=True)
class MapRange:
    """The charge map's scale, as *Map range* shows it.

    Parameters
    ----------
    value
        How far the scale runs each side of zero, over ``factor``, to three figures.
    factor
        The power of ten the value is typed against, which ``unit`` carries.
    typed
        Whether the range is typed, not the layer's clip.
    hint
        Where the scale opens and the charge's largest size.
    """

    value: float
    factor: float
    unit: str
    typed: bool
    hint: str


def map_range(model: MesoModel, layer: str, span: float | None) -> MapRange | None:
    """Return a charge layer's scale as *Map range* shows it, or None where none is drawn."""
    scale = model.charge_scale(layer)
    if scale is None:
        return None
    largest, clip, units = scale
    unit = unit_text(units)
    opened = span or clip or largest
    # A number far from unity is typed against its power of ten, which the unit carries.
    exponent = power(clip or largest)
    factor = 10.0**exponent
    typed_in = f"\u00d7\u200910{str(exponent).translate(_SUPERSCRIPT)} {unit}" if exponent else unit
    return MapRange(
        value=float(f"{opened / factor:.3g}"),
        factor=factor,
        unit=typed_in,
        typed=span is not None,
        hint=(
            f"Default: {figures(clip)} {unit} ({CLIP_PERCENTILE:g}th percentile). Maximum: "
            f"{figures(largest)} {unit}."
        ),
    )


# -- the charge's record --------------------------------------------------------------------------


@dataclass(frozen=True)
class LegRow:
    """One leg of the conservation record against its tolerance, with its verdict.

    ``state`` is ``ok`` where the leg is within its tolerance, ``err`` where over and ``none``
    where it did not run, ``word`` saying which, or why it did not run.
    """

    name: str
    location: str
    value: float | None
    tolerance: float | None
    glyph: str
    word: str
    state: Literal["ok", "err", "none"]


def _verdict(leg: Leg) -> tuple[str, str, Literal["ok", "err", "none"]]:
    if leg.value is None:
        return "", leg.reason or "not run", "none"
    ratio = leg.ratio
    if ratio is not None and ratio <= 1.0:
        return "✓", "within", "ok"
    return "✕", "over", "err"


_LEGS = {
    "producer": "Lattice compared to the net charge",
    "consumer": "Mesh compared to the lattice",
    "quadrature agreement": "Mesh compared to a finer quadrature",
}


def conservation_rows(view: ConservationView) -> list[LegRow]:
    """Return each leg of the conservation record, its relative error against its tolerance."""
    return [
        LegRow(
            _LEGS.get(leg.name, leg.name.capitalize()),
            leg.location,
            leg.value,
            leg.tolerance,
            *_verdict(leg),
        )
        for leg in view.legs
    ]


@dataclass(frozen=True)
class Figure:
    """One figure of the conservation record: its name, its value and its unit's symbol.

    ``of`` says what a value that has no unit is a share of, after it.
    """

    name: str
    value: float
    unit: str
    of: str = ""


_FIGURES = (
    ("q_net_e", "Net charge"),
    ("q_grid_e", "On the lattice"),
    ("q_mesh_e", "On the mesh"),
    ("axis_guard_deficit_e", "Removed near the pore axis"),
)


def _finite(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return None
    return float(value) if math.isfinite(float(value)) else None


def conservation_figures(view: ConservationView) -> list[Figure]:
    """Return every figure of the conservation record: the charges, the ring and the solid's share.

    The net charge and the charge on the lattice and the mesh, the charge the axis guard drops,
    the lattice's boundary ring against its interior's largest value, the charge in each
    material and the share of the atoms' charge that lies in the solid.
    """
    found = view.figures
    shown = [
        Figure(name, value, "e")
        for key, name in _FIGURES
        if (value := _finite(found.get(key))) is not None
    ]
    ring = found.get("boundary_ring")
    ratio = _finite(ring.get("ratio")) if isinstance(ring, Mapping) else None
    if ratio is not None:
        shown.append(
            Figure(
                "Largest value at the lattice's edge", ratio, "", "of the largest on the lattice"
            )
        )
    materials = found.get("material_charge_e")
    if isinstance(materials, Mapping):
        for material, charge in materials.items():
            value = _finite(charge)
            if value is not None:
                shown.append(Figure(f"In {material}", value, "e"))
    share = found.get("solid_share")
    held = _finite(share.get("solid_share")) if isinstance(share, Mapping) else None
    if held is not None:
        shown.append(Figure("Charge of atoms in the solid", 100.0 * held, "%"))
    return shown


# -- the residues ---------------------------------------------------------------------------------


def measurable(model: MesoModel) -> bool:
    """Say whether an edit can be measured: the model walks stages 2 to 4 over a structure."""
    return "contour" in model.walked()


NO_DENSITY = "Build the density first."
NO_CONTOUR = "No contour at this isolevel."


def isolevel(model: MesoModel) -> float | None:
    """Return the isolevel the model's case holds, or None where its file forms no case."""
    case = model.case()
    if case is None:
        return None
    # A case with no geometry block walks stage 4 at its defaults, as the pipeline reads it.
    return float((case.geometry.contour if case.geometry is not None else Contour()).isolevel)


def isolevel_lines(model: MesoModel) -> list[np.ndarray] | str:
    """Return the lines of stage 3's stored mean at the model's isolevel, or why there are none.

    The reason is the one a snap to the isolevel is held with: no stage 3 is stored for the
    model's values, or the level crosses no value of the map.
    """
    # The contour module loads shapely and scikit-image, which the server's import must not load.
    from nanopnp.geometry.contour import isolines

    stored = model.artefacts().get("symmetry")
    level = isolevel(model)
    if stored is None or level is None:
        return NO_DENSITY
    reduced = kept(("reduced", stored.hash), partial(reduced_map, stored))
    if reduced is None:
        return NO_DENSITY
    lines = kept(
        ("isolines", stored.hash, repr(level)),
        partial(isolines, reduced.mean, reduced.r_nm, reduced.z_nm, level),
    )
    return lines or NO_CONTOUR
