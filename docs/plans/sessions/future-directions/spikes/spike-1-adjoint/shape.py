"""Spike 1's shape parameters: each a displacement of order 1 over the whole mesh."""

from __future__ import annotations

from collections.abc import Callable

import ngsolve as ngs
import numpy as np
from kit import Ngs, Problem

STIFFNESS_POWER = 1.0
"""The extension's stiffness is each element's size to minus this power."""

HELD = "axis|cis|trans|membrane_outer"
"""Where the extension of s1 to s4 is zero: the axis, the electrodes and the outer boundary."""

Profile = Callable[[Ngs], Ngs]


def profiles(half_nm: float) -> dict[str, Profile]:
    """Return the radial displacement of the lumen's wall under s1 to s4, as functions of z."""
    return {
        "s1": lambda z: ngs.CF(1.0),
        "s2": lambda z: z / half_nm,
        "s3": lambda z: ngs.exp(-(z**2)),
        "s4": lambda z: ngs.exp(-((z - half_nm) ** 2)),
    }


class Extension:
    """The linear solve that carries a radial displacement of the wall into the mesh.

    ``-div(k grad(chi)) = 0`` on the fluid and the membrane together, planar, at order 1, with
    ``chi`` given on the wall, zero on the axis, the electrodes and the outer boundary, and free on
    the faces, along which it slides. The stiffness ``k`` grows as the elements shrink, so the
    small elements at the wall move nearly as rigid bodies.

    Parameters
    ----------
    membrane_decay_nm
        Adds ``chi / decay^2`` inside the membrane, for the second extension of the report: the
        field then dies away behind the wall. None leaves it out.
    """

    def __init__(self, problem: Problem, *, membrane_decay_nm: float | None = None) -> None:
        mesh = problem.mesh
        self.problem = problem
        self.space = ngs.H1(mesh, order=1, dirichlet=f"wall|{HELD}")
        trial, test = self.space.TnT()
        stiffness = ngs.specialcf.mesh_size ** (-STIFFNESS_POWER)
        operator = ngs.BilinearForm(self.space)
        operator += stiffness * ngs.grad(trial) * ngs.grad(test) * ngs.dx
        if membrane_decay_nm is not None:
            operator += (
                stiffness / membrane_decay_nm**2 * trial * test * ngs.dx(definedon="membrane")
            )
        operator.Assemble()
        self.matrix = operator.mat
        self.inverse = operator.mat.Inverse(self.space.FreeDofs(), inverse="umfpack")
        self.on_wall = self.space.GetDofs(mesh.Boundaries("wall"))

    def scalar(self, profile: Profile) -> Ngs:
        """Return ``chi`` for a displacement of the wall."""
        chi = ngs.GridFunction(self.space)
        chi.Set(profile(ngs.y), definedon=self.problem.mesh.Boundaries("wall"))
        # Set projects, so the nodal values are written outright: the wall's own profile.
        points = self.problem.data.vertices
        values = np.asarray(chi.vec.FV().NumPy())
        for index in np.flatnonzero(np.fromiter(self.on_wall, dtype=bool)):
            values[index] = _number(profile, float(points[index, 1]))
        chi.vec.data -= self.inverse * (self.matrix * chi.vec)
        return chi

    def transposed(self, nodal_radial: np.ndarray) -> np.ndarray:
        """Return a gradient in the wall's nodal displacements from one in every node's."""
        given = ngs.GridFunction(self.space)
        given.vec.FV().NumPy()[:] = nodal_radial
        lifted = given.vec.CreateVector()
        lifted.data = self.inverse.T * given.vec
        total = given.vec.CreateVector()
        total.data = given.vec - self.matrix.T * lifted
        return np.array(total.FV().NumPy())


def _number(profile: Profile, z_nm: float) -> float:
    found = profile(z_nm)
    if isinstance(found, float | int):
        return float(found)
    if isinstance(found, ngs.CoefficientFunction):  # the constant profile
        return 1.0
    return float(found)


def extend(problem: Problem, *, membrane_decay_nm: float | None = None) -> Extension:
    """Give the problem its five fields, stored at order 1, and return the extension's solve."""
    if ngs.Norm(problem.deformation.vec) != 0.0:
        raise RuntimeError("the five fields are built on the undeformed mesh")
    extension = Extension(problem, membrane_decay_nm=membrane_decay_nm)
    count = problem.data.vertices.shape[0]
    for name, profile in profiles(problem.half_nm).items():
        field = ngs.GridFunction(problem.vertex_space, name=name)
        field.vec.FV().NumPy()[:count] = extension.scalar(profile).vec.FV().NumPy()
        problem.fields[name] = field
    thickness = ngs.GridFunction(problem.vertex_space, name="s5")
    z = problem.data.vertices[:, 1]
    thickness.vec.FV().NumPy()[count:] = np.clip(z / problem.half_nm, -1.0, 1.0)
    problem.fields["s5"] = thickness
    return extension


def invert_one(problem: Problem) -> np.ndarray:
    """Return vertices in which one element of the mesh has been turned over on purpose."""
    vertices = problem.moved_data().vertices.copy()
    corner, left, right = problem.data.triangles[0]
    middle = 0.5 * (vertices[left] + vertices[right])
    vertices[corner] = middle + 1.5 * (middle - vertices[corner])
    return vertices
