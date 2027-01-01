"""A conversation with the model service, its file and its turns (VER-147 (d), VER-149)."""

from __future__ import annotations

import json
import stat
import sys
import threading
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from nanopnp import Project
from nanopnp.agent.actions import Outcome, perform
from nanopnp.agent.chat.conversation import (
    STEPS_MOST,
    UNREAD,
    Conversation,
    Done,
    Ended,
    Hands,
    Refusal,
    Spoken,
    Step,
    Turn,
    Words,
    conversations_folder,
    forget_conversation,
    listed_conversations,
)
from nanopnp.agent.chat.key import STRUCK, Keys
from nanopnp.agent.chat.offered import OFFERED
from nanopnp.agent.chat.outgoing import Outgoing
from nanopnp.agent.chat.service import Format, Service, set_service, switch_off, switch_on
from nanopnp.core.errors import InvalidValueError
from nanopnp_dev.stand_in import Play, StandIn
from tests.tier1.agent.test_agent_budget import config
from tests.tier1.api.test_project_preflight import BIAS, TUBE, charged

__all__ = ["config"]

KEY = "sk-planted/key+0123456789"
WAIT_S = 30.0
READ: tuple[str, dict[str, object]] = ("read_run", {"run": "runs/a"})
SET: tuple[str, dict[str, object]] = ("set_value", {"item": "study/a", "path": "x", "value": 1.5})

pytestmark = pytest.mark.usefixtures("config")


@dataclass
class Played:
    """Hands that answer from what a test wrote, and keep what they were asked."""

    answers: Mapping[str, Outcome] = field(default_factory=dict)
    asked: list[tuple[str, Mapping[str, Any]]] = field(default_factory=list)
    held: threading.Event | None = None
    begun: threading.Event = field(default_factory=threading.Event)

    def perform(self, name: str, arguments: Mapping[str, Any]) -> Done:
        self.asked.append((name, arguments))
        self.begun.set()
        if self.held is not None:
            assert self.held.wait(WAIT_S)
        return Done(self.answers.get(name, Outcome("done", {"name": name})))


@dataclass
class Desk:
    """A project whose assistant is switched on at a stand-in."""

    root: Path
    stand_in: StandIn
    service: Service
    keys: Keys = field(default_factory=Keys)

    def begin(self) -> Conversation:
        return Conversation.begin(self.root, self.service)

    def turn(self, conversation: Conversation, hands: Hands | None = None) -> Turn:
        return Turn(
            conversation,
            Played() if hands is None else hands,
            keys=self.keys,
            outgoing=Outgoing(self.root),
            now=lambda *_: None,
        )

    def ask(
        self, conversation: Conversation, text: str = "Go on.", hands: Hands | None = None
    ) -> Turn:
        turn = self.turn(conversation, hands)
        turn.say(text)
        turn.run()
        assert turn.over
        return turn

    def loaded(self, conversation: Conversation) -> Conversation:
        found = Conversation.load(self.root, conversation.id)
        assert found is not None
        return found

    @property
    def bodies(self) -> list[bytes]:
        return [asked.body for asked in self.stand_in.asked]


@pytest.fixture(params=["openai", "anthropic"])
def desk(tmp_path: Path, request: pytest.FixtureRequest) -> Iterator[Desk]:
    root = Project.create(tmp_path / "project").root
    with StandIn() as stand_in:
        yield Desk(root, stand_in, _service(root, stand_in, request.param))


def _service(root: Path, stand_in: StandIn, format: Format, model: str = "small") -> Service:
    made = set_service(root, address=stand_in.address, format=format, model=model)
    return switch_on(root, made.endpoint)


def _results(body: bytes) -> list[dict[str, Any]]:
    # The results of the calls in a request, in their order and in either format.
    found = []
    for message in json.loads(body)["messages"]:
        if message["role"] == "tool":
            found.append(json.loads(message["content"]))
        elif message["role"] == "user" and isinstance(message["content"], list):
            found += [json.loads(block["content"]) for block in message["content"]]
    return found


def _ended(conversation: Conversation) -> Ended:
    last = conversation.shown[-1]
    assert isinstance(last, Ended)
    return last


def _in_thread(work: Callable[[], None]) -> threading.Thread:
    thread = threading.Thread(target=work, daemon=True)
    thread.start()
    return thread


def test_ver149_a_the_kept_conversation_writes_each_request_again_byte_for_byte(
    desk: Desk,
) -> None:
    data = {"µ": 1.2e-9, "tall": 10**30, "none": None, "José": [0.1 + 0.2, "\ud800"]}
    odd = Outcome("done", data)
    calls = tuple((name, {"value": 1e-7, "é": "\u2212\ud83d\ude00"}) for name in OFFERED)
    desk.stand_in.play(
        Play("First.", calls=calls[:20], thinking="Which?"),
        Play(calls=calls[20:]),
        Play("It is **done**.\n"),
        Play("Yes."),
    )
    conversation = desk.begin()
    desk.ask(conversation, "Read it \u201call\u201d.", Played(dict.fromkeys(OFFERED, odd)))
    desk.ask(conversation, "Sure?")
    assert len(desk.bodies) == 4
    assert _same(conversation, desk.bodies)
    kept = desk.loaded(conversation)
    assert _same(kept, desk.bodies)
    assert kept.shown == conversation.shown
    assert [sent.bytes for sent in kept.sent] == [len(body) for body in desk.bodies]
    assert [sent.tokens_read for sent in kept.sent] == [100] * 4
    assert [sent.messages for sent in kept.sent] == [len(kept.messages(at)) for at in range(4)]


def _same(conversation: Conversation, bodies: list[bytes]) -> bool:
    # A bare comparison, since pytest would look for the differences of two long texts for minutes.
    return [conversation.body(place) for place in range(len(bodies))] == bodies


def test_ver147_d_the_results_of_two_calls_go_back_in_their_order_under_their_names(
    desk: Desk,
) -> None:
    refused = Outcome("refused", message=f"{desk.root}/studies/a.yaml has no x.")
    desk.stand_in.play(
        Play(calls=(READ, SET)), Play(calls=(("read_run", "{not JSON"),)), Play("Two.")
    )
    hands = Played({"set_value": refused})
    desk.ask(conversation := desk.begin(), hands=hands)
    assert _results(desk.bodies[1]) == [
        {"answer": "a1", "status": "done", "data": {"name": "read_run"}},
        {"answer": "a2", "status": "refused", "message": "studies/a.yaml has no x."},
    ]
    assert hands.asked == [READ, SET, ("read_run", {UNREAD: "{not JSON"})]
    words, step, refusal, unread, spoken = conversation.shown
    assert isinstance(words, Words) and words.text == "Go on."
    assert isinstance(step, Step) and (step.answer, step.item) == ("a1", "runs/a")
    assert isinstance(refusal, Refusal)
    assert (refusal.answer, refusal.item, refusal.path) == ("a2", "study/a", "x")
    assert refusal.value == 1.5
    assert unread.kind == "step"
    assert isinstance(spoken, Spoken)


def test_ver147_d_arguments_that_do_not_read_are_refused_by_every_action(desk: Desk) -> None:
    for name in OFFERED:
        ended = perform(desk.root, name, {UNREAD: "{not JSON"}, actor="a test")
        assert ended.status == "refused"
        assert UNREAD in (ended.message or "")


@pytest.mark.parametrize(
    ("play", "reason", "says"),
    [
        (Play("It is", end="cut"), "cut", "cut off at the maximum length"),
        (Play("No.", end="declined"), "declined", "declined"),
        (Play(status=400, error="maximum context length is 4096"), "full", "too long"),
        (Play(status=500, error="Out of memory."), "error", "Out of memory."),
        (Play(status=401, error=f"Wrong key {KEY}."), "key", "Paste the key"),
        (Play("Half", broken=True), "unreached", "was lost"),
        (Play(""), "error", "empty"),
    ],
)
def test_ver147_d_an_answer_that_ends_badly_is_said_and_followed_by_no_request(
    play: Play, reason: str, says: str, desk: Desk
) -> None:
    desk.keys.paste(desk.service.endpoint, KEY)
    desk.stand_in.play(play)
    desk.ask(conversation := desk.begin())
    assert _ended(conversation).reason == reason
    assert says in _ended(conversation).text
    assert len(desk.bodies) == 1
    # The user's next message goes out, whatever the last one ended in.
    desk.stand_in.play(Play("Now."))
    desk.ask(desk.loaded(conversation), "Again?")
    assert len(desk.bodies) == 2
    assert KEY not in _kept(desk)


def _kept(desk: Desk) -> str:
    return "".join(
        path.read_text(encoding="utf-8") for path in conversations_folder(desk.root).iterdir()
    )


def test_ver147_d_a_turn_of_too_many_requests_ends_and_leaves_no_call_without_a_result(
    desk: Desk,
) -> None:
    desk.stand_in.play(*[Play(calls=(READ,))] * STEPS_MOST, Play("On."))
    desk.ask(conversation := desk.begin())
    assert _ended(conversation).reason == "limit"
    assert len(desk.bodies) == STEPS_MOST
    desk.ask(conversation, "Go on.")
    assert len(_results(desk.bodies[-1])) == STEPS_MOST


@pytest.mark.parametrize("left", ["stopped", "cut", "dropped"])
def test_ver147_d_a_call_left_without_a_result_gets_one_ahead_of_the_users_next_words(
    left: str, desk: Desk
) -> None:
    held = threading.Event()
    hands = Played(held=held)
    conversation = desk.begin()
    if left == "cut":
        desk.stand_in.play(Play(calls=(READ, SET), end="cut"))
        desk.ask(conversation, hands=hands)
        assert hands.asked == []
    else:
        desk.stand_in.play(Play(calls=(READ, SET)))
        turn = desk.turn(conversation, hands)
        turn.say("Read it.")
        thread = _in_thread(turn.run)
        assert hands.begun.wait(WAIT_S)
        if left == "stopped":
            turn.end("You stopped the assistant.")
            held.set()
            thread.join(WAIT_S)
            assert [name for name, _ in hands.asked] == ["read_run"]
        else:
            # As a workbench that is killed leaves it: loaded while the call has no result.
            conversation = desk.loaded(conversation)
    assert [entry.kind for entry in conversation.shown[1:3]] == ["refusal", "refusal"]
    desk.stand_in.play(Play("Once more."))
    desk.ask(conversation, "And now?")
    held.set()
    results = _results(desk.bodies[1])
    assert [each["answer"] for each in results] == ["a1", "a2"]
    assert {each["status"] for each in results} == {"failed"}
    says = "none of its calls was performed" if left == "cut" else "Read the item again"
    assert all(says in each["message"] for each in results)
    last = json.loads(desk.bodies[1])["messages"][-1]
    assert last == {"role": "user", "content": "And now?"}


def test_ver149_c_a_result_that_came_before_the_workbench_ended_is_kept(desk: Desk) -> None:
    class Second(Played):
        def perform(self, name: str, arguments: Mapping[str, Any]) -> Done:
            if self.asked:
                kept = desk.loaded(conversation)
                desk.stand_in.play(Play("Yes."))
                desk.ask(kept, "Now?")
            return super().perform(name, arguments)

    desk.stand_in.play(Play(calls=(READ, SET)))
    conversation = desk.begin()
    turn = desk.turn(conversation, Second())
    turn.say("Read it.")
    turn.run()
    assert [each["status"] for each in _results(desk.bodies[1])] == ["done", "failed"]


def test_ver153_k_a_step_keeps_both_runs_of_a_comparison_and_an_earlier_file_still_reads(
    desk: Desk,
) -> None:
    pair = {"first": "runs/a/1", "second": "runs/b/2"}
    desk.stand_in.play(Play(calls=(("compare_runs", pair), READ)), Play("So."))
    desk.ask(conversation := desk.begin())
    assert [each.items for each in conversation.shown if isinstance(each, Step)] == [
        ("runs/a/1", "runs/b/2"),
        ("runs/a",),
    ]
    (path,) = conversations_folder(desk.root).iterdir()
    held = json.loads(path.read_text(encoding="utf-8"))
    for each in held["shown"]:
        each.pop("items", None)
    path.write_text(json.dumps(held), encoding="utf-8")
    earlier = [each for each in desk.loaded(conversation).shown if isinstance(each, Step)]
    assert [(each.item, each.items) for each in earlier] == [(None, ()), ("runs/a", ())]


def test_ver149_c_the_file_is_the_users_alone_and_in_no_project_or_copy_of_it(
    desk: Desk, tmp_path: Path
) -> None:
    desk.stand_in.play(Play("Hello."))
    desk.ask(conversation := desk.begin(), "A planted word.")
    (path,) = conversations_folder(desk.root).iterdir()
    assert not path.is_relative_to(desk.root)
    assert path.stem == conversation.id
    if sys.platform != "win32":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700
    copy = Project.open(desk.root).export(tmp_path / "copy")
    for folder in (desk.root, copy):
        texts = [each.read_bytes() for each in Path(folder).rglob("*") if each.is_file()]
        assert texts
        assert not any(b"planted word" in text for text in texts)


def test_ver149_c_another_address_format_or_model_is_another_conversation(desk: Desk) -> None:
    desk.stand_in.play(Play("Hello."), Play("Hello again."))
    desk.ask(first := desk.begin(), "A planted word.")
    other = "anthropic" if desk.service.format == "openai" else "openai"
    for changed in (
        _service(desk.root, desk.stand_in, desk.service.format, "large"),
        _service(desk.root, desk.stand_in, other),  # type: ignore[arg-type]
    ):
        assert not first.with_service(changed)
        # The one that is left sends nothing to a service that is no longer its own.
        desk.ask(first, "Still there?")
        assert _ended(first).reason == "stopped"
        assert len(desk.bodies) == 1
    second = Conversation.begin(desk.root, changed)
    desk.ask(second, "Hello.")
    assert b"planted word" not in desk.bodies[-1]
    assert [each.id for each in listed_conversations(desk.root)] == [second.id, first.id]
    assert listed_conversations(desk.root)[1].words == "A planted word."


def test_ver147_a_an_assistant_switched_off_as_it_works_sends_nothing_more(desk: Desk) -> None:
    class Off(Played):
        def perform(self, name: str, arguments: Mapping[str, Any]) -> Done:
            switch_off(desk.root)
            return super().perform(name, arguments)

    desk.stand_in.play(Play(calls=(READ,)), Play("Never."))
    desk.ask(conversation := desk.begin(), hands=Off())
    assert len(desk.bodies) == 1
    assert _ended(conversation).reason == "stopped"


@pytest.mark.parametrize("forget", [False, True])
def test_ver149_c_an_answer_still_awaited_writes_no_conversation_back(
    forget: bool, desk: Desk
) -> None:
    desk.stand_in.play(Play(calls=(READ,), held=True), Play("Never."))
    conversation, hands = desk.begin(), Played()
    turn = desk.turn(conversation, hands)
    turn.say("Go on.")
    thread = _in_thread(turn.run)
    assert desk.stand_in.wait_for(1)
    turn.end("You started a new conversation.", forget=forget)
    folder = conversations_folder(desk.root)
    stood = {path: path.read_bytes() for path in folder.iterdir()}
    assert len(stood) == (0 if forget else 1)
    desk.stand_in.release()
    thread.join(WAIT_S)
    assert not thread.is_alive()
    assert {path: path.read_bytes() for path in folder.iterdir()} == stood
    assert len(desk.bodies) == 1
    assert hands.asked == []
    if not forget:
        assert _ended(desk.loaded(conversation)).text == "You started a new conversation."


def test_ver149_c_a_kept_conversation_that_is_deleted_leaves_no_file(desk: Desk) -> None:
    desk.stand_in.play(Play("Hello."))
    desk.ask(conversation := desk.begin())
    forget_conversation(desk.root, f"../{conversations_folder(desk.root).name}/{conversation.id}")
    assert len(listed_conversations(desk.root)) == 1
    # A write that was broken off leaves its copy, which holds as much.
    folder = conversations_folder(desk.root)
    (folder / f".{conversation.id}.json.1.0a.tmp").write_text("What was sent.", encoding="utf-8")
    forget_conversation(desk.root, conversation.id)
    assert list(folder.iterdir()) == []
    assert Conversation.load(desk.root, conversation.id) is None


def test_ver149_a_a_page_that_reads_a_conversation_does_not_cost_the_turn_its_answer(
    desk: Desk, monkeypatch: pytest.MonkeyPatch
) -> None:
    # As Windows has it: no file is replaced while another thread holds it open.
    reading, begun, go_on = threading.Event(), threading.Event(), threading.Event()
    read, replace = Path.read_bytes, Path.replace

    def slowly(path: Path) -> bytes:
        if path.suffix != ".json" or threading.current_thread() is threading.main_thread():
            return read(path)
        reading.set()
        begun.set()
        # Not a wait for time: the turn's write either waits for this reader or is refused.
        go_on.wait(0.5)
        reading.clear()
        return read(path)

    def replaced(path: Path, target: Path) -> Path:
        if reading.is_set():
            go_on.set()
            raise PermissionError(13, "The file is open in another program")
        return replace(path, target)

    desk.stand_in.play(Play("The answer."))
    turn = desk.turn(conversation := desk.begin())
    turn.say("Go on.")
    monkeypatch.setattr(Path, "read_bytes", slowly)
    monkeypatch.setattr(Path, "replace", replaced)
    page = _in_thread(lambda: str(listed_conversations(desk.root)))
    assert begun.wait(WAIT_S)
    turn.run()
    page.join(WAIT_S)
    assert isinstance(conversation.shown[-1], Spoken)


def test_ver148_a_message_or_an_answer_that_holds_the_key_does_not_keep_it(desk: Desk) -> None:
    desk.keys.paste(desk.service.endpoint, KEY)
    conversation = desk.begin()
    with pytest.raises(InvalidValueError) as error:
        desk.turn(conversation).say(f"Use {KEY}.")
    assert KEY not in str(error.value)
    assert not conversations_folder(desk.root).exists()
    desk.stand_in.play(
        Play(f"It is {KEY}.", calls=(("read_run", {"run": KEY}),), thinking=KEY), Play("Done.")
    )
    hands = Played()
    desk.ask(conversation, hands=hands)
    assert hands.asked == [("read_run", {"run": STRUCK})]
    assert KEY not in _kept(desk)
    assert [sent.key for sent in conversation.sent] == [True, True]


def test_ver151_a_number_is_linked_to_an_answer_of_a_conversation_that_was_kept(
    tmp_path: Path,
) -> None:
    root = charged(tmp_path).project.root
    item = f"study/{TUBE}"

    class Real(Played):
        def perform(self, name: str, arguments: Mapping[str, Any]) -> Done:
            return Done(perform(root, name, arguments, actor="a test"))

    with StandIn() as stand_in:
        desk = Desk(root, stand_in, _service(root, stand_in, "openai"))
        read = ("read_item", {"item": item, "path": BIAS})
        text = f"`{item}` has [[a1/values/0/value]] at `{BIAS}`, not 3 V."
        stand_in.play(Play(calls=(read,)), Play("Read."), Play(text))
        desk.ask(conversation := desk.begin(), hands=Real())
        desk.ask(kept := desk.loaded(conversation), "How much?")
    spoken = kept.shown[-1]
    assert isinstance(spoken, Spoken)
    _, linked, between, marked, _ = spoken.parts
    assert linked.kind == "linked"
    assert linked.value == kept.answers()["a1"].data["values"][0]["value"]  # type: ignore[index]
    assert linked.of is not None and (linked.of.names, linked.of.path) == ((item,), BIAS)
    # What the project holds is not asked for here, so the number reads as changed.
    assert linked.changed
    assert between.kind == "text"
    assert (marked.kind, marked.text) == ("marked", "3 V")


def test_ver151_b_a_plot_groups_id_and_an_ions_quantity_are_names_that_no_digit_is_marked_in(
    desk: Desk,
) -> None:
    results = {
        "plot_groups": [{"id": "c_Na-_mol_m3", "quantity": "c_Na+_mol_m3"}],
        "quantities": ["x2_A"],
    }
    text = "`c_Na-_mol_m3` draws `c_Na+_mol_m3`, and `x2_A` is listed."
    desk.stand_in.play(Play(calls=(("read_results", {}),)), Play(text))
    conversation = desk.begin()
    desk.ask(conversation, hands=Played({"read_results": Outcome("done", {"results": results})}))
    spoken = conversation.shown[-1]
    assert isinstance(spoken, Spoken)
    assert [(part.kind, part.text) for part in spoken.parts] == [("text", text)]
