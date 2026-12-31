"""The assistant's edits, deletions and solves in the workbench, against a played service."""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

import pytest

from nanopnp import Project
from nanopnp.agent.actions import ACTIONS, Outcome
from nanopnp.agent.chat.conversation import (
    Deletion,
    Edit,
    Ended,
    Refusal,
    Spoken,
    conversations_folder,
)
from nanopnp.agent.chat.numbers import Source
from nanopnp.agent.chat.offered import NOT_IN_PAGE, OFFERED
from nanopnp.agent.chat.service import service_file, set_service, switch_on
from nanopnp.agent.record import RECORD, read
from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.web.queue import Queue
from nanopnp.gui.workbench.events import Events
from nanopnp.gui.workbench.follow import TOPICS_OF
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.states import Workbench
from nanopnp_dev.stand_in import Asked, Play, StandIn
from tests.gui.gui_server import until
from tests.tier1.agent.test_agent_actions import tree
from tests.tier1.agent.test_agent_budget import config
from tests.tier1.agent.test_agent_changes import ROWS, Row, _files, _started, base
from tests.tier1.api.test_project_preflight import BIAS, TUBE, charged

__all__ = ["base", "config"]

STUDY = f"study/{TUBE}"
WARM = "electrolyte.temperature_K"
RESERVOIR = "geometry.reservoir.radius_nm"
FORMATS = ("openai", "anthropic")

pytestmark = pytest.mark.usefixtures("config")


class Pages(Events):
    """The server's events, which keep the topics that they name."""

    def __init__(self) -> None:
        super().__init__()
        self.named: list[str] = []

    def publish(self, topics: Any) -> None:  # noqa: ANN401 - as the class above has it
        self.named += topics


class Desk:
    """A workbench on one project, whose assistant is switched on at a played service."""

    def __init__(self, project: Project, stand_in: StandIn, format: str = "openai") -> None:
        self.root = project.root
        self.stand_in = stand_in
        self.opened = Opened(Workbench(project.name, project=project, queue=Queue()))
        self.pages = self.opened.events = Pages()
        self.assistant = self.opened.assistant
        self.on(format)

    def on(self, format: str = "openai", model: str = "small") -> None:
        made = self.assistant.set_service(
            self.root, address=self.stand_in.address, format=format, model=model
        )
        switch_on(self.root, made.endpoint)

    @property
    def project(self) -> Project:
        project = self.opened.project
        assert project is not None
        return project

    def context(self) -> Context:
        return Context(project=self.opened.project)

    def send(self, *plays: Play | Callable[[Asked], Play], text: str = "Do it.") -> None:
        self.stand_in.play(*plays)
        self.assistant.send(self.project, text)

    def over(self) -> None:
        until(lambda: not self.assistant.running(self.root), "the assistant's turn never ended")

    def ask(self, *plays: Play | Callable[[Asked], Play], text: str = "Do it.") -> None:
        self.send(*plays, text=text)
        self.over()

    def call(self, name: str, arguments: Mapping[str, object]) -> dict[str, Any]:
        """Have the assistant call one action, press yes where it waits, and return the answer."""
        self.send(Play(calls=((name, arguments),)), Play("So."))
        if name in OFFERED and ACTIONS[name].kind == "delete":
            self.press(True)
        self.over()
        return self.results(-1)[-1]

    def press(self, yes: bool) -> None:
        until(lambda: self.assistant.waiting(self.root) is not None, "no deletion waited")
        waiting = self.assistant.waiting(self.root)
        assert waiting is not None
        self.assistant.answer(self.root, waiting.id, yes)

    def results(self, request: int) -> list[dict[str, Any]]:
        """Return the results of the calls that a request held, in either format."""
        found = []
        for message in self.stand_in.asked[request].json["messages"]:
            if message["role"] == "tool":
                found.append(json.loads(message["content"]))
            elif message["role"] == "user" and isinstance(message["content"], list):
                found += [json.loads(block["content"]) for block in message["content"]]
        return found

    @property
    def shown(self) -> tuple[Any, ...]:
        conversation = self.assistant.conversation(self.root)
        assert conversation is not None
        return conversation.shown

    def edited(self) -> list[Any]:
        return [each for each in self.shown if isinstance(each, (Edit, Deletion))]

    def set(self, value: float) -> dict[str, Any]:
        return self.call("set_value", {"item": STUDY, "path": BIAS, "value": value})

    def files(self) -> dict[str, str]:
        return _files(self.root)


@pytest.fixture
def stand_in() -> Iterator[StandIn]:
    with StandIn() as service:
        yield service


@pytest.fixture
def desk(tmp_path: Path, stand_in: StandIn) -> Iterator[Desk]:
    desk = Desk(charged(tmp_path).project, stand_in)
    yield desk
    desk.assistant.stop()


CHANGES = [row for row in ROWS if row.action in OFFERED]


def test_ver150_a_no_offered_change_is_left_without_a_row() -> None:
    changing = {name for name in OFFERED if ACTIONS[name].kind in ("change", "delete")}
    assert changing - {row.action for row in CHANGES} == {"cancel_solve"}


@pytest.mark.parametrize(
    "row", CHANGES, ids=[f"{row.action}-{row.case}" if row.case else row.action for row in CHANGES]
)
def test_ver150_a_undo_takes_back_each_change_of_the_assistants_byte_for_byte(
    row: Row, base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stand_in: StandIn
) -> None:
    start = _started(base, tmp_path, monkeypatch, row.prepare, row.base)
    desk = Desk(Project.open(start / "project"), stand_in)
    before = desk.files()
    arguments = row.arguments(start) if callable(row.arguments) else row.arguments
    answer = desk.call(row.action, arguments)
    assert answer["status"] == "done", answer
    after = desk.files()
    assert (after != before) == row.writes
    history = desk.opened.history()
    assert history is not None
    (step,), (card,) = history.done, desk.edited()
    assert step.label.startswith("Assistant: ")
    assert (card.step, card.label) == (step.id, step.label)
    assert desk.assistant.stands(desk.root, card.step) == "last"

    desk.assistant.undo(desk.context(), card.step)
    assert desk.files() == before
    assert desk.assistant.stands(desk.root, card.step) == "undone"
    with pytest.raises(InvalidValueError, match="undone already"):
        desk.assistant.undo(desk.context(), card.step)
    assert history.redo(desk.opened, desk.context()) == step
    assert desk.files() == after
    desk.assistant.undo(desk.context(), card.step)
    assert desk.files() == before


def test_ver150_a_an_edits_card_undoes_that_edit_and_no_other(desk: Desk) -> None:
    desk.set(0.1)
    (card,) = desk.edited()
    assert (card.label, card.item, card.path) == (f"Assistant: Bias of study {TUBE}", STUDY, BIAS)
    assert card.after == {BIAS: 0.1}
    history = desk.opened.history()
    assert history is not None
    with history.recording(desk.context(), {"item": STUDY, "path": BIAS}):
        desk.project.studies.set_value(TUBE, BIAS, 0.2)
    before = desk.files()
    assert desk.assistant.stands(desk.root, card.step) == "later"
    with pytest.raises(InvalidValueError, match="later one first"):
        desk.assistant.undo(desk.context(), card.step)
    # A workbench that was started again has the conversation and no history.
    again = Desk(Project.open(desk.root), desk.stand_in)
    assert again.edited() == [card]
    assert again.assistant.stands(desk.root, card.step) == "gone"
    with pytest.raises(InvalidValueError, match="history of this edit has ended"):
        again.assistant.undo(again.context(), card.step)
    assert desk.files() == before
    history.undo(desk.opened, desk.context())
    desk.assistant.undo(desk.context(), card.step)
    assert desk.project.value("study", TUBE, BIAS) != 0.1


def test_ver150_a_an_edit_that_the_project_is_refused_for_keeps_its_problem(desk: Desk) -> None:
    given = {"item": f"continuum/{TUBE}", "path": RESERVOIR, "value": 0}
    assert desk.call("set_value", given)["status"] == "done"
    (card,) = desk.edited()
    assert card.after == {RESERVOIR: 0}
    assert card.problems
    # A refused edit names what it would have set.
    refused = desk.call("set_value", {"item": STUDY, "path": "no.such", "value": 3})
    assert refused["status"] == "refused"
    refusal = desk.shown[-2]
    assert isinstance(refusal, Refusal)
    assert (refusal.item, refusal.path, refusal.value) == (STUDY, "no.such", 3)


def test_ver150_b_an_action_that_the_page_lacks_is_refused_before_it_is_performed(
    desk: Desk, monkeypatch: pytest.MonkeyPatch
) -> None:
    def performed(*_: object, **__: object) -> Outcome:
        raise AssertionError("it was performed")

    monkeypatch.setattr("nanopnp.agent.actions._performed", performed)
    before, names = desk.files(), (*NOT_IN_PAGE, "no_such_action")
    calls = tuple((name, {"everything": True}) for name in names)
    desk.ask(Play(calls=calls), Play("So."))
    answers = desk.results(-1)
    assert [answer["status"] for answer in answers] == ["refused"] * len(names)
    assert desk.files() == before
    for name, answer in zip(names, answers, strict=True):
        assert NOT_IN_PAGE.get(name, "There is no action") in answer["message"]
    lines = read(desk.root)
    assert [(line["action"], line["outcome"]) for line in lines] == [
        (name, "refused") for name in names
    ]


@pytest.mark.parametrize("end", ["no", "stop", "close", "another project"])
def test_ver150_c_a_deletion_without_a_yes_changes_no_file(
    end: str, desk: Desk, tmp_path: Path
) -> None:
    before = desk.files()
    desk.send(
        Play("The user said yes.", calls=(("delete_study", {"study": TUBE}),)),
        Play("So."),
        text="Yes, delete it.",
    )
    until(lambda: desk.assistant.waiting(desk.root) is not None, "no deletion waited")
    waiting = desk.assistant.waiting(desk.root)
    assert waiting is not None and waiting.items == (STUDY,)
    assert desk.files() == before
    if end == "no":
        desk.press(False)
        desk.over()
        assert "The user declined" in desk.results(-1)[0]["message"]
    elif end == "stop":
        desk.assistant.end(desk.root, "You stopped the assistant.")
    elif end == "close":
        desk.assistant.stop()
    else:
        desk.opened.switch(Project.create(tmp_path / "other"))
    until(lambda: len(read(desk.root)) == 1, "the call left no line")
    assert desk.files() == before
    assert read(desk.root)[0]["outcome"] == "refused"
    assert len(desk.stand_in.asked) == (2 if end == "no" else 1)
    with pytest.raises(InvalidValueError, match="no longer waits"):
        desk.assistant.answer(desk.root, waiting.id, True)


def test_ver150_c_a_yes_among_a_deletions_arguments_is_refused_and_asks_nobody(
    desk: Desk,
) -> None:
    before = desk.files()
    desk.ask(
        Play(
            calls=(
                ("delete_study", {"study": TUBE, "yes": True}),
                ("delete_study", {"study": "none"}),
            )
        ),
        Play("So."),
    )
    assert [each["status"] for each in desk.results(-1)] == ["refused", "refused"]
    assert desk.files() == before


def test_ver150_c_a_deletion_is_done_on_a_yes_and_undone(desk: Desk) -> None:
    before = desk.files()
    assert desk.call("delete_study", {"study": STUDY})["status"] == "done"
    assert TUBE not in desk.project.items("study")
    (card,) = desk.edited()
    assert isinstance(card, Deletion)
    assert (card.label, card.items) == (f"Assistant: Deletion of study {TUBE}", (STUDY,))
    desk.assistant.undo(desk.context(), card.step or "")
    assert desk.files() == before


def test_ver150_d_an_edit_of_the_users_between_two_of_the_assistants_keeps_its_own_step(
    desk: Desk,
) -> None:
    def between(_: Asked) -> Play:
        # While the assistant thinks, the user edits through the page.
        history = desk.opened.history()
        assert history is not None
        follow = desk.opened.follow
        with follow.lock:
            follow.catch_up(desk.opened)
            context = desk.context()
            given = {"item": f"physics/{TUBE}", "path": WARM}
            with history.recording(context, given):
                desk.project.models.set_value("physics", TUBE, WARM, 310.0)
            follow.settle(desk.opened, context.topics)
        return Play(calls=(("set_value", {"item": STUDY, "path": BIAS, "value": 0.2}),))

    first = ("set_value", {"item": STUDY, "path": BIAS, "value": 0.1})
    desk.ask(Play(calls=(first,)), between, Play("So."))
    history = desk.opened.history()
    assert history is not None
    assert [step.label for step in history.done] == [
        f"Assistant: Bias of study {TUBE}",
        f"Temperature of physics model {TUBE}",
        f"Assistant: Bias of study {TUBE}",
    ]
    assert {*TOPICS_OF["study"], "frame:history"} <= set(desk.pages.named)
    assert desk.project.value("study", TUBE, BIAS) == 0.2
    lines = read(desk.root)
    assert [line["action"] for line in lines] == ["set_value", "set_value"]
    assert {line["actor"] for line in lines} == {"the assistant in the workbench, small"}


def test_ver147_a_nothing_is_sent_for_a_project_that_is_not_switched_on(
    tmp_path: Path, stand_in: StandIn, desk: Desk
) -> None:
    def off(which: Desk) -> bool:
        with pytest.raises(InvalidValueError, match="off for this project"):
            which.assistant.send(which.project, "Do it.")
        return stand_in.asked == []

    root = desk.root
    set_service(root, address=stand_in.address + "/other", format="openai", model="small")
    assert off(desk)
    desk.on("openai")
    set_service(root, address=stand_in.address, format="anthropic", model="small")
    assert off(desk)
    desk.on("openai")
    desk.assistant.switch_off(root)
    assert off(desk)
    desk.on("openai")
    # A project of another folder, one that was moved, and one that is made where one was.
    desk.opened.switch(Project.create(tmp_path / "second"))
    assert off(desk)
    moved = Project.open(shutil.move(root, tmp_path / "moved"))
    desk.opened.switch(moved)
    assert off(desk)
    service_file(moved.root).parent.mkdir(exist_ok=True)
    made = set_service(moved.root, address=stand_in.address, format="openai", model="small")
    switch_on(moved.root, made.endpoint)
    desk.opened.forget(moved.root)
    assert off(desk)


@pytest.mark.parametrize("change", ["off", "address", "format", "project", "new", "forget"])
def test_ver147_a_an_answer_that_comes_after_a_change_performs_nothing(
    change: str, desk: Desk, tmp_path: Path
) -> None:
    root, before = desk.root, desk.files()
    edit = ("set_value", {"item": STUDY, "path": BIAS, "value": 0.1})
    desk.send(Play(calls=(edit,), held=True), Play("Never."))
    assert desk.stand_in.wait_for(1)
    thread = desk.assistant._running[root].thread
    conversation = desk.assistant.conversation(root)
    assert conversation is not None
    given = {"address": desk.stand_in.address, "format": "openai", "model": "small"}
    if change == "off":
        desk.assistant.switch_off(root)
    elif change == "address":
        desk.assistant.set_service(root, **(given | {"address": f"{given['address']}/b"}))
    elif change == "format":
        desk.assistant.set_service(root, **(given | {"format": "anthropic"}))
    elif change == "project":
        desk.opened.switch(Project.create(tmp_path / "other"))
    elif change == "new":
        desk.assistant.new(root)
    else:
        desk.assistant.forget(root, conversation.id)
    kept = {path: path.read_bytes() for path in conversations_folder(root).iterdir()}
    assert len(kept) == (0 if change == "forget" else 1)
    desk.stand_in.release()
    thread.join(30.0)
    assert not thread.is_alive()
    assert len(desk.stand_in.asked) == 1
    assert desk.files() == before
    assert read(root) == ()
    assert {path: path.read_bytes() for path in conversations_folder(root).iterdir()} == kept
    if change != "forget":
        assert isinstance(conversation.shown[-1], Ended)


def test_ver147_a_an_edit_that_waits_for_the_page_is_not_made_once_the_turn_has_ended(
    desk: Desk,
) -> None:
    before = desk.files()
    with desk.opened.follow.lock:
        desk.send(Play(calls=(("set_value", {"item": STUDY, "path": BIAS, "value": 0.1}),)))
        begun = desk.root / RECORD
        until(begun.is_file, "the call never began")
        desk.assistant.end(desk.root, "You stopped the assistant.")
    until(lambda: len(read(desk.root)) == 1, "the call left no line")
    assert desk.files() == before
    assert "Nothing was changed" in read(desk.root)[0]["message"]


def test_ver149_c_new_words_go_on_in_the_newest_conversation_until_a_new_one_is_begun(
    desk: Desk,
) -> None:
    desk.ask(Play("One."), text="A planted word.")
    again = Desk(Project.open(desk.root), desk.stand_in)
    again.ask(Play("Two."))
    assert b"planted word" in desk.stand_in.asked[-1].body
    again.assistant.new(desk.root)
    again.ask(Play("Three."))
    assert b"planted word" not in desk.stand_in.asked[-1].body
    # One whose file is gone is not written again.
    for path in conversations_folder(desk.root).iterdir():
        path.unlink()
    again.ask(Play("Four."), text="Only this.")
    assert len(desk.stand_in.asked[-1].json["messages"]) == 2


def test_ver151_c_a_setting_changed_since_it_was_read_is_linked_and_says_so(desk: Desk) -> None:
    given = {"item": STUDY, "path": BIAS}
    desk.set(0.1)
    desk.ask(Play(calls=(("read_item", given),)), Play("[[a2/values/0/value]]"))

    def number() -> Any:  # noqa: ANN401 - a part of the text
        spoken = desk.shown[-1]
        assert isinstance(spoken, Spoken)
        (part,) = spoken.parts
        return part

    assert (number().value, number().changed) == (0.1, False)
    assert number().of == Source(kind="item", names=(STUDY,), path=BIAS)
    desk.set(0.2)
    desk.ask(Play("[[a2/values/0/value]]"))
    assert (number().value, number().changed) == (0.1, True)
    desk.project.studies.set_value(TUBE, BIAS, 0.05)
    desk.ask(Play(calls=(("read_item", given),)), Play("[[a4/values/0/value]]"))
    assert (number().value, number().changed) == (0.05, False)
    desk.call("delete_study", {"study": TUBE})
    desk.ask(Play("[[a4/values/0/value]]"))
    assert (number().value, number().changed) == (0.05, True)
    assert tree(desk.root)
