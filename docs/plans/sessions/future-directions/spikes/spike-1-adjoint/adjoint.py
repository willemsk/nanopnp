"""The adjoint gradient of a quantity in every shape and charge parameter, by hand.

One gradient is one transposed solve of the state, one assembly of a shape derivative and one
transposed pass through the distance chain, whatever the number of parameters. The tangents here
serve the checks alone.
"""

from __future__ import annotations

import time
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field

import ngsolve as ngs
import numpy as np
from chain import DistanceChain
from kit import (
    BASE_CHARGE,
    CHARGE_SCALE,
    CHARGES,
    EOF_RULE,
    PARAMETERS,
    SHAPES,
    Ngs,
    Piece,
    Problem,
    State,
    summed,
)

from nanopnp.io.vocabulary import POTENTIAL, VELOCITY

RING = ("q3", "q4", "q5", "q6")


@dataclass
class Gradient:
    """One quantity's gradient in the parameters' scales, and what it is made of.

    Parameters
    ----------
    values
        By parameter, per unit of its scale.
    through_distance
        The part of each shape's value that passes through the distance chain.
    vertices
        The whole derivative in each vertex's displacement: r by vertex, then z.
    vertices_distance
        The distance chain's part of the same.
    multiplier
        The adjoint on the whole product space: the current's own weights on the electrode.
    seconds
        The wall time of each part.
    """

    quantity: str
    values: dict[str, float]
    through_distance: dict[str, float]
    vertices: np.ndarray
    vertices_distance: np.ndarray
    multiplier: Ngs
    seconds: dict[str, float] = field(default_factory=dict)

    def along(self, direction: Mapping[str, float], *, chain: bool = True) -> float:
        """Return the derivative along a direction, with or without the distance chain."""
        return sum(
            weight * (self.values[name] - (0.0 if chain else self.through_distance.get(name, 0.0)))
            for name, weight in direction.items()
        )


class Adjoint:
    """The linearised problem at one state: its Jacobian, its factor and its gradients.

    Parameters
    ----------
    rules
        The rules of the shape derivative's terms where they are not production's: a control's.
    held_charge
        Keeps the fixed charge's own term in the shape derivative of a deposit: a control's.
    """

    def __init__(
        self,
        problem: Problem,
        state: State,
        *,
        rules: Mapping[str, int | None] | None = None,
        held_charge: bool = False,
    ) -> None:
        self.problem, self.rules, self.held_charge = problem, rules, held_charge
        self.seconds: dict[str, float] = {}
        problem.state.vec.data = state.vector
        clock = _Clock(self.seconds)
        problem.residual.AssembleLinearization(problem.state.vec)
        self.matrix = problem.residual.mat
        clock.lap("jacobian")
        self.free = problem.space.FreeDofs()
        self.inverse = self.matrix.Inverse(self.free, inverse="umfpack")
        clock.lap("factorisation")
        self.chain = DistanceChain(problem)
        clock.lap("distance chain, forward")

    # -- the transposed solve

    def state_sensitivity(self, quantity: str) -> Ngs:
        """Return the quantity's derivative in the state's degrees of freedom."""
        problem = self.problem
        found = problem.state.vec.CreateVector()
        if quantity in problem.flux_weights:
            found.data = self.matrix.T * problem.flux_weights[quantity]
            return found
        tests = problem.split(problem.space.TestFunction())
        form = ngs.LinearForm(problem.space)
        form += problem.eof_integrand(tests[VELOCITY])
        form.Assemble()
        found.data = form.vec
        return found

    def multiplier(self, quantity: str) -> Ngs:
        """Return the adjoint on the free degrees of freedom, one refinement step included."""
        problem = self.problem
        projector = ngs.Projector(self.free, True)
        right = problem.state.vec.CreateVector()
        right.data = -1.0 * self.state_sensitivity(quantity)
        projector.Project(right)
        found = ngs.GridFunction(problem.space, name=f"adjoint_{quantity}")
        found.vec.data = self.inverse.T * right
        left = problem.state.vec.CreateVector()
        left.data = right - self.matrix.T * found.vec
        projector.Project(left)
        found.vec.data += self.inverse.T * left
        return found

    # -- the gradient

    def gradient(self, quantity: str) -> Gradient:
        """Return the quantity's gradient in every parameter, by the transposed route alone."""
        problem = self.problem
        seconds = dict(self.seconds)
        clock = _Clock(seconds)
        whole = self.multiplier(quantity)
        if quantity in problem.flux_weights:
            whole.vec.data += problem.flux_weights[quantity]
        clock.lap("transposed solve")
        values = self._charge_part(whole)
        clock.lap("charge derivative")
        own, chained = self._shape_part(quantity, whole, clock)
        through = {}
        for name in SHAPES:
            field_ = np.asarray(problem.fields[name].vec.FV().NumPy())
            through[name] = float(field_ @ chained)
            values[name] = float(field_ @ own) + through[name]
        clock.lap("contraction")
        return Gradient(quantity, values, through, own + chained, chained, whole, seconds)

    def _tested(self, whole: Ngs, rules: Mapping[str, int | None] | None = None) -> list[Piece]:
        problem = self.problem
        return problem.pieces(
            problem.split(problem.state.components),
            problem.split(whole.components),
            rules=rules,
        )

    def _charge_part(self, whole: Ngs) -> dict[str, float]:
        problem = self.problem
        potential = problem.split(whole.components)[POTENTIAL]
        scales = problem.model.scales
        mesh = problem.mesh
        on_wall = ngs.CF((ngs.CF(1.0), ngs.y / problem.half_nm)) * (-potential * ngs.x)
        wall = ngs.Integrate(
            on_wall,
            mesh,
            order=problem.rules["poisson.surface_charge"],
            definedon=mesh.Boundaries("wall"),
        )
        found = {
            name: float(value) * CHARGE_SCALE[name] / scales.surface_charge_C_m2
            for name, value in zip(("q1", "q2"), wall, strict=True)
        }
        if problem.ring != "symbolic":
            return {**found, **dict.fromkeys(RING, float("nan"))}
        density = problem.density.density
        derivatives = ngs.CF(tuple(density.Diff(problem.parameters[name]) for name in RING))
        ring = ngs.Integrate(
            (derivatives * (-potential * ngs.x)).Compile(realcompile=False),
            mesh,
            order=problem.rules["poisson.fixed_charge"],
        )
        for name, value in zip(RING, ring, strict=True):
            found[name] = float(value) * CHARGE_SCALE[name] / scales.charge_density_C_m3
        return found

    def _shape_part(
        self, quantity: str, whole: Ngs, clock: _Clock
    ) -> tuple[np.ndarray, np.ndarray]:
        problem = self.problem
        pieces = self._tested(whole)
        differentiated = pieces if self.rules is None else self._tested(whole, self.rules)
        moved = ngs.LinearForm(problem.vertex_space)
        direction = problem.vertex_space.TestFunction()
        for piece in differentiated:
            # A charge carried with the material moves none of its own term.
            if (
                piece.name == "poisson.fixed_charge"
                and problem.ring == "deposit"
                and not self.held_charge
            ):
                continue
            moved += piece.integral.DiffShape(direction).Compile(realcompile=False)
        if quantity == "Q":
            velocity = problem.split(problem.state.components)[VELOCITY]
            moved += problem.eof_integrand(velocity).DiffShape(direction)
        clock.lap("shape derivative, symbolic")
        moved.Assemble()
        clock.lap("shape derivative, assembly")
        sensitivity = self.distance_sensitivity(pieces)
        clock.lap("distance sensitivity")
        chained = self.chain.transposed(sensitivity)
        clock.lap("distance chain, transposed")
        return np.array(moved.vec.FV().NumPy()), np.array(chained.FV().NumPy())

    def distance_sensitivity(self, pieces: Iterable[Piece]) -> Ngs:
        """Return the derivative of the tested residual in the distance's degrees of freedom."""
        problem = self.problem
        space = problem.distance.space
        form = ngs.LinearForm(space)
        reading = summed([piece for piece in pieces if piece.reads_distance])
        form += reading.Diff(problem.distance, space.TestFunction()).Compile(realcompile=False)
        form.Assemble()
        return form.vec


class ResidualDerivatives:
    """The residual vector's partial derivatives at a fixed state: for the checks and A1."""

    def __init__(self, problem: Problem, state: State) -> None:
        self.problem = problem
        problem.state.vec.data = state.vector
        trial = problem.split(problem.state.components)
        tests = problem.split(problem.space.TestFunction())
        self.pieces = problem.pieces(trial, tests)
        self.tests = tests

    def _vector(self) -> Ngs:
        return self.problem.state.vec.CreateVector()

    def shape(self, displacement: Ngs) -> Ngs:
        """Return the derivative along a displacement of the mesh, the distance field held."""
        problem = self.problem
        trial = problem.vertex_space.TrialFunction()
        mixed = ngs.BilinearForm(trialspace=problem.vertex_space, testspace=problem.space)
        for piece in self.pieces:
            mixed += piece.integral.DiffShape(trial).Compile(realcompile=False)
        mixed.Assemble()
        found = self._vector()
        found.data = mixed.mat * displacement.vec
        return found

    def distance(self, change: Ngs) -> Ngs:
        """Return the derivative along a change of the distance field alone."""
        problem = self.problem
        space = problem.distance.space
        mixed = ngs.BilinearForm(trialspace=space, testspace=problem.space)
        reading = summed([piece for piece in self.pieces if piece.reads_distance])
        mixed += reading.Diff(problem.distance, space.TrialFunction()).Compile(realcompile=False)
        mixed.Assemble()
        found = self._vector()
        found.data = mixed.mat * change.vec
        return found

    def charge(self, name: str) -> Ngs:
        """Return the derivative in one charge parameter, per unit of its scale."""
        problem = self.problem
        family = "poisson.surface_charge" if name in ("q1", "q2") else "poisson.fixed_charge"
        piece = next(piece for piece in self.pieces if piece.name == family)
        form = ngs.LinearForm(problem.space)
        form += piece.integral.Diff(problem.parameters[name], ngs.CF(CHARGE_SCALE[name]))
        form.Assemble()
        found = self._vector()
        found.data = form.vec
        return found


class _Clock:
    def __init__(self, seconds: dict[str, float]) -> None:
        self.seconds = seconds
        self.last = time.perf_counter()

    def lap(self, name: str) -> None:
        now = time.perf_counter()
        self.seconds[name] = self.seconds.get(name, 0.0) + now - self.last
        self.last = now


assert set(PARAMETERS) == {*SHAPES, *CHARGES} == {*SHAPES, *BASE_CHARGE}
assert EOF_RULE == 5
