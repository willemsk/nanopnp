"""The fields as files: the documents, the exports and the lattice kept with the artefact."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import yaml

from nanopnp.charge.dielectric import DERIVED_SOURCE
from nanopnp.charge.fields import (
    CANONICAL_UNITS,
    DEFAULT_AXIS_CUTOFF_NM,
    FIELD_SCHEMA,
    FieldDocument,
    load_document,
)
from nanopnp.charge.kernel import KERNEL_ID, KernelLattice
from nanopnp.charge.stage.resolved import EPS_R_PAYLOAD, derived_parameters
from nanopnp.core.errors import ComputedValueError, InvalidValueError, UnknownNameError
from nanopnp.core.hashing import Canonicalisable, file_hash
from nanopnp.density.grid import read_grid, write_grid
from nanopnp.io.artefact import Artefact, StageInputs
from nanopnp.io.store import atomic_write_bytes

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.density.grid import RadialGrid
    from nanopnp.io.resolved import ResolvedCase

CHARGE_PAYLOAD = "charge"
"""The payload key of the charge's lattice ``.npz``: the archival copy of a supplied
field, or the export lattice of a deposited one."""

CHARGE_DOCUMENT_PAYLOAD = "charge_document"
"""The payload key of a deposited charge's ``nanopnp/field/v0.5`` document."""

DEPOSIT_PROVENANCE = "nanopnp stage 7: PHY-16 steps 4-6, deposited (WP28)"
"""``provenance.source`` of the exported field document."""


def _field_document(lattice: KernelLattice, data: Path) -> FieldDocument:
    grid = lattice.grid
    return FieldDocument.model_validate(
        {
            "schema": FIELD_SCHEMA,
            "name": "deposited fixed charge",
            "quantity": "areal_charge_density",
            "units": "C/m^2",
            "provenance": {
                "source": DEPOSIT_PROVENANCE,
                "notes": (
                    f"{KERNEL_ID}, {lattice.atoms.count} charged atoms over "
                    f"{lattice.atoms.frames} frames, spacing {lattice.spacing_nm:g} nm, model "
                    f"frame shifted by {lattice.atoms.shift_z_nm:g} nm"
                ),
            },
            "data": {"path": data.name, "format": "npz", "sha256": file_hash(data)},
            "grid": {
                "origin_nm": list(grid.origin_nm),
                "spacing_nm": list(grid.spacing_nm),
                "shape": list(grid.shape),
            },
            "axis_cutoff_nm": DEFAULT_AXIS_CUTOFF_NM,
            "q_net_e": lattice.atoms.q_net_e(),
            "model_frame_centre_z_nm": lattice.atoms.shift_z_nm,
        }
    )


def _document_text(document: FieldDocument) -> str:
    return yaml.safe_dump(
        document.model_dump(mode="json", by_alias=True, exclude_none=True), sort_keys=False
    )


def write_field_document(lattice: KernelLattice, data: Path, path: Path) -> Path:
    """Write the export lattice's field document to path, naming data beside it."""
    path.write_text(_document_text(_field_document(lattice, data)), encoding="utf-8")
    return path


def export_charge(artefact: Artefact, path: Path) -> tuple[Path, ...]:
    """Write stage 7's charge to path in the format its suffix names; return the files."""
    if CHARGE_PAYLOAD not in artefact.payload:
        raise UnknownNameError(
            "Stage 7's artefact carries no charge lattice. The run supplied inputs.eps_r or "
            "derived its solid fraction from charge.dielectric_transition_nm, and has no "
            "charge.",
            case_paths=("inputs.eps_r", "charge.dielectric_transition_nm"),
        )
    source = Path(artefact.payload[CHARGE_PAYLOAD])
    if path.suffix.lower() != ".yaml":
        return (_export_lattice(source, path),)
    if CHARGE_DOCUMENT_PAYLOAD not in artefact.payload:
        raise UnknownNameError(
            "Stage 7's artefact carries no field document. Its charge was supplied through "
            "inputs.charge, whose own document is the one to keep.",
            case_paths=("inputs.charge",),
        )
    data = path.with_suffix(".npz")
    stored = load_document(Path(artefact.payload[CHARGE_DOCUMENT_PAYLOAD]))
    if stored.data is None:  # the stage writes ``data:``, never ``form:``
        raise ComputedValueError("Stage 7's field document names no data file to export beside it.")
    document = stored.model_copy(
        update={"data": stored.data.model_copy(update={"path": Path(data.name)})}
    )
    # Each file through a sibling and a rename, as every other export is written
    # (cli/export.py): a failure leaves the file that was there, never a torn one.
    atomic_write_bytes(data, source.read_bytes())
    atomic_write_bytes(path, _document_text(document).encode("utf-8"))
    return (data, path)


def _export_lattice(source: Path, path: Path) -> Path:
    grid = read_grid(source, format="npz")
    partial = path.with_name(f".{path.stem}.partial{path.suffix}")
    try:
        write_grid(grid, partial)
        partial.replace(path)
    finally:
        partial.unlink(missing_ok=True)
    return path


SOLID_FRACTION_PROVENANCE = "nanopnp stage 7: the solid fraction the solve read"
"""``provenance.source`` of an exported solid fraction's field document."""


def export_solid_fraction(artefact: Artefact, path: Path) -> tuple[Path, ...]:
    """Write stage 7's solid fraction to path in the format its suffix names; return the files.

    A ``.yaml`` path writes a ``solid_fraction`` field document and its ``.npz`` beside it; a
    derived fraction's document names its transition and the solids it holds at 1.

    Raises
    ------
    UnknownNameError
        The artefact carries no solid fraction.
    """
    if EPS_R_PAYLOAD not in artefact.payload:
        raise UnknownNameError(
            "Stage 7's artefact carries no solid fraction. The case neither supplies "
            "inputs.eps_r nor derives it from charge.dielectric_transition_nm.",
            case_paths=("inputs.eps_r", "charge.dielectric_transition_nm"),
        )
    source = Path(artefact.payload[EPS_R_PAYLOAD])
    if path.suffix.lower() != ".yaml":
        return (_export_lattice(source, path),)
    data = path.with_suffix(".npz")
    atomic_write_bytes(data, source.read_bytes())
    document = _solid_fraction_document(artefact, read_grid(source, format="npz"), data)
    atomic_write_bytes(path, _document_text(document).encode("utf-8"))
    return (data, path)


def _solid_fraction_document(artefact: Artefact, grid: RadialGrid, data: Path) -> FieldDocument:
    fields = artefact.parameters.get("fields")
    entry = fields.get("eps_r") if isinstance(fields, Mapping) else None
    recorded = artefact.summary.get("eps_r")
    if isinstance(entry, Mapping) and entry.get("source") == DERIVED_SOURCE:
        held = entry.get("held_at_one")
        solids = ", ".join(str(name) for name in held) if isinstance(held, list) else ""
        notes = (
            f"derived from the region, transition_nm {entry.get('transition_nm')}, "
            f"held_at_one: {solids or 'none'}; outside its lattice every solid but those reads 0"
        )
    elif isinstance(recorded, Mapping) and recorded.get("document") is not None:
        notes = f"supplied through inputs.eps_r, {recorded['document']}"
    else:
        notes = "supplied through inputs.eps_r"
    return FieldDocument.model_validate(
        {
            "schema": FIELD_SCHEMA,
            "name": "solid fraction",
            "quantity": "solid_fraction",
            "units": "1",
            "provenance": {"source": SOLID_FRACTION_PROVENANCE, "notes": notes},
            "data": {"path": data.name, "format": "npz", "sha256": file_hash(data)},
            "grid": {
                "origin_nm": list(grid.origin_nm),
                "spacing_nm": list(grid.spacing_nm),
                "shape": list(grid.shape),
            },
        }
    )


@dataclass(frozen=True)
class BlockMeans:
    """A stored lattice's weighted mean over each block of ``block x block`` nodes.

    Parameters
    ----------
    means
        Each block's mean, (rows, columns) as the lattice's values; a block of zero weight, as
        the axis column of a volume density, holds its plain mean.
    areas
        Each block's weight, ``A_p``, in m^2 (m^3 for a volume density).
    integral_C
        ``sum_p mean_p A_p``, in coulombs for a charge density.
    r_nm, z_nm
        The blocks' centres.
    """

    means: np.ndarray
    areas: np.ndarray
    integral_C: float
    r_nm: np.ndarray
    z_nm: np.ndarray
    block: int


def _block_starts(values: np.ndarray, block: int) -> tuple[np.ndarray, np.ndarray]:
    import numpy as np

    return np.arange(0, values.shape[0], block), np.arange(0, values.shape[1], block)


def _block_sums(
    values: np.ndarray, weights_z: np.ndarray, weights_r: np.ndarray, block: int
) -> tuple[np.ndarray, np.ndarray]:
    import numpy as np

    starts_z, starts_r = _block_starts(values, block)
    weighted = values * weights_z[:, None] * weights_r[None, :]
    sums = np.add.reduceat(np.add.reduceat(weighted, starts_z, axis=0), starts_r, axis=1)
    areas = np.outer(np.add.reduceat(weights_z, starts_z), np.add.reduceat(weights_r, starts_r))
    return sums, areas


def _plain_means(values: np.ndarray, block: int) -> np.ndarray:
    import numpy as np

    starts_z, starts_r = _block_starts(values, block)
    counts = np.outer(
        np.diff(np.append(starts_z, values.shape[0])), np.diff(np.append(starts_r, values.shape[1]))
    )
    plain: np.ndarray = (
        np.add.reduceat(np.add.reduceat(values, starts_z, axis=0), starts_r, axis=1) / counts
    )
    return plain


@dataclass(frozen=True)
class StoredLattice:
    """The charge lattice stage 7's artefact carries, as it is stored."""

    grid: RadialGrid
    quantity: str
    units: str

    def weights_m(self) -> tuple[np.ndarray, np.ndarray]:
        """Return the trapezoid weights along z and r, in metres."""
        import numpy as np

        weights_z = self.grid.trapezium_weights("z") * 1e-9
        weights_r = self.grid.trapezium_weights("r") * 1e-9
        if self.quantity != "areal_charge_density":
            weights_r = weights_r * (2.0 * np.pi * self.grid.r_nm * 1e-9)
        return weights_z, weights_r

    def block_means(self, block: int) -> BlockMeans:
        """Return the lattice's weighted mean over each block of ``block x block`` nodes.

        A last block along an axis holds the nodes left over. Raises InvalidValueError for a
        block under one node.
        """
        import numpy as np

        if block < 1:
            raise InvalidValueError(f"The block is {block}. A block is at least one node wide.")
        values = self.grid.values
        weights_z, weights_r = self.weights_m()
        sums, areas = _block_sums(values, weights_z, weights_r, block)
        carried = areas > 0.0
        means = np.divide(sums, areas, out=np.zeros_like(sums), where=carried)
        if not carried.all():
            # A zero-weight block carries no charge and is drawn at its plain mean; only then is
            # the lattice summed a second time.
            means = np.where(carried, means, _plain_means(values, block))
        step_r, step_z = self.grid.spacing_nm
        origin_r, origin_z = self.grid.origin_nm
        rows, columns = means.shape
        return BlockMeans(
            means=means,
            areas=areas,
            integral_C=float(np.sum(sums)),
            r_nm=origin_r + 0.5 * (block - 1) * step_r + block * step_r * np.arange(columns),
            z_nm=origin_z + 0.5 * (block - 1) * step_z + block * step_z * np.arange(rows),
            block=block,
        )


def stored_lattice(artefact: Artefact) -> StoredLattice | None:
    """Return the charge lattice a stage-7 artefact carries, or None."""
    if CHARGE_PAYLOAD not in artefact.payload:
        return None
    grid = read_grid(Path(artefact.payload[CHARGE_PAYLOAD]), format="npz")
    if CHARGE_DOCUMENT_PAYLOAD in artefact.payload:
        quantity = load_document(Path(artefact.payload[CHARGE_DOCUMENT_PAYLOAD])).quantity
    else:
        record = artefact.summary.get("charge")
        if not isinstance(record, dict) or not isinstance(record.get("quantity"), str):
            raise ComputedValueError(
                "Stage 7's artefact carries a charge lattice but records no quantity."
            )
        quantity = str(record["quantity"])
    return StoredLattice(grid=grid, quantity=quantity, units=CANONICAL_UNITS[quantity])


def _region(resolved: ResolvedCase, inputs: StageInputs) -> Artefact | None:
    return inputs.require("region") if resolved.derives_eps_r else None


def _derived_entries(
    resolved: ResolvedCase, region: Artefact | None
) -> tuple[dict[str, Canonicalisable], dict[str, str]]:
    if region is None:
        return {}, {}
    return {"eps_r": derived_parameters(resolved)}, {"region": region.hash}
