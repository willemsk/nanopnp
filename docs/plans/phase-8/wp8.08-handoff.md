# WP8.08 hand-off

**Step.** Implement: item 8 ticked; item 9's records and digest committed, its publish the main session's (`PUBLISH`).
Item 9 is not ticked. The branch is `claude/elegant-babbage-oofv8w`; no package PR is open yet.

**Done.**

- `c7b7ec0` docs: WP8.08's K4 and REV-241's points recorded, item 8 ticked (WP8.08 item 8)
- `310a02a` docs: the records of WP8.08: Molecular rows, QR-16's row, guide, changelog, knowledge, review items
  (WP8.08 item 9)
- `ef4ef7f` docs: the digest of WP8.08, round 2 (WP8.08 item 9)

**Measured.**

- K1, K2, K3 and K11 at `377f75e` (the walker's run, `.git/wp8.08/kit-walk.log`): 0 of 26, 0 of 52, 22 of 22 in each
  theme, the six regions in 38 presses each way; now the marks in `wp8.08.json`. P1 not measured again (the fixes
  touch no mount, build or load).
- The *before* render (`.git/wp8.08/classic/`, `classic.log`): 7 of 8 shots; `classic-m-protonation-states` did not
  load, as the classic shows the model `pore`, unbuilt, and was dropped from its `index.json`. About 9 min.

**Decided.**

- The digest is the topic `molecular`, round 2 (round 1 was D9's choice panel, published at the URL in
  `<s>/gallery/molecular/url`: https://claude.ai/artifact/DE9Bu6tK6An5tbRLiAwasA). Built into
  `<s>/digest/molecular/out/` (`<s>` = `/tmp/claude-0/s/412042902845/scratchpad`).
- The *before* is `render_shell.py`'s own code narrowed to Molecular's six tools and the settings window over View,
  on a copy of `.git/wp8.08/pore`, 1440 × 900, light (`<s>/bin/classic.py`).
- The crops were checked by eye (a helper has no agent tool).
- Seen and not fixed, put to the author as cards or for item 10: View's groups table cuts its *State* column at the
  pane's width (card `narrow-table`); the views of a model left stay open as tabs, two *Orientation* tabs cut to
  "Orientatio…" (card `view-tabs`); a pick made by the form is said "Residue 129 picked in 12 chains.", with no
  residue name, as the view learns a name only from a hover or a click; Prepare's *Orientation* shows no axis or
  leaflets on the deposited file (D3 says side on with both: check at item 10); the groups table's readout says
  "1092 rows" while its strip says "240 of 1092 rows".

**Open.** None.

**Next.** The prompt gives the published page's URL. Add to item 9's Outcome in
`docs/plans/phase-8/wp8.08-molecular.md` "The main session published it, round 2 with the `db` capability, at
<url>.", tick item 9 in its own commit, then start item 10 by handing back `MARKS` with `url:` that URL,
`topic: molecular`, `round: 2`, `digest: docs/design/molecular/round-2/digest.json`. First command:
`git log --oneline -5`.
