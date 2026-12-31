"""The key of the trial's service: read once, given to one program, and looked for in each file."""

from __future__ import annotations

import getpass
import sys
from pathlib import Path

from pydantic import SecretStr

from nanopnp.core.errors import EXIT_CASE, EXIT_GATE, NanopnpError

__all__ = ["KEY", "Guard", "KeyFoundError", "KeyMissingError", "key_of", "stripped"]

KEY = "ANT_TEST_KEY"
"""The variable that holds the key, which every command takes out of its environment first."""


class KeyMissingError(NanopnpError):
    """No key was given, and there is no terminal to ask for it on."""

    exit_code = EXIT_CASE


class KeyFoundError(NanopnpError):
    """A file or a text holds the key."""

    exit_code = EXIT_GATE


def key_of(held: str | None) -> SecretStr:
    """Return the key that the variable held, or that the user types at a prompt that shows none.

    Raises
    ------
    KeyMissingError
        If the variable held none, and there is no terminal.
    """
    if (kept := stripped(held)) is not None:
        return kept
    text = ""
    if sys.stdin.isatty():
        text = getpass.getpass("The key of the service: ").strip()
    if not text:
        raise KeyMissingError(f"{KEY} holds no key, and there is no terminal to type one on.")
    return SecretStr(text)


def stripped(held: str | None) -> SecretStr | None:
    """Return the key that the variable held; None where it held none."""
    # The value was once saved with quotation marks round it, which an earlier container keeps.
    text = (held or "").strip().strip("'\"").strip()
    return SecretStr(text) if text else None


class Guard:
    """Keeps a key out of what the script writes, and looks for it in what others wrote."""

    def __init__(self, key: SecretStr | None) -> None:
        self._key = "" if key is None else key.get_secret_value()

    def clean(self, text: str) -> str:
        """Return a text with the key replaced."""
        return text.replace(self._key, "<the key>") if self._key else text

    def write(self, path: Path, text: str) -> None:
        """Write a text that does not hold the key.

        Raises
        ------
        KeyFoundError
            If it does, and nothing is written.
        """
        if self._key and self._key in text:
            raise KeyFoundError(f"The text for {path} holds the key, and is not written.")
        path.write_text(text, encoding="utf-8")

    def search(self, *folders: Path) -> int:
        """Look for the key in every file under some folders, and return how many were read.

        Raises
        ------
        KeyFoundError
            If a file holds it, which the message names.
        """
        found, count = [], 0
        for folder in folders:
            for path in sorted(folder.rglob("*")):
                if not path.is_file():
                    continue
                count += 1
                if self._key and self._key.encode() in path.read_bytes():
                    found.append(str(path))
        if found:
            raise KeyFoundError(f"The key stands in {', '.join(found)}.")
        return count
