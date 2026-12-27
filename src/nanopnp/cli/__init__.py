"""Command-line entry points (IF-02)."""

from __future__ import annotations

import argparse
import os
import select
import sys
import traceback
from contextlib import suppress
from typing import TYPE_CHECKING

from nanopnp.cli.common import _configure_logging
from nanopnp.cli.parser import build_parser
from nanopnp.cli.workbench import _env
from nanopnp.core.errors import EXIT_OK, EXIT_PIPE, EXIT_UNEXPECTED, classify

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Sequence

__all__ = ["build_parser", "main"]


def main(argv: Sequence[str] | None = None) -> int:
    """Run the ``nanopnp`` command-line interface and return its process exit status."""
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as ended:
        # A help text or the version is still in the buffer.
        with suppress(OSError):
            if not ended.code and not _flushed():
                return EXIT_PIPE
        raise

    if args.command is None:
        args.parser = parser
        args.command, args.handler = ("--env", _env) if args.env_flag else ("--help", _help)

    # Separate destinations before and after the subcommand: a shared one would collapse
    # `-vv run -v` to one level.
    try:
        _configure_logging(args.verbose + getattr(args, "subcommand_verbose", 0), args.log_file)
    except OSError as error:
        parser.error(f"--log-file {args.log_file} cannot be written: {error.strerror}.")
    if args.command == "reproduce" and args.tolerance is None:
        from nanopnp.api.reproduce import DEFAULT_TOLERANCE

        args.tolerance = DEFAULT_TOLERANCE

    threads = getattr(args, "threads", None)
    if threads is not None:
        from nanopnp.sweep.run import THREAD_VARIABLES

        for var in THREAD_VARIABLES:
            os.environ[var] = str(threads)

    handler = args.handler
    try:
        code: int = handler(args)
        if not _flushed():
            # A member that failed keeps its own code, which a job array branches on.
            return code or EXIT_PIPE
    except SystemExit:
        raise
    except BaseException as error:
        if isinstance(error, BrokenPipeError) and _reader_gone():
            return EXIT_PIPE
        code = classify(error)
        if args.traceback:
            traceback.print_exc(file=sys.stderr)
            # The clauses the refusal enforces, for a developer; the plain message names none.
            rule = getattr(error, "rule", ())
            if rule:
                print(f"nanopnp {args.command}: rule {', '.join(rule)}", file=sys.stderr)
        else:
            # Ctrl-C raises an exception with no words of its own.
            words = str(error) or (
                "The command was interrupted." if isinstance(error, KeyboardInterrupt) else ""
            )
            print(f"nanopnp {args.command}: {words}", file=sys.stderr)
            if code == EXIT_UNEXPECTED:
                print(
                    f"nanopnp {args.command}: The error {type(error).__name__} is unexpected. "
                    "Run the command again with --traceback.",
                    file=sys.stderr,
                )
        return code
    return code


def _help(args: argparse.Namespace) -> int:
    args.parser.print_help()
    return EXIT_OK


def _flushed() -> bool:
    # Flushed here rather than at the interpreter's exit, whose failure no handler sees.
    if sys.stdout is None or not hasattr(select, "poll"):  # closed by the caller, or Windows
        return True
    try:
        sys.stdout.flush()
    except BrokenPipeError:
        if not _reader_gone():
            raise
        return False
    return True


def _reader_gone() -> bool:
    # Asked of the output itself: a pipe to a child process breaks with the same error.
    if not hasattr(select, "poll"):  # Windows, where a closed pipe is another error
        return False
    try:
        output = sys.stdout.fileno()
    except (AttributeError, OSError):  # no output, or one that is no file
        return False
    watch = select.poll()
    watch.register(output, select.POLLOUT)
    if not any(event & (select.POLLERR | select.POLLHUP) for _, event in watch.poll(0)):
        return False
    # The interpreter flushes once more as it exits, into a place that takes it.
    os.dup2(os.open(os.devnull, os.O_WRONLY), output)
    return True


if __name__ == "__main__":  # pragma: no cover - run as a script, never imported by a test
    sys.exit(main())
