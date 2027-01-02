"""NUM-17: the gates' SI concentration expressions are built once per solve, not per iterate."""

from __future__ import annotations

from pathlib import Path

import pytest

import nanopnp.physics.coupled_model as coupled_model
from nanopnp import Case, Session
from nanopnp.io.store import Store


def test_num17_gate_expressions_are_built_once_per_solve_and_evaluated_per_iterate(
    cylindrical_pore_case: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    builds: list[tuple[str, ...]] = []
    builds_of_each_solve: list[int] = []
    solves: list[int] = []
    real_build = coupled_model.species_concentrations_SI
    real_newton = coupled_model.damped_newton
    real_solve = coupled_model.CoupledModel.solve

    def build(scales: object, concentrations: dict[str, object]) -> object:
        builds.append(tuple(concentrations))
        return real_build(scales, concentrations)  # type: ignore[arg-type]

    def newton(*arguments: object, **keywords: object) -> object:
        result = real_newton(*arguments, **keywords)  # type: ignore[arg-type]
        solves.append(result.iterations)  # type: ignore[attr-defined]
        return result

    # The ladder also measures a start and the stage its result, each outside a solve.
    def solve(*arguments: object, **keywords: object) -> object:
        before = len(builds)
        solution = real_solve(*arguments, **keywords)  # type: ignore[arg-type]
        builds_of_each_solve.append(len(builds) - before)
        return solution

    monkeypatch.setattr(coupled_model.CoupledModel, "solve", solve)
    monkeypatch.setattr(coupled_model, "species_concentrations_SI", build)
    monkeypatch.setattr(coupled_model, "damped_newton", newton)
    Session(Store(tmp_path / "store"), workspace=tmp_path / "work", write=False).run(
        Case.load(cylindrical_pore_case), upto="solve"
    )

    assert builds_of_each_solve == [1] * len(solves)
    assert sum(solves) > len(solves)
