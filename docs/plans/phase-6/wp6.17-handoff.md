# WP6.17 hand-off

## Step

Plan, finished: the rulings are recorded, the plan is written and self-checked, and its pull request,
[#649](https://github.com/willemsk/nanopnp/pull/649), is open for the author's merge. The planning model is Fable 5.2 at high effort (BF9).

## Done

- `93eca09` `docs: WP6.17 plan draft`, and the two hand-off commits after it.
- `docs: WP6.17 implementation plan`: [the plan](wp6.17-the-installed-packages.md); the ruling record
  `specification/history/wp6.17-the-installed-packages.md` with RUL-6.17-1 and RUL-6.17-2 and its holds file;
  §5.5's NOTE; VER-85's row and NOTE in §7.3; Appendix A's FR-40, FR-45 and QR-14 rows; the Phase 6 plan's open
  decision 24; `current.md`; REV-6.17-1 to REV-6.17-3.
- `docs: WP6.17 hand-off, plan`: this note.

## Measured

- VER-17's pore at `R` 50 nm run from a case file, one thread: `pnp` 0.154 % from the closed form, 0.7 s for the
  walk.
- A prototype of the fixture's term on the same case: 0.155 % from 1.5 times the closed form; the indicator and
  the reaction route agree to 1.8 × 10⁻¹².
- The plan: 3,279 words; 1,649 outside *Grounding* and *Implementation details*; 676 in *Implementation
  details*; an In brief of 272.
- The shipped models: 18 term records, 15 of the cases stated, 3 blank.

## Decided

- The author's answers, 30 November 2026, each on the second asking: "Installed packages only (Recommended)" and
  "Change: every term". They are RUL-6.17-1 and RUL-6.17-2.
- A shipped term's case follows one rule, in the plan's *Grounding*, D6. By it `Variable density`, `Dielectric
  decrement` and `Dielectric-gradient force` state none; `Corrections` states VER-03 and `No corrections`
  VER-17, both close calls that REV-6.17-2 names.
- The manifest lists every term in force with its case under `solver.terms`, not the unverified ones alone.
- A registration's digest covers every term of a model's list, the library's own among them, so a key errs
  towards a miss.
- A generated mesh's recipe takes an extension mesher's digest: the draft's line that the mesher's version keys
  the mesh was wrong, and the plan corrects it.
- A pore shape, which §8.2.53 BC5 lists, gets no door: REV-6.17-1, and the In brief's *Your call*.

## Open

None handed back. The author approves the plan by merging pull request 649. Its body's gate line is unticked
until the land's push gate passes.

## Next

After the merge, `/np-implement wp 6.17`: read [the plan](wp6.17-the-installed-packages.md) from the merged
`main`, restart the session's branch from it (`git checkout -B <branch> origin/main`), and start at work item 1,
`core/extensions.py`. First command: `uv run .claude/scripts/clause.py QR-14 FR-25 FR-45 VER-85 --no-history`.
