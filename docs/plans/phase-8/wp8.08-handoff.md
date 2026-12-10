# WP8.08 hand-off

**Step.** Implement: item 9 ticked; item 10 started, its marks the main session's to read (`MARKS`).
The branch is `claude/elegant-babbage-oofv8w`; no package PR is open yet.

**Done.**

- `24b133a` docs: WP8.08 item 9 ticked, the digest published (WP8.08 item 9)

**Measured.** Nothing new.

**Decided.**

- The digest is published: topic `molecular`, round 2, with the `db` capability, the `verdicts` collection keyed
  by card id, at https://claude.ai/artifact/DE9Bu6tK6An5tbRLiAwasA (also in
  `/tmp/claude-0/s/412042902845/scratchpad/gallery/molecular/url`). Its cards and shots are
  `docs/design/molecular/round-2/digest.json`.
- Seen at item 9 and not fixed, for item 10's dispositions (two are cards, the rest not put to the author): View's
  groups table cuts its *State* column at the pane's width (card `narrow-table`); the views of a model left stay
  open as tabs, two *Orientation* tabs cut to "Orientatio…" (card `view-tabs`); a pick made by the form is said
  "Residue 129 picked in 12 chains.", with no residue name, as the view learns a name only from a hover or a click;
  Prepare's *Orientation* shows no axis or leaflets on the deposited file (D3 says side on with both: check it);
  the groups table's readout says "1092 rows" while its strip says "240 of 1092 rows".

**Open.** None.

**Next.** The prompt gives the round's rows as JSON. Follow `.claude/skills/np-gui/collect.md` from step 2 with
them: write `docs/design/reviews/2026-12-10-molecular.md` (the date the marks came in), one row per card in
`digest.json`'s order, then act on each note, pin, `drop` and `change` under item 10 of
`docs/plans/phase-8/wp8.08-molecular.md` (a fault of the move fixed, a wish a review item for WP8.16). First
command: `git log --oneline -5`.
