"""The one form in which every table under ``pages/data/`` is written.

The form is deterministic, so that a second run of the extraction gives the same bytes, and has one
short record per line, so that a difference can be read.
"""

from __future__ import annotations

import json
from typing import Any


def dump(content: Any) -> str:  # noqa: ANN401
    """Return ``content`` as JSON: containers of containers indented, the innermost on one line."""
    return _lines(content, 0) + "\n"


def _flat(value: Any) -> bool:  # noqa: ANN401
    each = value.values() if isinstance(value, dict) else value
    return not any(isinstance(v, (dict, list, tuple)) for v in each)


def _lines(value: Any, depth: int) -> str:  # noqa: ANN401
    if not isinstance(value, (dict, list, tuple)) or not value or _flat(value):
        return json.dumps(value, ensure_ascii=False, allow_nan=False)
    inner = " " * (depth + 1)
    if isinstance(value, dict):
        found = [
            f"{inner}{json.dumps(str(key), ensure_ascii=False)}: {_lines(each, depth + 1)}"
            for key, each in value.items()
        ]
        return "{\n" + ",\n".join(found) + "\n" + " " * depth + "}"
    found = [inner + _lines(each, depth + 1) for each in value]
    return "[\n" + ",\n".join(found) + "\n" + " " * depth + "]"
