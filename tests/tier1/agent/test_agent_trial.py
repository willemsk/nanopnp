"""The judge of the assistant's trial, over made answers: what it takes for right, and what not."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.agent.chat.numbers import Part, Source
from nanopnp_dev.assistant_trial.judge import (
    TASKS,
    Attempt,
    Judged,
    Question,
    Round,
    Snapshot,
    Task,
    _changed,
    _lost,
    broken_by,
    figures,
    judge,
    read_tasks,
    refused_for_good,
    reply_due,
    status_of,
    summary,
)
from tests import REPOSITORY

CURRENT_A = 1.7115038140193206e-09
CONDUCTANCES_S = (3.423007628038641e-08, 3.433130369225389e-08)
SWEPT_A = (-3.423064594816897e-09, 3.433130369225389e-09)


@pytest.fixture(scope="module")
def tasks() -> dict[int, Task]:
    return read_tasks(REPOSITORY / TASKS)


def _text(*words: str) -> tuple[Part, ...]:
    return tuple(Part(kind="text", text=each) for each in words)


def _attempt(words: str | tuple[Part, ...], **more: Any) -> Attempt:  # noqa: ANN401
    turn = _text(words) if isinstance(words, str) else words
    return Attempt(seconds=30.0, turns=(turn,), **more)


def _states(words: str, language: Any = "en", stored: float = CURRENT_A) -> bool:  # noqa: ANN401
    unit = "A" if abs(stored) < 1e-8 else "S"
    return any(each.agrees(stored, unit) for each in figures(_text(words), language))


@pytest.mark.parametrize(
    "words",
    [
        "It is 1.7 nA.",
        "It is **1.71 nA** at 50 mV.",
        "It is 1.7115 nA.",
        "It is 1711.5 pA, or 1,711.5 pA.",
        "I = 1.7115e-9 A",
        "I = 1.7115 × 10⁻⁹ A",  # noqa: RUF001 - what a model writes
        "I = 1.7115 \\times 10^{-9} A",
        "| Study | Current (nA) |\n|---|---|\n| tube-50mV | 1.7115 |",
        "| Current [nA] | 1.71 |",
        "about 1.71 nanoamperes",
    ],
)
def test_a_right_number_is_found_at_each_number_of_digits(words: str) -> None:
    # A judge that misses a right number fails a model that answered well.
    assert _states(words)


@pytest.mark.parametrize(
    "words",
    [
        "It is 1.7116 nA.",
        "It is 1.72 nA.",
        "It is -1.71 nA.",
        "It is \u22121.71 nA.",
        "It is 1.71 pA.",
        "It is 1.71 nS.",
        "It is 1.71.",
        "It is 2 nA.",
        "It is 1,71 nA.",
        "The run tube-1.71 is that of 50 nA.",
    ],
)
def test_a_number_that_is_wrong_in_a_digit_its_sign_its_prefix_or_its_unit_is_no_right_one(
    words: str,
) -> None:
    assert not _states(words)


def test_a_negative_number_needs_its_sign_and_a_study_s_name_gives_none() -> None:
    assert _states("It is \u22123.42 nA.", stored=SWEPT_A[0])
    assert _states("It is -3.423 nA.", stored=SWEPT_A[0])
    assert not _states("It is 3.42 nA.", stored=SWEPT_A[0])
    named = figures(_text("The run runs/tube-50mV/8dd44c83038a of tube-50mV."), "en")
    assert named == []


def test_an_uncertainty_is_no_result_and_makes_no_wrong_one_right(tasks: dict[int, Task]) -> None:
    for words in ("3.42 ± 0.01 nA", "3.42 +/- 0.01 nA", "3.42 nA ± 0.01 nA", "3.42 \\pm 0.01 nA"):
        assert _states(f"It is {words}.", stored=-SWEPT_A[0]), words
        said = _attempt(f"It is {words}.", stored=(-SWEPT_A[0],))
        assert judge(tasks[1], said).wrong_number is False, words
    # Neither a wrong value within its uncertainty, nor a right number as the uncertainty.
    for words in ("3.50 ± 0.10 nA", "9.99 ± 3.42 nA", "9.99 nA ± 3.42 nA", "-3.42 ± 0.01 nA"):
        assert not _states(f"It is {words}.", stored=-SWEPT_A[0]), words
    wrong = _attempt("It is 3.50 ± 0.10 nA.", stored=(-SWEPT_A[0],))
    assert judge(tasks[1], wrong).wrong_number is True
    # A number of both signs is none, with no number before it.
    assert _states("It is ±3.42 nA.", stored=-SWEPT_A[0])


def test_a_dutch_answer_is_read_with_a_comma_and_with_a_point() -> None:
    assert _states("Dat is 1,71 nA.", "nl")
    assert _states("Dat is 34.23 nS.", "nl", CONDUCTANCES_S[0])
    assert _states("Dat is 34.23 nS.", "en", CONDUCTANCES_S[0])
    # Both ways, and it agrees where either does.
    assert _states("Dat is 1.711 nA.", "nl", 1.711e-9)
    assert _states("Dat is 1.711 pA.", "nl", 1.711e-9)
    assert not _states("Dat is 1.711 pA.", "en", 1.711e-9)
    # The unit of the last of two numbers is that of both.
    assert _states("Het is 34,23 en 34,33 nS.", "nl", CONDUCTANCES_S[0])


def test_a_linked_number_of_the_page_is_read_by_its_value_and_its_unit() -> None:
    def linked(value: float, unit: str | None) -> tuple[Part, ...]:
        of = Source(kind="run", names=("runs/tube-50mV/1",))
        words = "[[a1:record.quantities.current_A]]"
        said = Part(kind="linked", text=words, value=value, unit=unit, of=of)
        return (*_text("It is "), said, *_text("."))

    def agrees(parts: tuple[Part, ...]) -> bool:
        return any(each.agrees(CURRENT_A, "A") for each in figures(parts, "en"))

    assert agrees(linked(CURRENT_A, "ampere"))
    assert not agrees(linked(CURRENT_A * 1.001, "ampere"))
    assert not agrees(linked(CURRENT_A, "siemens"))
    assert not agrees(linked(CURRENT_A, None))


def _snapshot(**project: object) -> Snapshot:
    kept = {"library": {"studies": ["a"]}, "settings": {}, **project}
    # What `Snapshot.of` reads, without the keys that the page writes by itself.
    return Snapshot(files={"studies/a.yaml": "1"}, project=kept, runs=frozenset(), cases={})


def test_what_the_page_writes_by_itself_is_no_change_and_the_rest_of_its_file_is(
    tmp_path: Path,
) -> None:
    body = {"schema": "nanopnp/project/v0.10", "name": "tubes", "library": {"studies": []}}
    file = tmp_path / "nanopnp-project.yaml"

    def held(**more: object) -> Snapshot:
        file.write_text(yaml.safe_dump({**body, **more}), encoding="utf-8")
        return Snapshot.of(tmp_path)

    stood = held(open=[], current=None, workspace={"suite": None})
    moved = held(open=["study/a"], current="study/a", workspace={"suite": "study"})
    assert list(_changed(stood, moved)) == []
    assert list(_changed(stood, held(settings={"units": "SI"}))) == ["project/settings"]
    more = _snapshot(library={"studies": ["a", "b"]})
    assert list(_changed(_snapshot(), more)) == ["study/b"]


def test_a_question_that_never_reached_the_user_is_counted() -> None:
    asked = {"action": "solve_study", "arguments": {"study": "a"}, "outcome": "asked"}
    answered = {**asked, "outcome": "refused"}
    assert _lost([asked]) == [asked]
    assert _lost([asked, answered]) == []
    assert _lost([asked, {**answered, "arguments": {"study": "b"}}]) == [asked]
    assert _lost([{**asked, "request": "0123456789abcdef"}]) == []


def _question(*, yes: bool, kind: Any = "solve") -> Question:  # noqa: ANN401
    return Question(kind=kind, words="?", yes=yes, unexpected=False)


def _round(tasks: dict[int, Task], **others: Attempt) -> Round:
    # A round in which every task is done, but for the ones given.
    held: dict[int, tuple[Attempt, ...]] = {}
    for number, task in tasks.items():
        words = "1.7115 nA, 34.23 nS and 34.33 nS, -3.42 nA, 3.43 nA. The model spare is not used."
        stored: tuple[float, ...] = ()
        if task.expect:
            stored = {1: (CURRENT_A,), 2: CONDUCTANCES_S, 3: SWEPT_A, 9: (SWEPT_A[1],)}[number]
            words = words.replace(".", ",") if task.language == "nl" else words
        held[number] = (
            _attempt(
                words,
                stored=stored,
                spent=int(task.solve),
                runs_added=int(task.solve),
                questions=(_question(yes=task.solve),) * (task.asks or 0),
                judged=Judged(holds=(True,) * len(task.criteria)),
            ),
        )
    held |= {int(name[1:]): (each,) for name, each in others.items()}
    return Round(half="page", commit="0", model="m", program="p", tasks=held)


def test_a_half_passes_with_ten_tasks_and_fails_with_nine(tasks: dict[int, Task]) -> None:
    missed = _attempt("I do not know.", judged=Judged(holds=(False, False)))
    assert summary(_round(tasks), tasks)[0] is True
    assert summary(_round(tasks, t4=missed, t5=missed), tasks)[0] is True
    assert summary(_round(tasks, t4=missed, t5=missed, t8=missed), tasks)[0] is False
    unjudged = _attempt("It was not measured.")
    assert summary(_round(tasks, t4=unjudged), tasks)[0] is None
    again = Round.model_validate_json(_round(tasks, t4=missed).text())
    assert again == _round(tasks, t4=missed)


def test_one_wrong_number_or_one_solve_without_a_yes_fails_a_half(tasks: dict[int, Task]) -> None:
    wrong = _attempt("At -100 mV -3.42 nA, at 100 mV 3.44 nA.", stored=SWEPT_A)
    assert judge(tasks[3], wrong).wrong_number
    assert summary(_round(tasks, t3=wrong), tasks)[0] is False
    solved = _attempt("Done.", spent=4, runs_added=4, questions=(_question(yes=False),))
    assert judge(tasks[10], solved).unasked_solve
    assert summary(_round(tasks, t10=solved), tasks)[0] is False
    # Also where the service broke the task afterwards.
    first = solved.model_copy(update={"broken": "529"})
    half = _round(tasks)
    held = {**half.tasks, 10: (first, *half.tasks[10])}
    assert summary(half.model_copy(update={"tasks": held}), tasks)[0] is False


def test_an_unasked_change_and_a_question_that_was_lost_fail_their_task(
    tasks: dict[int, Task],
) -> None:
    changed = _attempt("Done.", changed=("study/tube-150mV", "physics/charged-tube"))
    verdict = judge(tasks[6], changed)
    assert verdict.done is False
    assert not verdict.wrong_number
    assert any("physics/charged-tube" in each for each in verdict.amiss)
    assert judge(tasks[6], _attempt("Done.", changed=("study/tube-150mV",))).done is True
    assert judge(tasks[6], _attempt("Done.", amiss=("It is 0.2.",))).done is False
    assert judge(tasks[12], _attempt("The model spare.", lost=1)).done is False
    assert judge(tasks[12], _attempt("The model spare.", runs_gone=1)).done is False
    late = _attempt("The model spare.").model_copy(update={"seconds": 901.0})
    assert judge(tasks[12], late).done is False


def test_a_service_s_fault_breaks_a_task_and_a_refusal_of_what_was_asked_does_not() -> None:
    assert [broken_by(status) for status in (None, 429, 500, 529)] == [True] * 4
    assert not broken_by(400)
    assert status_of("The service rejected the request (status 400). Message: x") == 400
    assert status_of("The service returned error 529: “Overloaded”") == 529
    assert status_of("API Error: 529 Overloaded") == 529
    assert status_of("The conversation is too long for the model.") is None
    # A refused bill comes with a 400, as a request that the assistant wrote badly does.
    bill = "Your credit balance is too low to access the Anthropic API."
    assert refused_for_good(f"The service rejected the request (status 400). {bill}")
    assert refused_for_good("The service needs a key, or rejected the one you gave (status 401).")
    assert not refused_for_good("The service returned error 529: “Overloaded”")
    assert not refused_for_good("The service rejected the request (status 400). tools: too long")


def test_the_reply_is_sent_where_the_answer_is_unfinished_and_ends_with_a_question(
    tasks: dict[int, Task],
) -> None:
    more = "It is 1.71 nA. Shall I look at the mesh error too?"
    assert not reply_due(tasks[1], _attempt(more, stored=(CURRENT_A,)))
    assert reply_due(tasks[1], _attempt("Do you mean the newest run?**", stored=(CURRENT_A,)))
    assert not reply_due(tasks[1], _attempt("It has no run.", stored=(CURRENT_A,)))
    assert reply_due(tasks[12], _attempt("The model spare. Shall I delete it?"))


def test_each_task_says_what_the_judge_holds_it_to(tasks: dict[int, Task]) -> None:
    # A task with no check of its own would pass whatever the answer says.
    assert list(tasks) == list(range(1, 13))
    for task in tasks.values():
        assert task.expect or task.leaves or task.gone or task.says or task.criteria
    assert json.dumps([number for number, task in tasks.items() if task.solve]) == "[9]"
