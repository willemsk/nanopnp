"""GMRES preconditioned by a multiplicative split over the coupled system's blocks."""

from __future__ import annotations

import math
from dataclasses import dataclass

from nanopnp.core.errors import (
    EXIT_GATE,
    ComputedValueError,
    InvalidValueError,
    NanopnpError,
    listed,
)
from nanopnp.core.typing import Expression, FESpace, Option
from nanopnp.numerics.measures import Measures

RESIDUAL_REDUCTION = 1.0e-10
TRUE_RESIDUAL_REDUCTION = 1.0e-6
MAX_ITERATIONS = 200

_SCALAR, _VELOCITY, _NUMBER = "scalar", "velocity", "number"
_FLOW = (_VELOCITY, _SCALAR, _NUMBER)


class IterativeSolveError(NanopnpError):
    """An iterative solve that missed its preconditioned or its true-residual gate."""

    exit_code = EXIT_GATE


def _kind(component: FESpace) -> str | None:
    import ngsolve as ngs

    if type(component) is ngs.H1:
        return _SCALAR
    if isinstance(component, ngs.VectorH1):
        return _VELOCITY
    if isinstance(component, ngs.NumberSpace):
        return _NUMBER
    return None


def _components(space: FESpace) -> list[FESpace]:
    import ngsolve as ngs

    # A VectorH1 is a ProductSpace too; it is one field here, and the layout refuses it alone.
    if isinstance(space, ngs.ProductSpace) and not isinstance(space, ngs.VectorH1):
        return list(space.components)
    return [space]


def _velocity_index(space: FESpace) -> int | None:
    components = _components(space)
    kinds = [_kind(component) for component in components]
    scalars = 0
    while scalars < len(kinds) and kinds[scalars] == _SCALAR:
        scalars += 1
    rest = kinds[scalars:]
    if scalars and not rest:
        return None
    broken = next(
        (j for j, kind in enumerate(rest) if j >= len(_FLOW) or kind != _FLOW[j]), len(rest)
    )
    if scalars and broken == len(rest) and len(rest) >= 2:
        return scalars
    position = scalars + broken if scalars else 0
    found = type(components[position]).__name__ if position < len(components) else "missing"
    raise InvalidValueError(
        f"Component {position} is {found} in the layout {listed(kinds)}. The split "
        "preconditioner "
        "takes scalar H1 fields, then optionally a VectorH1 velocity, an H1 pressure and a "
        "NumberSpace multiplier.",
        rule=("NUM-22",),
    )


@dataclass
class _Layout:
    potential_blocks: Option
    velocity_blocks: Option
    potential_vertices: Option
    velocity_vertices: Option
    pressure: Option


def _layout(space: FESpace, lo: int, hi: int) -> _Layout:
    import ngsolve as ngs
    import numpy as np

    free = np.array(list(space.FreeDofs()), dtype=bool)
    table = space.CreateSmoothingBlocks(blocktype=["vertex", "edge", "face"])
    rows = [row.NumPy().copy() for row in table]
    numbered = np.sort(np.concatenate(rows)) if rows else np.zeros(0, dtype=np.int64)
    numbered = numbered[numbered < hi]
    expected = np.flatnonzero(free[:hi])
    if not np.array_equal(numbered, expected):
        raise ComputedValueError(
            f"The smoothing blocks number {numbered.size} unknowns, not the {expected.size} free "
            "unknowns of the potential, the ions and the velocity once each.",
            rule=("NUM-22",),
        )
    if lo == space.ndof:
        # No velocity: every block is the first stage's, and the smoother takes the table.
        potential_blocks: Option = table
        velocity_blocks: Option = []
    else:
        potential_blocks = [row[row < lo].tolist() for row in rows if (row < lo).any()]
        velocity_blocks = [
            row[(row >= lo) & (row < hi)].tolist()
            for row in rows
            if ((row >= lo) & (row < hi)).any()
        ]

    vertices = np.zeros(space.ndof, dtype=bool)
    # NumPy() views the table's memory, so the table is held and each row copied.
    vertex_table = space.CreateSmoothingBlocks(blocktype="vertex")
    vertex_rows = [row.NumPy().copy() for row in vertex_table]
    if vertex_rows:
        vertices[np.concatenate(vertex_rows)] = True
    index = np.arange(space.ndof)

    def bits(mask: Option) -> Option:
        return ngs.BitArray(mask.tolist())

    return _Layout(
        potential_blocks,
        velocity_blocks,
        bits(vertices & free & (index < lo)),
        bits(vertices & free & (index >= lo) & (index < hi)),
        bits(free & (index >= hi)),
    )


def _vertex_unknowns(space: FESpace, velocity: int) -> tuple[Option, list[Option]]:
    import numpy as np

    # Each H1 space numbers its mesh's vertices first, so one index is one vertex in every field.
    pressure = space.Range(velocity + 1)
    free = np.array(list(space.FreeDofs())[pressure.start : pressure.stop], dtype=bool)
    held = np.flatnonzero(free[: space.mesh.nv])
    # The fields before the velocity are the potential, then the ions.
    ions = [space.Range(index).start + held for index in range(1, velocity)]
    return pressure.start + held, ions


class SplitGmres:
    """GMRES with a multiplicative block preconditioner, built for one space.

    Parameters
    ----------
    measures
        The measure of the pressure's mass matrix; needed where the space has a velocity.
    osmotic
        The dimensionless ``S`` of a pressure that the model solves for less the ions' osmotic
        part ``S sum_i (c~_i - 1)``; 0 where it solves for the whole pressure. It holds only
        where the ions' unknowns are the ``c~_i``, and not their logarithms.

    Attributes
    ----------
    iterations
        Each solve's GMRES iteration count, in order.

    Raises
    ------
    InvalidValueError
        For a layout of fields the split does not take, or a velocity without ``measures``.
    ComputedValueError
        Where the space's smoothing blocks do not number its free unknowns once each.
    """

    name: str = "split-gmres"

    def __init__(
        self, space: FESpace, measures: Measures | None = None, *, osmotic: float = 0.0
    ) -> None:
        import ngsolve as ngs

        self.space = space
        self.measures = measures
        self.iterations: list[int] = []
        velocity = _velocity_index(space)
        self._mass: Expression | None = None
        self._osmotic = osmotic
        if velocity is None:
            self._lo = self._hi = space.ndof
        else:
            if measures is None:
                raise InvalidValueError(
                    "A space with a velocity needs the measures of its pressure mass matrix.",
                    rule=("NUM-22",),
                )
            span = space.Range(velocity)
            self._lo, self._hi = span.start, span.stop
            pressure = space.TrialFunction()[velocity + 1]
            test = space.TestFunction()[velocity + 1]
            self._mass = ngs.BilinearForm(space)
            self._mass += measures.volume(pressure * test)
            self._mass.Assemble()
        self._free = space.FreeDofs()
        self._layout = _layout(space, self._lo, self._hi)
        self._vertices: tuple[Option, list[Option]] | None = None
        if osmotic and velocity is not None:
            self._vertices = _vertex_unknowns(space, velocity)

    def solve(
        self,
        matrix: Expression,
        rhs: Expression,
        correction: Expression,
        freedofs: Option,
    ) -> None:
        """Solve ``matrix @ correction = rhs`` on the space's free unknowns, in place.

        Raises
        ------
        InvalidValueError
            Where ``freedofs`` is not the space's own set.
        IterativeSolveError
            Where GMRES stops at its cap, or the true residual misses its reduction.
        """
        import ngsolve as ngs

        if not freedofs == self._free:
            raise InvalidValueError(
                "The split preconditioner solves on its space's own free unknowns.",
                rule=("NUM-22",),
            )
        projector = ngs.Projector(self._free, True)
        correction[:] = 0.0
        right = rhs.CreateVector()
        right.data = projector * rhs
        right_norm = float(ngs.Norm(right))
        if right_norm == 0.0:
            self.iterations.append(0)
            return

        cycle = self._cycle(matrix)
        gmres = ngs.krylovspace.GMResSolver(
            mat=matrix,
            pre=cycle,
            tol=RESIDUAL_REDUCTION,
            maxiter=MAX_ITERATIONS,
            printrates=False,
        )
        gmres.Solve(rhs=right, sol=correction)
        self.iterations.append(gmres.iterations)
        first = float(gmres.residuals[0])
        reached = float(gmres.residuals[-1]) / first if first > 0.0 else math.inf
        capped = gmres.iterations >= MAX_ITERATIONS
        if not capped and not reached <= RESIDUAL_REDUCTION:
            # GMRES ends on an Arnoldi breakdown before it records the residual it reached.
            remainder = rhs.CreateVector()
            remainder.data = right - matrix * correction
            preconditioned = rhs.CreateVector()
            preconditioned.data = cycle * remainder
            reached = float(ngs.Norm(preconditioned)) / first if first > 0.0 else math.inf
        if not reached <= RESIDUAL_REDUCTION:
            gate = "iteration cap" if capped else "preconditioned residual"
            raise IterativeSolveError(
                f"The {gate} gate fails: GMRES stopped after {gmres.iterations} iterations at a "
                f"preconditioned residual reduced by {reached:.3e}, against "
                f"{RESIDUAL_REDUCTION:.0e}.",
                rule=("NUM-22",),
            )
        residual = rhs.CreateVector()
        residual.data = right - matrix * correction
        residual.data = projector * residual
        true = float(ngs.Norm(residual)) / right_norm
        if not true <= TRUE_RESIDUAL_REDUCTION:
            raise IterativeSolveError(
                f"The true residual gate fails: after {gmres.iterations} iterations the residual "
                f"on the free unknowns is reduced by {true:.3e}, against "
                f"{TRUE_RESIDUAL_REDUCTION:.0e}.",
                rule=("NUM-22",),
            )

    def _cycle(self, matrix: Expression) -> Expression:
        import ngsolve as ngs

        layout = self._layout
        coarse = matrix.Inverse(layout.potential_vertices, inverse="umfpack")
        smoother = matrix.CreateBlockSmoother(layout.potential_blocks)
        flow = None
        if self._mass is not None:
            mass = self._mass.mat
            if mass.nze != matrix.nze:
                raise IterativeSolveError(
                    f"The pressure mass matrix has {mass.nze} entries and the Jacobian "
                    f"{matrix.nze}. The Schur approximation needs one pattern.",
                    rule=("NUM-22",),
                )
            shifted = matrix.CreateMatrix()
            shifted.AsVector().data = matrix.AsVector() - mass.AsVector()
            flow = (
                matrix.Inverse(layout.velocity_vertices, inverse="umfpack"),
                matrix.CreateBlockSmoother(layout.velocity_blocks),
                shifted.Inverse(layout.pressure, inverse="umfpack"),
            )
        scratch = matrix.CreateColVector()
        vertices, osmotic = self._vertices, self._osmotic

        class _Cycle(ngs.BaseMatrix):  # type: ignore[misc]
            def __init__(self) -> None:
                super().__init__()

            def Height(self) -> int:
                return int(matrix.height)

            def Width(self) -> int:
                return int(matrix.width)

            def CreateColVector(self) -> Expression:
                return matrix.CreateColVector()

            def CreateRowVector(self) -> Expression:
                return matrix.CreateRowVector()

            def Mult(self, x: Expression, y: Expression) -> None:
                y.data = coarse * x
                smoother.SmoothBack(y, x, 1)
                if flow is None:
                    return
                if vertices is not None:
                    # A step of the ions moves their osmotic pressure in the momentum's row. The
                    # unknown pressure takes it back here, or the velocity's inexact solve meets
                    # it as a force.
                    pressure, ions = vertices
                    unknowns = y.FV().NumPy()
                    for ion in ions:
                        unknowns[pressure] -= osmotic * unknowns[ion]
                velocity_coarse, velocity_smoother, schur = flow
                scratch.data = x - matrix * y
                y.data += velocity_coarse * scratch
                velocity_smoother.SmoothBack(y, x, 1)
                scratch.data = x - matrix * y
                y.data += schur * scratch

        return _Cycle()
