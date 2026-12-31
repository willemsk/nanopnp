"""A model service that a test plays on this computer, in the two formats of the assistant."""

from __future__ import annotations

import json
import threading
from collections import deque
from collections.abc import Callable, Iterable, Mapping
from contextlib import suppress
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import TracebackType
from typing import Any, Literal

OPENAI_PATH = "/v1/chat/completions"
"""The path on which the stand-in answers in OpenAI's format."""

ANTHROPIC_PATH = "/v1/messages"
"""The path on which it answers in Anthropic's."""

WAIT_S = 30.0
"""How long a test waits for a request, and a held reply at first for its release, in seconds."""

_FINISH = {"end": "stop", "calls": "tool_calls", "cut": "length", "declined": "content_filter"}

_STOP = {
    "end": "end_turn",
    "calls": "tool_use",
    "cut": "max_tokens",
    "declined": "refusal",
    "full": "model_context_window_exceeded",
}


@dataclass(frozen=True)
class Play:
    """One reply of the stand-in, written in the format of the path that is asked.

    Parameters
    ----------
    text
        What the model says.
    calls
        The actions that it calls, each a name and its arguments. A text in the place of the
        arguments goes out as it is.
    thinking
        The words of a thinking block, in Anthropic's format alone.
    end
        How the answer ends; where it holds calls, ``end`` stands for them.
    status
        The status; over 299, the reply is ``error`` and says nothing else.
    error
        The service's words on an error.
    headers
        Further headers, such as the address of a redirect.
    raw
        The body itself, in the place of all of the above but the status.
    broken
        Whether the connection ends in the middle of the body.
    held
        Whether the reply waits until the test calls :meth:`StandIn.release`.
    begun
        Whether half of a held reply goes out before it waits, from a service that closes its
        connection after each answer and gives no length.
    """

    text: str = ""
    calls: tuple[tuple[str, object], ...] = ()
    thinking: str = ""
    end: Literal["end", "cut", "declined", "full"] = "end"
    status: int = 200
    error: str = ""
    headers: Mapping[str, str] = field(default_factory=dict)
    raw: bytes | None = None
    broken: bool = False
    held: bool = False
    begun: bool = False


@dataclass(frozen=True)
class Asked:
    """One request, as the stand-in received it."""

    path: str
    headers: Mapping[str, str]
    """The headers, by their names in small letters."""
    body: bytes

    @property
    def json(self) -> dict[str, Any]:
        """The body, read."""
        read = json.loads(self.body)
        assert isinstance(read, dict)
        return read


class StandIn:
    """A service on the loopback that plays replies in order, and keeps each request.

    A request that lacks the result of a call that it holds is answered 400, as a real service
    does, and one for which no reply is left 500.

    Parameters
    ----------
    replies
        The replies, each one or what makes it of the request.
    otherwise
        What makes a reply once none is left, in the place of the error.
    hold_s
        How long a held reply waits for its release, in seconds.
    """

    def __init__(
        self,
        replies: Iterable[Play | Callable[[Asked], Play]] = (),
        *,
        otherwise: Callable[[Asked], Play] | None = None,
        hold_s: float = WAIT_S,
    ) -> None:
        self.asked: list[Asked] = []
        self._otherwise = otherwise
        self._hold_s = hold_s
        self._replies = deque(replies)
        self._changed = threading.Condition()
        self._released = threading.Event()
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _handler(self))
        self._server.daemon_threads = True
        self._thread = threading.Thread(
            target=self._server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
        )

    def __enter__(self) -> StandIn:
        self._thread.start()
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self._released.set()
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(WAIT_S)

    @property
    def address(self) -> str:
        """The address to set as the service's, which each format completes."""
        return f"http://127.0.0.1:{self._server.server_address[1]}/v1"

    def play(self, *replies: Play | Callable[[Asked], Play]) -> None:
        """Add replies after those that are left."""
        with self._changed:
            self._replies.extend(replies)

    def release(self) -> None:
        """Let a held reply go, and each held one after it."""
        self._released.set()

    def wait_for(self, requests: int) -> bool:
        """Wait until so many requests have come, and return whether they came in time."""
        with self._changed:
            return self._changed.wait_for(lambda: len(self.asked) >= requests, WAIT_S)

    def _reply(self, asked: Asked) -> Play:
        with self._changed:
            self.asked.append(asked)
            self._changed.notify_all()
            if unanswered := _unanswered(asked):
                return Play(status=400, error=f"No result of the calls {unanswered}.")
            if self._replies:
                reply = self._replies.popleft()
            elif self._otherwise is not None:
                reply = self._otherwise
            else:
                return Play(status=500, error="The stand-in has no reply left.")
        return reply if isinstance(reply, Play) else reply(asked)


def _handler(stand_in: StandIn) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def do_POST(self) -> None:
            body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
            headers = {name.lower(): value for name, value in self.headers.items()}
            play = stand_in._reply(Asked(self.path, headers, body))
            if play.held and not play.begun:
                stand_in._released.wait(stand_in._hold_s)
            data = _written(play, self.path, len(stand_in.asked))
            self.close_connection = True
            # A client that ended the request is gone by now.
            with suppress(OSError):
                self.send_response(play.status)
                for name, value in play.headers.items():
                    self.send_header(name, value)
                self.send_header("Content-Type", "application/json")
                if play.begun:
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.wfile.write(data[: len(data) // 2])
                    stand_in._released.wait(stand_in._hold_s)
                    self.wfile.write(data[len(data) // 2 :])
                    return
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data[: len(data) // 2] if play.broken else data)

        def log_message(self, format: str, *args: object) -> None:
            pass

    return Handler


def _written(play: Play, path: str, number: int) -> bytes:
    if play.raw is not None:
        return play.raw
    if play.status > 299:
        return json.dumps({"error": {"message": play.error}}).encode("utf-8")
    end = "calls" if play.calls and play.end == "end" else play.end
    ids = [f"call-{number}-{index}" for index, _ in enumerate(play.calls)]
    if path == ANTHROPIC_PATH:
        blocks: list[dict[str, object]] = []
        if play.thinking:
            blocks.append({"type": "thinking", "thinking": play.thinking, "signature": "c2lnbg=="})
        if play.text:
            blocks.append({"type": "text", "text": play.text})
        blocks += [
            {"type": "tool_use", "id": id_, "name": name, "input": arguments}
            for id_, (name, arguments) in zip(ids, play.calls, strict=True)
        ]
        answer: dict[str, object] = {
            "type": "message",
            "role": "assistant",
            "content": blocks,
            "stop_reason": _STOP[end],
            "usage": {"input_tokens": 100, "output_tokens": 10},
        }
    else:
        calls = [
            {
                "id": id_,
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": arguments if isinstance(arguments, str) else json.dumps(arguments),
                },
            }
            for id_, (name, arguments) in zip(ids, play.calls, strict=True)
        ]
        message = {"role": "assistant", "content": play.text or None}
        answer = {
            "object": "chat.completion",
            "choices": [
                {
                    "index": 0,
                    "message": message | ({"tool_calls": calls} if calls else {}),
                    "finish_reason": _FINISH.get(end, "stop"),
                }
            ],
            "usage": {"prompt_tokens": 100, "completion_tokens": 10},
        }
    return json.dumps(answer).encode("utf-8")


def _unanswered(asked: Asked) -> list[str]:
    # The calls whose results do not stand where the format wants them: right after the answer.
    try:
        messages = asked.json["messages"]
    except (ValueError, KeyError, AssertionError):
        return []
    lacking: list[str] = []
    for place, message in enumerate(messages):
        if message["role"] != "assistant":
            continue
        after = messages[place + 1 :]
        if asked.path == ANTHROPIC_PATH:
            wanted = [block["id"] for block in message["content"] if block["type"] == "tool_use"]
            blocks = after[0]["content"] if after else []
            given = [
                block["tool_use_id"]
                for block in (blocks if isinstance(blocks, list) else [])
                if block["type"] == "tool_result"
            ]
        else:
            wanted = [call["id"] for call in message.get("tool_calls") or []]
            given = [
                each.get("tool_call_id") for each in after[: len(wanted)] if each["role"] == "tool"
            ]
        lacking += [id_ for id_ in wanted if given.count(id_) != 1]
    return lacking
