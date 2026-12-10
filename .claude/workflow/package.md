# A package's PR, branch and stream

`/np-implement` and `/np-ship` read this file after the core, and `/np-carry` in its place, to find
the package they work on. `/np-plan phase` and `/np-ship phase`, which add and remove a stream's line, read its
*Streams* (§8.4.4).

## The package's PR and branch

`/np-implement` and `/np-ship` work on the head of the package's PR, never inferred from
`git branch --show-current`.

A package has two pull requests (§8.4.4). The plan's, `docs: plan WP<n>: <title>` with no em dash,
carries the plan, its new requirement identifiers and its ruling record; the author approves the plan
by merging it. The package's, `feat: WP<n> — <what it delivers>`, carries the build from `main`; the
steps below find it.

1. Find the PR among the open PRs against `main`: with `wp <n>`, a title with `WP<n>` and an em dash
   after it; without, a title that names a package.
   - One match: take it. Several: ask.
   - None, and the plan is on `main`: `/np-implement` works on the session's branch, on `wp <n>` or
     else the package the stream's `current.md` names next. Where that branch still holds the merged
     plan's commits, restart it (`git checkout -B <branch> origin/main`) and land its first commit
     with `--lease <the sha last pushed>` (`land.md`, step 7).
   - None, and the plan's PR is open: the plan waits for the author's merge. Stop and say so.
   - None otherwise: ask for the PR or branch.
2. Run `git fetch origin <head>`. If a local `<head>` has commits that `origin/<head>` lacks, check it
   out, keep them, and gate and push them; otherwise run `git checkout -B <head> origin/<head>`.
   Never reset a branch that holds unpushed commits. Read the plan from this tree.
3. The command authorises pushes to that head, whatever a session instruction says about its own
   branch. If the harness refuses the push, stop and say so.

## Streams

§8.4.4 rules the streams: up to three, each one phase, built one package at a time, with one close
open at a time. `docs/plans/current.md` holds one line per open stream: its phase, its series and a
link to its page. A phase plan adds the line and its close removes it; no other package edits it,
however many streams are open. The line holds no state and no next step (the stream's page does).
A close that leaves no stream open puts `No stream is open.` and the next step in its place, and
the next phase plan replaces that line. While more than one stream is open:

- `/np-implement`, `/np-ship` and `/np-carry` take `wp <n>`. Without it, ask which package.
- Edit only your stream's position page, `docs/plans/phase-<p>/current.md`.
- What your package needs from another stream is named in your phase plan. Until it is merged, the
  package waits for it, or the phase plan is amended (`/np-plan amend`).
- A branch behind `main` is brought up to date by `just land <log> --onto-main` (`land.md`,
  step 7), which renumbers each requirement identifier the branch adds under a number `main` holds.
  Review items, review reports and ruling records are named after their unit and need none.
