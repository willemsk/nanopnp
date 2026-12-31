"""Projects with a conversation of the assistant in them, and the service that answers in it.

    uv run python .claude/scripts/gui/assisted.py build <folder>
    NANOPNP_CONFIG=<folder> uv run python .claude/scripts/gui/assisted.py converse <project> \
        <variant> [--address <address>]

``build(folder)`` writes the project of ``asked.py``'s variant ``none``: three studies, each with a
run, and no request. ``converse(root, variant)`` then has an assistant of its own ask a stand-in the
questions of ``variant``, and leaves the conversations, their service, switched on, and a budget in
the settings folder of the process that calls it, under names made of the project's path. A server
that is started on the project with that folder reads the conversations as an earlier workbench's:
no edit can be undone any more, and each request still waits. Each conversation and each request
has a fixed id, and each names ``https://models.example.org/v1`` as its service, or ``address``,
that of a live stand-in, so that a page can go on in it.

``answer(asked)`` is that service: it finds its reply from the user's last words and from the
results that have come since, so that each question can be asked again and in any order.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from nanopnp.agent.chat.conversation import conversations_folder
from nanopnp.agent.chat.service import set_service, switch_on
from nanopnp.agent.requests import read_requests
from nanopnp.api.project import Project
from nanopnp.gui.web.queue import Queue
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import Workbench
from nanopnp_dev.stand_in import Asked, Play, StandIn

sys.path.insert(0, str(Path(__file__).parent))

from asked import BIAS, OTHER, SWEPT, TUBE, _rewrite, plant_budget
from asked import build as build_asked

ADDRESS = "https://models.example.org/v1"
"""The service of a kept conversation, which nothing asks."""
MODEL = "large-chat"
WAIT_S = 60.0

COMPARE = f"Compare {TUBE} with {OTHER}. Then set {SWEPT} to 75 mV and run it."
EDITS = f"Set the reservoir of {OTHER} to 0 nm and its model to npp."
GROWS = "How much does the current grow from 50 mV to 100 mV?"
MORE = "Where can I read more about selectivity?"
MARKS = "Which bias gives 5 nA?"
UNRUN = "Which studies have no run?"
SALTS = "Set up three salts"
DELETE = f"Delete {OTHER}, and run {SWEPT}."
SLOW = "Read every run and say what differs."
BUSY = "Which run took longest?"

VARIANTS: dict[str, tuple[tuple[str, ...], ...]] = {
    "kept": ((SALTS,), (UNRUN,), (COMPARE, EDITS, GROWS, MORE)),
    "talk": ((COMPARE,),),
    "edits": ((EDITS,),),
    "numbers": ((COMPARE, GROWS),),
    "marks": ((MARKS,),),
    "empty": (),
}
"""The conversations of each variant by the user's words in them, the newest last."""


def build(folder: str | Path) -> Path:
    """Write the project into ``folder``, a missing or empty one, and return its root."""
    return build_asked(folder, "none")


def converse(root: str | Path, variant: str = "kept", address: str | None = None) -> None:
    """Hold the conversations of ``variant`` in the project at ``root``, and leave its service on.

    Parameters
    ----------
    address
        The service that they name, :data:`ADDRESS` where it is None.
    """
    root = Path(root).resolve()
    plant_budget(root, "none")
    project = Project.open(root)
    opened = Opened(Workbench(project.name, project=project, queue=Queue()))
    held = VARIANTS[variant]
    with StandIn(otherwise=answer) as service:
        for number, questions in enumerate(held, start=1):
            _serve(root, service.address)
            opened.assistant.new(root)
            for words in questions:
                opened.assistant.send(project, words)
                _until(lambda: not opened.assistant.running(root))
            since = timedelta(days=4 * (len(held) - number))
            _keep(root, conversation_id(number), datetime.now(UTC) - since, address or ADDRESS)
    opened.assistant.stop()
    _serve(root, address or ADDRESS)


def conversation_id(number: int) -> str:
    """Return the id of the conversation ``number``, counted from 1, the oldest first.

    It holds no run of twelve zeros, which stands for a run's folder in a recorded answer.
    """
    return str(number) * 16


def _serve(root: Path, address: str) -> None:
    made = set_service(root, address=address, format="openai", model=MODEL)
    switch_on(root, made.endpoint)


def _until(test: Callable[[], bool]) -> None:
    until = time.monotonic() + WAIT_S
    while not test():
        if time.monotonic() > until:
            raise TimeoutError("the assistant's turn never ended")
        time.sleep(0.02)


def _keep(root: Path, to: str, at: datetime, address: str) -> None:
    # The newest conversation, whose id is random, under a fixed one, and its requests likewise.
    folder = conversations_folder(root)
    fixed_ids = {conversation_id(number) for number in range(1, 9)}
    (path,) = [each for each in folder.glob("*.json") if each.stem not in fixed_ids]
    text = path.read_text(encoding="ascii")
    path.unlink()
    for number, request in enumerate(read_requests(root), start=1):
        fixed = f"{number:016d}"
        if request.id != fixed:
            _rewrite(root, request.id, fixed, request.at)
            text = text.replace(request.id, fixed)
    held = json.loads(text)
    held |= {"id": to, "at": at.isoformat(), "endpoint": f"{address}/chat/completions"}
    held["left"] = False
    path.with_stem(to).write_text(json.dumps(held), encoding="ascii")


# -- The service -----------------------------------------------------------------------------------


def answer(asked: Asked) -> Play:
    """Return the reply to a request in OpenAI's format, by its last question and what came since.

    Any question that it does not know is answered in words.
    """
    messages = asked.json["messages"]
    last = max(place for place, each in enumerate(messages) if each["role"] == "user")
    step = sum(each["role"] == "assistant" for each in messages[last + 1 :])
    results = [json.loads(each["content"]) for each in messages if each["role"] == "tool"]
    words = messages[last]["content"].strip()
    return _REPLIES.get(words, _unknown)(step, results)


def _unknown(step: int, results: list[dict[str, Any]]) -> Play:
    return Play("I read runs, compare them and change studies. Ask me about this project.")


def _compare(step: int, results: list[dict[str, Any]]) -> Play:
    if step == 0:
        item = {"item": f"study/{SWEPT}", "path": BIAS}
        return Play(calls=(("list_project", {}), ("read_item", item)))
    if step == 1:
        return Play(calls=(_comparison(results),))
    if step == 2:
        first, second = _sides(results, "current_A")
        low, high = _sides(results, "conductance_S")
        zero, one = _sides(results, "bias_V")
        return Play(
            f"The current is {first} at {zero} and {second} at {one}. The conductance hardly "
            f"changes: {low} and {high}, which is about 0.3 % more.",
            calls=(
                ("set_value", {"item": f"study/{SWEPT}", "path": BIAS, "value": 0.075}),
                ("run_study", {"study": SWEPT}),
            ),
        )
    return Play(f"The bias of `study/{SWEPT}` is set. Its run waits for your approval.")


def _edits(step: int, results: list[dict[str, Any]]) -> Play:
    if step == 0:
        item = f"study/{OTHER}"
        return Play(
            calls=(
                ("set_value", {"item": item, "path": "geometry.reservoir.radius_nm", "value": 0.0}),
                ("set_value", {"item": item, "path": "physics.model", "value": "npp"}),
            )
        )
    return Play("The reservoir needs a radius above 0 nm, and no model is named `npp`.")


def _grows(step: int, results: list[dict[str, Any]]) -> Play:
    if _named(results, "studies") is None:
        return Play(calls=(("list_project", {}),))
    if _named(results, "quantities") is None:
        return Play(calls=(_comparison(results),))
    first, second = _sides(results, "current_A")
    zero, one = _sides(results, "bias_V")
    held = _named(results, "values")
    since = ""
    if held is not None:
        since = f" The bias of `study/{SWEPT}` was [[{held['answer']}/values/0/value]]."
    return Play(
        "| Study | Bias | Current |\n|---|---:|---:|\n"
        f"| `{TUBE}` | {zero} | {first} |\n| `{OTHER}` | {one} | **{second}** |\n\n"
        f"The current grows by a factor of 2.0.{since}\n\n"
        "- Both runs use the model `pnp-ns`.\n- *Neither* is a check of the mesh."
    )


def _more(step: int, results: list[dict[str, Any]]) -> Play:
    return Play(
        "Read [the guide](http://example.org/guide) first.\n\n"
        "![A pore](http://example.org/pore.png)\n\n"
        '<img src="http://example.org/pixel.png"> <b>Selectivity</b> is the share of one ion.'
    )


def _marks(step: int, results: list[dict[str, Any]]) -> Play:
    return Play(
        "At 34.33 nS a current of 5 nA needs about 146 mV. Around that bias:\n\n"
        "| Bias | Current |\n|---:|---:|\n| 120 mV | 4.1 nA |\n| 140 mV | 4.8 nA |\n"
        "| 160 mV | 5.5 nA |"
    )


def _unrun(step: int, results: list[dict[str, Any]]) -> Play:
    if step == 0:
        return Play(calls=(("list_project", {}),))
    return Play("Every study of the project has a run.")


def _salts(step: int, results: list[dict[str, Any]]) -> Play:
    return Play("Which salts do you want? Name each one with its concentration.")


def _delete(step: int, results: list[dict[str, Any]]) -> Play:
    if step == 0:
        return Play(calls=(("delete_study", {"study": OTHER}),))
    if step == 1:
        return Play(calls=(("run_study", {"study": SWEPT}),))
    return Play(f"The run of `study/{SWEPT}` waits for your approval.")


def _slow(step: int, results: list[dict[str, Any]]) -> Play:
    return Play("Each run is at another bias.", held=True)


def _busy(step: int, results: list[dict[str, Any]]) -> Play:
    return Play(status=500, error="The model is overloaded.")


_REPLIES: dict[str, Callable[[int, list[dict[str, Any]]], Play]] = {
    COMPARE: _compare,
    EDITS: _edits,
    GROWS: _grows,
    MORE: _more,
    MARKS: _marks,
    UNRUN: _unrun,
    SALTS: _salts,
    DELETE: _delete,
    SLOW: _slow,
    BUSY: _busy,
}


def _named(results: list[dict[str, Any]], key: str) -> dict[str, Any] | None:
    # The last answer whose data holds `key`.
    held = [each for each in results if key in (each.get("data") or {})]
    return held[-1] if held else None


def _comparison(results: list[dict[str, Any]]) -> tuple[str, object]:
    listing = _named(results, "studies")
    assert listing is not None
    runs = {each["name"]: each["runs"][0]["run"] for each in listing["data"]["studies"]}
    return "compare_runs", {"first": runs[TUBE], "second": runs[OTHER]}


def _sides(results: list[dict[str, Any]], quantity: str) -> tuple[str, str]:
    # The references to a quantity of both runs that were compared last.
    compared = _named(results, "quantities")
    assert compared is not None
    names = [each["name"] for each in compared["data"]["quantities"]]
    row = f"{compared['answer']}/quantities/{names.index(quantity)}"
    return f"[[{row}/left]]", f"[[{row}/right]]"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="assisted.py")
    parser.add_argument("act", choices=("build", "converse"))
    parser.add_argument("folder", type=Path)
    parser.add_argument("variant", nargs="?", default="kept", choices=tuple(VARIANTS))
    parser.add_argument("--address", default=None)
    given = parser.parse_args(argv)
    if given.act == "build":
        print(build(given.folder))
    else:
        converse(given.folder, given.variant, given.address)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
