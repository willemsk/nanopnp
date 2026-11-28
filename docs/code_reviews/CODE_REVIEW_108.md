# Code review 108: the chore that mirrors the review register to GitHub issues

2026-11-28 · branch `claude/quirky-pasteur-w1hw0z`, head `90fc814` on base `52d69fc` · scope: one commit, 6 files,
+483, read from `git diff 52d69fc...90fc814`, against the chore's statement (no plan) and its permission lines, §8.4.6,
§8.2.57 BG3, §8.2.58 BH1, `archive_items.py`'s and `decisions.py`'s reading of a row, the register and the archive, and
GitHub's documentation of a project's board layout · reviewer: `np-reviewer`, Opus 5.5 at high effort, with six hunt
findings · status: completed.

Probes: `uv run --no-project .github/scripts/mirror_items.py --dry-run` before and after the fixes (both end "83 rows;
0 issues found; 65 issue writes planned", the write list identical line for line); the cells, milestone and phase
labels of all 303 rows of the register and the archive under the reviewed script and the fixed one (identical);
`split_cells`, `phase_numbers` and the mention guard on hand-written rows (an unbalanced `[`, a ruling "left by WP5.03;
Phase 7's …", a `;` inside parentheses, `@name` in prose, in a code span and in a fence); every mirrored body searched
for an `@name` outside code (none today); the longest title (112 characters) and body (8,969 characters) against
GitHub's limits; `mypy --strict` on the script. No test covers `.github/scripts/`, and none was added (§8.2.13 N1).
No suite run by hand; the commit hook gated the fix. Line numbers are the reviewed head's.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Medium | `.github/scripts/mirror_items.py:142-155` | Axis 2, the statement ("the milestone `Phase <n>` of the phase that owns the item"). `phase_numbers` took every `WPn.m` and `Phase n` of the ruling and `milestone` the lowest, so a ruling that keeps its provenance, as REV-290 to REV-303 do ("fixed by …; left by …"), would file a row later ruled "left by WP5.x; Phase 7's …" under Phase 5. Today's open rows come out right: REV-294 is open and unruled, so the phase that left it (6) still owns it until its close rules it (§8.4.6). Hunt finding 1. Confirmed | Fixed in `5114255`: the ruling is split at each `;` outside parentheses and brackets; the phases come from the clauses that are not "left by" or "fixed by", then from the "fixed by" clauses, then from the "left by" ones; labels and milestone read the same list. Every row's milestone and labels are unchanged today |
| 2 | Low | `.github/scripts/mirror_items.py:254-263` | Axis 2. `issues_by_id` listed only issues labelled `rev`, so a label removed by hand made the next run open a second issue; it also matched the marker anywhere in the body, where the docstring says the body starts with it, and kept the newest of two. Hunt finding 2. Confirmed | Fixed in `5114255`: all issues, oldest first; the marker must start the body, on an issue labelled `rev` or opened by `github-actions[bot]`, so a marker pasted into another's issue takes it over no more than before |
| 3 | Low | `.github/scripts/mirror_items.py:225-232` | Axis 3 (a gate that stops partway). A 403 or 429 secondary rate limit ended the run with no retry, leaving the issues half written until the register next changes or a dispatch. Hunt finding 3. Doubt | Fixed in `5114255`: a 429, or a 403 whose body names a rate limit, is retried up to twice after `Retry-After` (60 s without one); any other error stops the run as before |
| 4 | Low | `.github/scripts/mirror_items.py:193-194` | Axis 2. The issue's banner named title, body and labels as what the next run rewrites; it rewrites milestone and state too. Hunt finding 4. Confirmed | Fixed in `5114255` |
| 5 | Low | `.github/scripts/mirror_items.py:93-109`, `:118-119` | Axis 2. `split_cells` counted `[` and `]` across a cell, so an unbalanced bracket in prose ("an interval [0, 1)") merged the cells after it and stopped the whole run. The kept scripts read a row otherwise: `decisions.py`'s `CELL` protects code spans and `\|` alone. Hunt finding 5. Confirmed | Fixed in `5114255`: the split is `decisions.py`'s rule; all 303 rows parse to the same cells |
| 6 | Low | `docs/project/review-findings.md:24-26` | Axis 2. The header named this page as the mirror's only source and trigger; it writes from `review-items.md` too and runs on a change to either or to `review-archive.md`. Hunt finding 6. Confirmed | Fixed in `5114255` |
| 7 | Medium | `.github/workflows/mirror-items.yml:19`, `:29-36` | Axis 1, the permission lines. `workflow_dispatch` runs the workflow and the script of the branch it is dispatched on, so a session that can dispatch (the GitHub tools' `run_workflow`) could write issues, with `issues: write`, from an unmerged register or an unreviewed script; the statement says the mirror copies the register on `main`. `actions/checkout` also left the token in `.git/config` for the script's step, which needs none. Confirmed | Fixed in `5114255`: the job runs only where `github.ref` is the default branch; checkout sets `persist-credentials: false` |
| 8 | Low | `.github/scripts/mirror_items.py:183-199` | Axis 1, `CLAUDE.md`'s *Git* (an `@name` in an issue notifies its owner). The mirror copies the register's prose into issue bodies, so an `@name` written there outside code would notify a GitHub user from an automated run. None is present today. Doubt | Fixed in `5114255`: `quiet_mentions` puts a zero-width space after an `@` that starts a word outside code spans and fences, in the ruling and the section |
| 9 | Low | `docs/plans/sessions/github-platform.md:33-34`; `CONTRIBUTING.md:27` | Axis 2. The page said a board grouped by milestone "has a column per phase": a board's columns take only a single-select or iteration field, and grouping by milestone gives a horizontal section per phase. `CONTRIBUTING.md` said each issue has the milestone of the phase that owns it; a row whose ruling names no phase (the chores' REV-295 and REV-299, REV-276, the `post-1.0` rows) has none. Confirmed | Fixed in `5114255`: both pages say so |

The hunt's findings:

| Hunt | Outcome |
|---|---|
| 1. `phase_numbers` files an item under the package that left it | Fixed in `5114255` (finding 1). Its premise holds for a ruled row that keeps "left by", not for REV-294, which is open and owned by the phase that left it; the fix keeps that row's Phase 6 and takes a named owner first, as the hunt proposed |
| 2. A removed `rev` label opens a duplicate | Fixed in `5114255` (finding 2) |
| 3. A secondary rate limit stops the run | Fixed in `5114255` (finding 3) |
| 4. The banner omits milestone and state | Fixed in `5114255` (finding 4) |
| 5. An unbalanced `[` stops the run | Fixed in `5114255` (finding 5) |
| 6. The header names one page as the trigger | Fixed in `5114255` (finding 6) |

## Checked and found true

- **The permissions.** Top-level `permissions: {}`; the job holds `contents: read` and `issues: write`, the least that
  creating labels, milestones and issues and editing issues takes. The script writes only `POST` to labels,
  milestones and issues and `PATCH` to the issues it found by its marker; it reads no comment and deletes nothing.
  It edits only `rev` and `phase-<n>` among an issue's labels and only a milestone named `Phase <n>`, as the statement
  says. With finding 7 a run is reached only by a push to the default branch or a dispatch on it.
- **The concurrency.** One group, no cancel: a run in progress finishes; a later push replaces a pending run, which
  checks out its own, newer commit, so no change to the register goes unmirrored.
- **Idempotence.** An issue is written only where its title, body (CRLF folded, stripped), labels, milestone or state
  differ; a closed row reopened sets the state alone. A row archived or gone closes its issue with the archive's
  status's reason. The dry run without a token takes the repository as empty and creates nothing.
- **The register stays the record.** No clause changes, rightly: §8.4.6 names the register, and the banner,
  `CONTRIBUTING.md` and the register's header all say a comment is not a record. The script is stdlib only and runs
  with `--no-project`, so the workflow installs nothing of the package.
- **The platform page's other claims.** A workflow's token cannot write to a Projects board; a user-owned project
  takes a classic token with `project`; a board cannot group by label; auto-add takes issues created or updated after
  it is switched on.

## Not assessed

- A live run against GitHub: no token was used, so the first run's writes, the 80-per-minute secondary limit against
  the one-second pause, and the auto-add filter are read, not observed.
