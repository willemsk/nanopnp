"""Print specification clauses by identifier (SPECIFICATION.md §8.2.10 J8, §8.2.16 R2).

For each identifier (``VER-62``, ``FR-16``, ``PHY-11``, ``§7.6``, ``J8``) the script prints, with
the file and line range, every section, table row or ``**PHY-nn.**`` paragraph that defines it,
every NOTE that names it and every ruling row of ``specification/history/`` that names it. A
section that runs on past the end of its file, such as §5.3 or §8.2, continues into the files after
it. The current files are searched before the history, each in path order with ``index.md`` first.
Matching is on whole identifiers, so ``VER-6`` never matches ``VER-62``. An identifier with no
definition is named on standard error and the exit status is non-zero. A review item
(``REV-12``, ``REV-6.17-1``, ``REV-p641-1``) is defined by its file of ``docs/project/review/``,
which is read after the bundle.

A ruling row whose text opens with *Superseded* is labelled ``ruling [superseded]``. A ruling row
that only names the identifier, and that its holds file gives as ``spent`` or ``superseded by``,
is printed as one line: its entry as the label, then its letter and first bold phrase. ``--all``
prints it in full; the ruling asked for is always printed in full (§8.2.50 AZ11), with its holds
line. A lettered ruling is held in ``history/holds-now.yaml``; one of a unit's record,
``RUL-7.03-1``, in the record's own ``*.holds.yaml`` (§8.2.67 BQ9). ``--no-history`` leaves the
ruling rows out and prints the definitions and NOTEs only.

Run it as ``uv run .claude/scripts/clause.py VER-62 §7.6``.
"""

from __future__ import annotations

import argparse
import io
import os
import re
import sys
from pathlib import Path

import yaml

BUNDLE = Path(__file__).resolve().parents[2] / "specification"
# A ruling row's first cell is its letter alone or the letter and an italic annotation
# (`| P4 *Its FR-28 sentence is amended by W3.* |`), so the letter is the cell's first token.
# A ruling is lettered (`J8`) or named after its record's unit (`RUL-7.03-1`; §8.2.67 BQ9).
RULING_ID = r"(?:[A-Z]+\d+|RUL-(?:\d+(?:\.\d+)?|P\d+\.\d+|p\d+)-\d+)"
RULING_ROW = re.compile(rf"^\|\s*({RULING_ID})(?=[\s|])[^|]*\|")
HOLDS_KEY = re.compile(rf"^(['\"]?)({RULING_ID})\1:")
SUPERSEDED_ROW = re.compile(rf"^\|\s*{RULING_ID}(?=[\s|])[^|]*\|\s*\*?Superseded")
PARAGRAPH_DEFINITION = re.compile(r"\*\*[A-Z]+-\d+\.\*\*")
BOLD = re.compile(r"\*\*(.+?)\*\*")
HOLDS_NOW = BUNDLE / "history" / "holds-now.yaml"
REVIEW = BUNDLE.parent / "docs" / "project" / "review"
# A review item is serial or named after its unit, a package or a pull request (§8.2.67 BQ9).
ITEM_ID = re.compile(r"^REV-(?:p\d+-\d+|\d+(?:\.\d+)?-\d+|\d+)$")


def _pattern(identifier: str) -> re.Pattern[str]:
    """Return a regex matching ``identifier`` as a whole token, not as part of a longer one."""
    return re.compile(rf"(?<![A-Za-z0-9§.-])(?:{re.escape(identifier)})(?![A-Za-z0-9]|\.\d|-\d)")


def _heading_level(line: str) -> int:
    match = re.match(r"(#+) ", line)
    return len(match.group(1)) if match else 0


def _first_cell(line: str) -> str:
    cells = line.split("|")
    if not line.startswith("|") or len(cells) < 3:
        return ""
    tokens = cells[1].replace("*", "").split()
    return tokens[0] if tokens else ""


def _section_end(lines: list[str], start: int, level: int) -> int:
    end = start + 1
    while end < len(lines) and not 0 < _heading_level(lines[end]) <= level:
        end += 1
    return end


def _paragraph_end(lines: list[str], start: int) -> int:
    end = start + 1
    while end < len(lines) and not (
        _heading_level(lines[end])
        or lines[end].startswith("NOTE")
        or PARAGRAPH_DEFINITION.match(lines[end])
    ):
        end += 1
    return end


def _in_history(path: Path) -> bool:
    return path.is_relative_to(BUNDLE / "history")


def _continue_section(
    texts: dict[Path, list[str]],
    following: list[Path],
    level: int,
    found: dict[Path, list[tuple[int, int]]],
) -> None:
    for path in following:
        lines = texts[path]
        first = next((i for i, line in enumerate(lines) if _heading_level(line)), None)
        if first is None or _heading_level(lines[first]) <= level:
            return
        end = _section_end(lines, first, level)
        found[path].append((first, end))
        if end < len(lines):
            return


def _definitions(
    texts: dict[Path, list[str]], identifier: str
) -> dict[Path, list[tuple[int, int]]]:
    """Return, per file, the 0-based half-open line ranges defining ``identifier``."""
    section = identifier.startswith("§")
    # A review item's heading is `# REV-302: title` or `# REV-05 — title`.
    heading = rf"#+ {re.escape(identifier[1:] if section else identifier)}(\s|:|$)"
    paragraph = f"**{identifier}.**"
    paths = list(texts)
    found: dict[Path, list[tuple[int, int]]] = {path: [] for path in paths}
    for position, path in enumerate(paths):
        lines = texts[path]
        start = 0
        while start < len(lines):
            line = lines[start]
            level = _heading_level(line)
            if level and re.match(heading, line):
                end = _section_end(lines, start, level)
                if end == len(lines):
                    _continue_section(texts, paths[position + 1 :], level, found)
            elif not section and _first_cell(line) == identifier:
                end = start + 1
            elif not section and line.startswith(paragraph):
                end = _paragraph_end(lines, start)
            else:
                start += 1
                continue
            found[path].append((start, end))
            start = end
    return found


def _paragraph_stop(lines: list[str], end: int) -> int:
    while end < len(lines) and lines[end].strip():
        end += 1
    return end


def _notes(lines: list[str]) -> list[tuple[int, int]]:
    """Return the line ranges of every NOTE paragraph."""
    # A fenced block after a NOTE is an equation set apart inside its sentence, so the block
    # and the paragraph that finishes the sentence belong to the NOTE.
    found: list[tuple[int, int]] = []
    start = 0
    while start < len(lines):
        if lines[start].startswith("NOTE"):
            end = _paragraph_stop(lines, start)
            while True:
                fence = end
                while fence < len(lines) and not lines[fence].strip():
                    fence += 1
                if fence == len(lines) or not lines[fence].startswith("```"):
                    break
                close = fence + 1
                while close < len(lines) and not lines[close].startswith("```"):
                    close += 1
                end = close + 1
                after = end
                while after < len(lines) and not lines[after].strip():
                    after += 1
                if after < len(lines) and not (
                    _heading_level(lines[after])
                    or lines[after].startswith(("NOTE", "|"))
                    or PARAGRAPH_DEFINITION.match(lines[after])
                ):
                    end = _paragraph_stop(lines, after)
            found.append((start, end))
            start = end
        else:
            start += 1
    return found


def _rulings(lines: list[str]) -> list[int]:
    """Return the 0-based lines of every ruling row of one history file."""
    return [i for i, line in enumerate(lines) if RULING_ROW.match(line)]


def _files() -> list[Path]:
    """Return the bundle files, current before history, in path order with ``index.md`` first."""

    def key(path: Path) -> tuple[bool, str]:
        relative = path.relative_to(BUNDLE).as_posix()
        return _in_history(path), relative.replace("index.md", "!index.md")

    return sorted(BUNDLE.rglob("*.md"), key=key)


def _emit(path: Path, lines: list[str], label: str, start: int, end: int) -> None:
    where = f"{path.relative_to(BUNDLE.parent).as_posix()}:{start + 1}-{end}"
    sys.stdout.write(f"--- {label} ({where}) ---\n")
    sys.stdout.write("\n".join(lines[start:end]) + "\n")


def _holds_now() -> dict[str, tuple[Path, int, str]]:
    found: dict[str, tuple[Path, int, str]] = {}
    for path in [HOLDS_NOW, *sorted(HOLDS_NOW.parent.glob("*.holds.yaml"))]:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        rows = {
            match.group(2): row
            for row, line in enumerate(text.splitlines())
            if (match := HOLDS_KEY.match(line))
        }
        for key, value in (yaml.safe_load(text) or {}).items():
            found[str(key)] = (path, rows.get(str(key), 0), str(value))
    return found


def _emit_spent(path: Path, line: str, entry: str, row: int) -> None:
    match = RULING_ROW.match(line)
    letter = match.group(1) if match else ""
    bold = BOLD.search(line)
    where = f"{path.relative_to(BUNDLE.parent).as_posix()}:{row + 1}"
    sys.stdout.write(f"--- ruling [{entry}] ({where}) ---\n")
    sys.stdout.write(f"{letter} **{bold.group(1)}**\n" if bold else f"{letter}\n")


def clause(
    texts: dict[Path, list[str]],
    identifier: str,
    *,
    history: bool = True,
    holds_now: dict[str, str] | None = None,
    held: tuple[Path, int, str] | None = None,
) -> bool:
    """Print every definition of ``identifier``, then the NOTEs and ruling rows that name it.

    Parameters
    ----------
    texts
        The bundle's files in search order, each as its lines.
    identifier
        A requirement identifier, a ruling identifier or a section number with ``§``.
    history
        Whether to print the ruling rows that name ``identifier``.
    holds_now
        Where each ruling holds now, by its letter. A row it gives as spent or superseded is
        printed as one line; ``None`` prints every row in full.
    held
        The holds file, line and entry of ``identifier`` where it is a ruling, printed after
        its definition.

    Returns
    -------
    bool
        ``False`` when the identifier has no definition, ``True`` otherwise.
    """
    definitions = _definitions(texts, identifier)
    if not any(definitions.values()):
        return False
    pattern = _pattern(identifier)
    sys.stdout.write(f"=== {identifier} ===\n")
    for path, ranges in definitions.items():
        for start, end in ranges:
            _emit(path, texts[path], "definition", start, end)
    if held:
        where = f"{held[0].relative_to(BUNDLE.parent).as_posix()}:{held[1] + 1}"
        sys.stdout.write(f"--- holds now ({where}) ---\n{held[2]}\n")
    for path, lines in texts.items():
        for start, end in _notes(lines):
            inside = any(a <= start and end <= b for a, b in definitions[path])
            if not inside and pattern.search("\n".join(lines[start:end])):
                _emit(path, lines, "NOTE", start, end)
        if not history or not _in_history(path):
            continue
        for row in _rulings(lines):
            if not any(a <= row < b for a, b in definitions[path]) and pattern.search(lines[row]):
                match = RULING_ROW.match(lines[row])
                entry = (holds_now or {}).get(match.group(1) if match else "", "")
                if entry.startswith(("spent", "superseded by")):
                    _emit_spent(path, lines[row], entry, row)
                    continue
                label = "ruling [superseded]" if SUPERSEDED_ROW.match(lines[row]) else "ruling"
                _emit(path, lines, label, row, row + 1)
    return True


def _without_zeros(identifier: str) -> str:
    return re.sub(r"\d+", lambda number: str(int(number.group())), identifier)


def main(argv: list[str] | None = None) -> int:
    """Run the command line and return the process exit status."""
    parser = argparse.ArgumentParser(description="Print specification clauses by identifier.")
    parser.add_argument(
        "identifiers", nargs="+", help="e.g. VER-62, FR-16, PHY-11, §7.6, J8, REV-12"
    )
    parser.add_argument(
        "--no-history",
        action="store_true",
        help="print the definitions and NOTEs only, without the ruling rows of history/",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="print spent and superseded ruling rows in full, not as one line",
    )
    arguments = parser.parse_args(argv)
    # Windows' console encoding (cp1252) cannot carry the specification's Greek and
    # mathematical characters; escape what the stream cannot encode rather than fail.
    # UTF-8 streams (Linux, macOS) still receive the text verbatim.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="backslashreplace")
    texts = {path: path.read_text(encoding="utf-8").splitlines() for path in _files()}
    holds = _holds_now()
    holds_now = None if arguments.all else {key: entry for key, (_, _, entry) in holds.items()}
    status = 0
    for identifier in arguments.identifiers:
        searched = texts
        item = REVIEW / f"{identifier}.md"
        if ITEM_ID.match(identifier) and not item.is_file():
            # The first items are named with a leading zero, REV-01 to REV-09.
            number = _without_zeros(identifier)
            spelled = [
                path for path in REVIEW.glob("REV-*.md") if _without_zeros(path.stem) == number
            ]
            if spelled:
                item, identifier = spelled[0], spelled[0].stem
        if ITEM_ID.match(identifier) and item.is_file():
            searched = texts | {item: item.read_text(encoding="utf-8").splitlines()}
        found = clause(
            searched,
            identifier,
            history=not arguments.no_history,
            holds_now=holds_now,
            held=holds.get(identifier),
        )
        if not found:
            sys.stderr.write(f"clause.py: no definition of {identifier} in {BUNDLE.name}/\n")
            status = 1
    return status


if __name__ == "__main__":
    try:
        exit_status = main()
        sys.stdout.flush()
    except BrokenPipeError:
        # The reader closed the pipe, as `| head` does. Pointing stdout at the null device keeps
        # the interpreter's own flush at exit from raising a second time.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        exit_status = 1
    sys.exit(exit_status)
