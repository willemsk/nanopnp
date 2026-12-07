# Code review wp8.05: the shared views, the plan's review

2026-12-07 · PR #783, head `aae2704` on base `331dc64` · scope: the plan's commit `503dde4`, the plan
[`docs/plans/phase-8/wp8.05-the-shared-views.md`](../plans/phase-8/wp8.05-the-shared-views.md) and its
amendments (VER-103 and Appendix A, §7.6's NOTE, ADR-004's *Plugins* and *Renderers*, §2.6's NOTE, the design
document's live link 3 and WB-74), against `SPECIFICATION.md`, RUL-8.05-1, RUL-8.05-2, RUL-p722-1 to
RUL-p722-3, `.claude/workflow/lanes.md` and `np-plan/wp.md` · reviewer: the plan's review session, Opus 5.5 at
xhigh effort, after a compaction, by `np-plan/review.md`'s *The self-check* · status: completed.

Checks run: each line of the plan's *Grounding* read against the code at the head, which holds the same code as
`331dc64`; the trial's map at `093fcad4`; the scratch build's listing of the packages it bundled, by
`renderedLength`; the KaTeX sheet's font addresses; the plan's words counted by section. No test and no
`gate.sh run`: the review's land gates the tree.

## Findings

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | D3; *Implementation details*, the scenes | Every number the workbench shows is `gui/web/numbers.py:shown(value, unit, figures=, style=)`'s, and `frame.py:_style` reads both settings, `significant_figures` and `number_style`. The plan gave the plugin's `Context` the figures alone, so a view's text would ignore a user who chose powers of ten | Fixed: `Context` gains `look`, the user's figures, number style and charge colours; the scene functions take `look`; D3 says "in the user's figures and number style" |
| 2 | Important | D4; *Implementation details*, `field` | Today's map draws a signed field in the diverging map that the user's `charge_colours` orients (`analysis_tools.py` passes `tools.py:charge_colours` to `field_map`'s `positive`). The plan's `field` took no such input, so the rebuilt map would draw positive blue whatever the setting | Fixed: D4 says a signed field's map follows the user's charge colours; `field` picks the map as `field_map` does, for `look`; `test_gui_scenes.py` asserts it. Grounding names `_palette`, `positive` and `charge_colours` |
| 3 | Important | *Implementation details*, the lanes; *Can it be split* point 2 | Both lanes draw styled furniture (the map's bar outlined at 3:1, the plot's table), but the only sheet, `views.css`, was item 1's. A worker that needed a rule would have stopped, as *A lane worker* says | Fixed: `views`' sheets are `views.css`, `map/map.css` (lane A) and `plot/plot.css` (lane B), each in its lane's folder and listed by item 1's `plugin.json` |
| 4 | Important | *Verification*, VER-103's row | The tests compare the page with `RunData.open(<run>).fields()`, but a fixture state's project lies in a temporary folder the server makes, and nothing said how a test learns the run the gallery drew | Fixed: the gallery has a read `run`, the run's folder, which the tests read; Grounding names the temporary folder and `AnalysisModel.choices` |
| 5 | Medium | *Implementation details*, `Bar` | The bar's tables were typed uint8 `[256, 4]`; `lookup_table` gives 255 rows for the diverging maps (an odd count, so zero has a row of its own) | Fixed: `[n, 4]`; Grounding gives both lengths |
| 6 | Medium | *Implementation details*, the build; Grounding, D1 and D9 | KaTeX's 20 fonts are in `assets/katex/fonts/`, which `katex.min.css` names as `url(fonts/…)`; the plan copied "its fonts to `katex/`", where the sheet would not find them | Fixed: the fonts go to `katex/fonts/`; Grounding says where they are and how the sheet names them |
| 7 | Medium | D3; ADR-004's *Renderers* | D3 and the amended ADR said the page shows only the server's text and computes positions alone, yet a map's axis ticks follow every pan and zoom, and Plotly ticks a linear axis itself, as today | Fixed: D3 reads "computes positions and axis ticks alone"; ADR-004 "computes alone the positions on the screen and the ticks of an axis". The In brief says every value, not every number |
| 8 | Nit | *Work items* 2 to 5 | The items named their deliverables but not their files, which `wp.md` asks for | Fixed: each names its folder of `web/plugins/views/` |
| 9 | Nit | *Grounding*, D2 and D3; D4 and D5 | `field_unit` gives a field's SI unit, not its display unit; the trial's furniture keeps margins of 64, 16, 12 and 48 px and a 120 px column for the bar, not "margins of 200 px" | Fixed, both worded as the code has them |
| 10 | Nit | Status line | The line named the plan's writer only | Fixed: it names the review's model and effort too |

## The self-check

1. *Grounding*: each claim holds at the head but findings 5, 6 and 9, fixed. `boot`, `_start`, `_launch`, `_serve`,
   `plugin.asset`, `views.refused`, `drawn`, `Chart.json`, `molview.scene`, `bridge.js`'s nine panels, `written`,
   `map_scale`, `axial_cutline` (400 points), `kit.cjs --phase frame`, `exact.py`'s 10⁻¹² and `fixture.sh` read as
   the plan says. The measured licence listing matches the scratch build's.
2. The decisions agree with `SPECIFICATION.md` and the rulings; D6 and D11 cite RUL-8.05-1 and RUL-8.05-2, the
   others "decided by the plan".
3. Findings 1 and 2 keep what a user sees today; no fix moves a ruling or needs the author. The opening colour
   range taken over the solve's points stays a decision of the plan, named in the In brief.
4. Each item names its files, decisions, executor and done-criterion after finding 8. The lanes hold *Can it be
   split*'s five points after finding 3; serial 762 and lanes 551 minutes meet *Does it pay* (211 minutes, 28%).
5. Each verification row says how its test gets its object after finding 4; VER-103 has its row and one
   assertion per point, (a) to (i).
6. The sections are present. Words, headings left out: 3,472 in all; 1,629 outside *Grounding* and
   *Implementation details*; 1,094 in *Implementation details*; 251 in the In brief, which holds no identifier
   or backtick.
7. Each deferral names its owner; no open question.
8. The one change of specified wording, finding 7, amends ADR-004 in the same commit.
