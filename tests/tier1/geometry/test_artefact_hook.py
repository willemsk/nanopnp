"""VER-55 — the artefact hook reports what each stage left in the store, and keys nothing."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.core.stages import ArtefactHook
from nanopnp.geometry.profile import (
    PROFILE_SCHEMA,
    PoreProfile,
    ProfileProvenance,
    min_feature_size,
    min_vertex_spacing,
    signed_area,
    write_profile,
)
from nanopnp.io.store import Store

CASE = """\
schema: nanopnp/case/v0.10
name: hooked
inputs:
  profile: {{path: {path}}}
geometry: {{reservoir: {{radius_nm: 30.0}}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 1.0
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics: {{model: pnp-ns, solid_permittivities: {{protein: 20.0, membrane: 3.2}}}}
numerics: {{mesh: {{size_scale: 20.0}}}}
"""


def _write_parallelogram(path: Path) -> Path:
    points = [(2.0, -3.0), (3.0, -3.0), (6.0, 3.0), (5.0, 3.0)]
    array = np.asarray(points, dtype=np.float64)
    profile = PoreProfile(
        schema=PROFILE_SCHEMA,
        name="parallelogram",
        provenance=ProfileProvenance(
            source="test",
            citation="tests/tier1/test_artefact_hook.py",
            sha256="0" * 64,
            vertex_count=len(points),
            min_vertex_spacing_nm=min_vertex_spacing(array),
            min_feature_size_nm=min_feature_size(array),
            signed_area_nm2=signed_area(array),
        ),
        vertices=points,
    )
    return write_profile(profile, path)


@pytest.fixture(scope="module")
def case_file(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = tmp_path_factory.mktemp("hook")
    profile = _write_parallelogram(root / "profile.yaml")
    path = root / "case.yaml"
    path.write_text(CASE.format(path=profile), encoding="utf-8")
    return path


@dataclass
class Recorder:
    store: Store
    calls: list[tuple[str, str, str, bool]] = field(default_factory=list)
    present: list[bool] = field(default_factory=list)

    def __call__(self, name: str, schema: str, hash: str, cached: bool) -> None:
        self.calls.append((name, schema, hash, cached))
        # A fresh reader, as the shell's is: nothing of the walk's own Store object.
        self.present.append(Store(self.store.root).get(schema, hash) is not None)


def _entries(store: Store) -> set[str]:
    root = store.root / "artefacts"
    return {str(path.relative_to(root)) for path in root.glob("*/*/*") if path.is_dir()}


def test_ver55_the_hook_fires_after_each_stage_is_stored(case_file: Path, tmp_path: Path) -> None:
    store = Store(tmp_path / "store")
    recorder = Recorder(store)
    hook: ArtefactHook = recorder
    result = Session(store, write=False).run(Case.load(case_file), upto="mesh", on_artefact=hook)

    assert [call[0] for call in recorder.calls] == ["case", "region", "mesh"]
    assert recorder.calls == [
        (record.name, record.schema_, record.hash, record.cached) for record in result.stages
    ]
    assert all(recorder.present), recorder.calls
    assert not any(call[3] for call in recorder.calls)


def test_ver55_a_rerun_reports_every_stage_cached(case_file: Path, tmp_path: Path) -> None:
    store = Store(tmp_path / "store")
    first = Session(store, write=False).run(Case.load(case_file), upto="mesh")
    recorder = Recorder(store)
    second = Session(Store(store.root), write=False).run(
        Case.load(case_file), upto="mesh", on_artefact=recorder
    )

    assert [call[3] for call in recorder.calls] == [True, True, True]
    assert [call[2] for call in recorder.calls] == [record.hash for record in first.stages]
    assert [record.hash for record in second.stages] == [record.hash for record in first.stages]


def test_ver55_a_watched_walk_keys_what_an_unwatched_one_keys(
    case_file: Path, tmp_path: Path
) -> None:
    quiet = Store(tmp_path / "quiet")
    watched = Store(tmp_path / "watched")
    unwatched_result = Session(quiet).run(Case.load(case_file), upto="mesh")
    watched_result = Session(watched).run(
        Case.load(case_file), upto="mesh", on_artefact=Recorder(watched)
    )

    def stripped(record: dict[str, object]) -> dict[str, object]:
        stages = [
            {key: value for key, value in stage.items() if key != "seconds"}
            for stage in record["stages"]  # type: ignore[attr-defined]
        ]
        return {
            **{key: value for key, value in record.items() if key not in ("directory", "store")},
            "stages": stages,
        }

    assert stripped(watched_result.record().document()) == stripped(
        unwatched_result.record().document()
    )
    assert _entries(watched) == _entries(quiet)
    assert watched_result.manifest.hash == unwatched_result.manifest.hash


def test_ver60_the_hook_reports_protonation_then_charge_after_each_is_stored(
    charged_tube, tmp_path: Path
) -> None:
    case = charged_tube.write(tmp_path / "case")
    store = Store(tmp_path / "store")
    recorder = Recorder(store)
    result = Session(store, write=False).run(Case.load(case), upto="charge", on_artefact=recorder)

    assert [call[0] for call in recorder.calls] == [
        "case",
        "protonation",
        "region",
        "mesh",
        "charge",
    ]
    assert recorder.calls == [
        (record.name, record.schema_, record.hash, record.cached) for record in result.stages
    ]
    assert all(recorder.present), recorder.calls

    again = Recorder(store)
    Session(Store(store.root), write=False).run(Case.load(case), upto="charge", on_artefact=again)
    assert [call[3] for call in again.calls] == [True] * 5
    assert [call[2] for call in again.calls] == [call[2] for call in recorder.calls]


# VER-23
def test_ver60_a_watched_charged_walk_keys_what_an_unwatched_one_keys(
    charged_tube, tmp_path: Path
) -> None:
    case = charged_tube.write(tmp_path / "case")
    quiet = Store(tmp_path / "quiet")
    watched = Store(tmp_path / "watched")
    unwatched_result = Session(quiet, write=False).run(Case.load(case), upto="charge")
    watched_result = Session(watched, write=False).run(
        Case.load(case), upto="charge", on_artefact=Recorder(watched)
    )
    assert [record.hash for record in watched_result.stages] == [
        record.hash for record in unwatched_result.stages
    ]
    assert _entries(watched) == _entries(quiet)
    assert watched_result.manifest.charge == unwatched_result.manifest.charge
    assert watched_result.manifest.hash == unwatched_result.manifest.hash

    def untimed(record: dict[str, object]) -> list[dict[str, object]]:
        return [
            {key: value for key, value in stage.items() if key != "seconds"}
            for stage in record["stages"]  # type: ignore[attr-defined]
        ]

    assert untimed(watched_result.record().document()) == untimed(
        unwatched_result.record().document()
    )
