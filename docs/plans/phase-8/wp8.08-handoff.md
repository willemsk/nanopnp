# WP8.08 hand-off

**Step.** Plan, second helper: two rulings recorded, and D9's choice panel built for the author's marks; hand back
`PUBLISH`. The branch is `claude/elegant-babbage-oofv8w`.

**Done.**

- `56eefda` docs: WP8.08 plan draft.
- This commit, `docs: WP8.08 hand-off, D9's choice panel`: the record `specification/history/wp8.08-molecular.md`
  and its `.holds.yaml` (RUL-8.08-1, D5; RUL-8.08-2, D10), WB-90 and WB-91, the plan's D5, D9, D10, its D10
  grounding, item 4 and its Verification row, the panel `docs/design/choices/07-molecular-view.html`, and
  `docs/design/molecular/round-1/`.

**Measured.** The panel's two shots, 1600 × 760, light and dark: no page error, no console line, no contrast,
non-text or target finding.

**Decided.** What no record holds yet:

- The author's answers: 1, "A table beside the molecule (Recommended)"; 3, "All seven checks of the structure
  now"; 2, free text: "I would like the compare both options visually first. Can be a quick mockup."
- The panel draws two variants: A, View sets *Background* and *Charge colours*; B, View sets *Background*, the
  colours in the settings window over the tool, drawn open. The draft's third option, the settings at the side,
  is not drawn: the author asked for both options of the question.
- The digest topic is `molecular`; the package's own digest at item 9 is its round 2, at the same address.
- No `gui-reviewer` or critique was run on the panel: it is a quick mockup for one choice, not a screen of the
  product, and each check of the render passed.
- RUL-8.08-3 is D9's, at the panel's marks. The channel's drift, no named check, keeps the library's message.

**Open.** D9, put as the card's question: "Which should the View tool hold: the background and the charge colours
(A), or the background alone (B)?"

**Next.** With the card's mark (`A`, `B`, `either` or `neither`, and any note):

1. Read this note, the plan, and `.claude/skills/np-gui/collect.md` from its step 2; write the round's review
   `docs/design/reviews/2026-12-10-molecular.md` as collect says.
2. Add RUL-8.08-3 to `specification/history/wp8.08-molecular.md` and its `.holds.yaml` (*Added …, at WP8.08's
   plan, the choice panel's round 1*), with the author's mark and note as written, and WB-92 in
   `docs/design/workbench.md`. On B: drop *Charge colours* from View's row of *Implementation details*. On
   `neither`, put the note's wish to the author as `ASK`.
3. In the plan: D9 "ruled by the author, RUL-8.08-3"; the status line naming this helper; the In brief's **Your
   call**, now the merge; *Open questions* "None".
4. Then the first helper's steps 4 to 6, unchanged: move the drafted clauses (VER-106, with (b) naming the seven
   checks; VER-102 (m); VER-103 (l), (m); Appendix A's row; ADR-004's *Plugins* sentence) into the
   specification and delete the plan's drafted section; replace the In brief and Position of
   `docs/plans/phase-8/current.md`; run `review.md`'s self-check, count the words, commit
   `docs: WP8.08 implementation plan`, open `docs: plan WP8.08: Molecular`, hand back `DONE`.

```bash
uv run .claude/scripts/decisions.py --check
```
