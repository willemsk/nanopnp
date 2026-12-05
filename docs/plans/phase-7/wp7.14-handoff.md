# WP7.14 hand-off

**Step.** Plan, first helper: the draft holds `### Decisions` and `### Grounding`; three decisions are with the
author.

**Done.** `f0567a9` docs: WP7.14 plan draft; this note's commit, docs: WP7.14 hand-off, plan draft.

**Measured.** In the draft's Grounding.

**Decided.**

- The author chose Fable 5.2 at high effort and "Lanes where they pay (Recommended)": D8 drafts the split.
- The rulings are RUL-7.14-1 to RUL-7.14-3, in `specification/history/wp7.14-the-refusals-reworded.md`.
- Items drafted, not in the plan yet. Serial: 1, `validation/errors.py:text_findings`, its exemptions and its
  synthetic cases in `tests/tier1/test_error_base.py`; 2, `core/`, `io/`, `pipeline/`,
  `docs/guide/extensions.md`. Lane A: 3, `structure/`, `density/`, `symmetry/`; 4, `geometry/`, `plot/`; 5,
  `charge/`, `materials/`; 6, `validation/`. Lane B: 7, `mesh/`, `numerics/`; 8, `physics/`, `solve/`; 9,
  `post/`, with D6's class; 10, `sweep/`, `api/`, `cli/`. Then 11, the join; 12, (e) asserted on `src/nanopnp`,
  Tier 2's readers run by file; 13, D7's records.
- A group's steps: list its texts with `text_findings`; reword each at its builder; pass `case_paths` where a
  remedy names a case path; follow the failing tests; grep `tests/tier2` to `tests/tier4` and
  `tests/tier1/test_gui_screens.py`, which no lane runs, for each old text. Done when `text_findings` is empty
  on its modules and `tests/tier1/test_error_base.py` passes.
- D8's minutes: item 1 40, item 2 45, lane A 195, lane B 220, four commit gates each (4 alone, 7 beside the
  other lane), items 12 and 13 together 50.
- The plan's commit amends VER-88's row and Appendix A's FR-35 row (question 3), the phase entry, its record
  and `current.md`; the build, FR-35's NOTE, REV-254 (`fixed`) and REV-269 (its remainder).
- Against a recommendation. Question 1, the help text too: item 10 takes the `help=` strings and
  `EXIT_MEANINGS`. Stages and commands only: `validation/` leaves lane A for `REV-7.14-1`, D4's constant names
  it, and `sweep/`, linked by no test file, moves to lane A. Question 2, removed: a citation is a counted
  break, and 17 test reads follow. Question 3, no check: the reader stays scratch, items 1 and 12 go.
- The draft holds 1,048 of 1,650 words outside `### Grounding`: move D2's lists into *Implementation details*.

**Open.**

1. "Which of the program's messages does this package rewrite in plain sentences? Today about 1,100 refusals
   and warnings outside the workbench are long chains of clauses; about 250 of them, the checks of a case
   file, were rewritten in Phase 5. The phase plan names the stages' diagnostics and the command line's
   messages. It leaves two groups unsaid: the about 140 refusals of the validation tools, which compare a run
   with COMSOL's files and run the benchmarks, and the command line's help text, 145 short descriptions
   (REV-254)."
2. "Should a message keep the code of the requirement behind it? Today about 195 messages cite one, such as
   (PHY-18) or section 5.3.1, and 59 of them use the code as a word of the sentence, as in 'A boundary layer
   is FR-11'. The requirement on refusals asks a message to name its rule, and does not say whether by its
   words or by its code (FR-35)."
3. "Should a check hold the plain style from now on? Today nothing checks a message's style: review held the
   Phase 5 rewrite, and of the 269 messages in the parts rewritten then, 16 break a rule of sentence length,
   chaining or wording today. The project enforces a rule wherever a check can hold it (BQ1), its test scope
   leaves the wording of a message to review (N1), and the phase plan gives this package no new check."

**Next.** Read the draft, `docs/plans/phase-7/wp7.14-the-refusals-reworded.md`, and the answers in your prompt.
Record them as `.claude/skills/np-plan/rulings.md` says, then finish the plan by `.claude/skills/np-plan/wp.md`,
reading `.claude/workflow/lanes.md` first.
