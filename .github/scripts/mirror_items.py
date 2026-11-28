# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Mirror the review register's rows to GitHub issues, one way (§8.4.6).

The register, ``docs/project/review-findings.md`` with its sections in ``review-items.md``, is the
record. This script makes GitHub show it: one issue per ``REV`` row, labelled ``rev`` and
``phase-<n>`` for each phase its ruling gives the item to, its milestone ``Phase <n>`` for the first
of them (a Projects board groups by milestone, not by label), its body the row and the item's
section. The package that left or fixed an item names its phase only where the ruling names no
other: an open row is its phase's until ruled, and a fixed one is archived at its phase's close. A
row that is ``open``, ``accepted``, ``deferred`` or ``post-1.0`` keeps its issue open; ``fixed``
closes it as completed, ``declined`` and ``wontfix`` as not planned, and a row archived or gone
closes it. The issue is found by the marker its body starts with, on an issue labelled ``rev`` or
opened by the workflow, so an edit to its title or labels is overwritten. Labels other than ``rev``
and ``phase-<n>``, and a milestone not named ``Phase <n>``, are left as they are; comments are
never read.

Only an issue whose title, body, labels, milestone or state differ is written, so a run with nothing
changed writes nothing. ``.github/workflows/mirror-items.yml`` runs it on each push to ``main`` that
changes the register. Run it as ``uv run .github/scripts/mirror_items.py --dry-run`` to print what
it would do; without ``GITHUB_TOKEN`` the dry run takes the repository as having no issues.
"""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = "docs/project/review-findings.md"
ITEMS = "docs/project/review-items.md"
ARCHIVE = "docs/project/review-archive.md"
API = "https://api.github.com"
LABEL = "rev"
LABEL_COLOURS = {LABEL: "5319e7", "phase": "c5def5"}
MARKER = "<!-- rev-mirror: {id} -->"
MARKER_RE = re.compile(r"<!-- rev-mirror: (REV-\d+) -->")
PHASE_LABEL_RE = re.compile(r"^phase-\d+$")
PHASE_MILESTONE_RE = re.compile(r"^Phase \d+$")
CLOSED_AS = {"fixed": "completed", "declined": "not_planned", "wontfix": "not_planned"}
OPEN_STATUSES = {"open", "accepted", "deferred", "post-1.0"}
ROW_RE = re.compile(r"^\| (REV-\d+) \|(.*)\|\s*$")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
# A cell ends at a ``|`` outside a code span and not escaped, as ``decisions.py`` reads it.
CELL_RE = re.compile(r"((?:`[^`\n]*`|\\\||[^|])*)\|")
PROVENANCE_RE = re.compile(r"^\s*(left|fixed) by\b", re.IGNORECASE)
MENTION_RE = re.compile(r"(`[^`\n]*`)|(?<![\w`])@(?=[A-Za-z0-9])")
BOT = "github-actions[bot]"
RETRIES = 3
BODY_LIMIT = 60_000
# A pause between writes keeps a first run of some sixty issues under GitHub's secondary limit.
WRITE_PAUSE_S = 1.0
RATE_LIMIT_WAIT_S = 60.0


@dataclass(frozen=True)
class Row:
    """One register row and what the mirror makes of it."""

    id: str
    area: str
    severity: str
    status: str
    ruling: str
    title: str

    @property
    def number(self) -> int:
        return int(self.id.split("-")[1])


def blob(path: str, branch: str, repo: str) -> str:
    return f"https://github.com/{repo}/blob/{branch}/{path}"


def absolute_links(text: str, source: str, branch: str, repo: str) -> str:
    """Rewrite the relative links of ``source``'s Markdown to links on github.com."""

    def rewrite(match: re.Match[str]) -> str:
        target = match.group(1)
        if re.match(r"^[a-z][a-z0-9+.-]*:", target):
            return match.group(0)
        path, _, anchor = target.partition("#")
        resolved = (
            posixpath.normpath(posixpath.join(posixpath.dirname(source), path)) if path else source
        )
        return f"]({blob(resolved, branch, repo)}{'#' + anchor if anchor else ''})"

    return LINK_RE.sub(rewrite, text)


def split_cells(line: str) -> list[str]:
    """Split a Markdown table row into cells; a ``|`` in a code span or escaped stays."""
    inner = line.strip().removeprefix("|").removesuffix("|")
    return [cell.strip() for cell in CELL_RE.findall(f"{inner}|")]


def read_rows(path: Path) -> dict[str, Row]:
    rows: dict[str, Row] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not ROW_RE.match(line):
            continue
        cells = split_cells(line)
        if len(cells) != 6:
            raise SystemExit(f"{path.name}: a row of {len(cells)} cells, not 6: {line[:80]}")
        id_, area, severity, status, ruling, finding = cells
        title = re.sub(r"^\[(.*)\]\([^)]*\)$", r"\1", finding)
        rows[id_] = Row(id_, area, severity, status, ruling, title)
    return rows


def read_sections(path: Path) -> dict[str, str]:
    """Each item's section of the register, keyed by its identifier, without its heading."""
    sections: dict[str, str] = {}
    current: str | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        heading = re.match(r"^#{2,3} (REV-\d+)\b", line)
        if heading:
            current = heading.group(1)
            sections[current] = ""
        elif line.startswith(("## ", "### ")):
            current = None
        elif current:
            sections[current] += line + "\n"
    return {key: text.strip() for key, text in sections.items()}


def clauses(ruling: str) -> list[str]:
    """Split a ruling at each ``;`` outside parentheses and brackets."""
    parts, depth, part = [], 0, ""
    for char in ruling:
        depth = max(0, depth + (char in "([") - (char in ")]"))
        if char == ";" and depth == 0:
            parts.append(part)
            part = ""
        else:
            part += char
    return [*parts, part]


def phase_numbers(ruling: str) -> list[int]:
    """Name the phases a ruling gives the item to; failing those, the one that fixed or left it."""
    parts = clauses(ruling)
    owners = [p for p in parts if not PROVENANCE_RE.match(p)]
    fixed = [p for p in parts if re.match(r"\s*fixed by\b", p, re.IGNORECASE)]
    left = [p for p in parts if re.match(r"\s*left by\b", p, re.IGNORECASE)]
    for group in (owners, fixed, left):
        text = " ".join(group)
        found = {int(n) for n in re.findall(r"\bPhase (\d+)", text)}
        found |= {int(n) for n in re.findall(r"\bWP(\d+)\.\d+", text)}
        if found:
            return sorted(found)
    return []


def phases(ruling: str) -> list[str]:
    return [f"phase-{n}" for n in phase_numbers(ruling)]


def milestone(row: Row) -> str | None:
    """Name the milestone of the first phase the row's ruling gives it to, which meets it first."""
    found = phase_numbers(row.ruling)
    return f"Phase {found[0]}" if found else None


BLOCK_START_RE = re.compile(r"^(\s*([-*+>|#]|\d+\.)\s|\s*\||\s*```|\s{4})")


def unwrap(text: str) -> str:
    """Join the hard-wrapped lines of each paragraph: an issue renders every newline as a break."""
    out: list[str] = []
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            out.append(line)
        elif (
            not fenced
            and out
            and out[-1].strip()
            and line.strip()
            and not BLOCK_START_RE.match(line)
            and not out[-1].lstrip().startswith(("|", "```", "#"))
        ):
            out[-1] = f"{out[-1].rstrip()} {line.strip()}"
        else:
            out.append(line)
    return "\n".join(out)


def quiet_mentions(text: str) -> str:
    """Break each ``@name`` outside code with a zero-width space, so a body notifies no one."""
    out: list[str] = []
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        out.append(line if fenced else MENTION_RE.sub(lambda m: m.group(1) or "@\u200b", line))
    return "\n".join(out)


def issue_body(row: Row, section: str, branch: str, repo: str) -> str:
    ruling = quiet_mentions(absolute_links(row.ruling, REGISTER, branch, repo))
    text = (
        quiet_mentions(unwrap(absolute_links(section, ITEMS, branch, repo)))
        if section
        else "_No section in the register._"
    )
    body = (
        f"{MARKER.format(id=row.id)}\n"
        f"> Mirrored from [the review register]({blob(REGISTER, branch, repo)}), "
        "which is the record (§8.4.6). Edit the register, not this issue: the next change to it "
        "on the default branch rewrites this issue's title, body, labels, milestone and state. "
        "A comment here is "
        "read by no session and is not a record; bring what it settles into the register.\n\n"
        "| Area | Severity | Status | Ruling |\n|---|---|---|---|\n"
        f"| {row.area} | {row.severity} | {row.status} | {ruling} |\n\n"
        f"{text}\n"
    )
    if len(body) > BODY_LIMIT:
        body = body[:BODY_LIMIT] + "\n\n_Cut here; the register holds the rest._\n"
    return body


class GitHub:
    """The few REST calls the mirror makes; ``dry`` prints each write instead of sending it."""

    def __init__(self, repo: str, token: str | None, dry: bool) -> None:
        self.repo, self.token, self.dry = repo, token, dry

    def call(
        self, method: str, url: str, payload: dict[str, object] | None = None
    ) -> tuple[object, str]:
        request = urllib.request.Request(
            url if url.startswith("https://") else f"{API}{url}",
            data=json.dumps(payload).encode() if payload is not None else None,
            method=method,
            headers={
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "nanopnp-mirror-items",
                **({"Authorization": f"Bearer {self.token}"} if self.token else {}),
            },
        )
        for attempt in range(RETRIES):
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    text = response.read().decode()
                    return (json.loads(text) if text else None), response.headers.get("Link", "")
            except urllib.error.HTTPError as error:
                detail = error.read().decode()
                limited = error.code == 429 or (
                    error.code == 403 and "rate limit" in detail.lower()
                )
                if not limited or attempt == RETRIES - 1:
                    raise SystemExit(f"{method} {url}: {error.code} {detail[:500]}") from error
                time.sleep(float(error.headers.get("Retry-After") or RATE_LIMIT_WAIT_S))
        raise AssertionError("unreachable")

    def pages(self, url: str) -> list[dict[str, object]]:
        items: list[dict[str, object]] = []
        next_url: str | None = url
        while next_url:
            page, link = self.call("GET", next_url)
            assert isinstance(page, list)
            items.extend(page)
            found = re.search(r'<([^>]+)>;\s*rel="next"', link)
            next_url = found.group(1) if found else None
        return items

    def write(self, method: str, url: str, payload: dict[str, object], what: str) -> object:
        print(f"{'would ' if self.dry else ''}{what}")
        if self.dry:
            return None
        response, _ = self.call(method, url, payload)
        time.sleep(WRITE_PAUSE_S)
        return response


def issues_by_id(gh: GitHub) -> dict[str, dict[str, object]]:
    """Find the mirror's issues by the marker their bodies start with; none without a token.

    An issue counts where it is labelled ``rev`` or the workflow opened it, so a label removed by
    hand opens no second issue and a marker pasted into another's issue takes none over; of two,
    the older is kept.
    """
    if gh.token is None:
        return {}
    by_id: dict[str, dict[str, object]] = {}
    url = f"/repos/{gh.repo}/issues?state=all&sort=created&direction=asc&per_page=100"
    for issue in gh.pages(url):
        found = MARKER_RE.match(str(issue.get("body") or ""))
        labels = {str(label["name"]) for label in issue["labels"]}  # type: ignore[attr-defined]
        user = issue.get("user")
        ours = LABEL in labels or (isinstance(user, dict) and user.get("login") == BOT)
        if "pull_request" not in issue and found and ours and found.group(1) not in by_id:
            by_id[found.group(1)] = issue
    return by_id


def ensure_labels(gh: GitHub, rows: dict[str, Row]) -> None:
    wanted = {LABEL} | {p for r in rows.values() for p in phases(r.ruling)}
    labels = gh.pages(f"/repos/{gh.repo}/labels?per_page=100") if gh.token else []
    existing = {str(label["name"]) for label in labels}
    for name in sorted(wanted - existing):
        colour = LABEL_COLOURS[LABEL if name == LABEL else "phase"]
        payload: dict[str, object] = {"name": name, "color": colour}
        gh.write("POST", f"/repos/{gh.repo}/labels", payload, f"create label {name}")


def ensure_milestones(gh: GitHub, rows: dict[str, Row]) -> dict[str, int]:
    """Map each ``Phase <n>`` milestone the rows name to its number, creating the missing ones."""
    wanted = {name for r in rows.values() if (name := milestone(r))}
    found = gh.pages(f"/repos/{gh.repo}/milestones?state=all&per_page=100") if gh.token else []
    numbers = {str(m["title"]): int(str(m["number"])) for m in found}
    for name in sorted(wanted - set(numbers)):
        payload: dict[str, object] = {"title": name, "description": f"Review items {name} owns."}
        created = gh.write("POST", f"/repos/{gh.repo}/milestones", payload, f"create {name}")
        # A dry run creates nothing; a negative number stands in for the one it would get.
        numbers[name] = (
            int(str(created["number"])) if isinstance(created, dict) else -len(numbers) - 1
        )
    return numbers


def changes(
    issue: dict[str, object], row: Row, title: str, body: str, milestones: dict[str, int]
) -> dict[str, object]:
    """Return the fields of an existing issue that differ from what the row makes of it."""
    old_labels = {str(label["name"]) for label in issue["labels"]}  # type: ignore[attr-defined]
    kept = {name for name in old_labels if name != LABEL and not PHASE_LABEL_RE.match(name)}
    labels = sorted(kept | {LABEL, *phases(row.ruling)})
    state = "open" if row.status in OPEN_STATUSES else "closed"
    payload: dict[str, object] = {}
    if issue["title"] != title:
        payload["title"] = title
    if str(issue.get("body") or "").replace("\r\n", "\n").strip() != body.strip():
        payload["body"] = body
    if set(labels) != old_labels:
        payload["labels"] = labels
    if issue["state"] != state:
        payload["state"] = state
        if state == "closed":
            payload["state_reason"] = CLOSED_AS[row.status]
    old = issue.get("milestone")
    old_title = str(old["title"]) if isinstance(old, dict) else None
    new_title = milestone(row)
    if old_title != new_title and (old_title is None or PHASE_MILESTONE_RE.match(old_title)):
        payload["milestone"] = milestones[new_title] if new_title else None
    return payload


def mirror(gh: GitHub, branch: str) -> int:
    rows = read_rows(ROOT / REGISTER)
    archived = read_rows(ROOT / ARCHIVE)
    sections = read_sections(ROOT / ITEMS)
    unknown = sorted({r.status for r in rows.values()} - OPEN_STATUSES - set(CLOSED_AS))
    if unknown:
        raise SystemExit(f"{REGISTER}: statuses the mirror does not know: {', '.join(unknown)}")
    by_id = issues_by_id(gh)
    ensure_labels(gh, rows)
    milestones = ensure_milestones(gh, rows)

    writes = 0
    for row in sorted(rows.values(), key=lambda r: r.number):
        title = f"{row.id}: {row.title}"
        body = issue_body(row, sections.get(row.id, ""), branch, gh.repo)
        issue = by_id.get(row.id)
        if issue is None and row.status in OPEN_STATUSES:
            payload: dict[str, object] = {
                "title": title,
                "body": body,
                "labels": [LABEL, *phases(row.ruling)],
            }
            if name := milestone(row):
                payload["milestone"] = milestones[name]
            gh.write("POST", f"/repos/{gh.repo}/issues", payload, f"open {title}")
            writes += 1
        elif issue is not None and (payload := changes(issue, row, title, body, milestones)):
            number = issue["number"]
            what = f"update #{number} {row.id}: {', '.join(payload)}"
            gh.write("PATCH", f"/repos/{gh.repo}/issues/{number}", payload, what)
            writes += 1

    for id_, issue in sorted(by_id.items()):
        if id_ in rows or issue["state"] == "closed":
            continue
        reason = (
            CLOSED_AS.get(archived[id_].status, "completed") if id_ in archived else "completed"
        )
        payload = {"state": "closed", "state_reason": reason}
        what = f"close #{issue['number']} {id_}: archived or gone"
        gh.write("PATCH", f"/repos/{gh.repo}/issues/{issue['number']}", payload, what)
        writes += 1

    planned = " planned" if gh.dry else ""
    print(f"{len(rows)} rows; {len(by_id)} issues found; {writes} issue writes{planned}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--dry-run", action="store_true", help="print the writes and send none")
    parser.add_argument(
        "--branch",
        default=os.environ.get("MIRROR_BRANCH", "main"),
        help="the branch links point at",
    )
    args = parser.parse_args()
    repo = os.environ.get("GITHUB_REPOSITORY", "willemsk/nanopnp")
    token = os.environ.get("GITHUB_TOKEN") or None
    if token is None and not args.dry_run:
        print("GITHUB_TOKEN is not set; run with --dry-run to see the writes", file=sys.stderr)
        return 2
    return mirror(GitHub(repo, token, args.dry_run), args.branch)


if __name__ == "__main__":
    sys.exit(main())
