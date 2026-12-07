# WP8.04 hand-off

**Step.** Implement: items 6 and 7 ticked; the round's fourth call, the background server's architecture, handed
back. Item 8 can start whatever the answer; item 10 waits on it.

**Done.**

- b8edc7f docs: the frame's round, the third call recorded (WP8.04 item 7)
- 046f68d docs: tick WP8.04 item 6, the round's calls answered
- 98962b6 docs: tick WP8.04 item 7, the rulings recorded
- docs: WP8.04 hand-off, the fourth call (this commit)

**Measured.**

- Plan: 1 session, 2 sub-agents, 1.0 agent hours, 4 touches; claude-fable-5-2 0.13 M out, 22 M cached,
  claude-opus-5-5 0.05 M out, 8 M cached.
- Implement, items 1 to 4: 1 session, 1 sub-agent, 0.7 agent hours, 0 touches; claude-opus-5-5 0.11 M out, 27 M
  cached.
- Implement, item 5 to its block: 1 session, 8 sub-agents, 1.9 agent hours, 1 touch; claude-haiku-5-5 0.05 M
  out, 10 M cached, claude-opus-5-5 0.27 M out, 46 M cached, claude-sonnet-5-5 0.03 M out, 3 M cached.
- Implement, item 5's tick: 1 session, 1 sub-agent, 0.0 agent hours, 0 touches; claude-opus-5-5 0.01 M out, 1 M
  cached.
- Implement, the third call recorded and the fourth put: 1 session, 0 sub-agents, about 0.4 agent hours, 1 touch.
- Reading, the first implement window: 10,962 words of project text before the first edit (instructions 3,636;
  records 5,370; CLAUDE.md 1,956); code 0; commands 2,851.
- Verdicts: 20 picks, 104 shots; 15 prefer, 1 borrow, 4 reject.
- `uv run just docs`: passes on b8edc7f's tree.

**Decided.**

- The glossary: WB-72 and the plan's D14, item 8's scope and *The glossary* in *Implementation details*.
- WB-65 to WB-68, WB-70, WB-71 stand. RUL-8.04-4, WB-69, ADR-004's NOTE, D13 and item 10 carry a *held* note; the
  survey is in the round's record (`docs/design/reviews/2026-12-07-wp8.04-frame.md`, *The background server's
  options, surveyed*). The survey was this helper's own, from four fetched pages, no worker.
- Untested claim the first option rests on: the guard accepts `localhost:<port>`, so a port forwarded to the same
  number reaches the server.

**Open.** The fourth call, as handed back (labels; the previews in the hand-back):

1. "You asked to agree the background server's design first. …" "Local server, your SSH for others (Recommended)" /
   "An engine every tool attaches to" / "Reach from anywhere, via a relay" / "Nothing new; document what works".
2. "If you choose the local server or nothing new, where is the work done? …" "In this package (Recommended)" /
   "A package of its own, next".

**Next.** With the answers in the prompt: add them, in the author's words, to the round's record after the survey's
paragraphs, as the fourth call's. Then amend as the pick says, in one commit `docs: the background server's
architecture ruled (WP8.04 item 7)` after `uv run just docs` passes: RUL-8.04-4's row (its *Held* note answered, the
consequence rewritten), its holds line, WB-69, ADR-004's NOTE (drop the held sentence), the plan's D12, D13, item
10, Verification row and In brief. Where the work leaves this package, delete item 10 and D13's row, and open
`docs/project/review/REV-8.04-2.md` placing it, for `/np-plan amend 8` after the merge. Then start item 8 by the
plan's *Implementation details* (*The boards*, *The glossary*); where an answer is again a question, answer it in
the record and put it again.
