# WP8.04 hand-off

**Step.** Implement, item 6: the verdicts recorded; the first call of questions handed back. Item 6 waits on both
calls' answers.

**Done.**

- docs: WP8.04 hand-off, the verdicts collected (`docs/design/reviews/2026-12-07-wp8.04-frame.md`)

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

- A kept; B and C removed at item 8. The record's *What the verdicts settle* lists
  what the boards carry of REV-273's points 2 to 6, REV-235 and REV-237: item 7 writes them as WB rows.
- The round's two calls (D2). The first, handed back now: (1) whether the tree's selection drives the form
  (REV-8.04-1 8); (2) what the folded tree keeps (the `borrow` note); (3) the quit's disconnect (the quit note). The
  second, drafted, for the next helper to write by `author.md` and adjust to the first call's answers: (4) the
  suites' chords, `Accel Alt 1` to `6` and `Accel Alt S` (`web/src/frame/commands.ts`), AltGr on many European
  layouts, so AltGr+2 (`@` on AZERTY) in a field can fire one (REV-236; REV-8.04-1 5). Recommended: keep them,
  rebindable, none firing while a text field has focus. Others: a two-key sequence (Ctrl+K, then 1 to 6); no default
  chords. (5) The glossary's one source (REV-236; REV-8.04-1 7). Recommended: `gui/web/glossary.py`, a check that
  the design document's glossary says the same. Others: the design document, read by the server; one data file. (6)
  The first view with a project and no saved view (REV-8.04-1 6; VER-101). Recommended: the suite's designed default
  (WB-13). Others: the start page; today's plugins' table.
- The round's records: `docs/design/frame/round-1/`; the artifact `https://claude.ai/artifact/9eugc1hX8sHE4P8oCtnRhq`
  (slug `46141880-9a52-4ae5-9f86-6b5b857ba6b8`), its `record/` holding the render `workbench-r6`.

**Open.** The first call, as handed back (labels; the previews in the hand-back):

1. "In layout A, which you preferred, the properties pane beside the tree shows one form. What decides which form it
   shows?" "The tree's selection, linked to the views (Recommended)" / "The active view only" / "Whichever was
   clicked last".
2. "You borrowed the folded tree and doubted it scales once the real tree is in. Which part should the frame keep?"
   "One mark per branch, named on hover (Recommended)" / "Fold to a bare edge" / "No strip: hide the tree whole".
3. "You asked for a way to disconnect without quitting. Closing the browser's tab already does it. What should the
   workbench add?" "Say it in the Quit dialog; a lasting server later (Recommended)" / "A Leave-running button" /
   "A background server now".

**Next.** With the answers in the prompt: add them, in the author's words, to the record's *Put to the author*;
commit it with this note, overwritten; hand back `ASK` with the second call (Decided, 4 to 6) by
`.claude/workflow/author.md`. After its answers: record them, tick item 6 in `wp8.04-the-frame.md`, go on to item 7
(`grill.md`, *Record*).
