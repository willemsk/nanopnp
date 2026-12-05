"""The solve's assembly inside NGSolve's task manager."""

from __future__ import annotations

import os

import ngsolve as ngs
import numpy as np
import pytest
from test_kernel import _coupled_state

from nanopnp.mesh.primitives import CylinderGeometry
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.solve.stage import _task_manager


def _assembled(form: ngs.BilinearForm, state: ngs.GridFunction) -> tuple[np.ndarray, np.ndarray]:
    form.AssembleLinearization(state.vec)
    residual = state.vec.CreateVector()
    form.Apply(state.vec, residual)
    return np.array(form.mat.AsVector().FV().NumPy()), np.array(residual.FV().NumPy())


def test_the_threaded_assembly_writes_the_serial_jacobian_and_residual(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mesh = CylinderGeometry(radius_nm=2.0, length_nm=4.0).generate(maxh_nm=0.4)
    model, space, state = _coupled_state(mesh)
    form = ngs.BilinearForm(space)
    form += model.residual_form(space, AXISYMMETRIC)

    serial_jacobian, serial_residual = _assembled(form, state)
    monkeypatch.setenv("OPENBLAS_NUM_THREADS", "4")
    with _task_manager() as count:
        assert count == 4
        assert ngs.GetNumThreads() == 4
        threaded_jacobian, threaded_residual = _assembled(form, state)

    for threaded, serial in (
        (threaded_jacobian, serial_jacobian),
        (threaded_residual, serial_residual),
    ):
        assert np.abs(serial).max() > 0.0
        assert np.abs(threaded - serial).max() <= 1e-12 * np.abs(serial).max()


def test_the_assembly_takes_the_pinned_count_or_every_core(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENBLAS_NUM_THREADS", "2")
    with _task_manager():
        assert ngs.GetNumThreads() == 2
    assert ngs.GetNumThreads() == 1

    monkeypatch.delenv("OPENBLAS_NUM_THREADS")
    with _task_manager():
        assert ngs.GetNumThreads() == (os.cpu_count() or 1)
    assert ngs.GetNumThreads() == 1
