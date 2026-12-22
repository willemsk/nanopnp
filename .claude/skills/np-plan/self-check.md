# The self-check of a plan

The plan's writer runs this checklist before committing (*Finishing* in `write.md`; §8.2.56 BF3).
It does not replace the review: `code-review` at medium then reads the committed plan in a context
that did not write it (*The review* in `review.md`; RUL-p855-1).

The session or helper holding the plan runs this fixed list against the plan as committed or about
to be committed. Read all referenced code at the current head, and run no tests. Every item must
either pass or be fixed before the commit; a fix that would change an author's ruling is put to the
author first (*Putting a choice to the author* in `.claude/workflow/author.md`).

1. Every claim in `### Grounding` holds at the current head: each named symbol exists and behaves as
   described.
2. Every decision agrees with `SPECIFICATION.md` and the author's rulings, and its *Why/source*
   column ends with either `ruled by the author` (citing the ruling) or `decided by the plan`.
3. Every choice that changes what a user sees, shifts scope, or trades time against quality was put
   to the author (see *Putting the decisions to the author* in `wp.md`).
4. Every work item names its files, its decisions, its executor (see *Work items* in `write.md`), and
   a done-criterion. The done-criterion must name its test files or `the land's push gate` (plus the
   test file of any `ci`-marked test that checks its code)—never `Tier 2` or `the carried tests`
   alone—or, for an item outside the test scope, state `the code and review say so`. An implementer
   must be able to complete the item without opening any file the plan does not name or choosing
   between two behaviours. If the author was asked about lanes, verify that the `Lanes` row is
   present; if the plan uses lanes, verify that every condition in *Can it be split* in
   `.claude/workflow/lanes.md` holds and that the row's estimates satisfy *Does it pay*. If
   the author was asked how the package should arrive, verify that the `Delivery` row is present and
   that a stack's row and closing items match *What the plan writes* in `.claude/workflow/stack.md`.
5. Every verification row explains how its test obtains the object it checks, every decision using
   *never*, *always*, or *every* has one assertion per point of failure, and every claimed in-scope
   `VER-` or `VAL-` identifier has its own row.
6. All sections listed under *What to write* in `wp.md` are present, all word counts are within
   *The caps* (including the 10% allowance), and the In brief is at most 275 words with no
   identifiers or backticks.
7. Every deferral in `### Out of scope` names its owner, and every item in `### Open questions`
   genuinely blocks implementation.
8. Any change to specified behaviour amends its clause in `SPECIFICATION.md` in the same commit.
