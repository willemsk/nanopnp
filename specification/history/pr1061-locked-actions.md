---
type: Ruling Record
title: "8.2 p1061: The workflows' actions locked to commits, agreed 24 December 2026"
description: "Records the author's two rulings at the chore of pull request 1061: GitHub's lockfile fixes the commit of every action, and Dependabot updates them monthly through a narrow exception in the protected-paths check."
---

#### 8.2 p1061: The workflows' actions locked to commits, agreed 24 December 2026

The workflows named six outside actions by tag, which whoever controls an action can move to other code. The author
asked on 24 December 2026 for them to be locked to commits, and was then asked two questions, by which method and how
the locks are kept up to date.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p1061-1 | **GitHub's lockfile, not a commit SHA in each `uses:` line.** The session recommended the SHAs, because no action used here uses another one, so the lockfile's cover of those adds nothing yet, and because a cloud session cannot run the lock tool. The author chose the lockfile, which keeps the versions readable and GitHub's vulnerability alerts working | `.github/workflows/actions.lock`, written by `gh actions-lock` on the author's computer, now and whenever an action is added. The `uses:` lines name full versions at the commits that ran before. `tier12` is named with `$/`, so a release's full matrix takes its steps from the workflow's commit, as it took `ci.yml` already, and no longer from the tag under test. CI's `lint` job checks the lockfile with GitHub's own action, itself locked | §7.6, in this pull request |
| RUL-p1061-2 | **Dependabot updates the actions in one pull request a month, and `protected paths` lets it.** Not chosen: the same pull request with the check red, which teaches the author to merge past it, and updates only on request, which leaves a security fix to memory | `.github/dependabot.yml`: monthly, one group, no release younger than 7 days. `.github/workflows/guard.yml` opens `.github/workflows/` and `.github/actions/`, and nothing else, to a pull request that `dependabot[bot]` opened from a branch of this repository. The author merges each. The Python and npm packages keep their own procedure | §7.6, in this pull request |
