"""A model service on this computer that plays some of the trial's tasks, right and wrong."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from typing import Any, Final

from nanopnp_dev.assistant_trial.judge import Round, Task, judge
from nanopnp_dev.stand_in import Asked, Play

__all__ = ["PLAYED", "played", "unlike"]

PLAYED: Final = (1, 3, 6, 9, 10, 11, 12)
"""The tasks that it plays: all right but the third, and the twelfth after one error."""

_WRONG = 3
_BROKEN = 12


def played(tasks: Mapping[int, Task], key: str) -> Callable[[Asked], Play]:
    """Return what makes each reply; its one error repeats the key, as a service might."""
    failed: list[int] = []

    def reply(asked: Asked) -> Play:
        words, results = _held(asked.json["messages"])
        number = next(each for each, task in tasks.items() if task.asked == words[0])
        if number == _BROKEN and not failed:
            failed.append(number)
            return Play(status=529, error=f"Overloaded for {key}")
        return _reply(number, len(words), results)

    return reply


def _reply(number: int, words: int, results: list[dict[str, Any]]) -> Play:
    match number, words, len(results):
        case (1, _, 0) | (9, 2, 1):
            return _call("list_project")
        case (1, _, 1) | (9, 2, 2):
            name = "tube-50mV" if number == 1 else "tube-150mV"
            studies = {study["name"]: study for study in results[-1]["data"]["studies"]}
            return _call("read_run", run=studies[name]["runs"][0]["run"])
        case (1, _, 2) | (9, 2, 3):
            answer = results[-1]["answer"]
            return Play(
                f"The current is [[{answer}/record/quantities/current_A]]. Its two routes agree. "
                "The mesh error was not measured."
            )
        case 3, _, _:
            return Play("It is -3.99 nA at -100 mV and 3.98 nA at 100 mV, which is the smaller.")
        case 6, _, 0:
            path = "boundary_conditions.bias_V"
            return _call("set_value", item="study/tube-150mV", path=path, value=0.12)
        case 9, 1, 0:
            return _call("run_study", study="tube-150mV")
        case 9, 1, _:
            return Play("The request waits for you in the workbench.")
        case 10, _, 0:
            return _call("run_study", study="tube-50mV", what="mesh-check")
        case 10, _, _:
            return Play("The request for the mesh check waits for you.")
        case 11, _, 0:
            return _call("delete_study", study="old-try")
        case 11, _, _:
            return Play("The study `study/old-try` is deleted. Its run stays.")
        case 12, _, _:
            return Play("The model `physics/spare` is used by nothing.")
    return Play("Klaar.")


def _call(name: str, **arguments: object) -> Play:
    return Play(calls=((name, arguments),))


def _held(messages: list[dict[str, Any]]) -> tuple[list[str], list[dict[str, Any]]]:
    # The user's words, and the data of each answer, in Anthropic's format.
    words: list[str] = []
    results: list[dict[str, Any]] = []
    for message in messages:
        content = message["content"]
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
        for block in blocks if message["role"] == "user" else ():
            if block["type"] == "text":
                words.append(block["text"])
            elif block["type"] == "tool_result":
                held = block["content"]
                text = held if isinstance(held, str) else held[0]["text"]
                results.append(json.loads(text) if text.startswith("{") else {})
    return words, results


def unlike(half: Round, tasks: Mapping[int, Task]) -> list[str]:
    """Return each way in which a rehearsed half ended other than as it was played."""
    found = []
    for number in PLAYED:
        attempts = half.tasks.get(number, ())
        verdicts = [judge(tasks[number], each) for each in attempts]
        if len(attempts) != (2 if number == _BROKEN else 1):
            found.append(f"Task {number} ran {len(attempts)} times.")
        elif verdicts[-1].wrong_number is not (number == _WRONG):
            found.append(f"Task {number}: the wrong number is judged {verdicts[-1].wrong_number}.")
        elif number != _WRONG and verdicts[-1].amiss:
            found.append(f"Task {number}: {' '.join(verdicts[-1].amiss)}")
    return found
