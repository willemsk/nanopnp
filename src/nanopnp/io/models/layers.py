"""The layers of a case: split by owner, merged and compared."""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping, Sequence
from collections.abc import Set as AbstractSet
from functools import cache
from typing import Any

from nanopnp.io.case import CaseDocument, CaseValidationError, FieldValue
from nanopnp.io.case_paths import UnknownCasePathError, block_paths, schema_default
from nanopnp.io.models.exposed import Kind, ModelKind, _value_in, owner_of

# The merge's order: the study goes over the molecular model, then the continuum, then the physics.
MODEL_KINDS: tuple[ModelKind, ...] = ("molecular", "continuum", "physics")

# Keys a model file holds beside the keys its kind owns; none of them enters the merge.
HEADER_KEYS = ("schema", "name", "version", "exposes", "variant_of", "origin")

# A file's metadata, never one of its values: the header and a study's `models:`.
METADATA_KEYS = frozenset({*HEADER_KEYS, "models"})

Override = tuple[FieldValue, FieldValue]


def leaves(mapping: Mapping[str, Any]) -> Iterator[tuple[str, Any]]:
    """Yield each dotted leaf of a case or model mapping, with its value; blocks are descended."""
    return _flat(mapping)


def split_case_layers(
    raw: Mapping[str, Any],
    *,
    pinned: AbstractSet[str] = frozenset(),
    resolved: Mapping[str, Any] | None = None,
) -> dict[Kind, dict[str, Any]]:
    """Split a case mapping into one layer per model kind and the study's, by ``owner_of``.

    The header and ``models:`` go to no layer, nor does a ``None`` leaf.

    Parameters
    ----------
    pinned
        Paths that stay with the study whichever model owns them; a leaf that holds one, such as
        a list holding an entry's field, stays whole.
    resolved
        The case with its expressions resolved, whose value at a pinned leaf the owning model
        takes, so that the models form a case alone.
    """
    kinds: tuple[Kind, ...] = (*MODEL_KINDS, "study")
    layers: dict[Kind, dict[str, Any]] = {kind: {} for kind in kinds}
    for path, value in leaves(raw):
        if value is None or path.split(".", 1)[0] in METADATA_KEYS:
            continue
        owner = owner_of(path)
        if not any(field == path or field.startswith(f"{path}.") for field in pinned):
            _put(layers[owner], path, value)
            continue
        _put(layers["study"], path, value)
        number = _value_in(resolved, path) if resolved is not None else None
        if owner != "study" and number is not None:
            _put(layers[owner], path, number)
    return layers


def _leaves(mapping: Mapping[str, Any], path: str) -> Iterator[str]:
    return (here for here, _ in _flat(mapping, path))


@cache
def _blocks() -> frozenset[str]:
    return frozenset(block_paths())


def _merge(base: Mapping[str, Any], over: Mapping[str, Any], path: str) -> dict[str, Any]:
    blocks = _blocks()
    merged = dict(base)
    for key, value in over.items():
        here = f"{path}.{key}" if path else str(key)
        current = merged.get(key)
        if isinstance(current, Mapping) and isinstance(value, Mapping) and here in blocks:
            merged[key] = _merge(current, value, here)
        else:
            merged[key] = value
    return merged


def merge_layers(layers: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Merge case layers in order, each over the ones before it, as a study merges its models.

    A block merges key by key; a list or a free mapping replaces whole.
    """
    merged: dict[str, Any] = {}
    for layer in layers:
        merged = _merge(merged, layer, "")
    return merged


def _merge_all(models: list[Mapping[str, Any]], study: Mapping[str, Any]) -> dict[str, Any]:
    return merge_layers([*models, study])


def _prune(mapping: Mapping[str, Any], path: str, named: frozenset[str]) -> dict[str, Any]:
    blocks = _blocks()
    kept: dict[str, Any] = {}
    for key, value in mapping.items():
        here = f"{path}.{key}" if path else str(key)
        if isinstance(value, Mapping) and here in blocks:
            inner = _prune(value, here, named)
            # A named model's block the pruning emptied is the model's alone; left as `{}` it
            # would build a block the model never holds, such as an `inputs.pqr` naming no file.
            if inner or owner_of(here) not in named:
                kept[key] = inner
        elif owner_of(here) not in named:
            kept[key] = value
    return kept


_PROBLEM = re.compile(r"^  ([^\s:]+): ")


def _located(
    error: CaseValidationError,
    sources: list[tuple[str, Mapping[str, Any]]],
    context: str | None,
) -> CaseValidationError:
    lines: list[str] = []
    for line in error.message.splitlines():
        match = _PROBLEM.match(line)
        origin = _origin(match.group(1), sources) if match else None
        lines.append(f"{line} [from {origin}]" if origin else line)
    if context is not None:
        lines.insert(min(len(lines), 1), f"  ({context})")
    return CaseValidationError(
        "\n".join(lines),
        error.errors,
        case_paths=error.case_paths,
        file=error.file,
        rule=error.rule,
    )


def _origin(dotted: str, sources: list[tuple[str, Mapping[str, Any]]]) -> str | None:
    best: tuple[int, str] | None = None
    for label, mapping in sources:
        depth = _depth(mapping, dotted.split("."))
        if depth and (best is None or depth > best[0]):
            best = (depth, label)
    return best[1] if best else None


def _depth(mapping: object, parts: list[str]) -> int:
    cursor: Any = mapping
    for depth, part in enumerate(parts):
        if isinstance(cursor, Mapping) and part in cursor:
            cursor = cursor[part]
        elif isinstance(cursor, list) and part.isdigit() and int(part) < len(cursor):
            cursor = cursor[int(part)]
        else:
            return depth
    return len(parts)


def _dump(document: CaseDocument) -> dict[str, Any]:
    return document.model_dump(by_alias=True, mode="json")


def differences(
    document: CaseDocument, view: CaseDocument, kinds: frozenset[str]
) -> dict[str, Override]:
    """Return ``{path: (view value, document value)}`` for each differing leaf of a named model."""
    found: dict[str, Override] = {}
    _compare(_dump(view), _dump(document), "", kinds, found)
    return found


def _compare(
    first: FieldValue,
    second: FieldValue,
    path: str,
    named: frozenset[str],
    found: dict[str, Override],
) -> None:
    blocks = _blocks()
    is_block = path == "" or path in blocks
    mixed = owner_of(path) == "study" if path else True
    both = isinstance(first, dict) and isinstance(second, dict)
    one = isinstance(first, dict) or isinstance(second, dict)
    if is_block and (both or (one and mixed and (first is None or second is None))):
        left = first if isinstance(first, dict) else {}
        right = second if isinstance(second, dict) else {}
        for key in (*right, *(key for key in left if key not in right)):
            _compare(
                left.get(key),
                right.get(key),
                f"{path}.{key}" if path else str(key),
                named,
                found,
            )
        return
    if first == second or owner_of(path) not in named:
        return
    if first is None and _is_default(path, second):
        return
    found[path] = (first, second)


def _is_default(path: str, value: FieldValue) -> bool:
    try:
        has_default, default = schema_default(path)
    except UnknownCasePathError:
        return False
    return has_default and default == value


def _flat(mapping: Mapping[str, Any], path: str = "") -> Iterator[tuple[str, Any]]:
    blocks = _blocks()
    for key, item in mapping.items():
        here = f"{path}.{key}" if path else str(key)
        if isinstance(item, Mapping) and here in blocks:
            yield from _flat(item, here)
        else:
            yield here, item


def _put(layer: dict[str, Any], path: str, value: FieldValue) -> None:
    *parents, last = path.split(".")
    cursor = layer
    for depth, part in enumerate(parents, start=1):
        held = cursor.setdefault(part, {})
        if not isinstance(held, dict):
            block = ".".join(parents[:depth])
            if held is None:
                why = f"{block} is written as nothing. Reset {block} first"
            elif isinstance(held, list):
                why = f"{block} is a list, which is set whole. Give the whole list"
            else:
                why = f"{block} is one value, with nothing inside it. Set {block} itself"
            raise CaseValidationError(f"{path} cannot be set: {why}.", case_paths=(path,))
        cursor = held
    cursor[last] = value
