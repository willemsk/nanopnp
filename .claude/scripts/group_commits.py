"""Join a branch's neighbouring commits into one per subject, leaving its tree as it is (§8.4.4).

Usage: ``uv run .claude/scripts/group_commits.py <base> [--groups <file>] [--dry-run]``.

``<base>`` is the branch below: ``origin/main``, or for a part of a stack ``origin/<that branch>``.
Neighbours are joined where they are commits of one work item (``(WP<n> item <k>)``), of one plan,
or of the review. A bookkeeping commit (the measures, a tick, a hand-off note, a renumbering) joins
the commit before it. Commits of two authors are never joined, and no commit changes its place.

Each new commit takes the tree of the last commit it replaces, so nothing is applied again, nothing
can conflict, and every new commit is a state the branch was in. The branch moves only where the
last tree is the one it had. A new commit is signed where ``commit.gpgsign`` is set, which
``git commit-tree`` does not read.

``--groups <file>`` replaces the rule, for a change whose commits name no work item. Each line is
``<sha> <subject>``, from the oldest: the last commit of a group, and the subject of the commit
that replaces the group. The last line's commit is the branch's last, bookkeeping aside.

It prints each new commit with the number it replaces. Exit status is 1 where it refuses, and the
branch is then as it was.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

_BOOKKEEPING = re.compile(
    r"chore: (log the measures|renumber the requirement identifiers)|docs: (tick |WP\S+ hand-off)"
)
_REVIEW = re.compile(
    r"fix: close the review gaps|test: drop tests outside|docs: (code review |.*review recorded)"
)
_PLAN = re.compile(r"docs: (WP[\d.]+) (request|plan draft|implementation plan)")
_ITEM = re.compile(r"\((WP[\d.]+ item \d+)\)$")
_TRAILER = re.compile(r"[A-Za-z][A-Za-z-]*: \S")


@dataclass(frozen=True)
class Commit:
    sha: str
    author: tuple[str, str]
    date: str
    subject: str
    body: str

    @property
    def key(self) -> str | None:
        """What the commit belongs to, or None for bookkeeping."""
        if _BOOKKEEPING.match(self.subject):
            return None
        if _REVIEW.match(self.subject):
            return "the review"
        if plan := _PLAN.match(self.subject):
            return f"{plan[1]} plan"
        item = _ITEM.search(self.subject)
        return item[1] if item else self.sha


@dataclass
class Group:
    key: str | None
    commits: list[Commit]
    subject: str | None = None

    @property
    def lead(self) -> Commit:
        """The commit whose subject, author and date the group takes."""
        own = [commit for commit in self.commits if commit.key is not None] or self.commits
        for wanted in ("fix: close the review gaps", "docs: "):
            for commit in own:
                if self.key == "the review" and commit.subject.startswith(wanted):
                    return commit
                if _PLAN.match(commit.subject) and commit.subject.endswith("implementation plan"):
                    return commit
        return own[0]


def git(*arguments: str, text: str | None = None, **environment: str) -> str:
    """Run git and return its output."""
    done = subprocess.run(
        ["git", *arguments],
        input=text,
        env={**os.environ, **environment},
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        refuse(f"git {arguments[0]}: {done.stderr.strip()}")
    return done.stdout.strip("\n")


def refuse(reason: str) -> None:
    """End with the reason, the branch as it was."""
    sys.exit(f"group_commits: {reason}")


def read(base: str) -> list[Commit]:
    """Return the branch's commits past ``base``, from the oldest."""
    shown = git(
        "log",
        "--reverse",
        "--format=%H%x1f%P%x1f%an%x1f%ae%x1f%aI%x1f%s%x1f%b%x1e",
        f"{base}..HEAD",
    )
    commits = []
    for entry in filter(None, (part.strip("\n") for part in shown.split("\x1e"))):
        sha, parents, name, email, date, subject, body = entry.split("\x1f")
        if " " in parents:
            refuse(f"{sha[:8]} is a merge commit. Rebase the branch on {base} first.")
        commits.append(Commit(sha, (name, email), date, subject, body.strip()))
    return commits


def by_rule(commits: list[Commit]) -> list[Group]:
    """Join neighbours of one key and one author, and bookkeeping with what it follows."""
    groups: list[Group] = []
    for commit in commits:
        last = groups[-1] if groups else None
        if (
            last is not None
            and last.commits[-1].author == commit.author
            and (commit.key is None or last.key in (commit.key, None))
        ):
            last.key = last.key or commit.key
            last.commits.append(commit)
        else:
            groups.append(Group(commit.key, [commit]))
    return groups


def by_file(commits: list[Commit], file: Path) -> list[Group]:
    """Cut the commits where the file's lines say."""
    left = list(commits)
    groups: list[Group] = []
    for line in filter(None, (line.strip() for line in file.read_text("utf-8").splitlines())):
        sha, _, subject = line.partition(" ")
        ends = [k for k, commit in enumerate(left) if commit.sha.startswith(sha)]
        if len(sha) < 7 or len(ends) != 1 or not subject:
            refuse(f"no single commit after the group before it, or no subject: {line}")
        groups.append(Group("named", left[: ends[0] + 1], subject))
        left = left[ends[0] + 1 :]
    if not groups or any(commit.key is not None for commit in left):
        refuse(f"{file} leaves out {len(left)} commits, the first {left[0].subject!r}")
    groups[-1].commits.extend(left)
    for group in groups:
        if len({commit.author for commit in group.commits}) > 1:
            refuse(f"the group {group.subject!r} holds commits of two authors")
    return groups


def split(body: str) -> tuple[str, list[str]]:
    """Return a body without its closing trailers, and the trailers."""
    text, _, last = body.rpartition("\n\n")
    lines = last.splitlines()
    if lines and all(_TRAILER.match(line) for line in lines):
        return text.strip(), lines
    return body, []


def message(group: Group) -> str:
    """Return the group's message: its lead's, then each other commit's, then every trailer once."""
    lead = group.lead
    subject = group.subject or lead.subject
    text, trailers = split(lead.body)
    parts = [subject, text]
    for commit in group.commits:
        other, more = split(commit.body)
        trailers += [line for line in more if line not in trailers]
        if commit is not lead and commit.key is not None:
            parts += ["" if commit.subject == subject else f"* {commit.subject}", other]
    if group.subject and lead.subject != subject:
        parts.insert(1, f"* {lead.subject}")
    return "\n\n".join(filter(None, [*parts, "\n".join(trailers)])) + "\n"


def main() -> None:
    """Group the branch's commits."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("base")
    parser.add_argument("--groups", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    arguments = parser.parse_args()

    branch = git("symbolic-ref", "HEAD")
    if git("status", "--porcelain"):
        refuse("the tree is not clean.")
    if git("merge-base", arguments.base, "HEAD") != git(
        "rev-parse", f"{arguments.base}^{{commit}}"
    ):
        refuse(f"the branch is behind {arguments.base}. Bring it up to date first.")
    commits = read(arguments.base)
    if not commits:
        refuse(f"the branch holds no commit past {arguments.base}.")
    groups = by_file(commits, arguments.groups) if arguments.groups else by_rule(commits)

    signed = git("config", "--type=bool", "--default=false", "--get", "commit.gpgsign") == "true"
    head = parent = git("rev-parse", arguments.base)
    joining = False
    for group in groups:
        joining = joining or len(group.commits) > 1 or group.subject is not None
        if not joining:
            head = parent = group.commits[-1].sha
        elif not arguments.dry_run:
            name, email = group.lead.author
            head = parent = git(
                "commit-tree",
                *(["-S"] if signed else []),
                f"{group.commits[-1].sha}^{{tree}}",
                "-p",
                parent,
                text=message(group),
                GIT_AUTHOR_NAME=name,
                GIT_AUTHOR_EMAIL=email,
                GIT_AUTHOR_DATE=group.lead.date,
            )
        shown = "--------" if joining and arguments.dry_run else head[:8]
        print(f"{shown} {len(group.commits):3d} {group.subject or group.lead.subject}")
    print(f"group_commits: {len(commits)} commits to {len(groups)}")
    if arguments.dry_run or not joining:
        return
    if git("rev-parse", f"{head}^{{tree}}") != git("rev-parse", "HEAD^{tree}"):
        refuse("the grouped tree is not the branch's. The branch was not moved.")
    git("update-ref", "-m", "group_commits", branch, head, commits[-1].sha)


if __name__ == "__main__":
    main()
