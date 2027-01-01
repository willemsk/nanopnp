"""Which actions the assistant in the page is offered, and their words (VER-150, VER-153)."""

from __future__ import annotations

import json
import re

from nanopnp.agent.actions import ACTIONS
from nanopnp.agent.chat.named import NAMES, done, named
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
    salt = {"path": "electrolyte.concentration_M", "unit": "molar", "value": 0.3}
    others = [{"path": path, "unit": "", "value": 5.0} for path in ("a", "b")]
    rows = [{"name": name, "left": 2e-8, "right": 3e-8} for name in ("bias_V", "conductance_S")]
    errors = [{"line": line, "quantity": "current_A", "value": 1e-12} for line in ([0, 2, 4], [1])]
    had = {
        "a3": Had("read_run", {"run": "runs/a/b", "record": {"quantities": {"current_A": 1e-9}}}),
        "a4": Had("read_item", {"item": "study/a", "values": [*others, salt]}),
        "a5": Had("compare_runs", {"left": "runs/a/b", "right": "runs/a/c", "quantities": rows}),
        "a6": Had("read_sweep", {"sweep": "sweeps/a", "dataset": {"mesh_error": errors}}),
    }
    parts = [
        part
        for reference in re.findall(r"\[\[[^\]]+\]\]", INSTRUCTIONS)
        for part in checked(reference, had, (), lambda *_: None)
    ]
    assert [(part.kind, part.value, part.unit) for part in parts] == [
        ("linked", 1e-9, "ampere"),
        ("linked", 0.3, "molar"),
        ("linked", 2e-8, "siemens"),
        # The entry by its place, of which the instructions say that it does not work.
        ("marked", None, None),
        ("linked", 1e-12, "ampere"),
    ]


def test_ver153_k_each_offered_action_has_its_plain_name_and_its_words_and_no_other_has() -> None:
    assert list(NAMES) == list(OFFERED)
    assert len({each.name for each in NAMES.values()}) == len(NAMES)
    for action, each in NAMES.items():
        for text in (each.name, done(action), done(action, ("study/a",))):
            assert text[:1].isupper() and "_" not in text and "{" not in text, action
            assert not text.endswith(".")
    # One that the page lacks, and one that the model made up, keep the name that the model gave.
    for action in ("export_figure", "make_{coffee}"):
        assert (named(action), done(action, ("study/a",))) == (action, action)


def test_ver153_k_a_run_is_named_by_its_study_and_two_of_one_study_by_their_folders_too() -> None:
    first, second, other = "runs/tube/0a1b", "runs/tube/2c3d", "runs/tube-iv/4e5f"
    assert done("read_run", (first,)) == "Read the run of tube"
    assert done("compare_runs", (first, other)) == "Compared the runs of tube and tube-iv"
    assert done("compare_runs", (first, second)) == "Compared the runs 0a1b and 2c3d of tube"
    assert done("read_sweep", ("sweeps/tube-iv",)) == "Read the sweep tube-iv"
    assert done("read_item", ("physics/tube",)) == "Read physics model tube"
    assert done("read_item", ("study/tube",)) == "Read study tube"


def test_ver153_k_a_change_that_no_card_tells_of_is_said_to_have_changed_nothing() -> None:
    assert done("set_layers", ("tube",)).endswith(" (no change)")
    # A withdrawn request has no card either, and is gone.
    assert done("cancel_solve") == "Withdrew a request"
