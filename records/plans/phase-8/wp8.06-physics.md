# WP8.06 — Physics

**Status: delivered, 9 December 2026.** Drafted and grounded at `d020a6d` on 8 December 2026 by Fable 5.2 at high
effort; the rulings recorded and the plan finished the same day by Opus 5.5 at high effort. Lanes where they pay, by the
author.

**Delivered.** Physics in the new workbench, the plugin `physics` over `gui/workbench/suites/physics.py`: a
suite's tools are rows under its items in the tree, each form served by its plugin's Python side (`forms.py`'s
`ServedForm`, `served.ts`), the one `Form` drawn with notes, tables and actions, mathematics set by the host's KaTeX
(`WorkbenchApi.math`), `views:table`, a map's `pick`, and `app:show-field` from a problem or a changed value
(ADR-004's *Plugins*; IF-09; FR-31, FR-34, FR-35; QR-13, QR-16; WB-75 to WB-79; RUL-8.06-1 to RUL-8.06-3). VER-104
passes in `tests/tier1/test_gui_physics.py`, VER-102 (j) and (k) in `test_gui_frame.py`, the side in
`test_gui_physics_side.py`. Every mark is met ([the record](../../design/audit/wp8.06.json); [the
walk](../../design/audit/wp8.06-criteria.md)), K1 to K3 and K11 measured again after the digest's fixes, whose
verdicts are in [their record](../../design/reviews/2026-12-09-physics.md). REV-255, REV-8.04-1 and REV-8.05-3 are
fixed; REV-8.06-1 to REV-8.06-3 wait for WP8.16. Live: a tool's `served` form, its `paths` and `topics` are the
plugin interface, version 0; no message the workbench shows names a requirement identifier (WB-78);
`physics.states.json` is the measures' contract.
Inherits the Phase 8 plan's entry and criteria 3, 4, 6 and 8, [WP8.04's frame](wp8.04-the-frame.md),
[WP8.05's views](wp8.05-the-shared-views.md) and [the design document](../../../docs/design/workbench.md).

This plan belongs to [the Phase 8 plan](phase-8-the-workbench-rebuilt.md). `SPECIFICATION.md` governs, and the
identifiers here are pointers.

## In brief

**What changes.** Physics is the first suite in the new workbench. You select a physics model in the project
tree, and its five tools stand as rows under it: Equations, Electrolyte, Conditions, Variable names and Exposed
values. Each has its form and its view: the equations as mathematics, the two plots of the corrections, the
boundaries drawn on the pore's radial plane, and two tables. An exposed value keeps its short name, its label
shown first. A link in the problems list or the changed list
takes you to the field itself. Conditions opens on the whole region, so every boundary is in view. Today's
workbench keeps Physics as it is, one flag away. The step ends with cards that show each new screen beside
today's, for your verdict.

**Cost.** One carried session, 12 to 16 agent hours, and about eight times you act: three questions, this
plan, the cards and the merges. Nothing new to download.

**What could go wrong.** The form built here serves every later suite, so a fault in it shows in each. The study
a model is shown in, the picked boundary and the mesh's switch are shared by two browser tabs, and forgotten
when the workbench restarts. The speed checks on a large mesh run on the trial's pore, not on a project of
yours.

**Your call.** Will you merge the plan, so the step can be built? *Recommendation:* yes: you ruled its three
questions, and its self-check is done.

## Execution brief

**Scope.** The Phase 8 plan's WP8.06 entry, and REV-8.05-3. **Depends on** nothing unmerged. **Pointers:**
ADR-004's *Plugins*; IF-09, FR-31, FR-34, FR-35; QR-13, QR-16; §5.3.1; §5.3.5; WB-12, WB-28, WB-34, WB-35,
WB-42, WB-47, WB-52, WB-64 to WB-67, WB-71, WB-72; RUL-P8.3-1, RUL-P8.3-4 to RUL-P8.3-6, RUL-8.04-1,
RUL-p782-1; REV-255, REV-262, REV-8.04-1; criteria 3, 4, 6 and 8 (K1 to K4, K11, C1 to C3). **Amended with
the plan:** VER-104, new, and Appendix A; VER-102's (j) and (k); §5.3.5's NOTE, a served write naming its
project; ADR-004's *Plugins*; §7.6's NOTE; WB-75 to WB-77; the phase's open decisions 5 and 6;
[RUL-8.06-1 to RUL-8.06-3](../../../specification/history/wp8.06-physics.md).

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The seam | A tool is served: it names a read and a write of its plugin's Python side. The server builds the form; the host draws it and sends each value, reset and action through the write. Physics' front end only registers | ADR-004's *Plugins*; QR-13; decided by the plan |
| D2. The form's reach | Version 0, each break listed: an unset value, a hint, a held field or option with its reason, an aside, a refusal's tone, tables of rows, notes with actions, and mathematics by the host's KaTeX | RUL-P8.3-6; WB-42, WB-47; WP8.05's deferral; decided by the plan |
| D3. A suite's tools in the frame | The shown suite's tools are rows under each item of its kind in the tree; a row shows its tool's form alone and brings its views forward | WB-75; ruled by the author, RUL-8.06-1 |
| D4. A tool's views | A tool names its views, with subjects, for an item: `views:equations`, `views:plot`, `views:map`, and a new `views:table` for Variable names and Exposed values. A suite's default is its first tool's | WB-71; decided by the plan |
| D5. One logic, two shells | What today's pane decides without NiceGUI moves to `gui/web/physics.py`, which both shells call; the labels move to `gui/web/fields.py` | RUL-P8.3-1's overlap; decided by the plan |
| D6. What is shown | *Shown in*, the picked boundary and *Show mesh* are the server's, by project and model, in memory: shared by tabs, forgotten at a restart | WP8.05's D5; decided by the plan |
| D7. A link reaches its field | The server gives a problem's and a changed value's label and the item whose form holds it; `app:show-field` selects the tool that lists the path and focuses the field | REV-8.04-1's point 3; WB-12; decided by the plan |
| D8. REV-255's four | Conditions opens on the whole region. An empty map says why, its tools disabled. A study its model refuses draws its continuum model's region. Each read resolves the shown case once. A plot's keys name no nm already | REV-255; decided by the plan |
| D9. An exposed value's first name | The name stays its leaf, an identifier; each list shows the field's label first | WB-76; REV-262's first question; ruled by the author, RUL-8.06-2 |
| D10. Exposed values' view | The list is one box of rows; the view is a table of name, the model's value, unit and range | WB-77; REV-262's second; WB-47; ruled by the author, RUL-8.06-3 |
| D11. Words, terms, icons | WB-52's five rules; Physics' glossary terms marked; the frame's icons Lucide's, judged on the digest | WB-52; WB-72; REV-8.05-3; decided by the plan |
| D12. Verification | VER-104, new, a kept browser test; VER-102 gains (j) and (k); a Tier 1 test of the side; kept scripts measure the marks; `np-reviewer` walks K4 | Criteria 3, 4, 6, 8; §8.2.13 N1; decided by the plan |
| D13. The digest | At most 4 feel and 12 change cards; a detail card's *before* is today's screen in the same state, from `render_shell.py` | RUL-P8.3-5; RUL-8.04-1; RUL-p782-1; decided by the plan |
| D14. Lanes | Lanes A (items 2, 3) and B (items 4 to 6), joined A then B: serial 940 minutes, lanes 704, a quarter saved | RUL-p722-1, RUL-p722-2; decided by the plan |

### Grounding

Facts at `d020a6d`.

**D1, D2.**

- `workbench-api.d.ts:Tool` is `{id, suite, title, pane(): Form, views?: string[]}`: `pane` takes no item and
  returns at once. `Properties.tsx` redraws on `workspace.onProperties`, `onLayout` and `toolbox.on`; no write's
  topic reaches it.
- `Form.tsx:Control` draws `number`, `text`, `choice` and `toggle`; `Number(field.value)` shows an unset number
  as 0, and no field can be disabled. A `set` that rejects with `{refusal}` shows at the field.
- `app.py:register_own` registers each folder of `static/plugins` with no reads or writes; `frame.register`
  alone builds a Python side. `frame._project` refuses a write whose `root` is not the open project's;
  `store.ts:PROJECT_WRITES` adds `root` for `frame`'s writes alone.
- `views/plugin.json`'s `copy` puts KaTeX in `plugins/views/katex/`; `equations/view.ts:sentence` writes the
  mathematics a note holds between `$` signs.
- `test_gui_plugins.py:test_ver101_h` holds `examples/plugin/src/workbench-api.d.ts` byte-equal to the host's.

**D3, D4.**

- `Rail.tsx` draws `KINDS`, then each kind's items; a selection is `<kind>/<name>`, and `onSelectionChange` calls
  `state.select`, `workspace.showItem` and the write `open-item`. `Properties.tsx:Tools` stacks every tool of
  the selected item's kind, by `toolbox.of(kind)`. `io/project.py:ITEM_SUITES` maps a kind to one suite; Meso
  edits a continuum model too.
- `commands.ts:layOutDefault` opens each kind of `tool.views` with no subject; `views/source.ts:sourceOf`
  throws without `source`, and leaves `item` and `title` out of a read's parameters; `title` names the tab.
  `workspace.open(kind, subject)` adds a tab after the active view and activates it.
- `scenes.equations` gives blocks of `id`, `title`, `latex`, `defines`, `notes`. Today's `draw_equations` also
  shows a term's clause and verifying case, *Not in force*, *Symbols*, *Fields*, *Corrections in force* and
  *Stabilisation*.
- `LinesLayer` has no `pick`, and `map/view.ts` picks `regions` alone; its `write` sends a mark's own values,
  so a write cannot tell which model its map shows. `from_plane` takes `window_nm` from
  `plane.extent_nm`, which `plane.py:_conditions_plane` frames on the pore. No view kind draws a table alone.

**D5, D6.**

- `physics_tools.py`, 1,224 lines, and `tools.py` import NiceGUI; `physics.py`, `screens.py`, `plane.py`,
  `chart.py`, `changes.py` and `builds.py` do not. `tools.py:Field` and `FIELDS` are plain data.
- These of `_PhysicsPane` touch no element: `declared_unread`, `aside`, `solids`, `ions`, `set_diameters`,
  `fitted`, `parameter_set`, `problem_path`, `names_table`, `named_fields`, `shown_case`, `term_state`,
  `constant`, `chart`, and `_conflict_on`, `_other`, `_conflict_text`, `_field_tex`, `_label`, `_listed`.
  `field`, `lead`, `show_cards`, `own_status`, `chosen_note` and `electrolyte_hints` mix words with elements.
- `_CHOSEN`, a module's dict by project and model, holds a change of model for *Undo*; `shell.shown_in` and the
  pane's `look` hold the study, the pick and the mesh, per window.
- `Project.models.set_value` checks a physics model's leaves alone: a pair the switches refuse is saved, and is
  the shown study's problem. `choose_physics` returns each changed path's earlier value.
- `PhysicsModel.keyed_once` keeps `_once`'s reads. Outside it `resolved`, `plane.py:mesh_stored`, `shown_solids`
  and `physics_plane` each resolve the case, and `_stored_stages` keys the walk each time.

**D7.**

- `frame.py:ProblemView` is `item`, `path`, `message`, `suite`; `ChangeView` has `path`. `BottomPanel.tsx`'s
  `openField` selects the item alone, and `fieldLabel` makes a label from the path.
- A study's problem may name a physics model's path. `screens.py:tool_for` and `place` find the tool whose
  `fields`, `parts` or `conditional` hold a path.

**D8.**

- `physics_plane` returns an empty `Plane` with `REFUSED_SHOWN` where the case forms none or does not resolve.
  `Project.models.build_case("continuum", name)` forms a continuum model built alone.
- `map/furniture.ts` writes a scene's `notes` in the map's column; the strip stays enabled with no layer.
  `chart.py` holds no `_nm` key.

**D9, D10.**

- `io/models.py:ExposedValue` is `name`, `path`, `unit`, `low`, `high`, `default`; §5.3.1 refuses a name outside
  `[A-Za-z][A-Za-z0-9_]*`, and `set_exposed` names a new entry by its leaf. `tools.py:exposed_row` draws three
  boxes a value, `exposed_page` a table; `study_tools.py` shows `value.name`.

**D11 to D13.**

- `Rail.tsx:KIND_ICONS` and `ActivityBar.tsx:ICONS` are paths drawn by hand; `lucide-static` 1.89.0 is in
  `web/package.json`, and `views/icons.ts` imports each icon by name. `glossary.py:GLOSSARY` has 31 terms;
  `test_gui_frame.py`'s (h) refuses a marker of none.
- `states.py:STATES` are `empty`, `charged-tube`, `uncharged` and `refused`, whose refusal is Continuum's.
  `gui_views.py:serve` starts a state with the gallery on `PYTHONPATH`, through `test_gui_screens.py:_start`;
  `opened` returns the page, its errors and the addresses it asked. `test_gui_frame.py:_serve` starts one with a
  fixture distribution whose source the file holds.
- `render_workbench.py --kit <out> --states <file>` measures a states file, `--frames` C1 and C2, `exact.py
  check` C3. The gallery's read `plane` draws `physics_plane` of the project's first study; under
  `NANOPNP_GALLERY_FIXTURE` its `run` is the trial's, 110,000 triangles, beside the fixture's store.
- `render_shell.py` shoots today's shell; `digest.py build` takes `earlier.render` and a card's `before`.

### Implementation details

```text
src/nanopnp/gui/workbench/forms.py  suites/__init__.py  suites/physics.py   gui/web/fields.py
web/plugins/physics/plugin.json  index.ts    web/plugins/views/table/view.ts
web/src/frame/Math.tsx  FormTable.tsx  FormNote.tsx    .claude/scripts/gui/physics.states.json
tests/tier1/gui_physics.py  test_gui_physics.py  test_gui_physics_side.py
```

| Lane | Items | Writes | Its tests |
|---|---|---|---|
| A | 2, 3 | `web/src/frame/`, `web/src/platform/`, `web/src/workbench-api.d.ts`, `web/build.mjs`, `gui/workbench/forms.py`, `frame.py`, `.claude/scripts/gui/boards/`, `frame.states.json`, `docs/guide/plugins.md`, `examples/plugin/` | `test_gui_frame.py`, `test_gui_plugins.py` |
| B | 4 to 6 | `gui/web/physics.py`, `physics_tools.py`, `plane.py`, `pages.py`, `gui/workbench/suites/`, `scenes.py`, `web/src/scenes.d.ts`, `web/plugins/views/`, `web/plugins/physics/`, `.claude/scripts/gui/gallery/` | `test_gui_physics_side.py`, `test_gui_scenes.py`, `test_gui_views_map.py`, `test_gui_views_others.py`, `test_gui_screens.py`, `test_gui_viewmodels.py` |

Every other file is item 1's or the join's; the guide's words on the scenes are item 10's.

**The interface** (item 1). In `workbench-api.d.ts`, and the example's copy:

```ts
interface Field { /* as now, and: */ value: Value | null; hint?: string; held?: string; aside?: string;
  tone?: "blocks" | "preview"; choices?: { value: string; label: string; held?: string }[] }
interface Action { id: string; label: string; run(): void | Promise<void> }
interface Note { id: string; tone: "info" | "warning" | "error"; title?: string; lines: string[];
  list?: string[]; actions?: Action[] }
interface Row { id: string; label: string; lines?: string[]; fields: Field[]; pressed?: boolean;
  actions?: Action[] }
interface Table { id: string; title?: string; columns: string[]; rows: Row[]; empty?: string }
interface Section { title?: string; notes?: Note[]; fields: Field[]; tables?: Table[]; actions?: Action[] }
interface ViewRef { kind: string; subject: Record<string, string> }
interface Tool { id: string; suite: Suite; title: string; paths?: string[]; topics?: string[];
  pane?(item: string | null): Form | Promise<Form>; served?: { read: string; write: string };
  views?(item: string | null): ViewRef[] }
// WorkbenchApi: math(latex: string, display?: boolean): Promise<HTMLElement>
```

A row's `label`, each of `lines` and a `hint` is a sentence, its mathematics between `$` signs. `forms.py`
holds these as Pydantic models, a field's `resets: bool` for its functions. For a served tool the
host calls `read` with `item` and `tool`, and `write` with `{root, item, tool}` and one of `{field, value}`,
`{field, reset: true}` and `{action}`; a 422 shows at the field, or as a notice for an action. It reads the
form again after its own write and on each of `topics`. `register_own(static, opened)` gives a folder its side
from `suites.SIDES`. In `scenes.d.ts`, `Marks` gains `context`, values the map sends back with each write.

**The host** (items 2, 3). `Form.tsx` draws a held field disabled with `held` under it, `hint` under the box,
`aside` with the outlined diamond, an unset number empty, a `preview` refusal in the warning colour with ●. A
table is one box with shaded rows; a pressed row is `aria-pressed`. `build.mjs` copies KaTeX's two files and
its fonts to `static/katex/`; `Math.tsx` loads them at the first sentence with mathematics, as `htmlAndMathml`.
`Rail.tsx` lists, under each item of the shown suite's kind, a row per tool of that
suite, its key `<kind>/<name>#<tool id>`; an item's own row stands for its first tool. The store keeps the
selected tool; `state.selection()` and `open-item` keep the item. `Properties.tsx` shows the selected tool's
form, titled by item and tool. A tool selected opens each of `views(item)` not open and brings the first
forward; `layOutDefault` does so for the first tool of the open item of the suite's kind, else of its first
item. `ProblemView` and `ChangeView` gain `label`, from `fields.FIELDS`, else as `fieldLabel` makes it, and
`target`, the item whose form holds the path: for a study's problem on a model's path, that model.
`app:show-field {item, path}` selects the row of the tool whose `paths` hold the path and focuses
`[data-field="<path>"]`, else selects the item. `Rail.tsx` and `ActivityBar.tsx` import Lucide's icons.

**The logic** (item 4). The element-free methods *Grounding* lists become `PhysicsModel`'s; from the mixed
ones the words move, as `held(path)`, `hint(path)`, `lead(problem)`, `status()`, `card(problem)` and
`chosen()`, which `_PhysicsPane` draws. `_CHOSEN` moves with them. `plane.py:physics_plane`, `mesh_stored` and `shown_solids` take the resolved case and the stages
`_stored_stages` found, once; `pages.py` and the pane pass them. `PhysicsModel.region_case()` resolves
`build_case("continuum", <name>)` for the study's continuum model, found as `names_this` finds its physics
model; where the shown case is None, `physics_plane` draws that case's region with the note that no role is
shown. `_conditions_plane`'s extent is the bounds of its role lines.

**The side** (item 5). `suites/physics.py:PhysicsSide(opened)`, each read inside `keyed_once`:

```text
reads   tools()  pane(item, tool)  equations(model)  electrolyte(model)  conditions(model)  marks(model)
        names(model)  exposed(model)
writes  set(root, item, tool, field=None, value=None, reset=False, action=None)   pick(root, model, id)
```

A view's subject is `{source: "physics/<read>", item: "physics/<name>", model: "<name>", title: "<Tool>,
<name>"}`; `marks` gives `writes.pick` and `context: {root, model}`. A field's `id` is its case path. Each
form opens with `shown-in`, a choice of the studies, and the notes: the status, the warnings, and the shown
study's problem, `error` where the study uses the model, else `warning`; then today's parts, in
`screens.SUITES`' order. Tables: Electrolyte's *Corrections*, a row per `screens.CORRECTED`; Conditions'
*Solid permittivities*, *Symbols* and *Boundaries*, a row per role with its conditions as `lines`, `pressed`
where picked, its action `pick:<role>`; Variable names, a row per field, its library name a line, a stray
name's action *Remove*; Exposed values, after the choice `expose`, a row per value under its field's label:
*Name*, *From*, *To*, *Stop exposing*. Notes with actions: a changed model's values, *Undo* and *Dismiss*;
the composer's, its term `later-phase`. Held, with today's reasons: the switches of `io.switches.SWITCHES`,
the ions, a wall's option not applied, the toggle `mesh`. `set` writes through `Project.models`, keeps what is
shown in a dict by root and model, and names `physics:model` and `frame`'s `project`, `changes` and
`problems`; the scenes list `physics:model` and `frame:queue`. `index.ts` registers the tools the read `tools`
gives, with id, title and `paths`, each `served: {read: "physics/pane", write: "physics/set"}` with its view
of D4.

**The scenes** (item 6). `EquationBlock` gains `clause`, `verified` and `unverified`; `EquationsScene` gains
`lists`, each `{title, items}`, and `tables`, each `{id, title, columns, rows}` of sentences. `TableScene` is
`{title, columns, rows, notes, topics}`, which `views:table`, a chunk of `views/index.ts`, draws as one table
in a named, scrolling region; its `probe()` is `{rows, columns}`. `LinesLayer` gains `pick`: a click within
6 px of a pickable line writes `pick`, as `[`, `]` and Enter do by keys; each write carries the marks'
`context`. A scene with no layer draws its first note in the body and disables the strip. The gallery's reads
show each, and its `plane` under the fixture draws `run/case.yaml` over the fixture's store.

**The measures and the digest** (items 9, 10). `physics.states.json`: each tool on `charged-tube`; Conditions
with the mesh and a role picked; a refused pair of switches; a model just changed; a refused value; a link
followed; one dark; one at 2560. C1 and C2 are taken on `gallery/plane?mesh=1` under the fixture.
`render_shell.py` shoots the same states of `--classic`, the digest's `earlier`.

> **Outcome — the lanes, items 2 to 7.** The lanes joined, A then B, with no conflict. For item 10's changelog:
> the host's form draws an unset number empty, a `hint`, a `held` field or choice with its reason, an `aside`, and
> a `preview` refusal in the warning colour with ●; a section holds notes, tables and actions; a served tool's
> form is its plugin's read, called with `item` and `tool`, and its write takes `{root, item, tool}` and one of
> `{field, value}`, `{field, reset: true}` or `{action}`. `workbench.math` sets KaTeX as HTML and MathML; the
> build copies KaTeX to `static/katex/` and its licence to `static/licences/`. The tree lists a row per tool
> under each item of the shown suite's kind, keyed `<kind>/<name>#<tool>`; the properties pane shows one tool's
> form, the selected or the first, where it stacked every tool, and with no item selected says "Select an item
> in the project tree to set its <Suite> values." without reading a served tool. A suite shown the first time
> opens its first tool's views for the open item of its kind; `views(null)` gives none for Physics. New command
> `app:show-field {item, path}`; `ProblemView` and `ChangeView` gain `label` and `target`. The rail and the
> suites' bar draw Lucide's Atom, Layers, Triangle, Sigma, FlaskConical and ChartLine. New view kind
> `views:table` with `scenes.table` and `TableScene`; `LinesLayer.pick`; `EquationBlock` gains `clause`,
> `verified`, `unverified`, and `EquationsScene` gains `lists`, `tables`. The map sends its marks' `context`
> with each write; a map with no layer says its first note and disables its strip. `plane.py`'s
> `physics_plane`, `mesh_stored` and `shown_solids` take the resolved case and `Stored`; `stored_stages`
> replaces `_stored_stages`; `ELEMENTS` and `corrections_in_force` move to `gui/web/physics.py`. Physics gains
> `web/plugins/physics` and its served side. A break for the PR: `TableRow.pressed` is `bool | None = None`, and
> a row is a toggle only where it is given, its label a `ToggleButton` running its first action; only
> Conditions' *Boundaries* rows give it. The join added `FormNote.terms` (and `Note.terms`), marked in the note's
> sentences by `Sentence`, so the composer's note marks `later-phase`, and lists `physics` among the own plugins
> in VER-101's test. Lane B's own calls: an exposed value's range typed at one end is held until the other is
> typed, then written whole; the mesh toggle and the pick are kept in memory per project and model (D6); a
> pick of the role already picked unpicks it. A field's `changed` mark comes from `Project.changes`, so a value
> with no default, such as Bias, is never marked. VER-102 (j) and (k) run on the fixture plugin `panes`, which
> gains a Python side and two served `study` tools.

### Work items

- [x] 1. The seam: `workbench-api.d.ts` and the example's copy, `scenes.d.ts`, `forms.py`, `fields.py`,
  `register_own` with `suites.SIDES`, `suites/physics.py` with its reads' and writes' names (D1, D2, D4); done
  when `uv run just web`, `tests/tier1/test_gui_plugins.py` and `tests/tier1/test_gui_viewmodels.py` pass.
  **Executor:** main
- [x] 2. The form drawn and served, and the host's mathematics (D1, D2); done when VER-102 (j) passes in
  `tests/tier1/test_gui_frame.py`. **Executor:** np-builder, lane A
- [x] 3. The tree's tool rows, a tool's views, the link to a field with its label, Lucide's icons, the guide's
  page and the example (D3, D4, D7, D11); done when `tests/tier1/test_gui_frame.py`,
  `tests/tier1/test_gui_plugins.py` and `uv run just docs` pass. **Executor:** np-builder, lane A
- [x] 4. The logic moved and the plane's four (D5, D8); done when `tests/tier1/test_gui_viewmodels.py` and
  `tests/tier1/test_gui_screens.py` pass. **Executor:** np-builder, lane B
- [x] 5. Physics' side and its front end (D1, D5, D6, D8 to D10); done when
  `tests/tier1/test_gui_physics_side.py` and `uv run just web` pass. **Executor:** np-builder, lane B
- [x] 6. The scenes' additions and `views:table` (D4, D8); done when `tests/tier1/test_gui_scenes.py`,
  `tests/tier1/test_gui_views_map.py` and `tests/tier1/test_gui_views_others.py` pass. **Executor:**
  np-builder, lane B
- [x] 7. Join lanes A and B (D14); done when both lanes' commits are on the branch and it lands.
  **Executor:** main
- [x] 8. VER-104's test; `views:equations` written through `workbench.math`, KaTeX's copy in `views` dropped
  (D2, D12); done when `tests/tier1/test_gui_physics.py` and `tests/tier1/test_gui_views_others.py` pass.
  **Executor:** main

  > **Outcome — VER-104's test and the host's KaTeX.** `test_gui_physics.py` runs (a) to (i), 11 tests in 30 s,
  > on `gui_physics.py:served`, which is `gui_views.py:serve(..., with_gallery=False)`. The equations view sets
  > each block, define, note, list and table cell through `workbench.math`, a scene read while one is set waiting
  > its turn; `views/plugin.json` copies Mol* alone, and ADR-004's *Renderers* says KaTeX is the host's. What the
  > test found, fixed here: the Exposed values view listed the name alone, against WB-76, and now lists the
  > field's label first, its columns *Value*, *Name*, *Model's value*, *Unit*, *Range*; and `.np-map-empty`,
  > `display: flex`, overrode its `hidden` and covered every map, so `[hidden]` now hides it. The map's
  > `probe()` gains `picked`, the lines drawn in the picked role. What the test does where the form cannot:
  > the charged tube's PNP-NS reads no correction, so (e) chooses ePNP-NS and the diffusivity's
  > `willems2020_nacl` before it reads the plot; and the form holds the second of a refused pair once the first
  > is on, so (d) writes the pair through the served write, as a file edited elsewhere would hold it. Every pair
  > the form can set is the ladder's problem on the study, labelled *Continuation*. (h) adds a physics model
  > and a study beside the charged tube's and opens the project again, as the server holds its index as it
  > opened it; it runs last, as no call removes an item.
- [x] 9. Compaction checkpoint; then the measures over `physics.states.json`, each fault fixed, K4's walk
  (D12); done when `docs/design/audit/wp8.06.json` holds each mark. **Executor:** main, the walk `np-reviewer`

  > **Outcome — the measures.** `physics.states.json` holds eleven states, each that writes on a server of its
  > own, as what Physics shows is the server's (D6), and twenty key actions over the five tools; a step may write
  > through the server (`{write, values}`, `"@root"` the open project), a state may name its viewport, and the
  > kit's checks read the tree's tool rows, the changed count, a form's notes and its tables' rows. K1 0 of 22
  > runs failing, K2 0 of 44, K3 20 of 20 in each theme and the six regions in 31 presses each way, K11 met, C1
  > 0.36 to 1.04 s over 109,694 triangles, C2 median 30.4 ms and p95 46.9 ms, C3 VER-104's (e)
  > ([the record](../../design/audit/wp8.06.json)). Fixed: a switch's hidden input scrolled the page itself; a
  > note added above the focused field, or the bottom panel opened, hid it; the permittivities' boxes were 18 px
  > wide; the gallery's fixture plane drew nothing; a change of model's note said `False`. K4, `np-reviewer`'s
  > walk of WCAG 2.2 ([the walk](../../design/audit/wp8.06-criteria.md)): 40 pass and 15 not applicable, A 23
  > and 8, AA 17 and 7, no fail; it fixed eleven faults at `159b4e4`, K1 to K3 and K11 measured again after them
  > with the same counts. For item 10's changelog: a form table's fields stay in their cells; the plot's
  > operating line names itself inside the plot; Undo, Dismiss, Stop exposing, Reset and the bottom panel's fold
  > leave the focus on a control; a control is described by the words under it; Variable names' heads are
  > *Field* and *Name*, an ion's value *Charge number of ion 1*; the Conditions map's hint and keys follow its
  > writes, and it says a pick; a click inside a region picks nothing; a switch's default reads on or off.
- [x] 10. The records: the design document's Physics rows, the guide's first page and its scenes, the
  changelog with each break, a knowledge note, REV-255, REV-262 and REV-8.05-3, and D13's digest published;
  done when the land's push gate passes. **Executor:** main

  > **Outcome — the records and the digest.** The design document's Physics rows say what the rebuilt workbench
  > draws, and that the server keeps what is shown; the guide's first page and its workbench page name Physics in
  > `nanopnp gui`, and *Plugins*' shared views gain `views:table`, a layer's `pick` and the marks' `context`.
  > `changelog.d/wp8.06.md` lists the interface's additions and each break of version 0. A knowledge concept, *The
  > Physics suite served to the rebuilt workbench*, holds the served form and the browser's faults. REV-255 and
  > REV-8.05-3 are fixed, REV-262 fixed in part (WP8.07, WP8.08 and WP8.10 keep the rest). Choosing the cards found
  > the electrolyte's plot keying each property twice, one per panel; a series of one label, colour and dash is now
  > keyed once. The physics states have no state with a correction drawn, so the digest's states add one,
  > `electrolyte-corrected` (ePNP-NS, each correction `willems2020_nacl`), shot by `--state-ids`; its *before* is
  > `render_shell.py --only physics`, today's pane on example 01's `quickstart`, the nearest state it shoots. The
  > digest ([round 1](../../design/physics/round-1/picks.json)) holds 13 cards: two feel, the layout and the screen
  > at 2560, and eleven details, ten with today's screen beside them; the 12 dark shots are unjudged.
  > The main session published it as a new page, round 1 with the `db` capability, at
  > <https://claude.ai/artifact/9W55yjH71pksyD7mX3goLe>.
  > Its publish brought a ruling of process, RUL-8.06-4: under `/np-carry` a helper hands back `PUBLISH` and the
  > main session publishes by default; and the marks a second, RUL-8.06-5: a helper hands back `MARKS` and the
  > main session reads the round's rows by default and passes them on as JSON. The package's PR names both commits
  > as changes outside the package's scope:
  > `42f0265` chore: the main session of /np-carry publishes a helper's digest (RUL-8.06-4);
  > `4175015` chore: the main session of /np-carry reads a digest's marks for a helper (RUL-8.06-5).
- [x] 11. The digest's verdicts collected, a fault of the move fixed, a wish a review item for WP8.16; done
  when each card has its verdict. **Executor:** main

  > **Outcome — the verdicts.** Collected on 9 December 2026 ([the record](../../design/reviews/2026-12-09-physics.md)):
  > 13 cards, two `keep`, eleven `change`, nine pins. Two design rows: WB-78, no requirement identifier in what a
  > user reads, the words' sixth rule, and WB-79, the form's layout. Fixed: `fields.plain` leaves bracketed
  > identifiers out of each problem, write refusal and note the workbench shows; the equations name no clause and
  > no case, `EquationBlock` losing `clause`, `verified` and `unverified` and `scenes.equations` its
  > `verified_by`; the equations' own words by WB-52; a value the schema refuses is said as what it asks, as
  > *Value > 0.*; a label beside its control where the form is 220 px wide or more; a reset an icon on its box's
  > line; a table of rows with two fields or more lays each row out as a small form, its sentences and held reason
  > across it; `Action.icon`, `remove` or `delete`, *Stop exposing* a cross; a variable's name with its unit at
  > the box's right and its library name once; a key beside each panel of a plot; a tool's row in the tree under
  > its item's name with a guide line. Three wishes for WP8.16: REV-8.06-1, the library's messages in plain words;
  > REV-8.06-2, a plot's zoom and pan; REV-8.06-3, a value in SI units beside its box. The measures over
  > `physics.states.json` are taken again after these fixes, before the package's PR.

> **Outcome — the review.** `np-reviewer` reviewed base `876f886` to head `56db877` (landed as `afc7c5e`) with the
> hunt's 8 findings ([the report](../../code_reviews/wp8.06.md)): seven fixed and one in part, one refuted, none left
> to the author, no row. `187b1a9` fixed a served text box that committed on each key (VER-102 (j)), a refusal
> worded at the wrong field, the names and conditions reads' bare 500, the study's model link by path, two labels,
> `plain`'s prefixes and an unpaired `$`; private docstrings became comments. Measured cost,
> `usage.py --summary`: 2 sessions, 18 sub-agents, 7.7 agent hours; claude-opus-5-5 1.01 M out, claude-fable-5-2
> 0.13 M out, to this point.

### Verification

| Test file | Tier | Identifiers | Oracle | Tolerance | Command |
|---|---|---|---|---|---|
| `tests/tier1/test_gui_physics_side.py`, new | 1 | None: QR-13's page, a core mechanism | On the project `states.boot("charged-tube", work)` makes, with no browser: every path of `screens.SUITES`' Physics tools is a field of `pane`, once, and its value is `PhysicsModel.shown`'s; `set` leaves the value in the model's file, a reset removes it, and `choose` then *Undo* leaves the file's body as it was; with `pnp` each switch it holds is `held`; a refused pair of switches is the note's problem and the file keeps it; `conditions` of a study its model refuses holds the region's layers and no role line; `pipeline.case.resolve` runs once in each read | Exact | `uv run pytest tests/tier1/test_gui_physics_side.py` |
| `tests/tier1/test_gui_frame.py` | 1 | VER-102 (j), (k), new | As VER-102 (j) and (k) state, on the file's fixture plugin | Exact | `uv run pytest tests/tier1/test_gui_frame.py` |
| `tests/tier1/test_gui_physics.py`, new | 1 | VER-104, new | As VER-104 states, on `gui_physics.py:served`, `gui_views.py:serve` without the gallery | Exact; 10⁻¹² relative for (e) | `uv run pytest tests/tier1/test_gui_physics.py` |

The kept scripts, not tests (N1), measure into `docs/design/audit/wp8.06.json`: K1 to K3 and K11 on each state
of `physics.states.json`, K4 by the walk, C3 on the plot's table, C1 within 5 s and C2 within 100 ms on the
fixture's Conditions map. A miss is fixed or put to the author (RUL-P7.1-8).

### Out of scope

- Molecular's and Continuum's Exposed values, and Study setup's list: WP8.07, WP8.08, WP8.10.
- A constraint solver (REV-8.05-2): WP8.07. A map's labels by a model's names (REV-7.18-1): WP8.12.
- The composer's tool: WP8.18. The marks on a graphics card: WP8.15.
- The removal of today's Physics pane: WP8.13.

### Open questions

None.
