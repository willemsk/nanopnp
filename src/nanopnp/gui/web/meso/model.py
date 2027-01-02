"""A continuum model in Meso: what is read of its pore, its density and its charge."""

from __future__ import annotations

import dataclasses
import math
import threading
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar

from nanopnp.api.project import own_outline
from nanopnp.charge.protonation import PAYLOAD_NAME, ProtonationTable
from nanopnp.charge.stage import stored_lattice
from nanopnp.core.errors import InvalidValueError, Refusal, UnknownNameError, refusal_of
from nanopnp.density.grid import dx_text
from nanopnp.gui.charge import ChargeMap, ConservationView, charge_image
from nanopnp.gui.render import ELEMENTS_FILENAMES, VIEWER_DIRNAME
from nanopnp.gui.web.builds import REFUSED, relative
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.fields import value_in
from nanopnp.gui.web.numbers import science
from nanopnp.gui.web.study import STAGES, charge_record
from nanopnp.io.case_paths import schema_default
from nanopnp.io.project import STORE_FOLDER
from nanopnp.io.runs import RUN_RECORD_FILENAME, held_record
from nanopnp.plot.data import (
    ChargeVolumes,
    DensityAtoms,
    Moved,
    ResidueAtoms,
    ResidueCharges,
    charge_volumes,
    colour_scale,
)
from nanopnp.post.deployed import ChargeQuantity, ElementMeans

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.case import Case
    from nanopnp.api.solver import RunRequest
    from nanopnp.io.resolved import ResolvedCase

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
SMOOTHING = "geometry.contour.smoothing"
SPLINE = "geometry.contour.spline"
TOLERANCE = "geometry.contour.simplify_tol_nm"
# Why one of the spline's switch and the two values that it cannot stand beside is not set.
SPLINE_ON = "Not used while Spline is on."
SPLINE_OFF_FIRST = "Turn Spline off first."
TAUBIN_FIRST = "Set Smoothing to taubin first."
TOLERANCE_FIRST = "Reset Tolerance first."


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

    def splined(self) -> bool:
        """Return whether the model draws its outline by the spline."""
        return value_in(self.written(), SPLINE) is True

    def spline_held(self, path: str) -> str | None:
        """Return why the spline's switch, or the tolerance beside it, is not set now, else None.

        The two are never set so that the case is refused. A file that already holds both keeps
        the tolerance and the switch open, so that either one can be put right.
        """
        if path not in (SPLINE, TOLERANCE):
            return None
        body = self.written()
        tolerance = value_in(body, TOLERANCE)
        changed = tolerance is not None and tolerance != schema_default(TOLERANCE)[1]
        if path == TOLERANCE:
            return SPLINE_ON if self.splined() and not changed else None
        if self.splined():
            return None
        if value_in(body, SMOOTHING) == "none":
            return TAUBIN_FIRST
        return TOLERANCE_FIRST if changed else None

    def held(self, path: str) -> bool:
        """Return whether a value is shown but not set, as the spline's switch and tolerance."""
        return super().held(path) or self.spline_held(path) is not None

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


LAYERS: tuple[str, ...] = ("lattice", "deployed", "dielectric")
"""The charge map's layers: the stored lattice, the charge per element of the mesh, and the
solid fraction per element, which the dielectric blends the permittivities by."""


def power(value: float) -> int:
    """Return the power of ten, a multiple of three, a number is typed against: 0 near unity."""
    if value <= 0 or 1e-2 <= value < 1e4:
        return 0
    return 3 * math.floor(math.log10(value) / 3)


def figures(value: float) -> str:
    """Return a number to three figures, or against a power of ten where it is far from unity."""
    return science(value) if power(abs(value)) else f"{value:.3g}".replace("-", "\u2212")
