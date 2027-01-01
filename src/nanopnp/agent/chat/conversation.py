"""A conversation with the model service: its file, which is the list of what was sent, and a turn.

The file holds every message as its format writes it, so that each request can be written again
byte for byte, and beside them what the page draws.
"""

from __future__ import annotations

import json
import logging
import os
import re
import secrets
import threading
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Any, Final, Literal, Protocol

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError

from nanopnp.agent.actions import ACTIONS, Outcome
from nanopnp.agent.chat import service as services
from nanopnp.agent.chat.formats import FORMATS, ChatFormat, Ending, Form, Given, Said, written
from nanopnp.agent.chat.formats import Asked as Called
from nanopnp.agent.chat.key import Keys
from nanopnp.agent.chat.numbers import Had, Now, Part, checked
from nanopnp.agent.chat.offered import forms
from nanopnp.agent.chat.outgoing import Outgoing
from nanopnp.agent.chat.sending import Failure, Line, ServiceError, post
from nanopnp.agent.chat.service import Service, read_service
from nanopnp.agent.chat.words import INSTRUCTIONS
from nanopnp.agent.own import named, own_file
from nanopnp.agent.record import json_ready, sendable
from nanopnp.core.errors import InvalidValueError

__all__ = [
    "CONVERSATIONS_FOLDER",
    "CONVERSATION_SCHEMA",
    "STEPS_MOST",
    "Conversation",
    "Deletion",
    "Done",
    "Edit",
    "Ended",
    "Entry",
    "Hands",
    "Listed",
    "Piece",
    "Refusal",
    "Sent",
    "Solve",
    "Spoken",
    "Step",
    "Turn",
    "Words",
    "conversations_folder",
    "forget_conversation",
    "leave_conversations",
    "listed_conversations",
]

logger = logging.getLogger(__name__)

CONVERSATION_SCHEMA: Final = "nanopnp/conversation/v0.11"
"""The schema that a conversation's file names."""

CONVERSATIONS_FOLDER = "agent-conversations"
"""The folder of the conversations, in the user's own settings folder and never in a project."""

STEPS_MOST = 25
"""How many requests one message of the user's may lead to."""

Reason = Literal["stopped", "limit", "cut", "declined", "full", "key", "unreached", "error"]
"""Why a turn ended other than with the assistant's last word."""

UNREAD = "arguments_that_are_no_JSON_object"
"""What a call's arguments are given under where they do not read, which every action refuses."""

_UNREAD_MOST = 500

_ID = re.compile(r"[0-9a-f]{16}")

_FILES = threading.Lock()
"""Held for one reading or one replacing of a conversation's file, and for nothing else: Windows
refuses to replace a file that another thread reads."""

_NAME = re.compile(r"[^\W\d][\w.+-]*(?:/[\w.+-]+)*")
"""A name that a text may hold within backticks: it opens with a letter and has no space."""

_NAMED_BY = frozenset(
    {
        *("directory", "first", "id", "item", "name", "parent", "path", "quantity", "run"),
        *("second", "study", "sweep"),
    }
)
"""The keys of an answer whose text is a name; every other text of an answer is words."""

_LISTS_NAMES = frozenset(
    {
        *("also", "continuum", "models", "molecular", "physics", "quantities", "runs"),
        *("studies", "study", "sweeps"),
    }
)
"""The keys whose list holds names; under a kind of item they are the items' own names."""

_KINDS = frozenset({"continuum", "molecular", "physics", "study"})

_OPEN = (
    "The turn ended before this call had its answer. Read the item again to see whether it was "
    "done.",
    "The assistant stopped before this was confirmed. Check the item to see whether it was done.",
)
"""What stands in the place of a result that a call never had, for the model and for the user."""

_UNTRIED = (
    "Your answer broke off, so none of its calls was performed.",
    "This was not done, because the assistant's answer was incomplete.",
)

_BROKEN_OFF: Mapping[Ending, tuple[Reason, str]] = {
    "cut": ("cut", "The answer was cut off at the maximum length."),
    "full": ("full", "The conversation is too long for the model. Start a new one."),
    "declined": ("declined", "The model declined to answer."),
}
"""How a turn ends on an answer that did not end by itself."""


class _Entry(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))


class _OfCall(_Entry):
    action: str
    answer: str = ""
    """The name of the call's answer, such as ``a3``."""


class Words(_Entry):
    """What the user said, as it was sent."""

    kind: Literal["words"] = "words"
    text: str


class Spoken(_Entry):
    """What the assistant said, with each of its numbers linked or marked."""

    kind: Literal["spoken"] = "spoken"
    parts: tuple[Part, ...]


class Step(_OfCall):
    """A call that was done and that no other entry tells of, such as a reading."""

    kind: Literal["step"] = "step"
    item: str | None = None
    """The item, run or sweep that the call named."""
    items: tuple[str, ...] = ()
    """All that it named: that one, or both runs of a comparison; empty in an earlier file."""


class Edit(_OfCall):
    """A change of the project that was done.

    Parameters
    ----------
    label
        What the history calls the step.
    step
        The id of its step of the history; None where the change left none.
    before, after
        Each value that it replaced and what stands there now, by its path.
    problems
        What the project is refused for since, such as a value out of its range.
    message
        What went wrong with the call beside the change, which stands; None for nothing.
    """

    kind: Literal["edit"] = "edit"
    label: str
    step: str | None = None
    item: str | None = None
    path: str | None = None
    before: dict[str, Any] | None = None
    after: dict[str, Any] | None = None
    problems: tuple[str, ...] = ()
    message: str | None = None


class Deletion(_OfCall):
    """A deletion that the user said yes to, with its step of the history.

    Parameters
    ----------
    message
        What went wrong with the call beside the deletion, which stands; None for nothing.
    """

    kind: Literal["deletion"] = "deletion"
    label: str
    step: str | None = None
    items: tuple[str, ...] = ()
    message: str | None = None


class Solve(_OfCall):
    """A request to solve, which waits in the project for the user."""

    kind: Literal["solve"] = "solve"
    request: str
    study: str
    what: str
    run: str | None = None


class Refusal(_OfCall):
    """A call that was refused, or that failed, with the value that it would have set."""

    kind: Literal["refusal"] = "refusal"
    message: str
    item: str | None = None
    path: str | None = None
    value: Any = None


class Ended(_Entry):
    """Why a turn ended other than with the assistant's last word."""

    kind: Literal["ended"] = "ended"
    reason: Reason
    text: str


Entry = Annotated[
    Words | Spoken | Step | Edit | Deletion | Solve | Refusal | Ended, Field(discriminator="kind")
]
"""A piece of the conversation as the page draws it."""


class Sent(BaseModel):
    """One request that went to the service.

    Parameters
    ----------
    messages
        How many of the conversation's messages it held.
    key
        Whether a key went with it.
    failed
        Why it had no answer; None where it had one, or where the turn was ended meanwhile.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    at: AwareDatetime
    messages: int
    bytes: int
    key: bool
    tokens_read: int | None = None
    tokens_written: int | None = None
    failed: Failure | None = None


class _File(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    schema_: Literal["nanopnp/conversation/v0.11"] = Field(
        default=CONVERSATION_SCHEMA, alias="schema"
    )
    id: str = Field(pattern=r"^[0-9a-f]{16}$")
    project: str
    at: AwareDatetime
    endpoint: str
    format: services.Format
    model: str
    system: str
    tools: tuple[Form, ...]
    messages: tuple[dict[str, Any], ...] = ()
    sent: tuple[Sent, ...] = ()
    shown: tuple[Entry, ...] = ()
    left: bool = False
    """Whether the user left it, so that no words go on in it by themselves."""


@dataclass(frozen=True)
class Listed:
    """A kept conversation, by its id, with when it began, its first words and its service."""

    id: str
    at: str
    words: str
    endpoint: str
    format: str
    model: str


@dataclass(frozen=True)
class Piece:
    """One piece of a request, in the order in which it was sent.

    Parameters
    ----------
    who
        The instructions, the forms of the actions, the user's words, the model's answer as it
        went back, or what an action answered.
    actions
        The actions that the forms describe, that the model called, or that answered.
    """

    who: Literal["instructions", "actions", "user", "model", "answer"]
    text: str
    actions: tuple[str, ...] = ()


@dataclass(frozen=True)
class Done:
    """How a call ended, and what the page draws of it.

    Parameters
    ----------
    shown
        The entry; None for the plain one, a step or a refusal.
    """

    outcome: Outcome
    shown: Step | Edit | Deletion | Solve | Refusal | None = None


class Hands(Protocol):
    """What performs the calls of the assistant on the project."""

    def perform(self, name: str, arguments: Mapping[str, Any]) -> Done:
        """Perform one call and return how it ended; nothing is raised."""


def conversations_folder(root: str | Path) -> Path:
    """Return the folder of a project's conversations, whether or not there is one."""
    return own_file(root, CONVERSATIONS_FOLDER, "")


def _file(root: str | Path, id_: str) -> Path | None:
    return conversations_folder(root) / f"{id_}.json" if _ID.fullmatch(id_) else None


def listed_conversations(root: str | Path) -> tuple[Listed, ...]:
    """Return a project's kept conversations, the newest first.

    A file that does not read is passed over and logged.
    """
    return tuple(
        Listed(
            id=held.id,
            at=held.at.isoformat(timespec="seconds"),
            words=next((each.text for each in held.shown if isinstance(each, Words)), ""),
            endpoint=held.endpoint,
            format=held.format,
            model=held.model,
        )
        for held in _kept(root)
    )


def _kept(root: str | Path) -> list[_File]:
    # Those that read, the newest first.
    found = [
        held
        for path in conversations_folder(root).glob("*.json")
        if (held := _read(root, path)) is not None
    ]
    return sorted(found, key=lambda held: (held.at, held.id), reverse=True)


def leave_conversations(root: Path) -> None:
    """Mark the newest kept conversation as left, also for a workbench that is started later.

    Raises
    ------
    OSError
        If its file cannot be written.
    """
    newest = next(iter(_kept(root)), None)
    if newest is not None and not newest.left:
        _write(root, newest.model_copy(update={"left": True}))


def forget_conversation(root: str | Path, id_: str) -> None:
    """Delete a kept conversation, with what a write that was broken off left of it.

    One that is gone already is no error.

    Raises
    ------
    OSError
        If the file cannot be deleted.
    """
    path = _file(root, id_)
    if path is not None:
        with _FILES:
            for each in (path, *path.parent.glob(f".{path.name}.*.tmp")):
                each.unlink(missing_ok=True)


def _read(root: str | Path, path: Path) -> _File | None:
    try:
        with _FILES:
            data = path.read_bytes()
        held = _File.model_validate(json.loads(data))
    except FileNotFoundError:
        return None
    except (OSError, ValueError, RecursionError) as error:
        # A validation's own words would repeat what the file holds.
        why = "it is no conversation" if isinstance(error, ValidationError) else str(error)
        logger.warning("The conversation in %s does not read, and is passed over: %s", path, why)
        return None
    if held.project != named(root) or held.id != path.stem:
        logger.warning("The conversation in %s is another project's, and is passed over.", path)
        return None
    return held


class Conversation:
    """One conversation of a project with one service's address, format and model.

    Its lock is held for a look at a turn's state and a write of the file. Whoever holds it waits
    neither for an answer nor for the project, so any other lock may be held as it is taken.
    """

    def __init__(self, root: Path, held: _File) -> None:
        self.lock = threading.RLock()
        self._root = root
        self._held = held

    @classmethod
    def begin(cls, root: Path, service: Service) -> Conversation:
        """Return a new conversation with a service, which has no file before its first words."""
        held = _File(
            id=secrets.token_hex(8),
            project=named(root),
            at=datetime.now(UTC),
            endpoint=service.endpoint,
            format=service.format,
            model=service.model,
            system=INSTRUCTIONS,
            tools=forms(),
        )
        return cls(root, held)

    @classmethod
    def load(cls, root: Path, id_: str) -> Conversation | None:
        """Return a kept conversation, each open call settled; None where there is none."""
        path = _file(root, id_)
        held = None if path is None else _read(root, path)
        if held is None:
            return None
        found = cls(root, held)
        found._held = found._settled(held)
        return found

    @property
    def id(self) -> str:
        """What names the conversation, and its file."""
        return self._held.id

    @property
    def shown(self) -> tuple[Entry, ...]:
        """What the page draws, in order."""
        return self._held.shown

    @property
    def sent(self) -> tuple[Sent, ...]:
        """Each request that went to the service, in order."""
        return self._held.sent

    @property
    def left(self) -> bool:
        """Whether the user left it, so that no words go on in it by themselves."""
        return self._held.left

    def with_service(self, service: Service) -> bool:
        """Return whether the conversation is one with this address, format and model."""
        held = self._held
        return (held.endpoint, held.format, held.model) == (
            service.endpoint,
            service.format,
            service.model,
        )

    def body(self, request: int) -> bytes:
        """Return a request as it was sent, byte for byte, counted from 0."""
        return self._body(self._held.sent[request].messages)

    def messages(self, request: int) -> tuple[Mapping[str, Any], ...]:
        """Return the messages of a request, in order and as its format writes them."""
        return self._held.messages[: self._held.sent[request].messages]

    def pieces(self, request: int) -> tuple[Piece, ...]:
        """Return a request in pieces, each with its whole text."""
        held, format = self._held, self._format
        body = format.body(held.model, held.system, held.tools, ())
        found = [
            Piece("instructions", held.system),
            Piece("actions", _json(body["tools"]), tuple(each.name for each in held.tools)),
        ]
        waiting: list[tuple[str, str]] = []
        for message in held.messages[: held.sent[request].messages]:
            given, called = format.given(message), format.called(message)
            if given:
                found += [Piece("answer", each.text, (waiting.pop(0)[1],)) for each in given]
            elif message["role"] == "user":
                found.append(Piece("user", message["content"]))
            else:
                # Whole, since a model's thinking goes back beside its words and its calls.
                found.append(Piece("model", _json(message), tuple(name for _, name in called)))
            waiting += called
        return tuple(found)

    @property
    def endpoint(self) -> str:
        """The complete address that its requests went to."""
        return self._held.endpoint

    @property
    def model(self) -> str:
        """The model that it is with."""
        return self._held.model

    def _body(self, messages: int) -> bytes:
        held = self._held
        return written(
            self._format.body(held.model, held.system, held.tools, held.messages[:messages])
        )

    @property
    def _format(self) -> ChatFormat:
        return FORMATS[self._held.format]

    def answers(self) -> dict[str, Had]:
        """Return each answer of an action that was done, by its name, with its data as sent."""
        found = {}
        for (_, action), given in _answered(self._format, self._held.messages):
            read = json.loads(given.text)
            if read["status"] == "done":
                found[read["answer"]] = Had(action, read["data"])
        return found

    def names(self) -> frozenset[str]:
        """Return the names that the conversation has met, and those of every action."""
        met = {name for had in self.answers().values() for name in _names(had.data)}
        return frozenset({*met, *ACTIONS})

    def _settled(self, held: _File, words: tuple[str, str] = _OPEN) -> _File:
        # Gives each call that has no result one that says so. Both formats refuse a request in
        # which a call has none.
        told, shown = words
        for _, action in _open_calls(self._format, held.messages):
            refused = Refusal(action=action, message=shown)
            held = self._resulted(held, Outcome("failed", message=told), refused)
        return held

    def _resulted(
        self, held: _File, outcome: Outcome, entry: _OfCall, clean: Outgoing | None = None
    ) -> _File:
        # The file with the result of the first call that has none.
        format, messages = self._format, held.messages
        ((id_, _), *_) = _open_calls(format, messages)
        name = f"a{sum(len(format.given(message)) for message in messages) + 1}"
        result: dict[str, object] = {"answer": name, "status": outcome.status}
        if outcome.payload is not None:
            data = json_ready(outcome.payload)
            result["data"] = data if clean is None else clean.value(data)
        if outcome.message is not None:
            message = outcome.message
            result["message"] = message if clean is None else clean.words(message)
        given = Given(
            id=id_,
            text=sendable(json.dumps(result, ensure_ascii=False)),
            refused=outcome.status in ("refused", "failed"),
        )
        # The results of one answer's calls stand together, in one message of Anthropic's.
        last = _last_answer(format, messages)
        stood = [each for message in messages[last + 1 :] for each in format.given(message)]
        messages = (*messages[: last + 1], *format.results([*stood, given]))
        shown = entry.model_copy(update={"answer": name})
        return held.model_copy(update={"messages": messages, "shown": (*held.shown, shown)})

    def _put(self, held: _File) -> None:
        # Keeps what the disk has taken, with the lock held.
        _write(self._root, held)
        self._held = held


class Turn:
    """What follows one message of the user's: requests, answers and calls, until the last word.

    Parameters
    ----------
    conversation
        The conversation, of which no other turn runs.
    hands
        What performs the calls.
    keys
        The keys that the workbench holds.
    outgoing
        What takes out of a text what is never sent.
    now
        What the project holds at this moment, for the numbers of the assistant's text.
    changed
        Called after each change of the conversation, with no lock held.
    """

    def __init__(
        self,
        conversation: Conversation,
        hands: Hands,
        *,
        keys: Keys,
        outgoing: Outgoing,
        now: Now,
        changed: Callable[[], None] = lambda: None,
    ) -> None:
        self.conversation = conversation
        self._hands = hands
        self._keys = keys
        self._outgoing = outgoing
        self._now = now
        self._changed = changed
        self._line = Line()
        self._over = threading.Event()

    @property
    def over(self) -> bool:
        """Whether the turn has ended: it then sends, performs and writes nothing more."""
        return self._over.is_set()

    def say(self, text: str) -> None:
        """Keep the user's words as the next message, before :meth:`run` sends them.

        Raises
        ------
        InvalidValueError
            If they are empty, or hold the key, a structure file or a long list of numbers.
        OSError
            If the conversation cannot be written. Nothing is sent then.
        """
        if self._keys.held(text):
            raise InvalidValueError(
                "Your message contains the key of the service, which is never stored in a "
                "conversation. Remove it.",
                rule=("FR-57",),
            )
        words = self._outgoing.message(sendable(text)).strip()
        if not words:
            raise InvalidValueError("Your message is empty. Type what you want to ask.")
        conversation = self.conversation
        with conversation.lock:
            if self._over.is_set():
                return
            held = conversation._settled(conversation._held)
            conversation._put(
                held.model_copy(
                    update={
                        "messages": (*held.messages, conversation._format.words(words)),
                        "shown": (*held.shown, Words(text=words)),
                        "left": False,
                    }
                )
            )
        self._changed()

    def run(self) -> None:
        """Send the conversation, perform what the model calls and send it again, until it ends.

        Nothing is raised: whatever ends it is an entry of the conversation.
        """
        try:
            self._run()
        except ServiceError as error:
            self._finish(error.reason, str(error))
        except OSError as error:
            logger.warning("A turn of the assistant ended: %s", error)
            self._finish(
                "error",
                "The assistant stopped because the conversation or the project could not be read "
                f"or written: {error.strerror or 'the disk refused it'}.",
            )
        except Exception:
            logger.exception("A turn of the assistant failed.")
            self._finish(
                "error",
                "The assistant stopped because of an error in nanopnp. The log has the details.",
            )

    def end(self, words: str, *, forget: bool = False) -> None:
        """End the turn from outside, whatever it waits for, and write its conversation last.

        Returns at once: an answer still awaited is thrown away, and what is being performed
        leaves no word in the conversation. A turn that has ended is left as it is.

        Parameters
        ----------
        words
            Why, for the user.
        forget
            Whether the conversation is deleted instead of written.
        """
        conversation = self.conversation
        with conversation.lock:
            ended = self._over.is_set()
            self._over.set()
            self._line.cut()
            if forget:
                forget_conversation(conversation._root, conversation.id)
            elif not ended:
                self._write_end("stopped", words)
        self._changed()

    def _run(self) -> None:
        for _ in range(STEPS_MOST):
            said = self._answer()
            if said is None:
                return
            if said.ended != "calls":
                self._last_word(said)
                return
            for call in said.calls:
                if not self._perform(call):
                    return
        self._finish(
            "limit",
            f"The assistant stopped at the limit of {STEPS_MOST} requests for one message. You "
            "can tell it to continue.",
        )

    def _answer(self) -> Said | None:
        # Sends one request and keeps its answer; None where the turn is over.
        conversation = self.conversation
        service = read_service(conversation._root)
        if service is None or not service.on or not conversation.with_service(service):
            raise ServiceError(
                "Nothing more was sent, because the assistant was switched off or its service "
                "was changed.",
                reason="stopped",
            )
        # Before the request, since the user may forget the key while the answer is awaited.
        key, strike = self._keys.of(service.endpoint), self._keys.striker()
        with conversation.lock:
            if self._over.is_set():
                return None
            held = conversation._held
            body = conversation._body(len(held.messages))
            sent = Sent(
                at=datetime.now(UTC),
                messages=len(held.messages),
                bytes=len(body),
                key=key is not None,
            )
            # Written first, so that no request goes out that the list lacks.
            conversation._put(held.model_copy(update={"sent": (*held.sent, sent)}))
            line = self._line = Line()
        self._changed()
        format = conversation._format
        try:
            reply = post(service.endpoint, body, key, line, headers=format.headers)
            said = format.read(reply, strike, self._outgoing.words)
        except ServiceError as error:
            self._sent_as(sent.model_copy(update={"failed": error.reason}))
            raise
        counted = {"tokens_read": said.tokens_read, "tokens_written": said.tokens_written}
        parts = self._checked(said.text)
        with conversation.lock:
            if self._over.is_set():
                return None
            held = conversation._held
            messages = () if said.message is None else (said.message,)
            spoken = (Spoken(parts=parts),) if said.text.strip() else ()
            conversation._put(
                held.model_copy(
                    update={
                        "messages": (*held.messages, *messages),
                        "sent": (*held.sent[:-1], sent.model_copy(update=counted)),
                        "shown": (*held.shown, *spoken),
                    }
                )
            )
        self._changed()
        return said

    def _checked(self, text: str) -> tuple[Part, ...]:
        conversation = self.conversation
        return checked(text, conversation.answers(), conversation.names(), self._now)

    def _sent_as(self, sent: Sent) -> None:
        conversation = self.conversation
        with conversation.lock:
            if not self._over.is_set():
                held = conversation._held
                conversation._put(held.model_copy(update={"sent": (*held.sent[:-1], sent)}))

    def _perform(self, call: Called) -> bool:
        # Performs a call and keeps its result; whether the turn goes on.
        conversation = self.conversation
        arguments = call.arguments
        if arguments is None:
            arguments = {UNREAD: call.unread[:_UNREAD_MOST]}
        with conversation.lock:
            if self._over.is_set():
                return False
        done = self._hands.perform(call.name, arguments)
        shown = done.shown or _plain(call.name, arguments, done.outcome)
        with conversation.lock:
            if self._over.is_set():
                return False
            conversation._put(
                conversation._resulted(conversation._held, done.outcome, shown, self._outgoing)
            )
        self._changed()
        return True

    def _last_word(self, said: Said) -> None:
        if said.ended in _BROKEN_OFF:
            self._finish(*_BROKEN_OFF[said.ended], calls=_UNTRIED)
        elif not said.text.strip():
            self._finish("error", "The model returned an empty answer. Ask again.")
        else:
            with self.conversation.lock:
                self._over.set()
            self._changed()

    def _finish(self, reason: Reason, words: str, calls: tuple[str, str] = _OPEN) -> None:
        with self.conversation.lock:
            if self._over.is_set():
                return
            self._over.set()
            self._write_end(reason, words, calls)
        self._changed()

    def _write_end(self, reason: Reason, words: str, calls: tuple[str, str] = _OPEN) -> None:
        # With the lock held, and the turn marked as over.
        conversation = self.conversation
        held = conversation._settled(conversation._held, calls)
        ended = Ended(reason=reason, text=sendable(words))
        conversation._held = held.model_copy(update={"shown": (*held.shown, ended)})
        try:
            _write(conversation._root, conversation._held)
        except OSError as error:
            # The page still shows it, until the user's next message goes on from the file.
            logger.warning("The end of a turn of the assistant was not written: %s", error)


def _plain(name: str, arguments: Mapping[str, Any], outcome: Outcome) -> Step | Refusal:
    item, path = _named_by(arguments), _text(arguments, "path")
    if outcome.status in ("refused", "failed"):
        return Refusal(
            action=name,
            message=sendable(outcome.message or ""),
            item=item,
            path=path,
            # In JSON's own forms, since a model may give a key that no text can hold.
            value=json_ready({"value": arguments.get("value")})["value"],
        )
    pair = [arguments.get(each) for each in ("first", "second")]
    if name == "compare_runs" and all(isinstance(each, str) for each in pair):
        return Step(action=name, items=tuple(sendable(str(each)) for each in pair))
    return Step(action=name, item=item, items=() if item is None else (item,))


def _named_by(arguments: Mapping[str, Any]) -> str | None:
    # The item, run or sweep that a call names, as far as its arguments say.
    kind, name = _text(arguments, "kind"), _text(arguments, "name")
    if kind is not None and name is not None:
        return f"{kind}/{name}"
    study = _text(arguments, "study")
    if study is not None:
        return f"study/{study.removeprefix('study/')}"
    return _text(arguments, "item", "run", "sweep", "name")


def _text(arguments: Mapping[str, Any], *names: str) -> str | None:
    found = (arguments.get(name) for name in names)
    return next((sendable(each) for each in found if isinstance(each, str)), None)


def _last_answer(format: ChatFormat, messages: Sequence[Mapping[str, Any]]) -> int:
    # The place of the last message that holds calls, or -1.
    places = range(len(messages) - 1, -1, -1)
    return next((place for place in places if format.called(messages[place])), -1)


def _open_calls(format: ChatFormat, messages: Sequence[Mapping[str, Any]]) -> list[tuple[str, str]]:
    # The calls of the last answer that have no result. Those before it had theirs, or it would not
    # have been asked for.
    last = _last_answer(format, messages)
    if last < 0:
        return []
    given = sum(len(format.given(message)) for message in messages[last + 1 :])
    return format.called(messages[last])[given:]


def _answered(
    format: ChatFormat, messages: Sequence[Mapping[str, Any]]
) -> Iterator[tuple[tuple[str, str], Given]]:
    # Each call with its result. They go by their order, since a service may use an id again.
    waiting: list[tuple[str, str]] = []
    for message in messages:
        for given in format.given(message):
            yield waiting.pop(0), given
        waiting += format.called(message)


def _names(value: object, key: str = "") -> Iterator[str]:
    # The names in an answer's data: its keys, and the texts under a key that gives a name.
    if isinstance(value, Mapping):
        kind, name = value.get("kind"), value.get("name")
        if isinstance(kind, str) and isinstance(name, str):
            yield from _name(f"{kind}/{name}")
        for each, held in value.items():
            yield from _name(each)
            yield from _names(held, each)
        if key == "studies" and isinstance(name, str):
            yield from _name(f"study/{name}")
    elif isinstance(value, list):
        for held in value:
            if not isinstance(held, str):
                yield from _names(held, key)
            elif key in _LISTS_NAMES:
                yield from _name(held)
                if key in _KINDS:
                    yield from _name(f"{key}/{held}")
    elif isinstance(value, str) and key in _NAMED_BY:
        yield from _name(value)


def _name(text: str) -> Iterator[str]:
    if _NAME.fullmatch(text) is not None:
        yield text


def _write(root: Path, held: _File) -> None:
    # Readable by the user alone from its first byte, and whole or not at all.
    path = _file(root, held.id)
    assert path is not None
    path.parent.parent.parent.mkdir(parents=True, exist_ok=True)
    for folder in (path.parent.parent, path.parent):
        folder.mkdir(mode=0o700, exist_ok=True)
    text = json.dumps(held.model_dump(by_alias=True), default=_instant)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.{secrets.token_hex(4)}.tmp")
    try:
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="ascii") as handle:
            handle.write(text)
        with _FILES:
            temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False)


def _instant(value: object) -> str:
    assert isinstance(value, datetime)
    return value.isoformat()
