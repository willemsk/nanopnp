"""What has to hold before the trial: a paid request, and a solve that Claude Code asks for."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

from pydantic import SecretStr

from nanopnp.agent.chat.formats import FORMATS, written
from nanopnp.agent.chat.offered import forms
from nanopnp.agent.chat.sending import Line, post
from nanopnp.agent.chat.service import set_service
from nanopnp.agent.chat.words import INSTRUCTIONS
from nanopnp_dev.assistant_trial.judge import Task
from nanopnp_dev.assistant_trial.page import ADDRESS, MODEL
from nanopnp_dev.assistant_trial.server import log_lines, on_server, protocol_of

__all__ = ["by_program", "paid"]


def paid(root: Path, key: SecretStr, clean: Callable[[str], str]) -> tuple[bool, str]:
    """Send one request as the page's first one is, and return whether it was answered, and how."""
    format = FORMATS["anthropic"]
    words = format.words("Answer with the one word: ready.")
    body = written(format.body(MODEL, INSTRUCTIONS, forms(), (words,)))
    service = set_service(root, address=ADDRESS, format="anthropic", model=MODEL)
    reply = post(service.endpoint, body, key, Line(), headers=format.headers)
    held = json.loads(reply.body)
    if reply.status != 200:
        said = held.get("error", held)
        return False, clean(f"status {reply.status}: {json.dumps(said, ensure_ascii=False)}")
    return True, f"status 200, model {held.get('model')}, usage {json.dumps(held.get('usage'))}"


def by_program(task: Task, root: Path, folder: Path, out: Path) -> list[str]:
    """Have the program run a solve under a yes, and return what the trial needs to know of it."""
    held = on_server(task, root, folder, model=MODEL, raw=out / "probe-stream.jsonl", more=True)
    asked = log_lines(folder / "hook.jsonl", "Elicitation")
    return [
        f"model: {held.model}",
        f"the hook answered {len(asked)} questions: {[line['words'][:300] for line in asked]}",
        f"questions that never reached the user: {held.lost}",
        f"protocol: {protocol_of([held])}",
        f"solves on the budget: {held.spent}, runs added: {held.runs_added}",
        f"turns answered: {sum(bool(turn) for turn in held.turns)} of {len(held.turns)}",
        f"instruction files loaded: {held.instructions}",
        f"broken: {held.broken}, ended early: {held.ended}",
        *(f"call {each}" for each in held.calls),
        *("said: " + "".join(part.text for part in turn).strip() for turn in held.turns),
    ]
