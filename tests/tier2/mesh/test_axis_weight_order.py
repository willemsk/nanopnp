"""NUM-07 (with VER-18, VAL-16, VAL-17): one extra quadrature order for the r weight."""

from __future__ import annotations

import contextlib
import importlib
import json
import logging
import math
import shutil
from collections.abc import Iterator, Mapping
from dataclasses import replace
from pathlib import Path

import ngsolve as ngs
import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.core.constants import AVOGADRO
from nanopnp.core.scaling import Scales
from nanopnp.geometry.contour import innermost_crossings
from nanopnp.geometry.profile import load_profile
from nanopnp.io.store import Store
from nanopnp.io.vocabulary import (
    POTENTIAL,
    PRESSURE,
    VELOCITY,
)
from nanopnp.mesh.idealised import write_gated_msh
from nanopnp.mesh.meshers import mesh_shape
from nanopnp.mesh.primitives import CylinderGeometry
from nanopnp.mesh.reference import WALL_MAXH_NM, ReferenceGeometry
from nanopnp.mesh.sizing import SIZES
from nanopnp.numerics.measures import AXISYMMETRIC, Measures
from nanopnp.physics.interface import ModelSolution
from nanopnp.post.qoi import ROUTE_AGREEMENT_TOLERANCE
from nanopnp.solve import state as solve_state
from nanopnp.validation.runs import reopen
from nanopnp_dev.examples import copy_example
from nanopnp_dev.mms import ManufacturedSolution, convergence_rates, weighted_l2_error
from tests import REPOSITORY
from tests.tier2.materials.test_mms import BOUNDARIES, LENGTH_NM, MESH_SIZES_NM, RADIUS_NM, _model

pytestmark = pytest.mark.slow

logger = logging.getLogger(__name__)

CASE_NAME = "clya-0.5M-plus50mV.case.yaml"

ORDERS = (0, 1)

# Every size of the reference mesh, the wall's included, times this: a third of its elements, so
# the two solves are expected to fit the per-test timeout on macOS, where the reference mesh ran
# 51 to over 120 minutes. The wall's 0.1 nm is coarser than NUM-30's lambda_D/5 at 0.5 M, so the
# logged quantities are not example 05's; the quadrature error the test separates grows with h.
MESH_SCALE = 2.0

# Pore axial extent: knowledge/04-clya-geometry-and-charge/02-model-geometry-and-conventions.md;
# knowledge/09-comsol-reference-settings/04-physics-settings.md
PORE_Z_NM = (-1.85, 12.25)

# Pore-surface layer thickness: knowledge/09-comsol-reference-settings/04-physics-settings.md
SURFACE_LAYER_NM = 0.5

STAGE_MODULES = (
    "nanopnp.solve.stage",
    "nanopnp.solve.state",
    "nanopnp.solve.continuation",
    "nanopnp.post.stage",
    "nanopnp.charge.stage.resolved",
    "nanopnp.charge.stage.stage",
)


# VER-18
def _mms_errors(measures: Measures) -> dict[str, list[float]]:
    model = _model()
    manufactured = ManufacturedSolution.polynomial(model)
    exact = manufactured.coefficient_functions()
    sources = manufactured.source_functions(measures)
    errors: dict[str, list[float]] = {name: [] for name in exact}
    for maxh_nm in MESH_SIZES_NM:
        mesh = CylinderGeometry(radius_nm=RADIUS_NM, length_nm=LENGTH_NM).generate(maxh_nm=maxh_nm)
        solution = model.solve(
            mesh,
            measures,
            boundaries=BOUNDARIES,
            potential_values=exact[POTENTIAL],
            concentration_values={species: exact[f"c_{species}"] for species in model.species},
            velocity_values=exact[VELOCITY],
            sources=sources,
        )
        for name, reference in exact.items():
            errors[name].append(
                weighted_l2_error(
                    solution.component(name), reference, mesh, AXISYMMETRIC, what=name
                )
            )
    return errors


# VER-18
def test_num07_weight_order_on_the_coupled_manufactured_solution() -> None:
    errors = {extra: _mms_errors(Measures(weight_extra_order=extra)) for extra in ORDERS}
    for name in errors[0]:
        rates = {extra: convergence_rates(errors[extra][name], MESH_SIZES_NM) for extra in ORDERS}
        logger.info(
            "NUM-07 MMS %s: maxh %s nm; L2 at 0 %s rates %s; at +1 %s rates %s; ratio %s",
            name,
            MESH_SIZES_NM,
            [f"{e:.4e}" for e in errors[0][name]],
            [f"{r:.3f}" for r in rates[0]],
            [f"{e:.4e}" for e in errors[1][name]],
            [f"{r:.3f}" for r in rates[1]],
            [f"{b / a:.4f}" for a, b in zip(errors[0][name], errors[1][name], strict=True)],
        )
    quadratic = [POTENTIAL, VELOCITY] + [f"c_{species}" for species in _model().species]
    for name in quadratic:
        assert min(convergence_rates(errors[0][name], MESH_SIZES_NM)) > 2.8, name
    assert min(convergence_rates(errors[0][PRESSURE], MESH_SIZES_NM)) > 1.8


@contextlib.contextmanager
def estimated_order() -> Iterator[None]:
    assert AXISYMMETRIC.weight_extra_order == ORDERS[1], "the second solve takes the default"
    estimated = replace(AXISYMMETRIC, weight_extra_order=ORDERS[0])
    with pytest.MonkeyPatch.context() as patched:
        for name in STAGE_MODULES:
            module = importlib.import_module(name)
            assert module.AXISYMMETRIC is AXISYMMETRIC, f"{name} no longer binds AXISYMMETRIC"
            patched.setattr(module, "AXISYMMETRIC", estimated)
        yield


def _inner_wall_nm() -> tuple[np.ndarray, np.ndarray]:
    profile = np.asarray(load_profile("clya_reference_profile").vertices, dtype=float)
    z_samples = np.linspace(PORE_Z_NM[0], PORE_Z_NM[1], 2_841)
    # The crossing rule is half-open, so the polygon's top plane is sampled just inside it.
    planes = np.minimum(z_samples, PORE_Z_NM[1] - 1e-9)
    return z_samples, innermost_crossings([profile], planes)


def _pore_indicator(mesh: ngs.Mesh) -> ngs.GridFunction:
    z_wall, r_wall = _inner_wall_nm()
    space = ngs.L2(mesh, order=0)
    indicator = ngs.GridFunction(space)
    values = indicator.vec.FV().NumPy()
    for element in mesh.Elements(ngs.VOL):
        if element.mat != "electrolyte":
            continue
        points = np.array([mesh[v].point for v in element.vertices])
        r, z = points.mean(axis=0)
        if PORE_Z_NM[0] <= z <= PORE_Z_NM[1]:
            wall = np.interp(z, z_wall, r_wall, left=np.nan, right=np.nan)
            if math.isfinite(wall) and r < wall:
                values[space.GetDofNrs(element)[0]] = 1.0
    return indicator


# VAL-17
def _in_pore(solution: ModelSolution, scales: Scales) -> dict[str, float]:
    mesh = solution.space.mesh
    inside = _pore_indicator(mesh)
    weight = inside * ngs.x
    order = 6

    def integral(integrand: ngs.CoefficientFunction) -> float:
        return float(ngs.Integrate(integrand * weight, mesh, order=order))

    volume = integral(ngs.CoefficientFunction(1.0))
    averages: dict[str, float] = {"pore_volume_nm3": 2.0 * math.pi * volume}
    charge = ngs.CoefficientFunction(0.0)
    for ion in solution.model.electrolyte.species:  # type: ignore[attr-defined]
        c = solution.concentration(ion.name)
        averages[f"c_{ion.name}_M"] = integral(c) / volume * scales.concentration_M
        charge = charge + ion.valence * c
    surface = ngs.IfPos(SURFACE_LAYER_NM - solution.wall_distance_nm, 1.0, 0.0)
    # e per nm^3 of dimensionless charge density: c0 [mol/m^3] N_A 1e-27 m^3/nm^3.
    to_e = scales.concentration_mol_m3 * AVOGADRO * 1e-27 * 2.0 * math.pi
    averages["mobile_charge_e"] = integral(charge) * to_e
    averages["mobile_charge_surface_e"] = integral(charge * surface) * to_e
    averages["mobile_charge_bulk_e"] = integral(charge * (1.0 - surface)) * to_e
    averages["phi_mean_V"] = integral(solution.potential) / volume * scales.potential_V
    return averages


def _numbers(quantities: Mapping[str, object], prefix: str = "") -> dict[str, float]:
    flat: dict[str, float] = {}
    for key, value in quantities.items():
        name = f"{prefix}{key}"
        if isinstance(value, Mapping):
            flat.update(_numbers(value, f"{name}."))
        elif (
            isinstance(value, int | float)
            and not isinstance(value, bool)
            and math.isfinite(float(value))
        ):
            flat[name] = float(value)
    return flat


def _coarse_reference_mesh(out: Path) -> Path:
    sizes = SIZES.scaled(MESH_SCALE)
    shape = ReferenceGeometry.from_fixture().shape(wall_h_nm=MESH_SCALE * WALL_MAXH_NM, sizes=sizes)
    write_gated_msh(mesh_shape(shape, sizes), out)
    return out


def _solve_example_05(root: Path, mesh: Path) -> tuple[dict[str, float], dict[str, float], Path]:
    example = copy_example(
        REPOSITORY / "examples" / "05-clya-reference", root, repository=REPOSITORY
    )
    shutil.copyfile(mesh, example / mesh.name)
    store = Store(example / "store")
    with contextlib.chdir(example):
        result = Session(store).run(Case.load(Path(CASE_NAME)))
        run = reopen(result.directory, store=store)
        return _numbers(result.quantities), _in_pore(run.solution, run.scales), example


def _restored(example: Path, extra: int) -> ModelSolution:
    run = next(path.parent for path in (example / "store").rglob("run.json"))
    held = solve_state.AXISYMMETRIC
    solve_state.AXISYMMETRIC = replace(AXISYMMETRIC, weight_extra_order=extra)
    try:
        with contextlib.chdir(example):
            return reopen(run, store=Store(example / "store")).solution
    finally:
        solve_state.AXISYMMETRIC = held


def _cross_residuals(examples: Mapping[int, Path]) -> dict[tuple[int, int], float]:
    states = {k: _restored(examples[k], 0).state.vec.FV().NumPy().copy() for k in ORDERS}
    norms: dict[tuple[int, int], float] = {}
    for form_extra in ORDERS:
        solution = _restored(examples[0], form_extra)
        free = np.array(list(solution.space.FreeDofs()), dtype=bool)
        vector = solution.state.vec
        out = vector.CreateVector()
        for state_extra in ORDERS:
            vector.FV().NumPy()[:] = states[state_extra]
            solution.residual.Apply(vector, out)
            norms[(form_extra, state_extra)] = float(np.linalg.norm(out.FV().NumPy()[free]))
    relative = np.linalg.norm(states[1] - states[0]) / np.linalg.norm(states[0])
    logger.info(
        "NUM-07 example 05: states differ by %.3e relative; |R| form 0 on 0 %.3e, on 1 %.3e; "
        "form +1 on 0 %.3e, on 1 %.3e",
        relative,
        norms[(0, 0)],
        norms[(0, 1)],
        norms[(1, 0)],
        norms[(1, 1)],
    )
    return norms


def test_num07_weight_order_on_example_05(tmp_path: Path) -> None:
    mesh = _coarse_reference_mesh(tmp_path / "clya-reference.msh")
    results: dict[int, tuple[dict[str, float], dict[str, float]]] = {}
    examples: dict[int, Path] = {}
    for extra in ORDERS:
        root = tmp_path / f"extra-{extra}"
        root.mkdir()
        with estimated_order() if extra == ORDERS[0] else contextlib.nullcontext():
            quantities, in_pore, examples[extra] = _solve_example_05(root, mesh)
        results[extra] = (quantities, in_pore)
    base_q, base_p = results[0]
    raised_q, raised_p = results[1]
    norms = _cross_residuals(examples)
    record = tmp_path / "num07-example-05.json"
    record.write_text(
        json.dumps(
            {
                **{str(k): v for k, v in results.items()},
                "residuals": {f"form {f} on state {k}": n for (f, k), n in norms.items()},
            },
            indent=1,
        ),
        "utf-8",
    )
    logger.info("NUM-07 example 05: every number is in %s", record)
    for label, base, raised in (("quantity", base_q, raised_q), ("in-pore", base_p, raised_p)):
        for key in sorted(base.keys() & raised.keys()):
            a, b = base[key], raised[key]
            relative = (b - a) / abs(a) if a else math.nan
            logger.info(
                "NUM-07 example 05 %s %s: at 0 %.6e, at +1 %.6e, change %.3e (relative %.3e)",
                label,
                key,
                a,
                b,
                b - a,
                relative,
            )
    assert base_q["route_agreement.relative_difference"] < ROUTE_AGREEMENT_TOLERANCE
    for extra in ORDERS:
        other = 1 - extra
        assert norms[(extra, extra)] < 1e-3 * norms[(extra, other)], norms
