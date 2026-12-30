"""The one form in which the screens write the time of a run and of a built stage."""

from __future__ import annotations

from datetime import UTC, datetime

__all__ = ["written_at"]


def written_at(when: float | datetime) -> str:
    """Return a time in ISO form, ``2026-12-28T15:04:10+01:00``, to the second.

    ``when`` is in seconds since the epoch, or a time that carries its zone. The zone written is
    the local one of the computer that serves the page, with the offset in force at that time.
    """
    at = when if isinstance(when, datetime) else datetime.fromtimestamp(when, tz=UTC)
    return at.astimezone().isoformat(timespec="seconds")
