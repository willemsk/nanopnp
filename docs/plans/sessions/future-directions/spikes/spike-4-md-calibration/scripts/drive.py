"""Drives the Colab runtimes of Spike 4: starts them, feeds them, copies results, logs hours.

``drive.py reap``                      delete the ``nanopnp-s4-`` runtimes the state does not claim
``drive.py start NAME SPEC JOB...``    create a runtime and start its supervisor on the jobs
``drive.py queue NAME JOB...``         add jobs to a runtime's queue
``drive.py poll``                      copy what is finished, send the heartbeat, log the hours
``drive.py keep ROUNDS``               poll every 18 minutes until the work is done or lost
``drive.py stop NAME``                 delete a runtime
``drive.py code NAME``                 send the runtime's own scripts again
``drive.py run NAME``                  run the Python on standard input there, in its own session

``state.json`` holds everything a restarted session needs and no secret. Checkpoints are kept
outside the repository, in ``~/.cache/nanopnp-s4/kept``.
"""

from __future__ import annotations

import contextlib
import csv
import fcntl
import hashlib
import json
import subprocess
import sys
import time
import urllib.parse
import uuid
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import colab
from plan import JOBS

FOLDER = Path(__file__).resolve().parents[1]
STATE = FOLDER / "state.json"
RESULTS = FOLDER / "results"
KEPT = colab.SECRETS / "kept"
REMOTE = "content/s4"
# The brief's weights: an hour on the L4 counts as 1.5 and a minute on the A100 as five. It gives
# none for the G4, which is counted as the A100.
WEIGHT = {"T4": 1.0, "L4": 1.5, "G4": 5.0, "A100": 5.0}
# Compute units an hour, which Google does not publish. T4: the brief's figure. L4: Colab's own
# estimate on the author's page while the first production runtime ran, 23 December 2026, 09:12 UTC.
# The A100 of 40 GB: a user's report of November 2026 (github.com/googlecolab/colabtools, issue
# 6194). G4: the title of issue 6379.
UNITS = {"T4": 1.2, "L4": 2.73, "G4": 11.2, "A100": 7.0}
BUDGET_H = 110.0
BUDGET_UNITS = 240.0  # the author, ruling 4; the brief gave 110 T4-hours, 132 units
EVERY_S = 18 * 60.0
FILES = {
    "md.py": FOLDER / "runtime" / "md.py",
    "supervisor.py": FOLDER / "runtime" / "supervisor.py",
    "madrid-transport-tip4p2005.xml": FOLDER / "forcefields" / "madrid-transport-tip4p2005.xml",
}


def load() -> dict[str, Any]:
    """Return the state, empty at the first call."""
    if STATE.exists():
        return dict(json.loads(STATE.read_text()))
    return {"runtimes": {}, "closed": [], "jobs": {}}


def save(state: dict[str, Any]) -> None:
    """Write the state and the table of hours."""
    STATE.write_text(json.dumps(state, indent=1) + "\n")
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "gpu-hours.csv").open("w", newline="") as handle:
        table = csv.writer(handle, lineterminator="\n")
        table.writerow(
            [
                "runtime",
                "accelerator",
                "created_utc",
                "until_utc",
                "hours",
                "t4_hours",
                "units",
                "ended",
            ]
        )
        total = units = 0.0
        for row in [*state["closed"], *(r | {"name": n} for n, r in state["runtimes"].items())]:
            until = row.get("deleted", time.time())
            hours = (until - row["created"]) / 3600
            total += hours * WEIGHT[row["accelerator"]]
            units += hours * UNITS[row["accelerator"]]
            table.writerow(
                [
                    row["name"],
                    row["accelerator"],
                    stamp(row["created"]),
                    stamp(until),
                    f"{hours:.3f}",
                    f"{hours * WEIGHT[row['accelerator']]:.3f}",
                    f"{hours * UNITS[row['accelerator']]:.3f}",
                    row.get("how", "running"),
                ]
            )
        table.writerow(["total", "", "", "", "", f"{total:.3f}", f"{units:.3f}", ""])
    state["t4_hours"], state["units"] = round(total, 3), round(units, 3)
    STATE.write_text(json.dumps(state, indent=1) + "\n")


@contextlib.contextmanager
def lock() -> Iterator[None]:
    """Let one command at a time read and write the state."""
    with (KEPT / "state.lock").open("w") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def stamp(moment: float) -> str:
    """Return a time as UTC text to the second."""
    return datetime.fromtimestamp(moment, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def push(runtime: str, name: str, data: bytes) -> None:
    """Write bytes to ``name`` under the runtime's folder of the spike."""
    local = KEPT / f"upload-{uuid.uuid4()}"
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_bytes(data)
    try:
        colab.upload(runtime, local, f"{REMOTE}/{name}")
    finally:
        local.unlink()


def make_folder(runtime: str, name: str) -> None:
    """Make one folder on the runtime; an existing one is left alone."""
    url, headers = colab.proxy(runtime)
    target = f"{url.rstrip('/')}/api/contents/{urllib.parse.quote(name)}"
    body = json.dumps({"type": "directory"}).encode()
    colab.send(target, "PUT", body, headers | {"content-type": "application/json"})


def listing(runtime: str, name: str) -> list[str]:
    """Return the names in a folder of the runtime; none where it is missing."""
    url, headers = colab.proxy(runtime)
    target = f"{url.rstrip('/')}/api/contents/{urllib.parse.quote(f'{REMOTE}/{name}')}"
    try:
        found = json.loads(colab.send(target, headers=headers))
    except colab.ColabError:
        return []
    return [item["name"] for item in found.get("content") or []]


def inputs(runtime: str, jobs: list[str], state: dict[str, Any]) -> None:
    """Bring the equilibrated boxes and the checkpoints that the jobs read from elsewhere."""
    sent = state["runtimes"][runtime].setdefault("sent", [])
    for job in jobs:
        spec = JOBS[job]
        for need in spec.get("needs", []):
            local = RESULTS / "equil" / f"{need}.npz"
            if need in sent or state["jobs"].get(need, {}).get("runtime") == runtime:
                continue
            if need.startswith("equil-"):
                if not local.exists():
                    raise FileNotFoundError(f"{job} needs {need}, which is not done")
                push(runtime, f"in/{need}.npz", local.read_bytes())
            else:
                make_folder(runtime, f"{REMOTE}/in/{need}")
                for part in sorted((KEPT / need).iterdir()):
                    push(runtime, f"in/{need}/{part.name}", part.read_bytes())
            sent.append(need)
        saved = KEPT / job
        if saved.exists() and f"{job}*" not in sent and state["jobs"].get(job, {}).get("lost"):
            make_folder(runtime, f"{REMOTE}/out/{job}")
            for part in sorted(saved.iterdir()):
                push(runtime, f"out/{job}/{part.name}", part.read_bytes())
            sent.append(f"{job}*")


def specs(runtime: str, state: dict[str, Any]) -> bytes:
    """Return the runtime's queue: what is still to do on it, with needs it can see for itself."""
    held = state["runtimes"][runtime]
    here = set(held["queue"])
    return json.dumps(
        [
            JOBS[job] | {"needs": [n for n in JOBS[job].get("needs", []) if n in here]}
            for job in held["queue"]
        ]
    ).encode()


def start(name: str, options: str, jobs: list[str]) -> None:
    """Create a runtime and start its supervisor in the kernel's own execution."""
    chosen = dict(item.split("=") for item in options.split(","))
    accelerator = chosen.pop("gpu", "T4")
    state = load()
    short = colab.PREFIX + name
    if len(state["runtimes"]) >= 2:
        raise SystemExit("two runtimes are up already")
    request = str(uuid.uuid4())
    state["runtimes"][short] = {
        "accelerator": accelerator,
        "created": time.time(),
        "request": request,
        "queue": [],
        "options": chosen,
    }
    save(state)
    try:
        made = colab.create(name, accelerator, request)
    except colab.ColabError as error:
        refusals = ("FAILED_PRECONDITION", "Precondition check failed", "RESOURCE_EXHAUSTED")
        if any(text in str(error) for text in refusals):
            del state["runtimes"][short]
            save(state)
        raise SystemExit(f"not created: {error}") from None
    held = state["runtimes"][short]
    print(short, made.get("version"), made.get("runtimeSpec"))
    make_folder(short, REMOTE)
    for part in ("in", "out"):
        make_folder(short, f"{REMOTE}/{part}")
    for remote, local in FILES.items():
        push(short, remote, local.read_bytes())
    config = {key: float(value) for key, value in chosen.items()}
    push(short, "config.json", json.dumps(config).encode())
    push(short, "heartbeat.json", json.dumps({"time": time.time()}).encode())
    held["queue"] = jobs
    for job in jobs:
        state["jobs"].setdefault(job, {}).update(state="queued", runtime=short)
    inputs(short, jobs, state)
    push(short, "queue.json", specs(short, state))
    session = colab.session(short)
    held["session"], held["execution"] = session, str(uuid.uuid4())
    held["code"] = LAUNCH.format(born=held["created"], gpu=accelerator)
    if "detach" not in chosen:
        held["code"] += WAIT
    save(state)
    hold(short)
    print(f"started {short} with {len(jobs)} jobs")


# The supervisor has a process session of its own, so that an interrupt of the kernel does not reach
# it; the kernel then waits for it, so that the runtime counts as busy for as long as it works. The
# option ``detach=1`` leaves the waiting out: the kernel is idle, and the work runs apart from it.
LAUNCH = """
import os, subprocess, sys, time
os.environ["S4_GPU"] = "{gpu}"
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "openmm[cuda12]==8.6.1"], check=True)
subprocess.Popen(
    [sys.executable, "-u", "/content/s4/supervisor.py", "{born}"],
    stdin=subprocess.DEVNULL,
    stdout=open("/content/s4/supervisor.out", "ab"),
    stderr=subprocess.STDOUT,
    start_new_session=True,
)
time.sleep(5)
"""
WAIT = """
import os, time
while os.path.exists("/proc/" + open("/content/s4/supervisor.pid").read().strip()):
    time.sleep(5)
"""


def hold(runtime: str) -> None:
    """Send the one call that starts the work; it is cut off after ten minutes and runs on."""
    handle = (KEPT / f"{runtime}.hold.log").open("ab")
    subprocess.Popen(
        [sys.executable, __file__, "hold", runtime],
        stdout=handle,
        stderr=handle,
        start_new_session=True,
    )


def kernel_state(runtime: str, held: dict[str, Any]) -> str:
    """Return whether the kernel that waits for the supervisor is busy or idle."""
    url, headers = colab.proxy(runtime)
    found = json.loads(colab.send(f"{url.rstrip('/')}/api/sessions", headers=headers))
    name = held["session"].rsplit("/", 1)[-1]
    states = [s["kernel"]["execution_state"] for s in found if s["name"] == name]
    return str(states[0]) if states else "missing"


def nudge(runtime: str, held: dict[str, Any], done_ns: object) -> None:
    """Run one trivial line in the runtime's kernel, and keep the time and the answer."""
    begun = time.time()
    before = held.get("called", held["created"])
    try:
        answer = colab.execute(held["session"], "import time; print(int(time.time()))", timeout=200)
        said = str(answer.get("stdout") or answer.get("outputs") or answer).strip()[:120]
        held["called"] = time.time()
    except (colab.ColabError, OSError) as error:
        said = "failed: " + str(error)[:120]
    path = RESULTS / "keepalive.csv"
    fresh = not path.exists()
    with path.open("a", newline="") as handle:
        table = csv.writer(handle, lineterminator="\n")
        if fresh:
            table.writerow(
                ["utc", "runtime", "up_min", "since_last_call_min", "took_s", "done_ns", "answer"]
            )
        table.writerow(
            [
                stamp(begun),
                runtime,
                f"{(begun - held['created']) / 60:.1f}",
                f"{(begun - before) / 60:.1f}",
                f"{time.time() - begun:.1f}",
                "" if done_ns is None else done_ns,
                said.replace("\n", " "),
            ]
        )
    print(f"  kernel call: {said}")


def keep(rounds: int) -> None:
    """Poll every ``EVERY_S`` until the work is done, no runtime is left or the rounds are over."""
    for _ in range(rounds):
        up = load()["runtimes"].values()
        if not up:
            print("no runtime is up")
            return
        due = min(held.get("polled", held["created"]) for held in up) + EVERY_S
        while time.time() < due:
            (KEPT / "keep.alive").write_text(stamp(time.time()) + "\n")  # shows when it was cut off
            time.sleep(min(5.0, max(0.1, due - time.time())))
        print(f"{stamp(time.time())} poll, {time.time() - due:.0f} s after it was due", flush=True)
        for attempt in range(4):
            try:
                with lock():
                    poll()
                break
            except (colab.ColabError, OSError) as error:
                print(f"poll failed, attempt {attempt + 1}: {str(error)[:300]}", flush=True)
                time.sleep(30)
        else:
            raise SystemExit("!! four polls in a row failed")
        sys.stdout.flush()
        state = load()
        left = [job for held in state["runtimes"].values() for job in held["queue"]]
        if state["runtimes"] and all(state["jobs"][job]["state"] == "done" for job in left):
            print("every job is done")
            return
    print("the rounds are over")


def queue(name: str, jobs: list[str]) -> None:
    """Add jobs to a runtime's queue, or replace nothing where they are there already."""
    state = load()
    short = colab.PREFIX + name
    held = state["runtimes"][short]
    fresh = [job for job in jobs if job not in held["queue"]]
    for job in fresh:
        state["jobs"].setdefault(job, {}).update(state="queued", runtime=short)
    inputs(short, fresh, state)
    held["queue"] += fresh
    push(short, "queue.json", specs(short, state))
    save(state)
    print(f"{short}: {len(held['queue'])} jobs in its queue")


def fetch(runtime: str, job: str, files: dict[str, dict[str, Any]]) -> None:
    """Copy a finished job's files and check each against its checksum on the runtime."""
    for remote, wanted in files.items():
        data = colab.download(runtime, f"/{REMOTE}/{remote}")
        if hashlib.sha256(data).hexdigest() != wanted["sha256"]:
            raise colab.ColabError(f"{remote} does not match its checksum")
        path = Path(remote)
        if path.parent.name == "safe":
            target = KEPT / job / path.name
        elif path.name == "equil.npz":
            target = RESULTS / "equil" / f"{job}.npz"
        elif path.name == "result.npz":
            target = RESULTS / "series" / f"{job}.npz"
        elif path.suffix == ".json" and path.name != "result.json":
            target = RESULTS / "jobs" / f"{job}.{path.name}"
        elif path.name == "result.json":
            target = RESULTS / "jobs" / f"{job}.json"
        else:
            target = RESULTS / "jobs" / f"{job}.{path.name}"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def mirror(runtime: str, job: str) -> None:
    """Keep a running job's last safe checkpoint and finished blocks, against the runtime's loss."""
    folder = KEPT / job
    folder.mkdir(parents=True, exist_ok=True)
    for name in listing(runtime, f"out/{job}/safe"):
        if not name.endswith(".tmp"):
            (folder / name).write_bytes(colab.download(runtime, f"/{REMOTE}/out/{job}/safe/{name}"))
    for name in listing(runtime, f"out/{job}"):
        wanted = name.startswith(("block-", "profile-", "stress-")) and name.endswith(".npz")
        if wanted and not (folder / name).exists():
            (folder / name).write_bytes(colab.download(runtime, f"/{REMOTE}/out/{job}/{name}"))


def close(state: dict[str, Any], runtime: str, how: str) -> None:
    """Move a runtime to the closed ones; its unfinished jobs are to be done elsewhere."""
    held = state["runtimes"].pop(runtime)
    for job in held["queue"]:
        if state["jobs"][job]["state"] != "done":
            state["jobs"][job].update(state="lost", runtime=None, lost=True)
    state["closed"].append(
        {
            "name": runtime,
            "accelerator": held["accelerator"],
            "created": held["created"],
            "deleted": time.time(),
            "how": how,
        }
    )


def poll() -> None:
    """Look at every runtime once: copy, check, tell it what is copied, log its hours."""
    state = load()
    alive = {item["name"].rsplit("/", 1)[-1] for item in colab.runtimes()}
    if set(state["runtimes"]) - alive:  # look twice before a runtime is called lost
        time.sleep(20)
        alive |= {item["name"].rsplit("/", 1)[-1] for item in colab.runtimes()}
    for stray in sorted(alive - set(state["runtimes"])):
        if stray.startswith(colab.PREFIX):
            print(f"!! {stray} is up and not claimed; run reap")
    for runtime in list(state["runtimes"]):
        if runtime not in alive:
            print(f"{runtime}: gone")
            close(state, runtime, "released itself or was reclaimed")
            continue
        try:
            status = json.loads(colab.download(runtime, f"/{REMOTE}/status.json"))
        except (colab.ColabError, OSError, ValueError) as error:
            print(f"{runtime}: no status yet: {str(error)[:200]}")
            continue
        look(state, runtime, status)
    save(state)
    print(f"{state['units']:.2f} compute units of {BUDGET_UNITS:.0f}, by the rates assumed")


def look(state: dict[str, Any], runtime: str, status: dict[str, Any]) -> None:
    """Copy one runtime's finished jobs and keep its running ones' checkpoints."""
    held = state["runtimes"][runtime]
    copied = held.setdefault("copied", [])
    for job, files in status["files"].items():
        if job not in copied:
            fetch(runtime, job, files)
            copied.append(job)
            state["jobs"][job].update(state="done")
            state["jobs"][job].pop("lost", None)
    if "silent" not in held["options"]:  # the watchdog's own test sends no heartbeat
        push(runtime, "heartbeat.json", json.dumps({"time": time.time()}).encode())
    for job, seen in status["running"].items():
        if job in copied:  # it ended as the status was written
            continue
        state["jobs"][job].update(state="running", done_ns=seen["done_ns"])
        mirror(runtime, job)
        print(f"  {job}: {seen['done_ns']} ns; {seen['last'][-110:]}")
    for job, how in status["jobs"].items():
        if how == "failed":
            state["jobs"][job].update(state="failed")
            print(f"!! {job} failed")
    held["polled"] = time.time()
    if "detach" in held["options"] and "silent" not in held["options"]:
        nudge(runtime, held, next((s["done_ns"] for s in status["running"].values()), None))
    count = {kind: list(status["jobs"].values()).count(kind) for kind in ("done", "waiting")}
    kernel = kernel_state(runtime, held)
    if kernel != "busy" and "detach" not in held["options"]:  # interrupted: make it wait again
        held["code"], held["execution"] = WAIT, str(uuid.uuid4())
        STATE.write_text(json.dumps(state, indent=1) + "\n")
        hold(runtime)
    age = time.time() - status["time"]
    up = status["age_s"] / 3600
    print(f"{runtime}: kernel {kernel}, {count}, up {up:.2f} h, status {age:.0f} s old")
    save(state)  # the runtime may release itself as soon as it knows what is copied
    push(runtime, "collected.json", json.dumps(copied).encode())


def stop(name: str) -> None:
    """Delete a runtime of the spike and see that it is gone."""
    state = load()
    short = colab.PREFIX + name
    for attempt in range(5):
        try:
            colab.delete(short)
        except colab.ColabError as error:
            if " 404 " not in str(error):
                print(f"deletion failed, attempt {attempt + 1}: {error}")
        time.sleep(5)
        if short not in {item["name"].rsplit("/", 1)[-1] for item in colab.runtimes()}:
            if short in state["runtimes"]:
                close(state, short, "deleted by the session")
            save(state)
            print(f"{short} is gone; {state['t4_hours']:.2f} T4-hours")
            return
    raise SystemExit(f"!! {short} could not be deleted: report it to the parent session at once")


def reap() -> None:
    """Delete every runtime of the spike that the state does not claim."""
    claimed = set(load()["runtimes"])
    for item in colab.runtimes():
        short = item["name"].rsplit("/", 1)[-1]
        if short.startswith(colab.PREFIX) and short not in claimed:
            print(f"{short} is not claimed: deleting it")
            stop(short.removeprefix(colab.PREFIX))
    print("claimed:", sorted(claimed))


def main() -> None:
    """Run one command."""
    KEPT.mkdir(parents=True, exist_ok=True)
    command, rest = sys.argv[1], sys.argv[2:]
    if command in ("start", "queue", "poll", "stop", "reap"):
        with lock():
            if command == "start":
                start(rest[0], rest[1], rest[2:])
            elif command == "queue":
                queue(rest[0], rest[1:])
            elif command == "poll":
                poll()
            elif command == "stop":
                stop(rest[0])
            else:
                reap()
    elif command == "keep":
        keep(int(rest[0]))
    elif command == "run":
        session = colab.session(colab.PREFIX + rest[0])
        try:
            answer = colab.execute(session, sys.stdin.read())
        finally:
            colab.tool("delete_session", {"name": session})
        for part in ("stdout", "stderr", "result", "executionError"):
            if answer.get(part):
                print(f"[{part}] {answer[part]}")
    elif command == "code":
        for remote, local in FILES.items():
            push(colab.PREFIX + rest[0], remote, local.read_bytes())
    elif command == "hold":
        held = load()["runtimes"][rest[0]]
        try:
            print(colab.execute(held["session"], held["code"], held["execution"]), flush=True)
        except (colab.ColabError, OSError) as error:
            print(stamp(time.time()), str(error)[:500], flush=True)
    else:
        raise SystemExit(f"unknown command {command}")


if __name__ == "__main__":
    main()
