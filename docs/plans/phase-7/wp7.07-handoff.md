# WP7.07 hand-off

## Step

Plan, first helper (Fable 5.2 at high): the draft is grounded on `b75f975`; D1 is with the author.

## Done

- `docs: WP7.07 plan draft`: the draft, `wp7.07-the-librarys-shape.md` beside this note, whole but for the
  ruling: every section is written for the recommended answer.

## Measured

- With each stage's own upstream build replaced by a raise, the default selection gives 8 failed, 2,001 passed,
  146 skipped and 56 errors: 64 tests in six files reach a build.
- 120 calls of a `Project` method in 19 modules of `gui/` and `cli/`, 137 in seven test files; 35 pointers of
  the specification to a name that moves, 31 to a `Project` method and four to a registry's function.
- 3,370 words in the draft: 770 in Grounding, 957 in Implementation details, 1,643 outside both; 274 in the In
  brief.

## Decided

- The author picked Fable 5.2 at high effort as the planning model.
- One question is asked. The stages, the registry shape and the sweep are internal, and the phase entry with
  BL8, AZ3 and AW11 settles them. Close calls for the report: the package stays one, at six to ten agent hours
  (WP7.02 measured 9.0, WP7.06 2.1); the specification's pointers move in the build's commits, which rename the
  code, and the plan's commit amends no clause; the stages and the two kinds of form get the shape and no door,
  which WP7.08 adds; the old views of `gui/charge.py` stay (AW11; REV-274).
- The dead-code list is from a local scan of the syntax trees; a run of an outside scanner was denied, and none
  was used.
- The plan's pull request is not open; the next helper opens it.
- The finishing commit owes: the ruling record `specification/history/wp7.07-the-librarys-shape.md` with its
  `.holds.yaml`; the status line, D1's *Why/source*, the In brief's **Your call** and `### Open questions`; the
  Phase 7 plan's WP7.07 entry and its open decision 13; the stream's `current.md`; the self-check; the plan's
  pull request.

## Open

1. "How should the project interface, one class with forty-nine operations today, be divided before the
   workbench is rebuilt on it?" Options: "Named parts, old calls gone (Recommended)"; "Named parts, old calls
   kept one release"; "One class, its code split behind".

## Next

Read the draft, then `.claude/skills/np-plan/rulings.md`. Record the answer as RUL-7.07-1. By answer:

- "Named parts, old calls gone": as drafted.
- "Named parts, old calls kept one release": item 6's one-line methods on `Project` stay, each raising a
  `DeprecationWarning` that names the new call. Item 7 still moves the library's own callers and the
  specification's pointers, and deletes nothing. D1, D7 and the changelog's fragment say deprecated, not
  removed. Add REV-7.07-1 for the removal, owned by the phase's close (WP7.17), and say so in *Out of scope*.
  `Project.open_items`, unread, still goes.
- "One class, its code split behind": no public name moves. D1 becomes `Project` as it is, its methods calling
  module functions of `api/project/` (the modules of D2, each a set of functions over `ProjectFolder`). `PUBLIC`
  gains nothing; D7 loses its first sentence's break; item 7 goes with its details, its tests and the 31
  pointers' move, leaving 4; item 9's changelog fragment names `Session.inputs` alone; the In brief's first
  paragraph and its cost to a script are rewritten. Renumber the items and recount the caps.

Other names for the parts or their methods change the table of *Item 6* and D1 alone.

Then finish as `np-plan/wp.md`'s *Finishing* says, to the commit `docs: WP7.07 implementation plan` and the
pull request `docs: plan WP7.07: The library's shape`.
