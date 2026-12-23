"""The scripts that run a planned sweep on a cluster: a Slurm submission, or one plain script."""

from __future__ import annotations

import re
import shlex
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.core.errors import InvalidValueError
from nanopnp.sweep.run import THREAD_VARIABLES

if TYPE_CHECKING:
    from nanopnp.sweep.plan import SweepPlan

__all__ = ["ARRAY_SIZE", "CONCURRENCY", "TIME_LIMIT", "directive", "shell", "slurm"]

ARRAY_SIZE = 1000
"""The tasks of one job array at most: under Slurm's own default limit, ``MaxArraySize`` 1001."""

CONCURRENCY = 64
"""The points a Slurm script runs at once at most."""

TIME_LIMIT = "02:00:00"
"""The wall-clock limit of each Slurm job."""

LOGS_DIRNAME = "slurm-logs"

# sbatch reads a directive's value to the end of the line with no shell quoting, and expands
# %-patterns in file names, so a value that needs quoting cannot be passed at all.
_UNPASSABLE = re.compile(r"[\s'\"#%]|[^\x20-\x7e]")

_OPTION = re.compile(r"(?:--)?([a-z][a-z0-9-]*)(?:=(.+))?", re.DOTALL)

_PINNED = f"export {' '.join(f'{name}=1' for name in THREAD_VARIABLES)}"

# sbatch --parsable prints "<job>;<cluster>" where a cluster is named, which no dependency takes.
_NUMBER = "previous=${previous%%;*}"

_HERE = (
    "# The paths below are those of the computer this file was written on: write it where it runs."
)


def directive(key: str, value: str) -> str:
    """Return ``value`` for an ``#SBATCH`` line.

    Raises
    ------
    InvalidValueError
        ``sbatch`` would not read the value as written.
    """
    found = _UNPASSABLE.search(value)
    if found is not None:
        held = "a space" if found.group().isspace() else f"the character {found.group()}"
        raise InvalidValueError(
            f"{key} cannot be {value} in a Slurm script, because it holds {held}. Slurm reads "
            "such a line to its end with no quoting. Give a value without spaces, quotes, # or %."
        )
    return value


def slurm(  # noqa: PLR0913
    plan: SweepPlan,
    plan_file: Path,
    *,
    store: Path,
    runs: Path | None = None,
    workdir: Path,
    out: Path,
    time: str = TIME_LIMIT,
    concurrency: int = CONCURRENCY,
    array_size: int = ARRAY_SIZE,
    directives: Sequence[str] = (),
) -> dict[Path, str]:
    """Return a Slurm submission of a plan, by file: the script to run and the two jobs it submits.

    Each wave goes in as job arrays, every array after the one before, and the job that collects
    the dataset after the last.

    Parameters
    ----------
    runs
        The folder that keeps the run folders; None for the store's own.
    out
        The submission script; the two jobs are written beside it.
    time
        The wall-clock limit of each job.
    concurrency
        The points run at once at most.
    array_size
        The tasks of one job array at most; a larger wave is submitted as several arrays.
    directives
        Further ``sbatch`` options for both jobs, such as ``account=my-project``.

    Raises
    ------
    InvalidValueError
        A value cannot stand in an ``#SBATCH`` line, or a count is under 1.
    """
    for name, count in (("concurrency", concurrency), ("array size", array_size)):
        if count < 1:
            raise InvalidValueError(f"The {name} is {count}. It must be at least 1.")
    out = out.resolve()
    member, collector = (out.with_suffix(f".{job}.sbatch") for job in ("member", "collect"))
    logs = workdir.resolve() / LOGS_DIRNAME
    folder = directive("--output", str(logs))
    # A job's name is only its label, so what sbatch cannot read in it is no reason to refuse.
    label = _UNPASSABLE.sub("-", plan.name)
    shared = [
        f"#SBATCH --chdir={directive('--chdir', str(workdir.resolve()))}",
        "#SBATCH --cpus-per-task=1",
        f"#SBATCH --time={directive('--time', time)}",
        *(f"#SBATCH --{_option(each)}" for each in directives),
    ]
    run = _run_command(plan_file, store=store, runs=runs)
    collect = _collect_command(plan_file, store=store)
    submission = [
        "#!/bin/bash",
        f"# Submit the {len(plan.points)} points of the sweep {label}, wave by wave, then collect.",
        _HERE,
        "set -euo pipefail",
        _PINNED,
        f"mkdir -p {shlex.quote(str(logs))}",
        "previous=",
    ]
    for wave, first, size in _arrays(plan, array_size):
        # Each array counts from 0, since Slurm refuses a task index at its limit or above; the
        # first point's index is exported beside it. "afterany" and not "afterok": a point that
        # fails is a result, and those after it then run the full ladder.
        submission += [
            f"# wave {wave}: points {first} to {first + size - 1}",
            f"previous=$(sbatch --parsable --array=0-{size - 1}%{concurrency} "
            f"--export=ALL,WAVE_FIRST={first} "
            f"${{previous:+--dependency=afterany:$previous}} {shlex.quote(str(member))})",
            _NUMBER,
        ]
    submission += [
        f"previous=$(sbatch --parsable --dependency=afterany:$previous "
        f"{shlex.quote(str(collector))})",
        _NUMBER,
        'echo "Submitted. The last job, $previous, collects the dataset."',
    ]
    return {
        out: _text(submission),
        member: _text(
            [
                "#!/bin/bash",
                f"#SBATCH --job-name={label}",
                *shared,
                f"#SBATCH --output={folder}/%x-%A_%a.out",
                "# One point of the sweep. WAVE_FIRST, set by the submission script, is the index",
                "# of the array's first point, and the job's exit code is the point's own.",
                _HERE,
                _PINNED,
                f'exec {run} --index "$((WAVE_FIRST + SLURM_ARRAY_TASK_ID))"',
            ]
        ),
        collector: _text(
            [
                "#!/bin/bash",
                f"#SBATCH --job-name={label}-collect",
                *shared,
                f"#SBATCH --output={folder}/%x-%j.out",
                "# The sweep's dataset, once every point has ended.",
                _HERE,
                _PINNED,
                f"exec {collect}",
            ]
        ),
    }


def shell(
    plan: SweepPlan,
    plan_file: Path,
    *,
    store: Path,
    runs: Path | None = None,
    workdir: Path,
    out: Path,
    workers: int = 1,
) -> dict[Path, str]:
    """Return one script, by its file, that runs a plan wave by wave and collects the dataset.

    A wave that fails does not stop the next, and the script ends with the last failure's code.

    Parameters
    ----------
    runs
        The folder that keeps the run folders; None for the store's own.
    workers
        The points run at once; the variable ``WORKERS`` overrides it where the script runs.

    Raises
    ------
    InvalidValueError
        The count of workers is under 1.
    """
    if workers < 1:
        raise InvalidValueError(f"The count of workers is {workers}. It must be at least 1.")
    run = _run_command(plan_file, store=store, runs=runs)
    lines = [
        "#!/bin/bash",
        f"# Run the {len(plan.points)} points of a sweep, wave by wave, then collect the dataset.",
        _HERE,
        _PINNED,
        f"cd {shlex.quote(str(workdir.resolve()))} || exit",
        f"WORKERS=${{WORKERS:-{workers}}}",
        "status=0",
    ]
    for wave, (first, last) in enumerate(plan.waves()):
        lines += [
            f"# wave {wave}: points {first} to {last - 1}",
            f'{run} --wave {wave} --workers "$WORKERS" || status=$?',
        ]
    lines += [
        f"{_collect_command(plan_file, store=store)} || status=$?",
        'exit "$status"',
    ]
    return {out.resolve(): _text(lines)}


def _option(written: str) -> str:
    # An sbatch option as the user gives it, with or without its two dashes.
    found = _OPTION.fullmatch(written.strip())
    if found is None:
        raise InvalidValueError(
            f"{written or 'An empty text'} is not an option of sbatch. Give its long name and "
            "its value, such as account=my-project."
        )
    key, value = found.group(1), found.group(2)
    return key if value is None else f"{key}={directive(f'--{key}', value)}"


def _arrays(plan: SweepPlan, size: int) -> Iterator[tuple[int, int, int]]:
    for wave, (first, last) in enumerate(plan.waves()):
        for start in range(first, last, size):
            yield wave, start, min(size, last - start)


def _run_command(plan_file: Path, *, store: Path, runs: Path | None) -> str:
    words = ["nanopnp", "sweep", "run", str(plan_file.resolve()), "--store", str(store.resolve())]
    if runs is not None:
        words += ["--runs", str(runs.resolve())]
    return shlex.join(words)


def _collect_command(plan_file: Path, *, store: Path) -> str:
    plan = str(plan_file.resolve())
    return shlex.join(
        ["nanopnp", "sweep", "collect", plan, "--store", str(store.resolve()), "--csv"]
    )


def _text(lines: Sequence[str]) -> str:
    return "\n".join(lines) + "\n"
