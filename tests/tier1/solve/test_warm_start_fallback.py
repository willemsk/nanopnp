"""NUM-18, FR-24: a sweep's point whose neighbour's state is no usable start is solved alone."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

import pytest

from nanopnp.core.stages import CancelFlag, Cancelled, CancelToken, Progress, SolveHook
from nanopnp.io.artefact import Artefact
from nanopnp.io.case import CaseDocument
from nanopnp.io.store import Store
from nanopnp.numerics.gates import GateViolationError
from nanopnp.pipeline.case import loads_case
from nanopnp.pipeline.run import RunResult, run_document

CASE = """
schema: nanopnp/case/v0.10
name: tube
geometry:
  pore: {{shape: cylinder, radius_nm: 2}}
  membrane: {{thickness_nm: 6}}
  reservoir: {{radius_nm: 10}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: {concentration_M}
  parameters: willems2020_nacl
  corrections: {{steric: {{model: borukhov}}}}
boundary_conditions: {{bias_V: 0.05, wall_charge_C_m2: -0.05}}
physics: {{model: epnp-ns, solid_permittivities: {{membrane: 3.2}}}}
numerics:
  continuation: default_ladder
  mesh: {{maxh_nm: 4, wall_h_nm: 0.35}}
outputs: [current]
"""


@dataclass
class _Rungs:
    names: list[str] = field(default_factory=list)
    on_step: Callable[[], None] = lambda: None

    def rung(
        self, name: str, stage: int, index: int, total: int, reporting: bool, tolerance: float
    ) -> None:
        self.names.append(name)

    def step(
        self,
        iteration: int,
        residual: float,
        update: float,
        damping: float,
        trials: int,
        forced: bool,
    ) -> None:
        self.on_step()

    def rung_solved(self, name: str, seconds: float, iterations: int) -> None:
        pass


@pytest.fixture(scope="module")
def store(tmp_path_factory: pytest.TempPathFactory) -> Store:
    return Store(tmp_path_factory.mktemp("fallback") / "store")


@pytest.fixture(scope="module")
def dilute(store: Store) -> Artefact:
    return _run(store, 0.05).artefacts["solve"]


def _run(
    store: Store,
    concentration_M: float,
    *,
    warm: Artefact | None = None,
    hook: SolveHook | None = None,
    progress: Progress | None = None,
    cancel: CancelToken | None = None,
) -> RunResult:
    text = CASE.format(concentration_M=concentration_M)
    document: CaseDocument = loads_case(text)
    return run_document(
        document,
        case_text=text,
        store=store,
        upto="solve",
        arguments={"solve": {"warm_start": warm}},
        write=False,
        on_solve=hook,
        progress=progress,
        cancel=cancel,
    )


def test_num18_a_point_whose_neighbours_state_fails_is_solved_from_scratch(
    store: Store, dilute: Artefact
) -> None:
    """From 0.05 M, 3 M breaks the packing gate; the point alone converges and was lost."""
    fractions: list[float] = []
    hook = _Rungs()
    found = _run(
        store,
        3.0,
        warm=dilute,
        hook=hook,
        progress=lambda fraction, _: fractions.append(fraction),
    )
    summary = found.artefacts["solve"].summary
    record = summary["warm_start"]
    assert record["status"] == "cold" and record["source"] is None
    assert "failed" in record["reason"] and "packing fraction" in record["reason"]
    # The failed start's rung, then every rung of the ladder; the record holds the ladder's.
    ran = [rung["rung"] for rung in summary["rungs"]]
    assert len(ran) > 1 and hook.names == [ran[-1], *ran]
    assert fractions == sorted(fractions)


def test_ver132_a_refusal_says_whether_the_neighbours_state_or_the_solve_from_scratch_gave_it(
    store: Store, dilute: Artefact, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The solve from scratch refuses alike after any neighbour, so its value alone hides both."""
    climbs: list[object] = []

    def refused(rungs: object, *, initial: object, **_: object) -> None:
        climbs.append(initial)
        raise GateViolationError("concentration positivity", "Cl-", -float(len(climbs)))

    monkeypatch.setattr("nanopnp.solve.stage.run_ladder", refused)
    with pytest.raises(GateViolationError) as caught:
        _run(store, 0.2, warm=dilute)
    assert [each is None for each in climbs] == [False, True]
    tried = caught.value.__cause__
    assert isinstance(tried, GateViolationError)
    assert (tried.value, caught.value.value) == (-1.0, -2.0)
    # Its frames would keep the failed solve's matrix.
    assert tried.__traceback__ is None
    with pytest.raises(GateViolationError) as alone:
        _run(store, 0.2)
    assert alone.value.__cause__ is None


def test_num18_a_cancel_during_a_warm_start_starts_no_second_solve(
    store: Store, dilute: Artefact
) -> None:
    """Taken for a failed start, a cancel climbs the whole ladder before it stops."""
    token = CancelFlag()
    hook = _Rungs(on_step=token.cancel)
    with pytest.raises(Cancelled):
        _run(store, 0.1, warm=dilute, hook=hook, cancel=token)
    assert len(hook.names) == 1
