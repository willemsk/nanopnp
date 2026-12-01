"""Read the findings logs and the review items under ``docs/``, refusing a malformed one."""

from __future__ import annotations

from pathlib import Path

from nanopnp.core.errors import EXIT_UNEXPECTED, NanopnpError
from nanopnp.validation.findings import (
    COLUMNS,
    FRONT_MATTER,
    ITEM_FIELDS,
    REVIEW_ITEMS,
    FindingsLog,
    ReviewItem,
    Row,
    front_matter,
    header_problem,
    item_order,
)


class LogFormatError(NanopnpError, ValueError):
    """Raised when a findings log cannot be parsed.

    Exit 1: raised only when the VER-61 guard reads a malformed findings log; no command of the
    CLI reads a findings log.
    """

    exit_code = EXIT_UNEXPECTED


def read_item(path: Path) -> ReviewItem:
    """Parse one review item's front matter.

    Raises
    ------
    LogFormatError
        If the front matter lacks a field or adds one, a field is not text, the identifier
        is not the file's name or not an item's, or the status is not an item's.
    """
    header = front_matter(path.read_text(encoding="utf-8"))
    problem = header_problem(header, path)
    if header is None or problem:
        raise LogFormatError(str(problem), file=str(path))
    return ReviewItem(path, *(str(header[field]) for field in ITEM_FIELDS))


def read_items(folder: Path = REVIEW_ITEMS) -> tuple[ReviewItem, ...]:
    """Parse every item of the review register, in the order of `item_order`."""
    paths = sorted(folder.glob("REV-*.md"), key=lambda path: item_order(path.stem))
    return tuple(read_item(path) for path in paths)


def _cells(line: str) -> tuple[str, ...]:
    return tuple(cell.strip() for cell in line.strip().strip("|").split("|"))


def parse_log(path: Path) -> FindingsLog:
    """Parse one log's front matter and the first table after it.

    Raises
    ------
    LogFormatError
        If the front matter is not a findings declaration, or no table with the expected
        header follows it.
    """
    text = path.read_text(encoding="utf-8")
    match = FRONT_MATTER.match(text)
    header = front_matter(text)
    declared = header.get("findings") if header else None
    if match is None or not isinstance(declared, dict):
        raise LogFormatError("no front matter declaring findings", file=str(path))
    if set(declared) != {"prefix", "status", "areas"}:
        raise LogFormatError(
            "findings must declare exactly prefix, status and areas", file=str(path)
        )
    areas = declared["areas"]
    if not isinstance(areas, list) or not areas:
        raise LogFormatError("findings.areas must be a non-empty list", file=str(path))
    lines = text.splitlines()
    first = text[: match.end()].count("\n")
    table = next((n for n in range(first, len(lines)) if lines[n].startswith("|")), None)
    if table is None:
        raise LogFormatError("no table follows the front matter", file=str(path))
    if _cells(lines[table]) != COLUMNS:
        raise LogFormatError(f"{path}:{table + 1}: the header must be {' | '.join(COLUMNS)}")
    rows = []
    for number in range(table + 2, len(lines)):
        if not lines[number].startswith("|"):
            break
        rows.append(Row(number + 1, _cells(lines[number])))
    return FindingsLog(
        path,
        str(declared["prefix"]),
        str(declared["status"]),
        tuple(str(area) for area in areas),
        tuple(rows),
    )
