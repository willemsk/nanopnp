# GitHub's issues, projects and wiki: what they would change here

**Status: decided by the author, 28 November 2026, at a `/np-chore`: the review register is mirrored to issues, one way, with a milestone per phase for a Projects board the author sets up; on the author's second ruling the same day, the archive is mirrored as closed issues and each merged pull request gets its phase's milestone, so the board shows the whole record; on the author's third, each work package is mirrored too; no wiki.**

The question was whether moving the project's records (the review register, plans, reviews) onto GitHub, partly or
wholly, would lighten what each session reads and ease collaboration.

## What a session reads

- **A file in the tree costs nothing until it is opened.** Some 1.4 million words of records sit under `docs/plans/`,
  `docs/code_reviews/` and `docs/project/`, but [the reading baseline](reading-baseline.md) counts what sessions
  actually read before their first edit: a median of about 8,000 words of project text in a build window, and 10,000 to
  32,000 in a planning window, of which `CLAUDE.md` is 2,330.
- **Most of a session's opening context is not the repository's.** The same record puts the context at a session's
  start at 92,000 to 98,000 tokens, mostly the app's and the account's plug-ins (their tool and skill lists). Plug-ins
  this project does not use are switched off in the account's settings on claude.ai, not in the tree; that is the larger
  lever.
- **The same records read through GitHub would cost more, not less.** An issue arrives through the GitHub tools as
  JSON with its metadata, and only while that connection works; it failed at the start of the session that wrote this
  page.

## What each GitHub feature would add

- **Issues.** Already used: two issue forms, `CONTRIBUTING.md` asks for an issue first, and a failed nightly run opens
  one. The register stays the record because the gate, `decisions.py`, `archive_items.py` and `duplicates.py` read it,
  and a row is set `fixed` in the commit that fixes it (§8.4.6). **Ruled:** `.github/workflows/mirror-items.yml` copies
  each open row to an issue labelled `rev` and its phases, and closes it when the row is fixed, declined, wontfix or
  archived. People comment there; a comment is not a record, and what it settles goes into the register.
- **Projects.** The author asked for a visual board of what is being done and planned. A workflow's own token cannot
  write to a project, and one owned by a personal account takes a classic personal access token with the `project`
  scope. None is needed: a project's built-in *auto-add* workflow (one on the free plan) takes in every issue matching
  `is:issue label:rev,wp` (a comma is *or*), and its default *item closed* workflow sets them *Done*. A board cannot group by label, so the
  mirror also gives each issue the milestone `Phase <n>` of the first phase its ruling gives it to; a board grouped by
  milestone has a horizontal section per phase, its columns still the status (a board's columns take only a
  single-select or iteration field). A row whose ruling names no phase, a chore's or a `post-1.0` one, has none.
  Auto-add takes only issues created or updated after it is switched on, so the project is set up before the mirror's
  first run, or its existing issues are added once by hand.
- **The record before the mirror.** The author asked to see the whole development record. Its delivered work is
  already on GitHub as the merged pull requests, one or more per work package, so none is re-created: the mirror gives
  each the milestone of the phase its title names (an undotted `WPnn` is looked up in `docs/plans/phase-*/`), or else
  that of the pull request merged before it. A pull request filed under the wrong phase is moved by naming its work
  package or phase in its title: the mirror rewrites a `Phase <n>` milestone set by hand. **Ruled too:** the 220 archived review items become issues, opened and
  closed at once, their phase read from their ruling, else from the section's *Found* line or first paragraph; 14 name
  none and stay without a milestone. The first mirror makes some 780 writes for these, above GitHub's limit of 500
  content writes an hour, so a run stops at 400 and the daily run finishes it; the archived issues notify watchers once each.
  The author adds the merged pull requests to the board once by hand (search `is:pr is:merged`): the free plan's one
  auto-add rule filters on the `rev` and `wp` labels, which no pull request carries.
- **Work packages.** **Ruled too:** each work package is an issue labelled `wp` and its phase, with its phase's
  milestone, so the board shows what is planned before a pull request opens. The plans are its record: a package's
  own plan (`docs/plans/phase-<n>/wp*.md`), or for one planned by scope or before the plans had files, its heading
  `WPn — title` in its phase's plan or record. Its body is the plan's status paragraph, a link to the plan and the
  merged pull requests whose titles name it; it closes as completed when its plan says delivered or merged, when its
  phase's plan no longer says the phase is planned or in progress, or when only the record names it. Ninety-nine
  packages, three of them open (WP6.14 to WP6.16); the first mirror's writes grow to some 985, so it takes three daily
  runs, or a dispatch an hour after each run.
- **Wiki.** A separate repository, not reviewed in pull requests, not versioned with the code, and out of the agents'
  reach. **Ruled: no wiki;** the documentation site stays the one home of pages. The author disables the wiki under the
  repository's *Settings → Features*.

## When to look again

When a second person contributes regularly, or the issues' comments start to carry decisions, a two-way flow may earn
its cost.
