# Code review wp8.16: the audit and polish, the plan's review

2026-12-24 · PR #1056, head `884ee9a` · scope: the plan
[`docs/plans/phase-8/wp8.16-the-audit-and-polish.md`](../plans/phase-8/wp8.16-the-audit-and-polish.md) and its
amendments (VER-125, the traceability matrix's FR-31 row, WB-82, WB-112, WB-148, WB-149, the ruling record and the
Phase 8 plan's WP8.16 entry), against `SPECIFICATION.md`, RUL-8.16-1 to RUL-8.16-8, the review items it inherits,
criteria 4, 11 and 14 of the Phase 8 plan and `np-plan/wp.md` · reviewer: the main session of `/np-carry`,
`code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh `np-planner`, Opus 5.6
at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `884ee9a` (`gui/workbench/suites/study.py`'s `_axis`,
`_typed`, `_number`, `_values_field`, `_steps_fields`, `_range_fields`, `_origin`, `_values` and `_field`;
`suites/served.py`'s `Exposing`, `typed`, `refused`, `problem_words`, `misread_field` and `range_text`;
`suites/meso.py`'s `_level`, `_range` and overlay; `suites/analysis.py`'s `_floor_of` and `_number`;
`suites/molecular.py`'s `_bar`; `gui/web/fields.py`'s `plain` and `_bound`; `gui/web/blocked.py:_reason`;
`gui/web/misread.py`; `gui/web/meso.py`'s `charge_scale` and `map_range`; `gui/web/builds.py`'s `BUILDS`;
`gui/web/study.py`'s `axis_paths`, `text_of` and `point_rows`; `gui/web/numbers.py`; `core/quantities.py`; `gui/workbench/scenes.py`'s
`display_of`, `colours_of` and `difference`; `api/project/exports.py`'s `_map` and `_ends`; `plot/data.py`'s
`difference_grid` and `map_scale`; `density/stage.py`'s summary; `io/variables.py`'s `typed_number` and `resolve`;
`io/models.py`'s refusals of a range; `web/src/frame/Properties.tsx`, `Form.tsx:TypedControl`,
`platform/workspace.ts:setActive` and `web/plugins/views/map/view.ts`). `typed_number`, `parsed` and `case_fields`
were called on the texts the findings name. The plan's words counted by section. No test and no gate: the land gates
the tree.

## Findings

All fourteen are the review's, in its order; line numbers are the reviewed head's. Each was confirmed against the
code, 5 in part. None changes one of the author's eight choices.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | Line 141; D4's grounding; item 20; VER-125 (h) | Under SI a sweep's typed list would be stored 1000 times too large: `_axis` calls `parsed` on each part, with no unit. Confirmed | Fixed: the grounding says how the list is read; the box is served with its path's unit, each number of the list shown converted; the page adds the unit to each value of the list, and `_axis` reads a part with a unit as an override is read. (h) and (m) assert it |
| 2 | Important | Line 300; item 20; VER-125 (h) | An exposed value's *Lowest*, and a sweep's Start, Stop, Largest, Minimum and Maximum, are served with no unit, so they would stay in M unsaid. Confirmed, with the Origin's choices, the open ends' hints and `range_text` | Fixed: each such box is given its path's unit first; the grounding lists every bare number, which `text_at` writes in the unit shown (items 18 and 20); (h) finds a box by its case path, not by the unit it names, so one served without a unit fails |
| 3 | Important | Line 255; item 7; VER-125 (a) | `_reason` finds its line and its number by the case path after `plain`, so labels put in by `plain` would hide both. Confirmed | Fixed: `plain` is two steps, `uncited` and `labelled`, and `_reason` works between them; (a) has a refusal whose second line holds the path |
| 4 | Important | Line 255; item 7; VER-125 (a) | `case_fields()` holds the one-word paths `schema`, `name` and `outputs`, so ordinary words would be capitalised. Confirmed: 3 of 134 | Fixed: dotted paths alone are replaced; a path of one word only where it opens a line and the refusal's `case_paths` name it; (a) asserts both |
| 5 | Important | Line 293; item 19; VER-125 (g) | Nothing named the inverse conversion of a level typed under SI, nor of *Map range*. Confirmed for the level. *Map range* needs none: Charge map is drawn in C m⁻² and C m⁻³ today, so the grounding, which gave its deployed charge in e nm⁻³, was wrong | Fixed: `_level` divides by the factor its box was multiplied by; the grounding and (g) say that Charge map and *Map range* are the same in both modes; (g) types a level in C m⁻³ |
| 6 | Important | Line 301; item 20; VER-125 (h) | `shown_in` would multiply an expression or a misread text and raise. Confirmed | Fixed: a text that is no number stays as written beside the unit shown, in which a number typed in its place is read. An expression reads alike under either setting, since `resolve` refuses one whose dimension is not the field's |
| 7 | Important | Line 277; D8; item 15; VER-125 (l) | A `ResizeObserver` would scroll the page at any change of the pane's height, and its remembered top goes stale. Confirmed | Fixed: the top is measured in the listener that runs before the draw, during a press in a view, and the page scrolls only where the view's section was added or taken away; (l) opens a fold and scrolls first |
| 8 | Important | Line 201; D7; item 14; VER-125 (d) | `exports.py:_map` samples through `difference_grid` too, so a saved difference changes with no word of it. Confirmed | Fixed: the export follows, since §5.3.5 defines the difference over the whole overlap; the untyped colour ends of both the map and the saved figure come from the close-up's cells, as WB-53 says, so the reservoirs do not move them; item 14 names the file and `test_project_exports.py` |
| 9 | Important | Line 285; items 17 to 19; VER-125 (f), (g) | The unit of one elementary charge was left open, and (g) asked for aC where the text's prefix gives 160 zC. Confirmed | Fixed: `Look.unit("e")` gives aC for a column, an axis or a box in both number styles, and a single number's text takes its own prefix; the bar's ends read `≤ −160 zC` and `≥ +160 zC` |
| 10 | Important | Line 272; items 12 and 18; VER-125 (f) | *Record*'s rows were built as texts before the setting exists, and no item converted them. Confirmed | Fixed: `record` returns raw values with their units and `record_section` writes them through the look; item 18 names it, and (f) compares the net charge with *Built*'s |
| 11 | Important | Line 255; item 18; VER-125 (f) | A message's bound and value would stay in M under SI. Confirmed for `_bound`, `typed_number`'s refusal, `misread.py` and `io/models.py`'s refusals of a range | Fixed with no exception: `plain` and the helpers over it take the look as a required argument, so the type check finds each caller; a range's refusal gains its unit in the library |
| 12 | Important | Line 373; items 19 and 20; Verification | Three readers of (h) and (g)'s molecule bar had no test file in their items. Confirmed; `suites/analysis.py:_number` parses no typed text at all, and `_floor_of` is the reader | Fixed: items 19 and 20 and the table name every file; `_floor_of` stands in place of `_number` |
| 13 | Important | Line 271; D6; item 12; VER-125 (c); WB-148 | The density's grid is in the `density` stage's summary, which no tool maps to. Confirmed | Fixed: Density's *Record* lists the density and its reduction, each under its title and hash; WB-148 says so; (c) names the grid's row |
| 14 | Important | Line 295; item 19; VER-125 (o) | One end typed after a switch would revive the other end in the old unit. Confirmed in `map/view.ts` | Fixed: a bar's kept range carries its unit, and the page drops the ends and the width once the bar shows another; (o), new, asserts it in `map.test.ts` |

**What the fixes moved besides.**

- **A charge's box in Study.** The plan said that one box alone writes a charge into a case. A charge edit's value can
  also be exposed, overridden and swept, and an analyte's charge can be exposed. A charge edit's value keeps e in each
  of those boxes, for RUL-8.16-7's own reason, and an analyte's charge, which is no edit, switches with every other box
  (RUL-8.16-3). WB-149, item 20 and VER-125 (h) say so.
- **The premise of RUL-8.16-8's question.** It said that Meso shows the deployed charge in e nm⁻³; the map shows it in
  C m⁻³ already. The overlay and the probe do read in e nm⁻³, and the author's choice of C m⁻³ stands for them.
- **The colour ends of a difference.** Today they come from every cell sampled, so they can move a little on the map,
  too, once they are the close-up's.
- D11's estimate rises by about 60 minutes, a judgement and no measure; the build stays serial.

## The word targets

With the fixes the plan holds 7,567 words against a target of 3,500: 2,180 in the grounding, 2,070 in the details
against 1,000, and 3,317 elsewhere against 1,500. Before the review it held 5,921, 1,739, 1,175 and 3,007. The
fourteen fixes added about 1,650 words: some 440 are grounding facts the review found missing, 900 are steps of the
details, and the rest are clauses of five decisions, the items' files and the Verification rows. Each addition is a
check, a grounding fact or a choice that affects a run's input, so the plan is kept whole (RUL-p988-3). The In brief
is unchanged at 268 words. Open: none.
