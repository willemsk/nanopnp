"""Write the decisions register from the records, for the documentation site (§8.2.36 AL3).

Reads every ruling row of ``specification/history/*.md``, with where it holds now from
``specification/history/holds-now.yaml`` for a lettered ruling and from the record's own
``<record>.holds.yaml`` for a ruling of a unit's record (§8.2.67 BQ9); every ``Dn`` row of a plan
under ``docs/plans/``; every item of the review register, a file of ``docs/project/review/``, and
every ``MOD`` row of ``docs/project/modularity-findings.md``; every ``OPN`` row of
``specification/10-open-items.md``; every ``WB`` row of ``docs/design/workbench.md``; the knowledge
base's rulings of ``knowledge/00-orientation/05-*.md``; and the *Not to be re-decided* bullets of
``docs/plans/current.md``. Writes one row per decision in eight columns (source; decided by; where;
date; package; what was decided; where it holds now; status), ordered by date, undated last, then
by source, path and reading order, under the counts by source and by decider. A decision of a
delivered plan, fixed, spent, superseded, declined, closed or ``wontfix`` goes to the closed page
instead (§8.2.50 AZ12). Nothing is read but the tree.

The two pages are built with the site and never committed (§8.2.67 BQ6):
``docs/scripts/generate.py`` calls ``render``, and ``uv run .claude/scripts/decisions.py`` writes
them to ``docs/_generated/project/`` for a local read. ``--check`` checks the records alone and
writes nothing: each ruling of the history has one line in its holds file, a unit's ruling is named
after its record's unit, and each item file of the review register parses with its six fields, its
id the file's name: ``REV-<n>`` for a serial item, ``REV-<package>-<k>`` or ``REV-p<pr>-<k>`` for a
later one, and its status one that ``.github/scripts/mirror_items.py`` knows. Either exits 1, and
writes nothing, on a problem.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "docs/_generated/project"
PAGE = OUTPUT / "decisions.md"
CLOSED_PAGE = OUTPUT / "decisions-closed.md"
# A decision with one of these statuses binds nothing now; it is listed on the second page.
CLOSED = {"delivered plan", "fixed", "spent", "superseded", "declined", "wontfix", "closed"}
HISTORY = ROOT / "specification/history"
HOLDS_NOW = HISTORY / "holds-now.yaml"
REVIEW = ROOT / "docs/project/review"
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
ITEM_FIELDS = ("id", "title", "area", "severity", "status", "ruling")
# The statuses `.github/scripts/mirror_items.py` knows, its OPEN_STATUSES and CLOSED_AS.
ITEM_STATUSES = ("open", "accepted", "deferred", "post-1.0", "fixed", "declined", "wontfix")
COMMAND = "uv run .claude/scripts/decisions.py"

MONTH_NAMES = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
MONTHS = "|".join(MONTH_NAMES)
DATE = re.compile(rf"\b(?:(\d{{1,2}}) )?({MONTHS}) (\d{{4}})\b")
ISO_DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
# A ruling is lettered (`BQ9`) or named after its record's unit (`RUL-7.03-1`, `RUL-P7.2-1`,
# `RUL-p641-1`; §8.2.67 BQ9).
RULING_ID = r"(?:[A-Z]{1,2}\d+|RUL-(?:\d+(?:\.\d+)?|P\d+\.\d+|p\d+)-\d+)"
RULING_ROW = re.compile(rf"^\|\s*({RULING_ID})(?=[\s|])([^|]*)\|(.*)$")
HOLDS_KEY = re.compile(rf"^(['\"]?)({RULING_ID})\1:", re.M)
# A unit's record: a package's (`wp7.03-…`), a phase plan's (`phase-7.2-…`) or a pull request's.
RECORD_UNIT = re.compile(r"^(?:wp(\d+(?:\.\d+)?)|phase-(\d+\.\d+)|pr(\d+))-.*\.md$")
RECORD_HEADING = re.compile(r"^#+\s+(8\.2(?:\.\d+)?)\s+(.*)$")
# A ruling added or transcribed at a package opens with this mark (`np-plan/rulings.md`).
OPENING_MARK = re.compile(r"\*(?:Added|Ruled)[^*]*\*")
D_ROW = re.compile(r"^\|\s*\*{0,2}(D\d+[a-z]?)\b\.?[^|]*\|(.*)$")
WB_ROW = re.compile(r"^\|\s*(WB-\d+)\s*\|(.*)$")
OPN_ROW = re.compile(r"^\|\s*\*{0,2}(OPN-\d+)\*{0,2}\s*\|(.*)$")
REGISTER_ROW = re.compile(r"^\|\s*(MOD-\d+)\s*\|(.*)$")
KB_ROW = re.compile(r"^\|\s*(\d+)\s*\|(.*)$")
AUTHOR_MARK = re.compile(r"\((author[^)]*|my call[^)]*)\)")
# A review item is serial (`REV-12`) or named after its unit (`REV-6.17-1`, `REV-p641-1`, D2).
ITEM_ID = r"REV-(?:p\d+-\d+|\d+(?:\.\d+)?-\d+|\d+)"
ITEM_NAME = re.compile(rf"^{ITEM_ID}$")
CLAUSE_ID = re.compile(
    rf"\b(?:{ITEM_ID}|(?:FR|QR|CON|IF|PHY|NUM|VER|VAL|ADR|RSK|OPN|MOD|WB)-\d+)\b"
    r"|§\d+(?:\.\d+)*(?: [A-Z]{1,2}\d+)?"
)
# A plan whose head says it was delivered, merged, implemented or closed is no longer in flight.
PLAN_DONE = re.compile(r"\b(?:delivered|merged|implemented|closed)\b", re.I)
# The status is the head's bold Status phrase: the sentences after it name other plans' states.
PLAN_STATUS = re.compile(r"\*\*Status:?\s*(.*?)\*\*", re.S)
# A plan's decisions date from when it was written, which its head names after its status.
PLAN_WRITTEN = re.compile(
    rf"\b(?:planned|written)(?: on)? ((?:\d{{1,2}} )?(?:{MONTHS}) \d{{4}})", re.I
)
PLAN_NAME = re.compile(r"^(wp(\d+(?:\.\d+)?)|phase-(\d)|[a-z0-9-]+)")
LINK = re.compile(r"!?\[([^\]]*)\]\([^)\s]*(?:\s+\"[^\"]*\")?\)")
CODE = re.compile(r"`[^`\n]*`")
CELL = re.compile(r"((?:`[^`\n]*`|\\\||[^|])*)\|?")
# The order of the source kinds on the page and in its counts.
KINDS = (
    "history ruling",
    "plan decision row",
    "REV row",
    "MOD row",
    "OPN row",
    "WB row",
    "knowledge-base ruling",
    "not-to-be-re-decided bullet",
)
COLUMNS = ("Source", "Decided by", "Where", "Date", "Package", "What was decided", "Holds now")
HEADER = "| " + " | ".join((*COLUMNS, "Status")) + " |"


@dataclass(frozen=True)
class Decision:
    """One row of the register."""

    source_id: str
    decided_by: str
    where: str
    date: str
    package: str
    decided: str
    holds_now: str
    status: str
    kind: str
    order: int


def _relative(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def _cells(text: str) -> list[str]:
    """Split a table row's remainder on its unescaped pipes outside code spans."""
    cells = [match.group(1).strip() for match in CELL.finditer(text)]
    while cells and not cells[-1]:
        cells.pop()
    return cells


def _escape(text: str) -> str:
    """Write ``<``, ``>`` and ``|`` so the site's table shows them, code spans left as they are."""

    def plain(piece: str) -> str:
        return re.sub(r"(?<!\\)\|", r"\\|", piece.replace("<", "&lt;").replace(">", "&gt;"))

    pieces: list[str] = []
    cursor = 0
    for match in CODE.finditer(text):
        pieces += [plain(text[cursor : match.start()]), match.group(0)]
        cursor = match.end()
    return "".join([*pieces, plain(text[cursor:])])


def _clean(text: str, limit: int = 220) -> str:
    """Return a cell's plain text: links reduced to their text, clipped, escaped."""
    text = LINK.sub(lambda match: match.group(1), text)
    text = re.sub(r"\s+", " ", text).strip(" *")
    if len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
        if text.count("`") % 2:
            text += "`"
    return _escape(text)


def _iso(text: str) -> str:
    """Return the first date of ``text`` in ISO form: ``2026-11-08``, or ``2026-08`` for a month."""
    match = DATE.search(text)
    if match:
        day, month, year = match.groups()
        number = MONTH_NAMES.index(month) + 1
        return f"{year}-{number:02d}-{int(day):02d}" if day else f"{year}-{number:02d}"
    iso = ISO_DATE.search(text)
    return iso.group(1) if iso else ""


def _holds_from(text: str) -> str:
    ids = CLAUSE_ID.findall(text)
    return ", ".join(dict.fromkeys(ids)) if ids else "unstated"


def _package_of(path: Path, text: str = "") -> str:
    match = re.search(r"\bWP(\d+(?:\.\d+)?)\b", text)
    if match:
        return f"WP{match.group(1)}"
    name = PLAN_NAME.match(path.stem)
    if name and name.group(2):
        return f"WP{name.group(2)}"
    if name and name.group(3):
        return f"Phase {name.group(3)}"
    return ""


def _unit_of(item: str) -> str:
    match = re.fullmatch(r"REV-(\d+(?:\.\d+)?)-\d+", item)
    return f"WP{match.group(1)}" if match else ""


def _records(folder: Path = HISTORY) -> list[Path]:
    return sorted(path for path in folder.glob("*.md") if path.name != "index.md")


def _holds_file(record: Path) -> Path:
    if RECORD_UNIT.match(record.name):
        return record.with_name(f"{record.stem}.holds.yaml")
    return record.with_name(HOLDS_NOW.name)


def _unit_of_record(record: Path) -> str:
    match = RECORD_UNIT.match(record.name)
    if not match:
        return ""
    package, phase, pull = match.groups()
    return package or (f"P{phase}" if phase else f"p{pull}")


def ruling_letters(folder: Path = HISTORY) -> list[str]:
    """Return the identifier of every ruling row of the history, in reading order."""
    return [letter for _, letter in _rulings(folder)]


def _rulings(folder: Path = HISTORY) -> list[tuple[Path, str]]:
    found: list[tuple[Path, str]] = []
    for path in _records(folder):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = RULING_ROW.match(line)
            if match:
                found.append((path, match.group(1)))
    return found


def _holds_files(folder: Path = HISTORY) -> list[Path]:
    return [folder / HOLDS_NOW.name, *sorted(folder.glob("*.holds.yaml"))]


def holds_now(folder: Path = HISTORY) -> dict[str, str]:
    """Return where each ruling holds now, by its identifier, from every holds file."""
    entries: dict[str, str] = {}
    for path in _holds_files(folder):
        if path.exists():
            loaded = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            entries |= {str(key): str(entry) for key, entry in loaded.items()}
    return entries


def holds_now_problems(folder: Path = HISTORY) -> list[str]:
    """Return each mismatch between the history's rulings and their holds files' entries.

    A lettered ruling is held in ``holds-now.yaml``; a ruling of a unit's record is named
    ``RUL-<unit>-<k>`` after the record's unit and held in ``<record>.holds.yaml`` beside it.
    """
    rulings = _rulings(folder)
    letters = [letter for _, letter in rulings]
    problems = []
    if len(letters) != len(set(letters)):
        problems.append("a ruling letter is used twice in the history")
    wanted: dict[Path, set[str]] = {path: set() for path in _holds_files(folder)}
    for record, letter in rulings:
        wanted.setdefault(_holds_file(record), set()).add(letter)
        unit = _unit_of_record(record)
        if (unit or letter.startswith("RUL-")) and not letter.startswith(f"RUL-{unit}-"):
            problems.append(
                f"{_shown(record)}: the ruling {letter} is not RUL-{unit or '<unit>'}-<k>"
            )
    for path, names in wanted.items():
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        keys = [key for _, key in HOLDS_KEY.findall(text)]
        entries = set(yaml.safe_load(text) or {}) if text else set()
        if len(keys) != len(entries):
            problems.append(f"{_shown(path)} names a ruling twice")
        if missing := sorted(names - entries):
            problems.append(f"rulings without a line in {_shown(path)}: {missing}")
        if extra := sorted(entries - names):
            problems.append(f"lines of {_shown(path)} without a ruling: {extra}")
    return problems


def _shown(path: Path) -> str:
    return _relative(path) if path.is_relative_to(ROOT) else str(path)


def item_problems(folder: Path = REVIEW) -> list[str]:
    """Return each item file of the review register that does not parse with its six fields."""
    problems = []
    for path in sorted(folder.glob("*.md")):
        where = _relative(path) if path.is_relative_to(ROOT) else str(path)
        match = FRONT_MATTER.match(path.read_text(encoding="utf-8"))
        try:
            item = yaml.safe_load(match.group(1)) if match else None
        except yaml.YAMLError:
            item = None
        if not isinstance(item, dict) or tuple(item) != ITEM_FIELDS:
            problems.append(f"{where}: the front matter must hold {', '.join(ITEM_FIELDS)}")
        elif not all(isinstance(item[field], str) for field in ITEM_FIELDS):
            problems.append(f"{where}: every field of the front matter must be text")
        elif item["id"] != path.stem:
            problems.append(f"{where}: the id {item['id']} is not the file's name")
        elif not ITEM_NAME.match(path.stem):
            problems.append(f"{where}: the id is not REV-<n>, REV-<package>-<k> or REV-p<pr>-<k>")
        elif item["status"] not in ITEM_STATUSES:
            problems.append(
                f"{where}: the status {item['status']} is not one of {', '.join(ITEM_STATUSES)}"
            )
    return problems


def _status_of_ruling(entry: str) -> str:
    if entry.startswith("spent"):
        return "spent"
    if entry.startswith("superseded by"):
        return "superseded"
    if entry.startswith("open"):
        return "open"
    if not entry:
        return "unstated"
    return "in force"


def history() -> list[Decision]:
    """Return every ruling row of the history, with where it holds now."""
    holds = holds_now()
    rows: list[Decision] = []
    for path in _records():
        record_date = record = package = ""
        for line in path.read_text(encoding="utf-8").splitlines():
            heading = RECORD_HEADING.match(line)
            if heading:
                record = f"§{heading.group(1)}"
                record_date = _iso(heading.group(2))
                package = _package_of(path, heading.group(2)) or "phase ruling"
            match = RULING_ROW.match(line)
            if not match:
                continue
            letter, annotation, rest = match.group(1), match.group(2).strip(), match.group(3)
            cells = _cells(rest)
            decided = cells[0] if cells else ""
            mark = OPENING_MARK.match(decided)
            row_date = _iso(decided) if mark else ""
            entry = holds.get(letter, "")
            rows.append(
                Decision(
                    source_id=letter if letter.startswith("RUL-") else f"{record} {letter}",
                    decided_by="author",
                    where=_relative(path),
                    date=row_date or record_date,
                    package=_package_of(path, mark.group(0) if mark else "") or package,
                    decided=_clean(decided),
                    holds_now=_clean(
                        (entry or "unstated") + (f" ({annotation})" if annotation else ""), 160
                    ),
                    status=_status_of_ruling(entry),
                    kind="history ruling",
                    order=len(rows),
                )
            )
    return rows


def _plan_decider(body: str, letter: str, put_to_author: set[str]) -> str:
    mark = AUTHOR_MARK.search(body)
    if mark:
        return "author" if "author" in mark.group(1) else "session, own call"
    if "ruled by the author" in body.lower():
        return "author"
    if letter in put_to_author or "your call" in body.lower():
        return "session, put to the author"
    return "session, own call"


def plans() -> list[Decision]:
    """Return every row of a plan's Decisions table."""
    rows: list[Decision] = []
    plans_root = ROOT / "docs/plans"
    for path in sorted(plans_root.rglob("*.md")):
        if path.name == "current.md" or (path.parent == plans_root and path.name == "index.md"):
            continue
        text = path.read_text(encoding="utf-8")
        lines = text.splitlines()
        head = "\n".join(lines[:6])
        written = PLAN_WRITTEN.search(head)
        plan_date = _iso(written.group(1) if written else head)
        package = _package_of(path)
        stated = PLAN_STATUS.search(head)
        done = PLAN_DONE.search(stated.group(1) if stated else head)
        status = "delivered plan" if done else "plan in flight"
        your_call = re.search(r"\*\*Your call\.?\*\*(.*?)(?:\n\n|\Z)", text, re.S)
        put_to_author = (
            set(re.findall(r"\bD\d+[a-z]?\b", your_call.group(1))) if your_call else set()
        )
        for line in lines:
            match = D_ROW.match(line)
            if not match:
                continue
            letter, body = match.group(1), match.group(2)
            rows.append(
                Decision(
                    source_id=f"{package or path.stem} {letter}",
                    decided_by=_plan_decider(body, letter, put_to_author),
                    where=_relative(path),
                    date=plan_date,
                    package=package,
                    decided=_clean(body),
                    holds_now=_holds_from(body),
                    status=status,
                    kind="plan decision row",
                    order=len(rows),
                )
            )
    return rows


def _item_number(path: Path) -> tuple[int, ...]:
    numbers = tuple(int(part) for part in re.findall(r"\d+", path.stem))
    if path.stem.startswith("REV-p"):
        return (2, *numbers)
    return (1 if len(numbers) > 1 else 0, *numbers)


def review_items() -> list[Decision]:
    """Return the ruling and status of every item of the review register, one file each."""
    rows: list[Decision] = []
    for path in sorted(REVIEW.glob("REV-*.md"), key=_item_number):
        match = FRONT_MATTER.match(path.read_text(encoding="utf-8"))
        item = yaml.safe_load(match.group(1)) if match else None
        if not isinstance(item, dict):
            continue
        ruling = str(item.get("ruling", ""))
        by_author = "§8.2" in ruling or "ruled" in ruling.lower()
        rows.append(
            Decision(
                source_id=str(item.get("id", path.stem)),
                decided_by="author" if by_author else "session, own call",
                where=_relative(path),
                date="",
                package=_package_of(path, ruling) or _unit_of(path.stem),
                decided=_clean(str(item.get("title", ""))),
                holds_now=_clean(ruling, 160) or "unstated",
                status=_clean(str(item.get("status", ""))),
                kind="REV row",
                order=len(rows),
            )
        )
    return rows


def registers() -> list[Decision]:
    """Return the ruling and status of every REV item and MOD row."""
    rows: list[Decision] = review_items()
    path = ROOT / "docs/project/modularity-findings.md"
    header: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("| ID |"):
            header = [cell.lower() for cell in _cells(line.strip().removeprefix("|"))]
            continue
        match = REGISTER_ROW.match(line)
        if not match or not header:
            continue
        values = dict(zip(header[1:], _cells(match.group(2)), strict=False))
        ruling = values.get("ruling", "")
        by_author = "§8.2" in ruling or "ruled" in ruling.lower()
        rows.append(
            Decision(
                source_id=match.group(1),
                decided_by="author" if by_author else "session, own call",
                where=_relative(path),
                date="",
                package=_package_of(path, ruling),
                decided=_clean(values.get("finding", "")),
                holds_now=_clean(ruling, 160) or "unstated",
                status=_clean(values.get("status", "")),
                kind="MOD row",
                order=len(rows),
            )
        )
    return rows


def open_items() -> list[Decision]:
    """Return every OPN row."""
    rows: list[Decision] = []
    path = ROOT / "specification/10-open-items.md"
    for line in path.read_text(encoding="utf-8").splitlines():
        match = OPN_ROW.match(line)
        if not match:
            continue
        cells = _cells(match.group(2))
        closed = len(cells) > 1 and cells[1].strip(" *").lower().startswith("closed")
        rows.append(
            Decision(
                source_id=match.group(1),
                decided_by="author" if closed else "open",
                where=_relative(path),
                date=_iso(match.group(2)),
                package=_package_of(path, match.group(2)),
                decided=_clean(cells[0] if cells else ""),
                holds_now=_holds_from(" ".join(cells[1:])) if closed else "open",
                status="closed" if closed else "open",
                kind="OPN row",
                order=len(rows),
            )
        )
    return rows


def workbench() -> list[Decision]:
    """Return every WB row of the design document."""
    rows: list[Decision] = []
    path = ROOT / "docs/design/workbench.md"
    for line in path.read_text(encoding="utf-8").splitlines():
        match = WB_ROW.match(line)
        if match:
            rows.append(
                Decision(
                    source_id=match.group(1),
                    decided_by="author",
                    where=_relative(path),
                    date="",
                    package="WP5.01",
                    decided=_clean(" / ".join(_cells(match.group(2))[:2])),
                    holds_now="docs/design/workbench.md",
                    status="in the design document",
                    kind="WB row",
                    order=len(rows),
                )
            )
    return rows


def orientation() -> list[Decision]:
    """Return the knowledge base's rulings by the author."""
    rows: list[Decision] = []
    path = min((ROOT / "knowledge/00-orientation").glob("05-*.md"))
    for line in path.read_text(encoding="utf-8").splitlines():
        match = KB_ROW.match(line)
        if match:
            rows.append(
                Decision(
                    source_id=f"KB ruling {match.group(1)}",
                    decided_by="author",
                    where=_relative(path),
                    date="2026-08",
                    package="",
                    decided=_clean(" / ".join(_cells(match.group(2))[:2])),
                    holds_now=_holds_from(match.group(2)),
                    status="in force",
                    kind="knowledge-base ruling",
                    order=len(rows),
                )
            )
    return rows


def current() -> list[Decision]:
    """Return the bullets of ``current.md``'s *Not to be re-decided*."""
    rows: list[Decision] = []
    path = ROOT / "docs/plans/current.md"
    inside = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            inside = "not to be re-decided" in line.lower()
        elif inside and line.startswith("- "):
            rows.append(
                Decision(
                    source_id="current.md bullet",
                    decided_by="author",
                    where=_relative(path),
                    date="",
                    package="",
                    decided=_clean(line[2:]),
                    holds_now=_holds_from(line),
                    status="in force (cache)",
                    kind="not-to-be-re-decided bullet",
                    order=len(rows),
                )
            )
    return rows


def decisions() -> list[Decision]:
    """Return every row of the register, in the page's order."""
    rows = [
        *history(),
        *plans(),
        *registers(),
        *open_items(),
        *workbench(),
        *orientation(),
        *current(),
    ]
    return sorted(
        rows, key=lambda row: (row.date or "9999", KINDS.index(row.kind), row.where, row.order)
    )


def _counts(counts: dict[str, int]) -> str:
    return "; ".join(f"{name} {count:,}" for name, count in counts.items())


def _row(row: Decision) -> str:
    return (
        f"| {row.source_id} | {row.decided_by} | `{row.where}` | {row.date} | {row.package} | "
        f"{row.decided} | {row.holds_now} | {row.status} |"
    )


def render() -> dict[Path, str]:
    """Return both pages as the records stand: the decisions that bind, then the closed ones."""
    rows = decisions()
    closed = [row for row in rows if row.status in CLOSED]
    binding = [row for row in rows if row.status not in CLOSED]
    by_kind = {kind: sum(row.kind == kind for row in rows) for kind in KINDS}
    by_decider: dict[str, int] = {}
    for row in rows:
        by_decider[row.decided_by] = by_decider.get(row.decided_by, 0) + 1
    lines = [
        "# Decisions register",
        "",
        "Every decision the records hold, one row each, written by `.claude/scripts/decisions.py` "
        "from the tree this site was built from; it is never committed, and "
        f"`{COMMAND}` writes it for a local read. A lettered ruling's *Holds now* is read from "
        "`specification/history/holds-now.yaml`, and a unit's ruling's (`RUL-<unit>-<k>`) from its "
        "record's own `<record>.holds.yaml`. Each row names the file that holds the decision in "
        "full.",
        "",
        f"Rows: {len(rows):,}. By source: {_counts(by_kind)}.",
        "",
        f"By decider: {_counts(dict(sorted(by_decider.items())))}.",
        "",
        f"This page lists the {len(binding):,} that bind now. The {len(closed):,} of a delivered "
        "plan, fixed, spent, superseded, declined, closed or `wontfix` are in "
        "[the closed decisions](decisions-closed.md) (§8.2.50 AZ12).",
        "",
        HEADER,
        "|---|---|---|---|---|---|---|---|",
        *(_row(row) for row in binding),
    ]
    closed_lines = [
        "# Decisions register, closed",
        "",
        f"The {len(closed):,} decisions of [the register](decisions.md) that bind nothing now, "
        f"written by `{COMMAND}`.",
        "",
        HEADER,
        "|---|---|---|---|---|---|---|---|",
        *(_row(row) for row in closed),
    ]
    return {PAGE: "\n".join(lines) + "\n", CLOSED_PAGE: "\n".join(closed_lines) + "\n"}


def main(argv: list[str] | None = None) -> int:
    """Write both pages, or with ``--check`` check the records, and return the exit status."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="check the records, write nothing")
    arguments = parser.parse_args(argv)
    if problems := holds_now_problems() + item_problems():
        print("\n".join(problems))
        return 1
    if not arguments.check:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        for path, page in render().items():
            path.write_text(page, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
