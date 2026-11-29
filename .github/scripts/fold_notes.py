"""Fold the notes and complete the lists at a phase's close (§8.4.1; §8.2.67 BQ9).

A change writes no line of ``CHANGELOG.md`` or ``knowledge/log.md``: it adds a note,
``changelog.d/<name>.md`` (``wp6.17.md`` for a package, any other short name for a chore or an
outside change) and ``knowledge/log.d/<date>-<name>.md``, so that two changes in flight never edit
one line (§8.2.67 BQ9). A note's links are written from its own folder.

``uv run .github/scripts/fold_notes.py <version>`` folds them, and only a phase's close package runs
it, one close open at a time, so the two files have one writer. Each changelog note goes under the
section of the first version tag whose commit holds the note, ``## [0.7.0-alpha.17]``, and a note
no tag holds under ``## [<version>]``; a section is added below ``## [Unreleased]``, newest first,
or extended where it is there, a package's note before the others. Each log note's lines go to the
top of its date's section of ``knowledge/log.md``, which is added where it is missing, newest first.
The links are rewritten for the file they land in, and the notes are deleted.

The fold then completes the lists: each folder's ``index.md`` of ``knowledge/`` and
``specification/`` gains the line of each file it does not list, from the file's front matter
(:func:`nanopnp.validation.okf.listing`), as no change writes one, and ``mkdocs.yml``'s navigation
is brought up to date from them. The close commits the result.

``docs/scripts/generate.py`` calls ``preview`` for the site's copies of the two files: the notes not
yet folded show where the fold would put them, a note no tag holds under ``## [Unreleased]``.
"""

from __future__ import annotations

import argparse
import posixpath
import re
import subprocess
import sys
from pathlib import Path

from nanopnp.validation.okf import complete_index, listed_folders, site_navigation

ROOT = Path(__file__).resolve().parents[2]
CHANGELOG = ROOT / "CHANGELOG.md"
CHANGES = ROOT / "changelog.d"
LOG = ROOT / "knowledge" / "log.md"
LOG_NOTES = ROOT / "knowledge" / "log.d"
UNRELEASED = "Unreleased"
VERSION_TAG = re.compile(r"^v(\d+)\.(\d+)\.(\d+)(?:-alpha\.(\d+))?$")
LOG_NOTE = re.compile(r"^(\d{4}-\d{2}-\d{2})-.+\.md$")
CHANGELOG_HEADING = re.compile(r"^## \[([^\]]+)\]")
LOG_HEADING = re.compile(r"^## (\d{4}-\d{2}-\d{2})\s*$")
LINK = re.compile(r"(!?\[[^\]]*\])\(([^)\s]+)((?:\s+\"[^\"]*\")?)\)")
CODE = re.compile(r"(```.*?```|`[^`\n]*`)", re.DOTALL)


def changelog_notes(folder: Path = CHANGES) -> list[Path]:
    """Return the changelog's notes, a package's first, then by name."""
    notes = [path for path in folder.glob("*.md") if path.name != "README.md"]
    return sorted(notes, key=lambda path: (not re.match(r"wp\d", path.name), path.name))


def log_notes(folder: Path = LOG_NOTES) -> list[Path]:
    """Return the knowledge log's notes, by name."""
    return sorted(path for path in folder.glob("*.md") if LOG_NOTE.match(path.name))


def rebase_links(text: str, source: Path, target: Path) -> str:
    """Rewrite each relative link of ``source``'s text for the file ``target``, code left alone."""
    start, end = source.parent.as_posix(), target.parent.as_posix()

    def replace(match: re.Match[str]) -> str:
        label, link, title = match.groups()
        if re.match(r"^[a-z][a-z0-9+.-]*:", link) or link.startswith("#"):
            return match.group(0)
        path, hash_, anchor = link.partition("#")
        moved = posixpath.relpath(posixpath.normpath(posixpath.join(start, path)), end)
        return f"{label}({moved}{hash_}{anchor}{title})"

    spans: list[str] = []

    def mask(match: re.Match[str]) -> str:
        spans.append(match.group(0))
        return f"\0{len(spans) - 1}\0"

    masked = LINK.sub(replace, CODE.sub(mask, text))
    return re.sub(r"\0(\d+)\0", lambda match: spans[int(match.group(1))], masked)


def version_key(version: str) -> tuple[int, ...]:
    """Order versions: ``0.7.0-alpha.17`` before ``0.7.0``, which comes before ``0.8.0-alpha.1``."""
    match = VERSION_TAG.match(f"v{version.removeprefix('v')}")
    if not match:
        return (sys.maxsize,)
    major, minor, patch, alpha = match.groups()
    released = alpha is None
    return (int(major), int(minor), int(patch), int(released), int(alpha or 0))


def _git(*arguments: str, root: Path) -> str:
    done = subprocess.run(
        ["git", *arguments], cwd=root, capture_output=True, text=True, check=False
    )
    return done.stdout if done.returncode == 0 else ""


def tag_of(note: Path, root: Path = ROOT) -> str | None:
    """Return the first version tag whose commit holds ``note``, without its ``v``, or ``None``."""
    relative = note.relative_to(root).as_posix()
    added = _git("log", "--diff-filter=A", "--format=%H", "-1", "--", relative, root=root).strip()
    if not added:
        return None
    tags = [
        tag for tag in _git("tag", "--contains", added, root=root).split() if VERSION_TAG.match(tag)
    ]
    return min(tags, key=version_key).removeprefix("v") if tags else None


def _body(note: Path, target: Path) -> str:
    return rebase_links(note.read_text(encoding="utf-8").strip(), note, target)


def with_sections(changelog: str, sections: dict[str, list[str]]) -> str:
    """Return ``changelog`` with each version's bodies added to its section, made where missing."""
    lines = changelog.splitlines()
    headings = {
        match.group(1): row
        for row, line in enumerate(lines)
        if (match := CHANGELOG_HEADING.match(line))
    }
    if UNRELEASED not in headings:
        raise SystemExit("CHANGELOG.md has no ## [Unreleased] section")
    for version in sorted(sections, key=lambda v: (v != UNRELEASED, version_key(v))):
        bodies = sections[version]
        if version in headings:
            row = headings[version] + 1
            while row < len(lines) and not lines[row].startswith("## "):
                row += 1
            while lines[row - 1].strip() == "":
                row -= 1
            block = [line for body in bodies for line in ("", *body.splitlines())]
        else:
            row = next(
                (
                    r
                    for r in range(headings[UNRELEASED] + 1, len(lines))
                    if lines[r].startswith("## ")
                ),
                len(lines),
            )
            block = [f"## [{version}]", ""]
            for body in bodies:
                block += [*body.splitlines(), ""]
        lines[row:row] = block
        headings = {
            match.group(1): r
            for r, line in enumerate(lines)
            if (match := CHANGELOG_HEADING.match(line))
        }
    return "\n".join(lines) + "\n"


def with_entries(log: str, entries: dict[str, list[str]]) -> str:
    """Return ``log`` with each date's entries at the top of its section, made where missing."""
    lines = log.splitlines()
    for date in sorted(entries):
        dated = {
            match.group(1): row
            for row, line in enumerate(lines)
            if (match := LOG_HEADING.match(line))
        }
        if date in dated:
            lines[dated[date] + 1 : dated[date] + 1] = entries[date]
            continue
        later = [row for day, row in dated.items() if day < date]
        if later:
            row = min(later)
        else:
            row = len(lines)
            while lines[row - 1].strip() == "":
                row -= 1
            lines.insert(row, "")
            row += 1
        lines[row:row] = [f"## {date}", *entries[date], ""]
    return "\n".join(lines) + "\n"


def changelog_sections(version: str, root: Path = ROOT) -> dict[str, list[str]]:
    """Map each version to the bodies of the changelog's notes it takes."""
    sections: dict[str, list[str]] = {}
    for note in changelog_notes(root / CHANGES.relative_to(ROOT)):
        section = tag_of(note, root) or version
        sections.setdefault(section, []).append(_body(note, root / CHANGELOG.relative_to(ROOT)))
    return sections


def log_entries(root: Path = ROOT) -> dict[str, list[str]]:
    """Map each date to the lines of the knowledge log's notes of that date."""
    entries: dict[str, list[str]] = {}
    target = root / LOG.relative_to(ROOT)
    for note in log_notes(root / LOG_NOTES.relative_to(ROOT)):
        match = LOG_NOTE.match(note.name)
        assert match is not None
        lines = [line for line in _body(note, target).splitlines() if line.strip()]
        entries.setdefault(match.group(1), []).extend(lines)
    return entries


def preview(path: Path, text: str) -> str:
    """Return ``text``, a copy of ``CHANGELOG.md`` or ``knowledge/log.md``, with its notes."""
    if path == CHANGELOG:
        return with_sections(text, changelog_sections(UNRELEASED))
    if path == LOG:
        return with_entries(text, log_entries())
    return text


def fold(version: str, root: Path = ROOT) -> tuple[list[Path], list[Path]]:
    """Fold the notes of ``root`` and complete its lists; return the notes and the lists written."""
    changelog, log = root / CHANGELOG.relative_to(ROOT), root / LOG.relative_to(ROOT)
    sections = changelog_sections(version.removeprefix("v"), root)
    entries = log_entries(root)
    if sections:
        changelog.write_text(
            with_sections(changelog.read_text(encoding="utf-8"), sections), encoding="utf-8"
        )
    if entries:
        log.write_text(with_entries(log.read_text(encoding="utf-8"), entries), encoding="utf-8")
    notes = changelog_notes(root / CHANGES.relative_to(ROOT)) + log_notes(
        root / LOG_NOTES.relative_to(ROOT)
    )
    for note in notes:
        note.unlink()
    return notes, complete_lists(root)


def complete_lists(root: Path = ROOT) -> list[Path]:
    """Write the missing lines into each ``index.md`` and the navigation into ``mkdocs.yml``.

    Returns the files written.
    """
    written = []
    for folder in listed_folders(root):
        index = folder / "index.md"
        text = index.read_text(encoding="utf-8")
        if (completed := complete_index(folder, text)) != text:
            index.write_text(completed, encoding="utf-8")
            written.append(index)
    config = root / "mkdocs.yml"
    text = config.read_text(encoding="utf-8")
    if (navigated := site_navigation(text, root)) != text:
        config.write_text(navigated, encoding="utf-8")
        written.append(config)
    return written


def main(argv: list[str] | None = None) -> int:
    """Run the command line and return the process exit status."""
    parser = argparse.ArgumentParser(description="Fold the changelog's and the log's notes.")
    parser.add_argument("version", help="the release the close cuts, e.g. 0.8.0")
    arguments = parser.parse_args(argv)
    if not VERSION_TAG.match(f"v{arguments.version.removeprefix('v')}"):
        sys.stderr.write(f"fold_notes.py: {arguments.version} is not a version\n")
        return 2
    notes, lists = fold(arguments.version)
    for note in notes:
        sys.stdout.write(f"folded {note.relative_to(ROOT).as_posix()}\n")
    for path in lists:
        sys.stdout.write(f"completed {path.relative_to(ROOT).as_posix()}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
