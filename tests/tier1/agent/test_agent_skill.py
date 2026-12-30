"""The skill: its format, the commands it shows, and its copies (VER-141)."""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path

import pytest
import yaml

from nanopnp.agent.skill import skill_folder
from nanopnp.cli import main
from nanopnp.cli.parser import build_parser
from nanopnp.core.errors import EXIT_CASE, EXIT_MEANINGS, EXIT_PIPE, EXIT_USAGE
from tests.tier1.agent.test_agent_actions import tree

SKILL = skill_folder() / "SKILL.md"
COPY = Path("nanopnp/SKILL.md")


@pytest.fixture
def places(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, Path]:
    """Return a working folder and a home folder, both empty."""
    here, home = tmp_path / "here", tmp_path / "home"
    here.mkdir()
    home.mkdir()
    monkeypatch.chdir(here)
    # Windows reads the second.
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    return here, home


def _parses(line: str) -> bool:
    words = shlex.split(line)
    try:
        build_parser().parse_args(words[1:])
    except SystemExit:
        return False
    return words[0] == "nanopnp"


def test_ver141_d_the_front_matter_meets_the_format() -> None:
    _, front, body = SKILL.read_text(encoding="utf-8").split("---\n", 2)
    held = yaml.safe_load(front)
    assert set(held) == {"name", "description", "license"}
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", held["name"])
    assert len(held["name"]) <= 64
    assert held["name"] == skill_folder().name
    assert 0 < len(held["description"]) <= 1024
    assert body.strip()


def test_ver141_d_each_command_line_that_the_skill_shows_parses() -> None:
    text = SKILL.read_text(encoding="utf-8")
    blocks = re.findall(r"^```console\n(.*?)^```$", text, re.MULTILINE | re.DOTALL)
    assert len(blocks) == text.count("```") / 2
    shown = [line for block in blocks for line in block.splitlines()]
    assert len(shown) > 10
    assert [line for line in shown if not _parses(line)] == []
    assert not _parses("nanopnp project vanish my-project")
    # A command named in a sentence may leave out what it takes, so its help is asked for.
    for named in set(re.findall(r"`(nanopnp [^`]+)`", re.sub(r"\s+", " ", text))):
        with pytest.raises(SystemExit) as ended:
            build_parser().parse_args([*shlex.split(named)[1:], "--help"])
        assert not ended.value.code, named


def test_ver141_d_the_skill_gives_each_exit_code_that_a_command_can_end_with() -> None:
    rows = re.findall(r"^\| (\d+) \|", SKILL.read_text(encoding="utf-8"), re.MULTILINE)
    # The last is seen by no caller but the shell of a pipe.
    assert {int(row) for row in rows} == set(EXIT_MEANINGS) - {EXIT_PIPE}


def test_ver141_e_with_no_option_the_places_are_listed_and_nothing_is_written(
    places: tuple[Path, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    here, home = places
    assert main(["agent", "skill", "--json"]) == 0
    found = json.loads(capsys.readouterr().out)["places"]
    assert [Path(each["folder"]) for each in found] == [
        base / folder / "skills" / "nanopnp"
        for folder in (".claude", ".agents")
        for base in (here, home)
    ]
    assert {each["holds"] for each in found} == {"absent"}
    for alone in ("--user", "--force"):
        with pytest.raises(SystemExit) as refused:
            main(["agent", "skill", alone])
        assert refused.value.code == EXIT_USAGE
    assert list(here.iterdir()) == list(home.iterdir()) == []


@pytest.mark.parametrize(
    ("options", "at_home", "skills"),
    [
        (["--claude"], False, ".claude/skills"),
        (["--claude", "--user"], True, ".claude/skills"),
        (["--agents"], False, ".agents/skills"),
        (["--agents", "--user"], True, ".agents/skills"),
        (["--to", "of my own"], False, "of my own"),
        (["--to", "~/of my own"], True, "of my own"),
    ],
)
def test_ver141_e_a_copy_is_byte_for_byte_and_one_that_differs_stays_until_forced(
    places: tuple[Path, Path],
    options: list[str],
    at_home: bool,
    skills: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    here, home = places
    command = ["agent", "skill", "--json", *options]
    file = places[at_home] / skills / COPY

    def did() -> str:
        said = json.loads(capsys.readouterr().out)
        assert Path(said["folder"]) == file.parent
        return str(said["did"])

    assert main(command) == 0
    assert did() == "written"
    assert file.read_bytes() == SKILL.read_bytes()
    assert len(tree(here)) + len(tree(home)) == 1
    assert main(command) == 0
    assert did() == "unchanged"

    file.write_bytes(b"the user's own words\n")
    assert main(command) == EXIT_CASE
    assert "--force" in capsys.readouterr().err
    assert file.read_bytes() == b"the user's own words\n"
    assert main([*command, "--force"]) == 0
    assert did() == "replaced"
    assert file.read_bytes() == SKILL.read_bytes()
