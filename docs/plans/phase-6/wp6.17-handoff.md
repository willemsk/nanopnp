# WP6.17 hand-off

## Step

Plan, finished and amended twice at the author's request: the rulings are recorded, the plan is written and
self-checked, and its pull request, [#649](https://github.com/willemsk/nanopnp/pull/649), is open for the
author's merge. The planning model is Fable 5.2 at high effort (BF9).

## Done

- `93eca09` `docs: WP6.17 plan draft`, `3550a12` `docs: WP6.17 implementation plan`, `0fb4999` `docs: WP6.17
  implementation plan, the interface's version` and the hand-off commits to `a068233`, pushed.
- `aef9ca1` `docs: WP6.17 implementation plan, N1's rewording put to Phase 7`: RUL-6.17-4 in the record and its
  holds file; REV-6.17-4, new; [the plan](wp6.17-the-installed-packages.md)'s D1, its grounding, item 1's and
  item 7's details, item 7 and *Out of scope*; `current.md`.
- A last commit with this note. Pull request 649's body is brought to the amended plan.

## Measured

- VER-17's pore at `R` 50 nm run from a case file, one thread: `pnp` 0.154 % from the closed form, 0.7 s for the
  walk.
- A prototype of the fixture's term on the same case: 0.155 % from 1.5 times the closed form; the indicator and
  the reaction route agree to 1.8 × 10⁻¹².
- The plan: 3,760 words; 1,650 outside *Grounding* and *Implementation details*, the cap itself; 885 in
  *Implementation details*; an In brief of 275, its cap.
- `docs/plans/phase-6/current.md`: 499 words of 500; its In brief 248 of 250.
- `uv run just docs` on the amended tree: exit 0. `decisions.py --check`: exit 0.

## Decided

- The author's answers, 30 November 2026: "Installed packages only (Recommended)" and "Change: every term", each
  on the second asking (RUL-6.17-1, RUL-6.17-2); "Let's do option (a).", in the chat, on a version of the
  registrar's interface (RUL-6.17-3); and "I go with your recommendation, and we do it in phase 7", in the chat,
  on the exclusion N1 (RUL-6.17-4). The wider plugin design is not ruled. N1's wording is not ruled: Phase 7's
  plan writes it and puts it to the author.
- RUL-6.17-4's check is the plan's D1. No parameter or field the registrar itself adds names an ion, a species
  or an electrolyte. What a registry or the kernel's records assume already is kept, since the six models and
  VER-85's fixture read it, and REV-6.17-4 lists it by `path:symbol`. Item 7 brings the list
  to the doors as built and leaves the item `deferred`. The review holds the check, no test.
- The 1,650 cap was held by trims that drop no check: the scope paragraph, which repeated the decisions' titles,
  is "Scope: D1 to D8.", and the status line names only what the package does not discharge.
- REV-6.17-4's recommendation, the planner's and not the author's: Phase 7 rewords N1 and moves no entry of the
  list for its own sake. Whether a model of another physics can be declared through `ModelDeclaration`, which
  states every switch of the electrolyte's models, has not been tried.
- The plan's cap outside *Grounding* and *Implementation details* is met exactly: a further addition there
  needs a trim of the same size. `current.md` has one word to spare.

## Open

None handed back. The author approves the plan by merging pull request 649. Its body's gate line is unticked
until the land's push gate passes on the amended head.

## Next

After the merge, `/np-implement wp 6.17`: read [the plan](wp6.17-the-installed-packages.md) from the merged
`main`, restart the session's branch from it (`git checkout -B <branch> origin/main`), and start at work item 1,
`core/extensions.py`. First command: `uv run .claude/scripts/clause.py QR-14 FR-25 FR-45 VER-85 RUL-6.17-3
RUL-6.17-4 --no-history`. Another change asked before the merge is a planner helper's, as this one was.
