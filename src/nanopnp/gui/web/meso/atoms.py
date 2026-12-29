"""The atoms that Meso's molecule draws, with their layers, colours and stamps."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from nanopnp.charge.pqr import PQRFrame
from nanopnp.charge.protonation import ProtonationTable
from nanopnp.core.errors import InvalidValueError, Refusal
from nanopnp.gui.web.layers import named
from nanopnp.gui.web.meso.model import MesoModel, kept
from nanopnp.gui.web.molecular import MolecularModel
from nanopnp.gui.web.molview import annotation as molecular_annotation
from nanopnp.gui.web.molview import (
    atom_residues,
    chain_rows,
    charge_rows,
    charged_residues,
    first_frame_pdb,
    moved_rows,
    pqr_frame,
    pqr_pdb,
)
from nanopnp.io.project import Layer
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble

if TYPE_CHECKING:  # pragma: no cover - annotations only
    pass

# -- what the two shells share --------------------------------------------------------------------

TOOLS: tuple[str, ...] = ("density", "outline", "charge")
"""Meso's tools, in their order."""
COLOURINGS: tuple[str, ...] = ("charge", "chain", "moved", "changed", "variation")
"""What a Meso scene colours its residues by: their charge, their chain, an edit's moves, and
the molecular model's changed residues or variation over the frames, which a layer takes."""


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
