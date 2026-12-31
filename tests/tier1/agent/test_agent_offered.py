"""Which actions the assistant in the page is offered, and the words that it is given (VER-150)."""

from __future__ import annotations

import json
import re

from nanopnp.agent.actions import ACTIONS
from nanopnp.agent.chat.numbers import SOURCES, Had, checked
from nanopnp.agent.chat.offered import NOT_IN_PAGE, OFFERED, SUMMARIES, forms
from nanopnp.agent.chat.words import INSTRUCTIONS

SERVERS = (
    *("your program", "program's", "question", "server", "terminal", "nanopnp agent"),
    *("is final", "you started", "ask the user for a yes"),
)
"""Words that hold for an assistant at the server, and for none in the page."""


def _named(text: str) -> set[str]:
    # The actions that a text names.
    return set(re.findall(r"[a-z_]+", text)) & set(ACTIONS)


def test_ver150_b_a_new_action_is_offered_or_refused_with_a_reason_and_never_neither() -> None:
    assert len(set(OFFERED)) == len(OFFERED)
    assert set(OFFERED) | set(NOT_IN_PAGE) == set(ACTIONS)
    assert not set(OFFERED) & set(NOT_IN_PAGE)
    assert all(reason.endswith(".") for reason in NOT_IN_PAGE.values())
    assert set(SOURCES) <= set(OFFERED)
    assert all(ACTIONS[name].kind == "read" for name in SOURCES)


def test_ver150_b_no_form_sends_the_model_to_the_server_or_to_an_action_it_lacks() -> None:
    made = forms()
    assert [form.name for form in made] == list(OFFERED)
    for form in made:
        text = f"{form.description} {json.dumps(form.parameters)}"
        assert not _named(text) & set(NOT_IN_PAGE), form.name
        assert not [words for words in SERVERS if words in text.lower()], form.name
    # A summary of the page's own for an action whose server's words would pass is one too many.
    for name in SUMMARIES:
        stated = ACTIONS[name].summary
        assert _named(stated) & set(NOT_IN_PAGE) or any(
            words in stated.lower() for words in SERVERS
        ), name


def test_ver150_b_a_form_takes_what_the_action_takes_less_the_titles() -> None:
    for form in forms():
        schema = ACTIONS[form.name].arguments.model_json_schema()
        assert form.parameters.get("required", []) == schema.get("required", [])
        assert form.parameters["type"] == "object"
        assert form.parameters["additionalProperties"] is False
        assert set(form.parameters["properties"]) == set(schema["properties"])
        for name, held in form.parameters["properties"].items():
            stated = schema["properties"][name]
            for key in set(stated) - {"title", "description", "items"}:
                assert (key in held) == (key in stated), f"{form.name}: {name}"
            assert held.get("default") == stated.get("default")
        assert '"title":' not in json.dumps(form.parameters)


def test_ver150_b_the_instructions_name_offered_actions_alone_and_a_reference_that_works() -> None:
    assert _named(INSTRUCTIONS) <= set(OFFERED)
    assert set(SOURCES) <= _named(INSTRUCTIONS)
    (reference,) = re.findall(r"\[\[[^\]]+\]\]", INSTRUCTIONS)
    had = {
        "a3": Had("read_run", {"run": "runs/a/b", "record": {"quantities": {"current_A": 1e-9}}})
    }
    (part,) = checked(reference, had, (), lambda *_: None)
    assert (part.kind, part.value, part.unit) == ("linked", 1e-9, "ampere")
