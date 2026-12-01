# WP7.02 hand-off

**Step.** Plan, finished: the plan is committed and its self-check run; the plan's pull request is opened at this
step. Next is the author's merge, then the implement step.

**Done.**

- `9c01277` docs: WP7.02 plan draft.
- `9671131` docs: WP7.02 implementation plan ([the plan](wp7.02-the-error-base.md); the ruling record
  `specification/history/wp7.02-the-error-base.md`; IF-02's exit-code NOTE, VER-32, VER-70 amended; VER-88 born).
- This note's commit.

**Measured** (on `296a6e6`, by syntax tree; the scripts are not kept).

- `except` clauses: `ValueError` 106, `OSError` 59, `KeyError` 55, `ImportError` 12, `FileNotFoundError` 10,
  `RuntimeError` 4; `ValidationError` 18, `json.JSONDecodeError` 3.
- `tests/`: 100 `pytest.raises` of `ValueError`, 15 of `KeyError`, 6 of other built-in classes, in 46 files.
- 87 numpydoc `Raises` sections name a built-in class.
- The plan: 3,300 words; 1,649 outside Grounding and Implementation details (cap 1,650); Grounding 1,198;
  Implementation details 455; the In brief 270.

**Decided.**

- The author's answers: D4 "Classify each now, by one rule (Recommended)" (RUL-7.02-1); D2 "The family alone"
  (RUL-7.02-2), not the recommendation.
- Under D2 the plan decided: a handler keeps a built-in class only for a foreign raise its body reaches; the two
  `REFUSED` tuples become `(NanopnpError, ValueError, KeyError, OSError)`; validators and their two helpers
  (`check_loop`, `ProbeDocument._check_disjoint`) keep `ValueError` as `BUILTIN_RAISES` rows.
- `UnknownNameError` and `MissingFileError` subclass `InvalidValueError`. Items 1 to 5 keep a second built-in
  parent on each class so each commit stays green; item 6 drops them all.
- The plan needs eight decisions, not six: D7 and D8 are settled or small but each changes a public surface.
- Close call: VER-88 (d) reads `case_fields()`, so the guard imports the case schema; the row says so.

**Open.** None.

**Next.** The author merges the plan's pull request. Then `/np-implement wp 7.02` on Opus 5.5 at high effort:
read `docs/plans/phase-7/wp7.02-the-error-base.md` from `main` and start at item 1.
