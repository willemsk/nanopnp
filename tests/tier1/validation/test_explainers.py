"""VER-132: an explainer's data are the states its study declares, each under its own switches."""

from __future__ import annotations

import importlib
import importlib.util
import itertools
import json
import re
import shutil
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest
import yaml
from pydantic import ValidationError

from nanopnp.api.case import Case
from nanopnp.api.session import Session
from nanopnp.core.errors import InvalidValueError, NanopnpError
from nanopnp.io.case import CASE_SCHEMA, CaseDocument, CaseValidationError
from nanopnp.io.case_paths import substitute, value_at
from nanopnp.io.store import Store
from nanopnp.numerics.gates import GateViolationError
from nanopnp.numerics.newton import NewtonDivergenceError
from nanopnp.physics.registry import TERMS
from nanopnp.pipeline.case import load_case, resolve
from nanopnp.plot.style import LIGHT
from nanopnp.post.export import fields_of
from nanopnp.post.fields import Located, field_at
from nanopnp.post.qoi import RouteAgreement
from nanopnp.sweep.plan import build_plan
from nanopnp.sweep.run import member_from_row
from nanopnp.validation.explainer_export import (
    RETRIES,
    Ended,
    Prepared,
    computed_now,
    confirmation,
    exported,
    joined,
    prepared,
    recorded,
    results_of,
    solved,
)
from nanopnp.validation.explainer_index import (
    Computed,
    ExplainerDataError,
    Index,
    Outcome,
    Part,
    Scale,
    checked,
    compared,
    fetched,
    load_index,
    map_of,
    program_changes,
    read_part,
    write_index,
)
from nanopnp.validation.explainers import (
    STUDY_SCHEMA,
    Compiled,
    State,
    Study,
    compiled,
    load_study,
    pinned,
)
from nanopnp.validation.runs import reopen
from tests import REPOSITORY
from tests.conftest import RECORD_ANSWERS
from tests.tier1.pipeline.test_extensions import _added

STUDIES = REPOSITORY / "docs" / "explainers"

RECORDED = REPOSITORY / "web" / "tests" / "explainers" / "data"
"""The small study's index and maps, over which the component tests draw the page."""

SET = "willems2020_nacl"
MOBILITY = "electrolyte.corrections.mobility.concentration"
PERMITTIVITY = "electrolyte.corrections.permittivity.concentration"
VISCOSITY = "electrolyte.corrections.viscosity.concentration"
FLOW = "physics.flow"
MIGRATION = "physics.migration"
FORCE = "physics.dielectric_gradient_forces"
LOG = "numerics.log_variables"
BIAS = "boundary_conditions.bias_V"
ADVECTION = "Advection"

BASE: dict[str, Any] = {
    "schema": CASE_SCHEMA,
    "name": "small-pore",
    "geometry": {
        "pore": {"shape": "cylinder", "radius_nm": 1.5},
        "membrane": {"thickness_nm": 2.8},
        "reservoir": {"radius_nm": 12.0},
    },
    "electrolyte": {
        "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
        "concentration_M": 0.15,
        "parameters": SET,
        "corrections": {
            **{
                name: {"model": SET}
                for name in ("diffusivity", "mobility", "viscosity", "permittivity", "density")
            },
            "steric": {"model": "borukhov"},
        },
    },
    "boundary_conditions": {"bias_V": 0.1},
    "physics": {"model": "epnp-ns", "solid_permittivities": {"membrane": 3.2}},
    "numerics": {"continuation": "none", "mesh": {"size_scale": 6.0}},
    "outputs": ["current", "transport_numbers"],
}

STUDY: dict[str, Any] = {
    "schema": STUDY_SCHEMA,
    "name": "small",
    "base": "small.case.yaml",
    "switches": [MIGRATION, PERMITTIVITY, VISCOSITY, FLOW, {"term": ADVECTION}],
    "axes": [{"path": BIAS, "values": [0.1, -0.1]}],
    "couplings": [{"switch": VISCOSITY, "takes": [PERMITTIVITY], "why": "For the test."}],
    "claims": [
        {
            "when": {MIGRATION: False},
            "depends_on": [PERMITTIVITY],
            "sample": 2,
            "why": "Nothing pulls an ion.",
        }
    ],
    "budget": 20,
    "confirm": ["presets", "each switch off"],
    "presets": {"full": "all", "classical": {"corrections": "none"}},
    "mesh_check": {"set": {"numerics.mesh.size_scale": 5.0}, "of": ["presets"]},
    "fields": ["concentrations", "potential", "velocity"],
    "grid": {"step_nm": 0.5, "r_max_nm": 3.0, "z_nm": [-4.0, 4.0]},
    "page": ["equations", "currents", "shares", "maps"],
}


def _written(folder: Path, base: Mapping[str, Any] = BASE, **study: object) -> Path:
    (folder / "small.case.yaml").write_text(yaml.safe_dump(dict(base)), encoding="utf-8")
    path = folder / "small.yaml"
    path.write_text(yaml.safe_dump({**STUDY, **study}), encoding="utf-8")
    return path


def _compiled(folder: Path, base: Mapping[str, Any] = BASE, **study: object) -> Compiled:
    return compiled(load_study(_written(folder, base, **study)))


def _off(state: State) -> frozenset[str]:
    return frozenset(key for key, on in state.settings.items() if not on)


# VER-132 (a)
def test_ver132_each_combination_points_at_the_state_that_has_its_own_switches(
    tmp_path: Path,
) -> None:
    found = _compiled(tmp_path)
    assert len(found.combinations) == 2
    assert {len(each) for each in found.combinations} == {32}
    for point, numbers in enumerate(found.combinations):
        for number, at in enumerate(numbers):
            off = {key for bit, key in enumerate(found.study.keys) if number >> bit & 1}
            # What the equations say by hand: without the flow nothing reads the viscosity and
            # nothing carries an ion along; without migration only the permittivity is left.
            # The viscosity's switch takes the permittivity's with it, whatever reads it.
            expected = off | ({PERMITTIVITY} if VISCOSITY in off else set())
            if FLOW in off:
                expected -= {VISCOSITY, ADVECTION}
            if MIGRATION in off:
                expected &= {MIGRATION, PERMITTIVITY}
            state = found.states[at]
            assert state.point == point
            assert _off(state) == expected
            assert not state.sample
            values = {path: state.assignments.get(path) for path in (VISCOSITY, PERMITTIVITY)}
            assert values != {VISCOSITY: False, PERMITTIVITY: True}
            assert state.assignments[BIAS] == (0.1, -0.1)[point]
    # Migration on: 3 x 2 with the flow, 2 without. Off: 2. Then the claim's samples.
    assert sum(not state.sample for state in found.states) == 2 * (3 * 2 + 2 + 2)
    samples = [state for state in found.states if state.sample]
    assert len(samples) == 2 * 2
    assert all(MIGRATION in _off(state) and state.claim == 0 for state in samples)
    assert not {state.id for state in samples} & {
        state.id for state in found.states if not state.sample
    }


# VER-132 (a)
def test_ver132_the_sweeps_solve_each_planned_state_once_and_as_it_is_written(
    tmp_path: Path,
) -> None:
    found = _compiled(tmp_path)
    for job in found.jobs():
        planned: list[str] = []
        for sweep in found.sweeps(job):
            plan = build_plan(
                sweep.document(tmp_path / "small.case.yaml", 1), base=sweep.base, check_meshes=False
            )
            for index, point in enumerate(plan.points):
                state = sweep.state(point.assignments)
                case = plan.resolved_members[index]
                for path, value in state.assignments.items():
                    assert value_at(case.document, path) == value
                # The model that is solved has the terms of the state, and no others.
                names = {term.name for term in case.declaration.kernel_terms}
                assert (ADVECTION in names) is (ADVECTION not in _off(state))
                if job.mesh_check or not sweep.parents:
                    planned.append(state.id)
        # An approach solves a state on the way to a group's first one, so it is left out here.
        assert sorted(planned) == sorted(state.id for state in found.solved(job))
    assert [job.name for job in found.jobs()] == ["small-0", "small-1", "small-mesh-check"]


# VER-132 (a)
def test_ver132_a_state_that_a_check_refuses_before_a_solve_is_never_planned(
    tmp_path: Path,
) -> None:
    numerics = {**BASE["numerics"], "log_variables": True}
    base = {**BASE, "numerics": numerics}
    found = _compiled(tmp_path, base, switches=[FLOW, FORCE], couplings=[], claims=[])
    # The force needs the flow, so without the flow it is off, and excludes the log variables.
    assert _off(found.at(0, [FLOW])) == {FLOW, FORCE}
    assert found.at(0, [FLOW]) is found.at(0, [FLOW, FORCE])
    refused = found.at(0)
    assert f"{LOG} excludes {FORCE}" in refused.refused
    planned = [state for job in found.jobs() for state in found.solved(job)]
    assert refused not in planned
    assert found.at(0, [FORCE]) in planned


# VER-132 (a)
def test_ver132_a_study_over_its_budget_is_refused_with_its_count(tmp_path: Path) -> None:
    with pytest.raises(InvalidValueError, match=r"solves 12 states .* budget is 11"):
        _compiled(tmp_path, budget=11)


# VER-132 (a), RUL-0.1127-18
def test_ver132_a_sweep_starts_coupled_states_from_a_neighbour_though_they_are_no_product(
    tmp_path: Path,
) -> None:
    # Three of four settings are no product of two axes, and a bare list would start each cold.
    found = _compiled(tmp_path)
    groups = [
        sweep
        for sweep in found.sweeps(found.jobs()[0])
        if not sweep.parents and not any(state.sample for state in sweep.states.values())
    ]
    assert [len(sweep.states) for sweep in groups] == [6, 2, 2]
    for sweep in groups:
        document = sweep.document(tmp_path / "small.case.yaml", 1)
        plan = build_plan(document, base=sweep.base, check_meshes=False)
        assert sum(point.parent is None for point in plan.points) == 1


# VER-132 (a), RUL-0.1127-18
@pytest.mark.parametrize(
    ("couplings", "closed"),
    [
        ([(VISCOSITY, PERMITTIVITY)], {PERMITTIVITY}),
        ([(FLOW, PERMITTIVITY), (VISCOSITY, FLOW)], {FLOW, PERMITTIVITY}),
        ([(VISCOSITY, ADVECTION)], {ADVECTION}),
    ],
)
def test_ver132_a_coupling_holds_through_others_and_in_a_term_and_in_a_preset(
    tmp_path: Path, couplings: list[tuple[str, str]], closed: set[str]
) -> None:
    written = [{"switch": key, "takes": [taken], "why": "x"} for key, taken in couplings]
    presets = {"thin": {"without": [VISCOSITY]}}
    found = _compiled(tmp_path, couplings=written, presets=presets, claims=[])
    assert found.study.closed([VISCOSITY]) == {VISCOSITY, *closed}
    assert found.at(0, [VISCOSITY]) is found.at(0, [VISCOSITY, *closed])
    assert set(found.presets()["thin"]) == {VISCOSITY, *closed}
    for job in found.jobs():
        solved_states = [each for sweep in found.sweeps(job) for each in sweep.states.values()]
        assert {each.id for each in solved_states} >= {each.id for each in found.solved(job)}


# VER-132 (a)
def test_ver132_the_pinned_case_holds_no_key_that_makes_a_mesh(tmp_path: Path) -> None:
    base = load_case(_written(tmp_path).parent / "small.case.yaml")
    found = pinned(base, tmp_path / "pore.msh")
    assert (found.geometry, found.structure) == (None, None)
    assert found.numerics.mesh == type(found.numerics.mesh)()
    assert found.physics == base.physics
    assert found.electrolyte == base.electrolyte
    assert resolve(found, base=tmp_path).mesh is not None
    charged = {**BASE, "boundary_conditions": {"bias_V": 0.1, "wall_charge_C_m2": -0.01}}
    charged_base = load_case(_written(tmp_path, charged).parent / "small.case.yaml")
    with pytest.raises(CaseValidationError, match="wall_charge_C_m2"):
        pinned(charged_base, tmp_path / "pore.msh")


Outcomes = list[Ended]


@dataclass(frozen=True)
class Made:
    """The small study solved on its pinned meshes and exported, as the workflow's jobs do."""

    folder: Path
    compiled: Compiled
    prepared: Prepared
    session: Session
    computed: Computed
    outcomes: dict[str, Outcomes]
    parts: list[Part]
    index: Index

    @property
    def store(self) -> Store:
        return self.session.store

    def export(self, folder: Path, outcomes: Sequence[Ended]) -> Path:
        return exported(
            self.compiled,
            self.compiled.jobs()[0],
            outcomes,
            folder,
            computed=self.computed,
            store=self.store,
            pins=self.prepared.pins,
        )


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> Made:
    folder = tmp_path_factory.mktemp("explainer")
    study = load_study(_written(folder))
    found = compiled(study)
    session = Session(Store(folder / "store"))
    files = prepared(study, Case.load(study.base_path()), folder / "pins", session=session)
    computed = computed_now(study, REPOSITORY, date="2026-12-28", run="1")
    outcomes: dict[str, Outcomes] = {}
    parts: list[Part] = []
    for job in found.jobs():
        case = files.case(found.base, job)
        done = solved(
            found, found.sweeps(job, base=case), folder / "runs", base=case, session=session
        )
        outcomes[job.name] = done
        parts.append(
            read_part(
                exported(
                    found,
                    job,
                    done,
                    folder / "release",
                    computed=computed,
                    store=session.store,
                    pins=files.pins,
                )
            )
        )
    index = joined(found, parts, files.pins)
    write_index(index, folder / "small.json")
    fetched(index, folder / "maps", lambda name: (folder / "release" / name).read_bytes())
    return Made(folder, found, files, session, computed, outcomes, parts, index)


def _coded(values: np.ndarray, scale: Scale) -> np.ndarray:
    # Where a value lies between the ends of its scale, whose steps are even there.
    if scale.codes == "signed":
        return np.sign(values) * np.sqrt(np.abs(values) / (scale.hi or 1.0))
    if scale.codes == "log":
        return np.log(values / scale.lo) / max(np.log(scale.hi / scale.lo), 1e-30)
    return (values - scale.lo) / ((scale.hi - scale.lo) or 1.0)


# VER-132 (c)
def test_ver132_each_map_read_back_is_the_field_of_its_own_state(made: Made) -> None:
    index = load_index(made.folder / "small.json")
    assert index == made.index
    grid = index.grid
    r, z = np.meshgrid(
        grid.r_nm[0] + grid.step_nm * np.arange(grid.r_nm[1]),
        grid.z_nm[0] + grid.step_nm * np.arange(grid.z_nm[1]),
    )
    units = {"M": 1e-3, "mV": 1e3, "mm/s": 1e3}
    names = {quantity.name: units[quantity.unit] for quantity in index.quantities}
    assert set(names) == {"c_Na+_mol_m3", "c_Cl-_mol_m3", "phi_V", "u_r", "u_z"}
    members = {
        state.id: member
        for job in made.compiled.jobs()
        if not job.mesh_check
        for state, member, _ in made.outcomes[job.name]
    }
    for state in index.states:
        run = reopen(str(members[state.id].directory), store=made.store)
        assert run.resolved.bias_V == index.points[state.point].at[BIAS]
        fields = fields_of(run.solution)
        still = {FLOW, MIGRATION} & {index.switches[at].key for at in state.off}
        assert state.rest is bool(still)
        assert state.map is not None
        held = index.files[state.map[0]].scales
        assert ("u_r" in held) is run.resolved.model_options["flow"]
        for name, factor in names.items():
            if name not in held:
                continue
            back = map_of(index, state, name, made.folder / "maps")
            field = field_at(fields, name, r, z) * factor
            assert np.array_equal(np.isnan(back), np.isnan(field)), (state.id, name)
            fluid = ~np.isnan(back)
            if name in ("u_r", "u_z") and state.rest:
                assert np.all(back[fluid] == 0.0)
                continue
            scale = held[name]
            step = 1.0 / (127.0 if scale.codes == "signed" else 254.0)
            gap = np.abs(_coded(back[fluid], scale) - _coded(field[fluid], scale))
            assert gap.max() <= step * (1.0 + 1e-9), (state.id, name)
        # A current and its terms are the state's own too.
        assert state.current_A == pytest.approx(run.quantities["current_A"], rel=1e-5, abs=1e-24)
        for species, parts in state.terms_A.items():
            total = sum(parts.values())
            largest = max(abs(value) for value in parts.values())
            assert total == pytest.approx(state.currents_A[species], abs=1e-5 * largest)


def _outline(held: object) -> object:
    # A number computed on another machine differs, and so does a digest of its bytes.
    if isinstance(held, dict):
        return {key: _outline(value) for key, value in held.items()}
    if isinstance(held, list):
        return [_outline(value) for value in held]
    if isinstance(held, int | float) and not isinstance(held, bool):
        return "number"
    digest = isinstance(held, str) and re.search(r"[0-9a-f]{12}", held)
    return "digest" if digest else held


# VER-132 (j) to (n): what the component tests draw is what the exporter writes today.
def test_ver132_the_component_tests_draw_an_index_of_todays_exporter(
    made: Made, request: pytest.FixtureRequest
) -> None:
    if request.config.getoption(RECORD_ANSWERS) == "explainers":
        shutil.rmtree(RECORDED, ignore_errors=True)
        (RECORDED / "maps").mkdir(parents=True)
        shutil.copy(made.folder / "small.json", RECORDED)
        for file in made.index.files:
            shutil.copy(made.folder / "maps" / file.name, RECORDED / "maps")
    recorded_index = load_index(RECORDED / "small.json")
    assert {each.name for each in recorded_index.files} == {
        path.name for path in (RECORDED / "maps").iterdir()
    }
    then, now = (
        each.model_dump(mode="json", by_alias=True) for each in (recorded_index, made.index)
    )
    # Which version solved them, and when, is the recording's own.
    for each in (then, now):
        del each["computed"]
    for key in (
        "switches",
        "equations",
        "couplings",
        "combinations",
        "presets",
        "points",
        "grid",
        "titles",
    ):
        assert then[key] == now[key], key
    assert _outline(then) == _outline(now)
    # The heights that a page names beside each term's current are those of the runs.
    for _, member, _ in made.outcomes[made.compiled.jobs()[0].name]:
        band = member.quantities["indicator_band_nm"]
        assert band == pytest.approx(made.index.band_nm, rel=1e-6)
    # What a page copies to reproduce a state: the case's own values with each switch off.
    for at, switch in enumerate(made.index.switches):
        key = switch.key
        path = "physics.terms" if key in made.compiled.study.terms else key
        assert switch.without == {path: made.compiled.at(0, [key]).assignments[path]}, at


def _script(name: str) -> ModuleType:
    path = REPOSITORY / "docs" / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # A dataclass, and the script that imports another, look a module up by its name.
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


# VER-132 (q)
def test_ver132_a_page_without_its_script_shows_each_states_own_current() -> None:
    pages = _script("explainer_pages")
    index = load_index(RECORDED / "small.json")
    names = [pages.named(index, key) for key in range(len(index.switches))]
    shown = pages.block(index)
    # The cells hold bare numbers, so the page says once what they are.
    assert "The table gives the current in pA." in shown
    table = [line.strip("| ").split(" | ") for line in shown.splitlines() if line.startswith("| ")]
    assert table[0][1:] == ["100\N{NO-BREAK SPACE}mV", "\N{MINUS SIGN}100\N{NO-BREAK SPACE}mV"]
    rows = {tuple(name.removesuffix(" off").split(" and ")): cells for name, *cells in table[1:]}
    of = {frozenset(names[key] for key in state.off): [] for state in index.states}
    for state in index.states:
        assert state.current_A is not None
        of[frozenset(names[key] for key in state.off)].append(state.current_A * 1e12)
    assert len(rows) == len(names) + 1
    for name, cells in rows.items():
        off = frozenset() if name == ("Full model",) else frozenset(name)
        read = [float(cell.replace("\N{MINUS SIGN}", "-")) for cell in cells]
        assert read == pytest.approx(of[off], abs=0.0501), name
    undriven = index.states[0].model_copy(update={"driven": False, "current_A": 9e-14})
    assert pages.picoamperes(undriven) == 0.0
    # The coupled pair is one state, named as what a press on the first of the two switches off.
    assert (names[2], names[1]) in rows
    page = f"Before.\n\n{pages.START}\nan earlier table\n{pages.END}\n\nAfter.\n"
    assert pages.written(page, index) == f"Before.\n\n{shown}\n\nAfter.\n"
    assert pages.written("A page with no place for it.\n", index) is None
    # The label says at which points the second mesh was compared, unless it was at every one.
    # Its bound is never under what the index holds, 0.4615%, here and in `host.test.ts` alike.
    of_all = f"of the {len(index.states)} states"
    assert f"in 4 {of_all}, and differs there by up to 0.47%." in pages.label(index)
    check = index.mesh_check
    one = index.model_copy(
        update={
            "mesh_check": check.model_copy(
                update={"states": {key: check.states[key] for key in (index.full(0).id,)}}
            )
        }
    )
    assert f"in 1 {of_all}, 100\N{NO-BREAK SPACE}mV, and differs" in pages.label(one)
    # A link that names no state would open the full model under another's description.
    links = [
        "?small.off=migration",
        "?small.bias_V=-0.1",
        "?small.off=migrate",
        "?small.bias_V=0.2",
    ]
    prose = " ".join(f"[a state]({link})" for link in links)
    assert pages.lost_links(prose, index) == links[2:]
    # So would the state that the figure itself opens at.
    own = [f'data-state="off=migration&bias_V={bias}"' for bias in ("-0.1", "0.2")]
    assert pages.lost_links(" ".join(f"<figure {each}>" for each in own), index) == own[1:]


# VER-132 (q): a rounded voltage would put one state's numbers under another's name.
def test_ver132_a_voltage_is_written_with_every_digit_that_it_has() -> None:
    pages = _script("explainer_pages")
    # `drawings.test.ts` holds the viewer to the same values.
    shared = json.loads((RECORDED.parent / "voltages.json").read_text(encoding="utf-8"))
    path = "boundary_conditions.bias_V"
    assert [pages.valued(path, value) for value, _ in shared] == [said for _, said in shared]
    study = load_study(STUDIES / "voltage-and-salt.yaml")
    volts = study.axes[1].model_copy(update={"values": sorted(value for value, _ in shared)})
    finer = study.model_copy(update={"axes": [study.axes[0], volts]})
    assert pages.drawable(finer) is finer


# VER-132 (q): a point without a panel, or a panel with another point's currents, would mislead.
def test_ver132_a_study_with_switches_has_a_panel_for_each_of_up_to_six_points(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pages = _script("explainer_pages")
    monkeypatch.syspath_prepend(str(REPOSITORY / "docs" / "scripts"))
    figures = importlib.import_module("_figures.explainers")
    study = load_study(STUDIES / "equations.yaml")

    def at(count: int) -> Study:
        volts = study.axes[0].model_copy(update={"values": [0.0125 * n for n in range(count)]})
        return study.model_copy(update={"axes": [volts]})

    assert pages.drawable(at(6)) == at(6)
    with pytest.raises(InvalidValueError, match="6 points of its axes at most"):
        pages.drawable(at(7))
    state = load_index(RECORDED / "small.json").states[0]
    for count, narrow in itertools.product((1, 2, 5, 6), (False, True)):
        # The last of six points has no solved state.
        currents = [
            [(100 * n + row) * 1e-12 if n < 5 else None for n in range(count)] for row in (1, 2)
        ]
        held = pages.Table(
            "Model",
            tuple(f"point {n}" for n in range(count)),
            ("Full model", "Drift off"),
            tuple(
                tuple(state.model_copy(update={"current_A": each}) for each in row)
                for row in currents
            ),
        )
        figure = figures._switched(held, LIGHT, narrow=narrow)
        assert len(figure.axes) == count
        for n, ax in enumerate(figure.axes):
            said = {text.get_text() for text in ax.texts}
            # The names stand at the left of each row of panels, and in no other place.
            own = {f"{100 * n + 1}.0", f"{100 * n + 2}.0"} if n < 5 else {"no result"}
            assert said == own | (set(held.rows) if narrow or n % 2 == 0 else set())
        titles = [text.get_text() for text in figure.texts]
        assert titles[::2] == list("abcdef"[:count])
        assert titles[1::2] == [f"current at point {n}" for n in range(count)]


# VER-132 (q)
def test_ver132_a_page_whose_table_or_label_is_not_its_indexs_stops_the_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _script("explainer_pages")
    script = _script("explainers")
    monkeypatch.setattr(script, "PAGES", tmp_path)
    for name in ("equations", "voltage-and-salt"):
        shutil.copy(REPOSITORY / "docs" / "explore" / f"{name}.md", tmp_path)
    assert script.check() == 0
    page = tmp_path / "equations.md"
    right = page.read_text(encoding="utf-8")
    for was, now in (("| Full model | \N{MINUS SIGN}2", "| Full model | 2"), ("solved on", "at")):
        assert right.count(was) == 1
        page.write_text(right.replace(was, now), encoding="utf-8", newline="\n")
        capsys.readouterr()
        assert script.check() == 1
        assert "equations.md: its label and table are not" in capsys.readouterr().err
        assert script.pages() == 0
        assert page.read_text(encoding="utf-8") == right
    page.unlink()
    assert script.check() == 1
    assert "equations.md does not exist" in capsys.readouterr().err


# VER-132 (a)
def test_ver132_an_export_reads_each_state_from_the_files_of_its_own_sweep(made: Made) -> None:
    # The job exports in a step of its own, from what the solves left on disk.
    job = made.compiled.jobs()[0]
    case = made.prepared.case(made.compiled.base, job)
    found = recorded(
        made.compiled, made.compiled.sweeps(job, base=case), made.folder / "runs", base=case
    )
    assert [(state.id, member.solution) for state, member, _ in found] == [
        (state.id, member.solution) for state, member, _ in made.outcomes[job.name]
    ]


# VER-132 (c)
def test_ver132_every_combination_reads_the_numbers_of_its_own_state(made: Made) -> None:
    index = made.index
    keys = [switch.key for switch in index.switches]
    for point, numbers in enumerate(index.combinations):
        for number, at in enumerate(numbers):
            off = [key for bit, key in enumerate(keys) if number >> bit & 1]
            state = made.compiled.at(point, off)
            assert index.states[at].id == state.id
            assert {keys[each] for each in index.states[at].off} == _off(state)
    assert index.presets == {"full": 0, "classical": 0b00110}
    # The page draws a coupling from the index alone, so the table of an index must agree with it.
    (coupling,) = index.couplings
    assert (keys[coupling.switch], [keys[each] for each in coupling.takes], coupling.why) == (
        VISCOSITY,
        [PERMITTIVITY],
        "For the test.",
    )
    assert index.coupled(0b00100) == 0b00110
    assert index.coupled(0b00010) == 0b00010
    body = json.loads(index.model_dump_json(by_alias=True))
    body["combinations"][0][0b00100] = body["combinations"][0][0]
    with pytest.raises(ValidationError, match="another state than its couplings give"):
        Index.model_validate(body)
    looped = json.loads(index.model_dump_json(by_alias=True))
    one, other = looped["states"][:2]
    one["start"], other["start"] = other["id"], one["id"]
    with pytest.raises(ValidationError, match="starts from itself"):
        Index.model_validate(looped)
    body["couplings"][0]["takes"] = [len(keys)]
    with pytest.raises(ValidationError, match="does not hold"):
        Index.model_validate(body)
    assert index.mesh_check.missing == []
    assert index.mesh_check.moved is not None
    assert 0.0 < index.mesh_check.moved < 0.02
    assert all(not claim.largest > 1e-6 for claim in index.claims)


# VER-132 (b)
def test_ver132_a_sample_that_contradicts_its_claim_stops_the_export(
    made: Made, tmp_path: Path
) -> None:
    outcomes = list(made.outcomes["small-0"])
    driven = made.compiled.at(0)
    current = next(each.member for each in outcomes if each.state.id == driven.id)
    changed = [each._replace(member=current) if each.state.sample else each for each in outcomes]
    with pytest.raises(ExplainerDataError, match="contradicts it"):
        made.export(tmp_path, changed)


def _unsolved(each: Ended) -> Ended:
    record = {"gate": "packing fraction", "quantity": "sum", "value": 1.1, "text": "x"}
    refusal = {**record, "r_nm": None, "z_nm": None}
    member = replace(each.member, status="failed", quantities=None, refusal=refusal)
    return each._replace(member=member, start=None)


# VER-132 (b)
def test_ver132_a_sample_is_held_to_its_claim_where_the_full_model_has_no_solution(
    made: Made, tmp_path: Path
) -> None:
    # Against a full model without currents the gap in amperes was read as a share, and passed.
    full = made.compiled.at(0)
    held = {each.state.id: each for each in made.outcomes["small-0"]}
    refused = [_unsolved(each) if key == full.id else each for key, each in held.items()]
    part = read_part(made.export(tmp_path / "honest", refused))
    assert part.samples[0] < 1e-4
    changed = [
        each._replace(member=held[full.id].member) if each.state.sample else each
        for each in refused
    ]
    with pytest.raises(ExplainerDataError, match=r"contradicts it: it differs by \d\S*e\+0[6-9]"):
        made.export(tmp_path / "changed", changed)


# VER-132 (b), RUL-0.1127-20
def test_ver132_a_refused_sample_is_solved_again_from_the_state_that_it_should_equal(
    made: Made, tmp_path: Path
) -> None:
    states = [state for state in made.compiled.states if state.point == 0]
    others = [state for state in states if not state.sample]
    for sample in (state for state in states if state.sample):
        again = made.compiled.retry([sample], others, set(), "again")
        assert again is not None
        assert again.parents == {sample.id: made.compiled.at(0, _off(sample)).id}
    # Without a solution it says nothing of the claim, right or wrong.
    outcomes = [_unsolved(each) if each.state.sample else each for each in made.outcomes["small-0"]]
    with pytest.raises(ExplainerDataError, match="does not test the study's claim"):
        made.export(tmp_path, outcomes)


# VER-132 (d), QR-12
def test_ver132_a_job_whose_states_are_all_refused_gives_its_refusals(
    made: Made, tmp_path: Path
) -> None:
    part = read_part(made.export(tmp_path, [_unsolved(each) for each in made.outcomes["small-0"]]))
    assert part.mesh == made.prepared.pins.mesh.content_hash
    index = joined(made.compiled, [part, *made.parts[1:]], made.prepared.pins)
    assert {state.status for state in index.states if state.point == 0} == {"refused"}
    assert {state.status for state in index.states if state.point == 1} == {"solved"}


# VER-132 (c)
def test_ver132_a_map_holds_what_its_run_holds_whatever_the_study_lists_first(
    made: Made, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    study = made.compiled.study.model_copy(update={"fields": ["phi_V", "p_Pa", "concentrations"]})
    study._source, study._digest = made.compiled.study.source, made.compiled.study.digest
    other = replace(made.compiled, study=study)
    read = Located.read

    def dipping(located: Located, quantity: str, component: int | None = None) -> np.ndarray:
        found = read(located, quantity, component)
        if quantity == "c_Cl-_mol_m3":
            # One point where the quadratic between the nodes leaves the range that a gate read.
            found[0, 0] = -1.0
            found[0, 1] = 1e-12
        return found

    monkeypatch.setattr(Located, "read", dipping)
    path = exported(
        other,
        other.jobs()[0],
        made.outcomes["small-0"],
        tmp_path,
        computed=made.computed,
        store=made.store,
        pins=made.prepared.pins,
    )
    part = read_part(path)
    index = joined(other, [part, *made.parts[1:]], made.prepared.pins)
    names = [pin.sha256 for pin in index.archives]
    for name in names:
        source = tmp_path if (tmp_path / f"{name}.tar").is_file() else made.folder / "release"
        (tmp_path / "all").mkdir(exist_ok=True)
        (tmp_path / "all" / f"{name}.tar").write_bytes((source / f"{name}.tar").read_bytes())
    fetched(index, tmp_path / "maps", lambda name: (tmp_path / "all" / name).read_bytes())
    for state in (each for each in index.states if each.point == 0):
        assert state.map is not None
        off = {index.switches[at].key for at in state.off}
        held = index.files[state.map[0]].scales
        assert ("p_Pa" in held) is (FLOW not in off)
        assert held["phi_V"].codes == "linear"
        # The study draws no velocity here, and the water flows all the same.
        assert state.rest is bool({FLOW, MIGRATION} & off)
        chloride = map_of(index, state, "c_Cl-_mol_m3", tmp_path / "maps")
        assert np.isnan(chloride[0, :2]).all()
        assert held["c_Cl-_mol_m3"].lo > 1e-6


def _forced(made: Made, error: NanopnpError, monkeypatch: pytest.MonkeyPatch) -> Outcomes:
    # One state solved again by an ordinary sweep whose walk ends as the error ends it.
    def walk(*_: object, **__: object) -> None:
        raise error

    job = made.compiled.jobs()[0]
    state = made.compiled.at(0, [ADVECTION])
    case = made.prepared.case(made.compiled.base, job)
    sweeps = made.compiled.near_sweeps([state], "forced", base=case)
    with monkeypatch.context() as patched:
        patched.setattr(Session, "_walk", walk)
        ((found, member, _),) = solved(
            made.compiled,
            sweeps,
            made.folder / type(error).__name__,
            base=case,
            session=made.session,
        )
    assert found.id == state.id
    # The record that a worker returns and a dataset keeps holds the refusal too.
    member = member_from_row(json.loads(json.dumps(member.row())))
    return [
        each._replace(member=member) if each.state.id == state.id else each
        for each in made.outcomes["small-0"]
    ]


# VER-132 (d)
def test_ver132_a_state_that_a_gate_refuses_comes_back_with_the_gate_and_the_place(
    made: Made, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    gate = GateViolationError("concentration positivity", "Cl-", -0.05, (1.25, -0.5))
    outcomes = _forced(made, gate, monkeypatch)
    part = read_part(made.export(tmp_path, outcomes))
    state = made.compiled.at(0, [ADVECTION])
    refused = part.states[state.id].refusal
    assert refused is not None
    assert (refused.gate, refused.quantity, refused.value) == (gate.gate, "Cl-", -0.05)
    assert (refused.r_nm, refused.z_nm) == (1.25, -0.5)
    index = joined(made.compiled, [part, *made.parts[1:]], made.prepared.pins)
    held = next(each for each in index.states if each.id == state.id)
    assert held.refusal is not None
    assert (
        held.refusal.said == "The concentration of Cl\N{SUPERSCRIPT MINUS} would fall below zero."
    )
    # It has no number and no map, so a page has nothing of another state to show.
    assert (held.status, held.map, held.current_A, held.terms_A) == ("refused", None, None, {})


# VER-132 (a), QR-12
@pytest.mark.parametrize(
    ("starts_that_fail", "values", "tries"),
    # A path that fails has a value of its own; a solution that fails has the same from each start.
    # None is a start from which the solve does not converge, which no gate explains.
    [
        (1, (-1.0,), 2),
        (2, (-1.0, -2.0), 3),
        (2, (None, None), 3),
        (3, (-1.0, -2.0, -3.0), 3),
        (3, (-1.0,) * 3, 2),
        (3, (None,) * 3, 3),
    ],
)
def test_ver132_a_state_is_refused_only_where_no_start_beside_it_reaches_a_solution(
    made: Made,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    starts_that_fail: int,
    values: tuple[float | None, ...],
    tries: int,
) -> None:
    job = made.compiled.jobs()[1]
    state = made.compiled.at(1, [PERMITTIVITY, ADVECTION])
    walk, starts = Session._walk, []

    def failing(session: Session, document: CaseDocument, **given: Any) -> object:  # noqa: ANN401
        resolved = resolve(document)
        terms = {term.name for term in resolved.declaration.kernel_terms}
        corrections = document.electrolyte.corrections
        if (
            document.physics.flow
            and document.physics.migration
            and ADVECTION not in terms
            and corrections.viscosity.concentration
            and not corrections.permittivity.concentration
        ):
            warm = given["arguments"]["solve"]["warm_start"]
            starts.append(None if warm is None else warm.hash)
            if len(starts) <= starts_that_fail:
                # As the solver ends: the solve from scratch, the same each time, has the last word.
                value = values[len(starts) - 1]
                if value is None:
                    raise NewtonDivergenceError("Newton did not converge.")
                tried = GateViolationError("concentration positivity", "Cl-", value)
                raise GateViolationError("concentration positivity", "Cl-", -9.0) from tried
        return walk(session, document, **given)

    case = made.prepared.case(made.compiled.base, job)
    grid = [
        each
        for each in made.compiled.sweeps(job, base=case)
        if not each.parents and state in each.states.values()
    ]
    # A store of its own, or each solve would be read back with the start that it had there.
    session = Session(Store(tmp_path / "store"))
    with monkeypatch.context() as patched:
        patched.setattr(Session, "_walk", failing)
        found = {
            each.state.id: each
            for each in solved(made.compiled, grid, tmp_path / "runs", base=case, session=session)
        }
    # Each try is from another solution than the ones before it.
    assert len(starts) == tries <= RETRIES + 1
    assert len(set(starts)) == len(starts)
    assert None not in starts
    member = found[state.id].member
    # The start that the index names is the one used: None is the solve from scratch.
    if starts_that_fail <= RETRIES:
        assert member.status == "ok"
        used = found[str(found[state.id].start)].member
        assert member.warm_start is not None
        assert member.warm_start["source"] == used.solution == starts[-1]
        expected = {each.state.id: each.member for each in made.outcomes["small-1"]}[state.id]
        assert member.quantities is not None
        assert expected.quantities is not None
        assert member.quantities["current_A"] == pytest.approx(
            expected.quantities["current_A"], rel=1e-6
        )
    else:
        assert found[state.id].start is None
        assert (member.refusal or {}).get("value") == (None if values[0] is None else -9.0)
    assert all(each.member.status == "ok" for key, each in found.items() if key != state.id)


# VER-132 (a), RUL-0.1127-20
def test_ver132_a_solve_from_scratch_made_twice_is_no_second_start(
    made: Made, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Read as two starts, the first state of a group would be given no other: its sweep solves it
    # from scratch again after the approach to it has.
    job = made.compiled.jobs()[1]
    state = made.compiled.at(1)
    walk, starts = Session._walk, []

    def failing(session: Session, document: CaseDocument, **given: Any) -> object:  # noqa: ANN401
        if all(value_at(document, path) == held for path, held in state.assignments.items()):
            warm = given["arguments"]["solve"]["warm_start"]
            starts.append(None if warm is None else warm.hash)
            if len(starts) <= 2:
                raise GateViolationError("concentration positivity", "Cl-", -9.0)
        return walk(session, document, **given)

    case = made.prepared.case(made.compiled.base, job)
    sweeps = [
        each for each in made.compiled.sweeps(job, base=case) if state in each.states.values()
    ]
    assert len(sweeps) == 2
    # A store of its own, or each solve would be read back with the start that it had there.
    session = Session(Store(tmp_path / "store"))
    with monkeypatch.context() as patched:
        patched.setattr(Session, "_walk", failing)
        found = {
            each.state.id: each
            for each in solved(made.compiled, sweeps, tmp_path / "runs", base=case, session=session)
        }
    assert found[state.id].member.status == "ok"
    assert len(starts) == 3
    assert starts[1] is None
    assert starts[2] is not None


# VER-132 (a), FR-17
def test_ver132_a_groups_first_state_is_reached_from_the_easiest_point_of_its_axis(
    tmp_path: Path,
) -> None:
    values = [-0.15, -0.05, 0.1, 0.2]
    found = _compiled(tmp_path, axes=[{"path": BIAS, "values": values}])
    job = found.jobs()[0]
    approach = [sweep for sweep in found.sweeps(job) if sweep.parents]
    # With the flow, without it, and without migration.
    assert len(approach) == 3
    for sweep in approach:
        states = {state.id: state for state in sweep.states.values()}
        ((last, first),) = sweep.parents.items()
        assert states[last].point == 0
        assert states[first].point == 1
        assert states[last].settings == states[first].settings


SALT = "electrolyte.concentration_M"
SALTS_AND_VOLTAGES = [
    {"path": SALT, "values": [0.05, 0.15, 1.0], "start": 0.15},
    {"path": BIAS, "values": [-0.1, 0.0, 0.1]},
]


# VER-132 (a), RUL-0.1127-20
def test_ver132_an_axis_is_solved_from_the_value_that_the_study_starts_it_at(
    tmp_path: Path,
) -> None:
    # At the least salt the solve can fail from no start at all, where its neighbour's solves.
    found = _compiled(tmp_path, axes=SALTS_AND_VOLTAGES, switches=[], couplings=[], claims=[])
    first, second, third = (found.sweeps(job) for job in found.jobs()[:3])
    for approach, at in ((first[0], 1), (third[0], 7)):
        states = {state.id: state for state in approach.states.values()}
        assert [(states[a].point, states[b].point) for a, b in approach.parents.items()] == [
            (at, 4)
        ]
    assert len(second) == 1


# VER-132 (a), RUL-0.1127-20
def test_ver132_a_refused_state_with_no_switch_is_tried_from_the_next_points_of_the_axes(
    tmp_path: Path,
) -> None:
    found = _compiled(tmp_path, axes=SALTS_AND_VOLTAGES, switches=[], couplings=[], claims=[])
    # The points are three salts of three voltages each; 1 is the least salt at no voltage.
    refused, *others = (found.states[at] for at in (1, 0, 2, 3, 4, 5, 8))
    tried: set[tuple[str, str | None]] = set()
    starts = []
    while (again := found.retry([refused], others, tried, "again")) is not None:
        ((state, start),) = again.parents.items()
        assert state == refused.id
        starts.append(next(each.point for each in others if each.id == start))
        tried.add((state, start))
    assert starts == [0, 2, 4]


# VER-132 (d)
def test_ver132_two_routes_that_disagree_come_back_with_their_difference(
    made: Made, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(NanopnpError) as caught:
        RouteAgreement(indicator_A=1.0e-10, reaction_A=0.9e-10).check()
    outcomes = _forced(made, caught.value, monkeypatch)
    part = read_part(made.export(tmp_path, outcomes))
    refused = part.states[made.compiled.at(0, [ADVECTION]).id].refusal
    assert refused is not None
    assert refused.gate == "agreement of the two current routes"
    assert refused.value == pytest.approx(0.1)
    assert (refused.r_nm, refused.z_nm) == (None, None)
    index = joined(made.compiled, [part, *made.parts[1:]], made.prepared.pins)
    (held,) = [each.refusal for each in index.states if each.refusal is not None]
    # The page's words give what the gate compares, in per cent: 10⁻³ is 0.1%.
    assert held.said == ("Two ways to compute the current differ by 10.00%, and the limit is 0.1%.")


# VER-132 (d), PHY-06
@pytest.mark.parametrize(("fraction", "said"), [(1.04305, "104.3%"), (1.0004, "100.04%")])
def test_ver132_a_packing_refusal_reads_as_the_share_of_the_space_that_the_ions_take(
    made: Made, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fraction: float, said: str
) -> None:
    # A value just over the limit is told from it, or the page gives a refusal without a reason.
    gate = GateViolationError("packing fraction", "packing fraction Phi", fraction, (2.1, 0.39))
    part = read_part(made.export(tmp_path, _forced(made, gate, monkeypatch)))
    index = joined(made.compiled, [part, *made.parts[1:]], made.prepared.pins)
    (held,) = [each.refusal for each in index.states if each.refusal is not None]
    assert held.said == (
        f"The ions would take up {said} of the space at one place, and the limit is 100%."
    )


# VER-132 (d), QR-12
def test_ver132_a_solve_that_does_not_converge_is_not_shown_as_a_gates_refusal(
    made: Made, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    outcomes = _forced(made, NewtonDivergenceError("Newton did not converge."), monkeypatch)
    part = read_part(made.export(tmp_path, outcomes))
    index = joined(made.compiled, [part, *made.parts[1:]], made.prepared.pins)
    state = made.compiled.at(0, [ADVECTION])
    held = next(each for each in index.states if each.id == state.id)
    assert (held.status, held.why) == ("not converged", "Newton did not converge.")
    assert (held.refusal, held.map, held.current_A) == (None, None, None)
    # The other states of the job, hours of solves, are there.
    assert sum(each.status == "solved" for each in index.states) == len(index.states) - 1


# VER-132 (d)
def test_ver132_a_failure_that_no_gate_explains_stops_the_export(
    made: Made, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    outcomes = _forced(made, InvalidValueError("the disk is full"), monkeypatch)
    with pytest.raises(ExplainerDataError, match="the disk is full"):
        made.export(tmp_path, outcomes)


# VER-132 (e)
def test_ver132_a_mesh_check_on_the_mesh_that_it_checks_is_refused(
    made: Made, tmp_path: Path
) -> None:
    same = _written(tmp_path, mesh_check={"set": {BIAS: 0.05}, "of": ["presets"]})
    study = load_study(same)
    with pytest.raises(InvalidValueError, match="mesh of the states"):
        prepared(study, Case.load(study.base_path()), tmp_path / "pins", session=made.session)

    check = made.compiled.jobs()[-1]
    presets = {state.id for state in made.compiled.solved(check)}
    coarse = [each for each in made.outcomes["small-0"] if each.state.id in presets]
    with pytest.raises(ExplainerDataError, match="mesh of the states it checks"):
        exported(
            made.compiled,
            check,
            coarse,
            tmp_path / "out",
            computed=made.computed,
            store=made.store,
            pins=made.prepared.pins,
        )

    body = json.loads((made.folder / "small.json").read_text(encoding="utf-8"))
    body["pins"]["check"]["content_hash"] = body["pins"]["mesh"]["content_hash"]
    (tmp_path / "same.json").write_text(json.dumps(body), encoding="utf-8")
    with pytest.raises(ExplainerDataError, match="mesh of the states"):
        load_index(tmp_path / "same.json")


# VER-132 (e)
def test_ver132_a_file_with_a_wrong_digest_is_refused(made: Made, tmp_path: Path) -> None:
    def altered(name: str) -> bytes:
        return (made.folder / "release" / name).read_bytes()[:-1] + b"x"

    with pytest.raises(ExplainerDataError, match="digest"):
        fetched(made.index, tmp_path / "maps", altered)
    assert not list((tmp_path / "maps").iterdir())
    pins = tmp_path / "pins"
    pins.mkdir()
    for path in made.prepared.files():
        (pins / path.name).write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ExplainerDataError, match="digest"):
        Prepared(made.prepared.pins, pins).verify()


# VER-132 (e)
@pytest.mark.parametrize(
    "field",
    ["computed", "computed.version", "computed.run", "pins.mesh", "deviations", "mesh_check"],
)
def test_ver132_an_index_without_a_field_of_its_label_is_refused(
    made: Made, tmp_path: Path, field: str
) -> None:
    body = json.loads((made.folder / "small.json").read_text(encoding="utf-8"))
    held = body
    *parents, last = field.split(".")
    for parent in parents:
        held = held[parent]
    del held[last]
    (tmp_path / "index.json").write_text(json.dumps(body), encoding="utf-8")
    with pytest.raises(ExplainerDataError, match=last if last != "run" else "name its run"):
        load_index(tmp_path / "index.json")


def _repository(folder: Path) -> Path:
    # As much of a checkout as decides whether the data still stand.
    for name, text in {
        "data/corrections/salt.yaml": "a: 1\n",
        "src/nanopnp/physics/terms.py": "A = 1\n",
        "src/nanopnp/gui/web.py": "A = 1\n",
        "src/nanopnp/validation/compare.py": "A = 1\n",
        "src/nanopnp_dev/ledger.py": "A = 1\n",
        "src/nanopnp/validation/explainer_index.py": "A = 1\n",
        "src/nanopnp/validation/explainer_export/solve.py": "A = 1\n",
        "uv.lock": """
[[package]]
name = "ngsolve"
version = "6.2.2608"
dependencies = [{ name = "netgen-mesher" }]

[[package]]
name = "netgen-mesher"
version = "6.2.2608"

[[package]]
name = "mkdocs"
version = "1.6.1"
""",
    }.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return folder


# VER-132 (f)
def test_ver132_an_edited_study_fails_the_build_and_an_edited_solver_gives_a_notice_alone(
    made: Made, tmp_path: Path
) -> None:
    repository = _repository(tmp_path / "repository")
    study = _written(tmp_path)
    index = tmp_path / "small.json"
    found = load_study(study)
    record = computed_now(found, repository, date="2026-12-28", run="1")
    write_index(made.index.model_copy(update={"computed": record}), index)
    assert checked(found, index, repository) == ([], [])

    def edited(name: str, old: str, new: str) -> tuple[list[str], list[str]]:
        path = repository / name
        before = path.read_text(encoding="utf-8")
        path.write_text(before.replace(old, new), encoding="utf-8")
        try:
            return checked(load_study(study), index, repository)
        finally:
            path.write_text(before, encoding="utf-8")

    for name, old, new in (
        ("src/nanopnp/physics/terms.py", "1", "2"),
        ("src/nanopnp/validation/explainer_index.py", "1", "2"),
        ("src/nanopnp/validation/explainer_export/solve.py", "1", "2"),
        ("data/corrections/salt.yaml", "1", "2"),
        ("uv.lock", 'name = "ngsolve"\nversion = "6.2.2608"', 'name = "ngsolve"\nversion = "6.3"'),
        ("uv.lock", 'mesher"\nversion = "6.2.2608"', 'mesher"\nversion = "6.3"'),
    ):
        problems, notices = edited(name, old, new)
        assert problems == [], name
        assert len(notices) == 1, name
        assert f"not confirmed since {record.version}" in notices[0]
    for name in (
        "src/nanopnp/gui/web.py",
        "src/nanopnp/validation/compare.py",
        "src/nanopnp_dev/ledger.py",
    ):
        assert edited(name, "1", "2") == ([], [])
    assert edited("uv.lock", "1.6.1", "1.7") == ([], [])

    # The index holds the base case's text and its equations, so data of another base would mislead.
    for file in (tmp_path / "small.case.yaml", study):
        before = file.read_text(encoding="utf-8")
        file.write_text(before + "# edited\n", encoding="utf-8")
        problems, notices = checked(load_study(study), index, repository)
        assert notices == []
        assert "has changed since the data were computed" in problems[0]
        with pytest.raises(ExplainerDataError, match="base case has changed"):
            joined(compiled(load_study(study)), made.parts, made.prepared.pins)
        file.write_text(before, encoding="utf-8")
    index.unlink()
    assert checked(found, index, repository)[0] == []


# VER-132 (g)
def test_ver132_the_confirmation_is_silent_on_the_same_tree_and_names_what_changed(
    made: Made,
) -> None:
    chosen = {state.id for state in made.compiled.chosen(made.compiled.study.confirm)}
    # The full model and each of five switches off, at two voltages. Without its corrections the
    # model is the one that the coupled switch gives.
    outcomes = [
        each
        for job in made.compiled.jobs()[:2]
        for each in made.outcomes[job.name]
        # The second job solves states of the first on its way.
        if each.state.id in chosen and each.state.point == job.at
    ]
    assert len(outcomes) == len(chosen) == 2 * 6
    results = results_of(outcomes, store=made.store)
    assert compared(made.index, results) == []
    assert program_changes(made.index, made.compiled) == []

    full = made.compiled.at(0)
    now = results[full.id]
    moved = now.model_copy(
        update={"currents_A": {**now.currents_A, "Na+": 1.02 * now.currents_A["Na+"]}}
    )
    (line,) = compared(made.index, {**results, full.id: moved})
    assert full.id in line
    assert "Na+" in line
    # What nothing drives is round-off, and another round-off is no change.
    still = made.compiled.at(0, [MIGRATION])
    noise = results[still.id].model_copy(update={"currents_A": now.currents_A})
    assert not results[still.id].driven
    assert compared(made.index, {**results, still.id: noise}) == []
    lost = Outcome(status="not computed", why="for the test")
    (line,) = compared(made.index, {**results, full.id: lost})
    assert "was solved and is not computed" in line

    leaf = "species.Na+.diffusivity.D0"
    held = made.index.parameters[SET]
    assert held[leaf] == 1.334e-9
    other = made.index.model_copy(update={"parameters": {SET: {**held, leaf: 1.0e-9}}})
    (line,) = program_changes(other, made.compiled)
    assert leaf in line


# VER-132 (g), RUL-0.1127-14
def test_ver132_the_confirmation_solves_its_states_though_no_notice_stands(
    made: Made, tmp_path: Path
) -> None:
    study = made.compiled.study
    assert checked(study, made.folder / "small.json", REPOSITORY) == ([], [])
    found = confirmation(
        made.index,
        made.compiled,
        made.prepared,
        tmp_path / "sweeps",
        session=Session(Store(tmp_path / "store")),
        workers=1,
    )
    assert found.changes == []
    assert found.states == 2 * 6
    # Its store was empty, so each state was solved here. A state read back would show no change,
    # whatever the program does now.
    with pytest.raises(ExplainerDataError, match="empty store"):
        confirmation(
            made.index,
            made.compiled,
            made.prepared,
            tmp_path / "again",
            session=Session(Store(tmp_path / "store")),
            workers=1,
        )


# VER-132 (a), QR-13
def test_ver132_a_registered_term_is_exported_with_no_change_of_code(
    made: Made, tmp_path: Path
) -> None:
    name = "Extra drift"
    with TERMS.scoped():
        TERMS.register(name, _added(name))
        found = _compiled(
            tmp_path, switches=[{"term": name}], couplings=[], claims=[], axes=[], budget=2
        )
        assert [len(each) for each in found.combinations] == [2]
        study = found.study
        files = Prepared(made.prepared.pins, made.prepared.folder)
        parts = []
        for job in found.jobs():
            case = files.case(found.base, job)
            done = solved(
                found,
                found.sweeps(job, base=case),
                tmp_path / "runs",
                base=case,
                session=made.session,
            )
            computed = computed_now(study, REPOSITORY, date="2026-12-28")
            parts.append(
                read_part(
                    exported(
                        found, job, done, tmp_path / "out", computed=computed, store=made.store
                    )
                )
            )
        index = joined(found, parts, files.pins)
    on, off = (index.states[index.combinations[0][number]] for number in (0, 1))
    assert name in on.terms_A["Na+"]
    assert name not in off.terms_A["Na+"]
    assert index.switches[0].marks == ["extra-drift"]
    assert "extra-drift" in json.dumps(index.equations)


# VER-132 (a), (e)
@pytest.mark.parametrize(
    ("name", "at_a_point", "in_all", "checked_states"),
    # Three of the four settings of the two wall factors: 128 x 3 states with the flow and 16 x 3
    # without. Then 2 without migration, and the 8 samples of the claim.
    [("equations", 384 + 48 + 2 + 8, 884, 26), ("voltage-and-salt", 1, 52, 2)],
)
def test_ver132_the_pages_studies_plan_the_states_that_their_pages_name(
    name: str, at_a_point: int, in_all: int, checked_states: int
) -> None:
    found = compiled(load_study(STUDIES / f"{name}.yaml"))
    assert all(not state.refused for state in found.states)
    assert len(found.states) == in_all
    assert sum(state.point == 0 for state in found.states) == at_a_point
    *jobs, check = found.jobs()
    assert sorted(state.id for job in jobs for state in found.solved(job)) == sorted(
        state.id for state in found.states
    )
    assert len(found.solved(check)) == checked_states
    # The base on a mesh and atoms made before is a case that runs, and holds no key of the
    # mesher: a mesh check would otherwise solve the coarse mesh again and find no difference.
    case = pinned(found.base, Path("/pinned/pore.msh"), Path("/pinned/atoms.pqr"))
    assert (case.structure, case.geometry, case.charge) == (None, None, None)
    assert case.numerics.mesh == type(case.numerics.mesh)()
    with pytest.raises(CaseValidationError):
        resolve(substitute(case, {"numerics.mesh.size_scale": 4.0}))


# VER-132 (h), RUL-0.1127-11
def test_ver132_the_data_are_computed_only_where_a_person_starts_the_job() -> None:
    workflows = REPOSITORY / ".github" / "workflows"
    computing = [
        path.name
        for path in sorted(workflows.glob("*.yml"))
        if re.search(r"explainers\.py (prepare|run|export)", path.read_text(encoding="utf-8"))
    ]
    assert computing == ["trial-fixture.yml"]
    workflow = yaml.safe_load((workflows / computing[0]).read_text(encoding="utf-8"))
    # YAML 1.1 reads the key `on` as true.
    triggers = workflow.get("on", workflow.get(True))
    assert list(triggers) == ["workflow_dispatch"]
    # Nor does another workflow start this one.
    for path in workflows.glob("*.yml"):
        lines = path.read_text(encoding="utf-8").splitlines()
        code = "\n".join(line for line in lines if not line.lstrip().startswith("#"))
        assert path.name == computing[0] or "trial-fixture" not in code, path.name
    # And the fixture's own start computes no data: the input must name them.
    assert triggers["workflow_dispatch"]["inputs"]["what"]["default"] == "trial-fixture"
    jobs = workflow["jobs"]
    assert jobs["explainers-prepare"]["if"] == "inputs.what == 'explainers'"
    assert jobs["explainers"]["needs"] == "explainers-prepare"


# VER-132 (i), RUL-0.1127-11
@pytest.mark.ci
def test_ver132_no_index_of_a_ready_pull_request_is_a_trials() -> None:
    for path in sorted(STUDIES.glob("*.json")):
        assert load_index(path).computed.by == "workflow", path.name
