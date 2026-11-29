"""Repair a rebase's conflict in a record where both sides only added lines (§8.4.4; D17).

Takes the conflicted paths of a rebase onto ``main`` and resolves each file whose every conflict
region, written in the ``diff3`` style, has an empty base: both sides only added lines, so both are
kept, ``main``'s first (in a rebase ``ours`` is ``main``). A Markdown or YAML record outside
``.github/`` qualifies; ``uv.lock`` is ``land.sh``'s own. A file with a region whose base holds a
line, even a blank one, a file of another kind, a path the conflict deleted on one side, and a
file both sides created, which has no base to rebuild the conflict from, are left as they are and
named. The exit status is 1 when any path is left.

Run it as ``uv run .claude/scripts/keep_both.py <path>...`` during a rebase, from the repository's
root; it stages each file it resolves.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

RECORD_SUFFIXES = {".md", ".yaml", ".yml"}


def _resolve(text: str) -> str | None:
    out: list[str] = []
    state = "outside"
    ours: list[str] = []
    base: list[str] = []
    theirs: list[str] = []
    for line in text.splitlines(keepends=True):
        if state == "outside":
            if line.startswith("<<<<<<< "):
                state, ours, base, theirs = "ours", [], [], []
            else:
                out.append(line)
        elif state == "ours":
            if line.startswith("||||||| "):
                state = "base"
            elif line.startswith("=======") and line.rstrip("\n") == "=======":
                return None
            else:
                ours.append(line)
        elif state == "base":
            if line.rstrip("\n") == "=======":
                state = "theirs"
            else:
                base.append(line)
        elif line.startswith(">>>>>>> "):
            # A base line, blank or not, is one that a side changed or deleted.
            if base:
                return None
            out.extend(ours + theirs)
            state = "outside"
        else:
            theirs.append(line)
    return "".join(out) if state == "outside" else None


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=False)


def main(paths: list[str]) -> int:
    """Resolve each path that qualifies, stage it, and name the rest."""
    left: list[str] = []
    for name in paths:
        path = Path(name)
        if path.suffix not in RECORD_SUFFIXES or path.parts[0] == ".github":
            left.append(name)
            continue
        # Without the base stage git rebuilds an add/add conflict against an empty base, which
        # would glue the two files together.
        stages = {
            line.split()[2] for line in _git("ls-files", "-u", "--", name).stdout.splitlines()
        }
        if stages != {"1", "2", "3"}:
            left.append(name)
            continue
        if _git("checkout", "--conflict=diff3", "--", name).returncode != 0 or not path.is_file():
            left.append(name)
            continue
        resolved = _resolve(path.read_text(encoding="utf-8"))
        if resolved is None:
            left.append(name)
            continue
        path.write_text(resolved, encoding="utf-8")
        _git("add", "--", name)
        print(f"kept both sides: {name}")
    for name in left:
        print(f"not repaired: {name}")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
