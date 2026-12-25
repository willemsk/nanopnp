"""How the extraction reads a spike: ``git show`` alone, with a record of what was read."""

from __future__ import annotations

import csv
import hashlib
import importlib
import io
import json
import re
import subprocess
import sys
import tempfile
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from types import ModuleType
from typing import Any

SCRIPTS = Path(__file__).resolve().parent
REPORT_OUT = SCRIPTS.parent
REPOSITORY = Path(
    subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=SCRIPTS,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
)
PLANS = "docs/plans/sessions/future-directions"
PARENT = "claude/festive-allen-gqh2w1"


@dataclass(frozen=True)
class Origin:
    """One folder of files at one commit of one branch."""

    branch: str
    commit: str
    folder: str


SPIKES = {
    "5a": Origin(
        "claude/spike-5a-consistent-pair", "b7869d9", f"{PLANS}/spikes/spike-5a-consistent-pair"
    ),
    "5b": Origin(
        "claude/spike-5b-coupled-flux", "08427d0", f"{PLANS}/spikes/spike-5b-coupled-flux"
    ),
    "5c": Origin(
        "claude/spike-5c-species-buffer-cost",
        "542fe70",
        f"{PLANS}/spikes/spike-5c-species-buffer-cost",
    ),
    "3": Origin(
        "claude/spike-3-open-pore-route", "87110b6", f"{PLANS}/spikes/spike-3-open-pore-route"
    ),
    "2": Origin("claude/spike-2-1d-rom", "9e12d25", f"{PLANS}/spikes/spike-2-1d-rom"),
    "2b": Origin("claude/spike-2b-mouth-terms", "271764f", f"{PLANS}/spikes/spike-2b-mouth-terms"),
    "1": Origin("claude/spike-1-adjoint", "3dbeea8", f"{PLANS}/spikes/spike-1-adjoint"),
    "4": Origin(
        "claude/spike-4-md-calibration", "9d404b2", f"{PLANS}/spikes/spike-4-md-calibration"
    ),
}
REPORT = Origin("claude/report-out", "fd6a59d", f"{PLANS}/report-out")
"""The report's text: approved at ``ed83736``, corrected as its status line says, with Spike 4."""

FIGURES = REPORT
"""The specification of the figures, with Spike 4's three."""

STORYBOARD = REPORT
"""The storyboard of the whole deck, as the parent session named it under ruling 15."""

CHECKS = Origin(PARENT, "412391b", f"{PLANS}/spikes")
"""The spikes' ``check.md`` files, at the commit that records this stage's approval."""


@cache
def show(origin: Origin, path: str) -> bytes:
    """Return a file of an origin as its commit holds it."""
    name = f"{origin.commit}:{origin.folder}/{path}"
    done = subprocess.run(["git", "show", name], cwd=REPOSITORY, capture_output=True, check=False)
    if done.returncode:
        raise SystemExit(f"{name} cannot be read; fetch {origin.branch} first.\n{done.stderr!r}")
    return done.stdout


@dataclass
class Reader:
    """What one table reads, kept so that the manifest can name every source."""

    read: dict[tuple[str, str, str], str] = field(default_factory=dict)

    def bytes(self, origin: Origin, path: str) -> bytes:
        """Return a file and note it as a source."""
        content = show(origin, path)
        key = (origin.branch, origin.commit, f"{origin.folder}/{path}")
        self.read[key] = hashlib.sha256(content).hexdigest()
        return content

    def text(self, origin: Origin, path: str) -> str:
        """Return a text file and note it as a source."""
        return self.bytes(origin, path).decode("utf-8")

    def csv(self, origin: Origin, path: str) -> list[dict[str, str]]:
        """Return a CSV file's rows and note it as a source."""
        return list(csv.DictReader(io.StringIO(self.text(origin, path), newline="")))

    def json(self, origin: Origin, path: str) -> Any:  # noqa: ANN401
        """Return a JSON file's content and note it as a source."""
        return json.loads(self.bytes(origin, path))

    def sources(self) -> list[dict[str, str]]:
        """Return the sources in the manifest's form."""
        return [
            {"branch": branch, "commit": commit, "path": path, "sha256": digest}
            for (branch, commit, path), digest in sorted(self.read.items())
        ]

    @contextmanager
    def module(self, origin: Origin, name: str, files: Sequence[str]) -> Iterator[ModuleType]:
        """Import a spike's own module from its commit, with the files it needs beside it.

        The files are written to a scratch folder, and every module that came from there is
        forgotten afterwards, because two spikes use the same names.
        """
        with tempfile.TemporaryDirectory() as scratch:
            for path in files:
                target = Path(scratch) / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(self.bytes(origin, path))
            before, bytecode = list(sys.path), sys.dont_write_bytecode
            sys.path.insert(0, scratch)
            sys.dont_write_bytecode = True
            try:
                yield importlib.import_module(name)
            finally:
                sys.path[:], sys.dont_write_bytecode = before, bytecode
                for key, module in list(sys.modules.items()):
                    if str(getattr(module, "__file__", None) or "").startswith(scratch):
                        del sys.modules[key]


def stated(text: str, pattern: str) -> re.Match[str]:
    """Return where a source states what a table takes from its words, or refuse the source."""
    found = re.search(pattern, " ".join(text.split()))
    if found is None:
        raise ValueError(f"The source does not state {pattern!r}.")
    return found


def markdown_table(text: str, first_header: str) -> tuple[list[str], list[list[str]]]:
    """Return the header and the rows of the Markdown table whose first header cell is given."""
    lines = text.splitlines()
    heads = (i for i, line in enumerate(lines) if line.startswith("|"))
    start = next((i for i in heads if _cells(lines[i])[0] == first_header), None)
    if start is None:
        raise ValueError(f"No table starts with {first_header!r}.")
    rows = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        rows.append(_cells(line))
    return _cells(lines[start]), rows


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]
