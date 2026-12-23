"""Whether a write names the topics by which each answer it changes is read again.

A component test names a write's topics itself, so that the server names them is checked here: a
write that names too few leaves every other open view on what it showed before.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from typing import Any

from nanopnp.gui.workbench.interface import Arrays, Context

type Call = Callable[[Context], object]


def formed(side: Any, item: str, tool: str) -> Call:  # noqa: ANN401 - any suite's side
    """Return the read of ``tool``'s form and state, which the page makes on the tool's topics."""

    def read(context: Context) -> object:
        (entry,) = [each for each in side.tools(context) if each["id"] == tool]
        states = side.states(context, item)[tool] if hasattr(side, "states") else None
        return {"topics": entry["topics"], "form": side.pane(context, item, tool), "state": states}

    return read


def _answer(value: object) -> tuple[frozenset[str], bytes]:
    if isinstance(value, Arrays):
        topics: Any = value.head["topics"]
        return frozenset(topics), value.encode()
    assert isinstance(value, dict)
    return frozenset(value["topics"]), json.dumps(value, sort_keys=True).encode()


def redrawn(context: Callable[[], Context], reads: Mapping[str, Call], write: Call) -> set[str]:
    """Return the names of the ``reads`` whose answers ``write`` changed.

    Fails where the write names none of the topics on which such an answer, as it stood before the
    write, is read again.
    """
    before = {name: _answer(read(context())) for name, read in reads.items()}
    call = context()
    write(call)
    changed = {name for name, read in reads.items() if _answer(read(context())) != before[name]}
    unheard = {name for name in changed if before[name][0].isdisjoint(call.topics)}
    assert unheard == set(), f"changed, and not read again on {call.topics}"
    return changed
