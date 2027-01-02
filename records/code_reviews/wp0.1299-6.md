# Code review wp0.1299-6: Warm colours and an accent setting, part 2, the olive warning

2027-01-02 · PR #1302, base `bc18b2b21`, head `f03123861` · scope: `git diff bc18b2b21..f03123861`, the light theme's
warning under the amber accent, with the record of round 2's marks, of the plan
[`records/plans/standalone/wp0.1299-warm-colours-accent-setting.md`](../plans/standalone/wp0.1299-warm-colours-accent-setting.md)
(item 14, D3), against VER-159, QR-16, WB-20 and WB-171 · reviewer: `np-reviewer`, Opus 5.6, with no hunt · status:
completed. The review before it is [`wp0.1299-5.md`](wp0.1299-5.md).

Checks run: the diff read whole. The contrasts, and the distances for normal, protan and deutan vision, were computed
again from VER-159's matrices. The review record's 13 rows were compared by script with `digest.json`. The tests
`test_gui_theme_colours.py` and `test_gui_frame_side.py` passed (62), and `design_md.py --check` passed. No gate and no
browser suite was run, and no screen was rendered.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `records/plans/standalone/wp0.1299-warm-colours-accent-setting.md:499`; standards axis. Confirmed | Item 14's Outcome was still titled *no marks had arrived*, while its text now says that they arrived and were collected | Fixed: titled *the marks arrived after the build* |
| 2 | Nit | `changelog.d/wp0.1299.md:10`; standards axis. Confirmed | The edit left the word *it.* alone on a line | Fixed: wrapped again, with no word changed |
| 3 | Minor | `docs/design/tokens.css:187`; physics and numerics axis (colour distance; WB-20). A doubt | For protan vision the olive is nearer the error colour than the ochre was: 3.2 against 5.2, in OKLab times 100. Deutan vision gains, 7.3 against 3.4, as does normal vision, 18.3 against 14.2. The plan's grounding gives only the distances from amber. VER-159 (c) sets no limit here, because it covers the default accent alone | **Left to the author.** *Recommendation:* keep the olive. The author chose it, each status keeps its glyph and word, and its worst distance from the accent and the error over the three visions rises from 0.3 to 1.9 |

## Checked and found true

- **The contrast.** The olive is 7.40:1 on `--panel`, as the comment says, 6.91:1 on `--bg` and 6.60:1 on amber's
  `--sel`. VER-159 (a) and (b) hold for it, over glass included.
- **From the accent.** It is 12.1, 1.9 and 7.4 from amber, the plan's own figures, where the ochre was 7.3, 0.3 and 3.4.
  The setting's description, that amber looks more like the warning than violet does, still holds: violet is 31.3, 30.2
  and 29.4 from it.
- **One place.** `tokens.css` is the only source of the value. No test, recorded answer, guide page or `DESIGN.md` holds
  the ochre, and the guide names no colour for the warning. The plan's D3 and item 2 keep it, with an Outcome under D3.
- **The dark theme.** Both warning cards show a light shot alone, so the marks do not reach `#e8c454`, which is unchanged
  in both dark blocks.
- **The marks.** Each row's card, kind, question, count and *For the record* match `digest.json`, and each verdict matches
  `verdicts.json`. The record says that the reading of `prefer` over `keep` is the session's. The olive card asked for
  that comparison, so the reading is sound.
- **The specification.** VER-159 and QR-16 name no value, so neither changes. WB-20 and WB-171 say what is built.
- **The test scope (§8.2.13 N1).** The diff adds no test, and none is dropped.
