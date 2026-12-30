"""The argument parser, assembled from the command modules."""

from __future__ import annotations

import argparse
from pathlib import Path

from nanopnp.cli import agent, building, models, running, sweeping, validating, workbench
from nanopnp.core.public import __version__

_DESCRIPTION = (
    # IF-02
    "The nanopnp command runs, sweeps and validates cases, and opens the workbench."
)


def build_parser() -> argparse.ArgumentParser:
    """Return the argument parser, importing nothing a subcommand does not need."""
    parser = argparse.ArgumentParser(prog="nanopnp", description=_DESCRIPTION)
    parser.add_argument("--version", action="version", version=f"nanopnp {__version__}")
    parser.add_argument(
        "--env",
        action="store_true",
        dest="env_flag",
        help="Report the resolved environment and data locations, as 'nanopnp env' does.",
    )
    parser.add_argument(
        "--json", action="store_true", default=False, help="Write the result to stdout as JSON."
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        dest="verbose",
        help="Log at INFO, or at DEBUG when given twice. Log records go to stderr.",
    )
    parser.add_argument(
        "--log-file", type=Path, default=None, help="Also write log records to this file."
    )
    parser.add_argument(
        "--traceback",
        action="store_true",
        default=False,
        # QR-12
        help="Print the traceback of a failure. It is suppressed by default, because a gate "
        "abort's diagnostic is the message.",
    )
    subparsers = parser.add_subparsers(dest="command")

    running.register(subparsers)
    building.register(subparsers)
    sweeping.register(subparsers)
    validating.register(subparsers)
    workbench.register(subparsers)
    models.register(subparsers)
    agent.register(subparsers)

    return parser
