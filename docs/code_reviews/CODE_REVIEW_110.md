# Code review 110: the mirror extended to the work packages

2026-11-28 · branch `claude/quirky-pasteur-w1hw0z`, head `ff963b6` on base `4b84f83` · scope: one commit, 4 files,
+252 −92, read from `git diff 4b84f83...ff963b6`, against the chore's statement (the author's third ruling: each work
package mirrored as an issue labelled `wp` and its phase, with its phase's milestone), §8.4.6, the plan folders under
`docs/plans/phase-*/`, the status lines `/np-plan` and `/np-implement` write, and the list of merged pull requests ·
reviewer: `np-reviewer`, Opus 5.5 at medium effort, a follow-up review, no hunt findings · status: completed.

Probes: the 303 register and archive rows' keys, titles, bodies, phase labels, milestones, open state and close reason
under the script at `4b84f83` and at `ff963b6`, compared field by field (none differs); every work package the plans
give, with its phase, title, source, first paragraph and state (99: WP1 to WP60, WP5.01 to WP5.21, WP5.27, WP5.28,
WP6.01 to WP6.16; 96 closed, WP6.14 to WP6.16 open); a scratch `phase-7` folder, planned and not started, with a
package by heading and one with its own plan, before and after the fix; the 223 merged pull requests' titles against
the package ids; `uv run --no-project .github/scripts/mirror_items.py --dry-run` with the session's read token, before
and after the fix (both "303 rows and 99 work packages; 0 issues and 223 merged pull requests found; 985 writes
planned"). `ruff`, `ruff format` and `mypy --strict` on the script. No test covers `.github/scripts/`, and none was
added (§8.2.13 N1). No suite run by hand; the commit hook gated the fix. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Medium | `.github/scripts/mirror_items.py:539-547`, `:567`, `:576` | Axis 2 (a gate that returns a plausible wrong answer). A phase counts as open only while its plan's status starts `in progress`. `/np-plan` writes a new phase's plan as `**Status: planned, not started**` (`.claude/skills/np-plan/phase.md:63`), so on the push of the next phase's plan every one of its packages, those by heading and those with a plan `planned, not started`, would be opened and closed at once as completed, and the board would show the planned phase as done: the opposite of the ruling's "shows what is planned before a pull request opens". Confirmed with a scratch `phase-7` folder | Fixed in `60ba24e`: `OPEN_PHASE_RE` takes `planned` or `in progress`; the scratch packages read open, the 99 real ones unchanged |
| 2 | Low | `.github/scripts/mirror_items.py:571-580` | Axis 2. A package named only by a heading in its phase's record took the phase's state, so in a phase still in progress it would be mirrored as open, though the record "states nothing that holds now": an entry moves there when it is delivered or replaced. None does today (the Phase 6 record has no package heading). Doubt | Fixed in `60ba24e`: such a package is closed as completed in a running phase too |
| 3 | Low | `.github/scripts/mirror_items.py:595`, `:28-34`; `docs/plans/sessions/github-platform.md:52-53` | Axis 2. A package read from the record was said to be "Mirrored from its phase's plan"; and the docstring and the page gave the close rule as "its phase is no longer in progress", which findings 1 and 2 change. Confirmed | Fixed in `60ba24e`: the body says "its phase's record" for one; the docstring and the page give the rule as it now is |

## Checked and found true

- **The register's rows are unchanged by the refactor.** The generic `Item` gives every one of the 303 rows the
  title, body, labels, milestone, state and close reason the old `Item` did. `CLOSED_AS[status]` is now read for every
  closed row at read time rather than at close, which is safe: `read_rows` already refuses a status outside
  `OPEN_STATUSES` and `CLOSED_AS`. A row gone from the register still closes as completed; only a `WP` key closes as
  not planned. The write order (open rows, packages, closed rows, pull requests) changes only which items a budget
  stop defers.
- **The packages read.** Each own plan's H1 matches `# WPn — title`; each heading `### WPn — title` in a phase's plan
  or record is found, and the two range headings ("WP35 to WP51, delivered", "WP6.01 to WP6.13 — delivered") are
  rightly skipped, their packages having plans. An own plan wins over a heading, a plan over its record, an earlier
  phase over a later one; no id is claimed by two phases. Titles lose a heading's `— **merged**` and its trailing
  citation list. Phase 4's record says `in progress` and is rightly not read for the phase's state. WP5.22 to WP5.26,
  never planned, are absent; Phase 0's `WP-A1` style ids are not packages and are skipped.
- **Idempotence.** The marker `<!-- wp-mirror: WPn -->` is matched by `MARKER_RE` and found on an issue labelled `wp`
  or opened by the workflow; the body is a function of the plans and the merged pull requests alone, so a run with
  neither changed writes nothing to a package's issue.
- **The pull requests naming a package.** The body lists those whose titles name the id, so an amendment's title
  naming a range ("WP6.10 to WP6.16 numbered", #226) is listed under its two ends only. That is what the body's label
  says, and the plan links the rest; kept.
- **The prose.** `CONTRIBUTING.md`, the workflow's comment and the page's counts (99 packages, three open, some 985
  writes, three runs) match the dry run.

## Not assessed

- A live run against GitHub: only a read token was used.
