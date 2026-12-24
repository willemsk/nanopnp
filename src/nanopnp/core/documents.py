"""Reading YAML that a user wrote, whose aliases may stand for far more than the file holds."""

from __future__ import annotations

import pickle
from functools import lru_cache

import yaml

from nanopnp.core.errors import InvalidValueError

__all__ = ["ALIASED_VALUES", "ExpandedDocumentError", "UnreadDocumentError", "load_yaml"]

ALIASED_VALUES = 100_000
"""How many values a document's aliases may repeat.

The largest YAML file nanopnp ships, a radius set, holds 5 534 values, and the largest case 126, all
written out. A document of this many is read and checked in a few seconds. A file without aliases is
never refused, whatever its length.
"""


_KEPT_TEXTS = 1024
_KEPT_LENGTH = 65_536
# How many texts' readings are kept, and the longest text among them, in characters. A case or a
# model file holds a few thousand characters, and one read of a large project asks for each many
# times over, where reading one takes milliseconds.


class UnreadDocumentError(InvalidValueError, yaml.YAMLError):
    """A document that is YAML and does not read, as one with a date that does not exist."""


class ExpandedDocumentError(UnreadDocumentError):
    """A document that contains itself, or whose aliases repeat too many values."""


def load_yaml(text: str) -> object:
    """Return a YAML document as plain data, as ``yaml.safe_load`` does.

    A text read before is not parsed again; each call returns data of its own to change.

    Raises
    ------
    ExpandedDocumentError
        If the document contains itself, is nested too deeply, or has aliases that repeat more
        than ``ALIASED_VALUES`` values.
    UnreadDocumentError
        If a value is not what its form says, as the date ``2020-13-45``
        or ``!!bool maybe``.
    yaml.YAMLError
        If the text is not YAML.
    """
    if len(text) > _KEPT_LENGTH:
        return _read(text)
    return pickle.loads(_kept(text))


@lru_cache(maxsize=_KEPT_TEXTS)
def _kept(text: str) -> bytes:
    # As bytes, since a caller may change what it is given; an alias stays one object in them.
    return pickle.dumps(_read(text), protocol=pickle.HIGHEST_PROTOCOL)


def _read(text: str) -> object:
    loader = yaml.SafeLoader(text)
    try:
        # Checked before anything is built, since a merge key repeats its values as it is read.
        node = loader.get_single_node()
        if node is None:
            return None
        sizes: dict[yaml.Node, int | None] = {}
        whole = _expanded(node, sizes)
        written = 1 + sum(len(_children(each)) for each in sizes)
        if whole - written > ALIASED_VALUES:
            raise ExpandedDocumentError(
                f"The aliases of the document repeat more than {ALIASED_VALUES} values. Write the "
                "values out, or remove the aliases."
            )
        try:
            found: object = loader.construct_document(node)
        except ValueError as error:
            raise UnreadDocumentError(f"A value does not read: {error}. Correct it.") from None
        except (LookupError, AttributeError):  # PyYAML looks a tagged value up unchecked
            raise UnreadDocumentError(
                "A value does not read as its tag says. Correct the value, or remove the tag."
            ) from None
        return found
    except RecursionError:
        raise ExpandedDocumentError(
            "The document is nested too deeply. Remove some of its levels."
        ) from None
    finally:
        loader.dispose()


def _children(node: yaml.Node) -> list[yaml.Node]:
    if isinstance(node, yaml.MappingNode):
        return [each for pair in node.value for each in pair]
    return list(node.value) if isinstance(node, yaml.SequenceNode) else []


def _expanded(node: yaml.Node, sizes: dict[yaml.Node, int | None]) -> int:
    # The values the node stands for once each alias is written out. Each list or mapping is
    # counted once, so the time follows the text; None marks one that is being counted.
    if not isinstance(node, yaml.CollectionNode):
        return 1
    if node in sizes:
        held = sizes[node]
        if held is None:
            raise ExpandedDocumentError(
                "The document contains itself through an alias. Remove the alias."
            )
        return held
    sizes[node] = None
    total = 1 + sum(_expanded(each, sizes) for each in _children(node))
    sizes[node] = total
    return total
