"""Record what each browser test took in a CI run, by which CI's browser legs are cut into shards.

Reads the logs of the ``tests (gui-*)`` jobs of one run through ``gh api`` and sums each test's
set-up, call and teardown as pytest's ``--durations`` lists them, a parametrised test's cases
averaged. Writes ``tests/gui/seconds.json`` whole and sorted, so a test the run did not hold leaves
it. Refuses a run with no such job, or where a browser leg did not pass or lists no test's time.

Run it as ``uv run just gui-seconds <run id>``, when one browser leg of a ready pull request takes
about two minutes longer than another.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SECONDS = ROOT / "tests" / "gui" / "seconds.json"
PHASE = re.compile(r"\s(\d+\.\d+)s (?:setup|call|teardown)\s+(tests/gui/\S+)")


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


def main() -> int:
    """Write the times of the run the command names."""
    parser = argparse.ArgumentParser(description="Record the browser tests' times of one CI run.")
    parser.add_argument("run", type=int, help="the run's id, the number after /actions/runs/")
    run = parser.parse_args().run
    jobs = json.loads(_gh(f"repos/{{owner}}/{{repo}}/actions/runs/{run}/jobs?per_page=100"))["jobs"]
    legs = [job for job in jobs if job["name"].startswith("tests (gui-")]
    if not legs or any(job["conclusion"] != "success" for job in legs):
        raise SystemExit(f"run {run} holds no browser legs that all passed")
    tests: dict[str, list[float]] = defaultdict(list)
    for job in legs:
        log = _gh(f"repos/{{owner}}/{{repo}}/actions/jobs/{job['id']}/logs")
        listed = cases(log)
        # A prose-only change's legs pass with no test run.
        if not listed:
            raise SystemExit(f"run {run}: {job['name']} lists no browser test's time")
        for node_id, seconds in listed.items():
            tests[node_id.split("[")[0]].append(seconds)
    means = {name: round(sum(of) / len(of), 1) for name, of in sorted(tests.items())}
    SECONDS.write_text(json.dumps(means, indent=1) + "\n", encoding="utf-8")
    print(f"{len(means)} tests, {sum(sum(of) for of in tests.values()):.0f} s in {len(legs)} legs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
