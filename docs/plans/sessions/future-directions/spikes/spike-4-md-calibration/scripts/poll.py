"""Holds Spike 4's Colab runtimes: runs one line in the kernel of each, and says how it went.

Run it as ``python3 scripts/poll.py``. It needs the standard library and the environment variable
``NANOPNP_COLAB_ADC``, and nothing else of this repository. It calls Google alone, starts and
deletes no runtime, and prints and writes no token.

The line it runs touches the watchdog's heartbeat file on the runtime and answers ``held``, or
``ended`` once the queue there has nothing left to run.

It adds one row for each runtime to ``~/.cache/nanopnp-s4-poller/polls.csv``, keeps each runtime's
last answer in ``last.json`` beside it, prints one line, and exits with

- 0: every runtime answered, or none is up;
- 2: a runtime, or Google's API, did not answer;
- 3: a runtime of the last poll is gone, and its queue had not ended;
- 4: a queue has ended since the last poll, and its results wait to be copied out.

Where several hold, the exit code is the first of 3, 2 and 4.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

BASE = "https://colaboratory.googleapis.com"
PROJECT = "nanopnp-colab"
PREFIX = "nanopnp-s4-"
FOLDER = Path.home() / ".cache" / "nanopnp-s4-poller"
LINE = (
    'import pathlib; s4 = pathlib.Path("/content/s4"); '
    's4.is_dir() and (s4 / "heartbeat.json").touch(); '
    'print("ended" if (s4 / "ended.txt").exists() else "held")'
)
_SECRET = re.compile(r"eyJ[\w\-.]{8,}|(?:ya29\.|1//|GOCSPX-)[\w\-./]+")


class PollError(RuntimeError):
    """Google's API or a runtime did not answer; the text holds no token."""


def clean(text: str) -> str:
    """Return one short line of ``text`` with anything like a token replaced."""
    return " ".join(_SECRET.sub("<redacted>", text).split())[:160]


def send(url: str, body: bytes | None, headers: dict[str, str], timeout: float) -> str:
    """Send one request and return the reply's text."""
    request = urllib.request.Request(url, data=body, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            return str(reply.read().decode())
    except urllib.error.HTTPError as error:
        raise PollError(clean(f"{error.code} {error.read().decode(errors='replace')}")) from None
    except (OSError, ValueError) as error:
        raise PollError(clean(f"{type(error).__name__} {error}")) from None


def sign_in() -> dict[str, str]:
    """Exchange the environment's credential for the headers of a call; keep neither on disk."""
    try:
        held = json.loads(os.environ["NANOPNP_COLAB_ADC"])
        form = {key: held[key] for key in ("client_id", "client_secret", "refresh_token")}
    except (KeyError, ValueError, TypeError):
        raise PollError("NANOPNP_COLAB_ADC is missing or is not the credential") from None
    form["grant_type"] = "refresh_token"
    body = urllib.parse.urlencode(form).encode()
    answer = json.loads(send("https://oauth2.googleapis.com/token", body, {}, 60))
    return {"Authorization": f"Bearer {answer['access_token']}", "x-goog-user-project": PROJECT}


def listed(headers: dict[str, str]) -> set[str]:
    """Return the names of the spike's runtimes that the API lists."""
    names: set[str] = set()
    page = ""
    while True:
        query = "?" + urllib.parse.urlencode({"pageToken": page}) if page else ""
        answer = json.loads(send(f"{BASE}/v1beta/runtimes{query}", None, headers, 60) or "{}")
        names |= {item["name"].rsplit("/", 1)[-1] for item in answer.get("runtimes", [])}
        page = answer.get("nextPageToken", "")
        if not page:
            return {name for name in names if name.startswith(PREFIX)}


def call(headers: dict[str, str], runtime: str, execution: str) -> str:
    """Run the line in the runtime's own session for polls, and return what it printed."""
    arguments = {
        "session": f"runtimes/{runtime}/sessions/{PREFIX}poll",
        "code": LINE,
        "executionId": execution,
    }
    payload: dict[str, Any] = {
        "jsonrpc": "2.0",
        "id": execution,
        "method": "tools/call",
        "params": {"name": "execute_code", "arguments": arguments},
    }
    kinds = {"content-type": "application/json", "accept": "application/json, text/event-stream"}
    text = send(f"{BASE}/mcp", json.dumps(payload).encode(), headers | kinds, 120)
    if not text.lstrip().startswith("{"):
        text = [line[5:] for line in text.splitlines() if line.startswith("data:")][-1]
    answer = json.loads(text)
    result = answer.get("result", {})
    if "error" in answer or result.get("isError"):
        raise PollError(clean(json.dumps(answer.get("error") or result.get("content"))))
    found = result.get("structuredContent", {})
    if found.get("executionError"):
        raise PollError(clean("the line failed: " + json.dumps(found["executionError"])))
    return clean(str(found.get("stdout", "")))


def ask(headers: dict[str, str], runtime: str) -> tuple[str, bool]:
    """Return a runtime's answer and whether it gave one; try three times."""
    execution = str(uuid.uuid4())
    said = ""
    for attempt in range(3):
        try:
            return call(headers, runtime, execution), True
        except (PollError, IndexError, ValueError) as error:
            said = clean(str(error))
        if attempt < 2:
            time.sleep(15)
    return said, False


def note(rows: list[list[str]]) -> None:
    """Add rows to the table of polls."""
    path = FOLDER / "polls.csv"
    fresh = not path.exists()
    with path.open("a", newline="") as handle:
        table = csv.writer(handle, lineterminator="\n")
        if fresh:
            table.writerow(["utc", "runtime", "answered", "seconds", "answer"])
        table.writerows(rows)


def main() -> int:
    """Poll once and return the exit code."""
    FOLDER.mkdir(mode=0o700, parents=True, exist_ok=True)
    kept = FOLDER / "last.json"
    try:
        last: dict[str, str] = json.loads(kept.read_text())
    except (OSError, ValueError):
        last = {}
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for attempt in range(3):
        try:
            headers = sign_in()
            names = listed(headers)
            if set(last) - names:  # look twice before a runtime is called gone
                time.sleep(20)
                names |= listed(headers)
            break
        except (PollError, KeyError, ValueError) as error:
            said = clean(str(error))
            if attempt < 2:
                time.sleep(15)
    else:
        note([[now, "", "no", "", said]])
        print(f"{now} FAILED: Google's API did not answer: {said}")
        return 2

    codes, words, rows, answers = set(), [], [], {}
    for runtime in sorted(names):
        begun = time.monotonic()
        said, answered = ask(headers, runtime)
        took = f"{time.monotonic() - begun:.1f}"
        rows.append([now, runtime, "yes" if answered else "no", took, said])
        answers[runtime] = said if answered else last.get(runtime, "")
        if not answered:
            codes.add(2)
            words.append(f"{runtime} DID NOT ANSWER ({said})")
        elif said == "ended" and last.get(runtime) != "ended":
            codes.add(4)
            words.append(f"{runtime} HAS ENDED ITS QUEUE, results wait")
        else:
            words.append(f"{runtime} {said} in {took} s")
    for runtime in sorted(set(last) - names):
        if last[runtime] == "ended":
            rows.append([now, runtime, "no", "", "gone, after its queue had ended"])
            words.append(f"{runtime} is gone, after its queue had ended")
        else:
            rows.append([now, runtime, "no", "", "gone"])
            codes.add(3)
            words.append(f"{runtime} IS GONE")
    if not rows:
        rows.append([now, "", "", "", "no runtime is up"])
        words.append("no runtime is up")
    note(rows)
    kept.write_text(json.dumps(answers))
    print(f"{now} " + "; ".join(words))
    return next((code for code in (3, 2, 4) if code in codes), 0)


if __name__ == "__main__":
    sys.exit(main())
