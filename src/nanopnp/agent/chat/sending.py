"""One request to a model service and its whole answer, over the standard library."""

from __future__ import annotations

import base64
import http.client
import io
import re
import socket
import ssl
import threading
import urllib.request
from collections.abc import Mapping
from contextlib import suppress
from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal
from urllib.parse import unquote, urlsplit

from pydantic import SecretStr

from nanopnp.agent.chat.service import address_of
from nanopnp.core.errors import EXIT_UNEXPECTED, NanopnpError

if TYPE_CHECKING:
    from collections.abc import Buffer

__all__ = [
    "ANSWER_MOST_BYTES",
    "ANSWER_WAIT_S",
    "CONNECT_WAIT_S",
    "Failure",
    "Line",
    "Reply",
    "ServiceError",
    "post",
]

ANSWER_WAIT_S = 600.0
"""How long a request waits for its whole answer, in seconds: a model on a small computer writes
for minutes."""

CONNECT_WAIT_S = 30.0
"""How long a request waits for each step of its connection, in seconds."""

_LOOK_S = 0.5
"""How often a wait for an answer looks whether its line was ended, in seconds."""

ANSWER_MOST_BYTES = 8 << 20
"""The longest answer that is read, 8 MB, so that a wrong address fills no memory."""

Failure = Literal["stopped", "key", "full", "unreached", "error"]
"""Why a request has no answer: the user ended it, the service refused the key, the conversation is
too long for the model, the service was not reached, or anything else."""


class ServiceError(NanopnpError):
    """A request to the model service has no answer, for a reason that the words give.

    Exit 1: the failure of a service or of the network, which is neither a value that the user gave
    nor one that the program computed. No gate stopped a run, and no command sends a request.
    """

    exit_code = EXIT_UNEXPECTED

    def __init__(self, message: str, *, reason: Failure) -> None:
        super().__init__(message, rule=("FR-57",))
        self.reason: Failure = reason


# No such name, or nothing that listens there.
_NOT_REACHED = (ConnectionRefusedError, socket.gaierror, UnicodeError)


@dataclass(frozen=True)
class Reply:
    """What a service answered: the status, and the body as it came."""

    status: int
    body: bytes


class Line:
    """The connection of one request, which another thread can cut."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._connection: http.client.HTTPConnection | None = None
        self._socket: socket.socket | None = None
        self._ended: Failure | None = None

    @property
    def ended(self) -> Failure | None:
        """Why the line was ended from outside the request; None where it was not."""
        return self._ended

    def cut(self) -> None:
        """End the request, whether it has begun or not. What waits for its answer goes on."""
        self._end("stopped")

    def _open(self, connection: http.client.HTTPConnection) -> None:
        with self._lock:
            self._connection = connection

    def _connected(self, connected: socket.socket) -> None:
        # The connection forgets its socket where the service closes it after the answer, whose
        # body is then still read.
        with self._lock:
            self._socket = connected

    def _late(self) -> None:
        self._end("unreached")

    def _end(self, reason: Failure) -> None:
        with self._lock:
            self._ended = self._ended or reason
            opened = self._socket
            if opened is None and self._connection is not None:
                opened = self._connection.sock
        if opened is not None:
            _shut_down(opened)


def _shut_down(opened: socket.socket) -> None:
    with suppress(OSError):
        # Not the shutdown of an encrypted socket's own class, which first drops the encryption:
        # a request still being written would go on in the clear.
        socket.socket.shutdown(opened, socket.SHUT_RDWR)


class _Awaited(io.RawIOBase):
    """What a service sends, read until its line is ended.

    The shutdown of a socket wakes another thread's read of it on Linux and on macOS, and not on
    Windows, so the wait looks at the line itself.
    """

    def __init__(self, connected: socket.socket, held: io.RawIOBase, line: Line) -> None:
        # The library's own file of the socket, which keeps it open for an answer's body where the
        # connection has let go of it.
        self._held = held
        self._socket = connected
        self._line = line

    def readable(self) -> bool:
        return True

    def readinto(self, buffer: Buffer, /) -> int:
        # Before each read too, since a service that sends a little at a time lets none time out.
        while self._line.ended is None:
            try:
                return self._socket.recv_into(buffer)
            except TimeoutError as error:
                # The system's own, of a connection that died, has a number.
                if error.errno is not None:
                    raise
        return 0

    def close(self) -> None:
        self._held.close()
        super().close()


def post(
    endpoint: str,
    body: bytes,
    key: SecretStr | None,
    line: Line,
    *,
    headers: Mapping[str, str] | None = None,
) -> Reply:
    """Send one request, once, and return the whole answer, whatever its status.

    No redirect is followed. A request to an ``https`` address goes as a tunnel through the proxy
    that the computer names, if any, which learns the service's host and nothing that is sent.

    Parameters
    ----------
    endpoint
        The complete address, of a service that the user switched on.
    key
        The key for that address, if there is one.
    line
        What lets another thread end the request.
    headers
        What the format adds.

    Raises
    ------
    ServiceError
        If there is no whole answer.
    InvalidValueError
        If the address is one that no request may go to.
    """
    address_of(endpoint)
    # Only the program's own words are raised: an error of the library can hold a line of a
    # header, of the service's answer or of the proxy's, and with it a key or a password.
    timer = threading.Timer(ANSWER_WAIT_S, line._late)
    timer.daemon = True
    try:
        connection = _connection(endpoint)
    except UnicodeError as error:
        # The way through a proxy reads the service's name at once.
        raise _failed(error, endpoint) from None
    line._open(connection)
    try:
        timer.start()
        line._connected(_connect(connection, endpoint))
        if line.ended is None:
            reply = _asked(connection, endpoint, body, _sent_with(key, headers), line)
            # Where an answer gives no length, one that was cut off reads as a whole one.
            if line.ended is None:
                return reply
    except (OSError, UnicodeError, http.client.HTTPException, ServiceError) as error:
        if line.ended is None:
            raise _failed(error, endpoint) from None
    finally:
        timer.cancel()
        connection.close()
    if line.ended == "stopped":
        raise ServiceError("You stopped the assistant before its answer came.", reason="stopped")
    raise ServiceError(
        f"{_host(endpoint)} gave no whole answer within {ANSWER_WAIT_S / 60:g} min, so the "
        "request was ended. Ask again, or use a smaller model.",
        reason="unreached",
    )


def _sent_with(key: SecretStr | None, headers: Mapping[str, str] | None) -> dict[str, str]:
    held = {"Content-Type": "application/json", "Accept": "application/json", **(headers or {})}
    if key is not None:
        held["Authorization"] = f"Bearer {key.get_secret_value()}"
    return held


def _asked(
    connection: http.client.HTTPConnection,
    endpoint: str,
    body: bytes,
    headers: Mapping[str, str],
    line: Line,
) -> Reply:
    def awaited(
        connected: socket.socket, debuglevel: int = 0, method: str | None = None
    ) -> http.client.HTTPResponse:
        answer = http.client.HTTPResponse(connected, debuglevel, method)
        answer.fp = io.BufferedReader(_Awaited(connected, answer.fp.detach(), line))
        return answer

    connection.request("POST", urlsplit(endpoint).path, body=body, headers=dict(headers))
    assert connection.sock is not None
    connection.sock.settimeout(_LOOK_S)
    connection.response_class = awaited  # type: ignore[assignment]
    answer = connection.getresponse()
    read = answer.read(ANSWER_MOST_BYTES + 1)
    if len(read) > ANSWER_MOST_BYTES:
        raise ServiceError(
            f"The answer of {_host(endpoint)} is over {ANSWER_MOST_BYTES >> 20} MB, so it was not "
            "read. Check that the address is a model service's.",
            reason="error",
        )
    if answer.length:
        # A read of so many bytes at most does not say that the body ended before its length.
        raise _broken_off(endpoint)
    return Reply(answer.status, read)


def _connection(endpoint: str) -> http.client.HTTPConnection:
    parts = urlsplit(endpoint)
    assert parts.hostname is not None
    if parts.scheme == "http":
        # This computer alone, for which no proxy is asked.
        port = parts.port or http.client.HTTP_PORT
        return http.client.HTTPConnection(parts.hostname, port, timeout=CONNECT_WAIT_S)
    # Without a port, the library would read one out of an address of IPv6.
    port = parts.port or http.client.HTTPS_PORT
    context = ssl.create_default_context()
    named = urllib.request.getproxies().get("https")
    if not named or urllib.request.proxy_bypass(parts.netloc):
        return http.client.HTTPSConnection(
            parts.hostname, port, timeout=CONNECT_WAIT_S, context=context
        )
    host, its_port, user = _proxy(named)
    connection = http.client.HTTPSConnection(
        host, its_port, timeout=CONNECT_WAIT_S, context=context
    )
    connection.set_tunnel(parts.hostname, port, headers=user)
    return connection


def _proxy(named: str) -> tuple[str, int, dict[str, str]]:
    # The computer's proxy as its host, its port, and the header that its user and password make.
    refusal = ServiceError(
        "The proxy that this computer names for https is not one that the assistant can use. Name "
        "one as http://, its host and its port.",
        reason="unreached",
    )
    try:
        parts = urlsplit(named if "://" in named else f"http://{named}")
        host, port = parts.hostname, parts.port
    except ValueError:
        raise refusal from None
    if parts.scheme != "http" or not host:
        raise refusal
    if parts.username is None:
        return host, port or http.client.HTTP_PORT, {}
    pair = f"{unquote(parts.username)}:{unquote(parts.password or '')}"
    written = base64.b64encode(pair.encode("utf-8")).decode("ascii")
    return host, port or http.client.HTTP_PORT, {"Proxy-Authorization": f"Basic {written}"}


def _connect(connection: http.client.HTTPConnection, endpoint: str) -> socket.socket:
    try:
        connection.connect()
    except _NOT_REACHED:
        if connection.host == urlsplit(endpoint).hostname:
            raise
        raise ServiceError(
            "The proxy that this computer names for https was not reached, so nothing was sent. "
            "Check the proxy's settings of this computer.",
            reason="unreached",
        ) from None
    except OSError as error:
        refused = re.match(r"Tunnel connection failed: (\d{3})\b", str(error))
        if refused is None:
            raise
        status = refused[1]
        wants = " It wants a user and a password." if status == "407" else ""
        raise ServiceError(
            f"The proxy that this computer names for https refused the way to {_host(endpoint)} "
            f"(status {status}).{wants} Check the proxy's settings of this computer.",
            reason="unreached",
        ) from None
    assert connection.sock is not None
    connection.sock.settimeout(ANSWER_WAIT_S)
    # The library would otherwise connect again by itself where the socket is gone.
    connection.auto_open = 0
    return connection.sock


def _failed(error: Exception, endpoint: str) -> ServiceError:
    host = _host(endpoint)
    if isinstance(error, ServiceError):
        return error
    if isinstance(error, ssl.SSLCertVerificationError):
        return ServiceError(
            f"The certificate of {host} is not one that this computer trusts, so nothing was sent.",
            reason="unreached",
        )
    if isinstance(error, _NOT_REACHED):
        return ServiceError(
            f"{host} was not reached, so nothing was sent. Check the address, and that the "
            "service runs.",
            reason="unreached",
        )
    return _broken_off(endpoint)


def _broken_off(endpoint: str) -> ServiceError:
    return ServiceError(
        f"The connection to {_host(endpoint)} broke off, or its answer is not HTTP. The request "
        "was sent once or not at all. Ask again.",
        reason="unreached",
    )


def _host(endpoint: str) -> str:
    return urlsplit(endpoint).netloc
