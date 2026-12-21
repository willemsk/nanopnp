"""The server's events: each write's topics and each plugin's stream messages, sent to the pages."""

from __future__ import annotations

import asyncio
import json
import re
import secrets
from collections.abc import AsyncIterator, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from pydantic import JsonValue

__all__ = ["STREAM_MOST_BYTES", "UNSENT_MOST", "Events", "Message"]

STREAM_MOST_BYTES = 1_048_576
"""The most a stream message's data may be, as JSON encoded in UTF-8."""

UNSENT_MOST = 1_000
"""How many events a page may have unsent before it is sent no more stream messages."""

_CHANNEL_NAME = re.compile(r"[a-z0-9][a-z0-9-]*")


@dataclass(frozen=True)
class Message:
    """One event: a write's ``changed`` topics, a plugin's ``stream`` message, or a rebuild.

    A rebuild names the parts of the front end that a ``--dev`` server's watch ``built`` again. A
    message with none of them says that the page listens.
    """

    topics: tuple[str, ...] = ()
    channel: str = ""
    data: JsonValue = None
    built: tuple[str, ...] | None = None


class Events:
    """The pages listening, each by its own queue, on the server's event loop.

    A message sent from another thread reaches the pages through the loop :meth:`bind` names.
    """

    def __init__(self) -> None:
        self.boot = secrets.token_hex(8)
        """The server's boot, new at each start of a worker; a page hearing another, restarted."""
        self._queues: set[asyncio.Queue[Message | None]] = set()
        self._closed = False
        self._loop: asyncio.AbstractEventLoop | None = None
        self.builds = 0
        """How many rebuilds of the front end a ``--dev`` server's watch has made; 0 elsewhere."""
        self.published = 0
        """How many ``changed`` events were sent: a read worked out once keeps until the next."""

    def bind(self, loop: asyncio.AbstractEventLoop) -> None:
        """Name the loop the pages' queues live on, to which other threads hand their messages."""
        self._loop = loop

    def publish(self, topics: Sequence[str]) -> None:
        """Send one ``changed`` event of ``topics`` to every page listening, from any thread."""
        self.published += 1
        self._put(Message(topics=tuple(topics)))

    def rebuilt(self, parts: Sequence[str], builds: int) -> None:
        """Send one ``built`` event, naming the front end's parts built again, from any thread.

        ``builds`` counts the watch's rebuilds so far, which the stream's ``boot`` event names: a
        page that missed a rebuild, its stream closed meanwhile, hears another count there.
        """
        self.builds = builds
        self._put(Message(built=tuple(parts)))

    def send(self, plugin: str, channel: str, data: JsonValue) -> None:
        """Send a ``stream`` message of ``plugin``'s on ``channel``, ``<plugin>:<name>``.

        A page with :data:`UNSENT_MOST` events unsent is sent no stream message, as a page too
        slow to read them would hold every message the server sends; its ``changed`` events
        still go.

        Raises
        ------
        InvalidValueError
            If ``channel`` is not one of ``plugin``'s, or ``data`` is not JSON or is more than
            :data:`STREAM_MOST_BYTES` encoded.
        """
        prefix = f"{plugin}:"
        if not channel.startswith(prefix) or not _CHANNEL_NAME.fullmatch(channel[len(prefix) :]):
            raise InvalidValueError(
                f"The stream's channel {channel} is not one of {plugin}'s. A plugin sends on "
                f"{plugin}:<name>, the name in lower-case letters, digits and dashes."
            )
        try:
            size = len(json.dumps(data, allow_nan=False).encode("utf-8"))
        except (TypeError, ValueError) as error:
            raise InvalidValueError(
                f"The message on {channel} is not JSON: {error}. Send numbers, texts, lists "
                "and objects alone."
            ) from error
        if size > STREAM_MOST_BYTES:
            raise InvalidValueError(
                f"The message on {channel} is {size:,} bytes of JSON; one may be at most "
                f"{STREAM_MOST_BYTES:,} bytes. Send it in parts, or as a read the page asks for."
            )
        self._put(Message(channel=channel, data=data))

    def close(self) -> None:
        """End every stream, so that the server stops without waiting on them."""
        self._closed = True
        for each in self._queues:
            each.put_nowait(None)

    def _put(self, message: Message) -> None:
        loop = self._loop
        try:
            running = asyncio.get_running_loop()
        except RuntimeError:
            running = None
        if loop is not None and running is not loop and not loop.is_closed():
            loop.call_soon_threadsafe(self._deliver, message)
            return
        self._deliver(message)

    def _deliver(self, message: Message) -> None:
        for each in list(self._queues):
            if message.channel and each.qsize() >= UNSENT_MOST:
                continue
            each.put_nowait(message)

    async def stream(self) -> AsyncIterator[Message]:
        """Yield an empty :class:`Message` once listening, then each event until :meth:`close`."""
        listening: asyncio.Queue[Message | None] = asyncio.Queue()
        self._queues.add(listening)
        try:
            yield Message()
            while not self._closed:
                message = await listening.get()
                if message is None:
                    return
                yield message
        finally:
            self._queues.discard(listening)
