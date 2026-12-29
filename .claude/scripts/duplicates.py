"""Name every number that two items of one register share, or renumber the branch's (§8.4.4).

The registers are the requirement identifiers that the current specification defines, as a table
row ``| **VER-62** |`` or a ``**PHY-11.**`` paragraph; the ruling letters and the §8.2 numbers of
``specification/history/``, with the rulings and headings of a unit's record (``RUL-7.03-1``, ``8.2
7.03``); the review items, one file each under ``records/project/review/``, whose numbers are
compared without their leading zeros; the serial code-review reports; and the work-package plans of
``records/plans/``, without a helper's ``*-handoff.md``. A review item or report named after its
unit (``REV-6.17-1``, ``REV-p641-1``, ``wp6.17.md``, ``pr641.md``; §8.2.67 BQ9) has one writer, so
only the leading zeros can make two of one name. Two streams that each add a requirement can merge
one number twice without a textual conflict, so CI and ``land.sh --onto-main`` run this. The exit
status is non-zero when any number is shared.

``--renumber <ref>`` repairs the requirement identifiers of a branch rebased on ``<ref>``
(``origin/main``; the concurrent-development plan, D17): each identifier that the current tree
defines more than once, on a line ``<ref>`` holds and on a line the branch added since ``<ref>``,
takes the next number free of its prefix, in order, and is rewritten as ``VER-85`` and as a test's
``test_ver85_`` in every line the branch added, in every tracked text file; a line ``<ref>`` holds
is left as it is. An identifier the branch defines twice itself is not moved, and the check names
it. It prints each move, and each tracked file named after a moved number, which it does not
rename; it writes the tree, and ``land.sh`` commits it.

Run it as ``uv run .claude/scripts/duplicates.py [--renumber <ref>]``.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from nanopnp_dev.findings import ITEM_ID

ROOT = Path(__file__).resolve().parents[2]
BUNDLE = ROOT / "specification"
DEFINITION_ROW = re.compile(r"^\|\s*\*\*([A-Z]+-\d+)\*\*\s*\|")
DEFINITION_PARAGRAPH = re.compile(r"^\*\*([A-Z]+-\d+)\.\*\*")
# The letter is the first cell's first token: the cell may carry an italic annotation.
# A ruling is lettered or named after its record's unit (`RUL-7.03-1`; §8.2.67 BQ9).
UNIT = r"(?:\d+(?:\.\d+)?|P\d+\.\d+|p\d+)"
RULING_ROW = re.compile(rf"^\|\s*([A-Z]+\d+|RUL-{UNIT}-\d+)(?=[\s|])[^|]*\|")
# A record is numbered (`8.2.67`) or named after its unit (`8.2 7.03:`, `8.2 P7.2:`, `8.2 p641:`).
RECORD_HEADING = re.compile(rf"^#+\s+(8\.2\.\d+(?=\s)|8\.2 {UNIT}(?=:))")
REV_FILE = re.compile(rf"^({ITEM_ID})\.md$")
REPORT = re.compile(r"CODE_REVIEW_(\d+)")
PLAN = re.compile(r"^wp(\d+(?:\.\d+)?)-")


def _scan(paths: list[Path], pattern: re.Pattern[str]) -> dict[str, list[str]]:
    """Map each number the pattern captures to the places it occurs."""
    found: dict[str, list[str]] = defaultdict(list)
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            match = pattern.match(line)
            if match:
                found[match.group(1)].append(f"{path.relative_to(ROOT)}:{number}")
    return found


def _names(paths: list[Path], pattern: re.Pattern[str]) -> dict[str, list[str]]:
    """Map each number the pattern captures from a file name to the files that carry it."""
    found: dict[str, list[str]] = defaultdict(list)
    for path in paths:
        match = pattern.search(path.name)
        if match:
            found[match.group(1)].append(str(path.relative_to(ROOT)))
    return found


def _items(folder: Path) -> dict[str, list[str]]:
    found: dict[str, list[str]] = defaultdict(list)
    for path in sorted(folder.glob("REV-*.md")):
        match = REV_FILE.match(path.name)
        if match:
            key = re.sub(r"\d+", lambda number: str(int(number.group())), match.group(1))
            found[key].append(str(path.relative_to(ROOT)))
    return found


def main() -> int:
    """Print each shared number with its places, and return 1 if there is one."""
    history = sorted((BUNDLE / "history").glob("*.md"))
    current = sorted(
        p for p in BUNDLE.rglob("*.md") if "history" not in p.relative_to(BUNDLE).parts
    )
    registers = {
        "requirement identifier": _scan(current, DEFINITION_ROW),
        "ruling letter": _scan(history, RULING_ROW),
        "history record": _scan(history, RECORD_HEADING),
        "review finding": _items(ROOT / "records/project/review"),
        "code-review report": _names(sorted((ROOT / "records/code_reviews").glob("*.md")), REPORT),
        "work package": _names(
            sorted(
                p
                for p in (ROOT / "records/plans").rglob("wp*.md")
                if not p.name.endswith("-handoff.md")
            ),
            PLAN,
        ),
    }
    for key, places in _scan(current, DEFINITION_PARAGRAPH).items():
        registers["requirement identifier"].setdefault(key, []).extend(places)
    shared = 0
    for register, numbers in registers.items():
        for key, places in sorted(numbers.items()):
            if len(places) > 1:
                shared += 1
                print(f"{register} {key}: {', '.join(places)}")
    return 1 if shared else 0


HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def _lines(text: str) -> list[str]:
    # Git numbers lines at "\n" alone; str.splitlines also splits at a form feed or U+2028.
    return text.split("\n")


def _added_lines(ref: str) -> dict[Path, set[int]]:
    # The prefixes and the quoting are set here, so a user's diff.noprefix, diff.mnemonicPrefix or
    # core.quotePath cannot change the paths read back.
    diff = subprocess.run(
        [
            "git",
            "-c",
            "core.quotePath=false",
            "diff",
            "-U0",
            "--no-color",
            "--no-ext-diff",
            "--no-renames",
            "--src-prefix=a/",
            "--dst-prefix=b/",
            ref,
            "HEAD",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    added: dict[Path, set[int]] = defaultdict(set)
    path: Path | None = None
    for line in _lines(diff):
        if line.startswith("+++ "):
            # Git ends the name with a tab where it holds a space.
            name = line[4:].removesuffix("\t")
            path = None if name == "/dev/null" else ROOT / name.removeprefix("b/")
        elif (hunk := HUNK.match(line)) and path is not None:
            start, count = int(hunk.group(1)), int(hunk.group(2) or "1")
            added[path].update(range(start, start + count))
    return added


def _moves(added: dict[Path, set[int]]) -> dict[str, str]:
    current = sorted(
        p for p in BUNDLE.rglob("*.md") if "history" not in p.relative_to(BUNDLE).parts
    )
    places: dict[str, list[tuple[Path, int]]] = defaultdict(list)
    for path in current:
        for number, line in enumerate(_lines(path.read_bytes().decode("utf-8")), 1):
            match = DEFINITION_ROW.match(line) or DEFINITION_PARAGRAPH.match(line)
            if match:
                places[match.group(1)].append((path, number))
    highest: dict[str, int] = defaultdict(int)
    for key in places:
        prefix, number = key.rsplit("-", 1)
        highest[prefix] = max(highest[prefix], int(number))
    moves: dict[str, str] = {}
    for key in sorted(places, key=lambda k: (k.rsplit("-", 1)[0], int(k.rsplit("-", 1)[1]))):
        new = [number in added.get(path, set()) for path, number in places[key]]
        if any(new) and not all(new):
            prefix, number = key.rsplit("-", 1)
            highest[prefix] += 1
            moves[key] = f"{prefix}-{highest[prefix]:0{len(number)}d}"
    return moves


def _rewrite(path: Path, numbers: set[int], patterns: list[tuple[re.Pattern[str], str]]) -> None:
    try:
        lines = _lines(path.read_bytes().decode("utf-8"))
    except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
        return
    changed = False
    for index in sorted(n for n in numbers if n <= len(lines)):
        line = lines[index - 1]
        for pattern, replacement in patterns:
            line = pattern.sub(replacement, line)
        if line != lines[index - 1]:
            lines[index - 1], changed = line, True
    if changed:
        path.write_bytes("\n".join(lines).encode("utf-8"))


def renumber(ref: str) -> int:
    """Move each identifier the branch added under a number ``ref`` holds to the next free one."""
    added = _added_lines(ref)
    moves = _moves(added)
    patterns: list[tuple[re.Pattern[str], str]] = []
    for old, new in moves.items():
        (prefix, number), (_, renumbered) = old.rsplit("-", 1), new.rsplit("-", 1)
        patterns.append((re.compile(rf"\b{re.escape(old)}\b"), new))
        patterns.append(
            (
                re.compile(rf"\btest_{prefix.lower()}{number}_"),
                f"test_{prefix.lower()}{renumbered}_",
            )
        )
    for path, numbers in sorted(added.items()):
        if patterns:
            _rewrite(path, numbers, patterns)
    tracked = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split("\0")
    for old, new in moves.items():
        print(f"renumbered {old} to {new}")
        prefix, number = old.rsplit("-", 1)
        named = re.compile(rf"\btest_{prefix.lower()}{number}_")
        for name in tracked:
            if named.search(Path(name).name):
                print(f"  named after {old}, not renamed: {name}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--renumber":
        sys.exit(renumber(sys.argv[2]))
    if len(sys.argv) > 1:
        sys.exit("usage: duplicates.py [--renumber <ref>]")
    sys.exit(main())
