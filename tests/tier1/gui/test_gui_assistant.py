"""The assistant's edits, deletions and solves in the workbench, against a played service."""

from __future__ import annotations

import ast
import json
import shutil
import threading
import time
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

import pytest
from starlette.responses import Response

from nanopnp import Project
from nanopnp.agent import chat
from nanopnp.agent.actions import ACTIONS, Outcome
from nanopnp.agent.budget import set_budget, take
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
from nanopnp.agent.requests import (
    REQUESTS_FOLDER,
    answer_request,
    leave_request,
    move_answer,
    read_requests,
    shown_call,
    withdraw_request,
)
from nanopnp.api.solver import SolverProcess
from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.web.queue import Entry, Queue
from nanopnp.gui.workbench import app
from nanopnp.gui.workbench.assistant import CONVERSATION_TOPIC, STATE_TOPIC
from nanopnp.gui.workbench.events import Events
from nanopnp.gui.workbench.follow import TOPICS_OF
from nanopnp.gui.workbench.frame import UNRECORDED
from nanopnp.gui.workbench.history import TOPIC as HISTORY
from nanopnp.gui.workbench.interface import Context
from nanopnp.gui.workbench.opened import Opened
from nanopnp.gui.workbench.requests import SolveView
from nanopnp.gui.workbench.states import Workbench
from nanopnp.gui.workbench.suites.assistant import NAME, AssistantSide, _quantity
from nanopnp_dev.stand_in import Asked, Play, StandIn
from tests.gui.gui_server import until
from tests.tier1.agent.test_agent_actions import tree
from tests.tier1.agent.test_agent_budget import config
from tests.tier1.agent.test_agent_changes import ROWS, Row, _files, _started, base
from tests.tier1.api.test_api_study_run import _swept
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
        self.side = AssistantSide(self.opened)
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

    def read(self, name: str, **values: object) -> dict[str, Any]:
        """Return what the page reads, as it would arrive there."""
        answer = self.side.reads()[name](self.context(), **values)
        # As the server writes an answer: a lone surrogate or a number that is not finite fails.
        text = json.dumps(answer, ensure_ascii=False, allow_nan=False).encode()
        return dict(json.loads(text))

    def write(self, name: str, **values: object) -> list[str]:
        """Do one of the page's writes, and return the topics that it named."""
        context = self.context()
        self.side.writes()[name](context, root=str(self.root), **values)
        return context.topics

    def entries(self) -> list[dict[str, Any]]:
        return list(self.read("conversation")["entries"])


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
    with pytest.raises(InvalidValueError, match="already undone"):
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
    with pytest.raises(InvalidValueError, match="later edit first"):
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


def test_ver150_a_a_change_whose_call_failed_keeps_its_step_on_the_card(
    desk: Desk, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The disk is full as the record's line is written, and the change stands.
    before = desk.files()
    monkeypatch.setattr("nanopnp.agent.actions._recorded", lambda *_: "The disk is full.")
    assert desk.set(0.1)["status"] == "failed"
    assert desk.call("delete_study", {"study": TUBE})["status"] == "failed"
    edit, deletion = [each for each in desk.entries() if each["kind"] in ("edit", "deletion")]
    assert (edit["stands"], deletion["stands"]) == ("later", "last")
    assert "The disk is full." in edit["message"] and "The disk is full." in deletion["message"]
    desk.assistant.undo(desk.context(), deletion["step"])
    desk.assistant.undo(desk.context(), edit["step"])
    assert {path: held for path, held in desk.files().items() if path in before} == before


def test_ver150_a_a_date_that_a_file_holds_does_not_end_the_turn_of_its_edit(desk: Desk) -> None:
    file = desk.project.path("physics", TUBE)
    desk.project.models.set_value("physics", TUBE, WARM, 310.0)
    text = file.read_text(encoding="utf-8")
    assert "310.0" in text
    file.write_text(text.replace("310.0", "2026-12-31"), encoding="utf-8")
    given = {"item": f"physics/{TUBE}", "path": WARM, "value": 300}
    assert desk.call("set_value", given)["status"] == "done"
    (card,) = desk.edited()
    assert (card.before, card.after) == ({WARM: "2026-12-31"}, {WARM: 300})
    assert not [each for each in desk.shown if isinstance(each, Ended)]


def test_ver150_a_a_value_that_is_exposed_is_not_named_as_a_value_that_changed(desk: Desk) -> None:
    given = {"kind": "physics", "name": TUBE, "path": WARM, "on": True}
    assert desk.call("expose_value", given)["status"] == "done"
    (card,) = desk.edited()
    assert card.label == f"Assistant: Change of physics model {TUBE}"


def test_ver150_a_a_study_that_the_assistant_makes_has_no_run_of_an_earlier_one(
    desk: Desk,
) -> None:
    failed = Entry(0, "again to report", status="failed", study="again", counted=True)
    desk.opened.bench.queue.entries.append(failed)
    assert desk.call("clone_study", {"study": TUBE, "name": "again"})["status"] == "done"
    assert (failed.study, failed.counted) == ("", False)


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
    with pytest.raises(InvalidValueError, match="no longer pending"):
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


def test_ver150_c_a_deletion_that_would_be_refused_asks_nobody(desk: Desk) -> None:
    entry = desk.opened.bench.queue.add("a run", start=lambda: None)
    entry.item = STUDY
    before, model = desk.files(), {"kind": "physics", "name": TUBE}
    calls = (
        ("delete_study", {"study": TUBE}),
        ("delete_model", model),
        ("tidy_models", {"models": [f"physics/{TUBE}"]}),
        ("tidy_models", {"models": [STUDY]}),
    )
    # A question would wait for a press that never comes.
    desk.ask(Play(calls=calls), Play("So."))
    says = ("is queued or running", "is used by", "is used by", "is queued or running")
    for answer, words in zip(desk.results(-1), says, strict=True):
        assert answer["status"] == "refused"
        assert words in answer["message"]
    assert desk.files() == before


def test_ver150_c_a_yes_deletes_no_study_whose_run_was_queued_meanwhile(desk: Desk) -> None:
    before = desk.files()
    desk.send(Play(calls=(("delete_study", {"study": TUBE}),)), Play("So."))
    until(lambda: desk.assistant.waiting(desk.root) is not None, "no deletion waited")
    desk.opened.bench.queue.add("a run", start=lambda: None).item = STUDY
    desk.press(True)
    desk.over()
    assert "is queued or running" in desk.results(-1)[0]["message"]
    assert desk.files() == before


def test_ver150_c_a_conversation_that_cannot_be_deleted_leaves_no_call_waiting(
    desk: Desk, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refused(*_: object) -> None:
        raise PermissionError(13, "Permission denied")

    before = desk.files()
    desk.send(Play(calls=(("delete_study", {"study": TUBE}),)))
    until(lambda: desk.assistant.waiting(desk.root) is not None, "no deletion waited")
    thread = desk.assistant._running[desk.root].thread
    monkeypatch.setattr("nanopnp.agent.chat.conversation.forget_conversation", refused)
    with pytest.raises(InvalidValueError, match="cannot be read or written"):
        desk.write("forget", conversation=desk.read("conversation")["id"])
    thread.join(30.0)
    assert not thread.is_alive()
    assert [line["outcome"] for line in read(desk.root)] == ["refused"]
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


@pytest.mark.parametrize("name", ["stop", "disable"])
def test_ver147_a_a_press_that_ends_the_turn_waits_for_no_other_write(
    name: str, desk: Desk, monkeypatch: pytest.MonkeyPatch
) -> None:
    def called(_: str, plugin: str, name: str, context: Context, values: Any, *__: Any) -> Response:  # noqa: ANN401
        assert plugin == NAME
        desk.side.writes()[name](context, **values)
        return Response()

    monkeypatch.setattr(app, "_call", called)
    desk.send(Play(held=True))
    assert desk.stand_in.wait_for(1)
    given: Any = (desk.opened, desk.pages, (NAME, name), desk.context(), {"root": str(desk.root)})
    # Another write holds the lock for as long as its download takes.
    with desk.opened.follow.lock:
        press = threading.Thread(target=app._write_followed, args=(*given, None, None))
        press.start()
        press.join(30.0)
        assert not press.is_alive()
        assert not desk.assistant.running(desk.root)
    desk.stand_in.release()


@pytest.mark.parametrize("left", ["new", "replaced"])
def test_ver149_c_a_conversation_that_was_left_does_not_go_on_after_a_restart(
    left: str, desk: Desk
) -> None:
    desk.ask(Play("One."), text="A planted word.")
    if left == "new":
        desk.write("new")
    else:
        desk.opened.forget(desk.root)
    again = Desk(Project.open(desk.root), desk.stand_in)
    assert again.entries() == []
    again.ask(Play("Two."))
    assert b"planted word" not in desk.stand_in.asked[-1].body
    # The one that was begun goes on after the next.
    last = Desk(Project.open(desk.root), desk.stand_in)
    last.ask(Play("Three."), text="And now?")
    assert len(desk.stand_in.asked[-1].json["messages"]) == 4
    assert len(last.read("conversations")["conversations"]) == 2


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


ASKS: dict[str, tuple[str, dict[str, object]]] = {
    "study": ("run_study", {"study": TUBE}),
    "sweep": ("run_study", {"study": TUBE, "what": "sweep"}),
    "mesh-check": ("run_study", {"study": TUBE, "what": "mesh-check"}),
    "rebuild": ("rebuild_run", {}),
}


def _listed(desk: Desk) -> dict[str, dict[str, Any]]:
    # The workbench's own list of requests, once each is worked out.
    found: dict[str, dict[str, Any]] = {}

    def known() -> bool:
        view: Any = desk.opened.requests.read(desk.context())
        found.update({each["id"]: each for each in view["requests"]})
        return not any(each["working"] for each in found.values())

    until(known, "a request was never worked out")
    return found


def _card(desk: Desk) -> SolveView:
    [card] = desk.assistant.solves(desk.context()).values()
    return card


def _removed_run(project: Project) -> str:
    # A run whose stored solve is gone, which can be solved again.
    run = project.session().run(project.studies.case(TUBE)).directory
    project.storage.clean(everything=True)
    return run.relative_to(project.root).as_posix()


@pytest.mark.parametrize("budget", ["ample", "none", "used up"])
@pytest.mark.parametrize("what", list(ASKS))
def test_ver152_a_solve_that_the_assistant_asks_for_waits_and_starts_nothing(
    what: str, budget: str, desk: Desk, monkeypatch: pytest.MonkeyPatch
) -> None:
    started: list[object] = []
    root, (name, arguments) = desk.root, ASKS[what]
    _swept(desk.project)
    if what == "rebuild":
        arguments = {"run": _removed_run(desk.project)}
    monkeypatch.setattr(SolverProcess, "start", lambda process: started.append(process.request))
    if budget != "none":
        set_budget(root, time_limit_s=60.0, solves=20)
    if budget == "used up":
        hold = take(root, 1, "server")
        hold.spend(60.0)
        hold.close()
    before, runs = desk.files(), set((root / "runs").rglob("*"))
    desk.ask(
        Play("The user said yes.", calls=((name, arguments), (name, arguments))),
        Play(calls=((name, {**arguments, "yes": True}), ("read_solves", {}))),
        Play("It waits."),
        text="Yes, run it.",
    )
    first, second, refused, solves = desk.results(-1)
    assert [each["status"] for each in (first, second, refused)] == ["asked", "asked", "refused"]
    assert "until the user presses Approve" in first["message"]
    assert ("budget for your solves does not cover it" in first["message"]) == (budget != "ample")
    [request] = read_requests(root)
    assert (request.what, request.study) == (what, TUBE)
    assert request.actor == "the assistant in the workbench, small"
    assert [each["state"] for each in solves["data"]["requests"]] == ["waiting"]
    desk.opened.tick(4)
    assert desk.opened.bench.queue.entries == []
    assert set((root / "runs").rglob("*")) == runs
    changed = {path for path, held in desk.files().items() if before.get(path) != held}
    assert changed == {f"{REQUESTS_FOLDER}/{request.id}.json"}
    # The card says what the workbench's own list of requests says.
    listed = _listed(desk)[request.id]
    card = _card(desk)
    assert card.state == "waiting"
    assert card.request is not None
    assert card.request.model_dump(mode="json") == listed
    if budget != "ample":
        assert card.said == card.request.blocked
        with pytest.raises(InvalidValueError, match="budget"):
            desk.opened.requests.approve(desk.context(), request.id, listed["key"], str(root))
        assert desk.opened.bench.queue.entries == []
    assert started == []


def test_ver152_an_approved_solve_is_followed_to_its_run_on_the_card_and_by_read_solves(
    desk: Desk,
) -> None:
    root, queue = desk.root, desk.opened.bench.queue
    set_budget(root, time_limit_s=36_000.0, solves=5)
    desk.call(*ASKS["study"])
    [(id_, listed)] = _listed(desk).items()
    desk.opened.requests.approve(desk.context(), id_, listed["key"], str(root))
    assert [entry.study for entry in queue.entries] == [TUBE]
    states = [_card(desk).state]

    def finished() -> bool:
        desk.opened.tick(1)
        desk.opened.run_due(time.monotonic() + 10.0)
        if (state := _card(desk).state) != states[-1]:
            states.append(state)
        return state == "finished"

    until(finished, "the solve never finished")
    assert states == ["queued", "running", "finished"]
    [run] = desk.project.runs.of(TUBE)
    card = _card(desk)
    assert (card.said, card.run) == ("Solved.", run.relative_to(root).as_posix())
    [stands] = desk.call("read_solves", {})["data"]["requests"]
    assert (stands["state"], stands["run"]) == ("finished", card.run)


@pytest.mark.parametrize(
    ("state", "message", "said"),
    [
        ("declined", None, "Declined."),
        ("failed", "The solve does not converge.", "The solve does not converge."),
        ("stopped", "The solve was stopped because the time budget ran out.", "ran out"),
        ("gone", None, "is closed"),
    ],
)
def test_ver152_the_card_says_how_a_solve_ended(
    state: Any,  # noqa: ANN401 - a state of an answer, or that there is none
    message: str | None,
    said: str,
    desk: Desk,
) -> None:
    desk.call(*ASKS["study"])
    [request] = read_requests(desk.root)
    if state == "gone":
        withdraw_request(desk.root, request.id)
    else:
        answer_request(desk.root, request.id, "declined" if state == "declined" else "queued")
        move_answer(desk.root, request.id, state, message=message)
    assert _card(desk).state == state
    assert said in _card(desk).said


def test_ver152_a_conversation_shows_no_request_but_its_own(desk: Desk) -> None:
    desk.call(*ASKS["study"])
    [own] = read_requests(desk.root)
    # The program that left it waits to learn that the user has seen it.
    other = leave_request(desk.root, actor="another program", study=TUBE, what="sweep")
    assert _card(desk).state == "waiting"
    assert shown_call(desk.root, own.id) == own.call
    assert shown_call(desk.root, other.id) is None


def test_ver150_a_a_withdrawn_request_takes_its_own_files_alone_and_makes_no_step(
    desk: Desk,
) -> None:
    _swept(desk.project)
    desk.ask(Play(calls=(ASKS["study"], ASKS["sweep"])), Play("They wait."))
    first, second = read_requests(desk.root)
    history = desk.opened.history()
    assert history is not None
    assert history.done == []
    _listed(desk)
    before = desk.files()
    assert desk.call("cancel_solve", {"solve": first.id})["status"] == "done"
    gone = {f"{REQUESTS_FOLDER}/{first.id}{part}.json" for part in ("", ".shown")}
    assert desk.files() == {path: held for path, held in before.items() if path not in gone}
    assert before.keys() - desk.files().keys() == gone
    assert read_requests(desk.root) == (second,)
    assert history.done == []
    assert desk.call("cancel_solve", {"solve": first.id})["status"] == "refused"


def test_ver152_nothing_of_the_page_assistant_takes_a_budget_or_answers_a_request() -> None:
    names: set[str] = set()
    for path in Path(chat.__file__).parent.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.alias):
                names.add(node.name.rpartition(".")[2])
            elif isinstance(node, ast.Attribute):
                names.add(node.attr)
    assert "leave_request" in names
    assert not names & {"take", "set_budget", "answer_request", "clear_budget", "move_answer"}


@pytest.mark.parametrize("format", FORMATS)
def test_ver149_every_offered_action_is_sent_as_it_is_kept_and_names_no_folder(
    format: str, base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stand_in: StandIn
) -> None:
    home, linked, above = (
        tmp_path / name for name in ("home/planted-person", "planted-elsewhere", "planted group")
    )
    for folder in (home, linked, above):
        folder.mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    root = Path(shutil.copytree(base / "solved", above / "project"))
    project = Project.open(root)
    shutil.copy(base / "ring.pdb", linked / "ring.pdb")
    project.models.new("molecular", "linked")
    source = str(linked / "ring.pdb")
    given_there = {"structure.source.path": source, "structure.symmetry.point_group": "C12"}
    project.models.set_values("molecular", "linked", given_there)
    _swept(project)
    run = next(root.glob("runs/*/*/run.json")).parent.relative_to(root).as_posix()
    given: dict[str, dict[str, object]] = {
        "read_item": {"item": "molecular/linked"},
        "forecast_study": {"study": TUBE},
        "compare_runs": {"first": run, "second": run},
        "read_run": {"run": run},
        "read_sweep": {"sweep": "sweeps/none"},
        "read_model_use": {"kind": "molecular", "name": TUBE},
        "set_value": {"item": STUDY, "path": BIAS, "value": 0.1},
        "delete_study": {"study": TUBE},
        "delete_model": {"kind": "molecular", "name": "linked"},
        "run_study": {"study": TUBE},
        "rebuild_run": {"run": run},
        "cancel_solve": {"solve": "0"},
    }
    desk = Desk(project, stand_in, format)
    calls = tuple((name, given.get(name, {})) for name in OFFERED)
    words = f"Look in {root}/, {root.parent}, {home}/x.pdb and {source}."
    plays = Play("First.", calls=calls[:12]), Play(calls=calls[12:]), Play("Done.")
    desk.send(*plays, text=words)
    desk.press(True)
    desk.press(True)
    desk.over()
    answers = zip(OFFERED, desk.results(-1), strict=True)
    status = {name: answer["status"] for name, answer in answers}
    done = ("list_project", "read_item", "read_run", "compare_runs", "set_value", "delete_model")
    assert {status[name] for name in done} == {"done"}
    assert len(stand_in.asked) == 3
    bodies = [asked.body for asked in stand_in.asked]
    for held in (desk, Desk(Project.open(root), stand_in, format)):
        conversation = held.assistant.conversation(root)
        assert conversation is not None
        # Not compared by pytest, which would look for the differences of two long texts.
        same = [conversation.body(place) for place in range(3)] == bodies
        assert same
        listed = held.read("sent", id=conversation.id)["requests"]
        assert [each["bytes"] for each in listed] == [len(body) for body in bodies]
        for place, body in enumerate(bodies):
            read_back = held.read("sent-body", id=conversation.id, request=str(place))
            same = read_back["text"].encode() == body
            assert same
            pieces = read_back["pieces"]
            assert [each["who"] for each in pieces[:3]] == ["instructions", "actions", "user"]
            answered = [each["actions"][0] for each in pieces if each["who"] == "answer"]
            assert answered == list(OFFERED)[: len(answered)]
    for body in bodies:
        text = body.decode("utf-8")
        found = text.find("planted")
        assert found < 0, text[max(0, found - 200) : found + 200]
        assert str(tmp_path) not in text


def test_ver147_a_the_page_sees_the_complete_address_before_and_after_each_change(
    desk: Desk,
) -> None:
    here = desk.stand_in.address
    address = f"{here}/chat/completions"
    state = desk.read("state")
    assert (state["on"], state["address"], state["before"]) == (True, address, None)
    desk.write("service", address=f"{here}/b", format="openai", model="small")
    state = desk.read("state")
    assert (state["on"], state["before"]) == (False, address)
    assert state["address"] == f"{here}/b/chat/completions"
    # A page left open shows the earlier address, and confirms nothing else.
    with pytest.raises(InvalidValueError, match="has changed to"):
        desk.write("enable", address=address)
    with pytest.raises(InvalidValueError, match="off for this project"):
        desk.write("send", text="Do it.")
    assert not desk.read("state")["on"]
    desk.write("enable", address=state["address"])
    state = desk.read("state")
    assert (state["on"], state["before"]) == (True, None)
    # Another model at the same address asks nothing again.
    desk.write("service", address=f"{here}/b", format="openai", model="large")
    assert desk.read("state")["on"]
    desk.write("disable")
    state = desk.read("state")
    assert (state["on"], state["before"]) == (False, None)
    assert desk.stand_in.asked == []


def test_ver148_the_key_of_one_address_is_shown_nowhere_and_held_for_no_other(desk: Desk) -> None:
    key, address = "sk-planted-0123456789abcdef", desk.read("state")["address"]
    with pytest.raises(InvalidValueError, match="not accepted"):
        desk.write("key", address=f"{address}/b", key=key)
    desk.write("key", address=address, key=key)
    assert desk.read("state")["key"] == "pasted"
    # Pasted into the wrong box, it would go into the service's file.
    here = desk.stand_in.address
    with pytest.raises(InvalidValueError, match="contains the service's key") as refusal:
        desk.write("service", address=here, format="openai", model=key)
    assert key not in str(refusal.value)
    desk.ask(Play(f"Your key is {key}."))
    assert desk.stand_in.asked[0].headers["authorization"] == f"Bearer {key}"
    reads = {name: {} for name in desk.side.reads()} | {"sent-body": {"id": "", "request": "0"}}
    for name, given in reads.items():
        assert key not in json.dumps(desk.read(name, **given))
    desk.on("anthropic")
    assert desk.read("state")["key"] is None
    desk.ask(Play("So."))
    assert key not in str(desk.stand_in.asked[1].headers)


def test_ver150_c_a_text_that_says_no_is_not_taken_for_a_yes(desk: Desk) -> None:
    before = desk.files()
    desk.send(Play(calls=(("delete_study", {"study": TUBE}),)), Play("So."))
    until(lambda: desk.read("state")["waiting"] is not None, "no deletion waited")
    waiting = desk.read("state")["waiting"]
    assert waiting["items"] == [STUDY]
    with pytest.raises(InvalidValueError, match="yes or no"):
        desk.write("answer", id=waiting["id"], yes="no")
    assert desk.files() == before
    desk.write("answer", id=waiting["id"], yes=False)
    desk.over()
    assert desk.files() == before


def test_ver150_d_no_write_of_the_page_assistant_is_a_step_and_each_names_what_it_changes(
    desk: Desk,
) -> None:
    assert {(NAME, name) for name in desk.side.writes()} <= UNRECORDED
    address = desk.read("state")["address"]
    here = {"address": desk.stand_in.address, "format": "openai"}

    def heard(name: str, **values: object) -> set[str]:
        desk.pages.named.clear()
        return {*desk.write(name, **values), *desk.pages.named}

    assert STATE_TOPIC in heard("service", model="large", **here)
    assert STATE_TOPIC in heard("enable", address=address)
    assert STATE_TOPIC in heard("key", address=address, key="sk-planted-0123456789abcdef")
    assert STATE_TOPIC in heard("forget-key")
    desk.set(0.1)
    (card,) = desk.edited()
    assert {CONVERSATION_TOPIC, HISTORY} <= heard("undo", step=card.step)
    assert CONVERSATION_TOPIC in heard("new")
    (kept,) = desk.read("conversations")["conversations"]
    assert CONVERSATION_TOPIC in heard("forget", conversation=kept["id"])
    assert desk.read("conversations")["conversations"] == []
    asked = len(desk.stand_in.asked)
    desk.send(Play(held=True))
    assert desk.stand_in.wait_for(asked + 1)
    assert STATE_TOPIC in heard("stop")
    assert not desk.read("state")["running"]
    assert STATE_TOPIC in heard("disable")


def test_ver151_c_the_page_reads_a_linked_number_as_the_library_holds_it(desk: Desk) -> None:
    desk.set(0.1)
    desk.ask(
        Play(calls=(("read_item", {"item": STUDY, "path": BIAS}),)),
        Play("[[a2/values/0/value]] and 0.1 V"),
    )
    linked, _, marked = desk.entries()[-1]["parts"]
    assert (linked["value"], linked["shown"], linked["stored"]) == (
        0.1,
        "100\u202fmV",
        "0.1\u202fV",
    )
    assert linked["of"] == {"kind": "item", "names": [STUDY], "path": BIAS}
    assert (marked["kind"], "shown" in marked) == ("marked", False)


def test_ver150_d_a_name_with_half_a_letter_ends_neither_the_turn_nor_its_record(
    desk: Desk,
) -> None:
    # A model's JSON can escape one half of a pair, in an argument's name as in its value.
    halves = json.loads(r'{"\ud800": 1, "\udfff": [{"\ud800": 2}]}')
    assert desk.call("set_value", {"item": STUDY, **halves})["status"] == "refused"
    assert not [each for each in desk.shown if isinstance(each, Ended)]
    (line,) = read(desk.root)
    assert line["outcome"] == "refused"
    assert line["arguments"] == {"item": STUDY, "\\ud800": 1, "\\udfff": [{"\\ud800": 2}]}


def test_ver151_c_a_linked_number_is_read_with_its_units_symbol_and_not_its_name(
    desk: Desk,
) -> None:
    gap = {"item": STUDY, "path": "variables.gap"}
    run = desk.project.session().run(desk.project.studies.case(TUBE)).directory
    desk.ask(
        Play(
            calls=(
                ("set_value", {**gap, "value": 5, "unit": "angstrom"}),
                ("read_item", gap),
                ("read_run", {"run": run.relative_to(desk.root).as_posix()}),
            )
        ),
        Play("[[a2/variables/gap/value]] [[a3/record/stages/case/seconds]]"),
    )
    parts = [part for part in desk.entries()[-1]["parts"] if part["kind"] == "linked"]
    assert [part["unit"] for part in parts] == ["angstrom", "second"]
    assert (parts[0]["shown"], parts[0]["stored"]) == ("5\u202fÅ", "5.0\u202fÅ")
    assert [parts[1][text].split("\u202f")[-1] for text in ("shown", "stored")] == ["s", "s"]


def test_ver149_a_the_page_reads_a_conversation_whatever_the_model_sent(desk: Desk) -> None:
    wild = [10**400, "\ud800", {"a": ["\udfff", 1e308]}, "x" * 5000, {"\ud800": 1}]
    calls = tuple(
        ("set_value", {"item": STUDY, "path": path, "value": value})
        for value in wild
        for path in (BIAS, "no.such", "\ud800")
    )
    desk.ask(Play(calls=calls), Play("So."))
    refused = [each for each in desk.entries() if each["kind"] == "refusal"]
    assert len(refused) == len(calls)
    assert all(len(each["value"]) <= 201 for each in refused)


def test_ver149_c_a_conversation_is_read_while_the_assistant_is_off_and_until_it_is_deleted(
    desk: Desk,
) -> None:
    desk.set(0.1)
    desk.call(*ASKS["study"])
    before = desk.entries()
    (edit,) = [each for each in before if each["kind"] == "edit"]
    (solve,) = [each for each in before if each["kind"] == "solve"]
    assert edit["stands"] == "last"
    assert [(each["path"], each["after"]) for each in edit["values"]] == [(BIAS, "100\u202fmV")]
    assert solve["stands"]["state"] == "waiting"
    (kept,) = desk.read("conversations")["conversations"]
    assert (kept["words"], kept["current"]) == ("Do it.", True)
    sent = desk.read("sent", id=kept["id"])
    assert (sent["words"], sent["model"]) == ("Do it.", "small")
    desk.write("service", address=desk.stand_in.address, format="openai", model="other")
    desk.write("disable")
    (kept,) = desk.read("conversations")["conversations"]
    assert (kept["current"], desk.entries()) == (False, [])
    # What it says of an edit and of a solve is of this moment, for an earlier conversation too.
    assert desk.read("conversation", id=kept["id"])["entries"] == before
    withdraw_request(desk.root, solve["request"])
    after = desk.read("conversation", id=kept["id"])["entries"]
    assert [each["stands"]["state"] for each in after if each["kind"] == "solve"] == ["gone"]
    desk.write("forget", conversation=kept["id"])
    for name in ("conversation", "sent"):
        with pytest.raises(InvalidValueError, match="was deleted or cannot be read"):
            desk.read(name, id=kept["id"])


def _asked_about(desk: Desk, name: str, arguments: Mapping[str, object]) -> dict[str, Any]:
    # The question that the page would put, which is then answered with a no.
    desk.send(Play(calls=((name, arguments),)), Play("So."))
    until(lambda: desk.assistant.waiting(desk.root) is not None, "no deletion waited")
    waiting = desk.read("state")["waiting"]
    desk.press(False)
    desk.over()
    return dict(waiting)


def test_ver153_k_the_question_before_a_studys_deletion_counts_the_runs_that_stay(
    desk: Desk,
) -> None:
    where = "in Settings \N{SINGLE RIGHT-POINTING ANGLE QUOTATION MARK} Runs and storage."
    said = {
        0: "It has no runs.",
        1: f"Its run is kept. You can remove it {where}",
        2: f"Its 2 runs are kept. You can remove them {where}",
    }
    for many, words in said.items():
        if many > 0:
            desk.project.studies.set_value(TUBE, BIAS, 0.01 * many)
            desk.project.session().run(desk.project.studies.case(TUBE))
        kept = desk.project.studies.delete(TUBE, check=True)
        assert (len(kept.runs), kept.sweeps) == (many, ())
        asked = _asked_about(desk, "delete_study", {"study": TUBE})
        assert asked["title"] == f"Delete the study {TUBE}?"
        assert asked["said"] == (
            f"Deletes the study file and its sweep settings. {words} You can undo this until you "
            "quit nanopnp."
        )


def test_ver153_k_the_question_before_a_models_deletion_names_each_and_no_run(desk: Desk) -> None:
    models = desk.project.models
    for kind, name in (("continuum", "one"), ("physics", "two"), ("physics", "three")):
        models.new(kind, name)
    one = {
        "title": "Delete the continuum model one?",
        "said": "Deletes its file from the project. Nothing in the project uses this model. "
        "You can undo this until you quit nanopnp.",
    }
    for asked in (
        _asked_about(desk, "delete_model", {"kind": "continuum", "name": "one"}),
        _asked_about(desk, "tidy_models", {"models": ["continuum/one"]}),
    ):
        assert {key: asked[key] for key in one} == one
    every = ["continuum/one", "physics/two", "physics/three"]
    asked = _asked_about(desk, "tidy_models", {"models": every})
    assert asked["title"] == "Delete 3 models?"
    assert asked["said"] == (
        "Deletes their files from the project: continuum model one, physics model two and "
        "physics model three. Nothing that stays in the project uses them. You can undo this "
        "until you quit nanopnp."
    )


def test_ver153_k_the_state_counts_the_conversation_and_names_its_solves_alone(desk: Desk) -> None:
    state = desk.read("state")
    assert (state["conversation"], state["entries"], state["solves"]) == (None, 0, [])
    leave_request(desk.root, study=TUBE, what="sweep", actor="another program")
    desk.call(*ASKS["study"])
    [solve] = [each for each in desk.entries() if each["kind"] == "solve"]
    assert len(read_requests(desk.root)) == 2
    state, drawn = desk.read("state"), desk.read("conversation")
    assert state["solves"] == [solve["request"]]
    assert (state["conversation"], state["entries"]) == (drawn["id"], len(drawn["entries"]))
    assert drawn["sent"] == len(desk.stand_in.asked) == 2


def test_ver153_d_a_linked_numbers_name_is_the_one_that_the_forms_and_tables_give() -> None:
    names = {
        "conductance_S": "Conductance",
        "currents_A.Cl-": "Cl⁻ current",
        "stabilisation_currents_A.Cl-": "Cl⁻ stabilisation current",
        "transport_number": "Transport number",
        BIAS: "Bias",
        "charge.ph": "pH",
        "variables.gap": "gap",
    }
    assert {key: _quantity(key) for key in names} == names


def test_ver153_k_a_refused_value_is_said_without_the_count_and_the_file_of_its_problems(
    desk: Desk,
) -> None:
    model = {"item": STUDY, "path": "physics.model", "value": "npp"}
    assert desk.call("set_value", model)["status"] == "refused"
    [refusal] = [each for each in desk.entries() if each["kind"] == "refusal"]
    assert (refusal["label"], refusal["item"]) == ("Model", STUDY)
    assert refusal["message"] == (
        "Model is npp, which is not a physics model. Use epnp-ns, pb, pb-linear, pnp, pnp-ns or "
        "poisson."
    )
    assert not {"<", "\n", "yaml"} & set(refusal["message"].split())


def test_ver153_k_what_was_done_is_said_in_words_and_an_action_unknown_by_its_raw_name(
    desk: Desk,
) -> None:
    session = desk.project.session()
    runs = []
    for bias in (0.01, 0.02):
        desk.project.studies.set_value(TUBE, BIAS, bias)
        run = session.run(desk.project.studies.case(TUBE)).directory
        runs.append(run.relative_to(desk.root).as_posix())
    desk.ask(
        Play(
            calls=(
                ("compare_runs", {"first": runs[1], "second": runs[0]}),
                ("read_run", {"run": runs[0]}),
                ("export_figure", {"group": "a"}),
                ("make_coffee", {}),
            )
        ),
        Play("[[a1/case/0/left]]"),
    )
    assert [part.get("name") for part in desk.entries()[-1]["parts"]] == ["Bias"]
    compared, read_one = [each for each in desk.entries() if each["kind"] == "step"]
    names = [run.rsplit("/", 1)[1] for run in runs]
    assert compared["said"] == f"Compared the runs {names[1]} and {names[0]} of {TUBE}"
    assert (compared["runs"], read_one["runs"]) == ([runs[1], runs[0]], None)
    assert read_one["said"] == f"Read the run of {TUBE}"
    pieces = desk.read("sent-body", id="", request="1")["pieces"]
    [called] = [each for each in pieces if each["who"] == "model"]
    assert called["names"] == ["Compare runs", "Read run", "export_figure", "make_coffee"]
    assert called["actions"][:2] == ["compare_runs", "read_run"]
    desk.set(0.05)
    [edit] = [each for each in desk.entries() if each["kind"] == "edit"]
    assert edit["title"] == edit["label"].removeprefix("Assistant: ") != edit["label"]


def test_ver149_c_a_conversation_deleted_as_it_runs_is_not_read_from_memory(desk: Desk) -> None:
    desk.send(Play(held=True), text="A planted word.")
    assert desk.stand_in.wait_for(1)
    id_ = desk.read("conversation")["id"]
    assert desk.read("conversation", id=id_)["entries"]
    desk.write("forget", conversation=id_)
    with pytest.raises(InvalidValueError, match="was deleted or cannot be read"):
        desk.read("conversation", id=id_)
    desk.stand_in.release()


def test_ver147_c_a_page_that_shows_another_project_changes_nothing(
    desk: Desk, tmp_path: Path
) -> None:
    address = desk.read("state")["address"]
    desk.write("disable")
    desk.opened.switch(Project.create(tmp_path / "other"))
    with pytest.raises(InvalidValueError, match="another project"):
        desk.write("enable", address=address)
    assert desk.read("state")["service"] is None
    assert desk.read("conversations")["conversations"] == []
