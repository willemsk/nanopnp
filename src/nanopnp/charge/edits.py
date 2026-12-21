"""Charge edits: PROPKA's titratable groups, an edited table, and its difference from its parent."""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING

import yaml
from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.errors import EXIT_CASE, NanopnpError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.paths import charge_data_file
from nanopnp.density.radii import ACID_PATCHES
from nanopnp.io.case import CaseDocument, CaseValidationError, Charge
from nanopnp.io.resolved import ResolvedEdit
from nanopnp.structure.protonated import ProtonationTable, parent_residue

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

CHARGE_TOLERANCE_E = 1e-12
"""Below this a charge counts as unchanged: both tables read the same four-decimal charges."""

RADIUS_TOLERANCE_NM = 1e-12
"""Below this a radius counts as unchanged."""

POSITION_TOLERANCE_NM = 1e-9
"""Below this a coordinate counts as unchanged: the table rounds them to 1e-4 nm (0.001 Å)."""


class EditError(NanopnpError):
    """A residue edit that names a residue or group atoms the table does not hold."""

    exit_code = EXIT_CASE


class TitratableGroups(BaseModel):
    """The titratable groups PROPKA 3.5.1 defines, by parent residue name."""

    model_config = ConfigDict(frozen=True, populate_by_name=True)

    schema_id: str = Field(alias="schema")
    source: dict[str, object]
    anchors: dict[str, str]
    groups: dict[str, tuple[str, ...]]

    @classmethod
    def load(cls) -> TitratableGroups:
        """Read the shipped titratable-groups data file."""
        raw = yaml.safe_load(charge_data_file("titratable_groups.yaml").read_text(encoding="utf-8"))
        return cls.model_validate(raw)

    def has_group(self, residue: str) -> bool:
        """Return whether a parent residue name, such as ``ASP``, carries a titratable group."""
        return residue in self.groups


def variant_parent(name: str) -> str | None:
    """Return the parent that a protonation-variant name such as ``HSD`` stands for, or None."""
    parent = parent_residue(name)
    return parent if parent != name else None


def edit_records(edits: Sequence[ResolvedEdit]) -> list[Canonicalisable]:
    """Return the edits as the plain records a table header and a summary carry."""
    return [
        {
            "residue": f"{edit.parent} {edit.resid}{edit.icode}",
            "kind": edit.kind,
            "value": edit.value,
        }
        for edit in edits
    ]


def _refuse_unowned(table: ProtonationTable, owner: np.ndarray) -> None:
    unowned = (owner < 0).nonzero()[0]
    if len(unowned):
        atom = int(unowned[0])
        frame = int((table.frame_offsets[1:] <= atom).sum())
        raise EditError(
            f"In frame {frame}, the table has no residue row for the atom "
            f"{str(table.name[atom])!r} of residue {table.resname[atom]!s} "
            f"{int(table.resid[atom])}{str(table.icode[atom]).strip()} in chain "
            f"{str(table.chain[atom])!r}. A charge edit cannot place it.",
            rule=("FR-38",),
        )


def _residues(table: ProtonationTable) -> list[tuple[str, int, str, str]]:
    return list(
        zip(
            table.residue_chain.tolist(),
            table.residue_resid.tolist(),
            table.residue_icode.tolist(),
            table.residue_name.tolist(),
            strict=True,
        )
    )


def _targets(residues: Sequence[tuple[str, int, str, str]], edit: ResolvedEdit) -> dict[str, int]:
    label = f"{edit.parent} {edit.resid}{edit.icode}"
    found = {
        str(chain): number
        for number, (chain, resid, icode, _) in enumerate(residues)
        if (int(resid), str(icode)) == (edit.resid, edit.icode)
    }
    for chain in sorted({str(chain) for chain, _, _, _ in residues}):
        if chain not in found:
            raise EditError(
                f"In frame 0, the charge edit of {label} finds no such residue on chain {chain!r}.",
                rule=("FR-38",),
            )
    for chain, number in found.items():
        name = parent_residue(str(residues[number][3]))
        if name != edit.parent:
            raise EditError(
                f"In frame 0, the charge edit of {label} finds {name} on chain {chain!r}, not "
                f"{edit.parent}.",
                rule=("FR-38",),
            )
    return found


def check_targets(
    residues: Sequence[tuple[str, int, str, str]], edits: Sequence[ResolvedEdit]
) -> None:
    """Refuse an edit whose residue a chain lacks, or holds under another parent name.

    Parameters
    ----------
    residues
        ``(chain, resid, icode, name)`` per residue, as a frame lists them.
    """
    for edit in edits:
        _targets(residues, edit)


def apply_edits(
    table: ProtonationTable, edits: Sequence[ResolvedEdit], groups: TitratableGroups
) -> ProtonationTable:
    """Apply the charge and radius edits to a table; record every edit in its header.

    A state edit is made by the protonation itself and only recorded here.
    """
    import numpy as np

    charge = table.charge_e.copy()
    radius = table.radius_nm.copy()
    expected = table.expected_charge_e.copy()
    owner = table.atom_residue_index()
    _refuse_unowned(table, owner)
    residues = _residues(table)
    for edit in edits:
        targets = _targets(residues, edit)
        if edit.kind == "state":
            continue
        if edit.kind == "charge":
            # The charge was set by the case, not by PROPKA's pKa, so there is no expectation.
            expected[:, list(targets.values())] = np.nan
        for frame in range(table.frames):
            atoms = table.frame_slice(frame)
            names = table.name[atoms].astype(str)
            for chain, number in targets.items():
                mine = owner[atoms] == number
                if edit.kind == "radius":
                    radius[atoms][mine] *= float(edit.value)
                    continue
                group = mine & np.isin(names, groups.groups[edit.parent])
                if not group.any():
                    raise EditError(
                        f"In frame {frame}, the charge edit of {edit.parent} "
                        f"{edit.resid}{edit.icode} finds none of the {edit.parent} group's atoms "
                        f"({', '.join(groups.groups[edit.parent])}) on chain {chain!r}.",
                        rule=("FR-38",),
                    )
                if len(set(names[group])) != int(group.sum()):
                    raise EditError(
                        f"In frame {frame}, chain {chain!r} holds more than one {edit.parent} "
                        f"{edit.resid}{edit.icode}. A charge edit names one residue. Give each "
                        "copy its own chain identifier.",
                        rule=("FR-38",),
                    )
                charge[atoms][group] += float(edit.value) / int(group.sum())
    residue_charge = np.stack(
        [
            np.bincount(
                owner[table.frame_slice(frame)],
                weights=charge[table.frame_slice(frame)],
                minlength=len(table.residue_name),
            )
            for frame in range(table.frames)
        ]
    )
    return dataclasses.replace(
        table,
        charge_e=charge,
        radius_nm=radius,
        residue_charge_e=residue_charge,
        expected_charge_e=expected,
        unapplied=~np.isnan(expected) & (np.abs(residue_charge - np.nan_to_num(expected)) > 0.5),
        header={**table.header, "edits": edit_records(edits)},
    )


def _residue_atoms(
    table: ProtonationTable,
) -> list[dict[tuple[str, int, str], dict[str, tuple[float, float, tuple[float, ...]]]]]:
    owner = table.atom_residue_index()
    _refuse_unowned(table, owner)
    keys = list(
        zip(
            table.residue_chain.tolist(),
            table.residue_resid.tolist(),
            table.residue_icode.tolist(),
            strict=True,
        )
    )
    frames = []
    for frame in range(table.frames):
        atoms = table.frame_slice(frame)
        found: dict[tuple[str, int, str], dict[str, tuple[float, float, tuple[float, ...]]]] = {}
        for number, name, charge, radius, position in zip(
            owner[atoms].tolist(),
            table.name[atoms].tolist(),
            table.charge_e[atoms].tolist(),
            table.radius_nm[atoms].tolist(),
            table.positions_nm[atoms].tolist(),
            strict=True,
        ):
            chain, resid, icode = keys[number]
            found.setdefault((str(chain), int(resid), str(icode)), {})[str(name)] = (
                charge,
                radius,
                tuple(position),
            )
        frames.append(found)
    return frames


def difference(parent: ProtonationTable, variant: ProtonationTable) -> dict[str, Canonicalisable]:
    """Return every residue whose atoms, charges, radii or positions differ, and Q_net per frame."""
    before, after = _residue_atoms(parent), _residue_atoms(variant)
    names = {
        (str(c), int(r), str(i)): str(n)
        for c, r, i, n in zip(
            variant.residue_chain.tolist(),
            variant.residue_resid.tolist(),
            variant.residue_icode.tolist(),
            variant.residue_name.tolist(),
            strict=True,
        )
    }
    residues: list[Canonicalisable] = []
    for key, name in names.items():
        added: set[str] = set()
        removed: set[str] = set()
        worst = 0.0
        displacement = 0.0
        charges: dict[str, list[float]] = {"parent": [], "variant": []}
        differs = False
        for frame in range(parent.frames):
            old, new = before[frame].get(key, {}), after[frame].get(key, {})
            added |= new.keys() - old.keys()
            removed |= old.keys() - new.keys()
            for atom in old.keys() & new.keys():
                if abs(old[atom][0] - new[atom][0]) > CHARGE_TOLERANCE_E:
                    differs = True
                worst = max(worst, abs(old[atom][1] - new[atom][1]))
                moved = max(
                    abs(before_x - after_x)
                    for before_x, after_x in zip(old[atom][2], new[atom][2], strict=True)
                )
                displacement = max(displacement, moved)
            charges["parent"].append(math.fsum(atom[0] for atom in old.values()))
            charges["variant"].append(math.fsum(atom[0] for atom in new.values()))
        if (
            differs
            or added
            or removed
            or worst > RADIUS_TOLERANCE_NM
            or displacement > POSITION_TOLERANCE_NM
        ):
            residues.append(
                {
                    "chain": key[0],
                    "residue": f"{parent_residue(name)} {key[1]}{key[2]}",
                    "charge_e": {kind: list(values) for kind, values in charges.items()},
                    "atoms_added": sorted(added),
                    "atoms_removed": sorted(removed),
                    "max_radius_change_nm": worst,
                    "max_displacement_nm": displacement,
                }
            )
    return {
        "residues": residues,
        "q_net_e": {
            "parent": [round(value) for value in parent.q_net_e().tolist()],
            "variant": [round(value) for value in variant.q_net_e().tolist()],
        },
    }


STATE_RESIDUES: frozenset[str] = frozenset({"ASP", "GLU", "HIS"})
"""The parents whose protonation state a charge edit can fix (PDB2PQR's ASH, GLH and HIP)."""


def check_edits(document: CaseDocument, charge: Charge) -> None:
    """Refuse a case's charge edits that no structure, state, group or other edit admits."""
    if not charge.edits:
        return
    groups = TitratableGroups.load()
    where = (
        "beside inputs.charge. That input supplies the fixed charge that the edit changes"
        if document.inputs.charge is not None
        else "in a case with neither a structure: section nor inputs.pqr. There is no "
        "protonation to edit"
        if document.structure is None and document.inputs.pqr is None
        else None
    )
    if where is not None:
        raise CaseValidationError(
            f"charge.edits is set {where}. Remove it.",
            case_paths=("charge.edits",),
            rule=("§5.3.1",),
        )
    # Keyed on the parsed residue, so 'ASP 021' is the residue 'ASP 21' names.
    seen: dict[tuple[tuple[str, int, str], str], int] = {}
    for index, edit in enumerate(charge.edits):
        name = f"charge.edits[{index}] ({edit.residue})"
        residue = edit.residue_parts
        parent = residue[0]
        named = variant_parent(parent)
        if named is not None:
            raise CaseValidationError(
                f"{name}: {parent} is a protonation-variant name. An edit names the residue by "
                f"its parent, {named}. Use {named} as the residue name.",
                case_paths=(f"charge.edits.{index}.residue",),
                rule=("§5.3.1",),
            )
        if edit.state is not None:
            reason = (
                f"on {parent}. This residue has no ASH, GLH or HIP state to fix"
                if parent not in STATE_RESIDUES
                else "beside titration: none. That setting runs PDB2PQR without a titration method"
                if charge.titration == "none"
                else f"under the force field {charge.forcefield}. That force field has no "
                "state to fix"
                if charge.forcefield != "CHARMM"
                else "beside inputs.pqr. That input supplies the states that PDB2PQR computes "
                "otherwise"
                if document.inputs.pqr is not None
                else None
            )
            if reason is not None:
                raise CaseValidationError(
                    f"{name}: state is refused {reason}. Remove it.",
                    case_paths=(f"charge.edits.{index}.state",),
                    rule=("§5.3.1",),
                )
        if edit.charge_change_e is not None and not groups.has_group(parent):
            raise CaseValidationError(
                f"{name}: charge_change_e is refused. {parent} has no titratable group to place "
                f"the change on. The groups are {', '.join(sorted(groups.groups))}. "
                "Name a residue of one of these groups.",
                case_paths=(f"charge.edits.{index}.charge_change_e",),
                rule=("§5.3.1",),
            )
        for kind in ("state", "charge", "radius"):
            earlier = seen.get((residue, kind))
            same = kind == edit.kind
            clash = {edit.kind, kind} == {"state", "charge"}
            if earlier is not None and (same or clash):
                raise CaseValidationError(
                    f"{name} clashes with charge.edits[{earlier}]. "
                    + (
                        f"Use one {kind} edit for each residue."
                        if same
                        else "Do not set state and charge_change_e on one residue."
                    ),
                    case_paths=(f"charge.edits.{index}", f"charge.edits.{earlier}"),
                    rule=("§5.3.1",),
                )
        seen[(residue, edit.kind)] = index


_CHARGED_STATE_E = {"HIS": 1.0, "ASP": -1.0, "GLU": -1.0}
"""The charge of a pinnable residue's charged state, in e; its neutral state's is 0."""


def _held_state_e(parent: str, atoms: set[str]) -> float:
    # A residue's state from its atoms, as the pins are checked: a histidine with both ring
    # protons is charged, an acid with its patch's proton neutral.
    if parent == "HIS":
        return _CHARGED_STATE_E[parent] if {"HD1", "HE2"} <= atoms else 0.0
    return 0.0 if ACID_PATCHES[parent][0] in atoms else _CHARGED_STATE_E[parent]


def _unfixed_states(header: Mapping[str, object]) -> str | None:
    # Why a protonation built as the header records fixes no state, as the case's check says.
    if header.get("source") == "inputs.pqr":
        return "the charges come from a PQR file, which sets the states."
    if header.get("titration") == "none":
        return "the protonation ran with titration: none, which fixes no state."
    forcefield = header.get("forcefield")
    if isinstance(forcefield, str) and forcefield != "CHARMM":
        return f"the force field {forcefield} has no state to fix."
    return None


def net_charge_change(table: ProtonationTable, edits: Sequence[ResolvedEdit]) -> np.ndarray:
    """Return each frame's change of the net charge that ``edits`` make to ``table``, in e.

    A charge edit adds its value on each chain's copy; a state edit adds, on each copy, its
    target state's charge less that of the state the frame holds, read from the residue's atoms;
    a radius edit changes no charge. ``table`` is the unedited one.

    Raises
    ------
    EditError
        If an edit names a residue a chain lacks, or holds under another parent name; a state
        edit names no ASP, GLU or HIS, or the table was built with no state to fix; or a charge
        edit names a residue with no titratable group.
    """
    import numpy as np

    residues = _residues(table)
    owner = table.atom_residue_index()
    change = np.zeros(table.frames)
    groups = TitratableGroups.load() if any(edit.kind == "charge" for edit in edits) else None
    for edit in edits:
        label = f"{edit.parent} {edit.resid}{edit.icode}"
        # The build refuses these edits; a change foretold for them would be a number never built.
        if edit.kind == "state" and edit.parent not in STATE_RESIDUES:
            raise EditError(
                f"The state edit of {label} is refused: {edit.parent} has no ASH, GLH or HIP "
                "state to fix. Fix the state of an ASP, GLU or HIS.",
                rule=("FR-38",),
            )
        unfixed = _unfixed_states(table.header) if edit.kind == "state" else None
        if unfixed is not None:
            raise EditError(f"The state edit of {label} is refused: {unfixed}", rule=("FR-38",))
        if edit.kind == "charge" and groups is not None and not groups.has_group(edit.parent):
            raise EditError(
                f"The charge change of {label} is refused: {edit.parent} has no titratable "
                f"group to place it on. The groups are {', '.join(sorted(groups.groups))}.",
                rule=("FR-38",),
            )
        targets = _targets(residues, edit)
        if edit.kind == "charge":
            change += float(edit.value) * len(targets)
        if edit.kind != "state":
            continue
        target = _CHARGED_STATE_E[edit.parent] if edit.value == "charged" else 0.0
        for frame in range(table.frames):
            atoms = table.frame_slice(frame)
            names = table.name[atoms].astype(str)
            mine = owner[atoms]
            for number in targets.values():
                held = set(names[mine == number].tolist())
                change[frame] += target - _held_state_e(edit.parent, held)
    return change
