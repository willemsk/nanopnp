# A package's PR, branch and stream

`/np-implement` and `/np-ship` read this file after `core.md`—and `/np-carry` reads it instead of `core.md`—to locate the package they work on. `/np-plan phase` and `/np-ship phase`, which add and remove a stream's line, read its *Streams* section (§8.4.4).

## The package's PR and branch

`/np-implement` and `/np-ship` always work on the head of the package's PR, and never infer the branch from `git branch --show-current`.

Every package has two pull requests, or the plan's and a stack where its `Delivery` row names one (§8.4.4; `stack.md`): the plan's PR (`docs: plan WP<n>: <title>`, with no em dash), which carries the plan, its new requirement identifiers, and its ruling record and is approved when the author merges it; and the package's PR (`feat: WP<n> — <what it delivers>`), which carries the build from `main`. Follow these steps to locate and check out the package's PR:

1. **Locate the PR among open PRs against `main`** (a stack's upper parts have other bases; `stack.md`): When given `wp <n>`, match a title containing `WP<n>` followed by an em dash; otherwise, match a title that names a package.
   - **One match:** Select that PR.
   - **Multiple matches:** Where they are the parts of one stack, follow *Finding a work package's parts* in `stack.md`. Otherwise, ask the user which PR to use.
   - **No match, and the plan is on `main`:** `/np-implement` works on the session's branch for `wp <n>` (or for the next package named in the stream's `current.md`). If that branch still holds the merged plan's commits, restart it with `git checkout -B <branch> origin/main` and land its first commit with `--lease <the sha last pushed>` (`land.md`, step 7).
   - **No match, and the plan's PR is open:** The plan is waiting for the author's merge; stop and report that.
   - **No match otherwise:** Ask the user for the PR or branch.
2. **Fetch and check out `<head>`:** Run `git fetch origin <head>`. If a local `<head>` branch has commits that `origin/<head>` lacks, check it out, keep those commits, and gate and push them; otherwise, run `git checkout -B <head> origin/<head>`. Never reset a branch that holds unpushed commits. Read the plan from this tree.
3. **Push authorisation:** Checking out that PR authorises pushes to `<head>`, regardless of what a session instruction says about its own branch. If the harness refuses the push, stop and report the refusal.

## Streams

§8.4.4 governs streams: up to three streams may be open, each covering one phase, built one package at a time, with at most one phase close open at a time. `docs/plans/current.md` holds one line per open stream giving its phase, its series, and a link to its position page. Only a phase plan adds a line and only its close removes it; no other package edits `docs/plans/current.md`, regardless of how many streams are open. The line holds no state and no next step (the stream's position page holds those). A close that leaves no stream open puts `No stream is open.` and the next step in its place, and the next phase plan replaces that line.

While more than one stream is open, follow these rules:

- `/np-implement`, `/np-ship`, and `/np-carry` require `wp <n>`; if it is omitted, ask which package to work on.
- Edit only your stream's position page (`docs/plans/phase-<p>/current.md`).
- Any dependency your package needs from another stream is named in your phase plan; until it merges, wait for it or amend the phase plan (`/np-plan amend`).
- Bring a branch that is behind `main` up to date with `just land <log> --onto-main` (`land.md`, step 7), which renumbers any requirement identifier the branch adds under a number `main` holds. Review items, review reports, and ruling records are named after their unit and need no renumbering.
