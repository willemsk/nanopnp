"""The overlay's two volumes, rendered in a process of their own."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from nanopnp.gui.render import ChargeRequest, RenderProcess
from nanopnp.gui.web.meso.model import MesoModel
from nanopnp.io.project import STORE_FOLDER
from nanopnp.plot.data import ChargeVolumes
from nanopnp.post.deployed import ChargeQuantity

OVERLAY_TITLES = {"full": "Charge in 3D", "revolved": "Azimuthal mean"}
"""The overlay's two volumes, as a form names them."""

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
