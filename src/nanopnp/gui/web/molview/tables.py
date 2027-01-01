"""What the 3D view reads of a model: its atoms, residues and charges, its texts and its colours."""

from __future__ import annotations

import gzip
import hashlib
import threading
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from nanopnp.charge.edits import EditError, net_charge_change
from nanopnp.charge.pqr import PQRError, PQRFrame, read_pqr
from nanopnp.charge.protonation import PAYLOAD_NAME as TABLE_PAYLOAD
from nanopnp.charge.protonation import ProtonationTable
from nanopnp.gui.charge import ProtonationView
from nanopnp.gui.geometry import lookup_table
from nanopnp.gui.web.molview.structure import _chain_id, _pdb_text, has_backbone, pqr_pdb
from nanopnp.io.case import CaseValidationError, ChargeEdit
from nanopnp.io.resolved import ResolvedEdit
from nanopnp.io.stamps import Stamped
from nanopnp.plot.data import chain_letters, table_letters
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble
from nanopnp.structure.protonated import PARENT_PAYLOAD_NAME, parent_residue

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.gui.web.molecular import MolecularModel

ChargeColours = Literal["blue", "red"]
Colouring = Literal["chain", "charge", "changed", "variation"]
COLOURINGS: dict[Colouring, str] = {
    "chain": "Chain",
    "charge": "Residue charge",
    "changed": "Changed residues",
}
"""The colourings a tool colours the molecule by, with the title each shows; a layer takes
``variation`` too."""

CHARGED_E = 0.5
"""The size of a residue's charge, in e, from which a layer of the charged residues draws it."""

# The residue charge at which the diverging scale saturates, in e: a charged side chain.
CHARGE_SCALE_E = 1.0

# Eight hues of one lightness band, told apart on the dark and the light 3D background alike.
CHAIN_COLOURS = (
    "#4e9ad6",
    "#e0913a",
    "#56b377",
    "#d66a6a",
    "#9d86d9",
    "#b39a45",
    "#d77fb4",
    "#6fb6b6",
)
NEUTRAL = "#b9bcc2"
CHANGED = "#f2c744"
MOVED_COLOURS = {"out": "#2fa4c9", "in": "#e0913a"}
"""The residues an edit of the outline moves: into the water, and into the protein."""

# The atom tables last read, each some tens of megabytes for a large ensemble; one drawing asks for
# its model's several times.
_TABLES: Stamped[ProtonationTable] = Stamped(most=2)


def _table(model: MolecularModel) -> ProtonationTable | None:
    stored = model.artefacts().get("protonation")
    if stored is None:
        return None
    return _TABLES(Path(stored.payload[TABLE_PAYLOAD]), ProtonationTable.read)


def _ensemble(model: MolecularModel) -> AlignedEnsemble | None:
    stored = model.artefacts().get("structure")
    return None if stored is None else AlignedEnsemble.read(Path(stored.payload[ENSEMBLE_PAYLOAD]))


# A PQR file's first frame, by its path and modification time.
_PQR: dict[tuple[Path, int], PQRFrame] = {}


def _pqr(model: MolecularModel) -> PQRFrame | None:
    return pqr_frame(model.pqr())


def pqr_frame(path: Path | None) -> PQRFrame | None:
    """Return a PQR file's first frame, read once per change of it; None where it reads none."""
    if path is None or not path.is_file():
        return None
    key = (path, path.stat().st_mtime_ns)
    if key not in _PQR:
        try:
            frames = read_pqr(path)
        except (PQRError, ValueError, OSError):
            return None
        if not frames:
            return None
        _PQR[key] = frames[0]
    return _PQR[key]


def frame_count(model: MolecularModel) -> int:
    """Return how many frames the view can draw of a model: the built ones, else one."""
    table = _table(model)
    if table is not None:
        return len(table.frame_offsets) - 1
    ensemble = _ensemble(model)
    return 1 if ensemble is None else len(ensemble.positions_nm)


def residues(model: MolecularModel) -> list[tuple[str, str]]:
    """Return each residue the view draws, as its pick key and the name a list shows."""
    table = _table(model)
    return _named_residues(table if table is not None else _ensemble(model), table is not None)


def atom_residues(table: ProtonationTable | None, pqr: PQRFrame | None) -> list[tuple[str, str]]:
    """Return each residue of a table's first frame, else a PQR's, as its key and its name."""
    return _named_residues(table if table is not None else pqr, table is not None)


def _named_residues(held: Any, framed: bool) -> list[tuple[str, str]]:  # noqa: ANN401 - atoms
    if held is None:
        return []
    stop = int(held.frame_offsets[1]) if framed else len(held.chain)
    found = dict.fromkeys(
        zip(
            (str(c) for c in held.chain[:stop].tolist()),
            (int(r) for r in held.resid[:stop].tolist()),
            (str(i).strip() for i in held.icode[:stop].tolist()),
            (str(n).strip() for n in held.resname[:stop].tolist()),
            strict=True,
        )
    )
    letters = chain_letters(chain for chain, _, _, _ in found)
    return [
        (f"{_chain_id(chain, letters)}:{resid}{icode}", f"{resname} {resid}{icode}, chain {chain}")
        for chain, resid, icode, resname in found
    ]


@dataclass(frozen=True)
class NetChange:
    """What one charge edit does to the net charge, frame by frame, in e.

    ``before`` is the net charge with the edits listed before it, and ``after`` with it too;
    ``refusal`` says why the library refuses the edit, where it does, and the numbers are empty.
    """

    copies: int
    change_e: tuple[float, ...]
    before_e: tuple[float, ...]
    after_e: tuple[float, ...]
    refusal: str | None = None


def net_changes(
    model: MolecularModel, entries: Sequence[Mapping[str, object] | None]
) -> list[NetChange | None] | None:
    """Return each edit's change of the net charge, each counted after the ones before it.

    The changes are ``charge.edits.net_charge_change``'s, over the unedited table the built
    protonation keeps. An entry that is None, or no whole edit, gives None and moves nothing.
    None where the protonation is not built.
    """
    stored = model.artefacts().get("protonation")
    if stored is None:
        return None
    path = stored.payload.get(PARENT_PAYLOAD_NAME) or stored.payload[TABLE_PAYLOAD]
    table = ProtonationTable.read(Path(path))
    net = table.q_net_e()
    copies = len({str(chain) for chain in table.residue_chain.tolist()})
    found: list[NetChange | None] = []
    # The kinds of edit each residue already holds, which the build refuses to repeat or mix.
    held: dict[tuple[str, int, str], set[str]] = {}
    for entry in entries:
        try:
            edit = None if entry is None else ChargeEdit.model_validate(entry)
        except (CaseValidationError, ValueError):
            edit = None
        if edit is None:
            found.append(None)
            continue
        parent, resid, icode = edit.residue_parts
        kinds = held.setdefault((parent, resid, icode), set())
        clash = _clash(edit.residue, edit.kind, kinds)
        if clash is not None:
            found.append(NetChange(0, (), (), (), refusal=clash))
            continue
        try:
            resolved = ResolvedEdit(parent, resid, icode, edit.kind, edit.value)
            change = net_charge_change(table, [resolved])
        except EditError as refused:
            found.append(NetChange(0, (), (), (), refusal=str(refused)))
            continue
        kinds.add(edit.kind)
        after = net + change
        found.append(
            NetChange(
                copies=copies,
                change_e=tuple(change.tolist()),
                before_e=tuple(net.tolist()),
                after_e=tuple(after.tolist()),
            )
        )
        net = after
    return found


def _clash(residue: str, kind: str, kinds: set[str]) -> str | None:
    # Why the build refuses an edit beside those listed before it, as the case's check words it.
    if kind in kinds:
        return (
            f"{residue} already has a {kind} edit. A residue can have only one, so remove that "
            "edit first."
        )
    if {kind, *kinds} >= {"state", "charge"}:
        other = "charge" if kind == "state" else "state"
        return (
            f"{residue} already has a {other} edit. A residue cannot have both a state and a "
            "charge edit, so remove that edit first."
        )
    return None


def protonation_view(model: MolecularModel) -> ProtonationView | None:
    """Return the built protonation's table and record as its view, or None where it is unbuilt."""
    stored = model.artefacts().get("protonation")
    if stored is None:
        return None
    table = ProtonationTable.read(Path(stored.payload[TABLE_PAYLOAD]))
    return ProtonationView.build(table, stored.summary)


def titration_states(model: MolecularModel, frame: int = 0) -> list[dict[str, object]]:
    """Return a built model's titratable groups in one frame, as a table's rows.

    The rows are :meth:`~nanopnp.gui.charge.ProtonationView.frame`'s: one a PROPKA group, or one
    a residue where the table holds none. A row holds the group's label, its kind, its pKa in the
    frame and its lowest and highest over the frames, the charge the force field applied to its
    residue, the charge PROPKA's state expects, and whether that state was left unapplied. A
    frame past the last gives the last.
    """
    import numpy as np

    view = protonation_view(model)
    if view is None:
        return []
    table = view.table
    shown = view.frame(max(0, min(frame, view.frames - 1)))
    groups = len(table.group_type)
    pka = np.asarray(table.group_pka, dtype=np.float64).reshape(view.frames, groups)
    letters = table_letters(table)
    rows: list[dict[str, object]] = []
    for index, row in enumerate(shown.rows):
        residue = int(table.group_residue[index]) if view.titrated else index
        over = pka[:, index] if view.titrated else np.empty(0)
        held = over[~np.isnan(over)]
        rows.append(
            {
                "id": index,
                "group": " ".join((row.group or f"{row.residue} {row.chain}").split()),
                "kind": str(table.group_type[index]) if view.titrated else "",
                "pka": None if row.pka is None else round(row.pka, 2),
                "lowest": round(float(held.min()), 2) if held.size else None,
                "highest": round(float(held.max()), 2) if held.size else None,
                "applied_e": round(row.applied_e, 3),
                "expected_e": None if row.expected_e is None else round(row.expected_e, 3),
                "unapplied": row.unapplied,
                "key": _residue_key(table, residue, letters),
            }
        )
    return rows


def group_keys(table: ProtonationTable) -> list[str]:
    """Return the pick key of each titratable group's residue, in the table's order of groups."""
    letters = table_letters(table)
    return [_residue_key(table, int(residue), letters) for residue in table.group_residue.tolist()]


def _residue_key(table: ProtonationTable, residue: int, letters: dict[str, str]) -> str:
    return (
        f"{_chain_id(str(table.residue_chain[residue]), letters)}:"
        f"{int(table.residue_resid[residue])}"
        f"{str(table.residue_icode[residue]).strip()}"
    )


TEXTS_HELD = 16
"""How many structures' texts are kept, the last read: an overlay of ten frames, and more."""


@dataclass(frozen=True)
class _Drawn:
    # A structure's text as the view draws it, its format, and the stamp of its address.
    text: str
    form: str
    stamp: str


# The texts by what each is a function of: a stage's artefact and a frame, or a file as it stands.
_TEXTS: dict[tuple[object, ...], _Drawn] = {}
_TEXTS_LOCK = threading.Lock()
_NOTHING = _Drawn("", "pdb", hashlib.sha256(b"").hexdigest()[:12])


def _kept_text(key: tuple[object, ...], read: Callable[[], tuple[str, str]]) -> _Drawn:
    with _TEXTS_LOCK:
        found = _TEXTS.pop(key, None)
    if found is None:
        text, form = read()
        if not text:
            # A file that could not be read now may be read later, unchanged.
            return _NOTHING
        found = _Drawn(text, form, hashlib.sha256(text.encode()).hexdigest()[:12])
    with _TEXTS_LOCK:
        _TEXTS[key] = found
        while len(_TEXTS) > TEXTS_HELD:
            del _TEXTS[next(iter(_TEXTS))]
    return found


# A file as it stands, None where there is none. Taken before the file is read, so that one written
# meanwhile is read again.
def _standing(kind: str, path: Path) -> tuple[object, ...] | None:
    try:
        stat = path.stat()
    except OSError:
        return None
    return (kind, path, stat.st_mtime_ns, stat.st_size)


def structure_text(model: MolecularModel, frame: int = 0) -> tuple[str, str]:
    """Return what the view draws of a model and its format: ``pdb`` or ``mmcif``.

    One protonated frame where the model is built, else one of stage 1's aligned frames, else
    the source file as it lies, a gzipped one unzipped, else nothing. A frame past the last gives
    the last. The text is built once while what it is made of stands.
    """
    drawn = _structure(model, frame)
    return drawn.text, drawn.form


def structure_stamp(model: MolecularModel, frame: int = 0) -> str:
    """Return the stamp of :func:`structure_text`'s text, 12 characters of its SHA-256."""
    return _structure(model, frame).stamp


def drawn_stamp(model: MolecularModel, frames: Sequence[int]) -> str:
    """Return the stamp of ``frames`` drawn over each other; of one, its text's own."""
    stamps = [structure_stamp(model, frame) for frame in frames]
    if len(stamps) == 1:
        return stamps[0]
    return hashlib.sha256("".join(stamps).encode()).hexdigest()[:12]


def source_text(source: Path | None) -> tuple[str, str]:
    """Return a structure file's text, a gzipped one unzipped, and its format; none where unread.

    The text is read once while the file stands.
    """
    drawn = _source(source)
    return drawn.text, drawn.form


def source_stamp(source: Path | None) -> str:
    """Return the stamp of :func:`source_text`'s text, 12 characters of its SHA-256."""
    return _source(source).stamp


def _structure(model: MolecularModel, frame: int) -> _Drawn:
    held = model.artefacts()
    frame = max(0, frame)
    if "protonation" in held:
        key = ("protonation", held["protonation"].hash, frame)
        return _kept_text(key, lambda: (_table_text(model, frame), "pdb"))
    if "structure" in held:
        key = ("structure", held["structure"].hash, frame)
        return _kept_text(key, lambda: (_ensemble_text(model, frame), "pdb"))
    path = model.pqr()
    standing = None if path is None else _standing("pqr", path)
    pqr = pqr_frame(path)
    if standing is not None and pqr is not None:
        return _kept_text(standing, lambda: (pqr_pdb(pqr), "pdb"))
    case = model.case()
    if case is None or case.structure is None:
        return _NOTHING
    return _source(Path(case.structure.source.path))


def _table_text(model: MolecularModel, frame: int) -> str:
    table = _table(model)
    assert table is not None
    frame = min(frame, len(table.frame_offsets) - 2)
    start, stop = int(table.frame_offsets[frame]), int(table.frame_offsets[frame + 1])
    return _pdb_text(
        table.positions_nm[start:stop],
        table.name[start:stop].tolist(),
        table.resname[start:stop].tolist(),
        table.chain[start:stop].tolist(),
        table.resid[start:stop].tolist(),
        table.icode[start:stop].tolist(),
    )


def _ensemble_text(model: MolecularModel, frame: int) -> str:
    ensemble = _ensemble(model)
    assert ensemble is not None
    return _pdb_text(
        ensemble.positions_nm[min(frame, len(ensemble.positions_nm) - 1)],
        ensemble.name.tolist(),
        ensemble.resname.tolist(),
        ensemble.chain.tolist(),
        ensemble.resid.tolist(),
        ensemble.icode.tolist(),
    )


def _source(source: Path | None) -> _Drawn:
    if source is None or not source.is_file():
        return _NOTHING
    key = _standing("source", source)
    return _NOTHING if key is None else _kept_text(key, lambda: _read_source(source))


def _read_source(source: Path) -> tuple[str, str]:
    suffixes = [suffix.lower() for suffix in source.suffixes]
    form = "mmcif" if {".cif", ".mmcif"} & set(suffixes) else "pdb"
    if suffixes[-1:] != [".gz"]:
        return source.read_text(encoding="utf-8", errors="replace"), form
    # A deposited entry comes gzipped: the view draws its text.
    try:
        with gzip.open(source, "rt", encoding="utf-8", errors="replace") as unzipped:
            return unzipped.read(), form
    except (OSError, EOFError):
        return "", "pdb"


def _hex(rgb: Sequence[int]) -> str:
    return f"#{int(rgb[0]):02x}{int(rgb[1]):02x}{int(rgb[2]):02x}"


def _row(
    chain: str, resid: int, icode: str, colour: str, letters: dict[str, str] | None = None
) -> dict[str, object]:
    row: dict[str, object] = {
        "auth_asym_id": _chain_id(chain, letters),
        "auth_seq_id": int(resid),
        "color": colour,
    }
    if icode.strip():
        row["pdbx_PDB_ins_code"] = icode.strip()[:1]
    return row


def annotation(
    model: MolecularModel, by: Colouring, *, positive: ChargeColours = "blue"
) -> list[dict[str, object]]:
    """Return one colour per residue, as the rows of a MolViewSpec annotation.

    ``charge`` is the residue's net charge on a diverging scale about zero, saturating at one
    elementary charge; ``chain`` a hue per chain; ``changed`` marks the residues the model's
    edits name; ``variation`` is the residue's spread over the aligned frames on viridis, from 0
    to the largest. A colouring that needs a stage not built gives no rows, and ``variation``
    none for one frame.

    Parameters
    ----------
    positive
        The colour of a positive residue; a negative one takes the scale's other end.
    """
    table = _table(model)
    pqr = None if table is not None else _pqr(model)
    if by == "charge":
        return _charge_rows(_residue_charges(table, pqr), positive, _letters(table, pqr))
    if by == "variation":
        return _variation_rows(model, table)
    ensemble = None if table is not None else _ensemble(model)
    held = table if table is not None else ensemble if ensemble is not None else pqr
    if held is None:
        return []
    stop = int(table.frame_offsets[1]) if table is not None else len(held.chain)
    residues = dict.fromkeys(
        zip(
            (str(c) for c in held.chain[:stop].tolist()),
            (int(r) for r in held.resid[:stop].tolist()),
            (str(i) for i in held.icode[:stop].tolist()),
            (str(n).strip() for n in held.resname[:stop].tolist()),
            strict=True,
        )
    )
    letters = chain_letters(chain for chain, _, _, _ in residues)
    if by == "chain":
        order = list(dict.fromkeys(chain for chain, _, _, _ in residues))
        hue = {c: CHAIN_COLOURS[i % len(CHAIN_COLOURS)] for i, c in enumerate(order)}
        return [
            _row(chain, resid, icode, hue[chain], letters) for chain, resid, icode, _ in residues
        ]
    case = model.case()
    edited = set()
    for edit in case.charge.edits if case is not None and case.charge is not None else ():
        parent, _, number = edit.residue.partition(" ")
        edited.add((parent.strip(), number.strip().lstrip("0") or "0"))
    # An edit names the parent residue, and a protonated table the state it holds, as HSD.
    return [
        _row(chain, resid, icode, CHANGED, letters)
        for chain, resid, icode, resname in residues
        if (parent_residue(resname), f"{resid}{icode.strip()}") in edited
    ]


def _variation(
    model: MolecularModel,
) -> tuple[list[tuple[str, int, str]], np.ndarray, AlignedEnsemble] | None:
    ensemble = _ensemble(model)
    if ensemble is None or len(ensemble.positions_nm) < 2:
        return None
    keys, spread = ensemble.residue_rmsf_nm()
    return keys, spread, ensemble


def variation_most_nm(model: MolecularModel) -> float | None:
    """Return the largest residue's spread over the aligned frames, in nm; None for one frame."""
    found = _variation(model)
    return None if found is None or not len(found[1]) else float(found[1].max())


def _variation_rows(
    model: MolecularModel, table: ProtonationTable | None
) -> list[dict[str, object]]:
    found = _variation(model)
    if found is None:
        return []
    keys, spread, ensemble = found
    colours = lookup_table("viridis")
    last = len(colours) - 1
    most = float(spread.max()) if len(spread) else 0.0
    # The drawn text names its chains as the table's letters where it is built.
    letters = table_letters(table) if table is not None else chain_letters(ensemble.chain.tolist())
    return [
        _row(
            chain,
            resid,
            icode,
            _hex(colours[round(last * value / most) if most > 0 else 0]),
            letters,
        )
        for (chain, resid, icode), value in zip(keys, spread.tolist(), strict=True)
    ]


def charged_keys(model: MolecularModel, frame: int = 0) -> list[str]:
    """Return the keys of the residues whose charge is ``CHARGED_E`` or more in size in ``frame``.

    The table's frame where it is built, else the PQR file's; none before the protonation.
    """
    table = _table(model)
    return charged_residues(table, None if table is not None else _pqr(model), frame)


def charged_residues(
    table: ProtonationTable | None, pqr: PQRFrame | None, frame: int = 0
) -> list[str]:
    """Return the keys of the residues whose charge is ``CHARGED_E`` or more in size in ``frame``.

    The table's frame, else the PQR's charges summed by residue; none where neither is held.
    """
    import numpy as np

    if table is not None:
        charge = np.asarray(table.residue_charge_e, dtype=np.float64)
        if charge.ndim == 2:
            charge = charge[max(0, min(frame, len(charge) - 1))]
        totals = dict(
            zip(
                zip(
                    (str(c) for c in table.residue_chain.tolist()),
                    (int(r) for r in table.residue_resid.tolist()),
                    (str(i) for i in table.residue_icode.tolist()),
                    strict=True,
                ),
                charge.tolist(),
                strict=True,
            )
        )
    else:
        totals = _residue_charges(None, pqr)
    letters = _letters(table, pqr)
    return [
        f"{_chain_id(chain, letters)}:{resid}{icode.strip()}"
        for (chain, resid, icode), total in totals.items()
        if abs(total) >= CHARGED_E
    ]


def backbone(model: MolecularModel) -> bool:
    """Say whether the atoms drawn hold an alpha carbon; a structure not yet read is said to."""
    table = _table(model)
    if table is not None:
        return has_backbone(table)
    pqr = _pqr(model)
    if pqr is not None:
        return has_backbone(None, pqr)
    return True


def charge_rows(
    table: ProtonationTable | None,
    pqr: PQRFrame | None = None,
    *,
    positive: ChargeColours = "blue",
) -> list[dict[str, object]]:
    """Return one colour per residue by its net charge: the table's, else the PQR's.

    The scale is diverging about zero and saturates at one elementary charge, a positive residue
    in the named colour, as the charge map's.
    """
    return _charge_rows(_residue_charges(table, pqr), positive, _letters(table, pqr))


def moved_rows(
    table: ProtonationTable | None,
    pqr: PQRFrame | None,
    out: Collection[str],
    into: Collection[str],
) -> list[dict[str, object]]:
    """Return a colour for each residue an edit moves, by its key, each way; none for the rest."""
    found = []
    for row in chain_rows(table, pqr):
        code = row.get("pdbx_PDB_ins_code", "")
        key = f"{row['auth_asym_id']}:{row['auth_seq_id']}{code}"
        if key in out or key in into:
            found.append({**row, "color": MOVED_COLOURS["out" if key in out else "in"]})
    return found


def chain_rows(
    table: ProtonationTable | None, pqr: PQRFrame | None = None
) -> list[dict[str, object]]:
    """Return one colour per residue by its chain, a hue per chain: the table's, else the PQR's."""
    if table is not None:
        keys = zip(
            (str(c) for c in table.residue_chain.tolist()),
            (int(r) for r in table.residue_resid.tolist()),
            (str(i) for i in table.residue_icode.tolist()),
            strict=True,
        )
        residues = list(dict.fromkeys(keys))
    elif pqr is not None:
        residues = list(
            dict.fromkeys(
                zip(
                    (str(c) for c in pqr.chain.tolist()),
                    (int(r) for r in pqr.resid.tolist()),
                    (str(i) for i in pqr.icode.tolist()),
                    strict=True,
                )
            )
        )
    else:
        return []
    letters = _letters(table, pqr)
    order = list(dict.fromkeys(chain for chain, _, _ in residues))
    hue = {c: CHAIN_COLOURS[i % len(CHAIN_COLOURS)] for i, c in enumerate(order)}
    return [_row(chain, resid, icode, hue[chain], letters) for chain, resid, icode in residues]


def _letters(table: ProtonationTable | None, pqr: PQRFrame | None) -> dict[str, str]:
    if table is not None:
        return table_letters(table)
    return {} if pqr is None else chain_letters(pqr.chain.tolist())


def _charge_rows(
    totals: dict[tuple[str, int, str], float],
    positive: ChargeColours,
    letters: dict[str, str],
) -> list[dict[str, object]]:
    colours = lookup_table("diverging")
    if positive == "blue":
        colours = colours[::-1]
    middle = (len(colours) - 1) // 2
    rows = []
    for (chain, resid, icode), total in totals.items():
        step = round(max(-1.0, min(1.0, total / CHARGE_SCALE_E)) * middle)
        rows.append(_row(chain, resid, icode, _hex(colours[middle + step]), letters))
    return rows


def _residue_charges(
    table: ProtonationTable | None, pqr: PQRFrame | None
) -> dict[tuple[str, int, str], float]:
    """Return each residue's net charge: the table's own, the mean over its frames, or the PQR's."""
    import numpy as np

    if table is not None:
        charge = np.asarray(table.residue_charge_e, dtype=np.float64)
        if charge.ndim == 2:
            charge = charge.mean(axis=0)
        keys = zip(
            (str(c) for c in table.residue_chain.tolist()),
            (int(r) for r in table.residue_resid.tolist()),
            (str(i) for i in table.residue_icode.tolist()),
            strict=True,
        )
        return dict(zip(keys, charge.tolist(), strict=True))
    if pqr is None:
        return {}
    # A PQR file carries its atoms' charges: the residue's is their sum.
    totals: dict[tuple[str, int, str], float] = {}
    for chain, resid, icode, charge_e in zip(
        pqr.chain.tolist(),
        pqr.resid.tolist(),
        pqr.icode.tolist(),
        pqr.charge_e.tolist(),
        strict=True,
    ):
        key = (str(chain), int(resid), str(icode))
        totals[key] = totals.get(key, 0.0) + float(charge_e)
    return totals


def extent_a(model: MolecularModel) -> tuple[float, float] | None:
    """Return the aligned structure's lowest and highest z, in Å; None before stage 1 aligns it."""
    ensemble = _ensemble(model)
    if ensemble is None:
        return None
    z = ensemble.positions_nm[0][:, 2]
    return float(z.min()) * 10.0, float(z.max()) * 10.0
