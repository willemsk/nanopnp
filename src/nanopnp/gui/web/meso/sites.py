"""The residues near a point of the map, near the outline, or that add most charge."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from nanopnp.gui.web.meso.atoms import MesoLook, held_atoms
from nanopnp.gui.web.meso.model import MesoModel
from nanopnp.plot.data import ChargeProbe, ResidueCharges, chain_letters, residue_key

NEAR_LISTED = 5
"""The residues a point of the density names, the nearest first."""
MOVED_TITLES = {"out": "Into the water", "in": "Into the protein"}
"""The two ways an edit moves a residue's atoms across the outline."""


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
        note = "This model has no density map, so atoms near a point cannot be listed."
    elif "density" not in model.artefacts():
        note = "Build the density to list the residues near a point."
    elif look.point is None:
        note = (
            "Probe a point on the map to list the residues with the nearest atoms, at any angle "
            "around the axis. Each distance is in kernel widths of the residue's own atom."
        )
    else:
        name = _names(model)
        rows = tuple(
            ResidueRow(key, (f"{key} {name(key)}".strip(), widths))
            for key, widths in near(model, *look.point)
        )
        note = "" if rows else "No atoms near this point."
        return Residues(DENSITY_COLUMNS, ("", ""), rows, note)
    return Residues(DENSITY_COLUMNS, ("", ""), (), note)


def _moved_rows(model: MesoModel) -> Residues:
    units = ("", "", "", "", "e")
    atoms, moved = model.residue_atoms(), model.moved()
    if atoms is None or moved is None:
        note = "Edit the outline to list the residues that it moves in or out of the protein."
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
    note = "" if rows else "No atoms cross the outline."
    return Residues(OUTLINE_COLUMNS, units, tuple(rows), note)


def _charge_rows(model: MesoModel) -> Residues:
    units = ("", "e", "")
    charges = model.charges()
    if charges is None:
        note = (
            "Correct the value marked in the form, then build the charge map."
            if model.problem() is not None
            else "Build the charge map to list its residues."
            if model.artefacts().get("charge") is None
            else "The charge does not come from a structure, so there are no residues to list."
        )
        return Residues(CHARGE_COLUMNS, units, (), note)
    rows = tuple(
        ResidueRow(key, (f"{key} {name}", float(charge_e), float(copies)))
        for key, name, charge_e, copies in charges.residues()
    )
    return Residues(CHARGE_COLUMNS, units, rows, filter=True)
