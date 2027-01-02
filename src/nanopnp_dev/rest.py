"""The water at rest: each candidate repair of the false flow at 0 mV, solved and judged."""

from __future__ import annotations

import argparse
import contextlib
import importlib
import json
import logging
import math
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from nanopnp.api.case import Case
from nanopnp.api.results import RunData
from nanopnp.api.session import Session
from nanopnp.charge.protonation import export_pqr
from nanopnp.core.constants import GAS_CONSTANT, REFERENCE_TEMPERATURE_K
from nanopnp.core.errors import listed
from nanopnp.core.typing import Expression
from nanopnp.geometry.pore import IdealisedRegionRecord
from nanopnp.geometry.profile import (
    PIPELINE_SOURCE,
    PROFILE_SCHEMA,
    PoreProfile,
    ProfileProvenance,
    load_profile,
    min_feature_size,
    min_vertex_spacing,
    profile_digest,
    signed_area,
    write_profile,
)
from nanopnp.geometry.shapes import MOUTH, edge_faces, name_by_faces
from nanopnp.io.case import Pore, dump_case, validate_mapping
from nanopnp.io.store import Store
from nanopnp.io.unknowns import LOG_VARIABLES
from nanopnp.mesh.idealised import IDEALISED_OPTIMISATION_STEPS, generate_idealised, write_gated_msh
from nanopnp.mesh.sizing import GRADING, WALL_CEILING_NM, size_wall
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics import coupled_model, registry
from nanopnp.physics.coupled import BODY_FORCE
from nanopnp.physics.kernel import Context, KernelTerm, Side
from nanopnp.physics.terms import Term
from nanopnp.pipeline.checks import PROTONATION_KEYS
from nanopnp.post import export
from nanopnp.validation.explainers import pinned
from nanopnp_dev.costs import CostStudyError, environment_record, peak_rss_mb, run_child

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import Mesh, Shape
    from nanopnp.io.case import FieldValue
    from nanopnp.pipeline.run import RunResult
    from nanopnp.post.fields import SolutionFields

__all__ = [
    "BIASES_V",
    "CANDIDATES",
    "FALL",
    "FLOW_MARK",
    "MEASURE_MODULES",
    "PORES",
    "RECORD_PATH",
    "RECORD_SCHEMA",
    "SPEED_MARK",
    "Candidate",
    "PoreMesh",
    "Record",
    "Row",
    "Verdict",
    "case_of",
    "discretisation",
    "judge",
    "main",
    "osmotic_pressure_Pa",
    "pore_meshes",
    "solve_row",
    "trans_pressure_Pa",
]

logger = logging.getLogger(__name__)

RECORD_SCHEMA = "nanopnp/water-at-rest/v0.10"
RECORD_PATH = Path("docs/project/water-at-rest.json")

CLASSICAL = "pnp-ns"

FULL = "epnp-ns"

BIASES_V: tuple[float, float] = (0.0, 0.01)

SPEED_MARK = 1e-2
FLOW_MARK = 1e-3
FALL = 4.0
SETTLED = 1e-6
"""The limits of the water at rest, set before any solve: the fastest water and the flow rate over
their values at +10 mV, the fall from the coarsest mesh to the finest, and the ratio below which a
flow need not fall any further. The control must stand below the last."""

TRANS_PRESSURE_MARK = 1e-2
"""The mean pressure on the trans boundary over the osmotic pressure between the reservoirs."""

MEASURE_MODULES: tuple[str, ...] = (
    "nanopnp.solve.stage",
    "nanopnp.solve.state",
    "nanopnp.solve.continuation",
    "nanopnp.post.stage",
    "nanopnp.charge.stage.resolved",
    "nanopnp.charge.stage.stage",
)
"""Every module that binds the shared axisymmetric measure a case is solved with."""

PORES: tuple[str, ...] = ("cylinder", "unequal", "clya")

CYLINDER = {"radius_nm": 2.0, "membrane_nm": 6.0, "reservoir_nm": 10.0}
CYLINDER_MAXH_NM = 4.0
CYLINDER_WALL_NM = 0.2
REFINEMENTS = 2
CIS_CONCENTRATION_M = 0.1
TRANS_CONCENTRATION_M = 0.3
RIM_NM = 0.5
OUTLINE_ROUNDING_NM = 0.3

_CYLINDER_CASE = Path("examples/03-iv-sweep/charged.case.yaml")
_CLYA_CASE = Path("docs/explainers/clya.case.yaml")
_CLYA_STRUCTURE = "2wcd-prepared.pdb"
_CORRECTIONS = ("diffusivity", "mobility", "viscosity", "permittivity", "density", "steric")
_MODULE = "nanopnp_dev.rest"


def _repository() -> Path:
    return Path(__file__).resolve().parents[2]


def _osmotic_force(context: Context, side: Side) -> Expression:
    del context
    gradients = list(side.variables.gradients.values())
    total = gradients[0]
    for gradient in gradients[1:]:
        total = total + gradient
    return -side.coefficients.screening * total


_CONTROL = "rest-control"

_VARIANTS: dict[str, KernelTerm] = {
    _CONTROL: KernelTerm(
        "Osmotic gradient",
        "PHY-08",
        Term("Osmotic gradient", "PHY-08", r"- \nabla \Pi", joins=BODY_FORCE),
        force=_osmotic_force,
        verified_by="VER-138",
    ),
}
"""The variant of the classical model that the trial solves, by the term it adds."""


def _registered(model: str) -> None:
    if model in _VARIANTS and registry.MODELS.find(model) is None:
        builder, declared = registry.coupled_variant(model, CLASSICAL, (_VARIANTS[model],))
        registry.register_variant(model, CLASSICAL, builder, declared)


@dataclass(frozen=True)
class Candidate:
    """One way to solve the water at rest.

    Parameters
    ----------
    order
        The extra quadrature order of every form; None leaves the program's own.
    model
        The physics model the case names.
    edits
        What the case sets besides, by dotted path.
    split
        Whether the solved pressure leaves out the ions' osmotic part; None leaves the program's
        own.
    rounded
        Whether the pore's rims are rounded.
    biases_V
        The biases it is solved at.
    """

    order: int | None
    model: str = CLASSICAL
    edits: Mapping[str, FieldValue] = field(default_factory=dict)
    split: bool | None = False
    rounded: bool = False
    biases_V: tuple[float, ...] = BIASES_V


_PRIMITIVE: Mapping[str, FieldValue] = {LOG_VARIABLES: False}
"""What each candidate that solves for the concentrations states, whatever the default is."""

CANDIDATES: dict[str, Candidate] = {
    "today": Candidate(0, edits=_PRIMITIVE),
    "baseline": Candidate(1, edits=_PRIMITIVE),
    "rounded": Candidate(1, edits=_PRIMITIVE, rounded=True),
    "split": Candidate(1, edits=_PRIMITIVE, split=True),
    "split-log": Candidate(1, split=True, edits={LOG_VARIABLES: True}),
    "split-third": Candidate(
        1, split=True, edits={**_PRIMITIVE, "numerics.elements": {"phi": "P3", "c": "P3"}}
    ),
    "cubic": Candidate(1, edits={**_PRIMITIVE, "numerics.elements": {"u": "P3", "p": "P2"}}),
    "control": Candidate(1, model=_CONTROL, edits={LOG_VARIABLES: True}),
    "full": Candidate(1, model=FULL, edits=_PRIMITIVE, biases_V=(0.0,)),
    "shipped": Candidate(None, split=None),
}
"""The candidates by name; the baseline stands before each that is compared with it."""


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", populate_by_name=True)


class Row(_Frozen):
    """What one solve gave.

    Parameters
    ----------
    speed_m_s, r_nm, z_nm
        The fastest water at a node of the fluid, and that node.
    trans_pressure_Pa
        The mean physical pressure on the trans boundary, between unequal reservoirs.
    velocity_change_m_s
        The largest difference from the baseline's velocity at a node of the baseline's, on the same
        mesh and bias.
    peak_mb
        The peak resident memory of the process, the mesh's reading included.
    """

    pore: str
    candidate: str
    triangles: int
    wall_h_nm: float
    bias_V: float
    speed_m_s: float
    r_nm: float
    z_nm: float
    flow_m3_s: float
    iterations: int
    seconds: float
    peak_mb: float
    commit: str
    trans_pressure_Pa: float | None = None
    velocity_change_m_s: float | None = None


class Verdict(_Frozen):
    """How one candidate stands on one pore against the limits, on its finest mesh.

    Parameters
    ----------
    numbers
        Each judged number by name.
    missed
        The names of the numbers past their limit, or absent.
    """

    pore: str
    candidate: str
    numbers: dict[str, float]
    missed: tuple[str, ...]

    @property
    def meets(self) -> bool:
        """Whether every number is within its limit."""
        return not self.missed


class Record(_Frozen):
    """The trial's rows, the solves that failed and the verdicts on them."""

    schema_: str = Field(default=RECORD_SCHEMA, alias="schema")
    environment: dict[str, object] = {}
    stabilisation: str = "none"
    rows: tuple[Row, ...] = ()
    failures: dict[str, str] = {}
    verdicts: tuple[Verdict, ...] = ()

    def with_row(self, row: Row) -> Record:
        """Return the record with ``row`` in place of an earlier one of the same solve."""
        kept = [each for each in self.rows if _solve_of(each) != _solve_of(row)]
        rows = (*kept, row)
        failures = {name: why for name, why in self.failures.items() if name != _name(row)}
        return self.model_copy(
            update={"rows": rows, "failures": failures, "verdicts": tuple(judge(rows))}
        )


def _solve_of(row: Row) -> tuple[str, str, int, float]:
    return row.pore, row.candidate, row.triangles, row.bias_V


def _label(pore: str, candidate: str, triangles: int, bias_V: float) -> str:
    return f"{pore}-{candidate}-{triangles}-{1e3 * bias_V:g}mV"


def _name(row: Row) -> str:
    return _label(*_solve_of(row))


@dataclass(frozen=True)
class PoreMesh:
    """A pore's mesh on disk, with the atoms its charge is taken from where it has some.

    Parameters
    ----------
    wall_h_nm
        The size of the elements at the wall.
    """

    path: Path
    triangles: int
    wall_h_nm: float
    pqr: Path | None = None


def _rounded_cylinder(rim_nm: float) -> Shape:
    # Each rim is an arc that belongs to the reservoir beside it: a seam at the membrane's plane
    # would meet the arc at its tangent, and the lumen would end in a cusp that no mesh fills. Each
    # face is drawn anticlockwise, because netgen meshes no other.
    import netgen.occ as occ

    radius, outer = CYLINDER["radius_nm"], CYLINDER["reservoir_nm"]
    half = 0.5 * CYLINDER["membrane_nm"]
    low = half - rim_nm
    lumen = occ.WorkPlane().MoveTo(0, -low).Rectangle(radius, 2 * low).Face()
    membrane = (
        occ.WorkPlane()
        .MoveTo(radius, low)
        .Direction(0, -1)
        .Line(2 * low)
        .Arc(rim_nm, 90)
        .LineTo(outer, -half)
        .LineTo(outer, half)
        .LineTo(radius + rim_nm, half)
        .Direction(-1, 0)
        .Arc(rim_nm, 90)
        .Close()
        .Face()
    )
    cis = (
        occ.WorkPlane()
        .MoveTo(0, low)
        .LineTo(radius, low)
        .Direction(0, 1)
        .Arc(rim_nm, -90)
        .LineTo(outer, half)
        .Direction(0, 1)
        .Arc(outer, 90)
        .Close()
        .Face()
    )
    trans = (
        occ.WorkPlane()
        .MoveTo(0, -half - outer)
        .Direction(1, 0)
        .Arc(outer, 90)
        .LineTo(radius + rim_nm, -half)
        .Direction(-1, 0)
        .Arc(rim_nm, -90)
        .LineTo(0, -low)
        .Close()
        .Face()
    )
    for face, name in (
        (lumen, "electrolyte"),
        (membrane, "membrane"),
        (cis, "cis"),
        (trans, "trans"),
    ):
        face.name = name
    glued = occ.Glue([lumen, membrane, cis, trans])
    for edge, faces, (r_nm, z_nm) in edge_faces(glued):
        named = name_by_faces(faces, (r_nm, z_nm))
        rim = named == "membrane" and r_nm < radius + rim_nm
        edge.name = "wall" if rim else named or MOUTH
    return glued


def _cylinder_mesh(*, rounded: bool) -> Mesh:
    if not rounded:
        record = IdealisedRegionRecord(
            pore=Pore(shape="cylinder", radius_nm=CYLINDER["radius_nm"]),
            membrane_thickness_nm=CYLINDER["membrane_nm"],
            reservoir_radius_nm=CYLINDER["reservoir_nm"],
        )
        return generate_idealised(record, maxh_nm=CYLINDER_MAXH_NM, wall_h_nm=CYLINDER_WALL_NM)
    import netgen.occ as occ
    import ngsolve as ngs

    shape = _rounded_cylinder(RIM_NM)
    size_wall(shape, CYLINDER_WALL_NM)
    return ngs.Mesh(
        occ.OCCGeometry(shape, dim=2).GenerateMesh(
            maxh=CYLINDER_MAXH_NM, grading=GRADING, optsteps2d=IDEALISED_OPTIMISATION_STEPS
        )
    )


def _cylinder_meshes(folder: Path, *, rounded: bool) -> list[PoreMesh]:
    import ngsolve as ngs

    mesh = _cylinder_mesh(rounded=rounded)
    found = []
    for level in range(REFINEMENTS + 1):
        if level:
            mesh.ngmesh.Refine()
            mesh = ngs.Mesh(mesh.ngmesh)
        path = folder / f"cylinder{'-rounded' if rounded else ''}-{level}.msh"
        data, _quality, _groups = write_gated_msh(mesh, path)
        found.append(PoreMesh(path, len(data.triangles), CYLINDER_WALL_NM / 2**level))
    return found


def _prepared_clya(folder: Path) -> Case:  # pragma: no cover - runs the script of example 06
    repository = _repository()
    if not (folder / _CLYA_STRUCTURE).is_file():
        script = repository / "examples" / "06-pdb-to-mesh" / "prepare.py"
        source = repository / "tests" / "data" / "structures" / "2wcd.pdb.gz"
        subprocess.run(
            [sys.executable, str(script), str(source), _CLYA_STRUCTURE],
            cwd=folder,
            check=True,
            capture_output=True,
        )
    base = folder / _CLYA_CASE.name
    shutil.copyfile(repository / _CLYA_CASE, base)
    return Case.load(base).with_({"numerics.mesh": {"size_scale": 1.0, "wall_h_nm": "auto"}})


def _rounded_profile(source: Path, out: Path, spacing_nm: float) -> Path:
    import numpy as np
    from shapely.geometry import Polygon

    # The documentation's build imports this module without the geometry extra, which these need.
    from nanopnp.geometry.contour import close_and_open, enforce_spacing

    outline = load_profile(source)
    body, _measured = close_and_open(Polygon(outline.vertices), OUTLINE_ROUNDING_NM)
    loop, _removed = enforce_spacing(np.asarray(body.exterior.coords)[:-1], spacing_nm)
    profile = PoreProfile(
        schema=PROFILE_SCHEMA,
        name=f"{outline.name}-rounded",
        provenance=ProfileProvenance(
            source=PIPELINE_SOURCE,
            citation=f"{outline.name}, closed and opened by {OUTLINE_ROUNDING_NM:g} nm",
            sha256=profile_digest(outline),
            vertex_count=len(loop),
            min_vertex_spacing_nm=min_vertex_spacing(loop),
            min_feature_size_nm=min_feature_size(loop),
            signed_area_nm2=signed_area(loop),
        ),
        vertices=[(float(r), float(z)) for r, z in loop],
    )
    return write_profile(profile, out)


def _with_profile(base: Case, profile: Path, pqr: Path) -> Case:
    # The profile replaces the stages that draw it, so the case keeps none of their keys.
    body = base.model_dump(by_alias=True, mode="json", exclude_unset=True)
    del body["structure"]
    for key in ("density", "contour"):
        body["geometry"].pop(key, None)
    for key in PROTONATION_KEYS:
        body.get("charge", {}).pop(key, None)
    if not body.get("charge"):
        body.pop("charge", None)
    body["inputs"] = {"profile": {"path": str(profile)}, "pqr": {"path": str(pqr), "format": "pqr"}}
    return Case.load(dump_case(validate_mapping(body, "<rounded>"), profile.with_suffix(".case")))


def _clya_meshes(  # pragma: no cover - builds ClyA's mesh from its structure
    folder: Path, *, rounded: bool
) -> list[PoreMesh]:
    session = Session(Store(folder / "store"))
    case = _prepared_clya(folder)
    pqr = folder / "clya.pqr"
    if not pqr.is_file():
        atoms = session.run(case, upto="protonation").artefacts["protonation"]
        export_pqr(Path(next(iter(atoms.payload.values()))), pqr)
    if rounded:
        assert case.geometry is not None
        drawn = session.run(case, upto="contour").artefacts["contour"]
        profile = _rounded_profile(
            Path(drawn.payload["profile"]),
            folder / "clya-rounded.yaml",
            case.geometry.density.grid_spacing_nm,
        )
        case = _with_profile(case, profile, pqr)
    built = session.run(case, upto="mesh").artefacts["mesh"]
    path = folder / f"clya{'-rounded' if rounded else ''}.msh"
    shutil.copyfile(Path(built.payload["mesh"]), path)
    return [PoreMesh(path, int(built.summary["elements"]), WALL_CEILING_NM, pqr)]


def pore_meshes(pore: str, folder: Path, *, rounded: bool = False) -> list[PoreMesh]:
    """Write a pore's meshes into ``folder``, the coarsest first; ClyA has one."""
    folder.mkdir(parents=True, exist_ok=True)
    if pore == "clya":
        return _clya_meshes(folder, rounded=rounded)
    return _cylinder_meshes(folder, rounded=rounded)


def case_of(pore: str, candidate: str, mesh: PoreMesh, bias_V: float, folder: Path) -> Case:
    """Write the case of one solve into ``folder`` and return it as read back."""
    repository = _repository()
    chosen = CANDIDATES[candidate]
    _registered(chosen.model)
    base = Case.load(repository / (_CLYA_CASE if pore == "clya" else _CYLINDER_CASE))
    edits: dict[str, FieldValue] = {
        "name": f"rest-{pore}-{candidate}",
        "physics.model": chosen.model,
        "boundary_conditions.bias_V": bias_V,
        "numerics.continuation": "none",
        "numerics.stabilisation": "none",
        "numerics.nonlinear.rtol": 1.0e-9,
        "outputs": ["current", "eof_rate"],
        **chosen.edits,
    }
    if candidate != "full":
        edits |= {f"electrolyte.corrections.{name}": {"model": "none"} for name in _CORRECTIONS}
    if pore == "unequal":
        edits["electrolyte.concentration_M"] = CIS_CONCENTRATION_M
        edits["electrolyte.trans_concentration_M"] = TRANS_CONCENTRATION_M
    document = base.with_(edits).model_dump(by_alias=True, mode="json", exclude_unset=True)
    if LOG_VARIABLES not in chosen.edits:
        # The program's own unknown, whatever the pore's case states for its pages.
        document["numerics"].pop(LOG_VARIABLES.rpartition(".")[2], None)
    if pore == "cylinder":
        charge = document["inputs"]["charge"]
        charge["path"] = str((repository / _CYLINDER_CASE).parent / charge["path"])
    else:
        document.pop("inputs", None)
    held = pinned(validate_mapping(document, f"<{pore}>"), mesh.path.resolve(), mesh.pqr)
    return Case.load(dump_case(held, folder / f"{pore}-{candidate}.case.yaml"))


@contextlib.contextmanager
def discretisation(order: int | None, split: bool | None) -> Iterator[None]:
    """Solve what is inside with ``order`` extra quadrature orders and its pressure split or whole.

    None leaves the program's own.

    Raises
    ------
    CostStudyError
        A module no longer binds the shared measure, so the order would not reach its forms.
    """
    modules = [importlib.import_module(name) for name in MEASURE_MODULES]
    lost = [module.__name__ for module in modules if module.AXISYMMETRIC is not AXISYMMETRIC]
    if lost:
        raise CostStudyError(f"The shared axisymmetric measure is not bound by {listed(lost)}.")
    stated = AXISYMMETRIC if order is None else replace(AXISYMMETRIC, weight_extra_order=order)
    shipped = coupled_model.SPLIT_PRESSURE
    try:
        for module in modules:
            module.AXISYMMETRIC = stated  # type: ignore[attr-defined]
        coupled_model.SPLIT_PRESSURE = shipped if split is None else split
        yield
    finally:
        for module in modules:
            module.AXISYMMETRIC = AXISYMMETRIC  # type: ignore[attr-defined]
        coupled_model.SPLIT_PRESSURE = shipped


def osmotic_pressure_Pa(fields: SolutionFields, temperature_K: float) -> np.ndarray:
    """Return ``R T sum_i (c_i - c_0)`` at every node of the fluid, ``c_0`` being the cis bulk."""
    import numpy as np

    held = fields.fluid[2]
    total = np.zeros(len(fields.fluid[0]))
    for name, bulk in fields.bulk_mol_m3.items():
        total = total + held[name] - bulk
    return GAS_CONSTANT * temperature_K * total


def trans_pressure_Pa(fields: SolutionFields, pressure_Pa: np.ndarray) -> float:
    """Return the mean of a pressure over the trans reservoir's boundary, of an idealised pore."""
    import numpy as np

    points, cells, _values = fields.fluid
    r, z = 1e9 * points[:, 0], 1e9 * points[:, 1]
    half, radius = 0.5 * CYLINDER["membrane_nm"], CYLINDER["reservoir_nm"]
    outer = (np.abs(np.hypot(r, z + half) - radius) < 1e-6 * radius) & (z < -half + 1e-9)
    ends = np.concatenate([cells[:, [0, 1]], cells[:, [1, 2]], cells[:, [2, 0]]])
    kept = ends[outer[ends].all(axis=1)]
    if not len(kept):
        raise CostStudyError("The mesh has no edge on the trans reservoir's boundary.")
    first, second = kept.T
    length = np.hypot(r[second] - r[first], z[second] - z[first])
    # The solved pressure and r are linear along an edge. The ions' part is read at its ends too:
    # it is constant on the boundary, whose concentration is held.
    ends_sum = r[first] * pressure_Pa[first] + r[second] * pressure_Pa[second]
    middle = (r[first] + r[second]) * (pressure_Pa[first] + pressure_Pa[second])
    weight = length * (r[first] + r[second]) / 2.0
    return float(np.sum(length * (ends_sum + middle) / 6.0) / np.sum(weight))


def solve_row(
    pore: str, candidate: str, mesh: PoreMesh, bias_V: float, store: Path
) -> tuple[RunResult, Row]:
    """Solve one row in a store that no other row has used.

    Raises
    ------
    CostStudyError
        The store already held the solve, so its state may be another candidate's.
    """
    import numpy as np

    chosen = CANDIDATES[candidate]
    store.mkdir(parents=True, exist_ok=True)
    case = case_of(pore, candidate, mesh, bias_V, store)
    with discretisation(chosen.order, chosen.split):
        result = Session(Store(store / "store")).run(case)
        solve = next(stage for stage in result.stages if stage.name == "solve")
        if solve.cached:
            raise CostStudyError(
                f"The store {store} already held the solve of {candidate}. Another candidate "
                "can have the same key. Give each row a store of its own."
            )
        peak_mb = peak_rss_mb()
        # The process keeps the last restores by the solve's key, which two candidates can share.
        export._RESTORED_FIELDS.clear()
        fields = RunData.open(result.directory).fields(write=True)
    if fields is None:
        raise CostStudyError(f"The run {result.directory} has no fields.")
    points, _cells, values = fields.fluid
    speed = np.hypot(*values["u_m_s"].T)
    fastest = int(np.argmax(speed))
    mean = None
    if pore == "unequal":
        mean = trans_pressure_Pa(fields, values["p_Pa"])
    row = Row(
        pore=pore,
        candidate=candidate,
        triangles=mesh.triangles,
        wall_h_nm=mesh.wall_h_nm,
        bias_V=bias_V,
        speed_m_s=float(speed[fastest]),
        r_nm=1e9 * float(points[fastest, 0]),
        z_nm=1e9 * float(points[fastest, 1]),
        flow_m3_s=float(result.quantities["eof_m3_s"]),
        iterations=int(result.artefacts["solve"].summary["iterations"]),
        seconds=solve.seconds,
        peak_mb=peak_mb,
        commit=str(environment_record(_repository())["commit"]),
        trans_pressure_Pa=mean,
    )
    return result, row


def _ratio(value: float, against: float) -> float:
    return abs(value) / abs(against) if against else math.inf


def _at_rest(rows: Sequence[Row], pore: str, candidate: str) -> Verdict | None:
    held = {(row.triangles, row.bias_V): row for row in rows}
    sizes = sorted({row.triangles for row in rows})
    rest, driven = (held.get((sizes[-1], bias)) for bias in BIASES_V)
    if rest is None or driven is None:
        return None
    speed = _ratio(rest.speed_m_s, driven.speed_m_s)
    flow = _ratio(rest.flow_m3_s, driven.flow_m3_s)
    marks = (SETTLED, SETTLED) if candidate == "control" else (SPEED_MARK, FLOW_MARK)
    numbers = {"speed": speed, "flow": flow}
    missed = [name for name, mark in zip(numbers, marks, strict=True) if not numbers[name] <= mark]
    coarse = held.get((sizes[0], 0.0))
    if pore == "cylinder" and candidate != "control":
        for name, attribute in (("speed", "speed_m_s"), ("flow", "flow_m3_s")):
            if len(sizes) <= REFINEMENTS or coarse is None:
                missed.append(f"{name} fall")
                continue
            fall = _ratio(getattr(coarse, attribute), getattr(rest, attribute))
            numbers[f"{name} fall"] = fall
            if fall < FALL and numbers[name] >= SETTLED:
                missed.append(f"{name} fall")
    return Verdict(pore=pore, candidate=candidate, numbers=numbers, missed=tuple(missed))


def _unequal(rows: Sequence[Row], candidate: str) -> Verdict | None:
    # Against the charged pore at +10 mV, solved as the same candidate on the same mesh.
    def found(pore: str, name: str, bias_V: float) -> Row | None:
        same = [r for r in rows if (r.pore, r.candidate, r.bias_V) == (pore, name, bias_V)]
        return max(same, key=lambda row: row.triangles, default=None)

    own, whole = found("unequal", candidate, 0.0), found("unequal", "baseline", 0.0)
    driven = found("cylinder", candidate, BIASES_V[1])
    if own is None or whole is None or driven is None:
        return None
    if len({own.triangles, whole.triangles, driven.triangles}) > 1:
        return None
    if own.velocity_change_m_s is None or own.trans_pressure_Pa is None:
        return None
    # Two monovalent ions, each at its reservoir's concentration, given in mol/L.
    step_mol_m3 = 2.0 * 1e3 * (TRANS_CONCENTRATION_M - CIS_CONCENTRATION_M)
    osmotic = GAS_CONSTANT * REFERENCE_TEMPERATURE_K * step_mol_m3
    numbers = {
        "speed change": _ratio(own.velocity_change_m_s, driven.speed_m_s),
        "flow change": _ratio(own.flow_m3_s - whole.flow_m3_s, driven.flow_m3_s),
        "trans pressure": _ratio(own.trans_pressure_Pa, osmotic),
    }
    marks = (SPEED_MARK, FLOW_MARK, TRANS_PRESSURE_MARK)
    missed = tuple(n for n, mark in zip(numbers, marks, strict=True) if not numbers[n] <= mark)
    return Verdict(pore="unequal", candidate=candidate, numbers=numbers, missed=missed)


def judge(rows: Sequence[Row]) -> list[Verdict]:
    """Judge each candidate that has the rows a verdict needs, in the order they were solved."""
    found: list[Verdict | None] = []
    for pore, candidate in dict.fromkeys((row.pore, row.candidate) for row in rows):
        if pore == "unequal":
            if candidate != "baseline":
                found.append(_unequal(rows, candidate))
            continue
        own = [row for row in rows if (row.pore, row.candidate) == (pore, candidate)]
        found.append(_at_rest(own, pore, candidate))
    return [verdict for verdict in found if verdict is not None]


def _change_m_s(fields: SolutionFields, earlier: Path) -> float | None:
    # The baseline's nodes are not those of third-order ions, so the velocity is read at them.
    import numpy as np

    with np.load(earlier) as kept:
        located = fields.locate(*(1e9 * kept["points_m"]).T)
        radial, axial = (located.read("u_m_s", component) for component in (0, 1))
        change = np.hypot(radial - kept["u_m_s"][:, 0], axial - kept["u_m_s"][:, 1])
    return float(change.max()) if np.isfinite(change).all() else None


def _child(pore: str, candidate: str, bias_V: float, mesh: PoreMesh, velocity: Path) -> Row:
    # One row in this process, its velocities kept for the comparison with the baseline's.
    import numpy as np

    with tempfile.TemporaryDirectory(prefix="rest-") as folder:
        result, row = solve_row(pore, candidate, mesh, bias_V, Path(folder))
        fields = RunData.open(result.directory).fields()
    if fields is None:
        raise CostStudyError("The run lost its fields.")
    points, _cells, values = fields.fluid
    if candidate != "baseline":
        earlier = velocity.with_name(
            f"{_label(pore, 'baseline', mesh.triangles, bias_V)}{velocity.suffix}"
        )
        if earlier.is_file():
            row = row.model_copy(update={"velocity_change_m_s": _change_m_s(fields, earlier)})
    velocity.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(velocity, points_m=points, u_m_s=values["u_m_s"], p_Pa=values["p_Pa"])
    return row


def _read(out: Path) -> Record:
    if not out.is_file():
        return Record()
    return Record.model_validate_json(out.read_text(encoding="utf-8"))


def _write(record: Record, out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    text = record.model_dump_json(indent=1, by_alias=True, exclude_none=True)
    out.write_text(text + "\n", encoding="utf-8")


def _defaults(pore: str) -> list[str]:
    if pore == "unequal":
        return ["baseline", "split", "split-log", "split-third"]
    return [name for name in CANDIDATES if name != "shipped"]


def _measure(pore: str, candidates: Sequence[str], out: Path) -> int:
    record = _read(out).model_copy(update={"environment": environment_record(_repository())})
    failed = 0
    with tempfile.TemporaryDirectory(prefix="rest-meshes-") as folder:
        meshes: dict[bool, list[PoreMesh]] = {}
        for name in candidates:
            candidate = CANDIDATES[name]
            if candidate.rounded not in meshes:
                meshes[candidate.rounded] = pore_meshes(
                    pore, Path(folder), rounded=candidate.rounded
                )
            biases = (0.0,) if pore == "unequal" else candidate.biases_V
            for mesh in meshes[candidate.rounded]:
                for bias_V in biases:
                    label = _label(pore, name, mesh.triangles, bias_V)
                    velocity = out.with_suffix("") / f"{label}.npz"
                    held = json.dumps(
                        [str(mesh.path), mesh.triangles, mesh.wall_h_nm, str(mesh.pqr or "")]
                    )
                    arguments = ["_row", name, repr(bias_V), pore, held, str(velocity)]
                    try:
                        row = Row.model_validate(run_child(arguments, module=_MODULE))
                    except CostStudyError as error:
                        # One candidate that finds no solution is a result, not the trial's end.
                        failed += 1
                        logger.warning("%s failed: %s", label, error)
                        failures = {**record.failures, label: str(error).strip().splitlines()[-1]}
                        record = record.model_copy(update={"failures": failures})
                    else:
                        logger.info(
                            "%s: %.3e m/s at (%.2f, %.2f) nm, %.3e m^3/s, %d steps, %.0f s, "
                            "%.0f MB",
                            label,
                            row.speed_m_s,
                            row.r_nm,
                            row.z_nm,
                            row.flow_m3_s,
                            row.iterations,
                            row.seconds,
                            row.peak_mb,
                        )
                        record = record.with_row(row)
                    _write(record, out)
    for verdict in record.verdicts:
        numbers = ", ".join(f"{name} {value:.2e}" for name, value in verdict.numbers.items())
        missed = f"misses {listed(verdict.missed)}" if verdict.missed else "meets its limits"
        logger.info("%s, %s: %s (%s)", verdict.pore, verdict.candidate, missed, numbers)
    return 1 if failed else 0


def main(argv: Sequence[str] | None = None) -> int:
    """Solve a pore's candidates and add their rows to the record."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(prog=f"python -m {_MODULE}", description=__doc__)
    parser.add_argument("pore", choices=[*PORES, "_row"])
    parser.add_argument("rest", nargs="*", help=argparse.SUPPRESS)
    parser.add_argument("--candidates", nargs="+", choices=list(CANDIDATES), default=None)
    parser.add_argument("--out", type=Path, default=_repository() / RECORD_PATH)
    args = parser.parse_args(argv)
    if args.pore == "_row":
        name, bias, pore, held, velocity = args.rest
        path, triangles, wall_h_nm, pqr = json.loads(held)
        mesh = PoreMesh(Path(path), triangles, wall_h_nm, Path(pqr) if pqr else None)
        row = _child(pore, name, float(bias), mesh, Path(velocity))
        sys.stdout.write(row.model_dump_json() + "\n")
        return 0
    return _measure(args.pore, args.candidates or _defaults(args.pore), args.out.resolve())


if __name__ == "__main__":  # pragma: no cover - the module is run as a script
    sys.exit(main())
