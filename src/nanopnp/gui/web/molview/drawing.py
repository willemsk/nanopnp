"""The 3D view's scene: the side view, its cuts and the volumes drawn over a structure."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from nanopnp.charge.pqr import PQRFrame
from nanopnp.charge.protonation import ProtonationTable
from nanopnp.gui.web.molview.structure import _chain_id
from nanopnp.gui.web.molview.tables import extent_a
from nanopnp.plot.data import chain_letters

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.gui.web.molecular import MolecularModel
    from nanopnp.io.case import Membrane

MVS_VERSION = "1.4"
AXIS_COLOUR = "#f2c744"
AXIS_RADIUS_A = 0.6
AXIS_MARGIN_A = 15.0
PLANE_RADIUS_A = 90.0
PLANE_OPACITY = 0.35
# How far a camera stands: from the axis, in pore heights; beside a map, in the larger of the pore's
# height and width; one subunit's, from its centre, in pore heights.
SIDE_DISTANCE = 2.5
BESIDE_MAP_DISTANCE = 1.2
ALONE_DISTANCE = 1.4


@dataclass(frozen=True)
class SideView:
    """How a pore is seen from the side beside its (r, z) map.

    Parameters
    ----------
    extent_a
        The structure's lowest and highest z, in Å.
    cut_deg
        The azimuth of the cut through the axis, chosen so the first chain stands whole behind it;
        for fewer than two chains, the atoms' mean azimuth, which the view looks across uncut.
    chain
        The first chain, which the view draws alone as one subunit; None for fewer than two chains,
        which are not cut.
    chain_deg
        The azimuth of the first chain's centre.
    reach_a
        The first chain's farthest atom from the axis, in Å; for fewer than two chains, the
        farthest atom's.
    centre_a
        The first chain's centre's distance from the axis, in Å, where one subunit is aimed.
    alone
        Draw the first chain alone, seen across its centre, in place of the cut.
    """

    extent_a: tuple[float, float]
    cut_deg: float
    chain: str | None
    chain_deg: float
    reach_a: float = 0.0
    centre_a: float = 0.0
    alone: bool = False


def side_view(positions_nm: np.ndarray, chains: Sequence[str]) -> SideView:
    """Return the side view of a structure aligned to the z axis, its atoms in nm."""
    import numpy as np

    xyz = np.asarray(positions_nm, dtype=float)
    extent = (float(xyz[:, 2].min()) * 10.0, float(xyz[:, 2].max()) * 10.0)
    letters = chain_letters(str(chain) for chain in chains)
    ids = [_chain_id(str(chain), letters).strip() for chain in chains]
    order = [chain for chain in dict.fromkeys(ids) if chain]
    if len(order) < 2:
        # Seen across the atoms' mean azimuth, no atom stands behind the axis's tube.
        mean = math.degrees(math.atan2(xyz[:, 1].mean(), xyz[:, 0].mean()))
        return SideView(extent, mean, None, 0.0, float(np.hypot(xyz[:, 0], xyz[:, 1]).max()) * 10.0)
    first = np.array([chain == order[0] for chain in ids])
    x_mean, y_mean = float(xyz[first, 0].mean()), float(xyz[first, 1].mean())
    centre = math.degrees(math.atan2(y_mean, x_mean))
    reach = float(np.hypot(xyz[first, 0], xyz[first, 1]).max()) * 10.0
    # Half a subunit's angle back, so the first chain stands whole behind the cut, at the right.
    return SideView(
        extent,
        centre - 180.0 / len(order),
        order[0],
        centre,
        reach,
        centre_a=math.hypot(x_mean, y_mean) * 10.0,
    )


def study_side_view(table: ProtonationTable | None, pqr: PQRFrame | None) -> SideView | None:
    """Return the side view of a study's atoms: its protonated first frame, else its PQR file."""
    if table is not None:
        stop = int(table.frame_offsets[1])
        return side_view(table.positions_nm[:stop], table.chain[:stop].tolist())
    if pqr is not None and len(pqr.chain):
        return side_view(pqr.positions_A / 10.0, pqr.chain.tolist())
    return None


@dataclass(frozen=True)
class Isosurfaces:
    """One volume drawn over the structure as two isosurfaces, at plus and minus its level.

    Parameters
    ----------
    url
        Where the page reads the volume, as OpenDX in angstroms on the server's own origin.
    level
        The magnitude of the two isovalues, in the volume's own units.
    positive, negative
        The colour of the surface at the positive and at the negative isovalue.
    """

    url: str
    level: float
    positive: str
    negative: str


OVERLAY_OPACITY = 0.5
"""The opacity of an overlay's isosurfaces, so the structure shows through them."""


# A clip node: the plane through the axis that keeps the half ``kept`` points into. The viewer drops
# each point on the side a clip plane's normal points into, so the normal is ``kept`` reversed; or,
# where that would be the viewer's own normal, +y, reversed, ``kept`` itself with ``invert``.
def _cut(kept: Sequence[float]) -> dict[str, object]:
    x, y, z = (float(each) for each in kept)
    length = math.sqrt(x * x + y * y + z * z) or 1.0
    # The viewer turns its plane's normal, +y, onto the normal given about their cross product:
    # one along -y gives no cross product, and the viewer keeps +y, the half the cut drops.
    if y / length > 1.0 - _PARALLEL:
        return {
            "kind": "clip",
            "params": {
                "type": "plane",
                "point": [0.0, 0.0, 0.0],
                "normal": [x, y, z],
                "invert": True,
            },
        }
    return {
        "kind": "clip",
        "params": {"type": "plane", "point": [0.0, 0.0, 0.0], "normal": [-x, -y, -z]},
    }


_PARALLEL = 1e-6
"""How near a normal stands to the viewer's own, +y or -y, for the viewer to take it as +y."""


def wedge_planes(cut_deg: float, chain_deg: float) -> tuple[float, float]:
    """Return the azimuths of a subunit's wedge, in degrees: half a subunit's angle each side.

    ``cut_deg`` is the side view's cut, half a subunit's angle before the chain's centre at
    ``chain_deg``; the wedge's second plane stands as far past it.
    """
    return cut_deg, 2.0 * chain_deg - cut_deg


def _wedge_cuts(wedge: tuple[float, float], centre_deg: float) -> list[dict[str, object]]:
    centre = math.radians(centre_deg)
    towards = (math.cos(centre), math.sin(centre))
    cuts = []
    for azimuth_deg in wedge:
        azimuth = math.radians(azimuth_deg)
        normal = (-math.sin(azimuth), math.cos(azimuth), 0.0)
        # The plane keeps the half that holds the chain's centre.
        side = 1.0 if normal[0] * towards[0] + normal[1] * towards[1] >= 0.0 else -1.0
        cuts.append(_cut((side * normal[0], side * normal[1], 0.0)))
    return cuts


def scene(  # noqa: PLR0913 - each part of the view is a keyword of its own
    model: MolecularModel | None,
    *,
    structure_url: str,
    components: Sequence[dict[str, Any]],
    form: str = "pdb",
    clip: bool = False,
    frames: Sequence[int] = (0,),
    side_on: Membrane | SideView | None = None,
    transform: dict[str, object] | None = None,
    extent: tuple[float, float] | None = None,
) -> dict[str, object]:
    """Return the MolViewSpec document of one view: the structure, its layers and the pore's axis.

    The axis is a tube along z, drawn once stage 1 has aligned the model's structure to it.

    Parameters
    ----------
    structure_url
        Where the page reads the structure, on the server's own origin.
    components
        The structure's layers, each a ``component`` as ``layers.components`` writes it, drawn
        under each frame.
    clip
        Cut the half in front of the plane through the axis away, so the lumen shows from the side.
    frames
        The frames drawn, each over the others.
    side_on
        Open the view from the side, z up, as a pore is drawn in its membrane, with this
        membrane's two leaflets, at its centre less and plus half its thickness. A side view
        opens along its cut, or across its first chain drawn alone, with no leaflet.
    transform
        A MolViewSpec ``transform``'s parameters, which move the structure as drawn: a
        preparation's draft, before it is saved.
    extent
        The structure's lowest and highest z, in Å, where the axis is drawn; by default the
        model's aligned structure's.
    """
    side = side_on if isinstance(side_on, SideView) else None
    chain = side.chain if side is not None and side.alone else None
    # The view looks along the plane's normal, the plane's own direction at its right; the cut
    # keeps the half the view looks into, behind the axis.
    azimuth = 0.0 if side is None else math.radians(side.chain_deg if chain else side.cut_deg)
    normal = [-math.sin(azimuth), math.cos(azimuth), 0.0]
    drawn = _drawn(components, chain, _cut(normal) if clip else None)
    joiner = "&" if "?" in structure_url else "?"
    children: list[dict[str, object]] = [
        {
            "kind": "download",
            "params": {"url": f"{structure_url}{joiner}frame={frame}"},
            "children": [
                {
                    "kind": "parse",
                    "params": {"format": form},
                    "children": [
                        {
                            "kind": "structure",
                            "params": {"type": "model"},
                            "children": [
                                *(
                                    []
                                    if transform is None
                                    else [{"kind": "transform", "params": transform}]
                                ),
                                *drawn,
                            ],
                        }
                    ],
                }
            ],
        }
        for frame in frames
    ]
    if extent is None:
        extent = extent_a(model) if model is not None else None if side is None else side.extent_a
    if extent is not None:
        low, high = extent
        children.append(
            {
                "kind": "primitives",
                "params": {"tooltip": "The pore's axis"},
                "children": [
                    {
                        "kind": "primitive",
                        "params": {
                            "kind": "tube",
                            "start": [0.0, 0.0, low - AXIS_MARGIN_A],
                            "end": [0.0, 0.0, high + AXIS_MARGIN_A],
                            "radius": AXIS_RADIUS_A,
                            "color": AXIS_COLOUR,
                        },
                    }
                ],
            }
        )
    if (
        side_on is not None
        and not isinstance(side_on, SideView)
        and not clip
        and extent is not None
    ):
        centre_a, half_a = side_on.centre_z_nm * 10.0, side_on.thickness_nm * 5.0
        for leaflet, z_a in (("cis", centre_a + half_a), ("trans", centre_a - half_a)):
            children.append(
                {
                    "kind": "primitives",
                    "params": {
                        "tooltip": f"The membrane's {leaflet} leaflet",
                        "opacity": PLANE_OPACITY,
                    },
                    "children": [
                        {
                            "kind": "primitive",
                            "params": {
                                "kind": "ellipse",
                                "center": [0.0, 0.0, z_a],
                                "major_axis": [1.0, 0.0, 0.0],
                                "minor_axis": [0.0, 1.0, 0.0],
                                "radius_major": PLANE_RADIUS_A,
                                "radius_minor": PLANE_RADIUS_A,
                                "color": AXIS_COLOUR,
                            },
                        }
                    ],
                }
            )
    if side_on is not None and extent is not None:
        middle = (extent[0] + extent[1]) / 2.0
        # Fewer than two chains need not stand about the axis.
        few = side is not None and side.chain is None
        away = SIDE_DISTANCE * (extent[1] - extent[0])
        if side is not None:
            away = BESIDE_MAP_DISTANCE * max(extent[1] - extent[0], 2.0 * side.reach_a)
        # Fewer than two chains are aimed midway out to their reach, the axis at their left;
        # one subunit at its own centre, from nearer, so it fills the view.
        out = side.reach_a / 2.0 if side is not None and few else 0.0
        if side is not None and chain is not None:
            out = side.centre_a or side.reach_a / 2.0
            away = ALONE_DISTANCE * (extent[1] - extent[0])
        target = [out * math.cos(azimuth), out * math.sin(azimuth), middle]
        children.append(
            {
                "kind": "camera",
                "params": {
                    "target": target,
                    "position": [
                        target[0] - away * normal[0],
                        target[1] - away * normal[1],
                        middle,
                    ],
                    "up": [0.0, 0.0, 1.0],
                },
            }
        )
    return {
        "metadata": {"version": MVS_VERSION},
        "root": {"kind": "root", "children": children},
    }


def _drawn(
    components: Sequence[dict[str, Any]], chain: str | None, cut: dict[str, object] | None
) -> list[dict[str, Any]]:
    # Each layer within the one chain drawn alone, where one is, and each cut as the view is.
    found = []
    for component in components:
        selector = _within(component["params"]["selector"], chain)
        if selector is None:
            continue
        children = [
            {**child, "children": [*child.get("children", ()), cut]}
            if cut is not None and child.get("kind") == "representation"
            else child
            for child in component.get("children", ())
        ]
        found.append({**component, "params": {"selector": selector}, "children": children})
    return found


def _within(selector: Any, chain: str | None) -> Any:  # noqa: ANN401 - a MolViewSpec selector
    # The part of a layer's selector in ``chain``: None where it holds none of it.
    if chain is None:
        return selector
    if selector == "all":
        return {"auth_asym_id": chain}
    if isinstance(selector, dict):
        return selector if selector.get("auth_asym_id") == chain else None
    kept = [each for each in selector if each.get("auth_asym_id") == chain]
    return kept or None


def overlaid(
    document: dict[str, Any],
    volumes: Sequence[Isosurfaces],
    wedge: tuple[float, float] | None = None,
) -> dict[str, Any]:
    """Return a scene with volumes drawn over its structure, each cut as the structure is.

    ``wedge``, two azimuths in degrees from `wedge_planes`, cuts each surface to the sector of
    the ring between them, by a plane through the axis at each, in place of the structure's cut.
    """
    cut: list[Any] = []

    def find(node: dict[str, Any]) -> None:
        for child in node.get("children", ()):
            if child.get("kind") == "clip" and not cut:
                cut.append(child)
            find(child)

    if wedge is None:
        find(document["root"])
    else:
        cut = _wedge_cuts(wedge, (wedge[0] + wedge[1]) / 2.0)
    children: list[Any] = list(document["root"]["children"])
    for volume in volumes:
        surfaces: list[dict[str, Any]] = [
            {
                "kind": "volume_representation",
                "params": {"type": "isosurface", "absolute_isovalue": sign * volume.level},
                "children": [
                    {"kind": "color", "params": {"color": colour}},
                    {"kind": "opacity", "params": {"opacity": OVERLAY_OPACITY}},
                    *cut,
                ],
            }
            for sign, colour in ((1.0, volume.positive), (-1.0, volume.negative))
        ]
        children.append(
            {
                "kind": "download",
                "params": {"url": volume.url},
                "children": [
                    {
                        "kind": "parse",
                        "params": {"format": "dx"},
                        "children": [{"kind": "volume", "params": {}, "children": surfaces}],
                    }
                ],
            }
        )
    return {**document, "root": {**document["root"], "children": children}}
