"""The wall distance as a chain of explicit operators, with its tangent and its transposed pass.

The chain is ``physics/distance.py:wall_distance``: a screened-Poisson solve for ``w``; the clamp
of ``w`` and the map ``-l log(w)``; ``Set``, which is each element's own L2 projection averaged
over the elements that share a degree of freedom; the zeroing of the wall's degrees of freedom;
and, as a variant, the mollifying pass. On triangles that stay affine the first operation and the
mollifying pass alone read the mesh.
"""

from __future__ import annotations

import math

import ngsolve as ngs
import numpy as np
from kit import ORDER, Ngs, Problem, volume

from nanopnp.physics.distance import DEFAULT_DIFFUSION_LENGTH_NM

EXACT_RULE = 4
"""A rule exact for the product of two order-2 functions on an affine triangle."""

SET_RULE = 4
"""The rule ``Set`` takes in ``wall_distance``: twice the space's order."""


class DistanceChain:
    """The chain on the mesh as it is deformed when the object is built.

    Parameters
    ----------
    set_rule
        The rule of the element projection; production's by default.
    """

    def __init__(self, problem: Problem, *, set_rule: int = SET_RULE) -> None:
        self.problem = problem
        self.mesh = problem.mesh
        self.length_nm = DEFAULT_DIFFUSION_LENGTH_NM
        self.floor = math.exp(-problem.resolved.wall_distance_max_nm / self.length_nm)
        sources = problem.resolved.wall_distance_sources
        self.space = problem.distance.space
        self.free = self.space.FreeDofs()
        self.on_wall = np.fromiter(
            self.space.GetDofs(self.mesh.Boundaries(sources)), dtype=bool, count=self.space.ndof
        )
        trial, test = self.space.TnT()
        self.screened = ngs.BilinearForm(self.space)
        self.screened += self._screened(trial, test, self.length_nm)
        self.screened.Assemble()
        self.inverse = self.screened.mat.Inverse(self.free, inverse="umfpack")
        self.decayed = ngs.GridFunction(self.space, name="w")
        self.decayed.Set(ngs.CF(1.0), definedon=self.mesh.Boundaries(sources))
        self.decayed.vec.data -= self.inverse * (self.screened.mat * self.decayed.vec)
        self._element_projection(set_rule)
        self.unsmoothed = ngs.GridFunction(self.space, name="d")
        self.unsmoothed.vec.FV().NumPy()[:] = self._projected()
        self.distance = self.unsmoothed
        if problem.smoothing_nm is not None:
            self._mollify(problem.smoothing_nm)

    @staticmethod
    def _screened(a: Ngs, b: Ngs, length_nm: float) -> Ngs:
        # The planar form of the screened-Poisson operator, for functions or their proxies.
        integrand = a * b + length_nm**2 * ngs.InnerProduct(ngs.grad(a), ngs.grad(b))
        return integrand * volume(EXACT_RULE)

    # -- the local operations: the clamp, the map, the projection and the average

    def _element_projection(self, order: int) -> None:
        rule = ngs.IntegrationRule(ngs.TRIG, order)
        elements = list(self.mesh.Elements(ngs.VOL))
        self.dofs = np.array([list(self.space.GetDofNrs(element)) for element in elements])

        def shapes(element: Ngs) -> np.ndarray:
            finite = self.space.GetFE(element)
            return np.array([list(finite.CalcShape(*point[:2])) for point in rule.points])

        # An order-2 edge function does not read its edge's direction, so one table of shapes
        # serves every element; a sample of the elements holds it to that.
        self.shapes = shapes(elements[0])
        for element in elements[:: max(1, len(elements) // 97)]:
            if not np.allclose(shapes(element), self.shapes, rtol=0.0, atol=1e-15):
                raise RuntimeError("two elements of one order hold different shape functions")
        exact = ngs.IntegrationRule(ngs.TRIG, EXACT_RULE)
        finite = self.space.GetFE(elements[0])
        table = np.array([list(finite.CalcShape(*point[:2])) for point in exact.points])
        mass = table.T @ (np.array(exact.weights)[:, None] * table)
        weighted = self.shapes.T * np.array(rule.weights)
        self.project = np.linalg.solve(mass, weighted)
        self.shared = np.bincount(self.dofs.ravel(), minlength=self.space.ndof).astype(float)

    @property
    def sampled(self) -> np.ndarray:
        """Return ``w`` at every point of the projection's rule, by element."""
        values = np.asarray(self.decayed.vec.FV().NumPy())
        return values[self.dofs] @ self.shapes.T

    def _slope(self) -> np.ndarray:
        # The derivative of -l log(clamp(w)): zero where a clamp is active.
        w = self.sampled
        inside = (w > self.floor) & (w <= 1.0)
        return np.where(inside, -self.length_nm / np.where(inside, w, 1.0), 0.0)

    def _projected(self) -> np.ndarray:
        clamped = np.clip(self.sampled, self.floor, 1.0)
        local = (-self.length_nm * np.log(clamped)) @ self.project.T
        return self._averaged(local)

    def _averaged(self, local: np.ndarray) -> np.ndarray:
        total = np.bincount(self.dofs.ravel(), weights=local.ravel(), minlength=self.space.ndof)
        total /= self.shared
        total[self.on_wall] = 0.0
        return total

    # -- the mollifying pass

    def _mollify(self, length_nm: float) -> None:
        self.smoothing_nm = length_nm
        trial, test = self.space.TnT()
        self.smoother = ngs.BilinearForm(self.space)
        self.smoother += self._screened(trial, test, length_nm)
        self.smoother.Assemble()
        self.mass = ngs.BilinearForm(self.space)
        self.mass += trial * test * volume(EXACT_RULE)
        self.mass.Assemble()
        self.smoother_inverse = self.smoother.mat.Inverse(self.free, inverse="umfpack")
        self.distance = ngs.GridFunction(self.space, name="d_mollified")
        self.distance.vec.data = self.smoother_inverse * (self.mass.mat * self.unsmoothed.vec)

    # -- the derivatives

    def tangent(self, displacement: Ngs) -> Ngs:
        """Return the distance's derivative along a displacement of the mesh: a check's route."""
        trial, test = self.problem.vertex_space.TrialFunction(), self.space.TestFunction()

        def moved(form_of: Ngs) -> Ngs:
            mixed = ngs.BilinearForm(trialspace=self.problem.vertex_space, testspace=self.space)
            mixed += form_of.DiffShape(trial)
            mixed.Assemble()
            found = self.decayed.vec.CreateVector()
            found.data = mixed.mat * displacement.vec
            return found

        change = moved(self._screened(self.decayed, test, self.length_nm))
        decayed = self.decayed.vec.CreateVector()
        decayed.data = -1.0 * (self.inverse * change)
        rate = np.asarray(decayed.FV().NumPy())[self.dofs] @ self.shapes.T
        result = ngs.GridFunction(self.space, name="d_tangent")
        result.vec.FV().NumPy()[:] = self._averaged((self._slope() * rate) @ self.project.T)
        if self.problem.smoothing_nm is None:
            return result
        right = moved(self.unsmoothed * test * volume(EXACT_RULE))
        right.data += self.mass.mat * result.vec
        right.data -= moved(self._screened(self.distance, test, self.smoothing_nm))
        smoothed = ngs.GridFunction(self.space, name="d_tangent_mollified")
        smoothed.vec.data = self.smoother_inverse * right
        return smoothed

    def transposed_integral(self, sensitivity: Ngs) -> Ngs:
        """Return the integral whose shape derivative is the chain's part of a gradient.

        Parameters
        ----------
        sensitivity
            The derivative of a quantity in each degree of freedom of the distance field.
        """
        given = self.decayed.vec.CreateVector()
        given.data = sensitivity
        parts = []
        if self.problem.smoothing_nm is not None:
            self.smoothing_adjoint = ngs.GridFunction(self.space, name="nu")
            self.smoothing_adjoint.vec.data = self.smoother_inverse.T * given
            given.data = self.mass.mat.T * self.smoothing_adjoint.vec
            nu = self.smoothing_adjoint
            parts.append(self.unsmoothed * nu * volume(EXACT_RULE))
            parts.append(-1.0 * self._screened(self.distance, nu, self.smoothing_nm))
        values = np.array(given.FV().NumPy())
        values[self.on_wall] = 0.0
        values /= self.shared
        local = (values[self.dofs] @ self.project) * self._slope()
        back = np.bincount(
            self.dofs.ravel(), weights=(local @ self.shapes).ravel(), minlength=self.space.ndof
        )
        given.FV().NumPy()[:] = back
        self.adjoint = ngs.GridFunction(self.space, name="mu")
        self.adjoint.vec.data = self.inverse.T * given
        parts.append(-1.0 * self._screened(self.decayed, self.adjoint, self.length_nm))
        total = parts[0]
        for part in parts[1:]:
            total = total + part
        return total

    def transposed(self, sensitivity: Ngs) -> Ngs:
        """Return the chain's part of a gradient in every vertex's displacement, one pass."""
        integral = self.transposed_integral(sensitivity)
        form = ngs.LinearForm(self.problem.vertex_space)
        form += integral.DiffShape(self.problem.vertex_space.TestFunction())
        form.Assemble()
        return form.vec


assert ORDER == 2, "the table of shapes and the rules above are for order 2"
