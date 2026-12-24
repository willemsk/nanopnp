"""Work done behind a call answers for what it was made of, and for nothing else (VER-124)."""

from __future__ import annotations

import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

import pytest

from nanopnp.gui.web.behind import Behind, SupersededError
from tests.gui.gui_server import until

BOUND_S = 30.0

type _Make = Callable[[Callable[[], None]], str]


class _Gate:
    """Work that says when it began and ends, at its next step, once it is let go."""

    def __init__(self, value: str) -> None:
        self.began, self.go, self.ended = (threading.Event() for _ in range(3))
        self._value = value

    def __call__(self, step: Callable[[], None]) -> str:
        self.began.set()
        assert self.go.wait(BOUND_S)
        try:
            step()
        finally:
            self.ended.set()
        return self._value


def _at_once(value: str) -> _Make:
    return lambda _step: value


def test_ver124_r_an_answer_late_for_an_older_basis_is_never_given_for_the_newer() -> None:
    work: Behind[str] = Behind()
    old, new = _Gate("old"), _Gate("new")
    told: list[str] = []
    assert work.ask("sweep", 1, old, wait_s=0.0, told=lambda: told.append("old")) is None
    assert old.began.wait(BOUND_S)
    assert work.ask("sweep", 2, new, wait_s=0.0, told=lambda: told.append("new")) is None
    old.go.set()
    assert old.ended.wait(BOUND_S)
    assert work.ask("sweep", 2, new, wait_s=0.0, told=lambda: told.append("new")) is None
    # Told of the older work's end too, a page would read once more for nothing.
    assert told == []
    new.go.set()
    until(lambda: told == ["new"], "the newer work's end")
    assert work.ask("sweep", 2, _at_once("made again"), wait_s=0.0) == "new"


def test_ver124_r_a_call_that_waits_on_work_given_up_is_told_to_ask_again() -> None:
    work: Behind[str] = Behind()
    held = _Gate("held")
    with ThreadPoolExecutor(1) as pool:
        waits = pool.submit(work.ask, "sweep", 1, held)
        assert held.began.wait(BOUND_S)
        work.drop("sweep")
        held.go.set()
        with pytest.raises(SupersededError):
            waits.result(BOUND_S)
    # What was dropped is made anew, though it is made of the same.
    assert work.ask("sweep", 1, _at_once("anew")) == "anew"


def test_ver124_r_the_last_answer_of_the_same_basis_stands_until_the_next_is_known() -> None:
    work: Behind[str] = Behind()
    told: list[int] = []
    assert work.ask("sweep", 1, _at_once("first"), stamp=0) == "first"
    second = _Gate("second")
    for _ in range(2):
        found = work.ask("sweep", 1, second, stamp=1, wait_s=0.0, told=lambda: told.append(1))
        assert found == "first"
    # Another basis has nothing to give yet, and who waited for the first's hears of its end.
    assert work.ask("sweep", 2, _at_once("other"), stamp=1, wait_s=0.0) in (None, "other")
    second.go.set()
    until(lambda: bool(told), "the end of the work that took its place")
    assert work.ask("sweep", 2, _at_once("again"), stamp=1) == "other"


def test_ver124_r_a_caller_that_waited_is_not_told_and_a_failure_is_raised_to_each() -> None:
    # Told of an answer it already gave, a page would read the same again.
    work: Behind[str] = Behind()
    told: list[int] = []

    def failing(_step: Callable[[], None]) -> str:
        raise RuntimeError("broken")

    whole = work.ask("sweep", 1, _at_once("whole"), wait_s=BOUND_S, told=lambda: told.append(1))
    assert whole == "whole"
    for _ in range(2):
        with pytest.raises(RuntimeError, match="broken"):
            work.ask("sweep", 2, failing, wait_s=BOUND_S, told=lambda: told.append(2))
    assert told == []
