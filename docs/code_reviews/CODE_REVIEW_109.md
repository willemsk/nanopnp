# Code review 109: the mirror extended to the archive and the merged pull requests

2026-11-28 · branch `claude/quirky-pasteur-w1hw0z` (PR #233), head `1f12097` on base `3ff803d` · scope: one commit, 5
files, +264 −101, read from `git diff 3ff803d...1f12097`, against the chore's statement (the author's second ruling:
each merged pull request gets its phase's milestone, and the 220 archived items become issues opened and closed) and
its permission lines, §8.4.6, the plan folders under `docs/plans/phase-*/`, the register, the archive, and the list of
merged pull requests · reviewer: `np-reviewer`, Opus 5.5 at high effort, no hunt findings · status: completed.

Probes: `uv run --no-project .github/scripts/mirror_items.py --dry-run` with the session's read token, before and after
the fixes (both end "303 rows; 0 issues and 223 merged pull requests found; 789 writes planned": one more pull request
has merged since the statement's 222); the 83 register rows' phase labels, milestones and bodies under the reviewed
script `3ff803d` and the new one (one differs, REV-280, a `fixed` row now filed under Phase 6 from its *Found* line, as
the ruling intends; no open row differs); the milestone of each of the 223 merged pull requests set beside its title;
the archive's milestones (Phase 4 118, Phase 5 80, none 14, Phase 1, 2 and 6 two each, Phase 0 and 3 one each, which
gives the page's 220 and 14) and a sample of 25 rows read against their ruling and *Found* line; the write order
against the budget (labels 13, milestones 12, then 68 open rows, 15 closed register rows and 220 archived ones at two
writes each, then 223 pull requests: 400 and 389, two runs); the rate-limit path with a stubbed 403. `ruff` and
`mypy --strict` on the script. No test covers `.github/scripts/`, and none was added (§8.2.13 N1). No suite run by
hand; the commit hook gated the fix. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Low | `.github/scripts/mirror_items.py:327-335`, `:546-547`; `.github/workflows/mirror-items.yml:9-11` | Axis 3 (a gate that stops partway). The budget caps one run at 400 writes, but the push this pull request's merge makes runs the first 400, and any push to the register, a dispatch or the 04:41 schedule within the hour runs the other 389: some 790 in the hour, over GitHub's 500. The writes past the limit get a 403 "secondary rate limit", retried twice after `Retry-After`, then the run fails red, where the statement says a run stops and the next carries on. No harm to the record (every write is idempotent, an issue opened but not closed is closed by the next run), but a red run and three minutes of waits. Doubt | Fixed in `8272c66`: a write still refused for a rate limit after its retries raises `BudgetSpentError`, so the run stops as at the budget and says at which write; a read so refused still fails the run. Checked with a stubbed 403 on a `POST` and a `GET` |
| 2 | Low | `.github/scripts/mirror_items.py:72` | Axis 1, §8.4.2 (a comment that says why). The pause's comment still said it keeps "a first run of some sixty issues" under the secondary limit; a run is now up to 400 writes, and the pause is what holds them under 80 a minute. Confirmed | Fixed in `8272c66` |
| 3 | Low | `docs/plans/sessions/github-platform.md:45-46` | Axis 2. The page says "auto-add takes issues only". A project's auto-add filter takes pull requests too (its default is `is:issue,pr is:open`); the hand step is needed because the free plan's one rule filters on `label:rev`, which no pull request carries. Doubt (GitHub's documentation was not opened in this session) | Fixed in `8272c66`: the page gives that reason instead |
| 4 | Low | `.github/scripts/mirror_items.py:20-25`, `:497-498`; `docs/plans/sessions/github-platform.md:38-41` | Axis 2. A pull request's phase is a heuristic: one whose title names no package inherits the one merged before it, so #131 (the author's comments on the notebooks of WP54, a Phase 4 package) is filed under Phase 5 because #128, the Phase 5 plan, merged first. A `Phase <n>` milestone the author sets on it by hand matches `PHASE_MILESTONE_RE` and is overwritten by the next daily run; nothing said how to move it. Confirmed | Fixed in `8272c66`: the docstring and the page say a pull request is moved by naming its package or phase in its title. The heuristic itself is the statement's and is kept |
| 5 | Low | `.github/scripts/mirror_items.py:24-25`, `:237` | Axis 2. The module docstring named only the *Found* line as a closed row's fallback, not the first paragraph the code reads after it; `milestone()`'s docstring said "the first phase the row's ruling gives it to", where the phase may now come from the section. Confirmed | Fixed in `8272c66` |

## Checked and found true

- **`pull-requests: write` is needed.** The issues endpoints addressed to a pull request (`PATCH
  /repos/{repo}/issues/{n}` with a milestone, as labels and assignees) are authorised by the token's *Pull requests*
  permission, not by *Issues*; with `issues: write` alone the milestone writes get "Resource not accessible by
  integration", the failure `actions/labeler` documents. Listing `/pulls` needs its read, which write includes. What
  else it grants: opening, editing, closing and commenting on pull requests, and reviewing them (an approval needs the
  repository's *Allow GitHub Actions to create and approve pull requests*). It does not grant a merge, which takes
  `contents: write`, still `read`. Only the script on the default branch holds the token: `push` is limited to `main`,
  `schedule` runs on the default branch, `workflow_dispatch` is skipped elsewhere by the job's `if`, no
  `pull_request` trigger exists, and checkout keeps `persist-credentials: false`. The script writes to pull requests
  only `milestone`, and only where the current one is none or named `Phase <n>`. No release milestone exists to be
  overwritten (`release.yml` makes GitHub Releases, not milestones).
- **The schedule and the `if`.** A scheduled event carries no `repository`, so the `default_branch` comparison would
  skip it; the added `event_name == 'schedule'` arm is the only way in, and GitHub runs a schedule on the default
  branch alone. `MIRROR_BRANCH` falls back to `main`, today's default; the script falls back to `main` too. A
  scheduled run with nothing changed makes only reads (about ten pages), far under the token's 1,000 requests an hour.
  Thirty minutes covers 400 writes at a second's pause and three 60 s waits.
- **The phase lookup.** `wp(\d+)(?![.\d])` takes `wp5-…` to `wp60-…` and none of `wp5.01-…`; an undotted WP1 to WP4,
  with no plan, takes WP5's Phase 0; a dotted `WPn.m` gives `n`; "WP5." at a sentence's end stays the undotted WP5,
  Phase 0, rightly. "Phases 4 to 6" names none and inherits, as #70 does.
- **The open rows are unchanged**, as the statement says: labels, milestones and bodies of all 68 open register rows are
  identical under both scripts. An open row's *Found* line is not read.
- **The archive's issues.** Each archived row is opened with its `rev` and phase labels and milestone, then closed
  with its status's reason; a budget stop between the two leaves it open until the next run's `changes` closes it,
  found by its marker on a `rev` issue. No archived row lacks a section; the archive's links resolve from the same
  directory as the register's.
- **The prose.** The register's header, `CONTRIBUTING.md` and the workflow's comment say what the script now does; the
  page's counts (220 archived, 14 with no phase, some 780 writes) match the dry run.

## Not assessed

- A live run against GitHub: only a read token was used, so the permission of a milestone write on a pull request,
  the secondary limit's response and the auto-add filter are read from documentation and experience, not observed.
- The phase of each merged pull request was read beside its title for the inherited ones only in outline: the
  heuristic is the statement's, and finding 4 gives the correction path.
