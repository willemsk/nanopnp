"""The model service that a user names for a project, and the switch that lets requests go there."""

from __future__ import annotations

import ipaddress
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Final, Literal, get_args
from urllib.parse import urlsplit

from pydantic import AwareDatetime, Field, field_validator

from nanopnp.agent.own import Own, named, own_file, read_own, write_own
from nanopnp.api.project import project_lock
from nanopnp.core.errors import InvalidValueError, listed

__all__ = [
    "SERVICES_FOLDER",
    "SERVICE_SCHEMA",
    "Format",
    "Service",
    "address_of",
    "read_service",
    "service_file",
    "set_service",
    "switch_off",
    "switch_on",
    "this_computer",
]

SERVICE_SCHEMA: Final = "nanopnp/assistant/v0.11"
"""The schema that a service's file names."""

SERVICES_FOLDER = "agent-services"
"""The folder of the services, in the user's own settings folder and never in a project."""

Format = Literal["openai", "anthropic"]
"""How a request is written: OpenAI's chat format, or Anthropic's message format."""

_MODEL_MOST = 200

# The host alone or in brackets, a port, and a path: no user, query, fragment, space or line feed,
# and no letter that looks like another one.
_ADDRESS = re.compile(
    r"https?://(?:[a-z0-9.-]+|\[[0-9a-f:.]+\])(?::[0-9]{1,5})?(?:/[A-Za-z0-9._~!$&'()*+,;=:%/-]*)?",
    re.ASCII | re.IGNORECASE,
)

_RULE = ("FR-57", "CON-15")


def this_computer(host: str) -> bool:
    """Whether a host's name is ``localhost`` or an address that never leaves the computer."""
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def address_of(text: str) -> str:
    """Return a service's address as it is kept, without a final slash.

    Raises
    ------
    InvalidValueError
        If it is no plain ``https`` address, and no ``http`` one on this computer.
    """
    typed = text.strip()
    # A refused address is not repeated, since a user may have typed a password or a key in it.
    if _ADDRESS.fullmatch(typed) is None:
        raise InvalidValueError(
            "The address of the service is not valid. Enter https://, the host and the path, "
            "such as https://models.example.org/v1, without a user, password, question mark, # "
            "or space.",
            rule=_RULE,
        )
    try:
        parts = urlsplit(typed)
        host, port = parts.hostname or "", parts.port
    except ValueError as error:
        raise InvalidValueError(
            "The host or the port of the service's address is not valid. A port is a number from "
            "1 to 65535.",
            rule=_RULE,
        ) from error
    if port == 0:
        raise InvalidValueError("The port of the service's address is 0. 1 ≤ port ≤ 65535.")
    if parts.scheme == "http" and not this_computer(host):
        raise InvalidValueError(
            f"The service at {host} is on another computer, so its address must start with "
            "https://. With http://, others on the network can read the key and your data. If "
            "the service has no https address, create a tunnel to it, for example with ssh -L, "
            "and enter the tunnel's address on this computer.",
            rule=_RULE,
        )
    return f"{parts.scheme}://{parts.netloc.lower()}{parts.path.rstrip('/')}"


def _model_of(text: str) -> str:
    name = text.strip()
    if not name or len(name) > _MODEL_MOST or not name.isprintable():
        raise InvalidValueError(
            f"The model's name must be 1 to {_MODEL_MOST} characters on one line. Enter it as the "
            "service lists it."
        )
    return name


class Service(Own):
    """The service that the user named for a project, and the address that they switched on."""

    schema_: Literal["nanopnp/assistant/v0.11"] = Field(default=SERVICE_SCHEMA, alias="schema")
    address: str
    """The address as the user gave it, to which the format adds its own path."""
    format: Format
    model: str
    switched_on: str | None = None
    """The complete address that the user saw as they switched the assistant on."""
    at: AwareDatetime
    """When the user last set the service or its switch."""

    @field_validator("address")
    @classmethod
    def _plain(cls, value: str) -> str:
        if address_of(value) != value:
            raise ValueError("The address is not as the workbench writes it.")
        return value

    @field_validator("model")
    @classmethod
    def _one_line(cls, value: str) -> str:
        return _model_of(value)

    @property
    def endpoint(self) -> str:
        """The complete address that a request goes to."""
        if self.format == "openai":
            return f"{self.address}/chat/completions"
        return f"{self.address.removesuffix('/v1')}/v1/messages"

    @property
    def on(self) -> bool:
        """Whether the user switched the assistant on for the address that a request goes to."""
        return self.switched_on == self.endpoint


def service_file(root: str | Path) -> Path:
    """Return the file of a project's service, whether or not there is one."""
    return own_file(root, SERVICES_FOLDER, ".yaml")


def read_service(root: str | Path) -> Service | None:
    """Return a project's service; None where none is set, or where its file does not read.

    Raises
    ------
    OSError
        If the file is there and the disk does not give it.
    """
    return read_own(root, service_file(root), Service, "assistant's service")


def set_service(root: str | Path, *, address: str, format: str, model: str) -> Service:
    """Set a project's service and return it, switched off where the complete address is another.

    Raises
    ------
    InvalidValueError
        If the address, the format or the model's name does not read.
    OSError
        If the file cannot be read or written.
    """
    if format not in get_args(Format):
        raise InvalidValueError(
            f"A service's format is {listed(get_args(Format), 'or')}, not {format or 'empty'}."
        )
    with project_lock(root):
        stood = read_service(root)
        made = Service.model_validate(
            {
                "project": named(root),
                "address": address_of(address),
                "format": format,
                "model": _model_of(model),
                "at": _now(),
            }
        )
        if stood is not None and stood.on and stood.endpoint == made.endpoint:
            made = made.model_copy(update={"switched_on": made.endpoint})
        write_own(service_file(root), made)
    return made


def switch_on(root: str | Path, endpoint: str) -> Service:
    """Let requests of a project go to its service's address, which the user has seen.

    Parameters
    ----------
    root
        The project's folder.
    endpoint
        The complete address that the user was shown.

    Raises
    ------
    InvalidValueError
        If no service is set, or its complete address is another by now.
    OSError
        If the file cannot be read or written.
    """
    with project_lock(root):
        service = read_service(root)
        if service is None:
            raise InvalidValueError(
                "No service is set for this project, so the assistant stays off. Enter its "
                "address, its format and the model's name first."
            )
        if endpoint != service.endpoint:
            raise InvalidValueError(
                f"The service's address has changed to {service.endpoint} since the page showed "
                "it, so the assistant stays off. Check the address and switch the assistant on "
                "again.",
                rule=("FR-57",),
            )
        made = service.model_copy(update={"switched_on": endpoint, "at": _now()})
        write_own(service_file(root), made)
    return made


def switch_off(root: str | Path) -> Service | None:
    """Let no request of a project go out, and return its service, which stays set.

    A file that does not read switches nothing on, and is left as it is.

    Raises
    ------
    OSError
        If the file cannot be read or written.
    """
    with project_lock(root):
        service = read_service(root)
        if service is None:
            return None
        made = service.model_copy(update={"switched_on": None, "at": _now()})
        write_own(service_file(root), made)
    return made


def _now() -> datetime:
    return datetime.now(UTC)
