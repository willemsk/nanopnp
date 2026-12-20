"""The averaged net charge against pH of a protonation table, a display of each frame's groups."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nanopnp.charge.protonation import ACID_GROUPS, BASE_GROUPS, _group_state
from nanopnp.structure.protonated import ProtonationTable, parent_residue

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Sequence

    import numpy as np

__all__ = ["averaged_net_charge", "titrated_groups"]

_LEFT_OUT_KINDS = ("state", "charge")


def _edited_residues(table: ProtonationTable) -> set[tuple[str, int, str]]:
    # The (parent, resid, icode) of each residue whose state or charge an edit set.
    edits = table.header.get("edits")
    found: set[tuple[str, int, str]] = set()
    for edit in edits if isinstance(edits, list) else ():
        if not (isinstance(edit, dict) and edit.get("kind") in _LEFT_OUT_KINDS):
            continue
        parent, number = str(edit["residue"]).split(" ")
        icode = number[-1] if number[-1].isalpha() else ""
        found.add((parent, int(number[: len(number) - len(icode)]), icode))
    return found


def _included(table: ProtonationTable) -> np.ndarray:
    # (frames, groups): a group of an acid or base type, its pKa present in the frame, its
    # residue set from the pKa there and named by no state or charge edit.
    import numpy as np

    edited = _edited_residues(table)
    groups = len(table.group_type)
    typed = np.array(
        [str(kind) in ACID_GROUPS or str(kind) in BASE_GROUPS for kind in table.group_type],
        dtype=bool,
    )
    kept = np.array(
        [
            (
                parent_residue(str(table.residue_name[residue])),
                int(table.residue_resid[residue]),
                str(table.residue_icode[residue]),
            )
            not in edited
            for residue in np.asarray(table.group_residue, dtype=np.intp).tolist()
        ],
        dtype=bool,
    ).reshape(groups)
    pka = np.asarray(table.group_pka, dtype=np.float64).reshape(table.frames, groups)
    applied = ~np.asarray(table.unapplied, dtype=bool)[
        :, np.asarray(table.group_residue, dtype=np.intp)
    ]
    return np.asarray(~np.isnan(pka) & applied & (typed & kept)[None, :])


def titrated_groups(table: ProtonationTable) -> list[tuple[int, float, float, float]]:
    """Return each group the averaged net charge titrates: its index, mean, lowest and highest pKa.

    The pKa are taken over the frames in which the group is titrated; a group titrated in no
    frame is left out.
    """
    import numpy as np

    included = _included(table)
    pka = np.asarray(table.group_pka, dtype=np.float64).reshape(included.shape)
    found: list[tuple[int, float, float, float]] = []
    for group in np.flatnonzero(included.any(axis=0)).tolist():
        values = pka[included[:, group], group]
        found.append((group, float(values.mean()), float(values.min()), float(values.max())))
    return found


def averaged_net_charge(
    table: ProtonationTable, ph: Sequence[float] | np.ndarray, *, rounded: bool = False
) -> np.ndarray:
    """Return each frame's averaged net charge at each pH, in e, shape ``(frames, len(ph))``.

    Each titrated group takes the fraction of its charged state at the pH from its pKa in the
    frame, and every other charge is held at the frame's net charge less the whole charges the
    groups took at the table's pH. A group whose state or charge an edit set, whose residue's
    charge is ``unapplied`` in the frame, or whose pKa the frame lacks is held. With
    ``rounded``, each fraction is replaced by the whole charge the protonation assigns, an acid
    at ``pH = pK`` taking its charged state and a base its neutral one. A table with no group or
    no pH returns the frames' net charge at every pH.
    """
    import numpy as np

    values = np.atleast_1d(np.asarray(ph, dtype=np.float64))
    q_net = table.q_net_e()
    case_ph = table.header.get("ph")
    curve = np.repeat(q_net[:, None], len(values), axis=1)
    if len(table.group_type) == 0 or not isinstance(case_ph, int | float):
        return curve
    included = _included(table)
    pka_all = np.asarray(table.group_pka, dtype=np.float64).reshape(included.shape)
    for frame in range(table.frames):
        for group in np.flatnonzero(included[frame]).tolist():
            kind, pka = str(table.group_type[group]), float(pka_all[frame, group])
            held = _group_state(kind, pka, float(case_ph))
            assert held is not None  # The groups included are acids and bases alone.
            if rounded:
                states = [_group_state(kind, pka, float(value)) for value in values.tolist()]
                charge = np.array(states, dtype=np.float64)
            elif kind in ACID_GROUPS:
                charge = -1.0 / (1.0 + 10.0 ** (pka - values))
            else:
                charge = 1.0 / (1.0 + 10.0 ** (values - pka))
            curve[frame] += charge - held
    return curve
