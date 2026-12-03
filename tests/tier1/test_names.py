"""VER-93: a field's name set in the physics model keys nothing and reads each field by its name."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pytest
import yaml
from test_models import split_case

from nanopnp.api.case import Case
from nanopnp.api.results import RunData
from nanopnp.api.session import Session
from nanopnp.core.hashing import content_hash, short
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.case import CaseValidationError
from nanopnp.io.models import read_case
from nanopnp.io.store import Store
from nanopnp.io.variables import Variable
from nanopnp.physics.registry import case_model
from nanopnp.pipeline.case import loads_case, resolve
from nanopnp.pipeline.run import keyed_walk
from nanopnp.post import outputs
from nanopnp.post.definitions import DefinitionError, Definitions, for_fields
from nanopnp.post.export import field_keys
from nanopnp.post.fields import Located, SolutionFields

NAMES = "  names: {phi: V, u: w, c_Na: sodium, j_Cl: J}\n"

TABLE = {"phi": "V", "u": "w", "c_Na": "sodium", "j_Cl": "J"}

# The run key's schema, written out so that a move of it is seen here.
RUN_KEY_SCHEMA = "nanopnp/run-key/v0.5"

STAGES = ("case", "mesh", "materials", "solve", "qoi", "report")

VALENCES = {"Na+": 1, "Cl-": -1}

# Each renamed read, its twin's read and the unit both are declared in.
READS = (
    ("V", "phi", "V"),
    ("w_r", "u_r", "m/s"),
    ("w_z", "u_z", "m/s"),
    ("sodium", "c_Na", "mol/m^3"),
    ("J", "j_Cl", "A/m^2"),
    ("J_r", "j_Cl_r", "A/m^2"),
    ("speed", "speed", "m/s"),
    ("space_charge", "space_charge", "C/m^3"),
)


def renamed(text: str, names: str = NAMES) -> str:
    """Return the case ``text`` with ``names`` written in its physics block."""
    return text.replace("  model: epnp-ns\n", f"  model: epnp-ns\n{names}", 1)


@dataclass(frozen=True)
class Walked:
    store: Path
    twin: Path
    renamed: Path


@pytest.fixture(scope="module")
def walked(cylindrical_pore_case: Path, tmp_path_factory: pytest.TempPathFactory) -> Walked:
    root = tmp_path_factory.mktemp("names")
    store = root / "store"
    twin = Session(Store(store)).run(Case.load(cylindrical_pore_case))
    case = root / "renamed.case.yaml"
    case.write_text(renamed(cylindrical_pore_case.read_text(encoding="utf-8")), encoding="utf-8")
    again = Session(Store(store)).run(Case.load(case))
    assert {record.name for record in again.stages} == set(STAGES)
    assert all(record.cached for record in again.stages), "a renamed case rebuilt a stage"
    for directory in (twin.directory, again.directory):
        RunData.open(directory).write_fields()
    return Walked(store, twin.directory, again.directory)


def _fields(directory: Path) -> SolutionFields:
    fields = RunData.open(directory).fields()
    assert fields is not None
    return fields


def _located(fields: SolutionFields) -> Located:
    points_nm = fields.whole[0] * 1e9
    generator = np.random.default_rng(93)
    r = generator.uniform(points_nm[:, 0].min(), points_nm[:, 0].max(), 2_000)
    z = generator.uniform(points_nm[:, 1].min(), points_nm[:, 1].max(), 2_000)
    return fields.locate(r, z)


def _reads(names: tuple[str, ...], units: tuple[str, ...]) -> dict[str, Variable]:
    return {
        f"read_{k}": Variable(expression=name, unit=unit)
        for k, (name, unit) in enumerate(zip(names, units, strict=True))
    }


def _read(definitions: Definitions, located: Located, count: int) -> list[np.ndarray]:
    return [definitions.at(f"read_{k}", located) for k in range(count)]


def _keys(case: Case, store: Path) -> dict[str, str]:
    found = keyed_walk(resolve(case, base=case.source.base), store=Store(store), planned=set())
    return {name: found[name].hash for name in STAGES}


def test_ver93_a_a_renamed_case_and_its_study_key_every_stage_as_their_twin(
    walked: Walked, cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    text = cylindrical_pore_case.read_text(encoding="utf-8")
    twin = _keys(Case.load(cylindrical_pore_case), walked.store)
    named = tmp_path / "inline" / "renamed.case.yaml"
    named.parent.mkdir()
    named.write_text(renamed(text), encoding="utf-8")
    assert Case.load(named).physics.names == {
        "phi": "V",
        "u": "w",
        "c_Na": "sodium",
        "j_Cl": "J",
    }
    assert _keys(Case.load(named), walked.store) == twin
    (tmp_path / "study").mkdir()
    study = Case.load(split_case(named, tmp_path / "study"))
    physics = yaml.safe_load((tmp_path / "study" / "physics.yaml").read_text(encoding="utf-8"))
    assert physics["physics"]["names"]["phi"] == "V", "the table is the physics model's"
    assert study.physics.names == Case.load(named).physics.names
    assert _keys(study, walked.store) == twin


def test_ver93_e_a_v06_case_and_physics_model_read_as_their_v08_twins(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    text = renamed(cylindrical_pore_case.read_text(encoding="utf-8"))
    assert "schema: nanopnp/case/v0.8\n" in text
    current = loads_case(text)
    earlier = loads_case(text.replace("nanopnp/case/v0.8", "nanopnp/case/v0.6"))
    assert earlier.model_dump() == current.model_dump()
    assert CaseArtefact(earlier).hash == CaseArtefact(current).hash

    named = tmp_path / "renamed.case.yaml"
    named.write_text(text, encoding="utf-8")
    study = split_case(named, tmp_path)
    upgraded = read_case(study)
    physics = tmp_path / "physics.yaml"
    model = physics.read_text(encoding="utf-8")
    assert "nanopnp/physics-model/v0.8" in model
    physics.write_text(model.replace("physics-model/v0.8", "physics-model/v0.6"), encoding="utf-8")
    written = study.read_text(encoding="utf-8")
    study.write_text(written.replace("nanopnp/case/v0.8", "nanopnp/case/v0.6"), encoding="utf-8")
    earlier_study = read_case(study)
    assert earlier_study.model_dump() == upgraded.model_dump()
    assert CaseArtefact(earlier_study).hash == CaseArtefact(upgraded).hash

    with pytest.raises(CaseValidationError, match="is retired") as refused:
        loads_case(text.replace("nanopnp/case/v0.8", "nanopnp/case/v0.5"))
    assert "nanopnp/case/v0.8" in str(refused.value)


def test_ver93_b_a_renamed_run_reads_its_twins_arrays_by_the_models_names(walked: Walked) -> None:
    names, library, units = (tuple(column) for column in zip(*READS, strict=True))
    twin_fields, renamed_fields = _fields(walked.twin), _fields(walked.renamed)
    located = _located(twin_fields)
    twin = for_fields(twin_fields, _reads(library, units), valences=VALENCES)
    renamed = for_fields(renamed_fields, _reads(names, units), valences=VALENCES, names=TABLE)
    for mine, theirs in zip(
        _read(renamed, _located(renamed_fields), len(READS)),
        _read(twin, located, len(READS)),
        strict=True,
    ):
        assert np.isfinite(theirs).any()
        np.testing.assert_array_equal(mine, theirs)
    for gone in ("phi", "u_r", "c_Na", "j_Cl_r"):
        with pytest.raises(DefinitionError, match="is not a field"):
            for_fields(renamed_fields, _reads((gone,), ("dimensionless",)), names=TABLE)


@pytest.mark.parametrize(
    ("table", "clash"),
    [
        ("{phi: exp}", "reserved"),
        ("{phi: lambda}", "reserved"),
        ("{phi: r}", "the point's r"),
        ("{phi: speed}", "the library's speed"),
        ("{phi: p}", "'p_Pa'"),
        ("{u: w, c_Na: w_r}", "the r component"),
        ("{phi: bias}", "the record's number 'bias_V'"),
        ("{c_Na: current}", "the record's number 'current_A'"),
        ("{phi: eof}", "the record's number 'eof_m3_s'"),
    ],
)
def test_ver93_c_a_clashing_name_is_refused_at_resolution_naming_physics_names(
    cylindrical_pore_case: Path, table: str, clash: str
) -> None:
    document = loads_case(
        renamed(cylindrical_pore_case.read_text(encoding="utf-8"), f"  names: {table}\n")
    )
    with pytest.raises(CaseValidationError, match=clash) as refused:
        resolve(document, base=cylindrical_pore_case.parent)
    assert refused.value.case_paths == ("physics.names",)


def test_ver93_c_a_name_a_selected_output_of_ones_own_writes_is_refused_at_resolution(
    cylindrical_pore_case: Path,
) -> None:
    text = renamed(cylindrical_pore_case.read_text(encoding="utf-8"), "  names: {phi: probe}\n")
    text = text.replace(
        "outputs: [current, transport_numbers, eof_rate]", "outputs: [current, probe]"
    )
    with outputs.OUTPUTS.scoped():
        outputs.OUTPUTS.register(
            "probe",
            outputs.Output(
                name="probe",
                needs=frozenset({"transport"}),
                extract=lambda extraction: {"probe_A": extraction.quantities.current_A},
                keys=frozenset({"probe_A"}),
            ),
        )
        with pytest.raises(CaseValidationError, match="the record's number 'probe_A'") as refused:
            resolve(loads_case(text), base=cylindrical_pore_case.parent)
    assert refused.value.case_paths == ("physics.names",)


@pytest.mark.parametrize("table", ["{phi: 1x}", "{phi: V, p: V}"])
def test_ver93_c_a_name_no_name_or_held_twice_is_refused_by_the_schema(
    cylindrical_pore_case: Path, table: str
) -> None:
    text = renamed(cylindrical_pore_case.read_text(encoding="utf-8"), f"  names: {table}\n")
    with pytest.raises(CaseValidationError) as refused:
        loads_case(text)
    assert "physics.names" in refused.value.case_paths


def test_ver93_c_a_swap_reads_swapped_and_an_unknown_key_is_unused(
    walked: Walked, cylindrical_pore_case: Path
) -> None:
    swap = "  names: {c_Na: c_Cl, c_Cl: c_Na, c_K: potassium}\n"
    document = loads_case(renamed(cylindrical_pore_case.read_text(encoding="utf-8"), swap))
    resolve(document, base=cylindrical_pore_case.parent)
    fields = _fields(walked.twin)
    located = _located(fields)
    units = ("mol/m^3", "mol/m^3")
    straight = _read(for_fields(fields, _reads(("c_Na", "c_Cl"), units)), located, 2)
    swapped = for_fields(fields, _reads(("c_Cl", "c_Na"), units), names=document.physics.names)
    assert swapped.unused == ("c_K",)
    for mine, theirs in zip(_read(swapped, located, 2), straight, strict=True):
        np.testing.assert_array_equal(mine, theirs)
    assert not np.array_equal(straight[0], straight[1], equal_nan=True)


@pytest.mark.parametrize("flow", [True, False])
def test_ver93_d_the_fields_a_model_lists_are_those_its_fields_file_stores(
    cylindrical_pore_case: Path, tmp_path: Path, flow: bool
) -> None:
    text = cylindrical_pore_case.read_text(encoding="utf-8")
    if not flow:
        text = text.replace("  model: epnp-ns\n", "  model: epnp-ns\n  flow: false\n", 1)
        text = text.replace("continuation: default_ladder", "continuation: none", 1)
    case = tmp_path / "case.yaml"
    case.write_text(text, encoding="utf-8")
    loaded = Case.load(case)
    listed = field_keys(case_model(resolve(loaded, base=case.parent)))
    data = RunData.open(Session(Store(tmp_path / "store")).run(loaded).directory)
    data.write_fields()
    fields = _fields(data.directory)
    stored = {
        key: 2 if array.ndim == 2 else 1
        for values in (fields.whole[2], fields.fluid[2])
        for key, array in values.items()
    }
    assert listed == stored
    assert ("u_m_s" in listed) is flow


def test_ver93_f_a_formula_over_two_runs_reads_the_second_in_the_first_runs_names(
    walked: Walked,
) -> None:
    twin, renamed_run = RunData.open(walked.twin), RunData.open(walked.renamed)
    assert renamed_run.names() == TABLE
    assert twin.names() == {}
    located = _located(_fields(walked.twin))
    own = _read(twin.definitions(_reads(("phi",), ("V",))), located, 1)
    assert np.isfinite(own[0]).any()
    theirs = renamed_run.definitions(_reads(("phi",), ("V",)), names=twin.names())
    np.testing.assert_array_equal(_read(theirs, located, 1)[0], own[0])
    default = renamed_run.definitions(_reads(("V",), ("V",)))
    np.testing.assert_array_equal(_read(default, located, 1)[0], own[0])
    with pytest.raises(DefinitionError, match="is not a field"):
        renamed_run.definitions(_reads(("phi",), ("V",)))


def test_ver93_g_a_renamed_case_built_in_memory_keeps_off_its_twins_run_folder(
    cylindrical_pore_case: Path, tmp_path: Path
) -> None:
    text = cylindrical_pore_case.read_text(encoding="utf-8")
    session = Session(Store(tmp_path / "store"))
    twin = session.run(Case.loads(text))
    named = session.run(Case.loads(renamed(text)))
    assert named.directory != twin.directory
    assert RunData.open(twin.directory).names() == {}
    assert RunData.open(named.directory).names() == TABLE
    # A third route to the key of a case with no table: the formula from before the table.
    files = twin.manifest.inputs["files"]
    assert isinstance(files, dict)
    digests = {role: record["sha256"] for role, record in sorted(files.items())}
    plain = content_hash(RUN_KEY_SCHEMA, {"case": twin.manifest.case_hash, "files": digests})
    assert twin.directory.name.endswith(short(plain))
