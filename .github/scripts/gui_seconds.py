"""Record what each browser test and each component test file took in a CI run.

By these times CI's browser legs and its component tests' legs are cut into shards. Reads the logs
of one run's ``tests (gui-*)`` and ``tests (web-*)`` jobs through ``gh api``. Of the first it sums
each test's set-up, call and teardown as pytest's ``--durations`` lists them, a parametrised test's
cases averaged, into ``tests/gui/seconds.json``; of the second it takes each file's time from
Vitest's own line, into ``web/tests/seconds.json``. Each file is written whole and sorted, so a test
the run did not hold leaves it. Refuses a run that lacks either kind of leg, or where one of them
did not pass or lists no time.

Run it as ``uv run just gui-seconds <run id>``, when one leg of a ready pull request takes about two
minutes longer than another of its kind.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SECONDS = ROOT / "tests" / "gui" / "seconds.json"
COMPONENT = ROOT / "web" / "tests" / "seconds.json"
PHASE = re.compile(r"\s(\d+\.\d+)s (?:setup|call|teardown)\s+(tests/gui/\S+)")
COLOUR = re.compile(r"\x1b\[[0-9;]*m")
# Without colours, Vitest sets the browser's name between bars.
FILE = re.compile(r"✓\s+\|?chromium\|?\s+(tests/\S+\.test\.tsx?) \(.*\) (\d+)ms")


def _gh(path: str) -> str:
    done = subprocess.run(["gh", "api", path], capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise SystemExit(f"gh api {path}: {done.stderr.strip()}")
    return done.stdout


def cases(log: str) -> dict[str, float]:
    """Sum the phases of each case that a leg's log lists."""
    found: dict[str, float] = defaultdict(float)
    for seconds, node_id in PHASE.findall(log):
        found[node_id] += float(seconds)
    return found


def files(log: str) -> dict[str, float]:
    """Read each component test file's seconds, which a leg's log lists in milliseconds."""
    return {name: int(ms) / 1000 for name, ms in FILE.findall(COLOUR.sub("", log))}


def legs(run: int, jobs: list[dict[str, Any]], kind: str) -> list[dict[str, float]]:
    """Return the times that each leg of one kind lists, or refuse the run."""
    of = [job for job in jobs if job["name"].startswith(f"tests ({kind}")]
    if not of or any(job["conclusion"] != "success" for job in of):
        raise SystemExit(f"run {run} holds no {kind} legs that all passed")
    found = []
    for job in of:
        log = _gh(f"repos/{{owner}}/{{repo}}/actions/jobs/{job['id']}/logs")
        listed = cases(log) if kind == "gui" else files(log)
        # A prose-only change's legs pass with no test run.
        if not listed:
            raise SystemExit(f"run {run}: {job['name']} lists no test's time")
        found.append(listed)
    return found


def write(path: Path, seconds: dict[str, float]) -> None:
    """Write the times, sorted by name."""
    known = {name: round(of, 1) for name, of in sorted(seconds.items())}
    path.write_text(json.dumps(known, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    """Write the times of the run the command names."""
    parser = argparse.ArgumentParser(description="Record the browser tests' times of one CI run.")
    parser.add_argument("run", type=int, help="the run's id, the number after /actions/runs/")
    run = parser.parse_args().run
    jobs = json.loads(_gh(f"repos/{{owner}}/{{repo}}/actions/runs/{run}/jobs?per_page=100"))["jobs"]
    browser, component = legs(run, jobs, "gui"), legs(run, jobs, "web")
    tests: dict[str, list[float]] = defaultdict(list)
    for listed in browser:
        for node_id, seconds in listed.items():
            tests[node_id.split("[")[0]].append(seconds)
    write(SECONDS, {name: sum(of) / len(of) for name, of in tests.items()})
    whole = {name: seconds for listed in component for name, seconds in listed.items()}
    write(COMPONENT, whole)
    print(f"{len(tests)} tests, {sum(map(sum, tests.values())):.0f} s in {len(browser)} legs")
    print(f"{len(whole)} component files, {sum(whole.values()):.0f} s in {len(component)} legs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
