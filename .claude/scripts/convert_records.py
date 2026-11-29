"""Move the review register into one file per item (the concurrent-development chore, D1).

A one-off: the chore deletes it at its item 19. Reads the rows of
``docs/project/review-findings.md`` and ``review-archive.md`` and the sections of
``review-items.md`` and ``review-archive.md``, and writes ``docs/project/review/<id>.md`` for each
item: front matter ``id``, ``title``, ``area``, ``severity``, ``status`` and ``ruling`` from its
row, then its section word for word under a first-level heading. A relative link inside a moved
text is rewritten for the new folder, and a link to an item's section becomes a link to its file.
Then it rewrites every link to ``review-items.md#rev-…`` or ``review-archive.md#rev-…`` in the
tracked Markdown and in ``docs/code_reviews/CODE_REVIEW_039/decisions.json`` to the item's file,
keeping the path before the page's name, and writes the three pages as short pages that point to
the folder.

It writes nothing, and exits 1, while the rows and the sections do not name the same items, an
item's file would not have its section's word count, or a front matter does not read back as
written. Run it as ``uv run .claude/scripts/convert_records.py``.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "docs" / "project"
LOG = PROJECT / "review-findings.md"
ITEMS = PROJECT / "review-items.md"
ARCHIVE = PROJECT / "review-archive.md"
FOLDER = PROJECT / "review"
ATTACHMENT = ROOT / "docs" / "code_reviews" / "CODE_REVIEW_039" / "decisions.json"
SITE = "https://nanopnp.readthedocs.io/"
ROW = re.compile(r"^\|\s*(REV-\d+)\s*\|")
SECTION = re.compile(r"^### (REV-\d+)(?: — |: | - )(.*)$")
LINK = re.compile(r"(!?\[[^\]]*\])\(([^)\s]+)((?:\s+\"[^\"]*\")?)\)")
CODE = re.compile(r"(```.*?```|`[^`\n]*`)", re.DOTALL)
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:")
# A link's anchor is the section heading's slug, which starts with the item's number and a dash.
ANCHOR = re.compile(r"^rev-(\d+)-")
TO_SECTION = re.compile(r"review-(?:items|archive)\.md#rev-(\d+)-[^)\s\"\\]*")
CELLS = re.compile(r"((?:`[^`\n]*`|\\\||[^|])*)\|")

LOG_PAGE = f"""# Review findings

The review register is a folder: [`review/`](review/), one file per item, `REV-<id>.md` (§8.2.8 H12;
§8.2.67 BQ5). A file's front matter holds the item's `id`, `title`, `area`, `severity`, `status`
and `ruling`, and its body says where the item was found, what was measured and what resolves it.
An item never moves: the commit that resolves one sets its `status`.

The documentation site, {SITE}, shows the register as one page: the table of every item, then
each item in full.

**Status** is `open` until the author rules; then `accepted` (owned by a named later package),
`fixed`, or `deferred`, `post-1.0`, `declined` or `wontfix` (the ruling names the §8.2 row;
`wontfix` for an item whose code or bundle leaves before it is fixed). **Severity** is `high` for a
SHALL the code does not meet, `medium` for a property held only by convention, and `low` for size
or tidiness. No test checks an item's text: each is read at review (§8.2.13 N3).

Each item also shows on GitHub as an issue labelled `rev`, which
`.github/workflows/mirror-items.yml` writes from the folder; the file is the record, and a comment
on an issue is not.
"""

ITEMS_PAGE = """# Review register

The review register's items are files of the folder [`review/`](review/), one per item; see
[the review findings](review-findings.md) for the fields and the documentation site for the whole
register on one page.
"""

ARCHIVE_PAGE = """# Review archive

The closed items of the review register stay in the folder [`review/`](review/) with the open
ones, each with its `status` (§8.2.67 BQ5); see [the review findings](review-findings.md).
"""


def _words(lines: list[str]) -> int:
    return sum(len(line.split()) for line in lines)


def _rows(path: Path) -> dict[str, list[str]]:
    rows: dict[str, list[str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = ROW.match(line)
        if match:
            cells = [cell.strip() for cell in CELLS.findall(line.strip().removeprefix("|"))]
            if match.group(1) in rows:
                raise SystemExit(f"convert_records.py: {match.group(1)} has two rows")
            rows[match.group(1)] = cells
    return rows


def _sections(path: Path) -> dict[str, tuple[str, list[str]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    starts = [n for n, line in enumerate(lines) if SECTION.match(line)]
    sections: dict[str, tuple[str, list[str]]] = {}
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(lines)
        match = SECTION.match(lines[start])
        assert match is not None
        body = lines[start:end]
        while body and not body[-1].strip():
            body.pop()
        if match.group(1) in sections:
            raise SystemExit(f"convert_records.py: {match.group(1)} has two sections")
        sections[match.group(1)] = (match.group(2), body)
    return sections


def _mask(text: str) -> tuple[str, list[str]]:
    spans: list[str] = []

    def mask(match: re.Match[str]) -> str:
        spans.append(match.group(0))
        return f"\0{len(spans) - 1}\0"

    return CODE.sub(mask, text), spans


def _unmask(text: str, spans: list[str]) -> str:
    return re.sub(r"\0(\d+)\0", lambda match: spans[int(match.group(1))], text)


def _moved(text: str, ids: dict[int, str], problems: list[str], where: str) -> str:
    """Rewrite a moved text's links for ``docs/project/review/``."""

    def replace(match: re.Match[str]) -> str:
        label, target, title = match.groups()
        if SCHEME.match(target):
            return match.group(0)
        path, _, anchor = target.partition("#")
        if path in {"", "review-items.md", "review-archive.md"} and (
            number := ANCHOR.match(anchor)
        ):
            if int(number.group(1)) not in ids:
                problems.append(f"{where}: no item for the link {target}")
                return match.group(0)
            return f"{label}({ids[int(number.group(1))]}.md{title})"
        if not path:
            problems.append(f"{where}: an in-page link {target} names no item")
            return match.group(0)
        return f"{label}(../{target}{title})"

    masked, spans = _mask(text)
    return _unmask(LINK.sub(replace, masked), spans)


def _outside(text: str, ids: dict[int, str]) -> tuple[str, int]:
    """Point each link to an item's section at its file; return the text and the count."""
    count = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal count
        number = int(match.group(1))
        if number not in ids:
            return match.group(0)
        count += 1
        return f"review/{ids[number]}.md"

    return TO_SECTION.sub(replace, text), count


def _linking_files() -> list[Path]:
    listed = subprocess.run(
        ["git", "ls-files", "-z", "*.md"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split("\0")
    paths = [ROOT / name for name in listed if name]
    files = [path for path in paths if path.is_file() and path not in {LOG, ITEMS, ARCHIVE}]
    return [*files, ATTACHMENT]


def main() -> int:
    """Write the item files, rewrite the links and the pages; return the exit status."""
    rows = _rows(LOG) | _rows(ARCHIVE)
    sections = _sections(ITEMS) | _sections(ARCHIVE)
    if set(rows) != set(sections):
        print(f"convert_records.py: rows without a section: {sorted(set(rows) - set(sections))}")
        print(f"convert_records.py: sections without a row: {sorted(set(sections) - set(rows))}")
        return 1
    ids = {int(name.removeprefix("REV-")): name for name in rows}
    problems: list[str] = []
    files: dict[Path, str] = {}
    for name in sorted(rows, key=lambda name: int(name.removeprefix("REV-"))):
        cells = rows[name]
        title, body = sections[name]
        ruling = _moved(cells[4], ids, problems, f"{name}'s ruling")
        header = {
            "id": name,
            "title": title,
            "area": cells[1],
            "severity": cells[2],
            "status": cells[3],
            "ruling": ruling,
        }
        front = yaml.safe_dump(header, sort_keys=False, allow_unicode=True, width=10**6)
        if yaml.safe_load(front) != header:
            problems.append(f"{name}: the front matter does not read back as written")
        text = _moved(
            "\n".join(["#" + body[0].removeprefix("###"), *body[1:]]), ids, problems, name
        )
        if _words(text.splitlines()) != _words(body):
            problems.append(f"{name}: {_words(body)} words in the section, {_words([text])} moved")
        files[FOLDER / f"{name}.md"] = f"---\n{front}---\n\n{text}\n"
    if len(files) != len(rows):
        problems.append(f"{len(files)} files for {len(rows)} rows")
    if problems:
        print("\n".join(f"convert_records.py: {problem}" for problem in problems))
        print("convert_records.py: nothing is written")
        return 1

    FOLDER.mkdir(exist_ok=True)
    for path, text in files.items():
        path.write_text(text, encoding="utf-8")
    links = 0
    for path in _linking_files():
        text = path.read_text(encoding="utf-8")
        new, count = _outside(text, ids)
        if count:
            path.write_text(new, encoding="utf-8")
            links += count
    LOG.write_text(LOG_PAGE, encoding="utf-8")
    ITEMS.write_text(ITEMS_PAGE, encoding="utf-8")
    ARCHIVE.write_text(ARCHIVE_PAGE, encoding="utf-8")
    print(f"convert_records.py: wrote {len(files)} item files; rewrote {links} links to them")
    return 0


if __name__ == "__main__":
    sys.exit(main())
