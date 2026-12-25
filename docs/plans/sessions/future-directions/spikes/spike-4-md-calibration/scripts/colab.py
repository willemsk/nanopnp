"""A client of the hosted Colab API that redacts every token before anything is printed."""

from __future__ import annotations

import base64
import json
import os
import re
import stat
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

BASE = "https://colaboratory.googleapis.com"
PROJECT = "nanopnp-colab"
PREFIX = "nanopnp-s4-"
SECRETS = Path.home() / ".cache" / "nanopnp-s4"

_JWT = re.compile(r"eyJ[A-Za-z0-9_\-]{8,}(?:\.[A-Za-z0-9_\-]+){0,2}")
_GOOGLE = re.compile(r"(?:ya29\.|1//|GOCSPX-)[A-Za-z0-9_\-./]+")
_FIELD = re.compile(r'(?i)("(?:[a-z_]*token|client_secret|client_id)"\s*:\s*")[^"]+(")')


class ColabError(RuntimeError):
    """An error the API returned, with its text redacted."""


def redact(value: Any) -> Any:  # noqa: ANN401
    """Return ``value`` with every JWT, Google token and token field replaced."""
    if isinstance(value, str):
        value = _JWT.sub("<redacted>", value)
        value = _GOOGLE.sub("<redacted>", value)
        return _FIELD.sub(r"\1<redacted>\2", value)
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, dict):
        return {
            key: "<redacted>"
            if isinstance(item, str) and re.search(r"(?i)token|secret", key)
            else redact(item)
            for key, item in value.items()
        }
    return value


def _write_secret(path: Path, text: str) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, stat.S_IRUSR | stat.S_IWUSR)
    with os.fdopen(fd, "w") as handle:
        handle.write(text)


def access_token() -> str:
    """Return a live access token, renewed from the environment's credential when it is old."""
    path = SECRETS / "access.json"
    if path.exists():
        held = json.loads(path.read_text())
        if held["expires"] - time.time() > 300:
            return str(held["token"])
    credential = json.loads(os.environ["NANOPNP_COLAB_ADC"])
    body = urllib.parse.urlencode(
        {
            "client_id": credential["client_id"],
            "client_secret": credential["client_secret"],
            "refresh_token": credential["refresh_token"],
            "grant_type": "refresh_token",
        }
    ).encode()
    request = urllib.request.Request("https://oauth2.googleapis.com/token", data=body)
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            answer = json.loads(reply.read())
    except urllib.error.HTTPError as error:
        raise ColabError(f"token exchange: {error.code} {redact(error.read().decode())}") from None
    _write_secret(
        path,
        json.dumps(
            {"token": answer["access_token"], "expires": time.time() + answer["expires_in"]}
        ),
    )
    return str(answer["access_token"])


def send(
    url: str,
    method: str = "GET",
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 120,
) -> bytes:
    """Send one request and return the reply's bytes; an error's text is redacted."""
    request = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            data: bytes = reply.read()
            return data
    except urllib.error.HTTPError as error:
        text = str(redact(error.read().decode(errors="replace")))[:2000]
        where = urllib.parse.urlsplit(url).path
        raise ColabError(f"{method} {where}: {error.code} {text}") from None


def _google_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {access_token()}", "x-goog-user-project": PROJECT}


def rest(path: str, method: str = "GET") -> Any:  # noqa: ANN401
    """Call a REST method of the API and return its JSON, tokens included: do not print it."""
    for attempt in range(4):
        try:
            data = send(f"{BASE}{path}", method, headers=_google_headers())
            return json.loads(data) if data.strip() else {}
        except ColabError as error:
            if "serviceusage" in str(error) and attempt < 3:
                time.sleep(20)
                continue
            raise
    raise AssertionError


def mcp(method: str, params: dict[str, Any], timeout: float = 660) -> Any:  # noqa: ANN401
    """Call the MCP endpoint and return the ``result``, tokens included: do not print it."""
    payload = {"jsonrpc": "2.0", "id": str(uuid.uuid4()), "method": method, "params": params}
    headers = _google_headers() | {
        "content-type": "application/json",
        "accept": "application/json, text/event-stream",
    }
    data = send(f"{BASE}/mcp", "POST", json.dumps(payload).encode(), headers, timeout).decode()
    if data.lstrip().startswith("{"):
        answer = json.loads(data)
    else:
        events = [line[5:].strip() for line in data.splitlines() if line.startswith("data:")]
        answer = json.loads(events[-1])
    if "error" in answer:
        raise ColabError(str(redact(json.dumps(answer["error"]))))
    return answer["result"]


def tool(name: str, arguments: dict[str, Any], timeout: float = 660) -> Any:  # noqa: ANN401
    """Call an MCP tool and return its structured content, tokens included: do not print it."""
    result = mcp("tools/call", {"name": name, "arguments": arguments}, timeout)
    if result.get("isError"):
        raise ColabError(str(redact(json.dumps(result.get("content"))))[:2000])
    return result.get("structuredContent", {})


def runtimes() -> list[dict[str, Any]]:
    """Return every runtime the account lists, redacted."""
    listed = rest("/v1beta/runtimes")
    found = listed.get("runtimes", [])
    if listed.get("nextPageToken"):
        raise ColabError("the list of runtimes has a second page, which this client does not read")
    return [redact(item) for item in found]


def full_name(runtime: str) -> str:
    """Return the resource name of a runtime this spike created; refuse any other."""
    short = runtime.rsplit("/", 1)[-1]
    if not short.startswith(PREFIX):
        raise ColabError(f"{short} is not a runtime of this spike")
    return f"runtimes/{short}"


def create(suffix: str, accelerator: str = "T4", request_id: str | None = None) -> dict[str, Any]:
    """Create a GPU runtime and return it, redacted; repeat the request while it is being made."""
    short = f"{PREFIX}{suffix}"
    arguments = {
        "runtime": {
            "runtimeSpec": {
                "variant": "VARIANT_GPU",
                "accelerator": accelerator,
                "shape": "SHAPE_STANDARD",
            }
        },
        "requestId": request_id or str(uuid.uuid4()),
        "runtimeId": short,
    }
    for _ in range(10):
        try:
            return dict(redact(tool("create_runtime", arguments)))
        except ColabError as error:
            if "DEADLINE_EXCEEDED" not in str(error):
                raise
            time.sleep(5)
    raise ColabError(f"{short} was still being created after ten calls")


def delete(runtime: str) -> None:
    """Delete one of this spike's runtimes."""
    rest(f"/v1beta/{full_name(runtime)}", "DELETE")


def proxy(runtime: str) -> tuple[str, dict[str, str]]:
    """Return the runtime's file URL and the header that opens it: do not print either."""
    path = SECRETS / f"{runtime.rsplit('/', 1)[-1]}.json"
    if path.exists():
        held = json.loads(path.read_text())
        if time.time() - held["at"] < 1800:
            return held["url"], {"X-Colab-Runtime-Proxy-Token": held["token"]}
    info = rest(f"/v1beta/{full_name(runtime)}")["connectionInfo"]
    _write_secret(path, json.dumps({"url": info["url"], "token": info["token"], "at": time.time()}))
    return info["url"], {"X-Colab-Runtime-Proxy-Token": info["token"]}


def upload(runtime: str, local: Path, remote: str) -> None:
    """Copy one local file to ``remote``, a path under the runtime's ``/content``."""
    url, headers = proxy(runtime)
    body = {
        "type": "file",
        "format": "base64",
        "content": base64.b64encode(local.read_bytes()).decode(),
    }
    target = f"{url.rstrip('/')}/api/contents/{urllib.parse.quote(remote)}"
    send(target, "PUT", json.dumps(body).encode(), headers | {"content-type": "application/json"})


def download(runtime: str, remote: str) -> bytes:
    """Return the bytes of ``remote``, an absolute path on the runtime."""
    url, headers = proxy(runtime)
    return send(
        f"{url.rstrip('/')}/files/{urllib.parse.quote(remote.lstrip('/'))}",
        headers=headers,
        timeout=600,
    )


def session(runtime: str) -> str:
    """Create a session on a runtime and return its name."""
    made = tool("create_session", {"parent": full_name(runtime), "session": {}})
    return str(made["name"])


def execute(
    name: str, code: str, execution_id: str | None = None, timeout: float = 660
) -> dict[str, Any]:
    """Run code in a session, or reattach to ``execution_id``; return the redacted result."""
    arguments = {
        "session": name,
        "code": code,
        "executionId": execution_id or str(uuid.uuid4()),
    }
    return dict(redact(tool("execute_code", arguments, timeout)))


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else "list"
    if command == "list":
        print(json.dumps(runtimes(), indent=1))
    elif command == "tools":
        print(json.dumps(redact(mcp("tools/list", {})), indent=1))
    elif command == "get":
        print(json.dumps(redact(rest(sys.argv[2])), indent=1))
    elif command == "delete":
        delete(sys.argv[2])
        print("deleted", sys.argv[2])
    else:
        raise SystemExit(f"unknown command {command}")
