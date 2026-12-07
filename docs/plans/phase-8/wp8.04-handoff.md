# WP8.04 hand-off

**Step.** Implement, items 6 and 7: the second call answered but the glossary's source, which the author answered with a
question; item 7 recorded for every other answer; the third call handed back. Items 6 and 7 wait on its answers.

**Done.**

- docs: WP8.04 hand-off, the verdicts collected
- docs: WP8.04 hand-off, the first call answered
- docs: WP8.04 hand-off, the round recorded but the glossary (this commit: the record's second call and the `\gls`
  answer; WB-65 to WB-71; RUL-8.04-4 and its holds line; ADR-004's NOTE on the background server; the plan's D13,
  item 10, the items after it renumbered 11 to 14, its In brief and verification row; REV-273, REV-8.04-1 and REV-236
  ruled in part)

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
- `uv run just docs`: passes on this commit's tree, 20 s.

**Decided.**

- Item 6 is not ticked: its glossary question has no answer. The third call puts the glossary's source again, with
  the `\gls` answer, and asks the author to confirm the recorded rulings (*Record*, step 2) in the same call, to
  spare a touch; the glossary's own row is recorded from the author's pick after it.
- The stop command is `nanopnp gui --stop` and the server's file `gui-server.json` in `config_root()` (D13, the
  plan's). The test is `tests/tier1/test_gui_detach.py`, new.
- The glossary holds 31 terms, not 26.

**Open.** The third call, as handed back (labels; the previews in the hand-back):

1. "You asked whether the glossary can be generated from markers in the prose, as LaTeX's \gls does. …" "One list,
   terms marked on screen (Recommended)" / "One list, checked, no marks" / "Meanings written in the prose".
2. "The round's other answers are recorded as played back below. …" "Confirmed as written (Recommended)" /
   "Correct some".

**Next.** With the answers in the prompt: add them, in the author's words, to the record's *Put to the author*
(`docs/design/reviews/2026-12-07-wp8.04-frame.md`), after the fifth answer's paragraph; correct any row the author
corrects. Record the glossary's answer as WB-72 in `docs/design/workbench.md`, amend its *Glossary* section and
WB-25's consequence as the pick says, add its work to the plan (a decision D14 and item 8's scope, or a new item, and
the In brief's cost), and close REV-8.04-1's point 7 and REV-236's glossary in their files. Tick item 6, then item 7,
each in its own commit, after `uv run just docs` passes. Then start item 8 by the plan's *Implementation details*.
Where an answer is again a question, answer it in the record and put it again.
