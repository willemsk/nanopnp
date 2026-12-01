# WP7.02 hand-off

**Step.** Plan, first helper: the draft is committed, two questions handed back (`ASK`).

**Done.**

- `9c01277` docs: WP7.02 plan draft ([the draft](wp7.02-the-error-base.md)).
- This note's commit.

**Measured** (on `296a6e6`, by syntax tree; the scripts are not kept).

- 71 exception classes; 1,252 `raise` statements, 692 of an own class, 450 of a built-in class in 110 modules.
- 39 `raise ValueError` in decorated Pydantic validators; 220 `except` clauses of `ValueError`, `KeyError` or
  `OSError`; 30 of the two `REFUSED` tuples.
- 125 raises lead with `<expression>: `; 125 name a case field in their literal text.
- 24: the most `if` tests VER-70 newly flags, were every built-in raise a gate.
- 62 rows in `EXIT_CODES`, 9 in `EXCLUDED`; 4 classes in neither, 1 row stale (`SelectionError` exits 1, not 3).
- The draft: 2,243 words, 1,002 of them Grounding; the In brief 272.

**Decided.**

- The planning model is Fable 5.2 at high effort, the author's choice.
- D2 and D4 are the author's; D7 is settled by AZ3; D1, D3, D5, D6 and D8 are the plan's.
- Close calls. D2 could be the plan's: it goes to the author because BL1 puts structure before a held behaviour.
  `file` is a `str` that may hold a case's label. The readers are more than AZ3's three: REV-242's fourth point
  brings the gate tables in. A sweep member's stored `error` stays: no reader parses it.
- The readers' move is outside the test scope (N1): done when the code and review say so. In scope: VER-88's four
  parts, and a Tier 1 test of `classify`, `refusal_of` and the fields' pickling.
- The conversion is a sweep for Sonnet sub-agents by subpackage, each returning a table `path:function: class`;
  `main` reads the exit-4 rows, the 43 other built-in raises and VER-70's findings.
- Amendments due with the final commit: IF-02's exit-code NOTE and VER-32's sentence on the enumeration;
  VER-88's row in `specification/07-verification/02-tier-1.md` and Appendix A's rows; a ruling record
  `specification/history/wp7.02-the-error-base.md` with RUL-7.02-1 (D4) and RUL-7.02-2 (D2). REV-254 and REV-242
  stay `accepted` until the build.
- Word room: about 400 words are left outside Grounding; the ruled rows of D2 and D4 shrink.
- The stream's page still names `/np-ship wp 7.01` as next; the final commit replaces its In brief and Position.

**Open.**

1. "About 400 places in the program refuse a wrong value with one of Python's general errors. When one stops a
   command today, the command exits with status 1, 'unexpected failure', and asks for a second run with a
   traceback, although its sentence says what is wrong. This package moves each into the program's own family of
   errors, where each kind must state its exit status (the exit-code contract, IF-02). The phase plan left to this
   plan what each becomes. Which exit status do they get, and when?"
2. "Each of the program's 71 kinds of error is today also one of Python's general kinds: a value error, a runtime
   error, a key error. About 220 places inside the program, and any script written against version 0.7, catch its
   refusals by the general kind. This package gives every error one common family. Neither the specification nor
   the phase plan says whether an error also stays the general kind it is today. 'Keep both' is the more general
   answer: it leaves the choice open until version 1.0. Should each error stay its Python kind?"

**Next.** Read `docs/plans/phase-7/wp7.02-the-error-base.md`, then `.claude/skills/np-plan/rulings.md`. Record
the answers as RUL-7.02-1 and RUL-7.02-2, rewrite D2 and D4 to the ruled choice, and write the rest as
`.claude/skills/np-plan/wp.md` says. Check the caps with `wc -w docs/plans/phase-7/wp7.02-the-error-base.md`.
