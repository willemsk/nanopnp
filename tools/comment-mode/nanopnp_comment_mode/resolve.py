"""Close a comment of a bundle: ``uv run just resolve-feedback``, which ``--help`` describes."""

from __future__ import annotations

import argparse
import sys
import typing

from nanopnp.core.errors import InvalidValueError
from nanopnp_comment_mode import bundle


def main(argv: list[str] | None = None) -> int:
    """Set one comment's status, with the commit or the reason."""
    parser = argparse.ArgumentParser(
        prog="just resolve-feedback",
        description="Set a comment's status in its bundle, and write the bundle's report again.",
    )
    parser.add_argument("session", help="The bundle's folder name, <YYYYMMDD-HHMMSS>-<title>.")
    parser.add_argument("comment", help="The capture and the comment in it, as in 2.1.")
    parser.add_argument("status", choices=typing.get_args(bundle.Status))
    parser.add_argument("note", help="The commit or the review item that settles it, or why not.")
    options = parser.parse_args(argv)
    numbers = options.comment.split(".")
    if len(numbers) != 2 or not all(each.isdecimal() for each in numbers):
        parser.error(f"{options.comment!r} is no comment; write the capture and it, as in 2.1.")
    capture, comment = map(int, numbers)
    try:
        written = bundle.close(options.session, capture, comment, options.status, options.note)
    except InvalidValueError as error:
        print(error, file=sys.stderr)
        return 1
    print(written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
