"""A user's YAML whose aliases stand for more than it holds is refused before it is built."""

from __future__ import annotations

import pytest
import yaml

from nanopnp.core import documents
from nanopnp.core.documents import ExpandedDocumentError, load_yaml


def _bomb(levels: int, *, merged: bool = False) -> str:
    lines = [f"a0: &a0 {{{', '.join(f'k{n}: 1' for n in range(9))}}}"]
    for level in range(1, levels + 1):
        nine = ", ".join([f"*a{level - 1}"] * 9)
        body = f"{{<<: [{nine}]}}" if merged else f"[{nine}]"
        lines.append(f"a{level}: &a{level} {body}")
    return "\n".join(lines)


@pytest.mark.parametrize("merged", [False, True], ids=["aliases", "merge-keys"])
def test_a_small_document_that_expands_without_end_is_refused_at_once(merged: bool) -> None:
    """Under 2 kB of nested aliases held a read, or a loader's merge, for hours."""
    text = _bomb(40, merged=merged)
    assert len(text) < 3000
    with pytest.raises(ExpandedDocumentError, match="repeat more than"):
        load_yaml(text)


@pytest.mark.parametrize("text", ["a: &a [*a]", "a: &a {b: {c: *a}}"])
def test_a_document_that_contains_itself_is_refused(text: str) -> None:
    with pytest.raises(ExpandedDocumentError, match="contains itself"):
        load_yaml(text)


def test_a_document_nested_past_the_reader_is_refused_in_words() -> None:
    with pytest.raises(ExpandedDocumentError, match="nested too deeply"):
        load_yaml("[" * 5000 + "]" * 5000)


def test_what_aliases_repeat_is_counted_and_a_long_file_is_not(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Counted by its length, a long table without an alias would be refused."""
    monkeypatch.setattr(documents, "ALIASED_VALUES", 20)
    plain = f"table: [{', '.join(['1.5'] * 1000)}]"
    assert load_yaml(plain) == yaml.safe_load(plain)
    # Each alias of the list stands for ten values more than the one it is written as.
    for repeats, refused in ((2, False), (3, True)):
        text = f"a: &a [{', '.join(['1'] * 10)}]\nb: [{', '.join(['*a'] * repeats)}]"
        if refused:
            with pytest.raises(ExpandedDocumentError):
                load_yaml(text)
        else:
            assert load_yaml(text) == yaml.safe_load(text)
    for text in ("", "7", "a: &a 1\nb: *a"):
        assert load_yaml(text) == yaml.safe_load(text)
