"""The data of a 3D picture of a solved field or a deployed coefficient, for the renderer."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import UnknownNameError
from nanopnp.post.export import attribute_name, field_scale, logarithmic_fields

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.core.typing import Mesh
    from nanopnp.physics.interface import ModelSolution, PhysicsModel
    from nanopnp.post.deployed import DeployedCoefficient

__all__ = [
    "Scene",
    "coefficient_scene",
    "drawable_fields",
    "field_scene",
]


@dataclass(frozen=True)
class Scene:
    """One scene: the renderer's data, the name drawn and the elements it is drawn on.

    Parameters
    ----------
    data
        What ``ngsolve.webgui.Draw(...).GetData()`` returns, serialisable as JSON.
    name
        The attribute name of the field, or the coefficient's name.
    """

    data: dict[str, object]
    name: str
    elements: int

    @property
    def sampled(self) -> tuple[float, float]:
        """The least and greatest value the scene samples, a vector's over its components."""
        return float(self.data["funcmin"]), float(self.data["funcmax"])  # type: ignore[arg-type]


def drawable_fields(model: PhysicsModel) -> tuple[str, ...]:
    """Return the attribute names of a model's fields with a spatial extent, in its order."""
    return tuple(
        attribute_name(declared.name) for declared in model.fields if declared.element != "number"
    )


def _element_count(mesh: Mesh, domain: str | None) -> int:
    import numpy as np

    if domain is None:
        return int(mesh.ne)
    # The mask has one bit per material, so the elements' 1-based indices are looked up as an array,
    # not by a loop over ~121k elements on every render.
    keep = mesh.Materials(domain).Mask()
    wanted = np.array([keep[index] for index in range(len(keep))], dtype=bool)
    materials = np.asarray(mesh.ngmesh.Elements2D().NumPy()["index"], dtype=np.int64) - 1
    return int(np.count_nonzero(wanted[materials]))


def field_scene(solution: ModelSolution, field: str = "") -> Scene:
    """Return the scene of one solved field, in SI, on the domain the field is defined on.

    ``field`` is an attribute name, ``""`` for the model's first field with a spatial extent. A
    logarithmic concentration is drawn as the concentration. Raises UnknownNameError where the
    model declares no such field.
    """
    import ngsolve as ngs
    from ngsolve.webgui import Draw

    # Any model: each reports the NUM-09 scale set that turns its state into SI numbers (§5.4.3).
    model = solution.model
    # A 'number'-element field is a scalar unknown with no spatial extent: nothing to draw.
    drawable = [declared for declared in model.fields if declared.element != "number"]
    names = drawable_fields(model)
    if not names:
        raise UnknownNameError(f"{model.name!r} declares no field with a spatial extent to draw")
    wanted = field or names[0]
    if wanted not in names:
        raise UnknownNameError(
            f"no field {wanted!r} in this solution; it carries {', '.join(names)}"
        )
    declared = drawable[names.index(wanted)]
    mesh = solution.space.mesh
    # Restricted to the field's domain as the IF-07 export is: over the whole mesh a concentration
    # would read zero in the membrane, like a depletion.
    region = mesh if declared.domain is None else mesh.Materials(declared.domain)
    drawn = solution.component(declared.name)
    if declared.name in logarithmic_fields(model):
        drawn = ngs.exp(drawn)
    drawn = drawn * field_scale(declared.name, model.scales)
    data = Draw(drawn, region, show=False, order=declared.order).GetData()
    return Scene(data=data, name=wanted, elements=_element_count(mesh, declared.domain))


def coefficient_scene(deployed: DeployedCoefficient) -> Scene:
    """Return the scene of a deployed charge or ``chi`` over the whole mesh."""
    from ngsolve.webgui import Draw

    mesh = deployed.mesh
    data = Draw(
        deployed.coefficient, mesh, show=False, order=deployed.measures.element_order
    ).GetData()
    return Scene(data=data, name=deployed.name, elements=int(mesh.ne))
