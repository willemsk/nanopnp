# Finishing a level

The final section of `core.md` sends a session here before opening or updating a pull request or writing a level's report (`core.md`; §8.4.4).

## The author's page

*The In brief*—the opening section of every plan and pull request—is defined in `in-brief.md` beside this file, and *Putting a choice to the author* is in `author.md` (§8.2.33 AI7). Read `in-brief.md` at any step that writes an In brief, and read `author.md` at any step that puts a choice to the author.

## The PR contract

- **Opening and reusing PRs:** Open or reuse the branch's pull request against `main` without asking. Reuse an existing PR only after verifying its repository, exact head branch, and `main` base. Where the change arrives as a stack, `stack.md` beside this file gives each part's base, title and description. Keep human edits and review evidence. If you cannot create the PR, report the blocker and the pushed branch.
- **PR titles:** Use `feat: WP<n> — <what it delivers>` for a feature work package, or `fix: WP<n> — <what it delivers>` for a package that fixes findings. Name a work-package plan's PR `docs: plan WP<n>: <title>`, without an em dash, so that `package.md`'s search does not mistake it for the package's PR (§8.4.4). Name any other plan level's PR after its commit's subject.
- **PR body:** Start with `## In brief` (`in-brief.md`; a part of a stack puts its chain above it, `stack.md`, *The description*), then fill in `pr-template.md` beside this file and tick the Verification checklist only for checks that actually ran. Report concrete numbers rather than adjectives: state convergence rates with their meshes, route agreement, and timings, each with its stabilisation mode. Never omit "Specification changes"; write "None." if there are none. Link derivations and tables rather than copying them, and end with this session's attribution footer. On a reused PR, bring the body up to date with the tree's current state; if the review changed an author's decision, update the In brief as well.

## Report and stop

- Every level ends with the report named by its level file, then stops.
- `/np-implement` pauses after its report for compaction, and `/np-ship` then runs in that session or a fresh one. Any finding against a decision made by the implementing session that the review leaves open and that outlives the session becomes an open review item for the author (§8.2.33 AI4; §8.2.56 BF5; §8.2.58 BH1).
- A level of `/np-plan` pauses after its report for compaction, and `/np-plan <level> [n] review` then reviews the plan and summarises it for approval (`np-plan/review.md`).
