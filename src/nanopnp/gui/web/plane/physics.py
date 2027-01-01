"""What the view draws for each Physics tool, from what the shown study's stages stored."""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import InvalidValueError
from nanopnp.core.stages import describe
from nanopnp.gui.web.builds import REFUSED
from nanopnp.gui.web.plane.charts import REFUSED_SHOWN
from nanopnp.gui.web.plane.drawing import ROUND_NM, SERIES, Plane, _extent
from nanopnp.gui.web.plane.layers import _names_layer
from nanopnp.gui.web.plane.mesh import _kept, _mesh_layer
from nanopnp.gui.web.plane.region import _mouth, _region_layers
from nanopnp.mesh.adapter import detect_format, read
from nanopnp.mesh.ingest import BOUNDARY_VOCABULARY, FLUID_MATERIALS, apply_groups, deployed_mesh
from nanopnp.mesh.primitives import PERMITTIVITY_EXEMPT
from nanopnp.physics.registry import case_model, role_conditions
from nanopnp.pipeline.run import keyed_walk
from nanopnp.plot.data import MeshElements, boundary_edges, mesh_elements, region_edges

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.geometry.outlines import Stage5Region
    from nanopnp.io.artefact import Artefact
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.io.store import Store


ROLE_COLOURS: dict[str, str] = {
    "cis": SERIES[0],
    "trans": SERIES[1],
    "wall": SERIES[2],
    "membrane": SERIES[3],
    "axis": SERIES[4],
}
"""Each boundary role's line in the Conditions view, unless it is picked: that takes the accent."""

SOLID_PICK = "solid:"
"""The prefix of a domain's pick on the Conditions map: ``solid:<name>``."""
ROLE_TITLES: dict[str, str] = {
    "cis": "Cis boundary",
    "trans": "Trans boundary",
    "wall": "Pore wall",
    "membrane": "Membrane faces",
    "axis": "Axis",
}
"""Each boundary role as the Conditions view's key names it."""

UNBUILT_REGION = (
    "The region of the shown study is not built. Build it in Continuum \u203a Region to see the "
    "boundaries."
)
"""What the Conditions view says where the shown case's stage-5 region is not stored."""
UNMESHED = "The mesh of the shown study is not built. Build it in Continuum \u203a Mesh to see it."
"""What the Conditions view says where *Show mesh* is on and no mesh is stored."""
NO_ROLES = (
    "The shown study is blocked with this model, so no boundary is shown. The region is from its "
    "continuum model."
)
"""What the Conditions view says over the region of a study that refuses the model."""
# The mesh a run deploys, by its stage-6 key and its case: its hash, elements and boundaries.
_DEPLOYED: dict[str, tuple[str, MeshElements, dict[str, np.ndarray]]] = {}
# A region's named boundaries, by its stage-5 artefact's hash.
_REGION_EDGES: dict[str, dict[str, np.ndarray]] = {}


@dataclass(frozen=True)
class Stored:
    """The region and the mesh the store holds for a resolved case, and the mesh's key.

    Parameters
    ----------
    artefacts
        The stored ``region`` and ``mesh``, each where the store holds it.
    mesh_key
        The mesh stage's content hash, which keeps its deployed mesh read; None without a mesh
        stage.
    """

    artefacts: dict[str, Artefact]
    mesh_key: str | None


def stored_stages(resolved: ResolvedCase, store: Store) -> Stored | None:
    """Return the region and the mesh the store holds for a resolved case, or None if refused.

    The walk is keyed to the mesh alone, so a later stage's check, such as a solid with no
    permittivity, does not hide them.
    """
    try:
        identities = keyed_walk(resolved, store=store, planned=set(), upto="mesh")
    except REFUSED:
        return None
    found: dict[str, Artefact] = {}
    for stage in ("region", "mesh"):
        identity = identities.get(stage)
        if identity is None or identity.built:
            continue
        held = store.get(describe(stage).artefact_schema, identity.hash)
        if held is not None:
            found[stage] = held
    mesh = identities.get("mesh")
    return Stored(found, None if mesh is None else mesh.hash)


def _region_boundaries(artefact: Artefact, record: Stage5Region) -> dict[str, np.ndarray]:
    return _kept(_REGION_EDGES, artefact.hash, lambda: region_edges(record))


def _deployed(
    resolved: ResolvedCase, artefact: Artefact | None, key: str | None
) -> tuple[str, MeshElements, dict[str, np.ndarray]]:
    def read() -> tuple[str, MeshElements, dict[str, np.ndarray]]:
        ingested = deployed_mesh(resolved, artefact)
        elements = mesh_elements(ingested.data, ingested.quality)
        return ingested.content_hash, elements, boundary_edges(ingested.data)

    if key is None:
        return read()
    # The deployment checks the mesh against the case's model and permittivities too, so a
    # case changed deploys its mesh anew; a pick, which changes no case, reads it once.
    case = hashlib.sha256(resolved.document.model_dump_json().encode("utf-8")).hexdigest()
    return _kept(_DEPLOYED, f"{key}-{case}", read)


def _role_lines(
    roles: Iterable[str], edges: dict[str, np.ndarray], *, ground: str, pick: str
) -> list[dict[str, Any]]:
    import numpy as np

    lines = []
    # In the roles' own order, which the key keeps; the view draws the picked one over the rest.
    for name in (role for role in roles if role in edges):
        title = ROLE_TITLES.get(name, name.capitalize())
        line: dict[str, Any] = {
            "id": f"role-{name}",
            "kind": "line",
            "role": "picked" if name == pick else "boundary",
            # A boundary group's edges are drawn each alone: a group need not be one chain.
            "segments": True,
            "points_nm": np.round(edges[name], ROUND_NM).ravel().tolist(),
            "title": f"{title}, grounded" if name == ground else title,
            # A click on the line, or the keys, pick its role.
            "pick": name,
        }
        if name != pick:
            line["colour"] = ROLE_COLOURS.get(name, SERIES[-1])
        lines.append(line)
    return lines


# Return the extent that frames every role's line: the whole region the roles bound.
def _lines_extent(
    lines: Sequence[dict[str, Any]], blank: tuple[float, float, float, float]
) -> tuple[float, float, float, float]:
    rs = [value for line in lines for value in line["points_nm"][0::2]]
    zs = [value for line in lines for value in line["points_nm"][1::2]]
    if not rs:
        return _extent([], blank)
    return _extent([], (min(rs), max(rs), min(zs), max(zs)))


def _conditions_plane(
    resolved: ResolvedCase,
    stored: Stored | None,
    pick: str,
    blank: tuple[float, float, float, float],
    *,
    mesh: bool,
) -> Plane:
    axes = ("r (nm)", "z (nm)")
    try:
        roles = role_conditions(case_model(resolved), resolved.ground)
    except REFUSED as error:
        return Plane("model", axes, _extent([], blank), (), (f"The roles cannot be read: {error}",))
    if resolved.mesh is not None:
        # A supplied mesh has no region: its own boundaries are drawn.
        return _supplied_conditions(resolved, roles, pick, blank)
    if stored is None:
        return Plane("model", axes, _extent([], blank), (), (REFUSED_SHOWN,))
    held, key = stored.artefacts, stored.mesh_key
    domains, drawing = _region_layers(held, filled=True, picked=pick.removeprefix(SOLID_PICK))
    if drawing is None:
        return Plane("model", axes, _extent([], blank), (), (UNBUILT_REGION,))
    for layer in domains:
        if layer["kind"] == "domain":
            # A click inside a domain picks it as a solid, told apart from a boundary's role.
            layer["pick"] = f"{SOLID_PICK}{layer['domain']}"
            layer["picked"] = pick == layer["pick"]
    edges = _region_boundaries(held["region"], drawing.record)
    lines = _role_lines(roles, edges, ground=resolved.ground, pick=pick)
    # The whole region opens, so that every boundary is in view.
    extent = _lines_extent(lines, blank)
    if not mesh:
        return Plane("model", axes, extent, (*domains, *lines))
    if "mesh" not in held:
        return Plane("model", axes, extent, (*domains, *lines), (UNMESHED,))
    try:
        mesh_hash, elements, _ = _deployed(resolved, held["mesh"], key)
    except REFUSED as error:
        unread = (f"The mesh cannot be read: {error}",)
        return Plane("model", axes, extent, (*domains, *lines), unread)
    drawn = _mesh_layer(elements, mesh_hash, "material", None)
    names = _names_layer(elements, mesh_hash, extent)
    # The mesh takes the domains' place; the region's outlines and the roles stay as they were.
    outlines = [layer for layer in domains if layer["kind"] != "domain"]
    return Plane("model", axes, extent, (drawn, *outlines, *lines, names))


def _supplied_conditions(
    resolved: ResolvedCase,
    roles: dict[str, dict[str, str]],
    pick: str,
    blank: tuple[float, float, float, float],
) -> Plane:
    axes = ("r (nm)", "z (nm)")
    try:
        mesh_hash, elements, edges = _deployed(resolved, None, None)
    except REFUSED as error:
        return Plane("model", axes, _extent([], blank), (), (f"The mesh cannot be read: {error}",))
    r_window, z_window = elements.lumen_nm
    extent = _extent([], (0.0, r_window, -z_window, z_window))
    drawn = _mesh_layer(elements, mesh_hash, "material", None)
    lines = _role_lines(roles, edges, ground=resolved.ground, pick=pick)
    return Plane("model", axes, extent, (drawn, *lines, _names_layer(elements, mesh_hash, extent)))


# Return the region a refused case's continuum model draws, with no boundary's role.
def _region_alone(
    region: ResolvedCase, stored: Stored | None, blank: tuple[float, float, float, float]
) -> Plane:
    axes = ("r (nm)", "z (nm)")
    held = {} if stored is None else stored.artefacts
    domains, drawing = _region_layers(held, filled=True)
    if drawing is None:
        return Plane("model", axes, _extent([], blank), (), (REFUSED_SHOWN,))
    radius = drawing.reservoir_radius_m * 1e9
    reach = _mouth(drawing) + radius
    extent = _extent([], (0.0, radius, -reach, reach))
    return Plane("model", axes, extent, tuple(domains), (NO_ROLES,))


def mesh_stored(resolved: ResolvedCase | None, stored: Stored | None) -> bool:
    """Return whether a shown case's mesh is supplied or stored, which *Show mesh* draws."""
    if resolved is None:
        return False
    if resolved.mesh is not None:
        return True
    return stored is not None and "mesh" in stored.artefacts


def shown_solids(resolved: ResolvedCase | None, stored: Stored | None) -> tuple[str, ...] | None:
    """Return the solids of the mesh the store holds for a shown case, or None where it holds none.

    The fluids are left out, and so is the ion-exclusion shell, which takes the fluid's
    permittivity.
    """
    if resolved is None:
        return None
    supplied = resolved.mesh
    try:
        if supplied is not None and supplied.path is not None:
            # A supplied mesh is read for its names alone, mapped as a run maps them.
            path = Path(supplied.path)
            read_in = read(path, format=detect_format(path, supplied.format))
            materials: object = list(apply_groups(read_in, dict(supplied.groups))[0].materials)
        else:
            held = {} if stored is None else stored.artefacts
            materials = held["mesh"].summary.get("materials") if "mesh" in held else None
    except REFUSED:
        return None
    if not isinstance(materials, list):
        return None
    return tuple(
        name
        for name in map(str, materials)
        if name not in FLUID_MATERIALS and name not in PERMITTIVITY_EXEMPT
    )


def physics_plane(
    resolved: ResolvedCase | None,
    stored: Stored | None,
    tool: str = "conditions",
    *,
    pick: str | None = None,
    mesh: bool = False,
    region: tuple[ResolvedCase, Stored | None] | None = None,
) -> Plane:
    """Return what the view draws for one Physics tool of the shown case.

    Parameters
    ----------
    resolved
        The shown case resolved: a study's file with the model's physics, or None where it
        does not resolve.
    stored
        The region and the mesh the store holds for it, :func:`stored_stages`'s.
    tool
        ``conditions``, the boundaries; Electrolyte draws a chart (:func:`physics_chart`).
    pick
        The boundary role the Conditions tool draws picked, or ``solid:<name>``, a domain.
    mesh
        Whether the Conditions view draws the stored mesh in place of the region's domains.
    region
        Where the shown case does not resolve, its continuum model built alone, resolved, and
        what the store holds of it: its region is drawn, and no role.

    Raises
    ------
    InvalidValueError
        If the tool or the pick is not one this view draws.
    """
    if tool != "conditions":
        raise InvalidValueError(f"The (r, z) view draws no Physics tool {tool}.")
    if pick and pick not in BOUNDARY_VOCABULARY and not pick.startswith(SOLID_PICK):
        raise InvalidValueError(
            f"The selection {pick} is not a solid or one of {', '.join(BOUNDARY_VOCABULARY)}."
        )
    blank = (0.0, 10.0, -10.0, 10.0)
    axes, empty = ("r (nm)", "z (nm)"), _extent([], blank)
    if resolved is None:
        if region is not None:
            return _region_alone(*region, blank)
        return Plane("model", axes, empty, (), (REFUSED_SHOWN,))
    return _conditions_plane(resolved, stored, pick or "", blank, mesh=mesh)
