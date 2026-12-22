"""Linear solves of the assembled system."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Protocol, TypeAlias

if TYPE_CHECKING:
    import numpy as np
    from scipy.sparse import csr_matrix

from nanopnp.core.errors import ComputedValueError, InvalidValueError, listed
from nanopnp.core.registry import Registry
from nanopnp.core.typing import AssembledForm, Expression, FESpace, GridFunction, Option

DEFAULT_SOLVER = "umfpack"

_REJECTED = {
    "sparsecholesky": (
        # NUM-21
        "sparsecholesky is SPD-only and cannot factorise the unsymmetric coupled system."
    ),
    # NUM-21
    "pardiso": "PARDISO is absent from the NGSolve wheel, so the reference model's solver is "
    "unavailable on the default path.",
    # NUM-21
    "mumps": "MUMPS is absent from the NGSolve wheel and needs a source build with MPI.",
}


class LinearSolver(Protocol):
    """Linear solver on the free degrees of freedom."""

    name: str

    def solve(
        self,
        matrix: Expression,
        rhs: Expression,
        correction: Expression,
        freedofs: Option,
    ) -> None:
        """Solve ``matrix @ correction = rhs`` on the free degrees of freedom, in place."""
        ...
        ...


class UmfpackSolver:
    """UMFPACK sparse direct solver that keeps its factorisation's analysis between calls."""

    name: str = "umfpack"

    def __init__(self) -> None:
        self._matrix: Expression | None = None
        self._freedofs: Option | None = None
        self._inverse: Expression | None = None

    def solve(
        self,
        matrix: Expression,
        rhs: Expression,
        correction: Expression,
        freedofs: Option,
    ) -> None:
        """Solve a linear system in place with NGSolve's UMFPACK wrapper.

        Handed the same matrix and free set as the last call, it factorises the matrix's new values
        on the analysis it holds; otherwise it factorises anew.

        Raises
        ------
        ComputedValueError
            If UMFPACK cannot factorise the matrix.
        """
        from netgen.meshing import NgException

        inverse, self._inverse = self._inverse, None
        try:
            if inverse is not None and matrix is self._matrix and freedofs is self._freedofs:
                inverse.Update()
            else:
                # The old factor goes first: built beside it, the new one would double the peak.
                del inverse
                inverse = matrix.Inverse(freedofs, inverse=self.name)
                self._matrix, self._freedofs = matrix, freedofs
        except NgException as error:
            raise ComputedValueError(
                f"UMFPACK factorisation failed on a system of {matrix.height} unknowns: {error}"
            ) from error
        self._inverse = inverse
        correction.data = inverse * rhs


class SuperluSolver:
    """Scipy SuperLU sparse direct solver."""

    name: str = "superlu"

    def solve(
        self,
        matrix: Expression,
        rhs: Expression,
        correction: Expression,
        freedofs: Option,
    ) -> None:
        """Solve a linear system in place with SciPy's SuperLU wrapper."""
        correction.FV().NumPy()[:] = solve_superlu(matrix, rhs, freedofs)


SolverBuilder: TypeAlias = Callable[[], LinearSolver]
SpaceSolverBuilder: TypeAlias = Callable[[FESpace], LinearSolver]


def _admit(name: str, builder: SolverBuilder) -> None:
    if name == "sparsecholesky":
        raise InvalidValueError(
            "The linear solver 'sparsecholesky' cannot be registered: "
            f"{_REJECTED['sparsecholesky']}",
            rule=("NUM-21",),
        )


SOLVERS: Registry[SolverBuilder] = Registry(
    "linear solver", door="solver", case_paths=("numerics.linear.solver",), admit=_admit
)
"""The linear solvers a case names at ``numerics.linear.solver`` (CON-11)."""


def create_solver(name: str) -> LinearSolver:
    """Build the linear solver registered as ``name``; refuse a name none is registered as."""
    return SOLVERS.get(name)()


SOLVERS.register("umfpack", UmfpackSolver)
SOLVERS.register("superlu", SuperluSolver)


def rejection(name: str) -> str | None:
    """Return the reason for refusing an unregistered ``name``, or None."""
    return None if SOLVERS.find(name) is not None else _REJECTED.get(name)


def check_solver(name: str) -> str:
    """Return ``name`` if usable on this build; otherwise refuse it, saying why."""
    if SOLVERS.find(name) is not None:
        return name
    reason = rejection(name)
    if reason is not None:
        raise InvalidValueError(
            f"The linear solver {name!r} is not usable: {reason}",
            case_paths=("numerics.linear.solver",),
        )
    known = list(SOLVERS.names())
    raise InvalidValueError(
        f"The linear solver {name!r} is unknown. This build offers {listed(known)}.",
        case_paths=("numerics.linear.solver",),
    )


def build_solver(solver: str | SpaceSolverBuilder, space: FESpace) -> LinearSolver:
    """Build a registered solver by name, or call a builder with the space it solves on."""
    if isinstance(solver, str):
        return create_solver(check_solver(solver))
    return solver(space)


def solve_linear(
    bilinear: Expression,
    linear: Expression,
    solution: GridFunction,
    *,
    solver: str | SpaceSolverBuilder = DEFAULT_SOLVER,
) -> None:
    """Solve one assembled linear variational problem in place, keeping its Dirichlet data."""
    space = solution.space
    residual = linear.vec.CreateVector()
    residual.data = linear.vec - bilinear.mat * solution.vec
    correction = linear.vec.CreateVector()
    build_solver(solver, space).solve(bilinear.mat, residual, correction, space.FreeDofs())
    solution.vec.data += correction


def solve_step(
    form: AssembledForm,
    state: GridFunction,
    *,
    solver: str | SpaceSolverBuilder = DEFAULT_SOLVER,
) -> None:
    """Take one undamped Newton step on ``form``'s residual from ``state``, in place.

    A residual linear in its trial function is solved by the one step from any state that holds
    its essential data.
    """
    form.AssembleLinearization(state.vec)
    rhs = state.vec.CreateVector()
    form.Apply(state.vec, rhs)
    rhs.data *= -1.0
    correction = state.vec.CreateVector()
    correction[:] = 0.0
    space = state.space
    build_solver(solver, space).solve(form.mat, rhs, correction, space.FreeDofs())
    state.vec.data += correction


def to_scipy(matrix: Expression) -> csr_matrix:
    """Return an assembled NGSolve sparse matrix as a scipy CSR matrix."""
    import numpy as np
    from scipy import sparse

    rows, cols, values = matrix.COO()
    shape = (matrix.height, matrix.width)
    return sparse.coo_matrix(
        (np.asarray(values), (np.asarray(rows), np.asarray(cols))), shape=shape
    ).tocsr()


def solve_superlu(
    matrix: Expression, rhs: Expression, freedofs: Option, *, equilibrate: bool = True
) -> np.ndarray:
    """Solve one linear system on the free degrees of freedom with scipy's SuperLU.

    Parameters
    ----------
    equilibrate
        Divide each row by its largest magnitude before factorising.
    """
    import numpy as np
    from scipy import sparse
    from scipy.sparse.linalg import splu

    free = np.asarray(list(freedofs), dtype=bool)
    system = to_scipy(matrix)[free][:, free]
    right = np.asarray(rhs.FV().NumPy())[free].astype(float)

    if equilibrate:
        scale = np.asarray(abs(system).max(axis=1).todense()).ravel()
        scale[scale == 0.0] = 1.0
        system = sparse.diags(1.0 / scale) @ system
        right = right / scale

    try:
        factorisation = splu(system.tocsc())
    except RuntimeError as error:  # pragma: no cover - depends on the input matrix
        raise ComputedValueError(
            f"SuperLU factorisation failed on a {system.shape[0]}x{system.shape[1]} system "
            f"with {system.nnz} nonzeros: {error}"
        ) from error

    correction = np.zeros(matrix.height)
    correction[free] = factorisation.solve(right)
    return correction
