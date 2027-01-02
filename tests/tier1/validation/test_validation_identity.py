"""A golden's case identity names the charge stage 7 deposits and the chi it derives (VAL-03)."""

from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.charge.protonation import base as protonation_base
from nanopnp.core.errors import UnknownNameError
from nanopnp.core.hashing import content_hash
from nanopnp.core.paths import correction_file
from nanopnp.core.stages import create
from nanopnp.io import resolved as resolved_module
from nanopnp.io.artefact import Artefact, StageInputs
from nanopnp.io.resolved import ResolvedCase
from nanopnp.io.runs import ArtefactRef
from nanopnp.io.store import Store
from nanopnp.pipeline.case import load_case, resolve
from nanopnp.structure.read import StructureInputError
from nanopnp.validation import runs
from nanopnp.validation.comsol import (
    CASE_IDENTITY_SCHEMA,
    DISCRETISATION_KEYS,
    MODEL_OPTION_DISCRETISATION_KEYS,
    case_identity,
    charge_grid_key,
)
from tests import REPOSITORY

pytest.importorskip("MDAnalysis", reason="stage 1's key needs the structure extra")

ROOT = REPOSITORY
DEPOSITED_2WCD = ROOT / "tests" / "data" / "structures" / "2wcd.pdb.gz"
EXAMPLE_06 = ROOT / "examples" / "06-pdb-to-mesh" / "2wcd.case.yaml"
CLYA_CHARGE = ROOT / "data" / "reference" / "clya-as" / "clya-charge.yaml"

Edit = Callable[[dict[str, Any]], None]


@pytest.fixture
def example_06(tmp_path: Path) -> Callable[..., ResolvedCase]:
    structure = tmp_path / "2wcd.pdb.gz"
    shutil.copyfile(DEPOSITED_2WCD, structure)
    counter = iter(range(1_000))

    def _resolved(edit: Edit | None = None) -> ResolvedCase:
        document = yaml.safe_load(EXAMPLE_06.read_text(encoding="utf-8"))
        document["structure"]["source"]["path"] = str(structure)
        if edit is not None:
            edit(document)
        path = tmp_path / f"case-{next(counter)}.case.yaml"
        path.write_text(yaml.safe_dump(document), encoding="utf-8")
        return resolve(load_case(path))

    return _resolved


@pytest.fixture
def identity(example_06: Callable[..., ResolvedCase]) -> Callable[..., str]:

    def _identity(edit: Edit | None = None) -> str:
        return case_identity(example_06(edit))

    return _identity


def _charge(**keys: float) -> Edit:

    def edit(document: dict[str, Any]) -> None:
        block = document.setdefault("charge", {})
        for key, value in keys.items():
            if key in ("sharpness", "grid_spacing_nm"):
                block.setdefault("smearing", {})[key] = value
            else:
                block[key] = value

    return edit


def _pqr(path: Path) -> Edit:

    def edit(document: dict[str, Any]) -> None:
        document.setdefault("inputs", {})["pqr"] = {"path": str(path), "format": "pqr"}

    return edit


def _pqr_text(charge_e: float) -> str:
    return f"ATOM      1  N   MET A   1       0.000   0.000   0.000 {charge_e:7.4f} 1.8240\nEND\n"


def test_val03_case_identity_names_a_deposited_charge(
    identity: Callable[..., str], tmp_path: Path
) -> None:
    default = identity()
    moved = {
        "pH 5": identity(_charge(ph=5.0)),
        "pH 7.5 (default)": default,
        "pH 9": identity(_charge(ph=9.0)),
        "sharpness 0.8": identity(_charge(sharpness=0.8)),
    }
    assert len(set(moved.values())) == len(moved), moved
    assert identity(_charge(grid_spacing_nm=0.01)) == default

    def order(document: dict[str, Any]) -> None:
        document.setdefault("numerics", {})["elements"] = {"phi": "P1", "c": "P1"}

    assert identity(order) == default

    first, second = tmp_path / "a" / "x.pqr", tmp_path / "b" / "x.pqr"
    other = tmp_path / "c" / "x.pqr"
    for path, text in (
        (first, _pqr_text(-0.3)),
        (second, _pqr_text(-0.3)),
        (other, _pqr_text(0.3)),
    ):
        path.parent.mkdir()
        path.write_text(text, encoding="utf-8")
    from_first = identity(_pqr(first))
    assert identity(_pqr(second)) == from_first
    assert identity(_pqr(other)) != from_first
    assert from_first != default


def test_val03_case_identity_names_a_derived_chi(identity: Callable[..., str]) -> None:
    sharp = identity()
    narrow = identity(_charge(dielectric_transition_nm=0.1))
    wide = identity(_charge(dielectric_transition_nm=0.2))
    assert len({sharp, narrow, wide}) == 3


# VER-23
def test_val03_identity_leaves_the_solve_provenance_alone(
    example_06: Callable[..., ResolvedCase],
) -> None:
    resolved = example_06()
    before = content_hash(CASE_IDENTITY_SCHEMA, resolved.solve_provenance)
    assert resolved.deposits_charge

    recorded = _recorded(resolved)
    assert recorded["structure"].hash.startswith("a69693d1")
    assert (
        recorded["protonation"].hash
        == "df6f91dd43d10896482bebd403384381ab77e5ad8f69d5573e5bf92c2bb3865a"
    )
    grid = charge_grid_key(resolved, recorded["protonation"])
    assert grid.hash == "e045ed4f53ee6022ae3305090b86b4c8a4381204f8269c0d9b35d6e11928f606"

    case_identity(resolved)

    recorded_after = _recorded(resolved)
    assert recorded_after["structure"].hash == recorded["structure"].hash
    assert (
        recorded_after["protonation"].hash
        == "df6f91dd43d10896482bebd403384381ab77e5ad8f69d5573e5bf92c2bb3865a"
    )
    grid_after = charge_grid_key(resolved, recorded_after["protonation"])
    assert grid_after.hash == "e045ed4f53ee6022ae3305090b86b4c8a4381204f8269c0d9b35d6e11928f606"

    provenance = resolved.solve_provenance
    assert provenance["fields"] == {"charge": False, "eps_r": False}
    assert "deposited_charge" not in provenance
    assert "derived_eps_r" not in provenance
    assert content_hash(CASE_IDENTITY_SCHEMA, provenance) == before


def test_val03_non_producer_identity_is_unchanged() -> None:
    case = ROOT / "examples" / "01-quickstart" / "quickstart.case.yaml"
    resolved = resolve(load_case(case))
    assert not resolved.deposits_charge
    assert not resolved.derives_eps_r
    record: dict[str, object] = {
        key: value
        for key, value in resolved.solve_provenance.items()
        if key not in DISCRETISATION_KEYS
    }
    record["idealised_pore"] = {
        "pore": {"shape": "cylinder", "radius_nm": 2.0},
        "membrane": {"thickness_nm": 6.0, "centre_z_nm": 0.0},
        "reservoir": {"radius_nm": 10.0},
    }
    options = record["model_options"]
    assert isinstance(options, dict)
    record["model_options"] = {
        key: value
        for key, value in sorted(options.items())
        if key not in MODEL_OPTION_DISCRETISATION_KEYS
    }
    assert case_identity(resolved) == content_hash(CASE_IDENTITY_SCHEMA, record)


def test_val03_two_idealised_pores_of_other_sizes_are_two_cases(tmp_path: Path) -> None:
    text = (ROOT / "examples" / "01-quickstart" / "quickstart.case.yaml").read_text("utf-8")

    def of(edited: str) -> str:
        path = tmp_path / "pore.case.yaml"
        path.write_text(edited, encoding="utf-8")
        return case_identity(resolve(load_case(path)))

    found = {of(text)}
    for held, other in (
        ("radius_nm: 2}", "radius_nm: 2.2}"),
        ("thickness_nm: 6", "thickness_nm: 7"),
        ("radius_nm: 10", "radius_nm: 12"),
    ):
        assert held in text
        found.add(of(text.replace(held, other)))
    assert len(found) == 4
    assert of(text.replace("maxh_nm: 4", "maxh_nm: 2")) in found, "a refinement is no other case"


def _geometry(**blocks: dict[str, float | str]) -> Edit:

    def edit(document: dict[str, Any]) -> None:
        for name, values in blocks.items():
            document.setdefault("geometry", {}).setdefault(name, {}).update(values)

    return edit


def test_val03_a_structures_membrane_and_reservoir_are_part_of_its_case(
    identity: Callable[..., str],
) -> None:
    sizes = [
        identity(edit)
        for edit in (
            None,
            _geometry(membrane={"thickness_nm": 5.0}),
            _geometry(membrane={"centre_z_nm": 1.0}),
            _geometry(reservoir={"radius_nm": 77.0}),
        )
    ]
    assert len(set(sizes)) == len(sizes)


def test_val03_a_structures_case_names_what_moves_its_outline_and_not_what_refines_it(
    identity: Callable[..., str],
) -> None:
    # A reference set made for a pore of one radius was accepted for one of another.
    default = identity()
    moved = [
        default,
        identity(_geometry(contour={"isolevel": 0.5})),
        identity(_geometry(density={"sharpness": 0.8})),
        identity(_geometry(density={"atoms": "as_loaded"})),
    ]
    assert len(set(moved)) == len(moved)
    for refined in (
        _geometry(density={"grid_spacing_nm": 0.04}),
        _geometry(contour={"smoothing": "none"}),
        _geometry(contour={"simplify_tol_nm": 0.01}),
        _geometry(contour={"spline": True}),
    ):
        assert identity(refined) == default


def _supplied_charge(*, atoms: str = "protonated", ph: float | None = None) -> Edit:
    # The committed charge beside the structure, so that stage 7 deposits none: what the
    # protonation still moves is the outline.
    def edit(document: dict[str, Any]) -> None:
        document["inputs"] = {"charge": {"path": str(CLYA_CHARGE), "format": "field1"}}
        document["geometry"]["density"]["atoms"] = atoms
        if ph is not None:
            document["charge"] = {"ph": ph}

    return edit


def test_val03_an_outline_of_protonated_atoms_is_named_beside_a_supplied_charge(
    example_06: Callable[..., ResolvedCase], tmp_path: Path
) -> None:
    cases = [example_06(_supplied_charge(ph=ph)) for ph in (5.0, 7.5)]
    assert not any(case.deposits_charge for case in cases)
    assert len({case_identity(case) for case in cases}) == 2

    store = Store(tmp_path / "store")
    for resolved, read in (
        (cases[0], ["protonation", "structure"]),
        (example_06(_supplied_charge(atoms="as_loaded")), ["structure"]),
    ):
        # A finished run's identity, read from what it recorded, is the one of its case.
        held = {
            name: ArtefactRef(schema=artefact.schema, hash=store.put(artefact).hash)
            for name, artefact in _recorded(resolved).items()
        }
        upstream = runs._upstream(tmp_path, held, store, resolved)
        assert sorted(upstream) == read
        assert case_identity(resolved, recorded=upstream) == case_identity(resolved)


def test_val03_a_profiles_case_names_its_sizes_and_what_the_file_holds(tmp_path: Path) -> None:
    text = (ROOT / "examples" / "06-pdb-to-mesh" / "from-profile.case.yaml").read_text("utf-8")
    profile = tmp_path / "contour.profile.yaml"
    path = tmp_path / "case.yaml"
    held = (ROOT / "data" / "geometry" / "clya_reference_profile.yaml").read_text("utf-8")

    def of(geometry: str = "", *, contents: str = held) -> ResolvedCase:
        profile.write_text(contents, "utf-8")
        path.write_text(text + geometry, "utf-8")
        return resolve(load_case(path), base=tmp_path)

    plain = of()
    region = {"region": create("region").key(StageInputs(resolved=plain))}
    first = case_identity(plain)
    sizes = {
        first,
        case_identity(of("geometry: {membrane: {thickness_nm: 5}}\n")),
        case_identity(of("geometry: {reservoir: {radius_nm: 77}}\n")),
    }
    assert len(sizes) == 3
    assert case_identity(of("numerics: {mesh: {size_scale: 2}}\n")) == first

    document = yaml.safe_load(held)
    document["name"] = "another"
    other = of(contents=yaml.safe_dump(document))
    assert case_identity(other) not in sizes
    # A finished run is keyed by the outline it recorded, whatever the file holds since.
    assert case_identity(other, recorded=region) == first


def test_val03_case_identity_names_what_a_correction_file_given_by_path_holds(
    tmp_path: Path,
) -> None:
    text = (ROOT / "examples" / "01-quickstart" / "quickstart.case.yaml").read_text("utf-8")
    fits = tmp_path / "fits.yaml"
    held = correction_file("willems2020_nacl").read_text("utf-8")
    path = tmp_path / "own.case.yaml"
    path.write_text(text.replace("parameters: willems2020_nacl", "parameters: fits.yaml"), "utf-8")

    def of(contents: str) -> str:
        fits.write_text(contents, "utf-8")
        return case_identity(resolve(load_case(path), base=tmp_path))

    edited = held.replace("1.334", "4.002")
    assert edited != held
    assert of(held) != of(edited)
    assert of(held) == of(held)


def test_val03_a_raised_solver_revision_leaves_every_golden_valid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    case = ROOT / "docs" / "validation" / "cases" / "clya-0.5M-plus50mV.case.yaml"
    resolved = resolve(load_case(case))
    before, provenance = case_identity(resolved), content_hash("x", resolved.solve_provenance)
    monkeypatch.setattr(resolved_module, "SOLVE_ALGORITHM_REVISION", 10_000)
    assert content_hash("x", resolved.solve_provenance) != provenance
    assert case_identity(resolved) == before


def test_val03_identity_ignores_the_protonation_gate_tolerances(
    identity: Callable[..., str], monkeypatch: pytest.MonkeyPatch
) -> None:
    default = identity()
    monkeypatch.setattr(protonation_base, "Q_NET_TOLERANCE_E", 1e-9)
    monkeypatch.setattr(protonation_base, "REGISTRATION_TOLERANCE_A", 1e-9)
    monkeypatch.setattr(protonation_base, "MINIMUM_CALPHA", 1)
    assert identity() == default
    assert identity(_charge(ph=5.0)) != default


# FR-15
def test_val03_case_identity_names_the_exclusion_shell(identity: Callable[..., str]) -> None:
    default = identity()
    assert identity(_charge(exclusion_offset_nm=0.0)) == default
    shells = {identity(_charge(exclusion_offset_nm=offset)) for offset in (0.2, 0.3)}
    assert len(shells) == 2
    assert default not in shells
    both = identity(_charge(exclusion_offset_nm=0.3, dielectric_transition_nm=0.15))
    transition = identity(_charge(dielectric_transition_nm=0.15))
    assert len({default, both, transition, identity(_charge(exclusion_offset_nm=0.3))}) == 4


def _recorded(resolved: ResolvedCase) -> dict[str, Artefact]:
    case = StageInputs(resolved=resolve(resolved.document))
    made = {"structure": create("structure").key(case)}
    if resolved.deposits_charge or resolved.density_protonated:
        made["protonation"] = create("protonation").key(
            StageInputs(resolved=case.resolved, upstream=dict(made))
        )
    return made


def test_val03_run_identity_is_read_from_the_recorded_artefacts(
    example_06: Callable[..., ResolvedCase], tmp_path: Path
) -> None:
    resolved = example_06()
    recorded = _recorded(resolved)
    expected = case_identity(resolved)
    assert case_identity(resolved, recorded=recorded) == expected
    for edit in (_charge(dielectric_transition_nm=0.15), _charge(exclusion_offset_nm=0.3)):
        changed = example_06(edit)
        assert case_identity(changed, recorded=_recorded(changed)) == case_identity(changed)

    structure = tmp_path / "2wcd.pdb.gz"
    original = structure.read_bytes()
    structure.write_bytes(original + b"\n")
    assert case_identity(resolved) != expected
    assert case_identity(resolved, recorded=recorded) == expected
    structure.unlink()
    with pytest.raises(StructureInputError, match="does not exist"):
        case_identity(resolved)
    assert case_identity(resolved, recorded=recorded) == expected

    with pytest.raises(UnknownNameError, match="'protonation'"):
        case_identity(resolved, recorded={"structure": recorded["structure"]})


def test_val03_reopen_reads_the_runs_own_upstream_artefacts(
    example_06: Callable[..., ResolvedCase], tmp_path: Path
) -> None:
    resolved = example_06()
    store = Store(tmp_path / "store")
    stored = {name: store.put(artefact) for name, artefact in _recorded(resolved).items()}
    held = {
        name: ArtefactRef(schema=artefact.schema, hash=artefact.hash)
        for name, artefact in stored.items()
    }
    upstream = runs._upstream(tmp_path, held, store, resolved)
    assert sorted(upstream) == ["protonation", "structure"]
    assert case_identity(resolved, recorded=upstream) == case_identity(resolved)

    with pytest.raises(runs.RunError, match="holds no"):
        runs._upstream(tmp_path, held, Store(tmp_path / "empty"), resolved)
    with pytest.raises(runs.RunError, match="records no 'protonation'"):
        runs._upstream(tmp_path, {"structure": held["structure"]}, store, resolved)
