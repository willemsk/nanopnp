"""The server's reads work one at a time, and a long plan makes way for them (VER-124)."""

from __future__ import annotations

import threading
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest

from nanopnp.gui.web import turn
from nanopnp.gui.web.turn import Turn
from nanopnp.gui.workbench import app
from nanopnp.gui.workbench.follow import Follow
from nanopnp.gui.workbench.opened import Opened
from tests.gui.gui_server import until

BOUND_S = 30.0


def _worker(own: Turn, work: threading.Event, done: threading.Event) -> None:
    with own.taken():
        work.set()
        done.wait(BOUND_S)


def test_ver124_p_a_call_waits_for_the_one_that_works_and_then_works() -> None:
    own, work, done = Turn(wait_s=BOUND_S), threading.Event(), threading.Event()
    order: list[str] = []

    def second() -> None:
        with own.taken():
            order.append("second")

    with ThreadPoolExecutor(2) as pool:
        first = pool.submit(_worker, own, work, done)
        assert work.wait(BOUND_S)
        later = pool.submit(second)
        order.append("first")
        done.set()
        first.result(BOUND_S)
        later.result(BOUND_S)
    assert order == ["first", "second"]


@pytest.mark.parametrize("call", ["taken", "make_way"])
def test_ver124_p_no_call_waits_for_longer_than_the_bound(call: str) -> None:
    # One that works for minutes holds no other up: each goes on beside it.
    own, work, done = Turn(wait_s=0.01), threading.Event(), threading.Event()
    with ThreadPoolExecutor(1) as pool:
        first: Future[None] = pool.submit(_worker, own, work, done)
        assert work.wait(BOUND_S)
        if call == "taken":
            with own.taken():
                assert not first.done()
        else:
            own.make_way()
            assert not first.done()
        done.set()
        first.result(BOUND_S)
    with own.taken():
        own.make_way()  # its own turn is no other's to wait for
        with own.taken():
            pass
        assert own.held
        own.give()
        assert not own.held
    assert not own.held


def test_ver124_p_what_no_one_looks_at_first_goes_after_every_call_that_waits() -> None:
    own, work, done = Turn(wait_s=BOUND_S), threading.Event(), threading.Event()
    order: list[str] = []

    def call(name: str) -> None:
        with own.taken(last=name == "last"):
            order.append(name)

    with ThreadPoolExecutor(4) as pool:
        first = pool.submit(_worker, own, work, done)
        assert work.wait(BOUND_S)
        later = [pool.submit(call, "last")]
        later += [pool.submit(call, name) for name in ("a", "b")]
        until(lambda: own._waiting == 2, "both calls waiting")
        done.set()
        for each in (first, *later):
            each.result(BOUND_S)
    assert sorted(order[:2]) == ["a", "b"] and order[2] == "last"


def test_ver124_p_what_answers_a_click_goes_before_every_call_that_waits() -> None:
    own, work, done = Turn(wait_s=BOUND_S), threading.Event(), threading.Event()
    order: list[str] = []

    def call(name: str) -> None:
        with own.taken(first=name == "marks"):
            order.append(name)

    with ThreadPoolExecutor(4) as pool:
        working = pool.submit(_worker, own, work, done)
        assert work.wait(BOUND_S)
        later = []
        # The marks come last of the three, as a condition wakes its waiters in the order they came.
        for count, name in enumerate(("a", "b", "marks"), start=1):
            later.append(pool.submit(call, name))
            until(lambda count=count: own._waiting == count, f"{name} waiting")
        done.set()
        for each in (working, *later):
            each.result(BOUND_S)
    assert order[0] == "marks" and sorted(order[1:]) == ["a", "b"]


def test_ver124_p_what_no_one_looks_at_first_goes_after_a_call_that_comes_just_behind_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A selection asks for the map and the marks at once: the marks, a moment first, held the map
    # up for their whole read.
    monkeypatch.setattr(turn, "GRACE_S", BOUND_S / 2)
    own = Turn(wait_s=BOUND_S)
    order: list[str] = []

    def call(name: str) -> None:
        with own.taken(last=name == "last"):
            order.append(name)

    with ThreadPoolExecutor(1) as pool:
        later = pool.submit(call, "last")
        until(lambda: len(own._free._waiters) == 1, "the last call waiting")  # type: ignore[attr-defined]
        call("view")
        later.result(BOUND_S / 4)
    assert order == ["view", "last"]


def test_ver124_p_a_long_plan_waits_for_the_read_that_works() -> None:
    own, work, done = Turn(wait_s=BOUND_S), threading.Event(), threading.Event()
    with ThreadPoolExecutor(2) as pool:
        first = pool.submit(_worker, own, work, done)
        assert work.wait(BOUND_S)
        plan = pool.submit(own.make_way)
        assert not plan.done()
        done.set()
        first.result(BOUND_S)
        plan.result(BOUND_S)
    assert not own.held


def test_ver124_r_a_long_plan_waits_for_a_call_beside_the_turn_which_waits_for_no_one() -> None:
    # The look at a thousand files took 2.8 s beside a plan, and 0.2 s alone.
    own, work, done = Turn(wait_s=BOUND_S), threading.Event(), threading.Event()

    def beside() -> None:
        with own.beside():
            work.set()
            done.wait(BOUND_S)

    with own.taken(), ThreadPoolExecutor(2) as pool:
        call = pool.submit(beside)
        assert work.wait(BOUND_S), "a call beside the turn waits for the one that holds it"
        own.give()
        plan = pool.submit(own.make_way)
        assert not plan.done()
        with own.taken():
            pass  # no read waits for it
        done.set()
        call.result(BOUND_S)
        plan.result(BOUND_S)


def test_ver124_r_a_call_beside_the_turn_is_made_way_for_no_longer_than_the_bound() -> None:
    # A write may wait on the plan itself, which would then go on by one point a bound.
    own = Turn(wait_s=0.05)
    with own.beside():
        own.make_way()
        assert own._quiet(), "the plan goes on beside a call older than the bound"


def test_ver124_r_a_plan_goes_on_while_a_call_beside_the_turn_waits_for_it() -> None:
    # *Run sweep* waited for the plan, and the plan for *Run sweep*, until the bound passed.
    own, made = Turn(wait_s=BOUND_S), threading.Event()

    def plan() -> None:
        own.make_way()
        made.set()

    with ThreadPoolExecutor(2) as pool, own.beside():
        work = pool.submit(plan)
        with own.apart():
            assert made.wait(BOUND_S / 2), "the plan waits for the call that waits for it"
        work.result(BOUND_S)
        assert not own._quiet(), "after its wait the call is made way for again"


def test_ver124_p_a_call_that_does_not_wait_goes_on_at_once_without_a_turn_that_is_taken() -> None:
    own, work, done = Turn(wait_s=BOUND_S), threading.Event(), threading.Event()
    with ThreadPoolExecutor(1) as pool:
        first = pool.submit(_worker, own, work, done)
        assert work.wait(BOUND_S)
        with own.taken(last=True, waits=False):
            assert not own.held and not first.done()
        done.set()
        first.result(BOUND_S)
    with own.taken(last=True, waits=False):
        assert own.held


def test_ver124_p_a_served_write_looks_at_the_files_in_its_turn_and_runs_beside_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    held: dict[str, bool] = {}

    def noted(name: str) -> Any:  # noqa: ANN401
        return lambda *_, **__: held.setdefault(name, turn.TURN.held) and None

    followed = SimpleNamespace(
        lock=threading.RLock(), catch_up=noted("catch-up"), settle=noted("settle")
    )
    monkeypatch.setattr(app, "_call", noted("write"))
    opened = cast("Opened", SimpleNamespace(project=None, follow=followed))
    context = cast("Any", SimpleNamespace(topics=()))
    app._write_followed(opened, cast("Any", None), ("study", "set"), context, {}, None, None)
    assert held == {"catch-up": True, "write": False, "settle": True}
    assert not turn.TURN.held


def test_ver124_p_a_served_read_works_in_its_turn_and_gives_it_up(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    held: list[bool] = []

    def called(*_: Any, **__: Any) -> None:  # noqa: ANN401
        held.append(turn.TURN.held)
        raise ValueError(Path("."))

    monkeypatch.setattr(app, "_call", called)
    opened = cast("Opened", SimpleNamespace(project=None, follow=Follow()))
    with pytest.raises(ValueError, match=r"\."):
        app._read(opened, "study", "map", cast("Any", None), {}, frozenset())
    assert held == [True]
    assert not turn.TURN.held


@pytest.mark.parametrize(
    ("called", "order"),
    [
        *[
            ((suite, "marks"), (True, False))
            for suite in ("analysis", "continuum", "meso", "physics")
        ],
        (("meso", "map"), (False, False)),
        (("meso", "scene"), (False, True)),
        (("frame", "marks"), (False, True)),
    ],
)
def test_ver124_p_a_click_on_a_map_is_answered_at_its_marks_and_at_the_molecule_last(
    monkeypatch: pytest.MonkeyPatch, called: tuple[str, str], order: tuple[bool, bool]
) -> None:
    # Mol* holds the page as it draws: marks answered after the molecule's scene waited 1 s for it.
    asked: list[tuple[bool, bool]] = []
    taken = turn.TURN.taken

    def noted(*, first: bool = False, last: bool = False) -> Any:  # noqa: ANN401
        asked.append((first, last))
        return taken(first=first, last=last)

    monkeypatch.setattr(turn.TURN, "taken", noted)
    monkeypatch.setattr(app, "_call", lambda *_, **__: None)
    opened = cast("Opened", SimpleNamespace(project=None, follow=Follow()))
    app._read(opened, *called, cast("Any", None), {}, frozenset())
    assert asked == [order]
