---
type: Ruling Record
title: "8.2 p941: The development tooling's remaining items done as chores, agreed 21 December 2026"
description: "Records the author's rulings at the chore of pull request 941: the input note on development tooling's remaining items are done now as chores, one pull request each; the window picture is a host capability; the QA agent lives in Claude Code and Antigravity from one source; feedback bundles stay beside the checkout; and the hard stop is measured now."
---

#### 8.2 p941: The development tooling's remaining items done as chores, agreed 21 December 2026

The input note on development tooling (`docs/plans/sessions/dev-tooling-and-qa.md`, on the branch `feat/dev-tools`)
left five decisions open. It recommended D3's restart notice and reload scope as one chore now, which pull request 936
did, and D1 (Comment Mode), D2 (the window picture) and D5 (the QA agent) to the re-plan after Phase 8's close
(RUL-P8.4-13). Once 936 was ready the author asked what came next, then said: "I would like to do the dev tooling notes
other items also as chores here." The session put the three decisions that the chores need in one `AskUserQuestion`
call, each with the note's recommendation first. The author took two recommendations and chose against the third.
This pull request, D3's front-end rebuild, is the first of those chores, so the rulings are recorded here.

| # | Decision | Consequence | Clause changed, and when |
|---|---|---|---|
| RUL-p941-1 | **The note's remaining items are done now, one chore and one pull request each, in this session** (*against the recommendation* of the note's open decision 1, which sent D1, D2 and D5 to the re-plan). The order: D3's front-end rebuild, D4's hard stop, D2's window picture, D1's Comment Mode, D5's QA agent. D4 is measured now as a chore, which settles open decision 4 | No Phase 8 amendment and no re-plan entry carries these items; each chore records its own specification changes | None in this pull request beyond its own; open: the chores of the hard stop, the window picture, Comment Mode and the QA agent |
| RUL-p941-2 | **The window picture is a host capability of the plugin interface, D2 (A)** (*the recommendation*): a call that returns a picture of the window, each open view's own saved picture composed at its box. The candidate rasteriser, SnapDOM, is vetted and measured first; if it fails, the chore falls back to (B), pictures from outside | The plugin interface gains a call while its version stays 0 (RUL-7.07-3); the build's licence gate checks the rasteriser | Open: the window picture's chore |
| RUL-p941-3 | **The QA agent lives in both Claude Code and Antigravity, from one source** (*against the recommendation* of Claude Code first). Antigravity's schema is checked before anything is written for it, and the Claude Code hook that guards the agent fails closed on its own | Two homes are generated from, or kept in step with, one source; neither home's guard depends on the other | Open: the QA agent's chore |
| RUL-p941-4 | **Comment Mode's bundles stay beside the checkout, in `.nanopnp/feedback/` under the starting folder, ignored by git, with `$NANOPNP_FEEDBACK` overriding the folder** (*the recommendation*), not in the user's configuration folder | A bundle does not survive a fresh clone; `just clean-feedback` removes them | Open: Comment Mode's chore |
