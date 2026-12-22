"""The QA agent's driver walks a scenario: it serves, reads, acts, files, records and stops."""

from __future__ import annotations

import json
import os
import re
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from tests import REPOSITORY
from tests.gui.gui_server import require_front_end, require_views

TOOL = REPOSITORY / "tools" / "qa-agent"
SCENARIO = "02-values-and-refusals"
VERB_WAIT_S = 120

# The driver launches a browser of its own, in a process that cannot skip the test. The suite's
# `browser` fixture skips first where none launches, or fails under NANOPNP_REQUIRE_BROWSER=1.
pytestmark = pytest.mark.usefixtures("browser")


def _wheel_or_skip() -> None:
    if list((REPOSITORY / "tools" / "comment-mode" / "dist").glob("*.whl")):
        return
    message = "Comment Mode's wheel is not built: run `uv run just web`"
    if os.environ.get("NANOPNP_REQUIRE_BROWSER") == "1":
        pytest.fail(f"NANOPNP_REQUIRE_BROWSER=1 and {message}")
    pytest.skip(message)


# A verb as Claude Code runs it: the guard first, then the command where the guard approved it.
def _driver(feedback: Path) -> Callable[..., str]:
    environment = {**os.environ, "NANOPNP_FEEDBACK": str(feedback)}
    # The agent's shell is a user's. CI's UV_LOCKED is not in it, and uv refuses that with --frozen.
    shell = {name: value for name, value in environment.items() if name != "UV_LOCKED"}

    def run(arguments: str, refused: bool = False) -> str:
        command = f"uv run --frozen tools/qa-agent/qa.py {arguments}"
        call = {"tool_name": "Bash", "tool_input": {"command": command}, "agent_type": "np-qa"}
        vetted = subprocess.run(
            ["sh", str(TOOL / "guard.sh"), "claude"],
            input=json.dumps({**call, "cwd": str(REPOSITORY)}),
            env=environment,
            cwd=REPOSITORY,
            capture_output=True,
            text=True,
            timeout=VERB_WAIT_S,
            check=True,
        )
        assert '"allow"' in vetted.stdout, vetted.stdout
        done = subprocess.run(
            ["sh", "-c", command],
            env=shell,
            cwd=REPOSITORY,
            capture_output=True,
            text=True,
            timeout=VERB_WAIT_S,
            check=False,
        )
        assert (done.returncode != 0) is refused, done.stdout + done.stderr
        return done.stdout

    return run


def _begun(driver: Callable[..., str]) -> str:
    begun = driver("begin 02")
    run = re.search(r"^run: (qa-\S+)$", begun, re.MULTILINE)
    assert run is not None, begun
    return run[1]


@pytest.mark.skipif(os.name == "nt", reason="the QA agent runs on Linux and macOS")
def test_a_walk_reads_the_page_files_a_finding_in_its_bundle_and_leaves_no_process(
    tmp_path: Path,
) -> None:
    require_front_end()
    require_views()
    _wheel_or_skip()
    driver = _driver(tmp_path)
    run = _begun(driver)
    at = f"{run} 02"
    folder = tmp_path / run / SCENARIO
    try:
        assert f"{SCENARIO} is ready" in driver(f"serve {at} --state charged-tube")
        session = json.loads((folder / "session.json").read_text(encoding="utf-8"))
        driver(f"press {at} Control+Alt+4")
        driver(f"click {at} '[data-tool-row*=\"electrolyte\"]'")
        box = "'role=textbox[name=\"Concentration\"]'"
        driver(f"fill {at} {box} abc")
        assert "abc is not a number" in driver(f"read {at} --of '[data-region=\"properties\"]'")
        driver(f"fill {at} {box} 0.5")
        driver(f"wait {at} 'text=/is not a number/' --gone")
        # A selector that names several elements is refused with their list, never clicked.
        assert "strict mode violation" in driver(f"click {at} '[data-tool-row]'", refused=True)
        filed = driver(f"file {at} {box} --tag ux --text 'What I saw; 1 > 0.'")
        picture = re.search(r"^picture: (.+)$", driver(f"look {at}"), re.MULTILINE)
        assert picture is not None and Path(picture[1]).read_bytes().startswith(b"\x89PNG")
    finally:
        driver(f"stop {at}")
    # The session waits for the workbench it started, so an ended one has no process left.
    with pytest.raises(ProcessLookupError):
        os.kill(session["workbench"], 0)
    bundle = Path(filed.split("filed in ")[1].splitlines()[0])
    capture = json.loads((bundle / "session.json").read_text(encoding="utf-8"))["captures"][0]
    assert [(each["tag"], each["text"]) for each in capture["annotations"]] == [
        ("ux", "What I saw; 1 > 0.")
    ]
    assert capture["annotations"][0]["anchor"]["field"] == "electrolyte.concentration_M"
    driver(f"grade {at} --functional PASS --physical PASS --look WARN --note 'Clipped labels.'")
    driver(f"finish {run}")
    summary = json.loads((tmp_path / run / "summary.json").read_text(encoding="utf-8"))
    walked = summary["scenarios"][0]
    assert (walked["status"], walked["problems"]) == ("WARN", [])
    assert [each["session"] for each in walked["bundles"]] == [bundle.name]


@pytest.mark.skipif(os.name == "nt", reason="the QA agent runs on Linux and macOS")
def test_the_agent_cannot_run_code_through_the_console_of_the_workbench_it_drives(
    tmp_path: Path,
) -> None:
    require_front_end()
    _wheel_or_skip()
    driver = _driver(tmp_path)
    at = f"{_begun(driver)} 02"
    made = tmp_path / "made"
    try:
        driver(f"serve {at} --state refused")
        driver(f"press {at} Control+K")
        search = "'role=searchbox[name=\"Search the commands\"]'"
        driver(f"fill {at} {search} 'Show console'")
        driver(f"click {at} 'role=option[name=/Show console/i]'")
        box = "'role=textbox[name=\"Python to run\"]'"
        driver(f"click {at} {box}")
        driver(f'type {at} \'open("{made}", "w")\'')
        driver(f"press {at} Enter")
        driver(f"wait {at} 'text=/runs no code/'")
    finally:
        driver(f"stop {at}")
    assert not made.exists()
