"""The actions that the assistant in the page is offered, and why it is not offered the others."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from nanopnp.agent.actions import ACTIONS
from nanopnp.agent.chat.formats import Form

__all__ = ["NOT_IN_PAGE", "OFFERED", "SUMMARIES", "forms"]

OFFERED: tuple[str, ...] = (
    "list_project",
    "read_item",
    "forecast_study",
    "compare_runs",
    "read_run",
    "read_sweep",
    "read_schema",
    "read_model_use",
    "read_results",
    "read_solves",
    "set_value",
    "reset_value",
    "new_study",
    "clone_study",
    "new_model",
    "fork_model",
    "fork_model_for_study",
    "derive_model",
    "choose_physics",
    "set_model_values",
    "pair_model",
    "set_layers",
    "expose_value",
    "save_variant",
    "send_back_model",
    "set_definition",
    "write_default_results",
    "cancel_solve",
    "delete_study",
    "delete_model",
    "tidy_models",
    "run_study",
    "rebuild_run",
)
"""The actions offered. ``Undo`` takes back every change of one of them, byte for byte, but that of
``cancel_solve``, which withdraws a request that no history holds."""

_COPIED = "It copies a file into the project, which Undo does not take away again."
_LIBRARY = "The user takes models from a library and saves them to it in the workbench."
_WRITES = "It writes files that Undo does not take away. The user exports in the workbench."
_WINDOW = "The user arranges the window. Undo does not bring an arrangement back."
_PLUGIN = "The assistant works on studies, models, runs and definitions, and on no plugin's items."
_PLOTS = "The user arranges the plots and the results in the workbench."

NOT_IN_PAGE: Mapping[str, str] = {
    "read_storage": "The user clears stored results in the workbench.",
    "read_library": _LIBRARY,
    "read_library_differences": _LIBRARY,
    "read_script": _PLOTS,
    "read_window": _WINDOW,
    "list_plugin_items": _PLUGIN,
    "read_plugin_item": _PLUGIN,
    "read_inputs": "It gives where files lie outside the project, which is never sent.",
    "relist_deleted_studies": "Undo does not bring the list of deleted studies back.",
    "import_case": _COPIED,
    "first_study": _COPIED,
    "rename_model": "Undo leaves the project's list of renamed models changed.",
    "take_library_model": _COPIED,
    "save_to_library": f"{_LIBRARY} Undo does not reach it.",
    "take_library_update": _COPIED,
    "add_input": _COPIED,
    "embed_input": _COPIED,
    "write_results": _PLOTS,
    "add_dataset": _COPIED,
    "export_figure": _WRITES,
    "export_data": _WRITES,
    "write_notebook": _WRITES,
    "export_project": _WRITES,
    "save_setting": "The user sets the project's settings. Undo does not bring one back.",
    "open_item": _WINDOW,
    "close_item": _WINDOW,
    "save_workspace": _WINDOW,
    "new_plugin_item": _PLUGIN,
    "clone_plugin_item": _PLUGIN,
    "rename_plugin_item": _PLUGIN,
    "write_plugin_item": _PLUGIN,
    "delete_plugin_item": _PLUGIN,
    "clean_store": "Undo does not bring stored results back. The user clears them.",
    "clear_deleted": "Undo does not bring runs back. The user clears them.",
}
"""Every other action, with the reason why it is not offered, for the model and for the user."""

_DELETION = (
    "It waits for the user's press in the workbench, and is refused on a no. Undo takes it back "
    "until the workbench stops."
)

SUMMARIES: Mapping[str, str] = {
    "read_results": "Read the results file: its data entries, definitions, probes, cuts and plot "
    "groups, with the problem of each entry that has one.",
    "read_solves": "Read the user's budget for your solves, null where none is set, and each "
    "request in the project: whether it waits for the user, was declined, or how its solve stands: "
    "queued, running, finished with its run or sweep, failed, or stopped. Read it when the user "
    "asks how a solve stands, and do not wait for one in a loop.",
    "cancel_solve": "Withdraw a request to solve that still waits for the user. It stops no solve: "
    "one that the user approved is stopped by the user.",
    "delete_study": f"Delete a study with its sweep. Its runs stay. {_DELETION}",
    "delete_model": f"Delete a model that nothing in the project uses. {_DELETION}",
    "tidy_models": "Delete several models in one step, or none of them where another item of the "
    f"project uses one. {_DELETION}",
    "run_study": "Leave a request for a run of a study, of its sweep or of its mesh check. It "
    "starts nothing: the request waits until the user presses Approve in the workbench, which "
    "shows what the run builds, its time and what is left of the user's budget. A yes that you "
    "report starts nothing. End your turn once the request waits.",
    "rebuild_run": "Leave a request to solve a run again whose stored solve was removed, from the "
    "run's own case. It starts nothing: the request waits until the user presses Approve in the "
    "workbench, and counts as one solve. A run whose solve is still stored is refused. End your "
    "turn once the request waits.",
}
"""The page's own words for the actions that go another way in it than through the server."""

_ARGUMENTS: Mapping[tuple[str, str], str] = {
    ("tidy_models", "models"): "The models, each as <kind>/<name>, such as physics/tube.",
}
"""The page's own words for an argument that names an action the page lacks."""


def forms() -> tuple[Form, ...]:
    """Return the form of each offered action, as the model is told of it."""
    return tuple(_form(name) for name in OFFERED)


def _form(name: str) -> Form:
    action = ACTIONS[name]
    parameters = _untitled(action.arguments.model_json_schema())
    # The class's own line, which says less than the action's summary.
    parameters.pop("description", None)
    for argument, held in parameters.get("properties", {}).items():
        if (words := _ARGUMENTS.get((name, argument))) is not None:
            held["description"] = words
    return Form(name=name, description=SUMMARIES.get(name, action.summary), parameters=parameters)


def _untitled(schema: Mapping[str, Any]) -> dict[str, Any]:
    # Pydantic titles each part with its own name again. An argument may be called title.
    found: dict[str, Any] = {}
    for key, held in schema.items():
        if key == "title" and isinstance(held, str):
            continue
        if key in ("properties", "$defs"):
            found[key] = {name: _untitled(each) for name, each in held.items()}
        elif key == "default":
            found[key] = held
        elif isinstance(held, Mapping):
            found[key] = _untitled(held)
        elif isinstance(held, list):
            found[key] = [_untitled(each) if isinstance(each, Mapping) else each for each in held]
        else:
            found[key] = held
    return found
