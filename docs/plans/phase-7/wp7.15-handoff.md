# WP7.15 hand-off

**Step.** Plan, first helper: the draft holds `### Decisions` and `### Grounding`; two are the author's.

**Done.** `bf33b37` docs: WP7.15 plan draft; this note's commit, docs: WP7.15 hand-off, plan draft.

**Measured.** Nothing was run: the marks come first (BC24). The draft holds 997 of 1,650 words outside
`### Grounding`.

**Decided.**

- The author chose Fable 5.2 at high effort and "Lanes where they pay": D7 is serial.
- The rulings are RUL-7.15-1 and RUL-7.15-2, in `specification/history/wp7.15-the-continuation-trial.md`.
- Items drafted, not in the plan yet, all `main`:
  1. `solve/continuation.py:default_ladder`, the keyword `corrections_at` (D1); `tests/tier1/test_continuation.py`:
     the trial path's rung order, its last rung's model today's, D1's three variants.
  2. `validation/stability.py:fold(…, bound=)` and `merge_number_stability.py --bound`: with a bound, a drift above
     it is refused and the record becomes the walk's only mesh; `tests/tier1/test_stability_golden.py`.
  3. `tests/tier2/test_continuation_trial.py`, `slow`: the tube's corners in three legs, the protein pore's in
     two, one JSON record a climb, a failed climb recorded with its rung and error, mark 1 asserted. Its run is
     a `RUN`: `--slow -n 4`, the threads at 1.
  4. Mark 1's table as the plan's Outcome; a checkpoint.
  5. Only on a pass of mark 1: the default flipped; the eight walk files before and after (`CONTRIBUTING.md`,
     *Updating a dependency*, steps 2 and 3), a `RUN`; the fold with `--update --bound 1e-6` is mark 2.
  6. The outcome's commit, D6, on either branch; on a pass `RUNG_HASHES`, `SOLVE_HASHES`, NUM-18 and its NOTEs,
     RSK-01, `docs/guide/running.md`.
  7. The records: a knowledge note, its log note, `changelog.d/wp7.15.md`, REV-283, the phase entry.
- The plan's commit amends NUM-18's trial NOTE (the marks as registered), VER-62's row and, on question 2's
  first answer, VER-80's (the ruling in advance: 10⁻⁶, the walk's one mesh), the phase entry and `current.md`.
  No new identifier.
- Against a recommendation. Question 1, the tube alone: the protein pore leaves D2, D3 and item 3. The weak
  wall alone: four corners, and D6's kept test is at −0.02 C/m². Question 2, the guards to the author: mark 2
  holds five walks, and item 5 hands back an `ASK` with the guards' values before it folds them.
  The guards within 10⁻³: item 5 folds them with `--update` alone.
- The plan names no library's interface beyond the code's own: nothing was checked on Context7.

**Open.**

1. "On which pores must the new solving path reach the four extreme operating points before it replaces
   today's? Today the program reaches a result in steps and switches the salt-dependent corrections on early,
   at 0.05 M; the trial switches them on last, at the target salt, so that most steps run on the cheaper
   classical model. You ruled that the new path replaces today's if it converges at every corner of the
   operating range, 0.005 and 5 M at −200 and +200 mV, and moves no stored check number (BC24). The ruling
   names no pore, and the repository holds no ClyA with its charge."
2. "Which stored check numbers must stay within the mark? Fourteen stored runs guard the program's numbers
   against a silent change. Your ruling holds the new path to 'no quantity of VER-62's walks moves beyond
   Newton's stopping tolerance', which is one part in a million, and re-records them on a pass. Five of the
   seven runs it names use the stepped path. Two more stored runs use it too, the guards of the two
   stabilisation modes (VER-80); the ruling does not name them, and a stored number is re-recorded only on
   your ruling (G10)."

**Next.** Read the draft, `docs/plans/phase-7/wp7.15-the-continuation-trial.md`, and the answers in your prompt.
Record them as `.claude/skills/np-plan/rulings.md` says, then finish the plan by `.claude/skills/np-plan/wp.md`.
