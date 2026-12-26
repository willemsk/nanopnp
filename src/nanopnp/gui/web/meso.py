"""A continuum model in the Meso suite: its pore drawn from a molecular model, and that charge."""

from __future__ import annotations

import dataclasses
import hashlib
import math
import threading
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal

from nanopnp.api.project import own_outline
from nanopnp.charge.pqr import PQRFrame
from nanopnp.charge.protonation import PAYLOAD_NAME, ProtonationTable
from nanopnp.charge.stage import stored_lattice
from nanopnp.core.errors import (
    InvalidValueError,
    Refusal,
    UnknownNameError,
    listed,
    refusal_of,
)
from nanopnp.gui.charge import ChargeMap, ConservationView, Leg, charge_image
from nanopnp.gui.render import (
    ELEMENTS_FILENAMES,
    VIEWER_DIRNAME,
    ChargeRequest,
    RenderProcess,
)
from nanopnp.gui.web.builds import MODEL_BLOCKED, REFUSED, relative
from nanopnp.gui.web.checks import said
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.layers import components, named
from nanopnp.gui.web.molecular import MolecularModel
from nanopnp.gui.web.molview import (
    Isosurfaces,
    atom_residues,
    chain_rows,
    charge_rows,
    charged_residues,
    first_frame_pdb,
    has_backbone,
    moved_rows,
    overlaid,
    pqr_frame,
    pqr_pdb,
    study_side_view,
    wedge_planes,
)
from nanopnp.gui.web.molview import annotation as molecular_annotation
from nanopnp.gui.web.molview import scene as molecule_scene
from nanopnp.gui.web.numbers import science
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
    charge_ends,
    charge_plane,
    unit_text,
)
from nanopnp.gui.web.plane import plane as section_plane
from nanopnp.gui.web.study import STAGES, charge_record
from nanopnp.io.case import Contour
from nanopnp.io.project import STORE_FOLDER, Layer
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record
from nanopnp.plot.data import (
    CLIP_PERCENTILE,
    ChargeProbe,
    ChargeVolumes,
    DensityAtoms,
    Moved,
    ResidueAtoms,
    ResidueCharges,
    chain_letters,
    charge_volumes,
    colour_scale,
    reduced_map,
    residue_key,
)
from nanopnp.post.deployed import ChargeQuantity, ElementMeans
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.validation.apbs import dx_text

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.api.case import Case
    from nanopnp.gui.solver import RunRequest
    from nanopnp.io.resolved import ResolvedCase

__all__ = [
    "COLOURINGS",
    "DENSITY_UNIT",
    "DX_DIGITS",
    "IMAGE_TITLES",
    "LAYERS",
    "LAYER_QUANTITIES",
    "MOVED_LISTED",
    "NEAR_LISTED",
    "NO_CONTOUR",
    "NO_DENSITY",
    "OVERLAY_TITLES",
    "PORE_TOOLS",
    "PROBE_COLUMNS",
    "PROBE_LISTED",
    "TOOLS",
    "VOLUMES",
    "Atoms",
    "Dielectric",
    "Figure",
    "LegRow",
    "MapRange",
    "MesoLook",
    "MesoModel",
    "Overlay",
    "Place",
    "ResidueRow",
    "Residues",
    "Scene",
    "annotation",
    "cancel_render",
    "charge_probe",
    "colouring",
    "conservation_figures",
    "conservation_rows",
    "deployed_note",
    "dielectric",
    "failed_places",
    "figures",
    "group",
    "held_atoms",
    "isolevel",
    "isolevel_lines",
    "kept",
    "layer_sets",
    "layers_of",
    "map_range",
    "measurable",
    "molecular_model",
    "near",
    "places",
    "plane",
    "plane_note",
    "power",
    "render_of",
    "residues",
    "scene",
    "scene_key",
    "scene_stamp",
    "science",
    "start_render",
    "structure",
]


# What a stored charge draws, by the hashes of the artefacts it is read from: reading them parses
# the lattice and the protonation table, which a window's every redraw would repeat.
_HELD = 12
_READ: dict[tuple[str, ...], object] = {}
_READ_LOCK = threading.Lock()
# One overlay is computed at a time: its second read, as the other volume's, waits for the first.
_VOLUMES_LOCK = threading.Lock()

VOLUMES: tuple[str, ...] = ("full", "revolved")
"""The overlay's two volumes: the charge in 3D, and its mean about the axis."""
DX_DIGITS = 4
"""The places each overlay value is written to: enough for an isosurface, a third of the text."""

DRAWS_OWN_PORE = ("geometry.pore", "inputs.mesh")
"""The values with which a continuum model draws a pore of its own, which no molecule charges."""


def kept[T](key: tuple[str, ...], read: Callable[[], T]) -> T:
    """Return what ``read`` gives, kept by ``key`` for the next reads of the same artefacts."""
    with _READ_LOCK:
        if key in _READ:
            return _READ[key]  # type: ignore[return-value]
    found = read()
    with _READ_LOCK:
        _READ[key] = found
        while len(_READ) > _HELD:
            _READ.pop(next(iter(_READ)))
    return found


@dataclass
class MesoModel(ContinuumModel):
    """A continuum model walked over its molecular model to the charge, as Meso shows it.

    Its case is :meth:`Project.models.charge_case`'s; a build to the charge writes its run record
    under the store's ``runs/``, from which the deployed charge is drawn.
    """

    slot: ClassVar[str] = "meso"
    stages: ClassVar[tuple[str, ...]] = STAGES
    upto: ClassVar[str] = "charge"

    def owns(self, path: str) -> bool:
        """Return True: the walk to the charge pairs the molecular model's values with its own."""
        return True

    def _built_case(self) -> Case | Refusal:
        try:
            return self.project.models.charge_case(self.name)
        except REFUSED as error:
            return relative(refusal_of(error), self.project.root)

    def molecular(self) -> str | None:
        """Return the molecular model the pore is drawn from, or None where it draws its own."""
        if own_outline(self.body()) in DRAWS_OWN_PORE:
            return None
        return self.project.models.molecular_for(self.name)

    def request(self, case: Path, upto: str) -> RunRequest:
        """Return the walk to a stage: to the charge, its run record written under the store."""
        asked = super().request(case, upto)
        return dataclasses.replace(asked, write=True) if upto == "charge" else asked

    def resolved(self) -> ResolvedCase | None:
        """Return the model's case resolved, or None where it does not resolve."""
        return self._resolved()

    # -- the charge's record ------------------------------------------------------------------

    def charge_record(self) -> Path | None:
        """Return the newest run record of the model's charge as it is now, or None."""
        charge = self.artefacts().get("charge")
        if charge is None:
            return None
        runs = self.project.root / STORE_FOLDER / "runs"
        found = [
            directory
            for directory in runs.glob(f"{self.name}-upto-charge-*")
            if held_record(directory) is not None
        ]
        found.sort(key=lambda d: (d / RUN_RECORD_FILENAME).stat().st_mtime, reverse=True)
        return next((d for d in found if charge_record(d) == charge.hash), None)

    def elements(self, quantity: ChargeQuantity = "charge") -> Path | None:
        """Return the file of the deployed charge or ``chi`` of :meth:`charge_record`, if drawn."""
        record = self.charge_record()
        if record is None:
            return None
        path = record / VIEWER_DIRNAME / ELEMENTS_FILENAMES[quantity]
        return path if path.is_file() else None

    def solid_fraction(self) -> Mapping[str, object] | None:
        """Return stage 7's record of the solid fraction, or None where the charge holds none.

        A charge built at a dielectric transition width of 0 holds none: each material then
        takes its constant permittivity.
        """
        charge = self.artefacts().get("charge")
        record = None if charge is None else charge.summary.get("eps_r")
        return record if isinstance(record, dict) else None

    # -- the charge map -----------------------------------------------------------------------

    def charge_scale(self, layer: str) -> tuple[float, float, str] | None:
        """Return a charge layer's largest size, the scale it opens on and its unit, or None.

        ``layer`` is ``lattice``, the stored lattice, or ``deployed``, the charge per element;
        ``dielectric``, on its fixed scale from 0 to 1, has none.
        """
        if layer == "dielectric":
            return None
        if layer != "deployed":
            shown = self.charge_map()
            return None if shown is None else (shown.limit, shown.clip, shown.units)
        path = self.elements()
        if path is None:
            return None

        def read() -> tuple[float, float, str]:
            means = ElementMeans.read(path)
            scale = colour_scale(means.values)
            return scale.largest, scale.clip, means.units

        return kept(("scale", str(path), str(path.stat().st_mtime_ns)), read)

    def charge_map(self) -> ChargeMap | None:
        """Return stage 7's lattice as a picture, or None where none is stored."""
        charge = self.artefacts().get("charge")
        if charge is None:
            return None

        def read() -> ChargeMap | None:
            lattice = stored_lattice(charge)
            return None if lattice is None else charge_image(lattice)

        return kept(("map", charge.hash), read)

    def conservation(self) -> ConservationView | None:
        """Return stage 7's conservation record, or None where no charge is stored."""
        charge = self.artefacts().get("charge")
        record = None if charge is None else charge.summary.get("charge")
        if not isinstance(record, dict):
            return None
        try:
            return ConservationView.from_record(record)
        except UnknownNameError:
            return None

    def charges(self) -> ResidueCharges | None:
        """Return the residues' charges on the map, or None where no structure deposits them."""
        stored = self.artefacts()
        protonation, charge = stored.get("protonation"), stored.get("charge")
        resolved = self.resolved()
        if protonation is None or charge is None or resolved is None:
            return None
        structure = stored.get("structure")
        return kept(
            ("residues", protonation.hash, charge.hash),
            lambda: ResidueCharges.of(protonation, charge, resolved, structure),
        )

    # -- the atoms ----------------------------------------------------------------------------

    def residue_atoms(self) -> ResidueAtoms | None:
        """Return the protonated atoms in (r, z), by residue, or None where none is built."""
        stored = self.artefacts()
        protonation = stored.get("protonation")
        if protonation is None:
            return None
        structure = stored.get("structure")
        return kept(
            ("atoms", protonation.hash, "" if structure is None else structure.hash),
            lambda: ResidueAtoms.of(protonation, structure),
        )

    def moved(self) -> Moved | None:
        """Return the residues the held edit of the outline moves across it, or None."""
        import numpy as np

        editor, atoms = self.editor(), self.residue_atoms()
        if editor is None or atoms is None or not editor.start or len(editor.vertices) < 3:
            return None
        return atoms.moved(np.asarray(editor.start), np.asarray(editor.vertices))

    def density_atoms(self) -> DensityAtoms | None:
        """Return the atoms stage 2 smears, with its widths, or None where it reads none."""
        stored = self.artefacts()
        structure, resolved = stored.get("structure"), self.resolved()
        if structure is None or resolved is None or "density" not in self.walked():
            return None
        protonation, spec = stored.get("protonation"), resolved.density
        if spec is None or (spec.atoms == "protonated" and protonation is None):
            return None
        return kept(
            (
                "density-atoms",
                structure.hash,
                "" if protonation is None else protonation.hash,
                spec.atoms,
                repr(spec.kernel),
                repr(spec.sharpness),
            ),
            lambda: DensityAtoms.of(resolved, structure, protonation),
        )

    # -- the overlay --------------------------------------------------------------------------

    def volumes(self) -> ChargeVolumes | None:
        """Return the charge in 3D and its mean about the axis, or None where none is deposited.

        A first read takes seconds for a pore of tens of thousands of charged atoms: it is kept by
        the protonation's and the charge's hashes, and a read meanwhile waits for it.
        """
        return self._volumes()[0]

    def _volumes(self) -> tuple[ChargeVolumes | None, tuple[str, str]]:
        # One read of the stored stages keys the table, the volumes and their text alike, so a
        # build that ends meanwhile cannot file one charge's volumes under another's hashes.
        stored = self.artefacts()
        protonation, charge = stored.get("protonation"), stored.get("charge")
        resolved = self.resolved()
        if protonation is None or charge is None or resolved is None:
            return None, ("", "")
        hashes = (protonation.hash, charge.hash)

        def read() -> ChargeVolumes | None:
            table = kept(
                ("table", protonation.hash),
                lambda: ProtonationTable.read(Path(protonation.payload[PAYLOAD_NAME])),
            )
            # A table that carries no charge deposits none to draw; any other refusal is a gate's.
            if not table.charge_e.any():
                return None
            return charge_volumes(table, resolved)

        with _VOLUMES_LOCK:
            return kept(("volumes", *hashes), read), hashes

    def volume_text(self, which: str) -> str | None:
        """Return one overlay volume as OpenDX text in angstroms, or None where none is drawn."""
        if which not in VOLUMES:
            raise InvalidValueError(f"The volume {which} is not one of {', '.join(VOLUMES)}.")
        shown, hashes = self._volumes()
        if shown is None:
            return None
        values = shown.full if which == "full" else shown.revolved
        return kept(
            ("dx", which, *hashes),
            lambda: dx_text(values, shown.origin_nm, shown.spacing_nm, digits=DX_DIGITS),
        )

    def pqr(self) -> Path | None:
        """Return the PQR file the model's charge reads its atoms from, or None."""
        case = self.case()
        if case is None or case.inputs.pqr is None or case.inputs.pqr.path is None:
            return None
        return Path(case.inputs.pqr.path)

    def table(self) -> ProtonationTable | None:
        """Return the stored protonation table the structure is drawn from, or None."""
        protonation = self.artefacts().get("protonation")
        if protonation is None:
            return None
        return kept(
            ("table", protonation.hash),
            lambda: ProtonationTable.read(Path(protonation.payload[PAYLOAD_NAME])),
        )


# -- what the two shells share --------------------------------------------------------------------

TOOLS: tuple[str, ...] = ("density", "outline", "charge")
"""Meso's tools, in their order."""
PORE_TOOLS: tuple[str, ...] = ("density", "outline")
"""The tools of stages 2 to 4, which a supplied outline leaves unbuilt."""
LAYERS: tuple[str, ...] = ("lattice", "deployed", "dielectric")
"""The charge map's layers: the stored lattice, the charge per element of the mesh, and the
solid fraction per element, which the dielectric blends the permittivities by."""
LAYER_QUANTITIES: dict[str, ChargeQuantity] = {"deployed": "charge", "dielectric": "chi"}
"""The quantity each layer drawn on the mesh reads from the run."""
COLOURINGS: tuple[str, ...] = ("charge", "chain", "moved", "changed", "variation")
"""What a Meso scene colours its residues by: their charge, their chain, an edit's moves, and
the molecular model's changed residues or variation over the frames, which a layer takes."""
IMAGE_TITLES = {
    "density": "Density section",
    "mean": "Mean",
    "cn_variance": "Cn variance",
    "raw_variance": "Raw variance",
}
"""Each picture Density and Outline draw, as a form names it."""
NEAR_LISTED = 5
"""The residues a point of the density names, the nearest first."""
MOVED_LISTED = 12
"""The residues each side of an edit a short list names, the most atoms first."""
OVERLAY_TITLES = {"full": "Charge in 3D", "revolved": "Azimuthal mean"}
"""The overlay's two volumes, as a form names them."""
MOVED_TITLES = {"out": "Into the water", "in": "Into the protein"}
"""The two ways an edit moves a residue's atoms across the outline."""

_SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def power(value: float) -> int:
    """Return the power of ten, a multiple of three, a number is typed against: 0 near unity."""
    if value <= 0 or 1e-2 <= value < 1e4:
        return 0
    return 3 * math.floor(math.log10(value) / 3)


def figures(value: float) -> str:
    """Return a number to three figures, or against a power of ten where it is far from unity."""
    return science(value) if power(abs(value)) else f"{value:.3g}".replace("-", "\u2212")


@dataclass(frozen=True)
class MesoLook:
    """What a Meso view shows of a model that no file holds: the tool, the picks and the scales.

    Parameters
    ----------
    image
        The picture Density or Outline draws; by default stage 2's section for Density and
        stage 3's mean for Outline.
    residue
        The residue picked, by the key it is named by.
    subunit
        Draw the first chain alone, its overlay cut to its wedge of the ring.
    overlay
        Each overlay volume drawn, with the level of its two isosurfaces, in e/nm^3.
    span
        How far the charge map's scale runs each side of zero, in the layer's unit; None opens on
        the layer's clip.
    point
        Density's point, ``(r_nm, z_nm)``, whose nearest residues *Residues* lists.
    probe
        Charge map's probe, ``(r_nm, z_nm)`` as placed, whose residues adding most charge
        density *Residues* lists.
    measured
        The checks the held edit's last measure failed, marked on the map.
    """

    tool: str = "density"
    image: str = ""
    residue: str = ""
    positive: Literal["blue", "red"] = "blue"
    subunit: bool = False
    overlay: tuple[tuple[str, float], ...] = ()
    layer: Literal["lattice", "deployed", "dielectric"] = "lattice"
    span: float | None = None
    point: tuple[float, float] | None = None
    probe: tuple[float, float] | None = None
    measured: tuple[Refusal, ...] = ()

    def __post_init__(self) -> None:
        """Refuse a tool Meso does not hold."""
        if self.tool not in TOOLS:
            raise InvalidValueError(
                f"Meso's tools are density, outline and charge, not {self.tool}."
            )

    @property
    def picture(self) -> str:
        """The picture Density or Outline draws: the one chosen, else the tool's own."""
        return self.image or ("density" if self.tool == "density" else "mean")


def _plain(value: float, unit: str) -> str:
    return f"{value:.3g}\u2009{unit}".strip()


# -- the atoms the molecule draws -----------------------------------------------------------------


@dataclass(frozen=True)
class Atoms:
    """The atoms a Meso molecule draws: the protonation table's, else the PQR's, else stage 1's.

    ``charged`` says whether they carry their charges: stage 1's atoms carry none.
    """

    table: ProtonationTable | None
    frame: PQRFrame | None
    charged: bool

    @property
    def held(self) -> bool:
        """Whether any atom is held to draw."""
        return self.table is not None or self.frame is not None


def _stage_one(model: MesoModel) -> PQRFrame | None:
    structure = model.artefacts().get("structure")
    if structure is None:
        return None

    def read() -> PQRFrame:
        import numpy as np

        ensemble = AlignedEnsemble.read(Path(structure.payload[ENSEMBLE_PAYLOAD]))
        count = ensemble.atoms
        return PQRFrame(
            name=ensemble.name,
            resname=ensemble.resname,
            chain=ensemble.chain,
            resid=ensemble.resid,
            icode=ensemble.icode,
            positions_A=np.asarray(ensemble.positions_nm[0], dtype=np.float64) * 10.0,
            charge_e=np.zeros(count),
            radius_A=np.zeros(count),
        )

    return kept(("stage-one", structure.hash), read)


def held_atoms(model: MesoModel) -> Atoms:
    """Return the atoms a model's molecule draws: protonated, else its PQR's, else stage 1's."""
    table = model.table()
    if table is not None:
        return Atoms(table, None, charged=True)
    frame = pqr_frame(model.pqr())
    if frame is not None:
        return Atoms(None, frame, charged=True)
    return Atoms(None, _stage_one(model), charged=False)


def scene_key(model: MesoModel) -> str:
    """Return a key of the atoms the molecule draws, which moves where they do; "" for none."""
    stored = model.artefacts()
    protonation = stored.get("protonation")
    if protonation is not None:
        return protonation.hash[:16]
    pqr = model.pqr()
    if pqr is not None and pqr.is_file():
        return f"pqr-{pqr.stat().st_mtime_ns}"
    structure = stored.get("structure")
    return "" if structure is None else f"structure-{structure.hash[:16]}"


def structure(model: MesoModel) -> str:
    """Return the model's atoms as PDB text: protonated, else its PQR's, else stage 1's."""
    atoms = held_atoms(model)
    if atoms.table is not None:
        return first_frame_pdb(atoms.table)
    return "" if atoms.frame is None else pqr_pdb(atoms.frame)


def molecular_model(model: MesoModel) -> MolecularModel | None:
    """Return the molecular model the pore is drawn from, a PQR model too; None for its own."""
    name = model.molecular()
    return None if name is None else MolecularModel(model.project, name, model.queue)


def layers_of(model: MesoModel) -> list[Layer]:
    """Return the layers the molecule is drawn in: its molecular model's, else one cartoon."""
    name = model.molecular()
    return [Layer()] if name is None else model.project.models.layers(name)


def layer_sets(model: MesoModel, look: MesoLook, layers: list[Layer]) -> list[list[str] | None]:
    """Return the keys of the residues each layer draws; None for everything or one chain.

    The charged residues are those of the atoms drawn, and the tool's the picked residue's
    copies; a name the atoms no longer hold draws nothing.
    """
    atoms = held_atoms(model)
    found: list[list[str] | None] = []
    for layer in layers:
        if layer.draws in ("all", "chain"):
            found.append(None)
        elif layer.draws == "charged":
            found.append(charged_residues(atoms.table, atoms.frame) if atoms.charged else [])
        elif layer.draws == "tool":
            picked = group(model, look.tool, look.residue)
            found.append([] if picked is None else list(picked[1]))
        else:
            try:
                found.append(named(layer.of, atom_residues(atoms.table, atoms.frame)))
            except InvalidValueError:
                found.append([])
    return found


def annotation(
    model: MesoModel, by: str, *, positive: Literal["blue", "red"] = "blue"
) -> list[dict[str, object]]:
    """Return one colour per residue: by its chain, its net charge, or the held edit's moves.

    ``moved`` colours every copy of each residue the held edit of the outline moves, each way;
    the rest take none.
    """
    if by not in COLOURINGS:
        raise InvalidValueError(f"A Meso molecule is coloured by charge, chain or moved, not {by}.")
    if by in ("changed", "variation"):
        # The molecular model's own colours: its edits, and its frames' spread.
        molecular = molecular_model(model)
        return [] if molecular is None else molecular_annotation(molecular, by)  # type: ignore[arg-type]
    atoms = held_atoms(model)
    if by == "chain":
        return chain_rows(atoms.table, atoms.frame)
    if by == "moved":
        moved, residue_atoms = model.moved(), model.residue_atoms()
        if moved is None or residue_atoms is None:
            return []
        out = {copy for key in moved.out for copy in residue_atoms.copies(key)}
        into = {copy for key in moved.in_ for copy in residue_atoms.copies(key)}
        return moved_rows(atoms.table, atoms.frame, out, into)
    if not atoms.charged:
        return []
    return charge_rows(atoms.table, atoms.frame, positive=positive)


def colouring(model: MesoModel, look: MesoLook) -> tuple[str, str]:
    """Return what the molecule is coloured by, and the held edit's stamp where it colours them."""
    if look.tool == "outline":
        editor, moved = model.editor(), model.moved()
        if editor is not None and moved is not None and (moved.out or moved.in_):
            # Another edit, another address: Mol* keeps what it read from one.
            return "moved", hashlib.sha256(repr(editor.vertices).encode()).hexdigest()[:12]
    if look.tool == "charge" and held_atoms(model).charged:
        return "charge", ""
    return "chain", ""


def scene_stamp(model: MesoModel, look: MesoLook) -> str:
    """Return a stamp of what the molecule draws, which changes where its drawing changes.

    The atoms' key, the charge's hash, which the overlay is computed from, and the held edit's
    stamp where the molecule colours its moves; "" where no atom is held.
    """
    key = scene_key(model)
    if not key:
        return ""
    charge = model.artefacts().get("charge")
    if charge is not None:
        key = f"{key}-{charge.hash[:12]}"
    _, edit = colouring(model, look)
    return f"{key}-{edit}" if edit else key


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
    layers = layers_of(model)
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


def failed_places(
    model: MesoModel, look: MesoLook, text: Callable[[float, str], str] = _plain
) -> tuple[Failed, ...]:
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
        worded = said(refusal, text)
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


def places(
    model: MesoModel, look: MesoLook, drawn: Plane, text: Callable[[float, str], str] = _plain
) -> tuple[Place, ...]:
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
        for k, each in enumerate(failed_places(model, look, text))
    ]
    return tuple(found)


def plane(model: MesoModel, look: MesoLook, text: Callable[[float, str], str] = _plain) -> Plane:
    """Return what a Meso tool's map draws, the residue picked marked and each failed check's place.

    Density and Outline draw in stage 1's frame; Charge map draws the lattice or the deployed
    charge in the model's frame. ``text`` shows a number in a check's title.

    Raises
    ------
    InvalidValueError
        If the picture is not one the tool draws.
    """
    failed = failed_places(model, look, text)
    if look.tool != "charge":
        if look.picture not in (STAGE_THREE if look.tool == "outline" else IMAGES):
            raise InvalidValueError(
                f"The {look.tool} tool draws {', '.join(IMAGE_TITLES)}, not {look.picture}."
            )
        atoms = model.residue_atoms() if look.residue else None
        markers = [] if atoms is None else atoms.markers(look.residue)
        level = isolevel(model) if look.tool == "outline" else None
        lines = isolevel_lines(model) if level is not None else NO_CONTOUR
        return section_plane(
            model,
            look.tool,
            image=look.picture,
            marked=(atoms.group(look.residue), markers) if atoms and markers else None,
            failed=failed,
            isolevel=None if level is None or isinstance(lines, str) else (level, lines),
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
    return charge_plane(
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
    )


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
            f"Derived from the outline: the solid fraction falls from 1 to 0 across "
            f"{figures(float(width)) if isinstance(width, int | float) else width} nm at the "
            "protein's surface."
        )
        if held:
            keeps = "keeps" if len(held) == 1 else "keep"
            source += f" The {listed(held, 'and')} {keeps} a solid fraction of 1."
    else:
        source = "Read from the supplied solid fraction."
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
        return f"{MODEL_BLOCKED}, so nothing is drawn. The pane says why."
    if model.running_stage() is not None:
        return "A build is running: the view draws the model when it ends."
    return "No charge is built: build the charge map to draw it."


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
            f"The scale opens on {figures(clip)} {unit}, the {CLIP_PERCENTILE:g}th percentile of "
            f"the charge's size. The largest is {figures(largest)} {unit}."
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
    "producer": "Lattice against the net charge",
    "consumer": "Mesh against the lattice",
    "quadrature agreement": "Mesh against a finer quadrature",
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
    """One figure of the conservation record: its name, its value and its unit's symbol."""

    name: str
    value: float
    unit: str


_FIGURES = (
    ("q_net_e", "Net charge"),
    ("q_grid_e", "On the lattice"),
    ("q_mesh_e", "On the mesh"),
    ("axis_guard_deficit_e", "Lost at the axis guard"),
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
        shown.append(Figure("Boundary ring, of the interior's largest", ratio, ""))
    materials = found.get("material_charge_e")
    if isinstance(materials, Mapping):
        for material, charge in materials.items():
            value = _finite(charge)
            if value is not None:
                shown.append(Figure(f"In {material}", value, "e"))
    share = found.get("solid_share")
    held = _finite(share.get("solid_share")) if isinstance(share, Mapping) else None
    if held is not None:
        shown.append(Figure("Charge whose atoms lie in the solid", 100.0 * held, "%"))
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


def group(model: MesoModel, tool: str, key: str) -> tuple[str, tuple[str, ...]] | None:
    """Return the key a residue is named by and its copies' keys, or None where none is.

    Charge map names the charged residues of the deposit; Density and Outline the atoms'.
    """
    if not key:
        return None
    if tool == "charge":
        charges = model.charges()
        if charges is None or key not in charges:
            return None
        return charges.group(key), charges.copies(key)
    atoms = model.residue_atoms()
    if atoms is None or not atoms.copies(key):
        return None
    return atoms.group(key), atoms.copies(key)


def near(model: MesoModel, r_nm: float, z_nm: float) -> list[tuple[str, float]]:
    """Return the residues whose atoms stage 2 smears nearest a point, in kernel widths.

    The section's x is r on its right half; its left half is the same pore, so ``abs(r)``. Each
    residue is named as the molecule and the map name it, by the protonation's atoms.
    """
    atoms = model.density_atoms()
    if atoms is None:
        return []
    found = atoms.nearest(abs(r_nm), z_nm, NEAR_LISTED)
    # Stage 1's atoms may hold a copy the protonation lacks, which would name the residue apart.
    named = model.residue_atoms()
    return found if named is None else [(named.group(key), widths) for key, widths in found]


def _names(model: MesoModel) -> Callable[[str], str]:
    atoms = model.residue_atoms()
    if atoms is not None:
        return atoms.name
    frame = held_atoms(model).frame
    if frame is None:
        return lambda key: ""
    letters = chain_letters(frame.chain.tolist())
    named = {
        residue_key(letters[str(chain)], int(resid), str(icode)): str(name).strip()
        for chain, resid, icode, name in frame.residues()
    }
    return lambda key: named.get(key, "")


@dataclass(frozen=True)
class ResidueRow:
    """One row of *Residues*: the key it picks, none for a row that picks nothing, and its cells."""

    key: str | None
    cells: tuple[str | float, ...]


@dataclass(frozen=True)
class Residues:
    """*Residues* for one tool: its columns, each number's unit, its rows and its note.

    ``note`` says why the table holds no row; ``filter`` puts a box over a long table.
    """

    columns: tuple[str, ...]
    units: tuple[str, ...]
    rows: tuple[ResidueRow, ...]
    note: str = ""
    filter: bool = False
    title: str = "Residues"


DENSITY_COLUMNS = ("Residue", "Distance (kernel widths)")
OUTLINE_COLUMNS = ("Residue", "Moved", "Copies", "Atoms", "Charge per copy")
CHARGE_COLUMNS = ("Residue", "Charge per copy", "Copies")
PROBE_COLUMNS = ("Residue", "Density", "Share")
PROBE_LISTED = 5
"""How many residues adding most charge density at Charge map's probe *Residues* lists."""
DENSITY_UNIT = "e nm\N{SUPERSCRIPT MINUS}\N{SUPERSCRIPT THREE}"


def residues(model: MesoModel, look: MesoLook) -> Residues:
    """Return *Residues* for the tool shown: near Density's point, the edit's or the charge's.

    Density lists the residues whose atoms reach its point first, nearest first; Outline the
    residues the held edit moves across the outline, most atoms first, each way; Charge map
    every charged residue, named once with its copies.
    """
    if look.tool == "density":
        return _near_rows(model, look)
    if look.tool == "outline":
        return _moved_rows(model)
    charges = model.charges()
    if look.probe is not None and charges is not None:
        return _probe_rows(model, charges, look.probe)
    return _charge_rows(model)


def charge_probe(model: MesoModel, r_nm: float, z_nm: float) -> ChargeProbe | None:
    """Return the charge density at a point of Charge map and the residues adding most of it."""
    charges = model.charges()
    return None if charges is None else charges.probe(r_nm, z_nm, PROBE_LISTED)


def _probe_rows(model: MesoModel, charges: ResidueCharges, point: tuple[float, float]) -> Residues:
    found = charges.probe(*point, PROBE_LISTED)
    rows = [
        ResidueRow(
            key,
            (
                f"{key} {charges.name(key)}".strip(),
                density,
                "" if share is None else 100.0 * share,
            ),
        )
        for key, density, share in found.rows
    ]
    if found.others_share:
        rows.append(ResidueRow(None, ("Others", found.others_e_nm3, 100.0 * found.others_share)))
    note = "" if rows else "No charged atom reaches the probe."
    return Residues(
        PROBE_COLUMNS,
        ("", DENSITY_UNIT, "%"),
        tuple(rows),
        note,
        title="Residues at the probe",
    )


def _near_rows(model: MesoModel, look: MesoLook) -> Residues:
    if "density" not in model.walked():
        note = "This model draws no density, so no atom is named near a point."
    elif "density" not in model.artefacts():
        note = "Build the density to name the residues near a point."
    elif look.point is None:
        note = (
            "Probe a point of the map to name the residues whose atoms reach it first at any "
            "angle about the axis. Each has its distance in its own atom's kernel width."
        )
    else:
        name = _names(model)
        rows = tuple(
            ResidueRow(key, (f"{key} {name(key)}".strip(), widths))
            for key, widths in near(model, *look.point)
        )
        note = "" if rows else "No atom is near the point."
        return Residues(DENSITY_COLUMNS, ("", ""), rows, note)
    return Residues(DENSITY_COLUMNS, ("", ""), (), note)


def _moved_rows(model: MesoModel) -> Residues:
    units = ("", "", "", "", "e")
    atoms, moved = model.residue_atoms(), model.moved()
    if atoms is None or moved is None:
        note = "Edit the outline to list the residues the edit moves across it."
        return Residues(OUTLINE_COLUMNS, units, (), note)
    rows = []
    for which, counted in (("out", moved.out), ("in", moved.in_)):
        for key, count in sorted(counted.items(), key=lambda row: -row[1].atoms):
            cells = (
                f"{key} {atoms.name(key)}".strip(),
                MOVED_TITLES[which],
                float(len(atoms.copies(key))),
                float(count.atoms),
                float(count.charge_e),
            )
            rows.append(ResidueRow(key, cells))
    note = "" if rows else "No atom crosses the outline either way."
    return Residues(OUTLINE_COLUMNS, units, tuple(rows), note)


def _charge_rows(model: MesoModel) -> Residues:
    units = ("", "e", "")
    charges = model.charges()
    if charges is None:
        note = (
            "Correct the value the form names, then build the charge."
            if model.problem() is not None
            else "Build the charge map to list its residues."
            if model.artefacts().get("charge") is None
            else "The charge does not come from a structure, so no residue is listed."
        )
        return Residues(CHARGE_COLUMNS, units, (), note)
    rows = tuple(
        ResidueRow(key, (f"{key} {name}", float(charge_e), float(copies)))
        for key, name, charge_e, copies in charges.residues()
    )
    return Residues(CHARGE_COLUMNS, units, rows, filter=True)


# -- the overlay and the deployed charge ----------------------------------------------------------


@dataclass
class Overlay:
    """The overlay a view draws: each volume shown at its level, for the charge it was read from.

    ``peaks`` and ``levels`` are each volume's largest magnitude and the level it opens on, None
    until the volumes are read.
    """

    charge: str | None = None
    shown: dict[str, float] = field(default_factory=dict)
    peaks: dict[str, float] | None = None
    levels: dict[str, float] | None = None

    def held(self, model: MesoModel) -> None:
        """Clear the overlay where the charge it was read from is no longer the model's."""
        charge = model.artefacts().get("charge")
        digest = None if charge is None else charge.hash
        if digest != self.charge:
            self.charge = digest
            self.shown.clear()
            self.peaks = self.levels = None

    def read(self, volumes: ChargeVolumes) -> None:
        """Take each volume's largest magnitude and the level it opens on."""
        self.peaks = {volume: volumes.peak(volume) for volume in OVERLAY_TITLES}
        self.levels = {volume: volumes.level(volume) for volume in OVERLAY_TITLES}

    def show(self, which: str, on: bool) -> None:
        """Show a volume at the level it opens on, or hide it."""
        if not on:
            self.shown.pop(which, None)
        elif self.levels is not None:
            self.shown[which] = self.levels[which]

    def drawn(self) -> tuple[tuple[str, float], ...]:
        """Return each volume shown with its level, as :class:`MesoLook` takes them."""
        return tuple(self.shown.items())


# The deployed charge's and solid fraction's drawings, one per run record and quantity, kept for
# the server's life: a window that closes while one draws does not start it again.
_RENDERS: dict[tuple[Path, ChargeQuantity], RenderProcess] = {}


def start_render(model: MesoModel, quantity: ChargeQuantity = "charge") -> RenderProcess | None:
    """Start drawing the deployed charge or ``chi`` of the model's record, unless drawn or drawing.

    Returns the drawing of the record, None where the model has no record or, for ``chi``, its
    charge holds no solid fraction.
    """
    record = model.charge_record()
    if record is None or (quantity == "chi" and model.solid_fraction() is None):
        return None
    held = _RENDERS.get((record, quantity))
    drawn = model.elements(quantity) is not None
    if drawn or (held is not None and (held.running or not held.answered)):
        return held
    store = model.project.root / STORE_FOLDER
    process = RenderProcess(ChargeRequest(run=str(record), quantity=quantity, store=str(store)))
    process.start()
    _RENDERS[record, quantity] = process
    return process


def render_of(model: MesoModel, quantity: ChargeQuantity = "charge") -> RenderProcess | None:
    """Return the drawing of the deployed charge or ``chi`` of the model's record, or None."""
    record = model.charge_record()
    return None if record is None else _RENDERS.get((record, quantity))


def forget_renders(root: Path) -> None:
    """End and forget every drawing of a run record of the project at ``root``."""
    # A copy: a read in another thread may start a drawing meanwhile.
    for key in [key for key in list(_RENDERS) if key[0].is_relative_to(root)]:
        process = _RENDERS.pop(key, None)
        if process is not None:
            process.terminate()


def cancel_render(model: MesoModel, quantity: ChargeQuantity = "charge") -> bool:
    """End the drawing of the model's record and forget it; say whether one was held.

    A drawing cancelled is started again only when its layer is chosen again.
    """
    record = model.charge_record()
    process = None if record is None else _RENDERS.pop((record, quantity), None)
    if process is None:
        return False
    process.terminate()
    return True
