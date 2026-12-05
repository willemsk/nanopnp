"""Which case settings a key leaves out: those keyed only when set, while at their default."""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from types import UnionType
from typing import Any, Final, Union, get_args, get_origin

from pydantic import BaseModel

__all__ = ["KEYED_WHEN_SET", "KeyedWhenSet", "key_parameters", "unkeyed"]


@dataclass(frozen=True)
class KeyedWhenSet:
    """Field metadata: the setting enters a key only while it differs from its schema default.

    Put on a field added after keys were fixed, so a case that never sets it keeps its keys.
    """


KEYED_WHEN_SET: Final = KeyedWhenSet()

# Keyed in the case hash before the rule existed, and pinned there (CYLINDER_CASE_HASH): closed.
_CASE_HASH_KEEPS: Final = frozenset({"boundary_conditions.wall_charge_C_m2"})

# A block of another type in a union holds no such setting, so it is set at no default.
_ABSENT: Final = object()


@dataclass(frozen=True)
class _Marked:
    attributes: tuple[str, ...]
    path: str
    default: object


def unkeyed(document: BaseModel) -> frozenset[str]:
    """Return the dotted paths of the settings keyed when set that ``document`` holds at default.

    A setting under an absent optional block is not among them. The solve key leaves each out.

    Raises
    ------
    TypeError
        If the schema marks a field with no default, under a list or a mapping, or inside
        another marked field.
    """
    found: set[str] = set()
    for marked in _marked(type(document)):
        parent: object = document
        for name in marked.attributes[:-1]:
            parent = getattr(parent, name, None)
            if parent is None:
                break
        else:
            if getattr(parent, marked.attributes[-1], _ABSENT) == marked.default:
                found.add(marked.path)
    return frozenset(found)


def key_parameters(document: BaseModel) -> dict[str, Any]:
    """Return the document's JSON dump by alias, without the settings :func:`unkeyed` names.

    The case hash is taken over it. A setting the case hash held before the rule stays in it.
    """
    dump: dict[str, Any] = document.model_dump(by_alias=True, mode="json")
    for path in unkeyed(document) - _CASE_HASH_KEEPS:
        *blocks, leaf = path.split(".")
        block = dump
        for name in blocks:
            block = block[name]
        del block[leaf]
    return dump


@cache
def _marked(model: type[BaseModel]) -> tuple[_Marked, ...]:
    return tuple(_walk(model, (), ""))


def _walk(model: type[BaseModel], attributes: tuple[str, ...], prefix: str) -> list[_Marked]:
    found: list[_Marked] = []
    for name, field in model.model_fields.items():
        path = f"{prefix}{field.alias or name}"
        where = (*attributes, name)
        blocks = _blocks(field.annotation)
        if any(isinstance(entry, KeyedWhenSet) for entry in field.metadata):
            if field.is_required():
                raise TypeError(
                    f"{path} is keyed when set but has no default. Give it a default, or remove "
                    "the mark."
                )
            for block, _ in blocks:
                inner = _walk(block, where, f"{path}.")
                if inner:
                    raise TypeError(
                        f"{inner[0].path} is keyed when set inside {path}, which is keyed when "
                        "set too. Remove one of the two marks."
                    )
            found.append(_Marked(where, path, field.get_default(call_default_factory=True)))
            continue
        for block, contained in blocks:
            inner = _walk(block, where, f"{path}.")
            if inner and contained:
                raise TypeError(
                    f"{inner[0].path} is keyed when set under the list or mapping {path}, so "
                    "it has no single path. Remove the mark."
                )
            found.extend(inner)
    return found


def _blocks(annotation: object, contained: bool = False) -> list[tuple[type[BaseModel], bool]]:
    # Each block type a field holds, and whether it sits in a container rather than a union.
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return [(annotation, contained)]
    origin = get_origin(annotation)
    if origin is None:
        return []
    inside = contained or origin not in (Union, UnionType)
    return [found for argument in get_args(annotation) for found in _blocks(argument, inside)]
