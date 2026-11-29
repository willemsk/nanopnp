"""Read the findings logs and the review items under ``docs/``, for the layering guard (VER-61)."""

# The one home of a review item's name, order, fields and statuses. The issue mirror,
# `.github/scripts/mirror_items.py`, loads this file by its path and cannot install the package,
# so it imports nothing but the standard library and `yaml`.

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

REPOSITORY = Path(__file__).resolve().parents[3]

COLUMNS: tuple[str, ...] = ("ID", "Area", "Severity", "Status", "Ruling", "Finding")

FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


@dataclass(frozen=True)
class Row:
    """One finding of a log, its cells as written."""

    line: int
    cells: tuple[str, ...]

    def cell(self, column: str) -> str:
        """Return the cell under ``column``, or an empty string on a short row."""
        index = COLUMNS.index(column)
        return self.cells[index] if index < len(self.cells) else ""

    @property
    def id(self) -> str:
        """Return the finding's identifier."""
        return self.cell("ID")


@dataclass(frozen=True)
class FindingsLog:
    """A parsed findings log."""

    path: Path
    prefix: str
    status: str
    areas: tuple[str, ...]
    rows: tuple[Row, ...]


class LogFormatError(ValueError):
    """Raised when a findings log cannot be parsed."""


def front_matter(text: str) -> dict[str, object] | None:
    """Return a page's YAML front matter as a mapping, or ``None`` if it has none."""
    match = FRONT_MATTER.match(text)
    if match is None:
        return None
    try:
        loaded = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None
    return loaded if isinstance(loaded, dict) else None


@dataclass(frozen=True)
class ReviewItem:
    """One item of the review register, a file of ``docs/project/review/``."""

    path: Path
    id: str
    title: str
    area: str
    severity: str
    status: str
    ruling: str


ITEM_FIELDS: tuple[str, ...] = ("id", "title", "area", "severity", "status", "ruling")

# A review item is serial (`REV-12`) or named after its unit, a package's (`REV-6.17-1`) or a
# pull request's (`REV-p641-1`); the first serial items keep a leading zero (`REV-05`).
ITEM_ID = r"REV-(?:p\d+-\d+|\d+(?:\.\d+)?-\d+|\d+)"

# The statuses that keep an item's issue open, and each closing status with the state its issue
# closes as.
OPEN_STATUSES: tuple[str, ...] = ("open", "accepted", "deferred", "post-1.0")
CLOSED_AS: dict[str, str] = {
    "fixed": "completed",
    "declined": "not_planned",
    "wontfix": "not_planned",
}
ITEM_STATUSES: tuple[str, ...] = (*OPEN_STATUSES, *CLOSED_AS)

REVIEW_ITEMS = REPOSITORY / "docs" / "project" / "review"


def item_problem(path: Path) -> str | None:
    """Return what keeps one item file from parsing, or ``None`` where nothing does."""
    return _header_problem(front_matter(path.read_text(encoding="utf-8")), path)


def _header_problem(header: dict[str, object] | None, path: Path) -> str | None:
    if header is None or tuple(header) != ITEM_FIELDS:
        return f"the front matter must hold {', '.join(ITEM_FIELDS)}"
    if not all(isinstance(header[field], str) for field in ITEM_FIELDS):
        return "every field of the front matter must be text"
    if header["id"] != path.stem:
        return f"the id {header['id']} is not the file's name"
    if not re.fullmatch(ITEM_ID, path.stem):
        return "the id is not REV-<n>, REV-<package>-<k> or REV-p<pr>-<k>"
    if header["status"] not in ITEM_STATUSES:
        return f"the status {header['status']} is not one of {', '.join(ITEM_STATUSES)}"
    return None


def read_item(path: Path) -> ReviewItem:
    """Parse one review item's front matter.

    Raises
    ------
    LogFormatError
        If the front matter lacks a field or adds one, a field is not text, the identifier
        is not the file's name or not an item's, or the status is not an item's.
    """
    header = front_matter(path.read_text(encoding="utf-8"))
    problem = _header_problem(header, path)
    if header is None or problem:
        raise LogFormatError(f"{path}: {problem}")
    return ReviewItem(path, *(str(header[field]) for field in ITEM_FIELDS))


def item_order(identifier: str) -> tuple[int, ...]:
    """Order review items: the serial ones by number, then a package's, then a pull request's."""
    numbers = tuple(int(part) for part in re.findall(r"\d+", identifier))
    if identifier.startswith("REV-p"):
        return (2, *numbers)
    return (1 if len(numbers) > 1 else 0, *numbers)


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
        raise LogFormatError(f"{path}: no front matter declaring findings")
    if set(declared) != {"prefix", "status", "areas"}:
        raise LogFormatError(f"{path}: findings must declare exactly prefix, status and areas")
    areas = declared["areas"]
    if not isinstance(areas, list) or not areas:
        raise LogFormatError(f"{path}: findings.areas must be a non-empty list")
    lines = text.splitlines()
    first = text[: match.end()].count("\n")
    table = next((n for n in range(first, len(lines)) if lines[n].startswith("|")), None)
    if table is None:
        raise LogFormatError(f"{path}: no table follows the front matter")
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
