"""The plain name of each action that the page offers, and the words for a call once it is done."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import get_args

from nanopnp.agent.actions import ACTIONS
from nanopnp.api.project import ModelKind
from nanopnp.core.errors import listed

__all__ = ["NAMES", "Name", "done", "item_words", "named"]


@dataclass(frozen=True)
class Name:
    """What an action is called in the page.

    Parameters
    ----------
    name
        The action's plain name, such as *Read run*.
    done
        What a call did, with ``{}`` for the items that it named.
    alone
        The same for a call that named none.
    """

    name: str
    done: str
    alone: str


NAMES: Mapping[str, Name] = {
    "list_project": Name("Read project", "Read the project", "Read the project"),
    "read_item": Name("Read item", "Read {}", "Read an item"),
    "forecast_study": Name(
        "Forecast study",
        "Checked what a run of {} would compute",
        "Checked what a run would compute",
    ),
    "compare_runs": Name("Compare runs", "Compared {}", "Compared two runs"),
    "read_run": Name("Read run", "Read {}", "Read a run"),
    "read_sweep": Name("Read sweep", "Read {}", "Read a sweep"),
    "read_schema": Name(
        "Read limits", "Looked up the allowed values", "Looked up the allowed values"
    ),
    "read_model_use": Name(
        "Read model use", "Checked where {} is used", "Checked where a model is used"
    ),
    "read_results": Name("Read results", "Read the results of Analysis", "Read the results"),
    "read_solves": Name(
        "Read solves",
        "Checked the status of the solves",
        "Checked the budget and the status of the solves",
    ),
    "set_value": Name("Set value", "Set a value of {}", "Set a value"),
    "reset_value": Name("Reset value", "Reset a value of {}", "Reset a value"),
    "new_study": Name("New study", "Created study {}", "Created a study"),
    "clone_study": Name("Duplicate study", "Duplicated {}", "Duplicated a study"),
    "new_model": Name("New model", "Created {}", "Created a model"),
    "fork_model": Name("Make linked copy", "Made the linked copy {}", "Made a linked copy"),
    "fork_model_for_study": Name(
        "Make linked copy for study", "Made a linked copy of {}", "Made a linked copy for a study"
    ),
    "derive_model": Name("Copy model", "Created the copy {}", "Copied a model"),
    "choose_physics": Name(
        "Choose physics", "Set the equations of physics model {}", "Set the equations"
    ),
    "set_model_values": Name("Set model values", "Set values of {}", "Set values of a model"),
    "pair_model": Name(
        "Pair model", "Paired continuum model {} with a molecular model", "Paired two models"
    ),
    "set_layers": Name(
        "Set layers", "Set the layers of molecular model {}", "Set the layers of a model"
    ),
    "expose_value": Name(
        "List value", "Changed the values that {} shows first", "Changed the values shown first"
    ),
    "save_variant": Name("Save variant", "Saved the variant {}", "Saved a variant"),
    "send_back_model": Name(
        "Send values back",
        "Moved the values of {} into its source",
        "Moved a linked copy's values into its source",
    ),
    "set_definition": Name("Set definition", "Set the definition {}", "Set a definition"),
    "write_default_results": Name(
        "Write first results", "Wrote the first results", "Wrote the first results"
    ),
    "cancel_solve": Name("Withdraw solve", "Withdrew a request for a solve", "Withdrew a request"),
    "delete_study": Name("Delete study", "Deleted {}", "Deleted a study"),
    "delete_model": Name("Delete model", "Deleted {}", "Deleted a model"),
    "tidy_models": Name("Delete models", "Deleted {}", "Deleted several models"),
    "run_study": Name("Run study", "Requested a run of {}", "Requested a run"),
    "rebuild_run": Name("Repeat run", "Requested to repeat {}", "Requested to repeat a run"),
}
"""Every offered action by its name, in the order of
:data:`~nanopnp.agent.chat.offered.OFFERED`."""


def named(action: str) -> str:
    """Return an action's plain name, or the name as the model gave it where the page has none."""
    found = NAMES.get(action)
    return action if found is None else found.name


def done(action: str, items: Sequence[str] = ()) -> str:
    """Return the words for a call that was done, or its action's own name where the page has none.

    A change that is told of so, and by no card, left every file as it was, and the words say it.
    A withdrawn request has no card either.

    Parameters
    ----------
    items
        What the call named: an item as ``<kind>/<name>``, the folder of a run or of a sweep, or a
        name alone.
    """
    found = NAMES.get(action)
    if found is None:
        return action
    words = found.done.format(_all(items)) if items else found.alone
    unchanged = ACTIONS[action].kind == "change" and action != "cancel_solve"
    return f"{words} (no change)" if unchanged else words


def item_words(item: str) -> str:
    """Return a study or a model in words, as *physics model tube*, and any other name as it is."""
    kind, _, name = item.partition("/")
    if not name:
        return item
    if kind in get_args(ModelKind):
        return f"{kind} model {name}"
    return f"study {name}" if kind == "study" else item


def _all(items: Sequence[str]) -> str:
    runs = [_run(each) for each in items]
    held = [each for each in runs if each is not None]
    if len(held) < len(items):
        return listed(_one(each) for each in items)
    studies = [study for study, _ in held]
    if len(held) == 1:
        return f"the run of {studies[0]}"
    if len(set(studies)) == len(studies):
        return f"the runs of {listed(studies)}"
    # One study's runs differ by their folders alone.
    if len(set(studies)) == 1:
        return f"the runs {listed(folder for _, folder in held)} of {studies[0]}"
    return f"the runs {listed(f'{study}/{folder}' for study, folder in held)}"


def _one(item: str) -> str:
    run = _run(item)
    if run is not None:
        return f"the run of {run[0]}"
    folder, _, name = item.partition("/")
    return f"the sweep {name}" if folder == "sweeps" and name else item_words(item)


def _run(item: str) -> tuple[str, str] | None:
    # The study and the folder of a run, as runs/<study>/<folder>.
    parts = item.strip("/").split("/")
    return (parts[1], parts[2]) if len(parts) == 3 and parts[0] == "runs" else None
