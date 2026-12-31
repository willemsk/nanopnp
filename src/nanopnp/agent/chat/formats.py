"""The two formats that a request and its answer are written in, OpenAI's and Anthropic's."""

from __future__ import annotations

import json
import math
import re
from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping, Sequence
from typing import Any, ClassVar, Literal, NoReturn

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from nanopnp.agent.chat import service
from nanopnp.agent.chat.sending import Reply, ServiceError
from nanopnp.core.errors import InvalidValueError

__all__ = [
    "FORMATS",
    "SERVICE_WORDS_MOST",
    "Asked",
    "ChatFormat",
    "Ending",
    "Form",
    "Given",
    "Said",
    "written",
]

SERVICE_WORDS_MOST = 500
"""How much of a service's own words on an error is shown, in characters."""

ANTHROPIC_VERSION = "2026-10-21"
"""The version of Anthropic's message format that a request names."""

ANTHROPIC_MAX_TOKENS = 16_000
"""The longest answer that is asked for, which that format wants to be told; OpenAI's does not."""

Ending = Literal["end", "calls", "cut", "declined", "full"]
"""How an answer ended: by itself, with calls of actions, at its longest, by the model's refusal, or
where the conversation reached the model's context."""

Words = Callable[[str], str]

# What services say of a conversation that is too long for the model.
_TOO_LONG = re.compile(
    r"context[_ ](?:length|size|window)|maximum context|prompt is too long", re.IGNORECASE
)


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True)


class Form(_Frozen):
    """An action as the model is told of it."""

    name: str
    description: str
    parameters: dict[str, Any]
    """The JSON Schema of its arguments."""


class Asked(_Frozen):
    """A call of an action in an answer."""

    id: str
    name: str
    arguments: dict[str, Any] | None
    """The arguments; None where they are no JSON object."""
    unread: str = ""
    """The text that stood in the place of the arguments where they do not read."""


class Given(_Frozen):
    """The result of a call, which goes back to the model."""

    id: str
    text: str
    refused: bool = False


class Said(_Frozen):
    """What an answer says."""

    text: str
    calls: tuple[Asked, ...]
    message: dict[str, Any] | None
    """The answer to go back in the next request; None where it says nothing.

    It is as it came, less what a service refuses there: an empty text, and arguments that do not
    read, in whose place an empty object stands.
    """
    ended: Ending
    tokens_read: int | None = None
    """How many tokens the service counted in the request, where it says so."""
    tokens_written: int | None = None


def written(body: Mapping[str, Any]) -> bytes:
    """Return a request's body as the bytes that are sent, the same ones each time."""
    text = json.dumps(body, ensure_ascii=False, allow_nan=False)
    return text.encode("utf-8", "replace")


class ChatFormat(ABC):
    """How a conversation is written as requests, and an answer is read."""

    headers: ClassVar[Mapping[str, str]] = {}
    """What a request needs beside its body and its key."""

    @abstractmethod
    def body(
        self,
        model: str,
        system: str,
        tools: Sequence[Form],
        messages: Sequence[Mapping[str, Any]],
    ) -> dict[str, Any]:
        """Return the body of a request that holds these messages."""

    @abstractmethod
    def results(self, given: Sequence[Given]) -> list[dict[str, Any]]:
        """Return the messages that give the results of an answer's calls, in their order."""

    @abstractmethod
    def called(self, message: Mapping[str, Any]) -> list[tuple[str, str]]:
        """Return the id and the action of each call in a message of a conversation."""

    @abstractmethod
    def given(self, message: Mapping[str, Any]) -> list[Given]:
        """Return the results in a message, as :meth:`results` wrote them."""

    def words(self, text: str) -> dict[str, Any]:
        """Return the message that holds the user's words."""
        return {"role": "user", "content": text}

    def read(self, reply: Reply, strike: Words, clean: Words) -> Said:
        """Return what an answer says.

        Parameters
        ----------
        strike
            What strikes the key out of a text. Every text of the answer goes through it.
        clean
            What takes the user's folders out of the service's words on an error.

        Raises
        ------
        ServiceError
            If the service refused the request, or its answer does not read.
        """
        try:
            payload = _struck(json.loads(reply.body, **_STRICT), strike)
        except (ValueError, RecursionError, InvalidValueError):
            payload = None
        failed = isinstance(payload, dict) and bool(payload.get("error"))
        if not 200 <= reply.status < 300 or failed:
            raise _refused(reply.status, payload, clean)
        try:
            said = self._said(payload, strike)
        except ValidationError:
            said = None
        if said is None:
            raise ServiceError(
                "The service's answer does not read in the format that is set. Check that the "
                "address and the format are the ones that the service gives.",
                reason="error",
            )
        return said

    @abstractmethod
    def _said(self, payload: object, strike: Words) -> Said | None: ...


class _Function(_Frozen):
    name: str
    arguments: Any = None


class _ToolCall(_Frozen):
    id: str
    function: _Function


class _Message(_Frozen):
    content: str | None = None
    tool_calls: list[_ToolCall] | None = None
    refusal: str | None = None


class _Choice(_Frozen):
    message: _Message
    finish_reason: str | None = None


class _Usage(_Frozen):
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    input_tokens: int | None = None
    output_tokens: int | None = None


class _Completion(_Frozen):
    choices: list[_Choice] = Field(min_length=1)
    usage: _Usage | None = None


class _OpenAI(ChatFormat):
    def body(
        self,
        model: str,
        system: str,
        tools: Sequence[Form],
        messages: Sequence[Mapping[str, Any]],
    ) -> dict[str, Any]:
        # No limit on the answer: the services do not agree on its name.
        return {
            "model": model,
            "messages": [{"role": "system", "content": system}, *messages],
            "tools": [{"type": "function", "function": tool.model_dump()} for tool in tools],
        }

    def results(self, given: Sequence[Given]) -> list[dict[str, Any]]:
        return [{"role": "tool", "tool_call_id": each.id, "content": each.text} for each in given]

    def called(self, message: Mapping[str, Any]) -> list[tuple[str, str]]:
        return [(call["id"], call["function"]["name"]) for call in message.get("tool_calls") or []]

    def given(self, message: Mapping[str, Any]) -> list[Given]:
        if message["role"] != "tool":
            return []
        return [Given(id=message["tool_call_id"], text=message["content"])]

    def _said(self, payload: object, strike: Words) -> Said | None:
        completion = _Completion.model_validate(payload)
        choice, usage = completion.choices[0], completion.usage or _Usage()
        message, calls = choice.message, []
        assert isinstance(payload, dict)
        # The answer as it came, with what this class does not read, but always as the assistant's:
        # under another role it would read as the user's words or as an action's answer.
        came: dict[str, Any] = payload["choices"][0]["message"] | {"role": "assistant"}
        for call, sent in zip(message.tool_calls or [], came.get("tool_calls") or [], strict=True):
            arguments, instead = _arguments(call.function.arguments, strike)
            if instead is not None:
                sent["function"]["arguments"] = instead
            calls.append(_asked(call.id, call.function.name, arguments))
        text = message.content or message.refusal or ""
        ended: Ending = "calls" if calls else "end"
        if choice.finish_reason == "length":
            ended = "cut"
        elif choice.finish_reason == "content_filter" or message.refusal:
            ended = "declined"
        return Said(
            text=text,
            calls=tuple(calls),
            message=came if text or calls else None,
            ended=ended,
            tokens_read=usage.prompt_tokens,
            tokens_written=usage.completion_tokens,
        )


class _Block(_Frozen):
    type: str
    text: str = ""
    id: str = ""
    name: str = ""
    input: Any = None


class _MessageAnswer(_Frozen):
    content: list[_Block]
    stop_reason: str | None = None
    usage: _Usage | None = None


class _Anthropic(ChatFormat):
    headers: ClassVar[Mapping[str, str]] = {"anthropic-version": ANTHROPIC_VERSION}

    _ENDINGS: ClassVar[Mapping[str | None, Ending]] = {
        "max_tokens": "cut",
        "refusal": "declined",
        "model_context_window_exceeded": "full",
    }

    def body(
        self,
        model: str,
        system: str,
        tools: Sequence[Form],
        messages: Sequence[Mapping[str, Any]],
    ) -> dict[str, Any]:
        return {
            "model": model,
            "max_tokens": ANTHROPIC_MAX_TOKENS,
            "system": system,
            "tools": [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.parameters,
                }
                for tool in tools
            ],
            "messages": list(messages),
        }

    def results(self, given: Sequence[Given]) -> list[dict[str, Any]]:
        if not given:
            return []
        blocks = [
            {
                "type": "tool_result",
                "tool_use_id": each.id,
                "content": each.text,
                **({"is_error": True} if each.refused else {}),
            }
            for each in given
        ]
        return [{"role": "user", "content": blocks}]

    def called(self, message: Mapping[str, Any]) -> list[tuple[str, str]]:
        return [(block["id"], block["name"]) for block in _blocks(message, "tool_use")]

    def given(self, message: Mapping[str, Any]) -> list[Given]:
        return [
            Given(
                id=block["tool_use_id"],
                text=block["content"],
                refused=block.get("is_error", False),
            )
            for block in _blocks(message, "tool_result")
        ]

    def _said(self, payload: object, strike: Words) -> Said | None:
        answer = _MessageAnswer.model_validate(payload)
        assert isinstance(payload, dict)
        used = [block for block in answer.content if block.type == "tool_use"]
        if any(not block.id or not block.name for block in used):
            return None
        calls = tuple(
            _asked(block.id, block.name, block.input if block.input is not None else {})
            for block in used
        )
        usage = answer.usage or _Usage()
        # A thinking block has to go back unmodified and in its place.
        kept = [
            sent
            for block, sent in zip(answer.content, payload["content"], strict=True)
            if block.type != "text" or block.text.strip()
        ]
        return Said(
            text="".join(block.text for block in answer.content if block.type == "text"),
            calls=calls,
            message={"role": "assistant", "content": kept} if kept else None,
            ended=self._ENDINGS.get(answer.stop_reason, "calls" if calls else "end"),
            tokens_read=usage.input_tokens,
            tokens_written=usage.output_tokens,
        )


FORMATS: Mapping[service.Format, ChatFormat] = {"openai": _OpenAI(), "anthropic": _Anthropic()}
"""Each format by the name that a service is set with."""


def _blocks(message: Mapping[str, Any], type_: str) -> list[dict[str, Any]]:
    content = message["content"]
    # The user's words are a text and no list of blocks.
    return [
        block for block in (content if isinstance(content, list) else []) if block["type"] == type_
    ]


def _no_number(text: str) -> NoReturn:
    raise InvalidValueError(f"{text} is no number of JSON.")


def _finite(text: str) -> float:
    # Such a number could not be written into the next request.
    number = float(text)
    return number if math.isfinite(number) else _no_number(text)


_STRICT: Mapping[str, Any] = {"parse_constant": _no_number, "parse_float": _finite}


def _struck(value: object, strike: Words) -> object:
    if isinstance(value, str):
        return strike(value)
    if isinstance(value, dict):
        return {strike(key): _struck(held, strike) for key, held in value.items()}
    if isinstance(value, list):
        return [_struck(held, strike) for held in value]
    return value


def _arguments(sent: object, strike: Words) -> tuple[object, str | None]:
    # The arguments, and the text to keep in their place: where an escape in it hid the key, and
    # where it is no object, since a service that reads it again would refuse each later request.
    if sent is None or (isinstance(sent, str) and not sent.strip()):
        return {}, "{}"
    if not isinstance(sent, str):
        return sent, None
    try:
        came = json.loads(sent, **_STRICT)
        struck = _struck(came, strike)
    except (ValueError, RecursionError, InvalidValueError):
        return sent, "{}"
    if not isinstance(struck, dict):
        return struck, "{}"
    return struck, None if struck == came else json.dumps(struck, ensure_ascii=False)


def _asked(id_: str, name: str, arguments: object) -> Asked:
    if isinstance(arguments, dict):
        return Asked(id=id_, name=name, arguments=arguments)
    unread = arguments if isinstance(arguments, str) else json.dumps(arguments, ensure_ascii=False)
    return Asked(id=id_, name=name, arguments=None, unread=unread)


def _refused(status: int, payload: object, clean: Words) -> ServiceError:
    if status in (401, 403):
        # Not the service's words, since one is known to repeat the end of the key.
        return ServiceError(
            f"The service wants a key, or refuses the one that it was given (status {status}). "
            "Paste the key for this address again, and check that it holds for the model.",
            reason="key",
        )
    if 300 <= status < 400:
        return ServiceError(
            f"The service answered that it is at another address (status {status}). Nothing was "
            "sent there. Set the address that the service gives now.",
            reason="error",
        )
    raw, code = _service_words(payload)
    said = clean(raw).strip()
    words = f" It says: {said[:SERVICE_WORDS_MOST]}" if said else ""
    if status == 413 or _TOO_LONG.search(f"{code} {said}"):
        return ServiceError(
            f"The conversation is too long for the model (status {status}). Begin a new one."
            f"{words}",
            reason="full",
        )
    if status >= 500:
        # The service's own fault, and no refusal of what was asked.
        ended = f": “{said[:SERVICE_WORDS_MOST]}”" if said else "."
        return ServiceError(f"The service answered with the error {status}{ended}", reason="error")
    return ServiceError(
        f"The service refused the request (status {status}).{words}", reason="error"
    )


def _service_words(payload: object) -> tuple[str, str]:
    # The words of an error and its code, from the places in which services give them. A page of
    # HTML gives none.
    held = payload.get("error", payload) if isinstance(payload, dict) else None
    if isinstance(held, str):
        return held, ""
    if not isinstance(held, dict):
        return "", ""
    words, code = held.get("message") or held.get("detail"), held.get("code") or held.get("type")
    return words if isinstance(words, str) else "", code if isinstance(code, str) else ""
