"""The server's events: each write's topics, sent to every open page."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Sequence

__all__ = ["Events"]


class Events:
    """The pages listening, each by its own queue, on the server's event loop."""

    def __init__(self) -> None:
        self._queues: set[asyncio.Queue[tuple[str, ...] | None]] = set()
        self._closed = False
        self.published = 0
        """How many events were sent: a read worked out once keeps until the next."""

    def publish(self, topics: Sequence[str]) -> None:
        """Send one ``changed`` event of ``topics`` to every page listening."""
        self.published += 1
        for each in self._queues:
            each.put_nowait(tuple(topics))

    def close(self) -> None:
        """End every stream, so that the server stops without waiting on them."""
        self._closed = True
        for each in self._queues:
            each.put_nowait(None)

    async def stream(self) -> AsyncIterator[tuple[str, ...]]:
        """Yield ``()`` once listening, then each write's topics until :meth:`close`."""
        listening: asyncio.Queue[tuple[str, ...] | None] = asyncio.Queue()
        self._queues.add(listening)
        try:
            yield ()
            while not self._closed:
                topics = await listening.get()
                if topics is None:
                    return
                yield topics
        finally:
            self._queues.discard(listening)
