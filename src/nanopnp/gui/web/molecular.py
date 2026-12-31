"""A molecular model in the workbench: its stages, Prepare's draft, staged edits and readouts."""

from __future__ import annotations

import copy
import typing
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, fields, replace
from pathlib import Path
from typing import Any, ClassVar, Literal, Protocol, cast

from nanopnp.api.project import BUILD_UPTO
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.gui.web.builds import BUILDS, REFUSED, STAGE_TITLES, BuiltModel
from nanopnp.gui.web.fields import value_in
from nanopnp.gui.web.molview import _chain_id, residues, titration_states
from nanopnp.io.case import ChargeEdit, Membrane
from nanopnp.io.models import ModelKind, read_model_file
from nanopnp.io.project import INPUTS_FOLDER
from nanopnp.io.resolved import parse_chains
from nanopnp.structure.fetch import OPM_SUFFIX
from nanopnp.structure.orient import (
    MEMBRANE_OFF_NM,
    Placement,
    PoreAtoms,
    PreparationRecord,
    angles_of_axis,
    axis_of_angles,
    placement,
    prepared_pore,
    protein_chains,
    read_pore,
    renamed_chains,
)
from nanopnp.structure.protonated import parent_residue

__all__ = [
    "EDIT_KINDS",
    "EDIT_STATES",
    "OVERLAY_MOST",
    "PQR_REASON",
    "PQR_SUFFIX",
    "STAGED_HELD",
    "STAGES",
    "STRUCTURE_SUFFIXES",
    "TRAJECTORY_SUFFIXES",
    "Draft",
    "MolecularModel",
    "Readout",
    "Shown",
    "centre_shown",
    "draft",
    "draft_placement",
    "edit_text",
    "estimate",
    "held_drafts",
    "held_staged",
    "hold_drafts",
    "hold_staged",
    "move_drafts",
    "placed_in_membrane",
    "pore_atoms",
    "prepare_choices",
    "save_prepared",
]

STAGES: tuple[str, ...] = ("structure", "protonation")
"""The stages a molecular model is built of, in the order the walk runs them."""

OVERLAY_MOST = 10
"""The most frames the view draws over one another."""
# `structure.read` imports MDAnalysis, an extra, so its suffixes are written out here.
STRUCTURE_SUFFIXES = (
    ".pdb",
    ".ent",
    ".cif",
    ".mmcif",
    ".pdb.gz",
    ".ent.gz",
    ".cif.gz",
    ".mmcif.gz",
)
"""The suffixes of a structure file a model's source may name: the reader's, and each gzipped.

A ``.gz`` of no structure suffix is refused, as ``structure.read.structure_format`` refuses it.
"""
PQR_SUFFIX = ".pqr"
"""The suffix of a file of atoms with their charges and radii, which starts a model."""
TRAJECTORY_SUFFIXES = (".dcd", ".xtc", ".trr", ".nc", ".ncdf")
"""The suffixes of a trajectory file, as ``structure.read.TRAJECTORY_FORMATS`` reads them."""
EDIT_STATES: tuple[str, ...] = typing.get_args(
    typing.get_args(ChargeEdit.model_fields["state"].annotation)[0]
)
"""The states an edit may set a residue to."""
EDIT_KINDS = {
    "state": "Protonation state",
    "charge_change_e": "Charge change",
    "radius_scale": "Radius scale",
}
"""What an edit sets, by its key in ``charge.edits``, and the words a form names it by."""
PQR_REASON = "takes its atoms and charges from a PQR file"
"""Why a model that reads a PQR file builds no stage: the building tools' rows say it."""
STAGED_HELD = (
    "Save the staged edits as a variant or remove them first, because a build uses the model's "
    "file."
)
"""Why a build waits while edits are staged on a model that is no variant."""


class Shown(Protocol):
    """A number as a shell shows it, its unit a symbol after it, as ``Look.text`` writes it."""

    def __call__(self, value: object, unit: str, *, exact: bool = False) -> str:
        """Return the number's text, without trailing zeros where it is ``exact``."""
        ...


Opens = Literal["groups", "unapplied", "warnings", "differences"]
"""What a readout row opens: the titratable groups, the states left unapplied, the warnings, the
chains' differences."""
Readout = tuple[str, str, Opens | None]
"""A readout row: the figure's name, its value as shown, and what it opens, or None."""


@dataclass
class Draft:
    """What Prepare holds between a visit and a save: no case value holds it.

    ``typed`` says the user changed a value since the draft last followed the prepared record, and
    ``source`` is the file a preparation read then: what was typed is of that file alone. With
    ``keep_height`` the file's own height is kept, and ``centre`` is not read.
    """

    tilt: float | None = None
    azimuth: float | None = None
    cis_end: Literal["wider", "narrower"] = "wider"
    registration: str = ""
    centre: float = 0.0
    keep_height: bool = False
    typed: bool = False
    source: Path | None = None

    def update(self, **values: Any) -> None:  # noqa: ANN401 - a draft's values
        """Set the values named, each one of the draft's fields."""
        names = {each.name for each in fields(self)}
        for name, value in values.items():
            if name not in names:
                raise InvalidValueError(f"Prepare holds no value {name}.")
            setattr(self, name, value)

    def flip(self) -> None:
        """Make the other end of the pore *cis*."""
        self.update(cis_end="narrower" if self.cis_end == "wider" else "wider", typed=True)

    def cis(self) -> str:
        """Return the line that says which end is *cis*."""
        return f"Cis (+z) is the {self.cis_end} end"


# What Prepare holds of each model, by its project and name, kept for the server's life.
_DRAFTS: dict[tuple[Path, str], Draft] = {}
# Edits staged on each model that is no variant, until they are saved as one or removed.
_STAGED: dict[tuple[Path, str], list[dict[str, Any]]] = {}


def held_drafts(root: Path) -> dict[str, object]:
    """Return a copy of each molecular model's draft typed in Prepare, by the model's name."""
    return {
        name: replace(held)
        for (where, name), held in list(_DRAFTS.items())
        if where == root and held.typed
    }


def hold_drafts(root: Path, states: Mapping[str, object | None]) -> None:
    """Set each named model's draft to a copy of a typed one; None drops it for the record's."""
    for name, state in states.items():
        if state is None:
            _DRAFTS.pop((root, name), None)
        else:
            _DRAFTS[(root, name)] = replace(cast("Draft", state))


def held_staged(root: Path) -> dict[str, object]:
    """Return a copy of each molecular model's staged edits, by the model's name."""
    return {
        name: copy.deepcopy(edits)
        for (where, name), edits in list(_STAGED.items())
        if where == root
    }


def hold_staged(root: Path, states: Mapping[str, object | None]) -> None:
    """Set each named model's staged edits to a copy of those given; None drops them."""
    for name, state in states.items():
        if state is None:
            _STAGED.pop((root, name), None)
        else:
            _STAGED[(root, name)] = copy.deepcopy(cast("list[dict[str, Any]]", state))


def move_drafts(root: Path, name: str, new: str | None) -> None:
    """Hold a molecular model's draft and staged edits under its new name; None drops them."""
    draft = _DRAFTS.pop((root, name), None)
    staged = _STAGED.pop((root, name), None)
    if new is not None and draft is not None:
        _DRAFTS[(root, new)] = draft
    if new is not None and staged is not None:
        _STAGED[(root, new)] = staged


def forget_drafts(root: Path) -> None:
    """Drop every draft and staged edit held for a project."""
    for table in (_DRAFTS, _STAGED):
        # A copy: a read in another thread may hold a new model's draft meanwhile.
        for key in [key for key in list(table) if key[0] == root]:
            table.pop(key, None)


# A structure file's chains, by its path and modification time: reading them loads the file.
_CHAINS: dict[tuple[Path, int], tuple[str, ...]] = {}
# The atoms a preparation reads, by file, its time and the chains kept; the last few alone.
_PORES: dict[tuple[Path, int, str], PoreAtoms] = {}
PORES_KEPT = 4
# Where the last draft drawn stands: its atoms, its choices and the placement.
_PLACED: list[tuple[PoreAtoms, dict[str, Any], Placement]] = []


@dataclass
class MolecularModel(BuiltModel):
    """One molecular model of a project: each stage's state, its build and what it built."""

    kind: ClassVar[ModelKind] = "molecular"
    stages: ClassVar[tuple[str, ...]] = STAGES
    upto: ClassVar[str] = BUILD_UPTO["molecular"]

    def membrane(self) -> tuple[Membrane, str | None]:
        """Return the membrane of the first study that names this model, and that study.

        The membrane is the continuum model's, in the prepared structure's frame; where no study
        names this model, it is the schema's default and the study is None.
        """
        return self._once("membrane", self._membrane)

    def _membrane(self) -> tuple[Membrane, str | None]:
        mine = self.project.path("molecular", self.name).resolve()
        for study in self.project.items("study"):
            try:
                case = self.project.studies.case(study)
            except REFUSED:
                continue
            record = case.models_record
            if record is None or case.geometry is None:
                continue
            if any(f.kind == "molecular" and f.path.resolve() == mine for f in record.files):
                return case.geometry.membrane, study
        return Membrane(), None

    def pqr(self) -> Path | None:
        """Return the PQR file the model reads its atoms and charges from, or None."""
        case = self.case()
        if case is None or case.inputs.pqr is None or case.inputs.pqr.path is None:
            return None
        return Path(case.inputs.pqr.path)

    def has_structure(self) -> bool:
        """Say whether the model names a structure, which stage 1 reads; a PQR model names none."""
        case = self.case()
        return case is not None and case.structure is not None

    def unbuilt(self, tool: str) -> str | None:
        """Return why a tool's stage does not run for this model, its state's word, or None.

        A model that reads a PQR file names no structure: none of its stages runs.
        """
        stage = BUILDS.get(tool, (None, "", ""))[0]
        if stage is None or self.has_structure() or self.pqr() is None:
            return None
        return PQR_REASON

    def build_held(self) -> str | None:
        """Return why the model's build waits, edits staged and not saved, or None."""
        return STAGED_HELD if self.staged() else None

    # -- the model's file ----------------------------------------------------------------

    def parent(self) -> str | None:
        """Return the model a linked variant reads its values from, or None for any other."""
        try:
            location = self.project.path("molecular", self.name)
            held = read_model_file("molecular", location).variant_of
        except (NanopnpError, ValueError, OSError):
            return None
        return Path(held.model).stem if held is not None and held.linked else None

    def variant(self) -> bool:
        """Say whether the model is a variant of another, linked or a full copy."""
        try:
            location = self.project.path("molecular", self.name)
            return read_model_file("molecular", location).variant_of is not None
        except (NanopnpError, ValueError, OSError):
            return False

    def inputs(self) -> list[str]:
        """Return the structure files in the project's inputs, by name."""
        folder = self.project.root / INPUTS_FOLDER
        if not folder.is_dir():
            return []
        return sorted(
            entry.name
            for entry in folder.iterdir()
            if entry.is_file() and entry.name.lower().endswith(STRUCTURE_SUFFIXES)
        )

    def source(self) -> Path | None:
        """Return the structure file the model names, or None."""
        case = self.case()
        if case is None or case.structure is None:
            return None
        return Path(case.structure.source.path)

    def record(self) -> PreparationRecord | None:
        """Return the record of the preparation that wrote the model's file, or None."""
        source = self.source()
        return None if source is None else _record_beside(source)

    def raw_source(self) -> Path | None:
        """Return the file a preparation reads: the one a prepared file was made from, else it."""
        source, record = self.source(), self.record()
        if source is None or record is None:
            return source
        original = source.with_name(record.source.name)
        return original if original.is_file() else source

    def named_chains(self) -> str:
        """Return the chains the model keeps, as its case names them: ``all``, or a list."""
        case = self.case()
        return "all" if case is None or case.structure is None else case.structure.source.chains

    def source_chains(self, chains: str | None = None) -> str:
        """Return ``chains``, or the chains the model keeps, as a preparation's file names them.

        ``chains`` are named as the model's own file names them.
        """
        names = self._chain_names(self.source())
        return renamed_chains(self.named_chains() if chains is None else chains, names)

    def chains_in(self, file: Path, chains: str | None = None) -> str:
        """Return ``chains``, or the chains the model keeps, as ``file`` names them.

        ``chains`` are named as the file a preparation reads names them, and so is the answer
        unless ``file`` was prepared from that one under other names.
        """
        characters = {name: each for each, name in self._chain_names(file).items()}
        return renamed_chains(self.source_chains() if chains is None else chains, characters)

    def prepared_chains(self) -> tuple[str, ...] | None:
        """Return the chains the prepared file holds, as the file it was made from names them.

        None where it holds every one, or where the model names no prepared file.
        """
        record, source = self.record(), self.source()
        if record is None or source == self.raw_source():
            return None
        kept = parse_chains(record.chains)
        return None if kept is None or set(kept) >= set(self.chains()) else kept

    def kept_chains(self) -> str:
        """Return the chains the model keeps, as the file a preparation reads names them.

        ``all`` of a prepared file that holds some of them is read as those.
        """
        chains, prepared = self.source_chains(), self.prepared_chains()
        return ",".join(prepared) if chains == "all" and prepared else chains

    def renamed(self) -> dict[str, str]:
        """Return the character of each chain that the prepared file holds under a new name."""
        kept = self.prepared_chains()
        return {
            name: here
            for here, name in self._chain_names(self.source()).items()
            if here != name and (kept is None or name in kept)
        }

    def _chain_names(self, file: Path | None) -> Mapping[str, str]:
        # The names in the file a preparation reads, by the characters of one prepared from it.
        raw = self.raw_source()
        if file is None or raw is None or file == raw:
            return {}
        record = _record_beside(file)
        return {} if record is None or record.source.name != raw.name else record.chain_names

    def chains(self) -> tuple[str, ...]:
        """Return the protein chains of the file a preparation reads; none where it reads none.

        The file is read once for each modification.
        """
        source = self.raw_source()
        if source is None or not source.is_file():
            return ()
        key = (source, source.stat().st_mtime_ns)
        if key not in _CHAINS:
            try:
                _CHAINS[key] = protein_chains(source)
            except (NanopnpError, ValueError, OSError):
                return ()
        return _CHAINS[key]

    def not_built(self) -> list[str]:
        """Return the title of each stage of the model that is not built."""
        return [STAGE_TITLES[stage] for stage, state in self.states().items() if state != "built"]

    # -- Charge edit -----------------------------------------------------------------------

    def staged(self) -> list[dict[str, Any]]:
        """Return the edits staged on the model, unsaved."""
        return [dict(entry) for entry in _STAGED.get((self.project.root, self.name), [])]

    def stage(self, edits: Sequence[Mapping[str, Any]]) -> None:
        """Hold these edits as the model's staged ones; none drops them."""
        key = (self.project.root, self.name)
        if edits:
            _STAGED[key] = [dict(entry) for entry in edits]
        else:
            _STAGED.pop(key, None)

    def edits(self, staged: bool = True) -> list[dict[str, Any]]:
        """Return the model's edits, its file's and, where ``staged``, those staged after them."""
        held = value_in(self.body(), "charge.edits")
        if not isinstance(held, list):
            case = self.case()
            held = (
                []
                if case is None or case.charge is None
                else [edit.model_dump(exclude_none=True) for edit in case.charge.edits]
            )
        return [dict(entry) for entry in held] + (self.staged() if staged else [])

    def in_place(self) -> bool:
        """Say whether an edit is written to the model itself: a variant, or one holding edits."""
        return self.variant() or bool(value_in(self.body(), "charge.edits"))

    def residue_choices(self) -> dict[str, str]:
        """Return the residues an edit may name, as ``GLU 57``, each with its pick key.

        An edit names the parent residue; a protonated table names its state, as HSD.
        """
        names: dict[str, str] = {}
        for key, label in residues(self):
            resname, _, number = label.split(",")[0].partition(" ")
            names.setdefault(f"{parent_residue(resname)} {number}", key)
        return names

    # -- what a tool shows -------------------------------------------------------------------

    def charged(self, colour: str) -> bool:
        """Say whether the molecule coloured by ``colour`` shows a residue charge that stands."""
        if colour != "charge":
            return False
        return "protonation" in self.artefacts() or self.pqr() is not None

    def unapplied(self, text: Shown) -> list[tuple[str, str]]:
        """Return each state PROPKA expects that was left unapplied: its line and pick key."""
        held = self.artefacts()
        table = held["protonation"].summary if "protonation" in held else {}
        listed = table.get("unapplied")
        if not isinstance(listed, list):
            return []
        return list(
            zip(_unapplied(listed, text), _unapplied_keys(listed, table.get("chains")), strict=True)
        )

    def protonation_warnings(self) -> list[str]:
        """Return PDB2PQR's and PROPKA's warnings, one line a message."""
        held = self.artefacts()
        return (
            _warnings(held["protonation"].summary.get("warnings")) if "protonation" in held else []
        )

    def chain_differences(self, text: Shown) -> list[str]:
        """Return each residue whose charge differs between identical chains, one line a residue."""
        held = self.artefacts()
        recorded = held["protonation"].summary if "protonation" in held else {}
        listed = recorded.get("chain_differences")
        return _differences(listed, text) if isinstance(listed, list) else []

    def readout(self, tool: str, text: Shown) -> list[Readout]:
        """Return the built figures a tool shows: each name, value as ``text`` shows it, opener."""
        held = self.artefacts()
        structure = held["structure"].summary if "structure" in held else None
        table = held["protonation"].summary if "protonation" in held else None
        rows: list[Readout] = []
        if tool == "prepare" and structure is not None:
            axis = _mapping(structure.get("axis"))
            # A header written before the channel's axis names no method: a permutation's.
            rows.append(("Axis found by", str(axis.get("method", "permutation")), None))
            for name, gate in _mapping(structure.get("gates")).items():
                if name == "straightness":
                    # The straightness limit warns and does not refuse (§5.2's NOTE on stage 1).
                    measured = _mapping(gate)
                    rows.append(
                        (
                            "Straightness",
                            f"{text(measured.get('measured_nm'), 'nm')}, warning above "
                            f"{text(measured.get('limit_nm'), 'nm', exact=True)}",
                            None,
                        )
                    )
                    continue
                rows.append((f"Gate, {name}", _gate_text(_mapping(gate), text), None))
            check = _mapping(structure.get("frame_check"))
            if check:
                rows.append(("Aligned frame, tilt", text(check.get("tilt_deg"), "°"), None))
        elif tool == "ensemble" and structure is not None:
            frames = _mapping(structure.get("frames"))
            used = frames.get("indices")
            rows.append(("Frames used", str(len(used) if isinstance(used, list) else "?"), None))
            rows.append(("Frames available", str(frames.get("available", "?")), None))
            rows.append(("Atoms", str(structure.get("atoms", "?")), None))
            rows.append(
                ("Chains, in ring order", _joined(structure.get("chains_cyclic_order")), None)
            )
            drift = structure.get("drift_deg")
            if isinstance(drift, list) and drift:
                rows.append(("Largest axis drift", text(max(drift), "°"), None))
            if table is not None:
                rows.append(("Net charge per frame", _charges(table.get("q_net_e"), text), None))
        elif tool in {"protonation", "edit", "view"} and table is not None:
            rows.append(("Net charge per frame", _charges(table.get("q_net_e"), text), None))
            rows.append(("Residues", str(table.get("residues", "?")), None))
            found = titration_states(self)
            # A table PROPKA titrated nothing in lists a row a residue.
            counted = "groups" if any(row["kind"] for row in found) else "residues"
            rows.append(("Titratable groups", f"{len(found)} {counted}…", "groups"))
            listed = table.get("unapplied")
            count = len(listed) if isinstance(listed, list) else 0
            rows.append(
                (
                    "Unapplied states",
                    f"{count} states…" if count else "0",
                    "unapplied" if count else None,
                )
            )
            warned = len(_warnings(table.get("warnings")))
            rows.append(
                (
                    "Warnings",
                    f"{warned} warnings…" if warned else "0",
                    "warnings" if warned else None,
                )
            )
            if tool == "protonation":
                rows.extend(_record_rows(table, titrated=counted == "groups"))
        return rows

    def warnings(self, tool: str, text: Shown) -> list[tuple[str, str]]:
        """Return the warnings a tool shows, each a key and a text: its stage's, the membrane's."""
        if tool not in {"prepare", "ensemble"}:
            return []
        found = self.membrane_warning(text) if tool == "prepare" else []
        held = self.artefacts()
        listed = held["structure"].summary.get("warnings") if "structure" in held else None
        if isinstance(listed, list):
            found.extend((str(said), str(said)) for said in listed)
        return found

    def membrane_warning(self, text: Shown) -> list[tuple[str, str]]:
        """Warn where the pore, or OPM's membrane with it, sits off the paired study's membrane."""
        record = self.record()
        if record is None:
            return []
        membrane, study = self.membrane()
        whose = f"study {study}'s membrane" if study is not None else "the default membrane"
        centre = text(membrane.centre_z_nm, "nm", exact=True)
        if record.height == "file" and placed_in_membrane(Path(record.source.name)):
            if abs(membrane.centre_z_nm) <= MEMBRANE_OFF_NM:
                return []
            said = (
                "The pore keeps its position from the OPM file. The membrane there is centred at "
                f"z = 0, but {whose} is centred at {centre}. Centre the membrane at 0 in the "
                "continuum model, or enter a height in Centre, z and save."
            )
            return [(f"membrane-file-{membrane.centre_z_nm}", said)]
        off = record.off_membrane_nm(membrane.centre_z_nm)
        if off is None:
            return []
        said = (
            f"The registration residues are centred at z = {text(record.centroid_z_nm, 'nm')}, "
            f"but {whose} is centred at {centre}. The pore is {text(abs(off), 'nm')} away from "
            f"the membrane's centre. Set Centre, z to {centre} and save, or move the membrane in "
            "the continuum model."
        )
        return [(f"membrane-{record.centroid_z_nm}-{membrane.centre_z_nm}", said)]

    def orientation_note(self) -> str | None:
        """Say from which file and how the record's axis was prepared; None where none was."""
        record = self.record()
        if record is None:
            return None
        return f"Prepared from {record.source.name}, its axis {record.method}."

    def leaflets(self, text: Shown) -> str:
        """Say whose membrane the leaflets drawn are, and its centre and thickness."""
        membrane, study = self.membrane()
        shape = (
            f"centred at {text(membrane.centre_z_nm, 'nm', exact=True)}, "
            f"{text(membrane.thickness_nm, 'nm', exact=True)} thick"
        )
        if study is not None:
            return (
                f"The leaflets show the membrane of study {study}, {shape}. It is set in the "
                "study's continuum model."
            )
        return f"No study uses this model yet, so the leaflets show the default membrane, {shape}."


def draft(model: MolecularModel | None) -> Draft:
    """Return what Prepare holds of a model, following its prepared record until a value is typed.

    Untyped, the draft takes the record's choices, a typed axis's angles among them, or, where
    the file was not prepared, the membrane's centre, or the file's own height where it is placed
    in its membrane. What was typed goes once the model names another file, by whichever route.
    None gives a fresh draft, held nowhere.
    """
    if model is None:
        return Draft()
    held = _DRAFTS.setdefault((model.project.root, model.name), Draft())
    source = model.raw_source()
    # A model file that does not load names no file yet: what was typed waits for it.
    if held.typed and source in (None, held.source):
        return held
    record = model.record()
    if record is None:
        fresh = Draft(
            centre=model.membrane()[0].centre_z_nm,
            keep_height=placed_in_membrane(source),
            source=source,
        )
        held.update(**{each.name: getattr(fresh, each.name) for each in fields(fresh)})
        return held
    tilt, azimuth = _angles_of(record.axis)
    typed = record.method == "typed"
    registration = record.registration_residues
    held.update(
        tilt=tilt if typed else None,
        azimuth=azimuth if typed else None,
        cis_end=record.cis_end,
        registration="" if registration is None else f"{registration[0]}:{registration[1]}",
        centre=record.centroid_z_nm,
        keep_height=record.height == "file",
        typed=False,
        source=source,
    )
    return held


def placed_in_membrane(source: Path | None) -> bool:
    """Say whether a structure file came from OPM, placed with its membrane's centre at z = 0."""
    return source is not None and source.name.lower().endswith(OPM_SUFFIX)


def prepare_choices(model: MolecularModel, held: Draft, *, typed: bool) -> dict[str, Any]:
    """Return ``orient_pore``'s choices from the model's chains and the draft.

    With ``typed``, a typed tilt gives the axis; without, the axis is estimated.

    Raises
    ------
    InvalidValueError
        If the registration residues are not two whole numbers, as ``164:186``.
    """
    axis = None
    if typed and held.tilt is not None:
        axis = axis_of_angles(float(held.tilt), float(held.azimuth or 0.0))
    return {
        "chains": model.kept_chains().replace("+", ","),
        "cis_end": held.cis_end,
        "registration_residues": _registration(held.registration),
        "centroid_z_nm": None if held.keep_height else float(held.centre or 0.0),
        "keep_height": held.keep_height,
        "axis": axis,
    }


def estimate(model: MolecularModel, held: Draft) -> tuple[float, float, str]:
    """Estimate the pore's axis of the file a preparation reads: its tilt, azimuth and method.

    The angles are in degrees from the file's z, as the draft holds them; nothing is written
    into the project.

    Raises
    ------
    InvalidValueError
        If the model names no structure file, or its registration residues do not read.
    NanopnpError
        If the preparation refuses the file.
    """
    source = model.raw_source()
    if source is None:
        raise InvalidValueError(
            "The model has no structure file, so its axis cannot be estimated.",
            case_paths=("structure.source.path",),
        )
    chosen = prepare_choices(model, held, typed=False)
    placed = placement(pore_atoms(source, chosen.pop("chains")), **chosen)
    tilt, azimuth = _angles_of(placed.axis)
    return tilt, azimuth, placed.method


def pore_atoms(source: Path, chains: str) -> PoreAtoms:
    """Return the atoms a preparation reads of ``source``, read once for its time and chains."""
    key = (source, source.stat().st_mtime_ns, chains)
    if key not in _PORES:
        while len(_PORES) >= PORES_KEPT:
            _PORES.pop(next(iter(_PORES)))
        _PORES[key] = read_pore(source, chains)
    return _PORES[key]


def _placed(atoms: PoreAtoms, chosen: Mapping[str, Any]) -> Placement:
    # The view and the form each ask where the one draft stands, and an axis sought in the
    # channel takes seconds: the last answer is kept while the atoms and the choices stand.
    kept = next(iter(_PLACED), None)
    if kept is None or kept[0] is not atoms or kept[1] != chosen:
        kept = (atoms, dict(chosen), placement(atoms, **chosen))
        _PLACED[:] = [kept]
    return kept[2]


def draft_placement(
    model: MolecularModel, held: Draft
) -> tuple[Path, Placement, tuple[float, float]]:
    """Return the file a preparation reads, where a save of the draft would place it, and its z.

    The z is the placed C-alphas' lowest and highest, in Å. A blank tilt takes the estimated
    axis; nothing is written.

    Raises
    ------
    InvalidValueError
        If the model names no structure file, or its registration residues do not read.
    NanopnpError
        If the preparation refuses the file.
    """
    source = model.raw_source()
    if source is None or not source.is_file():
        raise InvalidValueError(
            "The model has no structure file to prepare.",
            case_paths=("structure.source.path",),
        )
    chosen = prepare_choices(model, held, typed=True)
    atoms = pore_atoms(source, chosen.pop("chains"))
    placed = _placed(atoms, chosen)
    z = (atoms.calpha_a @ placed.rotation.T + placed.shift_a)[:, 2]
    return source, placed, (float(z.min()), float(z.max()))


# A PDB file's coordinates have three digits in ångströms, so a height has four in nanometres.
_HEIGHT_DIGITS = 4


def centre_shown(model: MolecularModel, held: Draft) -> float | None:
    """Return the height the registration centre has as the draft stands, in nm.

    Where the file's height is kept, it is the height a save would give, to a PDB file's digits;
    None where the preparation refuses the file, which *Orientation* says.
    """
    if not held.keep_height:
        return held.centre
    if not held.typed and model.record() is not None:
        return round(held.centre, _HEIGHT_DIGITS)
    try:
        return round(draft_placement(model, held)[1].centroid_z_nm, _HEIGHT_DIGITS)
    except (*REFUSED, RuntimeError):
        return None


def save_prepared(model: MolecularModel, held: Draft) -> Path:
    """Write the prepared structure into the project's inputs and return it; the draft follows it.

    The caller names the file in the model, ``structure.source.path``, and the model's chains as
    that file does, by :meth:`MolecularModel.chains_in`.

    Raises
    ------
    InvalidValueError
        If the model names no structure file, or its registration residues do not read.
    NanopnpError
        If the preparation refuses the file.
    """
    source = model.raw_source()
    if source is None:
        raise InvalidValueError(
            "The model has no structure file to prepare.",
            case_paths=("structure.source.path",),
        )
    chosen = prepare_choices(model, held, typed=True)
    written = prepared_pore(source, directory=model.project.root / INPUTS_FOLDER, **chosen)
    held.typed = False
    return written


def edit_text(entry: object) -> str:
    """Return an edit as a line: its residue, then what it sets."""
    if not isinstance(entry, dict):
        return str(entry)
    rest = ", ".join(
        f"{EDIT_KINDS.get(str(key), str(key)).lower()} {value}"
        for key, value in entry.items()
        if key != "residue"
    )
    return f"{entry.get('residue', '?')}: {rest}"


def _record_beside(file: Path) -> PreparationRecord | None:
    beside = file.with_suffix(".prepare.json")
    try:
        return PreparationRecord.model_validate_json(beside.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _mapping(value: object) -> dict[str, Any]:
    return dict(value) if isinstance(value, dict) else {}


def _joined(value: object) -> str:
    return ", ".join(str(item) for item in value) if isinstance(value, list) else "?"


def _charges(value: object, text: Shown) -> str:
    return ", ".join(text(each, "e") for each in value) if isinstance(value, list) else "?"


def _gate_text(gate: Mapping[str, Any], text: Shown) -> str:
    measured = next((v for k, v in gate.items() if k.startswith("measured")), None)
    limit = next((v for k, v in gate.items() if k.startswith(("limit", "budget"))), None)
    unit = "°" if any(key.endswith("_deg") for key in gate) else "nm"
    return f"{text(measured, unit)} of {text(limit, unit, exact=True)} allowed"


def _angles_of(axis: tuple[float, float, float]) -> tuple[float, float]:
    tilt, azimuth = angles_of_axis(axis)
    tilt = round(tilt, 3)
    # An axis whose shown tilt is 0 has no azimuth to speak of.
    return tilt, round(azimuth, 3) if tilt else 0.0


def _registration(text: str) -> tuple[int, int] | None:
    if not text.strip():
        return None
    first, _, last = text.partition(":")
    try:
        return int(first), int(last)
    except ValueError:
        raise InvalidValueError(
            f"The registration residues are {text}. Enter the first and the last residue, such as "
            "164:186."
        ) from None


def _unapplied(listed: list[object], text: Shown) -> list[str]:
    lines = []
    for entry in listed:
        row = _mapping(entry)
        lines.append(
            f"{row.get('residue', '?')}, chain {row.get('chain', '?')}: applied "
            f"{_signed(row.get('applied_e'), text)}, PROPKA's state expects "
            f"{_signed(row.get('expected_e'), text)}"
            f" ({row.get('frames', '?')} frame{'' if row.get('frames') == 1 else 's'})"
        )
    return lines


def _unapplied_keys(listed: list[object], recorded: object) -> list[str]:
    # The chain characters the protonation stage wrote its PQR with, as Mol* reads them back.
    letters = {str(k): str(v) for k, v in recorded.items()} if isinstance(recorded, dict) else {}
    keys = []
    for entry in listed:
        row = _mapping(entry)
        number = str(row.get("residue", "")).split(" ")[-1]
        keys.append(f"{_chain_id(str(row.get('chain', '')), letters)}:{number}")
    return keys


def _differences(listed: list[object], text: Shown) -> list[str]:
    lines = []
    for entry in listed:
        row = _mapping(entry)
        charges = _mapping(row.get("charges_e"))
        frames = row.get("frames")
        numbers = [int(each) + 1 for each in frames] if isinstance(frames, list) else []
        said = ", ".join(
            f"chain {chain} {_signed(charge, text)}" for chain, charge in sorted(charges.items())
        )
        lines.append(
            f"{row.get('residue', '?')}: {said}, in frame{'' if len(numbers) == 1 else 's'} "
            f"{', '.join(str(each) for each in numbers) or '?'}"
        )
    return lines


def _signed(value: object, text: Shown) -> str:
    if not isinstance(value, int | float) or isinstance(value, bool):
        return "?"
    return f"{'+' if value > 0 else ''}{text(value, 'e')}"


def _record_rows(table: Mapping[str, Any], *, titrated: bool) -> list[Readout]:
    # The record's source of the charges and the prepared structure's variant label.
    listed = table.get("chain_differences")
    count = len(listed) if isinstance(listed, list) else 0
    if table.get("source") == "inputs.pqr":
        charges = "The PQR file"
    elif titrated:
        charges = "PDB2PQR, with PROPKA's states"
    else:
        charges = "PDB2PQR, with no titration"
    variant = table.get("variant")
    return [
        (
            "Differences",
            f"{count} residues…" if count else "0",
            "differences" if count else None,
        ),
        ("Charges set by", charges, None),
        ("Variant label", str(variant) if variant else "none", None),
    ]


def _warnings(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(entry) for entry in value]
    if not isinstance(value, dict):
        return []
    lines = []
    for message, count in value.items():
        # A message kept as a tuple's text reads as its parts.
        said = " ".join(str(message).strip("()").replace("'", "").replace(",", "").split())
        times = f" ({count} times)" if isinstance(count, int) and count > 1 else ""
        lines.append(f"● {said}{times}")
    return lines
