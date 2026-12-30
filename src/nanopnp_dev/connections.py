"""Write down and refuse each connection to another host, in a process and in all below it."""

from __future__ import annotations

import ipaddress
import os
import socket
import sys
from pathlib import Path

if sys.platform == "win32":  # pragma: no cover - the Windows runners
    import msvcrt

LOG_VARIABLE = "NANOPNP_DEV_CONNECTIONS"
"""The environment variable that names the log to every watched process."""

SOLVER_MODULE = "nanopnp.api.solver"
"""The module at whose import a process writes the name that it was started under."""

REFUSED = "The watch on connections refuses"
"""The first words of the error that a refused call raises."""

# Each event with the place, among its arguments, of an address, whose first part is the host.
_TO_AN_ADDRESS = {
    "socket.connect": 1,
    "socket.sendto": 1,
    "socket.sendmsg": 1,
    "socket.getnameinfo": 0,
}

# The lookups whose first argument is the host itself.
_OF_A_HOST = ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr")

# A request through a proxy on this machine would read as a connection to the machine itself.
_PROXIES = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy")

_SITECUSTOMIZE = f"""import os
from pathlib import Path

from nanopnp_dev.connections import watch

watch(Path(os.environ["{LOG_VARIABLE}"]))
"""


def watch(log: Path) -> None:
    """Write each call of this process to another host to ``log``, and refuse it, to its end.

    The log takes one line at a time: ``watching <pid> <parent pid>`` now,
    ``outside <pid> <event> <host>`` for each refused call, and ``named <pid> <name>`` where the
    process imports the solver's module.
    An audit hook cannot be taken out again, so watch only a process that is started for it.
    """

    def hook(event: str, arguments: tuple[object, ...]) -> None:
        if event == "import":
            if arguments[0] == SOLVER_MODULE:
                _write(log, f"named {os.getpid()} {_process_name()}")
            return
        host = _host(event, arguments)
        if not _this_machine(host):
            _write(log, f"outside {os.getpid()} {event} {host}")
            raise OSError(f"{REFUSED} {event} to {host}.")

    sys.addaudithook(hook)
    _write(log, f"watching {os.getpid()} {os.getppid()}")


def guarded(folder: Path, log: Path) -> dict[str, str]:
    """Return the environment to add for a Python process that is watched with all it starts.

    Parameters
    ----------
    folder
        A folder of the caller's own, which takes the module that Python imports at its start.
    """
    (folder / "sitecustomize.py").write_text(_SITECUSTOMIZE, encoding="utf-8")
    paths = [str(folder), *filter(None, [os.environ.get("PYTHONPATH")])]
    return {
        "PYTHONPATH": os.pathsep.join(paths),
        LOG_VARIABLE: str(log),
        **dict.fromkeys(_PROXIES, ""),
    }


# The host that the event names, or None where it names none. An address that is no tuple is the
# path of a local socket, and a socket already connected gives no address.
def _host(event: str, arguments: tuple[object, ...]) -> str | None:
    held: object = None
    if event in _OF_A_HOST:
        held = arguments[0]
    elif event in _TO_AN_ADDRESS:
        address = arguments[_TO_AN_ADDRESS[event]]
        held = address[0] if isinstance(address, tuple) else None
    if isinstance(held, bytes | bytearray):
        held = held.decode("utf-8", "replace")
    return None if held is None else str(held)


def _this_machine(host: str | None) -> bool:
    if not host or host == "localhost" or host == socket.gethostname():
        return True
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False
    mapped = getattr(address, "ipv4_mapped", None)
    address = mapped or address
    return address.is_loopback or address.is_unspecified


def _process_name() -> str:
    module = sys.modules.get("multiprocessing.process")
    return "MainProcess" if module is None else str(module.current_process().name)


# One write to a file opened for appending, so that the lines of two processes never mix. Windows
# appends by a seek and then a write, so there each writer first takes a lock on the log's first
# byte, which is where a descriptor just opened stands.
def _write(log: Path, line: str) -> None:
    flags = os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_BINARY", 0)
    descriptor = os.open(log, flags, 0o600)
    try:
        if sys.platform == "win32":  # pragma: no cover - the Windows runners
            msvcrt.locking(descriptor, msvcrt.LK_LOCK, 1)
        os.write(descriptor, f"{line}\n".encode())
        if sys.platform == "win32":  # pragma: no cover - the Windows runners
            os.lseek(descriptor, 0, os.SEEK_SET)
            msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
    finally:
        os.close(descriptor)
