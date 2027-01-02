# Code review wp0.1299-5: Warm colours and an accent setting, part 2, the reworded texts

2027-01-02 · PR #1302, base `5cff224a4`, head `b9841783b` · scope: `git diff 5cff224a4...b9841783b`, three texts of the
workbench reworded after a text reader did not understand them, with the recorded answers, of the plan
[`records/plans/standalone/wp0.1299-warm-colours-accent-setting.md`](../plans/standalone/wp0.1299-warm-colours-accent-setting.md)
(item 2, D3 and D4), against VER-102 (e) and (x), VER-122, WB-171 and RUL-0.1299-3 · reviewer: `np-reviewer`, Opus 5.6,
with no hunt · status: completed. The review before it is [`wp0.1299-4.md`](wp0.1299-4.md).

Checks run: the diff read whole, and each text set against the code that it describes. The distances between the accents
and the warnings were computed from `docs/design/tokens.css`. The nine guide pictures were looked at for the old texts.
`web/tests/frame/form.test.ts` and `web/tests/frame/settings.test.ts` passed (37 tests), as did the accent and theme tests
of `tests/tier1/gui/test_gui_frame_side.py` (8). No gate, no browser suite, and VER-122's live comparison was not run.

## Findings

Line numbers are the reviewed head's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Nit | `records/plans/standalone/wp0.1299-warm-colours-accent-setting.md:275`; standards axis. Confirmed | The new texts left the paragraph of item 2 unevenly wrapped, with lines of over 150 characters in a file wrapped at 120 | Fixed: wrapped again, with no word changed |
| 2 | Nit | `src/nanopnp/gui/web/physics/model.py:519`; standards axis (`np-voice`, *Name: value*). Older code, a doubt | The hint of an unset physics value still reads *Default P3 with dielectric forces* or *Default on with flow*, beside forms whose line now reads *Default: X* | **Left to the author.** *Recommendation:* decide whether the hint takes the colon too. It is a phrase with its reason, not a name and a value, so it may stay. A change also touches the assertions in `tests/tier1/gui/test_gui_physics_side.py` |

## Checked and found true

- **The description.** Amber stands nearer its warning than violet does in both themes: 7.3 against 31.2 in the light
  theme, and 9.2 against 25.8 in the dark one (Oklab distance times 100). The 7.3 is the plan's D3.
- **The reason.** The setting is held only where the chosen theme is the user's and sets an accent that the page can draw
  (`theme.own_accent`). The built-in themes and a theme that sets none take the choice. This answers finding 4 of
  `wp0.1299-4.md`.
- **The default line.** `Form.tsx` is the only place that builds it. The browser suite finds it by its class and not by its
  text. *Default: X* is the skill's form *Name: value*.
- **The voice.** Each sentence has fewer than 25 words. No sentence joins two with a colon, and no glossary term was in
  the old texts.
- **The same words everywhere.** `settings.py`, `views.py`, the component tests and the plan hold the same texts. WB-171
  and the guide say the same in theirs. VER-102 (x) describes the reason without quoting its second sentence, so it still
  holds. No guide picture shows an old text.
- **The recorded answers.** All 19 `settings.json` files change in the description's line alone, to the text that
  `settings.py` gives.
- **The test scope (§8.2.13 N1).** The diff adds no test, and changes two to the new texts. None is dropped.
