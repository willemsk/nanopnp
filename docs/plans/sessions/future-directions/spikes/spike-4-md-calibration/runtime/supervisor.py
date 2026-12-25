"""Runs the queue on a Colab runtime and releases the runtime when it should no longer be held.

The watchdog of Spike 4. It releases the runtime when the queue has ended and its results are copied
out (or have waited ``grace_s`` for that), after ``wall_s`` in all, or after ``heartbeat_s`` without
a heartbeat from the session.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
JOB_LIMIT_S = 4 * 3600
POLL_S = 5
MIRRORED = ("result.npz", "result.json", "equil.npz", "check.json", "survival.csv", "error.txt")


def say(text: str) -> None:
    """Print one time-stamped line and keep it in the supervisor's log."""
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {text}"
    print(line, flush=True)
    with (HERE / "supervisor.log").open("a") as handle:
        handle.write(line + "\n")


def read(name: str, default: object) -> object:
    """Return a JSON file's content, or the default where it is missing or half written."""
    try:
        return json.loads((HERE / name).read_text())
    except (OSError, ValueError):
        return default


def release(reason: str) -> None:
    """Release this runtime; try again until it is gone."""
    say(f"release: {reason}")
    (HERE / "release.txt").write_text(reason + "\n")
    while True:
        try:
            from google.colab import runtime

            runtime.unassign()
        except Exception:  # whatever fails is written down and tried again
            say("release failed: " + traceback.format_exc(limit=2))
        time.sleep(30)


def checksums(job: str) -> dict[str, dict[str, object]]:
    """Return the size and SHA-256 of each result file of a finished job."""
    found = {}
    for path in sorted((OUT / job).rglob("*")):
        safe = path.parent.name == "safe" and path.suffix != ".tmp"
        if path.is_file() and (path.name in MIRRORED or safe):
            data = path.read_bytes()
            found[str(path.relative_to(HERE))] = {
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            }
    return found


class Queue:
    """The jobs of ``queue.json``, those that run and those that are done."""

    def __init__(self) -> None:
        self.running: dict[str, tuple[subprocess.Popen[bytes], float]] = {}
        self.failures: dict[str, int] = {}
        self.sums: dict[str, dict[str, dict[str, object]]] = {}

    def state(self, job: str) -> str:
        """Return ``done``, ``failed``, ``running`` or ``waiting``."""
        if (OUT / job / "DONE").exists():
            return "done"
        if job in self.running:
            return "running"
        return "failed" if self.failures.get(job, 0) >= 2 else "waiting"

    def reap(self) -> None:
        """Note the jobs that ended, and stop one that is past its limit."""
        for job, (process, begun) in list(self.running.items()):
            if process.poll() is None:
                if time.time() - begun > JOB_LIMIT_S:
                    say(f"{job}: past four hours, stopped")
                    process.kill()
                continue
            del self.running[job]
            if (OUT / job / "DONE").exists():
                self.sums[job] = checksums(job)
                say(f"{job}: done")
            else:
                self.failures[job] = self.failures.get(job, 0) + 1
                tail = (OUT / job / "log.txt").read_text()[-3000:]
                (OUT / job / "error.txt").write_text(tail)
                say(f"{job}: ended with {process.returncode}, failure {self.failures[job]}")

    def launch(self, jobs: list[dict[str, object]], slots: int) -> None:
        """Start waiting jobs in order while a slot is free; a job waits for those it needs."""
        alone = {str(job["id"]) for job in jobs if job.get("alone")}
        for job in jobs:
            if len(self.running) >= slots or alone & set(self.running):
                return
            name = str(job["id"])
            needs = [str(n) for n in job.get("needs", [])]  # type: ignore[attr-defined]
            if self.state(name) != "waiting" or any(self.state(n) != "done" for n in needs):
                continue
            if job.get("alone") and self.running:
                return
            folder = OUT / name
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "job.json").write_text(json.dumps(job))
            handle = (folder / "log.txt").open("ab")
            command = [sys.executable, "-u", str(HERE / "md.py"), str(folder / "job.json")]
            self.running[name] = (
                subprocess.Popen(command, stdout=handle, stderr=subprocess.STDOUT),
                time.time(),
            )
            say(f"{name}: started")
            if job.get("alone"):
                return


def progress(job: str) -> object:
    """Return a running job's last whole nanosecond and its last line of output."""
    try:
        done = json.loads((OUT / job / "progress.json").read_text())["done_ns"]
    except (OSError, ValueError, KeyError):
        done = None
    try:
        line = (OUT / job / "log.txt").read_text().strip().splitlines()[-1][-200:]
    except (OSError, IndexError):
        line = ""
    return {"done_ns": done, "last": line}


def main() -> None:
    """Hold the runtime for as long as there is planned work on it."""
    born = float(sys.argv[1]) if len(sys.argv) > 1 else time.time()
    OUT.mkdir(exist_ok=True)
    (HERE / "in").mkdir(exist_ok=True)
    beat = HERE / "heartbeat.json"
    if not beat.exists():
        beat.write_text("{}")
    queue = Queue()
    ended = None
    (HERE / "supervisor.pid").write_text(str(os.getpid()))
    say(f"supervisor {os.getpid()} started")
    if read("config.json", {}).get("mps"):  # type: ignore[attr-defined]
        subprocess.run(["nvidia-cuda-mps-control", "-d"], check=False)
    while True:
        config: dict[str, float] = read("config.json", {})  # type: ignore[assignment]
        listed: list[dict[str, object]] = read("queue.json", [])  # type: ignore[assignment]
        copied: list[str] = read("collected.json", [])  # type: ignore[assignment]
        queue.reap()
        queue.launch(listed, int(config.get("slots", 1)))
        states = {str(job["id"]): queue.state(str(job["id"])) for job in listed}
        for job, state in states.items():
            if state == "done" and job not in queue.sums:
                queue.sums[job] = checksums(job)
        waiting = [job for job, state in states.items() if state == "waiting"]
        quiet = time.time() - beat.stat().st_mtime
        over = not queue.running and not waiting
        stuck = not queue.running and bool(waiting)  # what is left waits for a job that failed
        ended = (ended or time.time()) if over or stuck else None
        if ended is None:
            (HERE / "ended.txt").unlink(missing_ok=True)
        else:  # what scripts/poll.py reads, so that the results are fetched while they exist
            (HERE / "ended.txt").write_text(f"{ended:.0f}\n")
        temporary = HERE / "status.tmp"
        temporary.write_text(
            json.dumps(
                {
                    "time": time.time(),
                    "age_s": time.time() - born,
                    "heartbeat_age_s": quiet,
                    "jobs": states,
                    "running": {j: progress(j) for j in queue.running if states.get(j) != "done"},
                    "files": queue.sums,
                }
            )
        )
        temporary.replace(HERE / "status.json")
        if ended is not None:
            held = [job for job, state in states.items() if state == "done" and job not in copied]
            if not held and not stuck and "failed" not in states.values():
                release("the queue has ended and its results are copied out")
            if time.time() - ended > config.get("grace_s", 1800):
                release("the queue has ended and nobody came for the results")
        if time.time() - born > config.get("wall_s", 6 * 3600):
            release("the fixed wall time is over")
        if quiet > config.get("heartbeat_s", 7200):
            release(f"no heartbeat for {quiet:.0f} s")
        time.sleep(POLL_S)


if __name__ == "__main__":
    main()
