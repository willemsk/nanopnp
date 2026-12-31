"""The key to a model service, held in memory alone and struck out of all that comes back."""

from __future__ import annotations

import logging
import os
import re
from collections.abc import Callable
from typing import Literal

from pydantic import SecretStr

from nanopnp.core.errors import InvalidValueError

__all__ = ["KEY_VARIABLE", "STRUCK", "Keys", "take_key"]

logger = logging.getLogger(__name__)

KEY_VARIABLE = "NANOPNP_ASSISTANT_KEY"
"""The environment variable that may hold the key, of a name that no other program reads."""

STRUCK = "[the key, struck out]"
"""What stands in the place of a key in a text that a service sent."""

# A shorter one, such as `none`, stands in ordinary words, out of which it would be struck.
_KEY = re.compile(r"[!-~]{8,4096}")


def _key_of(text: str) -> SecretStr:
    # The words hold nothing of the key, since they are shown and logged.
    key = text.strip()
    if _KEY.fullmatch(key) is None:
        raise InvalidValueError(
            "The key is not valid, so it was not accepted. A key has 8 to 4,096 plain letters, "
            "digits and symbols, without spaces or line breaks. Copy it again from the service's "
            "page. Leave the box empty if the service needs no key.",
            rule=("FR-57",),
        )
    return SecretStr(key)


def take_key() -> SecretStr | None:
    """Take the key out of this process's environment, so that no process it starts has it.

    Return None where the variable is not set, or holds no key.
    """
    text = os.environ.pop(KEY_VARIABLE, None)
    if text is None or not text.strip():
        return None
    try:
        return _key_of(text)
    except InvalidValueError as error:
        logger.warning("%s: %s", KEY_VARIABLE, error, extra={"rule": error.rule})
        return None


class Keys:
    """The keys that the workbench holds until it stops: the variable's, and those pasted.

    Parameters
    ----------
    variable
        The key that :func:`take_key` took. It goes to whichever address the user switched on.
    """

    def __init__(self, variable: SecretStr | None = None) -> None:
        self._variable = variable
        self._pasted: dict[str, SecretStr] = {}

    def of(self, endpoint: str) -> SecretStr | None:
        """Return the key for a complete address: the one pasted for it, else the variable's."""
        return self._pasted.get(endpoint, self._variable)

    def source(self, endpoint: str) -> Literal["pasted", "variable"] | None:
        """Return where the key for a complete address comes from; None where there is none."""
        if endpoint in self._pasted:
            return "pasted"
        return None if self._variable is None else "variable"

    def paste(self, endpoint: str, key: str) -> None:
        """Hold a key for one complete address, and for no other.

        Raises
        ------
        InvalidValueError
            If it is no key. What was held before is still held.
        """
        self._pasted[endpoint] = _key_of(key)

    def forget(self) -> None:
        """Drop every key, the variable's too, so that none goes out before one is pasted."""
        self._variable = None
        self._pasted = {}

    def held(self, text: str) -> bool:
        """Whether a text holds one of the keys."""
        return any(key in text for key in self._texts())

    def striker(self) -> Callable[[str], str]:
        """Return what strikes the keys held now out of a text.

        Take it before a request, since the user may forget the key while the answer is awaited.
        """
        texts = self._texts()

        def strike(text: str) -> str:
            for key in texts:
                text = text.replace(key, STRUCK)
            return text

        return strike

    def strike(self, text: str) -> str:
        """Return a text with each key that is held now struck out."""
        return self.striker()(text)

    def _texts(self) -> tuple[str, ...]:
        # The longest first, since one key may be a part of another.
        held = [*self._pasted.values(), *([] if self._variable is None else [self._variable])]
        return tuple(sorted({key.get_secret_value() for key in held}, key=len, reverse=True))
