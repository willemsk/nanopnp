# WP7.14 hand-off

**Step.** Plan, second helper: the plan is finished on the author's three answers, self-checked and committed; its
pull request is open and waits for the author's merge.

**Done.** `f0567a9` docs: WP7.14 plan draft; `93de50b` docs: WP7.14 hand-off, plan draft; `a6bbed4` docs: WP7.14
implementation plan; this note's commit, docs: WP7.14 hand-off, plan. Pull request #731, `docs: plan WP7.14: The
refusals reworded`, opened on the branch at `93de50b`: the land brings it to these commits.

**Measured.**

- The plan: 3,339 words against 3,850 at most; 1,519 outside its Grounding and Implementation details against
  1,650; the In brief 254 against 275.
- The strict documentation build on the plan's tree: green, 22 s.
- Lanes: serial about 627 minutes, lanes about 421.

**Decided.**

- The author's answers: question 1, "Also the help text", is RUL-7.14-1; question 2, "Keep, in brackets
  (Recommended)", is RUL-7.14-2; question 3, "Check on every push (Recommended)", is RUL-7.14-3. All three are in
  `specification/history/wp7.14-the-refusals-reworded.md`.
- Under RUL-7.14-1 the help text also covers the 8 `description=` strings of `cli/` and `EXIT_MEANINGS`.
- Under RUL-7.14-2 a code used as a word is a counted break, rule `code`, of VER-88 (e).
- VER-88 (e) also reads the logged warnings and errors and `cli/`'s help strings; a text a helper returns is the
  review's.
- `sweep/` moved to lane A, to balance lane B's help text.
- This helper on Opus 5.5 at high effort was the author's choice for the finish.

**Open.** None.

**Next.** The author merges pull request #731. Then `/np-implement wp 7.14`, as a helper of `/np-carry`: read
`docs/plans/phase-7/wp7.14-the-refusals-reworded.md` and start at work item 1, `validation/errors.py:text_findings`
with `tests/tier1/test_error_base.py`, checked by `uv run pytest tests/tier1/test_error_base.py`.
