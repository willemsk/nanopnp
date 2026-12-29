# Code review wp8.20: the frame tightened and made robust, the plan's review

2026-12-13 · PR #858, head `434611f` · scope: the plan
[`docs/plans/phase-8/wp8.20-the-frame-tightened-and-made-robust.md`](../plans/phase-8/wp8.20-the-frame-tightened-and-made-robust.md)
and its amendments (ADR-004's *Plugins*, WB-103, WB-110, VER-102 (q) and (r), VER-110 and Appendix A), against
`SPECIFICATION.md`, RUL-8.20-1 to RUL-8.20-3, RUL-P8.2-9, RUL-P8.4-12 and `np-plan/wp.md` · reviewer: the main
session of `/np-carry`, `code-review` at medium on the landed head, reporting only (RUL-p855-1); the fixes by a fresh
`np-planner`, Opus 5.5 at high, the author's choice · status: completed.

Checks run by the fixer: each finding read against the code at `434611f` (`commands.ts:SUITE_KINDS`,
`examples/plugin/nanopnp_example_plugin/__init__.py`, the fixture plugin and VER-102 (j) in
`tests/tier1/test_gui_frame.py`, `app.py:_call`, `io/project.py:ProjectFile`, `api/project/models.py`,
`io/variables.py`, `suites/study.py:_typed`, `dock.ts`, `workspace.ts`, the states files, `Properties.tsx`,
`Form.tsx`, `frame.css`, `gui/web/states.py:boot`, `tests/tier1/test_project.py`); `biome lint` on `frame.css` for
the nine warnings' selectors; Lumino 2.11.0's `renderTab`, which writes a tab's caption to its `title`; the plan's
words counted by section. No test and no `gate.sh run`: the land gates the tree.

## Findings

1 to 19 are the review's findings, in its order; 20 is the fixer's.

| # | Severity | Where | Finding | Disposition |
|---|---|---|---|---|
| 1 | Important | D6; items 3 and 10 | A number box sends its text, but the example plugin's `set_value` refuses anything not `int \| float`, the fixture compares the value with 0, VER-102 (j) asserts `3` and `-5`, and `field_unit` raises on a plugin's field, which has no case path | Fixed: `typed_number(text, path=None)` reads a plugin's field as a plain number; item 10 names the example's and the fixture's `set_value` and (j)'s `"3"` and `"-5"`; D6 and ADR-004's *Plugins* say so; grounding names the three |
| 2 | Important | Item 3; D10 | One states read with no `item` a plugin, but the example's and the fixture's `states` require `item`, so `app._call` answers 422 and the rows lose their states | Fixed: item 3 gives both `states(context, item="")` the `{item: {tool: state}}` shape; ADR-004 says "naming no item"; grounding names the 422 |
| 3 | Important | Grounding, D1 | `SUITE_KINDS` maps Meso to `continuum`, so the marks read through it would put Continuum's count on Meso, against WB-103's four suites | Fixed: the marks take a fixed list of the four; D1 names them; VER-102 (q) asserts Meso's button names none |
| 4 | Important | Item 1 | `delete` gathered "the same names" as `rename`, so it would refuse the open model and any paired continuum model | Fixed: the refusals listed exactly (a study's `models.<kind>`, a linked variant's `variant_of.model`, a `built_with` value); a deletion clears its own `built_with` key, a copied variant's `variant_of`, `open` and `current`. VER-110 (b) and WB-110 say so. RUL-8.20-1's "pairing … names" is read as the pairing over the deleted model, which keeps its reason: no continuum model is left over a missing file |
| 5 | Important | Item 1; grounding, D7 | `open`, the saved dock's view ids and a copied variant's `variant_of` were neither rewritten nor cleared | Fixed: a rename rewrites `open`, `current` and every variant's `variant_of`; both drop the model's views from `workspace.dock`, and the page's `workspace.forget(item)` closes them (item 9), since the page saves its dock whole. VER-110 (a), (b), VER-102 (r) and WB-110 say so |
| 6 | Important | Item 3; D6 | Routing Study's `_typed` through `typed_number` would refuse an expression such as `v` | Fixed: `typed_number` raises `UnknownNameError` on text that is not a number with a parsed unit; `study._typed` falls back to `parsed` on it, so `v` stays an expression; a concrete path matches its generic entry through `_numeric_leaf` |
| 7 | Important | D8 | D8 marked as the plan's a route the author ruled on: Lumino's patches cut "by its options or upstream" | Fixed by citation: the subclass is given through `DockPanel`'s `renderer` option, Lumino's own, as RUL-P8.2-9's spike closed its gaps, and reads no prototype descriptor or private member; D8's *Why* cites RUL-P8.4-12 and RUL-P8.2-9. Not put to the author, as the route is the ruled one |
| 8 | Important | Verification, (r) | `page.route` after the load leaves the open stream connected, so no loss happens | Fixed: *Tests* routes `**/api/events` before `page.goto`, fulfils the first request with `retry: 200` so the stream ends, aborts the retries while a value is written, then lets them through and awaits the notice gone and the value; item 9 reopens a source the browser closed |
| 9 | Important | Verification, (q) and (r) | Both write the project on the module's shared `charged` server | Fixed: each runs on a `_serve(site, "charged-tube", tmp_path_factory)` of its own |
| 10 | Important | Item 7; grounding, D5 | The shortened label breaks `meso.states.json`'s and `molecular.states.json`'s `has-text("Structure, pore")` and the pane's "Active view" | Fixed: item 7 names both files, selecting by the tab's `title` (the caption), and `activeTitle` reads `title.caption` |
| 11 | Important | Scope, ledger 2-2 and 3-16 | No item fixed the file buttons' overflow or the repeated ids | Fixed: D5 and item 10 put each `.np-File` button on a line of its own under `@container (width < 280px)` and prefix a held action's note's id by `useId`; VER-102 (q) asserts both |
| 12 | Nit | Item 3 | `Properties.tsx:TONE_WORDS` lacked `ok`, so `tsc` fails | Fixed: item 3 names it, `ok: "Passed"` |
| 13 | Nit | Verification | `boot` needs a work folder; `test_models.py` has no project fixture; the cylinder's molecular model may not take a linked variant | Fixed: `boot("charged-tube", tmp_path / "work")`; VER-110 (a) and (b) move to `test_project.py`, with `write_charged_tube`'s case and the file's `MOLECULAR` as the variants' parent |
| 14 | Nit | Item 1 | `-> float \| int \| None` cannot hold an exact 1/5, and unmatched text was undefined | Fixed: `-> Fraction \| int \| None`, compared as `Fraction`s; unmatched text raises `UnknownNameError`, a fraction on an integer field `InvalidValueError`; callers store a float field's `float`. VER-110 (c) says so |
| 15 | Nit | D2, D3 | The footer left open a refusal's actions and detail, several tool sections, a following `ViewForm` and the head with no item | Fixed: the footer is the pane's last child, after any `ViewForm`, only with an item, carrying the tool's `data-tool`; its note keeps its actions and `detail`; the head names the view or suite with no item |
| 16 | Nit | Item 6 | The stack's media query stayed at 960 px | Fixed: it becomes `(width < 768px)` (grounding D4, item 6) |
| 17 | Nit | Item 5 | "Study, 1 models", and a count named while unfolded | Fixed: singular and Study's nouns; the count named only while the tree is folded, which VER-102 (q) asserts |
| 18 | Nit | Appendix A; VER-110 | VER-110 cited FR-31 but only the FR-32 row gains it | Fixed: FR-31 dropped from VER-110's heading, as Appendix A counts its (d) to (f) under no requirement |
| 19 | Nit | Grounding, D1 | `frame.css` cited by line numbers | Fixed: the selectors cited |
| 20 | Nit | Grounding, D7; item 1 | The class is `ProjectModels`, not `Models` | Fixed |

## The caps

After the fixes: 3,850 words in the plan, 1,649 outside *Grounding* and *Implementation details*, 1,100 in the
details, the In brief 233: each within its cap's 10% allowance. The prose was trimmed to fit; no check or grounding
fact was dropped.
