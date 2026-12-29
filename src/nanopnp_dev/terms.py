"""A finished run solved again with a switch set, to measure what one term changes."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Any

from nanopnp.core.errors import InvalidValueError
from nanopnp.io.switches import switch
from nanopnp.solve.continuation import run_ladder

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.physics.interface import ModelSolution
    from nanopnp.validation.runs import ReopenedRun

__all__ = ["switched"]


def switched(run: ReopenedRun, **switches: bool) -> ModelSolution:
    """Return the run's case solved again from its solution, with each named switch set.

    The solve is one rung, warm from the run's state, under the case's Newton and linear
    settings: the neighbour of a sweep, where the neighbour differs by the switches alone.

    Raises
    ------
    UnknownNameError
        If a name is no switch record.
    InvalidValueError
        If the run's model is not one whose switches can be set, or the model refuses them.
    """
    for name in switches:
        switch(name)
    rung = run.rung
    model: Any = rung.model
    if not hasattr(model, "__dataclass_fields__") or not all(
        hasattr(model, name) for name in switches
    ):
        raise InvalidValueError(
            f"The run's model {rung.model.name!r} holds no switch "
            f"{', '.join(sorted(switches))}. Solve such a case with the switch in its own file."
        )
    resolved = run.resolved
    target = replace(
        rung,
        model=replace(model, **switches),
        solve_kwargs={
            **dict(rung.solve_kwargs),
            "settings": resolved.newton,
            "solver": resolved.linear_solver,
        },
    )
    return run_ladder((target,), initial=run.solution).solution
