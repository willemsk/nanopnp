"""PDB2PQR and PROPKA run on one frame, with the pinned states applied."""

from __future__ import annotations

import contextlib
import logging
from collections import Counter
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

from nanopnp.charge.protonation.base import pdb2pqr_arguments
from nanopnp.charge.protonation.registration import _describe_atom
from nanopnp.core.errors import MissingFileError
from nanopnp.core.hashing import Canonicalisable
from nanopnp.core.stages import MissingExtraError
from nanopnp.io.resolved import ResolvedEdit, ResolvedProtonation

# The library loggers raised to WARNING during a call; the versioned one is added.
_LOGGERS: tuple[str, ...] = ("pdb2pqr", "propka")

# The extra that carries PDB2PQR and PROPKA (``pyproject.toml``).
_EXTRA = "structure"


@contextlib.contextmanager
def _quiet_libraries() -> Iterator[Counter[str]]:
    collected: Counter[str] = Counter()

    class _Collect(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            collected[record.getMessage()] += 1

    names = list(_LOGGERS)
    with contextlib.suppress(ImportError, AttributeError):
        from pdb2pqr.main import VERSION

        names.append(f"PDB2PQR{VERSION}")
    handler = _Collect(level=logging.WARNING)
    saved = []
    for name in names:
        library = logging.getLogger(name)
        saved.append((library, library.level, library.propagate))
        library.setLevel(logging.WARNING)
        library.propagate = False
        library.addHandler(handler)
    try:
        yield collected
    finally:
        for library, level, propagate in saved:
            library.removeHandler(handler)
            library.setLevel(level)
            library.propagate = propagate


def _require_pdb2pqr() -> None:
    try:
        import pdb2pqr.main  # noqa: F401 - imported to prove it is there
        import propka  # noqa: F401
    except ImportError as error:
        missing = getattr(error, "name", None) or "pdb2pqr"
        raise MissingExtraError(
            "The stage 'protonation' runs PDB2PQR and PROPKA on a structure: section and "
            f"needs the {_EXTRA!r} extra. Importing {missing!r} failed. Install the extras with "
            "`uv sync --all-extras`, or supply the charges through inputs.pqr, which needs none.",
            name=missing,
            case_paths=("inputs.pqr",),
        ) from error


def _instance_annotations(self: object, name: str) -> Any:  # noqa: ANN401 - mirrors __getattr__
    if name == "__annotations__":
        return type(self).__annotations__
    raise AttributeError(f"{type(self).__name__!r} object has no attribute {name!r}")


def restore_propka_annotations() -> bool:
    """Let PROPKA read its parameter file on Python 3.14; return whether it had to."""
    from propka.parameters import Parameters

    if hasattr(Parameters(), "__annotations__"):
        return False
    Parameters.__getattr__ = _instance_annotations  # type: ignore[attr-defined]
    return True


# The patch PDB2PQR applies to reach a pinned state; the standard state takes none.
_PIN_PATCHES: dict[tuple[str, str], str] = {
    ("ASP", "neutral"): "ASH",
    ("GLU", "neutral"): "GLH",
    ("HIS", "charged"): "HIP",
}


@contextlib.contextmanager
def _pinned(pins: Sequence[ResolvedEdit]) -> Iterator[None]:
    # PROPKA's table stays whole: the wrapper holds each pinned residue's key out of the
    # dictionary apply_pka_values reads, so the residue keeps the standard state, then patches it.
    from pdb2pqr import aa
    from pdb2pqr.biomolecule import Biomolecule, pka_key

    original = Biomolecule.apply_pka_values

    def apply_pka_values(self: Any, force_field: str, ph: float, pkadic: dict[str, float]) -> None:  # noqa: ANN401
        patches = []
        for residue in self.residues:
            if not isinstance(residue, aa.Amino):
                continue
            icode = str(residue.ins_code or "").strip()
            for pin in pins:
                if (pin.parent, pin.resid, pin.icode) != (residue.name, residue.res_seq, icode):
                    continue
                pkadic.pop(
                    pka_key(residue.name, residue.res_seq, residue.chain_id, residue.ins_code),
                    None,
                )
                patch = _PIN_PATCHES.get((pin.parent, str(pin.value)))
                if patch is not None:
                    patches.append((patch, residue))
        original(self, force_field, ph, pkadic)
        for patch, residue in patches:
            self.apply_patch(patch, residue)

    Biomolecule.apply_pka_values = apply_pka_values
    try:
        yield
    finally:
        Biomolecule.apply_pka_values = original


@contextlib.contextmanager
def _whole_carboxylates() -> Iterator[None]:
    # PDB2PQR takes two heavy atoms under 2.0 Å apart for a clash unless they are bonded, and its
    # template lays a terminal oxygen it adds 2.013 Å from the other one. A carbonyl a few
    # hundredths of an Å off the template then clashes with its own carboxylate, and PDB2PQR turns
    # the side chain, which cannot clear it and takes the oxygen out of place.
    from pdb2pqr.debump import Debump

    original = Debump.find_nearby_atoms

    def find_nearby_atoms(self: Any, atom: Any) -> dict[Any, float]:  # noqa: ANN401
        near: dict[Any, float] = original(self, atom)
        other = {"O": "OXT", "OXT": "O"}.get(atom.name)
        return {
            close: overlap
            for close, overlap in near.items()
            if close.name != other or close.residue is not atom.residue
        }

    Debump.find_nearby_atoms = find_nearby_atoms
    try:
        yield
    finally:
        Debump.find_nearby_atoms = original


def run_pdb2pqr(
    pdb: Path,
    pqr: Path,
    settings: ResolvedProtonation,
    pins: Sequence[ResolvedEdit] = (),
) -> dict[str, Canonicalisable]:
    """Run PDB2PQR in-process on one PDB file and return what it reported.

    Parameters
    ----------
    pdb
        The input file; it must exist, or PDB2PQR would fetch it from the network.
    pins
        Protonation states to fix whatever PROPKA gives, on every chain.
    """
    from pdb2pqr.main import run_pdb2pqr as pdb2pqr_main

    restore_propka_annotations()
    source = pdb.resolve()
    if not source.is_file():
        raise MissingFileError(f"The frame PDB {source} is not a file.")
    pinned = _pinned(pins) if pins else contextlib.nullcontext()
    with _quiet_libraries() as warnings, _whole_carboxylates(), pinned:
        missing, pka_rows, _ = pdb2pqr_main(
            [*pdb2pqr_arguments(settings), str(source), str(pqr.resolve())]
        )
    return {
        "pka": [_pka_row(row) for row in (pka_rows or [])],
        "missing": [_describe_atom(atom) for atom in (missing or [])],
        "warnings": dict(sorted(warnings.items())),
    }


def _pka_row(row: Mapping[str, Any]) -> dict[str, Canonicalisable]:
    pka = row.get("pKa")
    return {
        "chain": str(row.get("chain_id", "")).strip(),
        "resid": int(row["res_num"]),
        "icode": str(row.get("ins_code", "") or "").strip(),
        "resname": str(row.get("res_name", "")),
        "group_type": str(row.get("group_type", "")),
        "group_label": str(row.get("group_label", "")),
        "pka": float(pka) if pka is not None else None,
    }
