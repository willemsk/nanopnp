"""A project's results file reads back as written, takes in the comparisons once, and evaluates."""

from __future__ import annotations

from pathlib import Path

import pytest

from nanopnp.io.results import (
    RESULTS_FILENAME,
    ComparisonNode,
    Cut,
    FileDefinitions,
    MapGroup,
    Probe,
    ResultsFile,
    ResultsFormatError,
    RevolutionNode,
    RunNode,
    SweepNode,
    read_results,
    write_results,
)
from nanopnp.io.variables import Variable


def _every_kind(study: str, first: str, second: str) -> ResultsFile:
    return ResultsFile(
        data=[
            RunNode(id="shown", study=study),
            RunNode(id="named", label="The first run", study=study, run=first),
            SweepNode(id="bias", sweep="sweeps/absent"),
            ComparisonNode(id="tube-bias", runs=(first, second)),
            RevolutionNode(id="turned", of="shown"),
        ],
        definitions=FileDefinitions(
            shown=["space_charge"],
            own={
                "k": Variable(value=2.0, unit="1/nm"),
                "bowl": Variable(expression="k*r**2 + z", unit="nm"),
            },
        ),
        probes=[Probe(id="p1", r_nm=0.0, z_nm=0.0)],
        cuts=[Cut(id="c1", axis="r", at_nm=0.0)],
        quantities=["current_A", "conductance_S"],
        plot_groups=[
            MapGroup(id="tube-bias", data="tube-bias", view="difference", range=(-0.1, 0.1)),
        ],
    )


def test_ver109_a_the_results_file_reads_back_as_written_and_writes_the_same_bytes(
    tmp_path: Path,
) -> None:
    written = _every_kind("run-probe", "runs/run-probe/aaaa", "runs/run-probe/bbbb")
    target = write_results(tmp_path, written)
    first = target.read_bytes()
    assert read_results(tmp_path) == written
    write_results(tmp_path, read_results(tmp_path) or ResultsFile())
    assert target.read_bytes() == first


def test_ver109_d_a_results_file_of_another_schema_is_refused_naming_the_file(
    tmp_path: Path,
) -> None:
    target = tmp_path / RESULTS_FILENAME
    target.write_text("schema: nanopnp/results/v0.1\n", encoding="utf-8")
    with pytest.raises(ResultsFormatError, match=r"nanopnp/results/v0\.1") as refused:
        read_results(tmp_path)
    assert refused.value.file == str(target)
    assert read_results(tmp_path / "none") is None
