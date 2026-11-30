# WP6.17 hand-off

## Step

Plan, finished and amended once at the author's request: the rulings are recorded, the plan is written and
self-checked, and its pull request, [#649](https://github.com/willemsk/nanopnp/pull/649), is open for the
author's merge. The planning model is Fable 5.2 at high effort (BF9).

## Done

- `93eca09` `docs: WP6.17 plan draft`, `3550a12` `docs: WP6.17 implementation plan` and the hand-off commits
  to `eea6336`, pushed.
- `0fb4999` `docs: WP6.17 implementation plan, the interface's version`: RUL-6.17-3 in the record and its holds file;
  §5.5's NOTE; [the plan](wp6.17-the-installed-packages.md)'s D8, its grounding, items 1, 6 and 7 and the
  first verification row; `current.md`.
- `43dbc6d` `docs: WP6.17 hand-off, plan amended`, and a last commit with one more fact of D8's grounding and
  this note.

## Measured

- VER-17's pore at `R` 50 nm run from a case file, one thread: `pnp` 0.154 % from the closed form, 0.7 s for the
  walk.
- A prototype of the fixture's term on the same case: 0.155 % from 1.5 times the closed form; the indicator and
  the reaction route agree to 1.8 × 10⁻¹².
- The plan: 3,577 words; 1,650 outside *Grounding* and *Implementation details*, the cap itself; 804 in
  *Implementation details*; an In brief of 275, its cap.
- The shipped models: 18 term records, 15 of the cases stated, 3 blank.
- `uv run just docs` on the amended tree: exit 0, 23 s.

## Decided

- The author's answers, 30 November 2026: "Installed packages only (Recommended)" and "Change: every term", each
  on the second asking (RUL-6.17-1, RUL-6.17-2); and "Let's do option (a).", in the chat, to the main session's
  proposal of a plugin API version on the registrar (RUL-6.17-3). The wider plugin design and the author's
  question on N1 are not ruled and are not this plan's.
- RUL-6.17-3's details are the plan's (D8): the declaration is `registrar.written_for(1)`; the versions match
  only where equal; an extension that declares none is refused, at its first door or at its function's return;
  a breaking change raises the version and an addition does not; no test pins the doors, as that is outside the
  test scope (N1), and the review holds the rule by a line the build adds to `.claude/rules/python.md`. An
  extension whose import fails is refused with the import's error, before it can declare.
- A shipped term's case follows one rule, in the plan's *Grounding*, D6. By it `Variable density`, `Dielectric
  decrement` and `Dielectric-gradient force` state none; `Corrections` states VER-03 and `No corrections`
  VER-17, both close calls that REV-6.17-2 names.
- The manifest lists every term in force with its case under `solver.terms`, and takes no field for the
  interface's version: the `nanopnp` version it names fixes it.
- A registration's digest covers every term of a model's list, the library's own among them. A generated
  mesh's recipe takes an extension mesher's digest.
- A pore shape, which §8.2.53 BC5 lists, gets no door: REV-6.17-1, and the In brief's *Your call*.
- The plan's cap outside *Grounding* and *Implementation details* is met exactly: a further addition there
  needs a trim of the same size.

## Open

None handed back. The author approves the plan by merging pull request 649. Its body's gate line is unticked
until the land's push gate passes on the amended head.

## Next

After the merge, `/np-implement wp 6.17`: read [the plan](wp6.17-the-installed-packages.md) from the merged
`main`, restart the session's branch from it (`git checkout -B <branch> origin/main`), and start at work item 1,
`core/extensions.py`. First command: `uv run .claude/scripts/clause.py QR-14 FR-25 FR-45 VER-85 RUL-6.17-3
--no-history`. Another change asked before the merge is a planner helper's, as this one was.
