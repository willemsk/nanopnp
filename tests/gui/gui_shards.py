"""The browser suite cut into shards of about equal time, by each test's time on CI."""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from statistics import median

SECONDS = Path(__file__).with_name("seconds.json")
"""Each test's mean seconds on CI by its node id without parameters (``just gui-seconds``)."""


def parsed(value: str) -> tuple[int, int]:
    """Return ``K/N`` as its two numbers, or raise ``ValueError`` where it names no shard."""
    shard, count = (int(part) for part in value.split("/"))
    if not 1 <= shard <= count:
        raise ValueError(f"no shard {shard} of {count}")
    return shard, count


def shares(node_ids: Sequence[str], count: int) -> list[int]:
    """Return each test's shard, from 1 to ``count``, in the order the tests were collected.

    The suite is cut in ``count`` stretches, so that each cut sets a file's shared fixtures up in
    one more shard at most. A test with no time yet counts as the median one.
    """
    known: dict[str, float] = json.loads(SECONDS.read_text(encoding="utf-8"))
    usual = median(known.values())
    costs = [known.get(node_id.split("[")[0], usual) for node_id in node_ids]
    total, before, found = sum(costs), 0.0, []
    for cost in costs:
        # By the test's middle, which lies strictly inside the whole, so every test has a shard.
        found.append(min(int((before + cost / 2) / total * count) + 1, count))
        before += cost
    return found
