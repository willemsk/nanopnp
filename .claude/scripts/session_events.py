"""List a past session's questions to the author and its helpers' hand-backs, one line each.

Reads a session's transcript, as ``usage.py`` finds it, and prints in time order:

    2026-12-26T21:05:46Z question Which model should plan the close? => Fable 5.2 at high
    2026-12-26T21:25:35Z hand-back ASK step: plan land: yes

- **Questions** are the main transcript's ``AskUserQuestion`` calls, one line for each question of a
  call, at the time of its answer. The answer is the option chosen, or the text the author typed,
  with any note added to it. A question with no answer gives the time of its call and "not
  answered".
- **Hand-backs** are the reports that reach the main transcript in an event of type "user": as an
  ``<agent-message``, or as the result of an ``Agent`` call, which for a call in the foreground can
  hold the report in ``toolUseResult`` alone. A report's hand-back is its first line that starts
  with ``HANDBACK`` and a kind, and its ``step:`` and ``land:`` lines. The "queue-operation" and
  "attachment" events that repeat a report are not read.

A line holds at most 300 characters of a question or an answer; ``--json`` prints the whole texts.
Where no transcript is found, the script says so and the exit status is 0.

Run it as ``uv run .claude/scripts/session_events.py [--transcript <jsonl> | --pages <jsonl> ...]
[--json]``. Without ``--transcript`` or ``--pages`` it reads the session's own transcript.
``--pages`` reads instead the transcripts of agents that paged other sessions with the session
service's ``list_events``, as ``usage.py --reading --pages`` does; where they give more than one
session, each line names its session after the time.
"""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import usage

KINDS = ("ASK", "WORKER", "REVIEW", "WAIT", "LANES", "RUN", "PUBLISH", "MARKS", "DONE", "BLOCKED")
HANDBACK = re.compile(rf"(?m)^[ \t]*HANDBACK ({'|'.join(KINDS)})\b")
HEADER = re.compile(r"(step|note|land):\s*(.*)")
# The harness indents a report's every line, so only its own closing tag stands at column zero.
MESSAGE = re.compile(r'(?ms)<agent-message from="([^"]*)">(.*?)(?:^</agent-message>|\Z)')
SHOWN = 300
SAME_REPORT_S = 60.0


def _answer(question: str, event: dict[str, Any], block: dict[str, Any]) -> str | None:
    result = event.get("toolUseResult")
    if isinstance(result, dict) and result.get("answers") is not None:
        answer = result["answers"].get(question)
        if not answer:
            return None
        answer = ", ".join(answer) if isinstance(answer, list) else str(answer)
        note = ((result.get("annotations") or {}).get(question) or {}).get("notes")
        return f"{answer} (note: {note})" if note else answer
    if block.get("is_error"):
        return None
    # A result with no answers field still gives each one in its text, as "question"="answer".
    found = re.search(
        re.escape(f'"{question}"="') + r'(.*?)"(?=\s*(?:selected preview:|user notes:|, "|\. |$))',
        usage._text(block.get("content")),
        re.DOTALL,
    )
    return found[1] if found else None


def _questions(events: list[dict[str, Any]]) -> Iterator[tuple[float, dict[str, Any]]]:
    calls: dict[str, tuple[float, list[dict[str, Any]]]] = {}
    results: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
    for event in events:
        for block in usage._blocks(event):
            if block.get("type") == "tool_use" and block.get("name") == "AskUserQuestion":
                # A call that the tool refused can hold its questions in another form.
                asked = (block.get("input") or {}).get("questions")
                asked = asked if isinstance(asked, list) else []
                calls[block["id"]] = (event["_t"], [q for q in asked if isinstance(q, dict)])
            elif block.get("type") == "tool_result" and block.get("tool_use_id") in calls:
                results[block["tool_use_id"]] = (event, block)
    for call, (called, asked) in calls.items():
        for question in asked:
            text = str(question.get("question", ""))
            answer = _answer(text, *results[call]) if call in results else None
            time = called if answer is None else results[call][0]["_t"]
            yield time, {"type": "question", "question": text, "answer": answer}


def _reports(event: dict[str, Any], agents: set[str]) -> Iterator[tuple[str, str]]:
    # The sender and text of each report that an event of type "user" carries.
    text = usage._text((event.get("message") or {}).get("content"))
    # A compaction's summary can quote a report that already has its own event.
    if not (event.get("isCompactSummary") or text.startswith(usage.CONTINUED)):
        for message in MESSAGE.finditer(text):
            yield message[1], message[2]
    result = event.get("toolUseResult")
    result = result if isinstance(result, dict) else {}
    for block in usage._blocks(event):
        # A page can hold a call's result without the call, which an earlier page has.
        agent = block.get("tool_use_id") in agents or "agentId" in result
        if block.get("type") == "tool_result" and agent:
            report = usage._text(block.get("content"))
            if not HANDBACK.search(report):
                # A call in the foreground can answer with a pointer to the report.
                report = str((result.get("handbackReport") or {}).get("text", ""))
            yield str(result.get("agentId", "")), report


def _handbacks(events: list[dict[str, Any]]) -> Iterator[tuple[float, dict[str, Any]]]:
    agents: set[str] = set()
    seen: dict[tuple[str, ...], float] = {}
    for event in events:
        for block in usage._blocks(event):
            if block.get("type") == "tool_use" and block.get("name") == "Agent":
                agents.add(block["id"])
        if event.get("type") != "user":
            continue
        for sender, report in _reports(event, agents):
            found = HANDBACK.search(report)
            if not found:
                continue
            lines = [line.strip() for line in report[found.start() :].split("\n") if line.strip()]
            # One report can come both as a message and as its call's result. Equal words later are
            # another hand-back, as a second WAIT after a red run is.
            key = (sender, *lines)
            if event["_t"] - seen.get(key, float("-inf")) < SAME_REPORT_S:
                continue
            seen[key] = event["_t"]
            given: dict[str, str] = {}
            for line in lines[1:]:
                header = HEADER.fullmatch(line)
                if not header:
                    break
                given[header[1]] = header[2]
            yield (
                event["_t"],
                {
                    "type": "hand-back",
                    "kind": found[1],
                    "step": given.get("step"),
                    "land": given.get("land"),
                },
            )


def listed(sessions: dict[str, list[dict[str, Any]]]) -> list[dict[str, Any]]:
    """Return the questions and hand-backs of each session's events, in time order."""
    found = [
        (time, session, item)
        for session, events in sessions.items()
        for time, item in (*_questions(events), *_handbacks(events))
    ]
    return [
        {
            "time": datetime.fromtimestamp(time, UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "session": session,
            **item,
        }
        for time, session, item in sorted(found, key=lambda entry: entry[0])
    ]


def _short(text: str) -> str:
    text = " ".join(text.split())
    return text if len(text) <= SHOWN else f"{text[:SHOWN]}…"


def _line(item: dict[str, Any], *, named: bool) -> str:
    head = f"{item['time']} {item['session']}" if named else item["time"]
    if item["type"] == "question":
        answer = "not answered" if item["answer"] is None else _short(item["answer"])
        return f"{head} question {_short(item['question'])} => {answer}"
    given = "".join(f" {key}: {_short(item[key])}" for key in ("step", "land") if item[key])
    return f"{head} hand-back {item['kind']}{given}"


def main() -> int:
    """Print the questions and hand-backs, or say that there is no transcript."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--transcript", type=Path, help="the transcript to read")
    source.add_argument(
        "--pages", type=Path, nargs="+", help="transcripts of agents that paged sessions"
    )
    parser.add_argument("--json", action="store_true", help="print the whole texts as JSON")
    args = parser.parse_args()
    given = args.pages or [args.transcript or usage._transcript()]
    found = [path for path in given if path is not None and path.is_file()]
    # A list from only some of the pages would miss events without saying so.
    if len(found) < len(given):
        print("Session events: no Claude Code transcript found.")
        return 0
    sessions = usage._paged(found) if args.pages else {found[0].stem: usage._events(found[0])}
    items = listed(sessions)
    if args.json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
    else:
        named = len(sessions) > 1
        print("\n".join(_line(item, named=named) for item in items) or "Session events: none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
