# /// script
# requires-python = ">=3.12"
# dependencies = ["pyyaml"]
# ///
"""Mirror the review register's items and the work packages to issues, one way (§8.4.6).

The register, one file per item under ``records/project/review/``, is the record. This script makes
GitHub show it: one issue per item, labelled ``rev`` and ``phase-<n>`` for each phase its ruling
gives the item to, its milestone ``Phase <n>`` for the first of them (a Projects board groups by
milestone, not by label), its body the item's fields and its text. The package that left or fixed
an item names its phase only where the ruling names no other: an open item is its phase's until
ruled. An item that is ``open``, ``accepted``, ``deferred`` or ``post-1.0`` keeps its issue open;
``fixed`` closes it as completed, ``declined`` and ``wontfix`` as not planned, and an item gone
closes it. The issue is found by the marker its body starts with, on an issue labelled ``rev`` or
opened by the workflow, so an edit to its title or labels is overwritten. Labels other than ``rev``
and ``phase-<n>``, and a milestone not named ``Phase <n>``, are left as they are; comments are
never read.

A closed item is mirrored too, so the whole record shows: its issue is opened and closed at once.
Each merged pull request gets the milestone of its phase, from the work package or phase its title
names (an undotted ``WPnn`` is looked up in ``records/plans/phase-*/``) or else, for a standalone
package's too, from the pull request merged before it; a pull request's labels and body are not
touched, and a ``Phase <n>`` milestone set on one by hand is overwritten, so its title is what moves
it.
A phase is also read from a link into ``records/plans/phase-<n>/``, and for a closed item whose
ruling names none, from its text's *Found* line or else its first paragraph.

Each work package is mirrored too, labelled ``wp`` and its phase, with its phase's milestone: one
with a plan of its own (``records/plans/phase-<n>/wp*.md``, its ``wp<n>-handoff.md`` left out: that
name is ``/np-carry``'s hand-off page, never a plan) or a heading ``WPn — title`` in its phase's
plan or record, so a package planned by scope shows before its plan is written. Its body is its
plan's status paragraph, or its heading's first paragraph, with a link to the plan and the merged
pull requests whose titles name it. It is closed as completed when its plan's status says
delivered or merged, when its phase's plan no longer says the phase is planned or in progress, or
when only the phase's record names it; a package gone from the plans is closed as not planned.
A standalone package, ``WP0.<pr>`` with its plan in ``records/plans/standalone/`` (§8.4.4), belongs
to no phase, so it gets no phase label and no milestone, and only its own plan's status closes it.
While the title of an open pull request of the owner names a package that is not delivered, its
issue is labelled ``in-progress``: the claim that two sessions read before they take a package
(§8.4.4); another's title claims nothing.

Only an issue whose title, body, labels, milestone or state differ is written, so a run with nothing
changed writes nothing. A run stops after ``WRITE_BUDGET`` writes, under GitHub's limit of 500
content writes an hour, or where a run before it in the hour spent that limit, and the next run
carries on: the first mirror takes three runs.
``.github/workflows/mirror-items.yml`` runs it on each push to ``main`` that changes the register
or a plan, and once a day. Run it as ``uv run .github/scripts/mirror_items.py --dry-run`` to
print what it would do; without ``GITHUB_TOKEN`` the dry run takes the repository as having no
issues and no pull requests.
"""

from __future__ import annotations

import argparse
import importlib.util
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
from types import ModuleType

import yaml

ROOT = Path(__file__).resolve().parents[2]


def _findings() -> ModuleType:
    """Load the register's one home, ``nanopnp_dev.findings``, from this checkout by path.

    The script runs with ``--no-project`` and cannot install the package; the file imports only
    the standard library and ``yaml``. The workflow checks out the default branch, never a pull
    request's, so the file loaded is merged code.
    """
    path = ROOT / "src/nanopnp_dev/findings.py"
    spec = importlib.util.spec_from_file_location("nanopnp_findings", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"{path}: cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


FINDINGS = _findings()
FIELDS: tuple[str, ...] = FINDINGS.ITEM_FIELDS
OPEN_STATUSES: tuple[str, ...] = FINDINGS.OPEN_STATUSES
CLOSED_AS: dict[str, str] = FINDINGS.CLOSED_AS
item_order = FINDINGS.item_order
FOLDER = "records/project/review"
FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
API = "https://api.github.com"
PLANS = "records/plans"
STANDALONE = "standalone"
# The number a standalone package's name holds in place of a phase's (§8.4.4).
NO_PHASE = 0
LABEL = "rev"
WP_LABEL = "wp"
KIND_LABELS = {LABEL, WP_LABEL}
IN_PROGRESS = "in-progress"
MANAGED_LABELS = KIND_LABELS | {IN_PROGRESS}
LABEL_COLOURS = {LABEL: "5319e7", WP_LABEL: "0e8a16", IN_PROGRESS: "fbca04", "phase": "c5def5"}
MARKER = "<!-- {kind}-mirror: {id} -->"
MARKER_RE = re.compile(rf"<!-- (?:rev|wp)-mirror: ({FINDINGS.ITEM_ID}|WP\d+(?:\.\d+)?) -->")
WP_ID_RE = re.compile(r"\bWP(\d+(?:\.\d+)?)\b")
WP_HEADING_RE = re.compile(r"^#{1,3} WP(\d+(?:\.\d+)?) — (.+)$")
HANDOFF_RE = re.compile(r"^wp\d+(?:\.\d+)?-handoff\.md$")
STATUS_RE = re.compile(r"^\*\*Status:.*?(?=\n\s*\n|\Z)", re.MULTILINE | re.DOTALL)
DELIVERED_RE = re.compile(r"^\*\*Status:\s*(delivered|merged)\b", re.IGNORECASE)
OPEN_PHASE_RE = re.compile(r"\*\*Status:\s*(planned|in progress)\b", re.IGNORECASE)
PHASE_LABEL_RE = re.compile(r"^phase-\d+$")
PHASE_MILESTONE_RE = re.compile(r"^Phase \d+$")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
PROVENANCE_RE = re.compile(r"^\s*(left|fixed) by\b", re.IGNORECASE)
MENTION_RE = re.compile(r"(`[^`\n]*`)|(?<![\w`])@(?=[A-Za-z0-9])")
BOT = "github-actions[bot]"
RETRIES = 3
BODY_LIMIT = 60_000
# A pause between writes keeps a run under GitHub's secondary limit of 80 content writes a minute.
WRITE_PAUSE_S = 1.0
RATE_LIMIT_WAIT_S = 60.0
WRITE_BUDGET = 400
FOUND_RE = re.compile(r"\*Found:\*(.*)$", re.MULTILINE)


class BudgetSpentError(Exception):
    """A run's writes reached ``WRITE_BUDGET``; the next run carries on."""


def wp_phases() -> dict[int, int]:
    """Map each undotted work-package number with a plan to its phase, from the plans' folders."""
    found: dict[int, int] = {}
    for path in (ROOT / "records/plans").glob("phase-*/wp*.md"):
        number = re.match(r"wp(\d+)(?![.\d])", path.name)
        if number:
            found[int(number.group(1))] = int(path.parent.name.removeprefix("phase-"))
    return found


WP_PHASES = wp_phases()


@dataclass(frozen=True)
class Row:
    """One item of the register, its file's fields, and what the mirror makes of it."""

    id: str
    area: str
    severity: str
    status: str
    ruling: str
    title: str
    source: str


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


def read_register() -> dict[str, tuple[Row, str]]:
    """Read each item's file: its fields, and its text without the heading, by identifier."""
    found: dict[str, tuple[Row, str]] = {}
    for path in sorted((ROOT / FOLDER).glob("REV-*.md")):
        text = path.read_text(encoding="utf-8")
        match = FRONT_MATTER_RE.match(text)
        fields = yaml.safe_load(match.group(1)) if match else None
        if not isinstance(fields, dict) or tuple(fields) != FIELDS:
            raise SystemExit(f"{path.name}: the front matter must hold {', '.join(FIELDS)}")
        source = path.relative_to(ROOT).as_posix()
        row = Row(**{key: str(fields[key]) for key in FIELDS}, source=source)
        lines = text[match.end() :].strip().splitlines() if match else []
        if lines and lines[0].startswith("# "):
            lines = lines[1:]
        found[row.id] = (row, "\n".join(lines).strip())
    return found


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


def phases_in(text: str) -> set[int]:
    """Read the phases a text names: ``Phase n``, a work package, or a link into a phase's plans."""
    found = {int(n) for n in re.findall(r"\bPhase (\d+)", text)}
    found |= {int(n) for n in re.findall(r"\bplans/phase-(\d+)/", text)}
    for major, minor in re.findall(r"\bWP(\d+)(\.\d+)?\b", text):
        if minor:
            if int(major) != NO_PHASE:
                found.add(int(major))
        elif (phase := wp_phase(int(major))) is not None:
            found.add(phase)
    return found


def wp_phase(number: int) -> int | None:
    """Give an undotted work package's phase; one without a plan takes the next planned one's."""
    later = [wp for wp in WP_PHASES if wp >= number]
    return WP_PHASES[min(later)] if later else None


def phase_numbers(ruling: str, found_line: str = "") -> list[int]:
    """Name the phases a ruling gives the item to; failing those, the one that fixed or left it.

    ``found_line``, a closed row's *Found* line, is the last resort.
    """
    parts = clauses(ruling)
    owners = [p for p in parts if not PROVENANCE_RE.match(p)]
    fixed = [p for p in parts if re.match(r"\s*fixed by\b", p, re.IGNORECASE)]
    left = [p for p in parts if re.match(r"\s*left by\b", p, re.IGNORECASE)]
    for group in (owners, fixed, left, [found_line]):
        if found := phases_in(" ".join(group)):
            return sorted(found)
    return []


def found_line(row: Row, section: str) -> str:
    """Say where a closed row was found: its *Found* line, or else its section's first paragraph.

    An open row's finder does not own it, so an open row gives nothing.
    """
    if row.status in OPEN_STATUSES:
        return ""
    match = FOUND_RE.search(section)
    return match.group(1) if match else section.split("\n\n", 1)[0]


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
    ruling = quiet_mentions(absolute_links(row.ruling, row.source, branch, repo))
    text = (
        quiet_mentions(unwrap(absolute_links(section, row.source, branch, repo)))
        if section
        else "_No text in the item's file._"
    )
    body = (
        f"{MARKER.format(kind=LABEL, id=row.id)}\n"
        f"> Mirrored from [its file in the review register]({blob(row.source, branch, repo)}), "
        "which is the record (§8.4.6). Edit the file, not this issue: the next change to it "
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

    def __init__(self, repo: str, token: str | None, dry: bool, budget: int = WRITE_BUDGET) -> None:
        self.repo, self.token, self.dry, self.budget = repo, token, dry, budget
        self.writes = 0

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
                if limited and attempt == RETRIES - 1 and method != "GET":
                    # Another run in the same hour spent the limit: stop as at the budget.
                    raise BudgetSpentError from error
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
        if self.writes >= self.budget and not self.dry:
            raise BudgetSpentError
        self.writes += 1
        print(f"{'would ' if self.dry else ''}{what}")
        if self.dry:
            return None
        response, _ = self.call(method, url, payload)
        time.sleep(WRITE_PAUSE_S)
        return response


def issues_by_id(gh: GitHub) -> dict[str, dict[str, object]]:
    """Find the mirror's issues by the marker their bodies start with; none without a token.

    An issue counts where it is labelled ``rev`` or ``wp``, or the workflow opened it, so a label
    removed by hand opens no second issue and a marker pasted into another's issue takes none over;
    of two, the older is kept.
    """
    if gh.token is None:
        return {}
    by_id: dict[str, dict[str, object]] = {}
    url = f"/repos/{gh.repo}/issues?state=all&sort=created&direction=asc&per_page=100"
    for issue in gh.pages(url):
        found = MARKER_RE.match(str(issue.get("body") or ""))
        labels = {str(label["name"]) for label in issue["labels"]}  # type: ignore[attr-defined]
        user = issue.get("user")
        ours = labels & KIND_LABELS or (isinstance(user, dict) and user.get("login") == BOT)
        if "pull_request" not in issue and found and ours and found.group(1) not in by_id:
            by_id[found.group(1)] = issue
    return by_id


@dataclass(frozen=True)
class Item:
    """A review row or a work package, as its issue should read.

    ``closed_as`` is the reason its issue is closed with, or ``None`` while it is open;
    ``claimed`` marks a work package that an open pull request names.
    """

    key: str
    label: str
    title: str
    body: str
    phase_numbers: tuple[int, ...]
    closed_as: str | None
    claimed: bool = False

    @property
    def phases(self) -> list[str]:
        return [f"phase-{n}" for n in self.phase_numbers]

    @property
    def milestone(self) -> str | None:
        """Name the milestone of the first of its phases, which meets it first."""
        return f"Phase {self.phase_numbers[0]}" if self.phase_numbers else None

    @property
    def is_open(self) -> bool:
        return self.closed_as is None

    @property
    def labels(self) -> list[str]:
        return [self.label, *self.phases, *([IN_PROGRESS] if self.claimed else [])]


def ensure_labels(gh: GitHub, items: list[Item]) -> None:
    wanted = {name for item in items for name in item.labels}
    labels = gh.pages(f"/repos/{gh.repo}/labels?per_page=100") if gh.token else []
    existing = {str(label["name"]) for label in labels}
    for name in sorted(wanted - existing):
        colour = LABEL_COLOURS[name if name in MANAGED_LABELS else "phase"]
        payload: dict[str, object] = {"name": name, "color": colour}
        gh.write("POST", f"/repos/{gh.repo}/labels", payload, f"create label {name}")


def ensure_milestones(gh: GitHub, wanted: set[str]) -> dict[str, int]:
    """Map each ``Phase <n>`` milestone wanted to its number, creating the missing ones."""
    found = gh.pages(f"/repos/{gh.repo}/milestones?state=all&per_page=100") if gh.token else []
    numbers = {str(m["title"]): int(str(m["number"])) for m in found}
    for name in sorted(wanted - set(numbers), key=lambda n: int(n.split()[1])):
        description = f"{name}: its work packages, review items and pull requests."
        payload: dict[str, object] = {"title": name, "description": description}
        created = gh.write("POST", f"/repos/{gh.repo}/milestones", payload, f"create {name}")
        # A dry run creates nothing; a negative number stands in for the one it would get.
        numbers[name] = (
            int(str(created["number"])) if isinstance(created, dict) else -len(numbers) - 1
        )
    return numbers


def milestone_change(
    current: object, wanted: str | None, milestones: dict[str, int]
) -> dict[str, object]:
    """Move a milestone the mirror owns, or none, to the one wanted; leave a person's alone."""
    old_title = str(current["title"]) if isinstance(current, dict) else None
    if old_title != wanted and (old_title is None or PHASE_MILESTONE_RE.match(old_title)):
        return {"milestone": milestones[wanted] if wanted else None}
    return {}


def changes(issue: dict[str, object], item: Item, milestones: dict[str, int]) -> dict[str, object]:
    """Return the fields of an existing issue that differ from what the item makes of it."""
    old_labels = {str(label["name"]) for label in issue["labels"]}  # type: ignore[attr-defined]
    kept = {n for n in old_labels if n not in MANAGED_LABELS and not PHASE_LABEL_RE.match(n)}
    labels = sorted(kept | set(item.labels))
    state = "open" if item.is_open else "closed"
    payload: dict[str, object] = {}
    if issue["title"] != item.title:
        payload["title"] = item.title
    if str(issue.get("body") or "").replace("\r\n", "\n").strip() != item.body.strip():
        payload["body"] = item.body
    if set(labels) != old_labels:
        payload["labels"] = labels
    if issue["state"] != state:
        payload["state"] = state
        if item.closed_as:
            payload["state_reason"] = item.closed_as
    return payload | milestone_change(issue.get("milestone"), item.milestone, milestones)


def read_items(branch: str, repo: str) -> list[Item]:
    """Read the register's items, the open ones first, each in number order."""
    register = read_register()
    unknown = sorted({row.status for row, _ in register.values()} - set(FINDINGS.ITEM_STATUSES))
    if unknown:
        raise SystemExit(f"{FOLDER}: statuses the mirror does not know: {', '.join(unknown)}")
    ordered = sorted(
        register.values(),
        key=lambda pair: (pair[0].status not in OPEN_STATUSES, item_order(pair[0].id)),
    )
    items = []
    for row, section in ordered:
        numbers = tuple(phase_numbers(row.ruling, found_line(row, section)))
        closed_as = None if row.status in OPEN_STATUSES else CLOSED_AS[row.status]
        body = issue_body(row, section, branch, repo)
        items.append(Item(row.id, LABEL, f"{row.id}: {row.title}", body, numbers, closed_as))
    return items


@dataclass(frozen=True)
class WorkPackage:
    """A work package as the plans give it: its own plan, or a heading in its phase's plan.

    A standalone package has no phase.
    """

    id: str
    phase: int | None
    title: str
    source: str
    text: str
    delivered: bool

    @property
    def order(self) -> tuple[int, ...]:
        return (self.phase or NO_PHASE, *(int(n) for n in self.id.removeprefix("WP").split(".")))


def clean_title(title: str) -> str:
    """Drop a heading's status (``— **merged**``) and its closing list of citations."""
    title = re.sub(r"\s+—\s+\*\*.*$", "", title.strip())
    return re.sub(r"\s+\([^()]*\)$", "", title).strip()


def first_paragraph(lines: list[str]) -> str:
    text = "\n".join(lines).strip()
    return text.split("\n\n", 1)[0].strip()


def heading_sections(text: str) -> list[tuple[str, str, str]]:
    """Each ``WPn — title`` heading of a plan, with its section's first paragraph."""
    found: list[tuple[str, str, list[str]]] = []
    for line in text.splitlines():
        heading = WP_HEADING_RE.match(line)
        if heading:
            found.append((f"WP{heading.group(1)}", heading.group(2), []))
        elif line.startswith("#"):
            found.append(("", "", []))
        elif found:
            found[-1][2].append(line)
    return [(id_, title, first_paragraph(lines)) for id_, title, lines in found if id_]


def in_progress(phase_dir: Path) -> bool:
    """Say whether a phase's plan, not its record, says it is planned or in progress.

    A phase is planned (``Status: planned, not started``) before its first package starts, and its
    packages are open then too.
    """
    for path in phase_dir.glob("phase-*.md"):
        if path.stem.endswith("-record"):
            continue
        status = STATUS_RE.search(path.read_text(encoding="utf-8"))
        if status and OPEN_PHASE_RE.match(status.group(0)):
            return True
    return False


def own_plans(folder: Path, phase: int | None, open_phase: bool) -> dict[str, WorkPackage]:
    """Read the work packages that have a plan of their own in ``folder``."""
    found: dict[str, WorkPackage] = {}
    for path in sorted(folder.glob("wp*.md")):
        if HANDOFF_RE.match(path.name):
            continue
        text = path.read_text(encoding="utf-8")
        heading = WP_HEADING_RE.match(text.splitlines()[0]) if text else None
        if not heading:
            raise SystemExit(f"{path.name}: its first line is not '# WPn — title'")
        id_ = f"WP{heading.group(1)}"
        status = STATUS_RE.search(text)
        status_text = status.group(0) if status else ""
        delivered = not open_phase or bool(DELIVERED_RE.match(status_text))
        source = path.relative_to(ROOT).as_posix()
        title = clean_title(heading.group(2))
        found[id_] = WorkPackage(id_, phase, title, source, status_text, delivered)
    return found


def read_work_packages() -> list[WorkPackage]:
    """Read every work package the plans name, its own plan first, then its phase's headings."""
    found = own_plans(ROOT / PLANS / STANDALONE, None, open_phase=True)
    phase_dirs = sorted(
        (ROOT / PLANS).glob("phase-*"), key=lambda p: int(p.name.removeprefix("phase-"))
    )
    for phase_dir in phase_dirs:
        phase = int(phase_dir.name.removeprefix("phase-"))
        open_phase = in_progress(phase_dir)
        found.update(own_plans(phase_dir, phase, open_phase))
        plans = sorted(phase_dir.glob("phase-*.md"), key=lambda p: p.stem.endswith("-record"))
        for path in plans:
            for id_, title, paragraph in heading_sections(path.read_text(encoding="utf-8")):
                if id_ in found:
                    continue
                # The record states nothing that holds now, so a package only it names is closed.
                record = path.stem.endswith("-record")
                merged = re.search(r"\*\*(merged|delivered)\b", title)
                delivered = not open_phase or record or bool(merged)
                source = path.relative_to(ROOT).as_posix()
                found[id_] = WorkPackage(
                    id_, phase, clean_title(title), source, paragraph, delivered
                )
    return sorted(found.values(), key=lambda wp: (wp.delivered, wp.order))


def pulls_naming(pulls: list[tuple[dict[str, object], str | None]]) -> dict[str, list[int]]:
    """Map each work package to the merged pull requests whose titles name it, in merge order."""
    named: dict[str, list[int]] = {}
    for pull, _ in pulls:
        for number in dict.fromkeys(WP_ID_RE.findall(str(pull["title"]))):
            named.setdefault(f"WP{number}", []).append(int(str(pull["number"])))
    return named


def work_package_body(wp: WorkPackage, pulls: list[int], branch: str, repo: str) -> str:
    plan = blob(wp.source, branch, repo)
    name = wp.source.rsplit("/", 1)[-1]
    where = "its phase's record" if name.endswith("-record.md") else "its phase's plan"
    if name.startswith("wp"):
        where = "its plan"
    merged = ", ".join(f"#{n}" for n in pulls) if pulls else "none merged yet"
    text = quiet_mentions(unwrap(absolute_links(wp.text, wp.source, branch, repo)))
    body = (
        f"{MARKER.format(kind=WP_LABEL, id=wp.id)}\n"
        f"> Mirrored from [{where}]({plan}), which is the record. Edit the plan, not this issue: "
        "the next change to the plans on the default branch rewrites this issue's title, body, "
        "labels, milestone and state. A comment here is read by no session and is not a "
        "record; bring what it settles into the plan or the review register.\n\n"
        f"**Plan:** [`{wp.source}`]({plan})  \n**Pull requests naming it:** {merged}\n\n"
        f"{text or '_No status paragraph in the plan._'}\n"
    )
    if len(body) > BODY_LIMIT:
        body = body[:BODY_LIMIT] + "\n\n_Cut here; the plan holds the rest._\n"
    return body


def read_work_package_items(
    pulls: list[tuple[dict[str, object], str | None]],
    claimed: set[str],
    branch: str,
    repo: str,
) -> list[Item]:
    named = pulls_naming(pulls)
    return [
        Item(
            wp.id,
            WP_LABEL,
            f"{wp.id} — {wp.title}",
            work_package_body(wp, named.get(wp.id, []), branch, repo),
            () if wp.phase is None else (wp.phase,),
            "completed" if wp.delivered else None,
            claimed=wp.id in claimed and not wp.delivered,
        )
        for wp in read_work_packages()
    ]


def open_pull_claims(gh: GitHub) -> set[str]:
    """Name each work package that the title of an open pull request of the owner names.

    Only the owner's pull request claims a package: another's title is not the author's word, and
    an outside pull request touches no plan (§8.2.67 BQ2).
    """
    if gh.token is None:
        return set()
    owner = gh.repo.split("/", 1)[0]
    pulls = gh.pages(f"/repos/{gh.repo}/pulls?state=open&per_page=100")
    return {
        f"WP{n}"
        for pull in pulls
        if isinstance(pull.get("user"), dict) and pull["user"].get("login") == owner
        for n in WP_ID_RE.findall(str(pull["title"]))
    }


def merged_pulls(gh: GitHub) -> list[tuple[dict[str, object], str | None]]:
    """List the merged pull requests in merge order, each with its phase's milestone.

    A pull request whose title names no work package or phase takes the phase of the one merged
    before it, and those before the first that names one take that one's.
    """
    if gh.token is None:
        return []
    url = f"/repos/{gh.repo}/pulls?state=closed&sort=created&direction=asc&per_page=100"
    merged = sorted(
        (pull for pull in gh.pages(url) if pull.get("merged_at")),
        key=lambda pull: str(pull["merged_at"]),
    )
    out: list[tuple[dict[str, object], str | None]] = []
    phase: int | None = None
    for pull in merged:
        found = phases_in(str(pull["title"]))
        phase = min(found) if found else phase
        out.append((pull, f"Phase {phase}" if phase is not None else None))
    first = next((name for _, name in out if name), None)
    return [(pull, name or first) for pull, name in out]


def open_or_update(
    gh: GitHub, item: Item, issue: dict[str, object] | None, milestones: dict[str, int]
) -> None:
    """Open the item's issue, closing it at once if the item is closed, or bring it up to date."""
    if issue is None:
        payload: dict[str, object] = {
            "title": item.title,
            "body": item.body,
            "labels": item.labels,
        }
        if name := item.milestone:
            payload["milestone"] = milestones[name]
        created = gh.write("POST", f"/repos/{gh.repo}/issues", payload, f"open {item.title}")
        if item.closed_as:
            number = created["number"] if isinstance(created, dict) else "?"
            close: dict[str, object] = {"state": "closed", "state_reason": item.closed_as}
            what = f"close #{number} {item.key}: {item.closed_as}"
            gh.write("PATCH", f"/repos/{gh.repo}/issues/{number}", close, what)
    elif payload := changes(issue, item, milestones):
        number = issue["number"]
        what = f"update #{number} {item.key}: {', '.join(payload)}"
        gh.write("PATCH", f"/repos/{gh.repo}/issues/{number}", payload, what)


def mirror(gh: GitHub, branch: str) -> int:
    pulls = merged_pulls(gh)
    rows = read_items(branch, gh.repo)
    packages = read_work_package_items(pulls, open_pull_claims(gh), branch, gh.repo)
    # Open rows first, then the work packages (open ones first), then the closed rows.
    open_rows = [item for item in rows if item.is_open]
    items = [*open_rows, *packages, *(item for item in rows if not item.is_open)]
    by_id = issues_by_id(gh)
    try:
        ensure_labels(gh, items)
        wanted = {name for item in items if (name := item.milestone)}
        milestones = ensure_milestones(gh, wanted | {m for _, m in pulls if m})
        for item in items:
            open_or_update(gh, item, by_id.get(item.key), milestones)
        known = {item.key for item in items}
        for id_, issue in sorted(by_id.items()):
            if id_ not in known and issue["state"] != "closed":
                reason = "not_planned" if id_.startswith("WP") else "completed"
                payload: dict[str, object] = {"state": "closed", "state_reason": reason}
                what = f"close #{issue['number']} {id_}: gone from the register or the plans"
                gh.write("PATCH", f"/repos/{gh.repo}/issues/{issue['number']}", payload, what)
        for pull, name in pulls:
            if change := milestone_change(pull.get("milestone"), name, milestones):
                what = f"milestone #{pull['number']}: {name}"
                gh.write("PATCH", f"/repos/{gh.repo}/issues/{pull['number']}", change, what)
    except BudgetSpentError:
        print(f"stopped at write {gh.writes} of a budget of {gh.budget}; the next run carries on")

    planned = " planned" if gh.dry else ""
    print(
        f"{len(rows)} rows and {len(packages)} work packages; {len(by_id)} issues and "
        f"{len(pulls)} merged pull requests found; {gh.writes} writes{planned}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--dry-run", action="store_true", help="print the writes and send none")
    parser.add_argument(
        "--branch",
        default=os.environ.get("MIRROR_BRANCH") or "main",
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
