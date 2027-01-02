"""VER-57, FR-12, QR-12: the protonation stage on fragments of 2WCD chain A."""

from __future__ import annotations

import dataclasses
import sys
from collections.abc import Callable, Sequence
from importlib import resources
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from nanopnp.charge.pqr import (
    PQRError,
    PQRFrame,
    is_hydrogen,
    parent_residue,
    read_pqr,
    write_pqr,
)
from nanopnp.charge.protonation import (
    ProtonationError,
    ProtonationStage,
    ProtonationTable,
    export_pqr,
    frame_pdb,
    pdb2pqr_arguments,
    pqr_frames,
)
from nanopnp.core.stages import CancelFlag, Cancelled
from nanopnp.io.artefact import ProtonationArtefact, StageInputs, StructureArtefact
from nanopnp.io.case import (
    CaseDocument,
    CaseValidationError,
)
from nanopnp.io.resolved import ResolvedEdit, ResolvedProtonation
from nanopnp.io.store import Store
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.structure.ensemble import AlignedEnsemble

pytest.importorskip("pdb2pqr", reason="the structure extra carries PDB2PQR")

Fragment = Callable[..., AlignedEnsemble]

# GLU 18 to LEU 26 of chain A: knowledge/07-software-stack/03-charge-and-electrostatics.md.
FRAGMENT = (18, 26)

HISTIDINE = (285, 292)

CASE = """\
schema: nanopnp/case/v0.10
name: {name}
{inputs}{structure}{charge}electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.15
  parameters: willems2020_nacl
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: epnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
"""


def _case(
    tmp_path: Path,
    *,
    charge: str = "",
    pqr: Path | None = None,
    structure: bool = True,
    mesh: bool = False,
) -> CaseDocument:
    inputs = ""
    if pqr is not None or mesh:
        inputs = "inputs:\n"
        if pqr is not None:
            inputs += f"  pqr: {{path: {pqr}, format: pqr}}\n"
        if mesh:
            inputs += "  mesh: {path: pore.msh, format: msh41}\n"
    block = (
        f"structure:\n  source: {{path: {tmp_path / 'fragment.pdb'}}}\n"
        "  symmetry: {point_group: C1, axis: z}\n"
        if structure
        else ""
    )
    return loads_case(
        CASE.format(
            name="fragment",
            inputs=inputs,
            structure=block,
            charge=f"charge: {{{charge}}}\n" if charge else "",
        )
    )


def _inputs(tmp_path: Path, ensemble: AlignedEnsemble, case: CaseDocument) -> StageInputs:
    path = ensemble.write(tmp_path / f"ensemble-{ensemble.digest()[:12]}.npz")
    structure = StructureArtefact(
        parameters={"ensemble": ensemble.digest()}, payload={"ensemble": path}
    )
    return StageInputs(resolved=resolve(case), upstream={"structure": structure})


def _artefact(
    tmp_path: Path,
    ensemble: AlignedEnsemble,
    *,
    charge: str = "",
    store: Store | None = None,
) -> ProtonationArtefact:
    stage = ProtonationStage(workspace=tmp_path / "workspace", store=store)
    return stage.run(_inputs(tmp_path, ensemble, _case(tmp_path, charge=charge)))


def _run(
    tmp_path: Path,
    ensemble: AlignedEnsemble,
    *,
    charge: str = "",
    store: Store | None = None,
) -> tuple[ProtonationTable, dict[str, Any]]:
    artefact = _artefact(tmp_path, ensemble, charge=charge, store=store)
    return ProtonationTable.read(artefact.payload["protonation"]), dict(artefact.summary)


def _charmm() -> dict[str, dict[str, float]]:
    text = (resources.files("pdb2pqr") / "dat" / "CHARMM.DAT").read_text(encoding="utf-8")
    table: dict[str, dict[str, float]] = {}
    for line in text.splitlines():
        fields = line.split("#", 1)[0].split()
        if len(fields) >= 4:
            table.setdefault(fields[0], {})[fields[1]] = float(fields[2])
    return table


def _residues(table: ProtonationTable) -> dict[str, float]:
    return {
        f"{parent_residue(name)} {resid}": float(charge)
        for name, resid, charge in zip(
            table.residue_name.tolist(),
            table.residue_resid.tolist(),
            table.residue_charge_e[0],
            strict=True,
        )
    }


# -- the force field's own charges -------------------------------------------


@pytest.mark.parametrize("charge", ["titration: none", "ph: 8.0"])
def test_ver57_charges_are_charmm_dat_and_q_net_the_hand_count(
    tmp_path: Path, fragment_2wcd: Fragment, charge: str
) -> None:
    table, summary = _run(tmp_path, fragment_2wcd(*FRAGMENT), charge=charge)
    charmm = _charmm()
    (frame,) = pqr_frames(table)
    pqr = read_pqr(tmp_path / "workspace" / next(iter(_frame_pqrs(tmp_path))))[0]
    for name, resname, written, value in zip(
        pqr.name.tolist(), pqr.resname.tolist(), _written_names(tmp_path), pqr.charge_e, strict=True
    ):
        sources = ("NTER", "CTER") if written == "TER" else (resname,)
        expected = [charmm[source][name] for source in sources if name in charmm[source]]
        assert expected, f"{resname} {name} is in no CHARMM.DAT entry"
        assert abs(value - expected[0]) <= 1e-6, f"{resname} {name}"
    np.testing.assert_array_equal(frame.charge_e, pqr.charge_e)
    assert table.q_net_e() == pytest.approx([-3.0], abs=1e-9)
    assert summary["q_net_e"] == [-3.0]
    assert _residues(table) == pytest.approx(
        {
            "GLU 18": 0.0,
            "THR 19": 0.0,
            "ALA 20": 0.0,
            "ASP 21": -1.0,
            "GLY 22": 0.0,
            "ALA 23": 0.0,
            "LEU 24": 0.0,
            "ASP 25": -1.0,
            "LEU 26": -1.0,
        },
        abs=1e-6,
    )


def _frame_pqrs(tmp_path: Path) -> list[str]:
    root = tmp_path / "workspace"
    return sorted(str(path.relative_to(root)) for path in root.rglob("frame.pqr"))


def _written_names(tmp_path: Path) -> list[str]:
    path = tmp_path / "workspace" / _frame_pqrs(tmp_path)[0]
    return [
        line[17:21].strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith("ATOM")
    ]


def test_ver57_without_titration_the_ph_reaches_nothing(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    from nanopnp.charge.protonation import run_pdb2pqr
    from nanopnp.structure.ensemble import chain_characters

    low = ResolvedProtonation(ph=3.0, titration="none")
    high = ResolvedProtonation(ph=9.0, titration="none")
    assert pdb2pqr_arguments(low) == pdb2pqr_arguments(high)
    assert not any("ph" in flag or "titration" in flag for flag in pdb2pqr_arguments(low))
    ensemble = fragment_2wcd(*FRAGMENT)
    heavy = np.flatnonzero(ensemble.element != "H")
    pdb = tmp_path / "fragment.pdb"
    pdb.write_bytes(frame_pdb(ensemble, 0, heavy, chain_characters(ensemble.chain.tolist())))
    charges = []
    for settings, name in ((low, "low.pqr"), (high, "high.pqr")):
        run_pdb2pqr(pdb, tmp_path / name, settings)
        charges.append(read_pqr(tmp_path / name)[0].charge_e)
    np.testing.assert_array_equal(charges[0], charges[1])


def test_ver57_propka_across_a_pka_changes_exactly_the_acids(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    acid, _ = _run(tmp_path / "acid", fragment_2wcd(*FRAGMENT), charge="ph: 2.0")
    basic, _ = _run(tmp_path / "basic", fragment_2wcd(*FRAGMENT), charge="ph: 8.0")
    low, high = _residues(acid), _residues(basic)
    changed = sorted(label for label in low if abs(low[label] - high[label]) > 1e-6)
    assert changed == ["ASP 21", "ASP 25", "GLU 18"]
    assert acid.q_net_e() == pytest.approx([0.0], abs=1e-9)
    assert basic.q_net_e() == pytest.approx([-3.0], abs=1e-9)
    column = acid.residue_resid.tolist().index(26)
    assert bool(acid.unapplied[0, column]) == (acid.expected_charge_e[0, column] == 0.0)


# PHY-16
def test_ver57_the_n_terminus_at_ph_9_is_unapplied(tmp_path: Path, fragment_2wcd: Fragment) -> None:
    table, summary = _run(tmp_path, fragment_2wcd(*FRAGMENT), charge="ph: 9.0")
    column = table.residue_resid.tolist().index(18)
    assert bool(table.unapplied[0, column])
    assert table.expected_charge_e[0, column] == -1.0
    assert round(float(table.residue_charge_e[0, column])) == 0
    groups = {
        str(kind): float(table.group_pka[0, index])
        for index, (owner, kind) in enumerate(
            zip(table.group_residue.tolist(), table.group_type.tolist(), strict=True)
        )
        if owner == column
    }
    assert set(groups) == {"N+", "COO"}
    assert groups["N+"] < 9.0
    assert {key: summary["unapplied"][0][key] for key in ("chain", "residue", "frames")} == {
        "chain": "A",
        "residue": "GLU 18",
        "frames": 1,
    }


def test_ver57_a_c_terminal_acid_keeps_both_carboxyl_groups(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    table, _ = _run(tmp_path, fragment_2wcd(18, 21), charge="ph: 8.0")
    column = table.residue_resid.tolist().index(21)
    owned = [
        (str(kind), str(label).split()[0])
        for owner, kind, label in zip(
            table.group_residue.tolist(),
            table.group_type.tolist(),
            table.group_label.tolist(),
            strict=True,
        )
        if owner == column
    ]
    assert sorted(owned) == [("COO", "ASP"), ("COO", "C-")]
    assert table.expected_charge_e[0, column] == -2.0


def _with_hydrogens(tmp_path: Path, ensemble: AlignedEnsemble) -> AlignedEnsemble:
    table, _ = _run(tmp_path / "hydrogens", ensemble)
    (frame,) = pqr_frames(table)
    resname = np.where(frame.resname == "HIS", "HSE", frame.resname)
    return AlignedEnsemble(
        positions_nm=(frame.positions_A[None] / 10.0).astype(np.float32),
        element=np.array(["H" if is_hydrogen(name) else name[0] for name in frame.name.tolist()]),
        name=frame.name,
        resname=resname,
        resid=frame.resid,
        icode=frame.icode,
        chain=frame.chain,
        header={"frames": {"indices": [0]}},
    )


def test_ver57_a_hse_named_histidine_is_titrated_as_his(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    from nanopnp.structure.ensemble import chain_characters

    plain = fragment_2wcd(*HISTIDINE)
    renamed = dataclasses.replace(
        plain, resname=np.where(plain.resname == "HIS", "HSE", plain.resname)
    )
    heavy = np.flatnonzero(plain.element != "H")
    chains = chain_characters(plain.chain.tolist())
    assert frame_pdb(plain, 0, heavy, chains) == frame_pdb(renamed, 0, heavy, chains)
    reference, _ = _run(tmp_path / "his", plain)
    hydrogenated = _with_hydrogens(tmp_path, plain)
    assert "HSE" in hydrogenated.resname.tolist()
    assert int((hydrogenated.element == "H").sum()) > 0
    found, _ = _run(tmp_path / "hse", hydrogenated)
    assert _residues(found) == pytest.approx(_residues(reference), abs=1e-6)
    np.testing.assert_array_equal(found.tautomer, reference.tautomer)
    assert found.q_net_e() == pytest.approx(reference.q_net_e(), abs=1e-9)


@pytest.mark.parametrize("names", [("OC1", "OC2"), ("O1", "O2")])
def test_ver57_a_gromacs_named_c_terminus_keeps_its_oxygens_where_they_are(
    tmp_path: Path, fragment_2wcd: Fragment, names: tuple[str, str]
) -> None:
    # The deposited chain has no OXT, so PDB2PQR's own pair gives the fragment both oxygens.
    table, _ = _run(tmp_path / "built", fragment_2wcd(*HISTIDINE))
    (frame,) = pqr_frames(table)
    keep = np.array([not is_hydrogen(name) for name in frame.name.tolist()])
    name = frame.name[keep]
    assert {"OT1", "OT2"} <= set(name.tolist())
    positions_A = frame.positions_A[keep].copy()
    # Off the place PDB2PQR would give it, by more than the registration allows.
    positions_A[name == "OT2"] += [0.02, 0.0, 0.0]

    def ensemble(first: str, second: str) -> AlignedEnsemble:
        renamed = np.where(name == "OT1", first, np.where(name == "OT2", second, name))
        return AlignedEnsemble(
            positions_nm=(positions_A[None] / 10.0).astype(np.float32),
            element=np.array([label[0] for label in name.tolist()]),
            name=renamed,
            resname=frame.resname[keep],
            resid=frame.resid[keep],
            icode=frame.icode[keep],
            chain=frame.chain[keep],
            header={"frames": {"indices": [0]}},
        )

    found, _ = _run(tmp_path / "gromacs", ensemble(*names))
    reference, _ = _run(tmp_path / "pdb", ensemble("O", "OXT"))
    np.testing.assert_array_equal(found.positions_nm, reference.positions_nm)
    np.testing.assert_array_equal(found.charge_e, reference.charge_e)
    (kept,) = pqr_frames(found)
    for label in ("OT1", "OT2"):
        np.testing.assert_allclose(
            kept.positions_A[kept.name == label], positions_A[name == label], atol=2e-3
        )


# -- the gates, each naming its frame ---------------------------------------


def _stand_in(
    monkeypatch: pytest.MonkeyPatch,
    edit: Callable[[list[str]], list[str]],
    **record: list[str],
) -> None:
    def fake(
        pdb: Path, pqr: Path, settings: ResolvedProtonation, pins: object = ()
    ) -> dict[str, Any]:
        del settings, pins
        lines = [
            f"{line[:54]} 0.0000 1.5000"
            for line in pdb.read_text(encoding="ascii").splitlines()
            if line.startswith("ATOM")
        ]
        pqr.write_text("\n".join(edit(lines)) + "\n", encoding="ascii")
        return {"pka": [], "missing": [], "warnings": {}, **record}

    monkeypatch.setattr("nanopnp.charge.protonation.stage.run_pdb2pqr", fake)


def _two_frames(fragment_2wcd: Fragment) -> AlignedEnsemble:
    ensemble = fragment_2wcd(*FRAGMENT, frames=2)
    positions = ensemble.positions_nm.copy()
    positions[1, 5] += np.float32(0.05)
    return dataclasses.replace(ensemble, positions_nm=positions)


@pytest.mark.parametrize(
    ("edit", "record", "match"),
    [
        (
            lambda lines: lines,
            {"missing": ["OXT of LEU 26 of chain 'A'"]},
            "failed to parameterise",
        ),
        (
            lambda lines: [*lines[:3], lines[3][:-7], *lines[4:]],
            {},
            "does not read as one frame",
        ),
        (
            lambda lines: [lines[0].replace(" 0.0000 1.5000", " 0.5000 0.0000"), *lines[1:]],
            {},
            "radius that is not positive",
        ),
        (
            lambda lines: [lines[0].replace(" 0.0000 1.5000", " 0.5000 1.5000"), *lines[1:]],
            {},
            "Q_net = 0.5 e",
        ),
        (lambda lines: lines[:-3], {}, "does not hold the frame it was given"),
    ],
    ids=["missed-atom", "no-radius", "zero-radius", "fractional-q-net", "dropped-atoms"],
)
def test_ver57_each_gate_names_its_frame(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    fragment_2wcd: Fragment,
    edit: Callable[[list[str]], list[str]],
    record: dict[str, Any],
    match: str,
) -> None:
    _stand_in(monkeypatch, edit, **record)
    with pytest.raises(ProtonationError, match=match) as raised:
        _run(tmp_path, _two_frames(fragment_2wcd))
    assert "frame 0" in str(raised.value)


def test_ver57_an_unedited_stand_in_passes_every_gate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fragment_2wcd: Fragment
) -> None:
    _stand_in(monkeypatch, lambda lines: lines)
    table, summary = _run(tmp_path, _two_frames(fragment_2wcd))
    assert table.q_net_e() == pytest.approx([0.0, 0.0], abs=1e-9)
    assert summary["registration"]["worst_residual_A"] < 1e-3


# -- inputs.pqr: registration, mismatch and the export round trip ---------------


def _produced(tmp_path: Path, ensemble: AlignedEnsemble) -> tuple[Path, ProtonationTable]:
    stage = ProtonationStage(workspace=tmp_path / "produced")
    artefact = stage.run(_inputs(tmp_path, ensemble, _case(tmp_path)))
    payload = artefact.payload["protonation"]
    return export_pqr(payload, tmp_path / "export.pqr"), ProtonationTable.read(payload)


def _supply(
    tmp_path: Path, ensemble: AlignedEnsemble, pqr: Path
) -> tuple[ProtonationTable, dict[str, Any]]:
    stage = ProtonationStage(workspace=tmp_path / "supplied")
    artefact = stage.run(_inputs(tmp_path, ensemble, _case(tmp_path, pqr=pqr)))
    return ProtonationTable.read(artefact.payload["protonation"]), dict(artefact.summary)


ATOM_TABLE = (
    "frame_offsets",
    "positions_nm",
    "charge_e",
    "radius_nm",
    "name",
    "resname",
    "chain",
    "resid",
    "icode",
    "residue_chain",
    "residue_resid",
    "residue_icode",
    "residue_name",
    "residue_charge_e",
    "tautomer",
)


# IF-02
def test_ver57_the_export_resupplied_is_bitwise_the_payload(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    ensemble = _two_frames(fragment_2wcd)
    exported, produced = _produced(tmp_path, ensemble)
    assert exported.read_text(encoding="utf-8").count("MODEL") == 2
    supplied, summary = _supply(tmp_path, ensemble, exported)
    for key in ATOM_TABLE:
        left, right = getattr(produced, key), getattr(supplied, key)
        assert left.dtype == right.dtype, key
        assert left.tobytes() == right.tobytes(), key
    assert summary["registration"]["moved_frames"] == []
    assert summary["source"] == "inputs.pqr"


def test_ver57_a_moved_pqr_registers_to_its_ensemble(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    ensemble = _two_frames(fragment_2wcd)
    exported, produced = _produced(tmp_path, ensemble)
    angle = np.radians(20.0)
    rotation = np.array(
        [[np.cos(angle), -np.sin(angle), 0.0], [np.sin(angle), np.cos(angle), 0.0], [0, 0, 1.0]]
    )
    frames = [
        dataclasses.replace(frame, positions_A=frame.positions_A @ rotation.T + [30.0, -5.0, 2.0])
        for frame in read_pqr(exported)
    ]
    moved = write_pqr(tmp_path / "moved.pqr", frames)
    supplied, summary = _supply(tmp_path, ensemble, moved)
    assert summary["registration"]["moved_frames"] == [0, 1]
    assert summary["registration"]["worst_residual_A"] <= 0.01
    difference_A = np.abs(supplied.positions_nm - produced.positions_nm).max() * 10.0
    assert difference_A <= 0.01
    np.testing.assert_array_equal(supplied.charge_e, produced.charge_e)


def test_ver57_a_pqr_missing_a_flippable_atom_is_refused(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    ensemble = fragment_2wcd(*HISTIDINE)
    exported, _ = _produced(tmp_path, ensemble)
    (frame,) = read_pqr(exported)
    keep = ~((frame.resid == 292) & (frame.name == "NE2"))
    assert int((~keep).sum()) == 1
    edited = write_pqr(
        tmp_path / "edited.pqr",
        [
            PQRFrame(
                **{
                    field.name: getattr(frame, field.name)[keep]
                    for field in dataclasses.fields(PQRFrame)
                }
            )
        ],
    )
    with pytest.raises(PQRError, match=r"frame 0 does not register.*holds 2 N atoms of HIS 292"):
        _supply(tmp_path, ensemble, edited)


def test_ver57_a_pqr_of_another_frame_is_refused_naming_it(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    ensemble = fragment_2wcd(*FRAGMENT, frames=2)
    positions = ensemble.positions_nm.copy()
    positions[1, 5] += np.float32(0.05)
    ensemble = dataclasses.replace(ensemble, positions_nm=positions)
    exported, _ = _produced(tmp_path, ensemble)
    first, second = read_pqr(exported)
    swapped = write_pqr(tmp_path / "swapped.pqr", [second, first])
    with pytest.raises(PQRError, match=r"frame 0 does not register to stage 1's frame 0"):
        _supply(tmp_path, ensemble, swapped)


def test_ver57_a_pqr_without_structure_is_read_as_it_stands(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    exported, produced = _produced(tmp_path, fragment_2wcd(*FRAGMENT))
    case = _case(tmp_path, pqr=exported, structure=False, mesh=True)
    stage = ProtonationStage(workspace=tmp_path / "alone")
    artefact = stage.run(StageInputs(resolved=resolve(case)))
    table = ProtonationTable.read(artefact.payload["protonation"])
    assert table.positions_nm.tobytes() == produced.positions_nm.tobytes()
    assert artefact.inputs.keys() == {"pqr"}


# -- side chains PDB2PQR turns -------------------------------------------------------


def _joined(*parts: AlignedEnsemble) -> AlignedEnsemble:
    atoms = {
        key: np.concatenate([getattr(part, key) for part in parts])
        for key in ("element", "name", "resname", "resid", "icode", "chain")
    }
    positions = np.concatenate([part.positions_nm for part in parts], axis=1)
    return AlignedEnsemble(positions_nm=positions, header=parts[0].header, **atoms)


# PDB2PQR's debumping turns all beyond C-beta about C-alpha to C-beta, a terminal oxygen too.
def _turn_side_chain(
    frame: PQRFrame, resid: int, degrees: float, *, terminal: bool = False
) -> PQRFrame:
    own = frame.resid == resid
    pivot = frame.positions_A[own & (frame.name == "CA")][0]
    axis = frame.positions_A[own & (frame.name == "CB")][0] - pivot
    axis /= np.linalg.norm(axis)
    still = ["N", "CA", "C", "O", "OT1", "CB", "HN", "HA", "HB1", "HB2"]
    beyond = own & ~np.isin(frame.name, still if terminal else [*still, "OT2"])
    angle = np.radians(degrees)
    arm = frame.positions_A[beyond] - pivot
    positions = frame.positions_A.copy()
    positions[beyond] = pivot + (
        arm * np.cos(angle)
        + np.cross(axis, arm) * np.sin(angle)
        + np.outer(arm @ axis, axis) * (1.0 - np.cos(angle))
    )
    return dataclasses.replace(frame, positions_A=np.round(positions, 3))


def test_ver57_a_side_chain_pdb2pqr_turns_off_a_clash_is_kept_and_recorded(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    # At pH 4.5 the proton PDB2PQR gives GLU 246 of chain E lands 0.84 A from a hydrogen
    # of HIS 292, and its debumping turns the whole side chain.
    ensemble = _joined(fragment_2wcd(246, 246, chain="E"), fragment_2wcd(292, 292, chain="E"))
    stage = ProtonationStage(workspace=tmp_path / "produced")
    artefact = stage.run(_inputs(tmp_path, ensemble, _case(tmp_path, charge="ph: 4.5")))
    registration = dict(artefact.summary)["registration"]
    assert registration["turned_residues"] == [{"chain": "E", "residue": "GLU 246", "frames": [0]}]
    assert registration["turned_atoms"] == 4  # CG, CD, OE1, OE2
    assert registration["worst_turned_A"] == pytest.approx(0.95, abs=0.01)
    assert registration["worst_residual_A"] <= 0.01

    exported = export_pqr(artefact.payload["protonation"], tmp_path / "export.pqr")
    supplied, summary = _supply(tmp_path, ensemble, exported)
    produced = ProtonationTable.read(artefact.payload["protonation"])
    assert supplied.positions_nm.tobytes() == produced.positions_nm.tobytes()
    assert summary["registration"]["turned_atoms"] == 4
    assert summary["registration"]["moved_frames"] == []


def test_ver57_a_side_chain_that_is_bent_rather_than_turned_is_refused(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    ensemble = fragment_2wcd(*FRAGMENT)
    exported, _ = _produced(tmp_path, ensemble)
    (frame,) = read_pqr(exported)
    atom = (frame.resid == 18) & (frame.name == "CD")
    positions = frame.positions_A.copy()
    positions[atom] += 0.3
    bent = write_pqr(tmp_path / "bent.pqr", [dataclasses.replace(frame, positions_A=positions)])
    with pytest.raises(PQRError, match=r"does not register.*CD of GLU 18"):
        _supply(tmp_path, ensemble, bent)


@pytest.mark.parametrize(
    ("given", "resid", "names", "refused"),
    [
        (HISTIDINE, 286, None, r"heavy atoms lie farther .*the first is N of"),
        ((35, 37), 36, ["CG", "CD"], r"the first is CG of PRO 36"),
    ],
    ids=["a whole residue", "a proline ring off its N"],
)
def test_ver57_atoms_moved_off_their_residue_are_not_taken_for_a_turn(
    tmp_path: Path,
    fragment_2wcd: Fragment,
    given: tuple[int, int],
    resid: int,
    names: list[str] | None,
    refused: str,
) -> None:
    ensemble = fragment_2wcd(*given)
    exported, _ = _produced(tmp_path, ensemble)
    (frame,) = read_pqr(exported)
    if names is None:
        # The turned last residue beside it is not what is wrong.
        positions = _turn_side_chain(frame, given[1], 30.0, terminal=True).positions_A.copy()
        positions[frame.resid == resid] += 0.3
    else:
        positions = _turn_side_chain(frame, resid, 30.0).positions_A
    edited = write_pqr(tmp_path / "edited.pqr", [dataclasses.replace(frame, positions_A=positions)])
    with pytest.raises(PQRError, match=refused):
        _supply(tmp_path, ensemble, edited)


def test_ver57_a_turned_last_residue_is_kept_only_with_its_carboxylate(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    ensemble = fragment_2wcd(*HISTIDINE)
    exported, _ = _produced(tmp_path, ensemble)
    (frame,) = read_pqr(exported)
    # 5 degrees is PDB2PQR's smallest turn, and -60 lays the oxygen beside the other one.
    for degrees in (5.0, -5.0, 30.0, -60.0, 60.0, 180.0):
        broken = write_pqr(
            tmp_path / "broken.pqr", [_turn_side_chain(frame, 292, degrees, terminal=True)]
        )
        with pytest.raises(PQRError, match=r"terminal oxygen of HIS 292 .*in the PQR"):
            _supply(tmp_path, ensemble, broken)
    whole = write_pqr(tmp_path / "whole.pqr", [_turn_side_chain(frame, 292, 30.0)])
    _, summary = _supply(tmp_path, ensemble, whole)
    assert [row["residue"][-3:] for row in summary["registration"]["turned_residues"]] == ["292"]


def test_ver57_a_terminal_oxygen_turned_with_a_rebuilt_side_chain_is_refused(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    # PDB2PQR rebuilds PHE 50 from C-beta and turns it, which leaves the terminal oxygen
    # 3.9 A from its carbon while every atom of the ensemble stands where it was.
    ensemble = fragment_2wcd(42, 50)
    keep = (ensemble.resid != 50) | np.isin(ensemble.name, ["N", "CA", "C", "O", "CB"])
    atoms = {
        key: getattr(ensemble, key)[keep]
        for key in ("element", "name", "resname", "resid", "icode", "chain")
    }
    cut = dataclasses.replace(ensemble, positions_nm=ensemble.positions_nm[:, keep], **atoms)
    with pytest.raises(ProtonationError, match=r"terminal oxygen of PHE 50 .*charge\.ph"):
        _run(tmp_path, cut)


def test_ver57_a_terminal_oxygen_that_pdb2pqr_adds_is_no_clash_with_its_own_carboxylate(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    # PDB2PQR lays the oxygen it adds 2.013 A from the other one and calls 2.0 A a clash, so a
    # carbonyl 0.05 A short, as molecular dynamics gives it, had its side chain turned for nothing.
    ensemble = fragment_2wcd(*HISTIDINE)
    last = ensemble.resid == HISTIDINE[1]
    carbon, oxygen = (np.flatnonzero(last & (ensemble.name == name))[0] for name in ("C", "O"))
    positions = ensemble.positions_nm.copy()
    bond = positions[:, oxygen] - positions[:, carbon]
    positions[:, oxygen] -= 0.005 * bond / np.linalg.norm(bond)
    table, summary = _run(tmp_path, dataclasses.replace(ensemble, positions_nm=positions))
    registration = summary["registration"]
    assert registration["turned_residues"] == []
    assert registration["added_heavy_atoms"] == 1
    (frame,) = pqr_frames(table)
    at = {
        str(name): place
        for name, place, resid in zip(frame.name, frame.positions_A, frame.resid, strict=True)
        if resid == HISTIDINE[1]
    }
    # Under the limit, or the case would not test it.
    assert 1.9 < np.linalg.norm(at["OT1"] - at["OT2"]) < 2.0
    assert np.linalg.norm(at["OT2"] - at["C"]) == pytest.approx(1.23, abs=0.03)


def test_ver57_an_oxygen_dragged_as_one_gamma_atom_takes_the_others_place_is_refused(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    # VAL 202 holds one of its two gamma atoms, and the turn lays the rebuilt one on its place,
    # so every atom of the ensemble has an atom of the PQR beside it.
    ensemble = fragment_2wcd(198, 202)
    keep = (ensemble.resid != 202) | (ensemble.name != "CG2")
    atoms = {
        key: getattr(ensemble, key)[keep]
        for key in ("element", "name", "resname", "resid", "icode", "chain")
    }
    cut = dataclasses.replace(ensemble, positions_nm=ensemble.positions_nm[:, keep], **atoms)
    exported, _ = _produced(tmp_path, cut)
    (frame,) = read_pqr(exported)
    turned = _turn_side_chain(frame, 202, 235.0, terminal=True)
    rebuilt = turned.positions_A[(turned.resid == 202) & (turned.name == "CG2")][0]
    row = np.flatnonzero((cut.resid == 202) & (cut.name == "CG1"))[0]
    positions = cut.positions_nm.copy()
    # 0.022 A apart on this backbone; on another the two can coincide.
    assert np.linalg.norm(positions[0, row] * 10.0 - rebuilt) < 0.03
    positions[0, row] = rebuilt / 10.0
    laid = dataclasses.replace(cut, positions_nm=positions)
    pqr = write_pqr(tmp_path / "turned.pqr", [turned])
    with pytest.raises(PQRError, match=r"terminal oxygen of VAL 202 .*in the PQR"):
        _supply(tmp_path, laid, pqr)


@pytest.mark.parametrize(
    ("given", "added"), [((16, 20), "ALA 20"), (HISTIDINE, "HIS 292")], ids=["none", "unturned"]
)
def test_ver57_an_added_oxygen_is_not_judged_where_no_side_chain_turned(
    tmp_path: Path, fragment_2wcd: Fragment, given: tuple[int, int], added: str
) -> None:
    # PDB2PQR repairs a stretched carbonyl to a carboxylate that is not ideal, which is
    # the structure's geometry and no turn.
    ensemble = fragment_2wcd(*given)
    last = ensemble.resid == given[1]
    carbon, oxygen = (np.flatnonzero(last & (ensemble.name == name))[0] for name in ("C", "O"))
    positions = ensemble.positions_nm.copy()
    positions[:, oxygen] += 0.25 * (positions[:, oxygen] - positions[:, carbon])
    stretched = dataclasses.replace(ensemble, positions_nm=positions)
    exported, _ = _produced(tmp_path, stretched)
    (frame,) = read_pqr(exported)
    at = {
        str(name): place
        for name, place, resid in zip(frame.name, frame.positions_A, frame.resid, strict=True)
        if resid == given[1]
    }
    bonds = [float(np.linalg.norm(at[name] - at["C"])) for name in ("OT1", "OT2")]
    assert abs(bonds[0] - bonds[1]) > 0.2, added
    _, summary = _supply(tmp_path, stretched, exported)
    assert summary["registration"]["turned_residues"] == []
    assert summary["registration"]["added_heavy_atoms"] == 1


# -- the frame cache, cancellation and the missing extra ---------------------------


def test_ver57_one_changed_frame_of_two_reprotonates_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fragment_2wcd: Fragment
) -> None:
    from nanopnp.charge import protonation

    calls: list[Path] = []
    real = protonation.run_pdb2pqr

    def counted(
        pdb: Path, pqr: Path, settings: ResolvedProtonation, pins: Sequence[ResolvedEdit] = ()
    ) -> dict[str, Any]:
        calls.append(pdb)
        return real(pdb, pqr, settings, pins)

    monkeypatch.setattr("nanopnp.charge.protonation.stage.run_pdb2pqr", counted)
    store = Store(tmp_path / "store")
    ensemble = _two_frames(fragment_2wcd)
    _, first = _run(tmp_path / "first", ensemble, store=store)
    assert len(calls) == 2 and first["cached_frames"] == 0
    positions = ensemble.positions_nm.copy()
    positions[1, 7] += np.float32(0.03)
    _, second = _run(
        tmp_path / "second", dataclasses.replace(ensemble, positions_nm=positions), store=store
    )
    assert len(calls) == 3
    assert second["cached_frames"] == 1


# FR-25
def test_ver57_a_cached_frame_records_the_versions_that_wrote_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fragment_2wcd: Fragment
) -> None:
    from nanopnp.charge import protonation

    calls: list[Path] = []
    real = protonation.run_pdb2pqr

    def counted(
        pdb: Path, pqr: Path, settings: ResolvedProtonation, pins: Sequence[ResolvedEdit] = ()
    ) -> dict[str, Any]:
        calls.append(pdb)
        return real(pdb, pqr, settings, pins)

    monkeypatch.setattr("nanopnp.charge.protonation.stage.run_pdb2pqr", counted)
    store = Store(tmp_path / "store")
    ensemble = fragment_2wcd(*FRAGMENT)
    _, first = _run(tmp_path / "first", ensemble, store=store)
    assert len(calls) == 1
    monkeypatch.setattr(
        "nanopnp.charge.protonation.stage._versions",
        lambda: {"pdb2pqr": "9.9.9", "propka": "9.9.9"},
    )
    _, summary = _run(tmp_path / "second", ensemble, store=store)
    assert len(calls) == 1
    assert summary["cached_frames"] == 1
    assert summary["versions"] == first["versions"] != {"pdb2pqr": "9.9.9", "propka": "9.9.9"}


def test_ver57_cancellation_is_checked_between_frames(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    flag = CancelFlag()
    flag.cancel()
    stage = ProtonationStage(workspace=tmp_path / "workspace")
    inputs = _inputs(tmp_path, fragment_2wcd(*FRAGMENT), _case(tmp_path))
    with pytest.raises(Cancelled):
        stage.run(inputs, cancel=flag)
    assert not list((tmp_path / "workspace").rglob("protonation.npz"))


# -- the case's refusals ---------------------------------------------------


# QR-09
def test_ver57_propka_reads_its_parameters_on_every_supported_python() -> None:
    from propka.parameters import Parameters

    from nanopnp.charge.protonation import restore_propka_annotations

    needed = not hasattr(Parameters(), "__annotations__")
    assert restore_propka_annotations() is needed
    assert restore_propka_annotations() is False
    parameters = Parameters()
    parameters.parse_line("version VersionA\n")
    assert parameters.version == "VersionA"
    with pytest.raises(AttributeError):
        parameters.no_such_parameter  # noqa: B018 - the access is the assertion
    if sys.version_info < (3, 14):
        assert "__getattr__" not in vars(Parameters)


@pytest.mark.parametrize(
    ("charge", "kwargs", "error", "fragments"),
    [
        ("forcefield: AMBER", {}, CaseValidationError, ("forcefield",)),
        ("ph: 15.0", {}, CaseValidationError, ("ph",)),
        ("ph: .nan", {}, CaseValidationError, ("ph",)),
        ("ph: 6.0, titration: none", {}, CaseValidationError, ("charge.ph", "titration: none")),
        ("ph: 6.0", {"pqr": True}, CaseValidationError, ("charge.ph", "inputs.pqr")),
        (
            "forcefield: SWANSON",
            {"pqr": True},
            CaseValidationError,
            ("charge.forcefield", "inputs.pqr"),
        ),
        (
            "ph: 6.0",
            {"structure": False, "mesh": True},
            CaseValidationError,
            ("charge.ph", "nothing to protonate"),
        ),
        # charge.smearing resolves beside a structure; beside a supplied mesh with nothing
        # to protonate it is refused, naming both keys.
        (
            "smearing: {sharpness: 0.4}",
            {"structure": False, "mesh": True},
            CaseValidationError,
            ("charge.smearing.sharpness", "structure:"),
        ),
    ],
)
def test_ver57_each_protonation_refusal_names_its_keys(
    tmp_path: Path,
    charge: str,
    kwargs: dict[str, bool],
    error: type[Exception],
    fragments: tuple[str, ...],
) -> None:
    pqr = tmp_path / "supplied.pqr" if kwargs.pop("pqr", False) else None
    with pytest.raises(error) as raised:
        resolve(_case(tmp_path, charge=charge, pqr=pqr, **kwargs))
    message = str(raised.value)
    assert all(fragment in message for fragment in fragments), message


# -- FR-38: a pinned state ---------------------------------------------------


def _two_chains(fragment: Fragment) -> AlignedEnsemble:
    first, second = fragment(*FRAGMENT, chain="A"), fragment(*FRAGMENT, chain="B")
    fields = ("element", "name", "resname", "resid", "icode", "chain")
    return dataclasses.replace(
        first,
        positions_nm=np.concatenate([first.positions_nm, second.positions_nm], axis=1),
        **{
            field: np.concatenate([getattr(first, field), getattr(second, field)])
            for field in fields
        },
    )


def _edit(residue: str, **edit: object) -> str:
    body = ", ".join(f"{key}: {value}" for key, value in edit.items())
    return f"edits: [{{residue: '{residue}', {body}}}]"


def _atoms_outside(
    table: ProtonationTable, listed: set[tuple[str, int]]
) -> dict[tuple[str, int, str], tuple[Any, ...]]:
    return {
        (str(chain), int(number), str(name)): (*position.tolist(), float(charge), float(radius))
        for chain, number, name, position, charge, radius in zip(
            table.chain.tolist(),
            table.resid.tolist(),
            table.name.tolist(),
            table.positions_nm,
            table.charge_e,
            table.radius_nm,
            strict=True,
        )
        if (str(chain), int(number)) not in listed
    }


@pytest.mark.parametrize(("ph", "state", "change"), [(7.5, "neutral", 1.0), (2.0, "charged", -1.0)])
def test_fr38_a_pinned_state_holds_and_changes_that_residue_alone(
    tmp_path: Path, fragment_2wcd: Fragment, ph: float, state: str, change: float
) -> None:
    ensemble = _two_chains(fragment_2wcd)
    parent, _ = _run(tmp_path / "parent", ensemble, charge=f"ph: {ph}")
    variant, summary = _run(
        tmp_path / "variant", ensemble, charge=f"ph: {ph}, {_edit('ASP 21', state=state)}"
    )
    # PDB2PQR's hydrogen network responds to the pinned state, so a neighbour may move; the
    # record lists it, and every residue it does not list is the parent's, atom by atom.
    rows = summary["variant_of"]["residues"]
    listed = {(row["chain"], row["residue"]) for row in rows}
    assert {("A", "ASP 21"), ("B", "ASP 21")} <= listed
    for row in rows:
        if row["residue"] != "ASP 21":
            assert row["charge_e"]["parent"] == row["charge_e"]["variant"]
    outside = {(chain, int(residue.split(" ")[1])) for chain, residue in listed}
    assert _atoms_outside(variant, outside) == _atoms_outside(parent, outside)
    moved = variant.residue_charge_e - parent.residue_charge_e
    owned = variant.residue_resid == 21
    assert owned.sum() == 2
    np.testing.assert_allclose(moved[0, owned], change, atol=1e-9)
    np.testing.assert_allclose(moved[0, ~owned], 0.0, atol=1e-9)
    np.testing.assert_allclose(variant.group_pka, parent.group_pka, equal_nan=True)
    np.testing.assert_allclose(variant.q_net_e() - parent.q_net_e(), 2.0 * change, atol=1e-9)
    assert not variant.unapplied[0, owned].any()


def test_fr38_a_pin_that_takes_no_effect_is_refused(
    tmp_path: Path, fragment_2wcd: Fragment, monkeypatch: pytest.MonkeyPatch
) -> None:
    import contextlib

    from nanopnp.charge.protonation import driver

    monkeypatch.setattr(driver, "_pinned", lambda pins: contextlib.nullcontext())
    with pytest.raises(ProtonationError, match=r"frame 0.*ASP 21.*chain 'A'|chain 'A'.*ASP 21"):
        _run(
            tmp_path,
            _two_chains(fragment_2wcd),
            charge=f"ph: 7.5, {_edit('ASP 21', state='neutral')}",
        )


def _kept_as_parent(artefact: ProtonationArtefact) -> ProtonationTable:
    return ProtonationTable.read(artefact.payload["parent"])


def test_fr38_a_charge_change_moves_the_projected_charge_by_that_residue_alone(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    from nanopnp.charge.kernel import source_atoms, sum_kernel

    ensemble = _two_chains(fragment_2wcd)
    artefact = _artefact(tmp_path, ensemble, charge=_edit("ASP 25", charge_change_e=1))
    variant = ProtonationTable.read(artefact.payload["protonation"])
    parent = _kept_as_parent(artefact)
    plain, _ = _run(tmp_path / "plain", ensemble)
    np.testing.assert_array_equal(parent.charge_e, plain.charge_e)
    delta = variant.charge_e - parent.charge_e
    group = np.isin(variant.name, ["OD1", "OD2"]) & (variant.resid == 25)
    np.testing.assert_allclose(delta[group], 0.5, atol=1e-12)
    np.testing.assert_array_equal(delta[~group], 0.0)
    moved = variant.residue_charge_e - parent.residue_charge_e
    np.testing.assert_allclose(moved[0, variant.residue_resid == 25], 1.0, atol=1e-12)
    assert np.count_nonzero(moved) == 2

    h, sharpness = 0.005, 0.5
    kernels = {
        "variant": sum_kernel(source_atoms(variant, sharpness=sharpness), h).grid,
        "parent": sum_kernel(source_atoms(parent, sharpness=sharpness), h).grid,
    }
    only = dataclasses.replace(variant, charge_e=delta)
    difference = sum_kernel(source_atoms(only, sharpness=sharpness), h).grid
    expected = np.zeros_like(kernels["variant"].values)
    offset = round((difference.origin_nm[1] - kernels["variant"].origin_nm[1]) / h)
    rows, columns = difference.values.shape
    expected[offset : offset + rows, :columns] = difference.values
    gap = kernels["variant"].values - kernels["parent"].values
    assert np.abs(gap - expected).max() <= 1e-12 * np.abs(gap).max()


def test_fr38_without_edits_every_key_is_unchanged(tmp_path: Path, fragment_2wcd: Fragment) -> None:
    from nanopnp.charge import protonation

    base = ProtonationStage().key(_inputs(tmp_path, fragment_2wcd(*FRAGMENT), _case(tmp_path)))
    empty = ProtonationStage().key(
        _inputs(tmp_path, fragment_2wcd(*FRAGMENT), _case(tmp_path, charge="edits: []"))
    )
    assert base.hash == empty.hash
    assert "edits" not in base.parameters
    settings = resolve(_case(tmp_path)).protonation
    assert "pins" not in protonation._frame_parameters(settings)
    assert protonation._frame_parameters(settings) == {
        key: value for key, value in base.parameters.items() if key != "edits"
    }

    ensemble = _two_chains(fragment_2wcd)
    store = Store(tmp_path / "store")
    parent = _artefact(tmp_path / "parent", ensemble, store=store)
    scaled = _artefact(
        tmp_path / "scaled", ensemble, store=store, charge=_edit("LEU 24", radius_scale=1.2)
    )
    assert scaled.summary["cached_frames"] == scaled.summary["frames"]["count"]
    assert scaled.hash != parent.hash
    assert scaled.summary["variant_of"]["parent"] == parent.hash


def test_fr38_a_charge_edit_keeps_the_parents_density_key_and_a_radius_edit_moves_it(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    from nanopnp.density.stage import DensityStage

    ensemble = fragment_2wcd(*FRAGMENT)

    def density_key(charge: str) -> str:
        inputs = _inputs(tmp_path, ensemble, _case(tmp_path, charge=charge))
        protonation = ProtonationStage().key(inputs)
        upstream = {**inputs.upstream, "protonation": protonation}
        return DensityStage().key(dataclasses.replace(inputs, upstream=upstream)).hash

    charge = "{residue: 'ASP 25', charge_change_e: 1}"
    radius = "{residue: 'LEU 24', radius_scale: 1.2}"
    parent = density_key("")
    assert density_key(f"edits: [{charge}]") == parent
    assert density_key(f"edits: [{radius}]") != parent
    assert density_key(f"edits: [{charge}, {radius}]") == density_key(f"edits: [{radius}]")
    assert density_key("edits: [{residue: 'ASP 25', state: neutral}]") != parent


def test_fr38_a_radius_edit_scales_the_stage_4_probe_as_it_scales_the_density(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    from nanopnp.geometry.contour import gate_inputs, probe_radius_edits
    from nanopnp.geometry.probe import probe_radius_profile
    from nanopnp.structure.protonated import residue_radius_scales

    ensemble = _two_chains(fragment_2wcd)
    edit = _edit("ASP 25", radius_scale=1.2)
    resolved = resolve(_case(tmp_path, charge=edit))
    edits = probe_radius_edits(resolved)
    assert edits == (("ASP", 25, "", 1.2),)
    assert probe_radius_edits(resolve(_case(tmp_path))) == ()

    table = ProtonationTable.read(_artefact(tmp_path, ensemble, charge=edit).payload["protonation"])
    first = table.frame_slice(0)
    by_atom = {
        (str(c), int(r), str(n)): float(s)
        for c, r, n, s in zip(
            table.chain[first],
            table.resid[first],
            table.name[first],
            table.radius_scales()[first],
            strict=True,
        )
    }
    scales = residue_radius_scales(ensemble.resname, ensemble.resid, ensemble.icode, edits)
    keys = [
        (str(c), int(r), str(n))
        for c, r, n in zip(ensemble.chain, ensemble.resid, ensemble.name, strict=True)
    ]
    shared = [i for i, key in enumerate(keys) if key in by_atom]
    assert len(shared) > 0.9 * len(keys)
    assert [by_atom[keys[i]] for i in shared] == [float(scales[i]) for i in shared]
    assert np.count_nonzero(scales == 1.2) > 0

    assert resolved.density is not None
    z = ensemble.positions_nm[..., 2]
    loop = np.array([[0.0, z.min()], [5.0, z.min()], [5.0, z.max()], [0.0, z.max()]])
    z_nm = np.linspace(float(z.min()), float(z.max()), 12)
    planes, probe, radii = gate_inputs(loop, z_nm, ensemble, resolved.density, radius_edits=edits)
    expected = probe_radius_profile(ensemble.positions_nm, radii.radii_nm * scales, planes)
    np.testing.assert_allclose(probe, expected, rtol=0, atol=1e-12)
    unscaled = probe_radius_profile(ensemble.positions_nm, radii.radii_nm, planes)
    assert np.any(probe < unscaled - 1e-6)


def test_fr38_an_atom_with_no_residue_row_is_refused_not_edited_or_misfiled(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    # Silent failure: an atom whose residue has no row got the last residue's index (-1) and was
    # charged to it; the edit now refuses, naming the chain, residue and atom.
    from nanopnp.charge.edits import EditError, TitratableGroups, apply_edits

    table, _ = _run(tmp_path, _two_chains(fragment_2wcd))
    assert (table.atom_residue_index() >= 0).all()
    chain = table.chain.copy()
    chain[0] = "Z"
    orphan = dataclasses.replace(table, chain=chain)
    assert orphan.atom_residue_index()[0] == -1
    edit = ResolvedEdit(parent="ASP", resid=25, icode="", kind="radius", value=1.2)
    name, resname, resid = str(table.name[0]), str(table.resname[0]), int(table.resid[0])
    with pytest.raises(EditError, match=rf"chain 'Z'.*{resname} {resid}|{name!r}.*chain 'Z'"):
        apply_edits(orphan, [edit], TitratableGroups.load())


def test_fr38_a_charge_change_on_two_copies_of_one_residue_is_refused_not_shared(
    tmp_path: Path, fragment_2wcd: Fragment
) -> None:
    """Without chain identifiers, two copies shared one change, half of it on each."""
    from nanopnp.charge.edits import EditError, TitratableGroups, apply_edits

    table, _ = _run(tmp_path, _two_chains(fragment_2wcd))
    single = table.residue_chain == "A"
    blank = dataclasses.replace(
        table,
        chain=np.full_like(table.chain, ""),
        residue_chain=table.residue_chain[single],
        residue_resid=table.residue_resid[single],
        residue_icode=table.residue_icode[single],
        residue_name=table.residue_name[single],
        residue_charge_e=table.residue_charge_e[:, single],
        expected_charge_e=table.expected_charge_e[:, single],
        unapplied=table.unapplied[:, single],
    )
    blank = dataclasses.replace(blank, residue_chain=np.full_like(blank.residue_chain, ""))
    edit = ResolvedEdit(parent="ASP", resid=25, icode="", kind="charge", value=1)
    groups = TitratableGroups.load()
    assert apply_edits(table, [edit], groups).charge_e.sum() - table.charge_e.sum() == (
        pytest.approx(2.0)
    )
    with pytest.raises(EditError, match="more than one ASP 25"):
        apply_edits(blank, [edit], groups)


def _two_chains_two_frames(fragment: Fragment) -> AlignedEnsemble:
    one = _two_chains(fragment)
    return dataclasses.replace(
        one,
        positions_nm=np.concatenate([one.positions_nm, one.positions_nm], axis=0),
        header={"frames": {"indices": [0, 1]}},
    )


@pytest.mark.parametrize(
    ("charge", "edits"),
    [
        (
            _edit("ASP 21", state="neutral"),
            [ResolvedEdit("ASP", 21, "", "state", "neutral")],
        ),
        (
            _edit("ASP 25", charge_change_e=1),
            [ResolvedEdit("ASP", 25, "", "charge", 1)],
        ),
        (
            _edit("LEU 24", radius_scale=1.2),
            [ResolvedEdit("LEU", 24, "", "radius", 1.2)],
        ),
    ],
    ids=["state", "charge", "radius"],
)
def test_ver116_d_net_charge_change_foretells_the_built_variants_net_charge(
    tmp_path: Path, fragment_2wcd: Fragment, charge: str, edits: list[ResolvedEdit]
) -> None:
    # VER-116 (d): Charge edit says the change before the build; a state read the wrong way, or
    # a copy counted once, would promise a net charge the build then does not make.
    from nanopnp.charge.edits import net_charge_change

    artefact = _artefact(
        tmp_path, _two_chains_two_frames(fragment_2wcd), charge=f"ph: 7.5, {charge}"
    )
    variant = ProtonationTable.read(artefact.payload["protonation"])
    parent = _kept_as_parent(artefact)
    foretold = net_charge_change(parent, edits)
    assert foretold.shape == (2,)
    np.testing.assert_allclose(foretold, variant.q_net_e() - parent.q_net_e(), rtol=0.0, atol=1e-9)
    assert (
        foretold.tolist()
        == {"state": [2.0, 2.0], "charge": [2.0, 2.0], "radius": [0.0, 0.0]}[edits[0].kind]
    )
