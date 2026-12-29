"""What a project's results report: a problem of an entry, and a dataset's residuals."""

from __future__ import annotations

from dataclasses import dataclass

from nanopnp.post.datasets import Residuals


@dataclass(frozen=True)
class ResultsProblem:
    """One thing wrong with the results: an entry's id or a definition's name, and what."""

    where: str
    message: str


@dataclass(frozen=True)
class DatasetResiduals:
    """A measured file's residuals against one line of a sweep a global group draws.

    Parameters
    ----------
    dataset, sweep
        The ids of the dataset entry and the sweep entry.
    line
        The line's values of the sweep's other axes, as the plot labels it; empty for the one.
    """

    dataset: str
    sweep: str
    line: str
    residuals: Residuals
