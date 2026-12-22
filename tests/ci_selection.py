"""The tests that only CI runs, marked ``ci`` from a recorded list, and the run that records it."""

from __future__ import annotations

import time
from collections import defaultdict
from collections.abc import Iterator, Mapping, Set
from pathlib import Path
from typing import Any

import pytest

LISTED = Path(__file__).with_name("ci_tests.txt")
"""The tests the push gate leaves to CI, a node id without parameters a line."""
LIMIT_S = 1.5
"""What a test may cost in the push gate, with its share of each fixture it shares."""


def _name(item: pytest.Item) -> str:
    return item.nodeid.split("[")[0]


class Marker:
    """Mark each listed test ``ci``, before ``-m`` selects."""

    @pytest.hookimpl(tryfirst=True)
    def pytest_collection_modifyitems(self, items: list[pytest.Item]) -> None:
        listed = set(LISTED.read_text(encoding="utf-8").split())
        for item in items:
            if _name(item) in listed:
                item.add_marker(pytest.mark.ci)


def costly(
    own: Mapping[str, float], shared: Mapping[str, float], users: Mapping[str, Set[str]]
) -> set[str]:
    """Return the tests over ``LIMIT_S``, each shared fixture's time split among its users.

    A test left out leaves its share to the others, so the split is made again until none is over.
    """
    out: set[str] = set()
    while True:
        cost = {test: seconds for test, seconds in own.items() if test not in out}
        for fixture, seconds in shared.items():
            left = users.get(fixture, set()) - out
            for test in left:
                cost[test] += seconds / len(left)
        over = {test for test, seconds in cost.items() if seconds >= LIMIT_S}
        if not over:
            return out
        out |= over


class Recorder:
    """Time each test and each shared fixture, and write the list once every worker has passed."""

    def __init__(self, config: pytest.Config) -> None:
        self.config = config
        self.own: dict[str, float] = defaultdict(float)
        self.shared: dict[str, float] = defaultdict(float)
        self.users: dict[str, set[str]] = defaultdict(set)
        self._within: list[float] = []

    @pytest.hookimpl(wrapper=True)
    def pytest_fixture_setup(self, fixturedef: Any, request: Any) -> Iterator[None]:  # noqa: ANN401
        start = time.perf_counter()
        self._within.append(0.0)
        try:
            return (yield)
        finally:
            took = time.perf_counter() - start
            # Less the fixtures set up inside this one, which count for themselves.
            net = took - self._within.pop()
            if self._within:
                self._within[-1] += took
            if fixturedef.scope == "function":
                self.own[_name(request._pyfuncitem)] += net
            else:
                fixture = f"{fixturedef.baseid}::{fixturedef.argname}"
                self.shared[fixture] = max(self.shared[fixture], net)

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_call(self, item: Any) -> Iterator[None]:  # noqa: ANN401
        start = time.perf_counter()
        try:
            return (yield)
        finally:
            self.own[_name(item)] += time.perf_counter() - start
            for name, found in item._fixtureinfo.name2fixturedefs.items():
                if found and found[-1].scope != "function":
                    self.users[f"{found[-1].baseid}::{name}"].add(_name(item))

    @pytest.hookimpl(optionalhook=True)
    def pytest_testnodedown(self, node: Any) -> None:  # noqa: ANN401
        own, shared, users = node.workeroutput["ci_selection"]
        for test, seconds in own.items():
            self.own[test] += seconds
        for fixture, seconds in shared.items():
            self.shared[fixture] = max(self.shared[fixture], seconds)
        for fixture, tests in users.items():
            self.users[fixture] |= set(tests)

    def pytest_sessionfinish(self, exitstatus: int) -> None:
        output = getattr(self.config, "workeroutput", None)
        if output is not None:
            users = {fixture: sorted(tests) for fixture, tests in self.users.items()}
            output["ci_selection"] = (dict(self.own), dict(self.shared), users)
        elif exitstatus == pytest.ExitCode.OK:
            listed = sorted(costly(self.own, self.shared, self.users))
            LISTED.write_text("".join(f"{test}\n" for test in listed), encoding="utf-8")
