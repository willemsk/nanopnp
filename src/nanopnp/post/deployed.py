"""A run's deployed charge or solid fraction, as its solve assembles it, and each element's mean."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Literal, TypeAlias

from nanopnp.charge.dielectric import SOLID_FRACTION
from nanopnp.charge.fields import CANONICAL_UNITS
from nanopnp.charge.stage import case_fields, read_fields
from nanopnp.core.errors import UnknownNameError
from nanopnp.mesh.ingest import deployed_mesh
from nanopnp.numerics.measures import AXISYMMETRIC, Measures
from nanopnp.post.export import FIXED_CHARGE_ATTRIBUTE

if TYPE_CHECKING:  # pragma: no cover - annotations only
    import numpy as np

    from nanopnp.core.typing import Expression, Mesh
    from nanopnp.io.artefact import Artefact
    from nanopnp.io.resolved import ResolvedCase

__all__ = [
    "ChargeQuantity",
    "DeployedCoefficient",
    "ElementMeans",
    "deployed_coefficient",
    "element_means",
]

ChargeQuantity: TypeAlias = Literal["charge", "chi"]


@dataclass(frozen=True)
class DeployedCoefficient:
    """A run's deployed charge or ``chi``, as the solve assembles it."""

    mesh: Mesh
    coefficient: Expression
    measures: Measures
    name: str
    units: str
    rule_order: int | None = None
    """The quadrature order the solve assembles the coefficient with; None for its measures'."""

    @property
    def order(self) -> int:
        """The quadrature order the coefficient is integrated at, as the solve does."""
        if self.rule_order is not None:
            return self.rule_order
        return self.measures.integration_order()


def deployed_coefficient(
    resolved: ResolvedCase,
    mesh_artefact: Artefact | None,
    charge_artefact: Artefact | None,
    quantity: ChargeQuantity,
) -> DeployedCoefficient:
    """Return the coefficient a case's solve reads for ``quantity``, on its deployed mesh.

    Raises UnknownNameError if the case carries no such coefficient, or if it reads its mesh or
    its stage-7 fields from an artefact that is None here.
    """
    mesh = deployed_mesh(resolved, mesh_artefact, solved=True).mesh
    order = int(resolved.model_options.get("order", AXISYMMETRIC.element_order))
    measures = AXISYMMETRIC.at_order(order)
    read = None
    if resolved.charge is not None or resolved.eps_r is not None:
        read = read_fields(resolved)
    fields = case_fields(resolved, read, charge_artefact, mesh, measures=measures)
    if quantity == "charge":
        charge = fields.source
        if charge is None:
            raise UnknownNameError(
                f"The case {resolved.name!r} carries no fixed charge. It neither deposits one in "
                "stage 7 nor supplies one through inputs.charge, so there is nothing to draw.",
                case_paths=("inputs.charge",),
            )
        assembled = charge.fixed_charge_C_m3()
        return DeployedCoefficient(
            mesh=mesh,
            coefficient=assembled.density,
            measures=measures,
            name=FIXED_CHARGE_ATTRIBUTE,
            units=CANONICAL_UNITS["volume_charge_density"],
            rule_order=assembled.rule_order,
        )
    if fields.eps_r is None:
        raise UnknownNameError(
            f"The case {resolved.name!r} has no solid fraction. Its permittivity is sharp, one "
            "value per material, so there is no chi to draw."
        )
    return DeployedCoefficient(
        mesh=mesh,
        coefficient=fields.eps_r.chi(),
        measures=measures,
        name=SOLID_FRACTION,
        units=CANONICAL_UNITS[SOLID_FRACTION],
    )


@dataclass(frozen=True)
class ElementMeans:
    """Each element's r-weighted mean of a deployed coefficient, with the mesh it is taken on.

    Parameters
    ----------
    vertices_nm
        The mesh's vertices, (n, 2), as (r, z).
    triangles
        Each element's three vertex indices, (m, 3).
    values
        Each element's mean, (m,).
    material
        Each element's index into ``materials``, (m,).
    """

    vertices_nm: np.ndarray
    triangles: np.ndarray
    values: np.ndarray
    material: np.ndarray
    materials: tuple[str, ...]
    name: str
    units: str

    @property
    def largest(self) -> float:
        """The largest size of the means; 0 where there is no element."""
        import numpy as np

        return float(np.abs(self.values).max()) if self.values.size else 0.0

    def write(self, path: Path) -> Path:
        """Write the means to ``path``, an ``.npz`` file, through a partial file beside it."""
        import numpy as np

        partial = path.with_suffix(".partial.npz")
        np.savez(
            partial,
            vertices_nm=self.vertices_nm,
            triangles=self.triangles,
            values=self.values,
            material=self.material,
            materials=np.array(self.materials),
            name=np.array(self.name),
            units=np.array(self.units),
        )
        partial.replace(path)
        return path

    @classmethod
    def read(cls, path: Path) -> ElementMeans:
        """Read the means :meth:`write` wrote."""
        import numpy as np

        with np.load(path) as held:
            return cls(
                vertices_nm=np.asarray(held["vertices_nm"], dtype=np.float64),
                triangles=np.asarray(held["triangles"], dtype=np.int64),
                values=np.asarray(held["values"], dtype=np.float64),
                material=np.asarray(held["material"], dtype=np.int64),
                materials=tuple(str(name) for name in held["materials"]),
                name=str(held["name"]),
                units=str(held["units"]),
            )


def element_means(deployed: DeployedCoefficient) -> ElementMeans:
    """Return each element's mean of ``deployed``, weighted by r, at the solve's quadrature order.

    Each mean times its element's volume of revolution then sums to the charge the solve
    assembles, Q_mesh.
    """
    import ngsolve as ngs
    import numpy as np

    mesh = deployed.mesh
    order = deployed.order
    # ``ngs.x`` is r: the measure's own weight, element by element.
    weighted = ngs.Integrate(deployed.coefficient * ngs.x, mesh, order=order, element_wise=True)
    measure = ngs.Integrate(ngs.x, mesh, order=order, element_wise=True)
    means = np.asarray(weighted.NumPy(), dtype=np.float64) / np.asarray(
        measure.NumPy(), dtype=np.float64
    )
    vertices = np.array([vertex.point for vertex in mesh.vertices], dtype=np.float64)
    elements = list(mesh.Elements(ngs.VOL))
    triangles = np.array([[v.nr for v in element.vertices] for element in elements], np.int64)
    material = np.array([element.index for element in elements], dtype=np.int64)
    return ElementMeans(
        vertices_nm=vertices,
        triangles=triangles,
        values=means,
        material=material,
        materials=tuple(str(name) for name in mesh.GetMaterials()),
        name=deployed.name,
        units=deployed.units,
    )
