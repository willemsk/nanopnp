"""The first half of stage 7: the protonation of each frame, computed or supplied."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import logging
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.charge.edits import (
    EditError,
    TitratableGroups,
    apply_edits,
    check_targets,
    difference,
    edit_records,
)
from nanopnp.charge.pqr import PQRError, PQRFrame, check_same_residues, parse_pqr, read_pqr
from nanopnp.charge.protonation.assembly import _assemble
from nanopnp.charge.protonation.base import (
    REGISTRATION_TOLERANCE_A,
    ProtonationError,
    _edits_parameter,
    _frame_parameters,
    _parent_parameters,
    _pins,
    _residue_label,
    _versions,
    frame_pdb,
    pdb2pqr_arguments,
    protonation_parameters,
    supplied_parameters,
)
from nanopnp.charge.protonation.driver import _require_pdb2pqr, run_pdb2pqr
from nanopnp.charge.protonation.registration import (
    WATER_RESIDUES,
    _rechain,
    _Reference,
    _reference,
    _register,
    _Registration,
    _residue_keys,
    _residue_mismatch,
    _tautomer,
    _turned_residues,
    _unapplied,
)
from nanopnp.core.hashing import Canonicalisable, file_hash
from nanopnp.core.stages import (
    CancelToken,
    Progress,
    StageDescription,
    check_cancelled,
    describe,
    report,
)
from nanopnp.density.radii import ACID_PATCHES
from nanopnp.io.artefact import PROTONATION_FRAME_SCHEMA, Artefact, ProtonationArtefact
from nanopnp.io.case import UnsupportedCaseSection
from nanopnp.io.manifest import ManifestRecord, picked
from nanopnp.io.resolved import ResolvedEdit, ResolvedProtonation
from nanopnp.io.workspace import scratch_directory
from nanopnp.structure.ensemble import PAYLOAD_NAME as ENSEMBLE_PAYLOAD
from nanopnp.structure.ensemble import AlignedEnsemble, chain_characters
from nanopnp.structure.protonated import (
    PARENT_PAYLOAD_NAME,
    PAYLOAD_NAME,
    ProtonationTable,
    parent_residue,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.io.artefact import StageInputs
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.io.store import Store

logger = logging.getLogger(__package__)


def _resolved(inputs: StageInputs) -> ResolvedCase:
    resolved = inputs.resolved
    if not resolved.protonates and not resolved.density_protonated:
        raise UnsupportedCaseSection(
            f"case {inputs.resolved.name!r} has nothing for the protonation stage to read: it "
            + (
                "supplies inputs.charge, which replaces what stage 7 makes of the protonation"
                if resolved.charge is not None
                else "carries no structure: section and supplies no inputs.pqr"
            ),
            case_paths=("inputs.charge",) if resolved.charge is not None else ("inputs.pqr",),
        )
    return resolved


_RECORDED: tuple[str, ...] = (
    "source",
    "q_net_e",
    "forcefield",
    "ph",
    "titration",
    "arguments",
    "variant",
    "frames",
    "versions",
    "unapplied",
    "chain_differences",
    "radii",
    "registration",
    "warnings",
    "pqr_sha256",
    "payload_digest",
    "variant_of",
)


class ProtonationStage:
    """Stage 7, first half: the aligned ensemble, or inputs.pqr, to an atom table."""

    name = "protonation"

    def __init__(
        self,
        *,
        workspace: Path | None = None,
        overwrite_workspace: bool = False,
        store: Store | None = None,
    ) -> None:
        self._workspace = Path(workspace) if workspace is not None else None
        self._overwrite = overwrite_workspace
        self._store = store

    def describe(self) -> StageDescription:
        """Return the registry's description of this stage."""
        return describe(self.name)

    def manifest_record(self, inputs: StageInputs) -> ManifestRecord:
        """Return the protonation's source, charge and versions the manifest records."""
        return ManifestRecord(protonation=picked(inputs.require(self.name).summary, _RECORDED))

    def key(self, inputs: StageInputs) -> ProtonationArtefact:
        """Return the artefact key of this stage."""
        return self._key(inputs, _resolved(inputs))

    @staticmethod
    def _key(inputs: StageInputs, resolved: ResolvedCase) -> ProtonationArtefact:
        if resolved.pqr is not None:
            assert resolved.pqr.path is not None
            keyed = {"pqr": file_hash(resolved.pqr.path)}
            if resolved.structure is not None:
                keyed["structure"] = inputs.require("structure").hash
            supplied = supplied_parameters()
            if resolved.protonation.edits:
                supplied["edits"] = _edits_parameter(resolved.protonation)
            return ProtonationArtefact(parameters=supplied, inputs=keyed)
        return ProtonationArtefact(
            parameters=protonation_parameters(resolved.protonation),
            inputs={"structure": inputs.require("structure").hash},
        )

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> ProtonationArtefact:
        """Protonate every frame, or register inputs.pqr, and emit the artefact."""
        resolved = _resolved(inputs)
        key = self._key(inputs, resolved)
        ensemble = None
        if resolved.structure is not None:
            check_cancelled(cancel, "reading the aligned ensemble")
            ensemble = AlignedEnsemble.read(inputs.require("structure").payload[ENSEMBLE_PAYLOAD])
        directory = self._directory()
        settings = resolved.protonation
        parent_settings = dataclasses.replace(settings, edits=())
        pins = _pins(settings)
        frames: list[PQRFrame]
        pka: list[list[dict[str, Canonicalisable]]] | None
        pinned_frames: tuple[list[PQRFrame], list[list[dict[str, Canonicalisable]]]] | None = None
        if resolved.pqr is not None:
            assert resolved.pqr.path is not None
            frames, record = _supplied(
                resolved.pqr.path, ensemble, progress=progress, cancel=cancel
            )
            pka = None
            source: dict[str, Canonicalisable] = {
                "source": "inputs.pqr",
                "forcefield": None,
                "ph": None,
                "titration": None,
                "pqr_sha256": key.inputs["pqr"],
            }
        else:
            assert ensemble is not None
            frames, pka, record = self._produced(
                ensemble, parent_settings, directory, progress=progress, cancel=cancel
            )
            if pins:
                # A residue the frames lack is refused here, before a minute per frame of PDB2PQR.
                try:
                    check_targets(frames[0].residues(), settings.edits)
                except EditError as error:
                    raise ProtonationError(str(error)) from error
                pinned_frames_, pinned_pka, pinned_record = self._produced(
                    ensemble, settings, directory / "pinned", progress=progress, cancel=cancel
                )
                pinned_frames = (pinned_frames_, pinned_pka)
                record = pinned_record
            source = {
                "source": "pdb2pqr",
                "forcefield": settings.forcefield,
                "ph": settings.ph,
                "titration": settings.titration,
                "arguments": list(pdb2pqr_arguments(settings)),
            }
        check_cancelled(cancel, "tabulating the protonation states")
        # A produced table names the versions that wrote its frames, which a
        # cached frame may not share with what is installed now (section 5.3.2).
        versions = record.pop("versions", None) or _versions()
        frames_header = ensemble.header.get("frames") if ensemble is not None else None
        header: dict[str, Canonicalisable] = {
            **source,
            "versions": versions,
            "frames": {
                "count": len(frames),
                "indices": frames_header.get("indices")
                if isinstance(frames_header, dict)
                else None,
            },
            # The map each frame was written and registered by, which the export
            # writes it back by; None where no structure: gave stage-1 keys.
            "chains": (
                dict(chain_characters(ensemble.chain.tolist())) if ensemble is not None else None
            ),
        }
        compare_radii = resolved.pqr is not None or settings.forcefield == "CHARMM"
        ph = settings.ph if pka is not None else float("nan")
        table, states = _assemble(frames, pka, ph=ph, header=header, compare_radii=compare_radii)
        parent: ProtonationTable | None = None
        variant_record: dict[str, Canonicalisable] | None = None
        if settings.edits:
            parent = table
            if pinned_frames is not None:
                table, states = _assemble(
                    pinned_frames[0],
                    pinned_frames[1],
                    ph=ph,
                    header=header,
                    compare_radii=compare_radii,
                    pins=pins,
                )
            try:
                table = apply_edits(table, settings.edits, TitratableGroups.load())
            except EditError as error:
                raise ProtonationError(str(error)) from error
            # The assembled record holds the PQR's Q_net and states; a charge edit has moved them.
            edited = table.q_net_e().tolist()
            residues = list(
                zip(
                    table.residue_chain.tolist(),
                    table.residue_resid.tolist(),
                    table.residue_icode.tolist(),
                    table.residue_name.tolist(),
                    strict=True,
                )
            )
            states = {
                **states,
                "q_net_e": [round(value) for value in edited],
                "q_net_residual_e": max(abs(value - round(value)) for value in edited),
                "unapplied": _unapplied(
                    residues, table.residue_charge_e, table.expected_charge_e, table.unapplied
                ),
            }
            variant_record = {
                "parent": ProtonationArtefact(
                    parameters=_parent_parameters(resolved), inputs=key.inputs
                ).hash,
                "edits": edit_records(settings.edits),
                **difference(parent, table),
            }
        path = table.write(directory / f"{PAYLOAD_NAME}.npz")
        payload = {PAYLOAD_NAME: path}
        if parent is not None:
            payload[PARENT_PAYLOAD_NAME] = parent.write(directory / f"{PARENT_PAYLOAD_NAME}.npz")
        variant = resolved.structure.spec.source.variant if resolved.structure else None
        summary: dict[str, Canonicalisable] = {
            **header,
            "variant": variant,
            **states,
            **record,
            "payload_digest": table.digest(),
        }
        if variant_record is not None:
            summary["variant_of"] = variant_record
        for message, count in sorted(_mapping(record.get("warnings")).items()):
            logger.warning("Protonation: PDB2PQR or PROPKA warned %d times: %s", count, message)
        _warn_turned(record["registration"])
        q_net = [round(value) for value in table.q_net_e().tolist()]
        report(progress, 1.0, f"{table.frames} frames protonated, Q_net {q_net[0]} e in frame 0")
        return ProtonationArtefact(
            parameters=key.parameters,
            inputs=key.inputs,
            payload=payload,
            summary=summary,
        )

    def _directory(self) -> Path:
        return scratch_directory(self._workspace, "protonation", overwrite=self._overwrite)

    def _produced(
        self,
        ensemble: AlignedEnsemble,
        settings: ResolvedProtonation,
        directory: Path,
        *,
        progress: Progress | None,
        cancel: CancelToken | None,
    ) -> tuple[list[PQRFrame], list[list[dict[str, Canonicalisable]]], dict[str, Canonicalisable]]:
        import numpy as np

        _require_pdb2pqr()
        reference = _reference(ensemble)
        heavy = np.flatnonzero(
            (np.char.upper(np.char.strip(ensemble.element.astype(str))) != "H")
            & ~np.isin(ensemble.resname.astype(str), sorted(WATER_RESIDUES))
        )
        chains = chain_characters(ensemble.chain.tolist())
        keys = {letter: chain for chain, letter in chains.items()}
        # Names what the driver changes in PDB2PQR, so that a frame stored without it is made again.
        parameters = {**_frame_parameters(settings), "carboxylate_oxygens_clash": False}
        produced_by: list[Canonicalisable] = []
        frames: list[PQRFrame] = []
        pka: list[list[dict[str, Canonicalisable]]] = []
        registrations: list[_Registration] = []
        warnings: Counter[str] = Counter()
        cached = 0
        for index in range(ensemble.frames):
            check_cancelled(cancel, f"protonating frame {index}")
            report(progress, index / ensemble.frames, f"frame {index + 1} of {ensemble.frames}")
            pdb = frame_pdb(ensemble, index, heavy, chains)
            frame_key = Artefact(
                schema=PROTONATION_FRAME_SCHEMA,
                parameters=parameters,
                inputs={"pdb": hashlib.sha256(pdb).hexdigest()},
            )
            stored = (
                self._store.get(frame_key.schema, frame_key.hash)
                if self._store is not None
                else None
            )
            if stored is None:
                try:
                    stored = self._protonate(frame_key, pdb, settings, directory / f"frame-{index}")
                except (RuntimeError, ValueError) as error:
                    # PDB2PQR raises a bare RuntimeError, with no message, for
                    # what it gives up on (main_driver, 3.7.1): name the frame
                    # and its cause.
                    cause = error.__cause__ or error
                    raise ProtonationError(
                        f"In frame {index}, PDB2PQR gave up on the frame it was given: "
                        f"{type(cause).__name__}: {cause}"
                    ) from error
            else:
                cached += 1
            produced_by.append(stored.summary.get("versions"))
            text = Path(stored.payload["pqr"]).read_text(encoding="utf-8")
            reported = json.loads(Path(stored.payload["record"]).read_text(encoding="utf-8"))
            missing = list(reported.get("missing", []))
            if missing:
                raise ProtonationError(
                    f"In frame {index}, PDB2PQR failed to parameterise {len(missing)} atoms and "
                    f"left them out of the PQR. The first is {missing[0]}.",
                    rule=("PHY-16",),
                )
            try:
                (frame,) = parse_pqr(text, source=f"PDB2PQR's PQR of frame {index}")
            except (PQRError, ValueError) as error:
                raise ProtonationError(
                    f"In frame {index}, the PQR PDB2PQR wrote does not read as one frame with a "
                    f"charge and a radius on every atom: {error}"
                ) from error
            frame = _rechain(frame, keys)
            mismatch = _residue_mismatch(frame, reference)
            target = np.asarray(ensemble.positions_nm[index], dtype=np.float64) * 10.0
            registration = _register(frame, target, reference, may_move=False)
            failure = mismatch or registration.failure
            if failure is not None:
                raise ProtonationError(
                    f"In frame {index}, the PQR PDB2PQR wrote does not hold the frame it was "
                    f"given: {failure}"
                )
            registrations.append(registration)
            frames.append(frame)
            pka.append(
                [
                    {**row, "chain": keys.get(str(row["chain"]), str(row["chain"]))}
                    for row in reported.get("pka", [])
                ]
            )
            warnings.update({str(k): int(v) for k, v in reported.get("warnings", {}).items()})
        try:
            check_same_residues(frames, source="the protonated ensemble")
        except PQRError as error:
            raise ProtonationError(str(error)) from error
        _check_pins(frames, _pins(settings))
        return (
            frames,
            pka,
            {
                "cached_frames": cached,
                "versions": _frame_versions(produced_by),
                "registration": _registration_record(registrations, reference, moved=[]),
                "warnings": dict(sorted(warnings.items())),
            },
        )

    def _protonate(
        self, key: Artefact, pdb: bytes, settings: ResolvedProtonation, directory: Path
    ) -> Artefact:
        directory.mkdir(parents=True, exist_ok=True)
        source = directory / "frame.pdb"
        source.write_bytes(pdb)
        pqr = directory / "frame.pqr"
        reported = run_pdb2pqr(source, pqr, settings, _pins(settings))
        record = directory / "record.json"
        record.write_text(json.dumps(reported, sort_keys=True), encoding="utf-8")
        produced = Artefact(
            schema=key.schema,
            parameters=key.parameters,
            inputs=key.inputs,
            payload={"pqr": pqr, "record": record},
            summary={"versions": _versions()},
        )
        return self._store.put(produced) if self._store is not None else produced


def _check_pins(frames: Sequence[PQRFrame], pins: Sequence[ResolvedEdit]) -> None:
    # PDB2PQR's patching is reached by replacing a library method, so a release that stops
    # calling it would otherwise return the unpinned state without a word.
    for number, frame in enumerate(frames):
        atoms: dict[tuple[str, int, str], set[str]] = {}
        for key, name in zip(_residue_keys(frame), frame.name.tolist(), strict=True):
            atoms.setdefault(key, set()).add(name)
        for chain, resid, icode, resname in frame.residues():
            for pin in pins:
                if (pin.parent, pin.resid, pin.icode) != (parent_residue(resname), resid, icode):
                    continue
                held = atoms[(chain, resid, icode)]
                if pin.parent == "HIS":
                    found = _tautomer(held) == "HSP"
                else:
                    found = ACID_PATCHES[pin.parent][0] in held
                wanted = pin.value == ("charged" if pin.parent == "HIS" else "neutral")
                if found != wanted:
                    raise ProtonationError(
                        f"In frame {number}, {_residue_label(resname, resid, icode, chain)} was "
                        f"pinned {pin.value}, and PDB2PQR's PQR does not hold that state. The "
                        "pin takes no effect in this PDB2PQR.",
                        rule=("FR-38",),
                    )


def _warn_turned(registration: Canonicalisable) -> None:
    if not isinstance(registration, Mapping):
        return
    turned = registration.get("turned_residues")
    if not isinstance(turned, list) or not turned or not isinstance(first := turned[0], Mapping):
        return
    logger.warning(
        "Protonation: residues whose side chain the PQR holds turned from the structure: %d. "
        "The first is %s of chain %r. The side chain is used where the PQR holds it. PDB2PQR "
        "turns a side chain to clear a clash with an atom it adds.",
        len(turned),
        first["residue"],
        first["chain"],
        extra={"rule": ("PHY-16",)},
    )


def _mapping(value: Canonicalisable) -> Mapping[str, int]:
    if isinstance(value, Mapping):
        return {str(key): int(str(count)) for key, count in value.items()}
    return {}


def _supplied(
    path: Path,
    ensemble: AlignedEnsemble | None,
    *,
    progress: Progress | None,
    cancel: CancelToken | None,
) -> tuple[list[PQRFrame], dict[str, Canonicalisable]]:
    import numpy as np

    report(progress, 0.0, f"reading {path.name}")
    read = list(read_pqr(path))
    if ensemble is None:
        return read, {
            "registration": {"status": "not run: no structure: section to register to"},
            "warnings": {},
        }
    if len(read) != ensemble.frames:
        raise PQRError(
            f"{path} holds {len(read)} frames, and the ensemble {ensemble.frames}. Beside "
            "structure: the PQR holds exactly the ensemble's frames, in order.",
            rule=("§5.3.1",),
        )
    reference = _reference(ensemble)
    keys = {letter: chain for chain, letter in chain_characters(ensemble.chain.tolist()).items()}
    frames: list[PQRFrame] = []
    moved: list[int] = []
    registrations: list[_Registration] = []
    for index, given in enumerate(read):
        check_cancelled(cancel, f"registering frame {index}")
        report(progress, index / len(read), f"registering frame {index + 1} of {len(read)}")
        frame = _rechain(given, keys)
        mismatch = _residue_mismatch(frame, reference)
        if mismatch is not None:
            raise PQRError(
                f"{path} frame {index} does not hold the residues of stage 1's frame {index}: "
                f"{mismatch}.",
                rule=("§5.3.1",),
            )
        target = np.asarray(ensemble.positions_nm[index], dtype=np.float64) * 10.0
        registration = _register(frame, target, reference, may_move=True)
        if registration.failure is not None:
            raise PQRError(
                f"{path} frame {index} does not register to stage 1's frame {index}: "
                f"{registration.failure}.",
                rule=("§5.3.1",),
            )
        if registration.moved:
            moved.append(index)
        registrations.append(registration)
        frames.append(dataclasses.replace(frame, positions_A=registration.positions_A))
    return frames, {
        "registration": _registration_record(registrations, reference, moved=moved),
        "warnings": {},
    }


def _frame_versions(produced_by: Sequence[Canonicalisable]) -> Canonicalisable:
    distinct = {json.dumps(found, sort_keys=True) for found in produced_by}
    return produced_by[0] if len(distinct) == 1 else list(produced_by)


def _registration_record(
    registrations: Sequence[_Registration], reference: _Reference, *, moved: list[int]
) -> dict[str, Canonicalisable]:
    return {
        "moved_frames": moved,
        "worst_residual_A": max([0.0, *(found.worst_A for found in registrations)]),
        "flippable_atoms": len(reference.flippable),
        "worst_flipped_A": max([0.0, *(found.flipped_A for found in registrations)]),
        "flipped_atoms": max([0, *(found.flipped for found in registrations)]),
        "added_heavy_atoms": max([0, *(found.added_heavy for found in registrations)]),
        "turned_residues": _turned_residues(registrations, reference),
        "turned_atoms": max([0, *(found.turned_atoms for found in registrations)]),
        "worst_turned_A": max([0.0, *(found.turned_A for found in registrations)]),
        "tolerance_A": REGISTRATION_TOLERANCE_A,
    }
