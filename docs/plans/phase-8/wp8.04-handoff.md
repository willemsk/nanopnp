# WP8.04 hand-off

**Step.** Implement, item 6: the first call's answers recorded; the second call handed back. Item 6 waits on its
answers.

**Done.**

- docs: WP8.04 hand-off, the verdicts collected (`docs/design/reviews/2026-12-07-wp8.04-frame.md`)
- docs: WP8.04 hand-off, the first call answered (the record's *Put to the author*)

**Measured.**

- Plan: 1 session, 2 sub-agents, 1.0 agent hours, 4 touches; claude-fable-5-2 0.13 M out, 22 M cached,
  claude-opus-5-5 0.05 M out, 8 M cached.
- Implement, items 1 to 4: 1 session, 1 sub-agent, 0.7 agent hours, 0 touches; claude-opus-5-5 0.11 M out, 27 M
  cached.
- Implement, item 5 to its block: 1 session, 8 sub-agents, 1.9 agent hours, 1 touch; claude-haiku-5-5 0.05 M
  out, 10 M cached, claude-opus-5-5 0.27 M out, 46 M cached, claude-sonnet-5-5 0.03 M out, 3 M cached.
- Implement, item 5's tick: 1 session, 1 sub-agent, 0.0 agent hours, 0 touches; claude-opus-5-5 0.01 M out, 1 M
  cached.
- Reading, the first implement window: 10,962 words of project text before the first edit (instructions 3,636;
  records 5,370; CLAUDE.md 1,956); code 0; commands 2,851.
- Verdicts: 20 picks, 104 shots; 15 prefer, 1 borrow, 4 reject.

**Decided.**

- A kept; B and C removed at item 8. The record's *What the verdicts settle* lists what the boards carry of
  REV-273's points 2 to 6, REV-235 and REV-237: item 7 writes them as WB rows.
- The first call's answers are in the record's *Put to the author*. The third, a background server now, is against
  the recommendation and grows the package: item 7 writes it as a ruling (`specification/history/wp8.04-the-frame.md`,
  RUL-8.04-4 on from RUL-8.04-3) and a WB row, amends ADR-004 (the server listens to this computer alone; a remote
  server stays out), adds a decision D13 and a work item to `wp8.04-the-frame.md`, built after item 9 (the default)
  with tests of the server's lifetime, and moves the In brief's cost by 3 to 5 agent hours. Quit, with a detached
  server, is the builder's to settle at that item against the option's words ("a stop command ends it").
- The second call (D2) is drafted by `author.md` and handed back: (4) the suites' chords, which fire in a text field
  today (`platform/commands.ts`, selector `body`); (5) the glossary's one source; (6) the first view with a project
  and no saved view. None moves with the first call's answers but (6)'s note that a detached server reopens as left.

**Open.** The second call, as handed back (labels; the previews in the hand-back):

1. "Six keys go to a suite and one opens Settings: Ctrl+Alt with 1 to 6, and Ctrl+Alt+S. …" "Keep them, never while
   typing (Recommended)" / "Ctrl+G, then a digit" / "No keys by default".
2. "The glossary of 26 terms is written twice: …" "The program's list, checked (Recommended)" / "The design document,
   read by the program" / "One data file for both".
3. "When you open a project that has no saved arrangement of views, what should the view area show first? …" "The
   suite's own default (Recommended)" / "The start page" / "The plugins' table".

**Next.** With the answers in the prompt: add them, in the author's words, to the record's *Put to the author*; tick
item 6 in `docs/plans/phase-8/wp8.04-the-frame.md` in its own commit; start item 7 by
`.claude/skills/np-gui/grill.md`, *Record*: the WB rows of `docs/design/workbench.md` for the verdicts and the six
answers, the rulings, ADR-004 and the plan as Decided says, REV-273 and REV-8.04-1's points 5 to 8 and 10; then hand back
`ASK` playing the rulings back for the author's confirmation (*Record*, step 2).
