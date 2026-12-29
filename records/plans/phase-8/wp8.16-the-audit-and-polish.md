# WP8.16 — The audit and polish

**Status: delivered, 24 December 2026.** The author merged the plan's pull
request, #1056, on 24 December 2026. Written by Fable 5.2 at high, for the package's signals: its entry
in the phase plan left more than three choices open. One helper drafted and finished it, resumed three times with the
author's answers. Lanes where they pay and a stack of linked pull requests, the author's answers before planning
(RUL-p722-1; RUL-p986-1). Inherits the Phase 8 plan's entry, its criteria 4, 11 and 14, [the ledger](audit-ledger.md),
and the review items REV-269, REV-274's point 5, REV-261's minus, REV-8.06-1, REV-8.06-3, REV-8.12-4, REV-8.15-2,
REV-8.21-1, REV-8.21-2, REV-8.28-6, REV-p801-3 and REV-p801-4. Its rulings are
[RUL-8.16-1 to RUL-8.16-16](../../../specification/history/wp8.16-the-audit-and-polish.md). Its review reported 14
findings, all fixed on Opus 5.6 at high ([the report](../../code_reviews/wp8.16.md)).

**Delivered.** Every text of the workbench is read against the eight rules, and VER-88 (e) and the kit's mark `words` hold
them; a message names a field by its label (WB-78). A plot's and a table's copies stand under *Export* (WB-112), a build
tool's form ends with *Record* (WB-148), and *Units* shows every number and box in natural units or SI (WB-149). A
difference of two runs covers both fluids, finely over the pore and centred on zero (RUL-8.16-9, RUL-8.16-16), and a solved map says the value under the
pointer (WB-150). VER-125 (a) to (p) hold in the files under *Verification*. The 203 states meet every mark of criterion 4
([the audit](../../design/audit/wp8.16.json); [the criteria](../../design/audit/wp8.16-criteria.md)), and the ledger's 125
lines hold ([the walk](../../design/audit/wp8.16-ledger.md)). The digest's 15 cards are kept but
one, whose change is built ([the record](../../design/reviews/2026-12-24-polish.md)). Every review item of the status line
is fixed but one. Live: what the [phase plan](phase-8-the-workbench-rebuilt.md)'s entry lists. Open: REV-8.15-2
(WP8.19's), REV-8.16-2 and REV-8.16-6 (Phase 8's), REV-8.16-3 (a chore's), and REV-8.16-4, on customising plots, and
REV-8.16-5, on a difference's logarithmic scale (the author's).

This plan executes the [Phase 8 plan](phase-8-the-workbench-rebuilt.md)'s WP8.16 entry, which this plan's commit
rewrites for the Units setting. `SPECIFICATION.md` governs; every identifier here is a pointer into it, and where they
disagree the plan is wrong.

## In brief

**What changes.** Every text in the workbench is read once against your rules of wording, and a check holds them from
then on. A message names a field by the label on the screen, not by its path in the case file. A plot and a table
gather their copies and saves under one Export button. Each tool that builds a stage ends with a folded Record
section that lists what the stage recorded. A new Units setting switches every number and every box between natural
units and SI: a concentration then reads in moles per cubic metre and a charge in coulombs. It changes what is shown,
never what is stored, so no run changes. Last, the whole workbench is measured for accessibility in one pass, and the
audit's ledger is checked line by line.

**Cost.** About 5 sessions, 20 to 28 agent hours and about 8 more times you act, judged from the last two packages'
measured 11.7 and 5.2 hours. Four linked pull requests. No new dependency.

**What could go wrong.** Under SI, a number typed into a box could be read in the wrong unit and change a run's
input. The plan guards this in one place and tests every such box; the unit beside the box would show a slip. A
charge edit's box keeps the elementary charge, as you ruled, so Molecular shows two units for charge under SI. A
fault in the Units part holds the audit above it.

**Your call.** None is open: you ruled the Units setting, the Export button and the Record section. Merging this plan
approves it.

## Execution brief

The package reads the whole rebuilt workbench once, in four ways, and adds one setting. It reads every text a user
sees against the design document's eight rules of wording, and leaves a check that holds them (WB-52, WB-78, WB-80,
WB-81; FR-35's NOTE). It builds the wishes that the author's marks on the digests left for it. It builds the Units
setting that the author ruled in place of one of those wishes (WB-149). It then measures every screen and fixture
state against the audit marks that each package has measured on its own screens (QR-16; criterion 4), and walks the
ledger of the 13 December audit, line by line, against the code as it stands (criterion 14). It adds no dependency
and no physics: every number a text shows is the library's, and the server alone converts a unit (QR-13).

It depends on nothing unmerged: WP8.15 merged as `v0.9.0-alpha.27`. WP8.17 builds the guided route and the full guide
on the screens as this package leaves them.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. The audit of the whole | `render_workbench.py --kit` measures K1, K2, `cut`, `words`, K3 and K11 over every state of the nine states files, the states under *SI* among them, in both themes, and one walk of WCAG 2.2's 55 A and AA criteria covers the workbench as a whole, resting on each package's own walk. The numbers go to `docs/design/audit/wp8.16.json` and the walk to `docs/design/audit/wp8.16-criteria.md`. A fault found is fixed in the package; a dependency's is repaired as RUL-P8.2-9 says | Criterion 4; QR-16; RUL-P8.3-4; decided by the plan |
| D2. What holds the wording afterwards | Three checks. `STYLE_LEFT_OUT` goes, so VER-88 (e) counts every rule in `gui/`'s refusals and log texts. VER-88 (e) also reads the texts that `gui/` passes to a form: a sentence (`help`, `held`, `empty`, `confirm`, `aside`, `refusal`, `tip`, and a `FormNote`'s `lines`) holds the counted rules, and a name (`label`, `title`) holds no modal verb, no semicolon, no identifier, no opening *Its* or *Their*, and no opening *What*, *How*, *Where*, *Why* or *Which*. `kit.cjs` gains the mark `words`, which lists, in each state, every text the page shows that names an identifier, writes a hyphen-minus before a digit outside a box the user types in, or opens a name as above; none listed is the mark | WB-52 ("automated checks"); RUL-7.14-3; REV-269; REV-8.06-1; WB-21; decided by the plan |
| D3. The sweep and the library's messages | Every text of `src/nanopnp/gui/` and `web/` is read once, in three groups, against the eight rules, and reworded where it breaks one. A unit stands at the right of its box and in brackets in a column's head, never after a comma in a label. `gui/web/fields.py:plain` names each dotted case path of a library message by its field's label, and a path of one word only where the refusal is about it, so no ordinary word is changed; the library and the command line keep the path | WB-52; WB-78 ("field labels instead of case paths"); WB-79; FR-35's NOTE; REV-269; REV-8.06-1; decided by the plan |
| D4. Units | A setting *Units*, *Natural* or *SI*, under *Units and numbers* beside *Number style*, the user's and a project's, *Natural* by default. Under *SI* a concentration reads in mol m⁻³, a charge in C with the prefixes a and z added, and a charge per volume in C m⁻³; an SI unit with a prefix stays. It reaches every number shown, a message's and *Record*'s among them, and every box; a charge edit's value alone keeps e in its box, in Study's forms too. A column, an axis and a box show one unit, aC for a charge; a single number's text takes the prefix of its own size. Files, records and the command line's figures keep their units. The library holds each conversion, and the server alone converts. A box whose unit shown is not its field's own names the unit a bare number is read in, the page sends a typed number with it, each value of a sweep's list too, and the one reader of typed case values converts it exactly; a number sent as no text is refused there. A text that is no number, as an expression, stays as written. A copy copies what its view shows. A typed range is kept and sent with the unit it was typed in, and both the page and the server drop it where the view shows another | REV-8.06-3; WB-149; QR-13; BC11; ruled by the author (RUL-8.16-1 to RUL-8.16-3, RUL-8.16-7, RUL-8.16-8), its mechanics decided by the plan |
| D5. A view's copies and saves | A plot and a table gather their copies and saves under one *Export* button that opens a menu of the same entries, each named as today; a click or Enter opens it, the arrow keys move in it, Escape closes it, and *Copied* is said beside the button. A view with one copy or save keeps its icon | REV-8.21-2; WB-112; ruled by the author (RUL-8.16-4) |
| D6. A stage's record | Each tool that builds a stage ends its form with a folded section *Record*: when it was built, its stored hash, and every figure the stage recorded, named from the record's key in words. Density lists the two stages its build stores, the density and its reduction to (r, z). The hash also stands in the tool row's tooltip. One function builds it for every stage, a plugin's too | REV-274's point 5; WB-148; ruled by the author (RUL-8.16-5) |
| D7. The views' other details | A molecule's switch takes an icon: *One subunit* and *Cut* are drawn as the strip's other tools are, their label the hover name and the accessible name. A map's contour is a line in the theme's ink over a casing in the canvas's ground, so that one of the two holds 3:1 against any fill. A difference of two runs is sampled over the whole overlap of their fluids, as §5.3.5 says, on the map and in the figure and the data that a project saves of it, which one library function samples; its untyped colour ends are the close-up's, as WB-53 says. *Quantities* raises an ion's charge in a row's name; the command line keeps the record's key | REV-8.21-1; REV-8.12-4's points 2 and 3; WB-21, WB-24, WB-53; §5.3.5; decided by the plan |
| D8. The frame's details | In the stacked frame the active view's section, where a press in a view adds it to the properties pane or takes it away, leaves the views where they are on the screen; no other change of the pane scrolls the page, and the order of WB-73 stays. A read of the whole project waits 50 ms for a view's read to arrive before it takes its turn. Exposed values' name box and today's workbench's layouts are closed by D1's `cut` mark and by the code, with a fix only where the mark lists a box | REV-8.28-6; REV-8.15-2; REV-p801-4; REV-p801-3; WB-73; decided by the plan |
| D9. The ledger's walk | Each of the ledger's 125 lines is read against the code at the head, by section: the symbol or the test that its *Package* cell names exists and does what the line says. The walk is recorded in `docs/design/audit/wp8.16-ledger.md`. A line that no longer holds is fixed in the package where the fix is small, and otherwise put to the author as a review item | Criterion 14; RUL-P8.4-1; decided by the plan |
| D10. Delivery | A stack of four parts, bottom to top: part 1 (items 1 to 8: the wording and the messages), part 2 (items 9 to 16: the digests' wishes and the details), part 3 (items 17 to 22: the Units setting), part 4 (items 23 to 28: the audit, the ledger, the records and the digest) | Each part passes the gate alone and reads apart, and the audit measures the setting; ruled by the author (RUL-p986-1; RUL-8.16-6) |
| D11. Lanes | Serial | About 1,260 minutes serial against 1,165 with the one candidate split, inside part 2: the page alone (*Export*, the contours, the view held in place; 110 minutes) beside the server's items (130). The 95 saved are under a quarter of the build, 315, and the split fails *Disjoint files*: both sides add an icon to `icons.ts`, and the server's side records again the answers that the page's tests read. The wording has no split, since a reworded text of `gui/` changes those answers too. Ruled by the author (RUL-p722-1) and decided by the plan |
| D12. The digest | One digest in the top part, of what the package changes on a screen: *Export*, *Record*, the switches' icons, the contours in dark, a library message before and after, and Physics, Meso and Molecular under *SI* | §8.4.4; RUL-P8.3-5; decided by the plan |

### Grounding

Checked at `83503c5`.

**D1.**

- `.claude/scripts/gui/render_workbench.py:measure` starts the servers a states file names and runs
  `kit.cjs --phase frame` over it; `--states <file>` names the file, and `--json`, `--only`, `--state-ids` and
  `--shots` pass through. The nine files are `frame.states.json` (45 states), `gallery/views.states.json` (20),
  `molecular.states.json` (18), `meso.states.json` (19), `continuum.states.json` (14), `physics.states.json` (14),
  `study.states.json` (35), `analysis.states.json` (20) and `library.states.json` (11), all in `.claude/scripts/gui/`.
- Each package's record is `docs/design/audit/wp8.<k>.json`, with `about` and `marks` (`K1`, `K2`, `cut`, `K3`, `K4`,
  `K11`, each with `met`), and its walk `docs/design/audit/wp8.<k>-criteria.md`, a table of the 55 criteria with level,
  result and evidence. No record covers every states file at one head.
- WP8.27's record says how its helper ran the kit: in runs of a few minutes each, `--only k1,k2,cut` with
  `--state-ids` over about five states a run, then `--only k3,k11` over each file, on copies of the states files
  without their `measures`, whose server needs the trial's fixture, which these marks do not read. No record times
  a run over a whole file.

**D2.**

- `src/nanopnp/validation/errors.py:STYLE_LEFT_OUT` is `("gui/",)`, and `text_findings` holds a text under it to
  `ALWAYS_RULES`, `code` alone. With the constant empty, `text_findings` returns 128 violations, all in `gui/`, in 25
  files: 56 `capital`, 49 `stop`, 18 `semicolon`, 3 `modal` and 2 `length`; `gui/web/selftest.py` has 21,
  `gui/web/plane.py` 18 and `gui/assess.py` 13.
- `errors.py:_texts` reads a raise's first argument, an error class's template, `_refuse`, a logged warning or error,
  `warnings.warn`, `EXIT_MEANINGS`, and under `cli/` every call's `help=` and `description=`. It reads no keyword of
  a form. `STYLE_EXEMPT` keys a text that must break a rule as `path:function: rule`, and a stale row fails.
- `gui/workbench/forms.py` defines the form's texts: `FormField.label`, `help`, `hint`, `held`, `aside` and
  `refusal`; `FormNote.title` and `lines`; `FormTable.title` and `empty`; `Action.label`, `held` and `confirm`;
  `ToolState.word` and `tip`. About 500 literal texts in `gui/` are passed by such a keyword, 219 of them `label` and
  129 `title`. A `hint` is a fragment, as "the table's" or "auto", and holds no sentence rule.
- `tests/tier1/validation/test_error_base.py` holds VER-88: its synthetic package for each rule, and
  `test_ver88_every_message_of_the_package_holds_the_counted_rules` over `src/nanopnp`.
- `.claude/scripts/gui/kit.cjs:cutBoxes` is evaluated in the page for the mark `cut`, in each state, theme and
  density, and the record lists what it returns; `words` takes the same place. The page's own words are literals of
  `web/src/` and `web/plugins/`, 26,300 lines of TypeScript, which no check reads today.

**D3.**

- `gui/web/fields.py:plain` removes a bracket of identifiers and shortens a positive number's bound; about thirty
  calls in `gui/workbench/` and `gui/web/` pass a library message through it, among them `frame.py`'s problems,
  `suites/served.py`, `suites/study.py` and `gui/web/blocked.py:_reason`, which alone also replaces the one path it is
  given by `label_of(path)`. `_reason` calls `plain` first and then finds its line, and the number it rewrites, by the
  case path, so labels put in by `plain` would hide both.
- `fields.py:label_of` gives a path's label: its entry of `FIELDS`, else `NAMED`, else its last part in words, with
  an ion's and an edit's index counted from 1. `io/case_paths.py:case_fields` lists every editable path of the case
  schema, 134 of them, three of one word: `schema`, `name` and `outputs`.
- A changed text of `gui/` changes the answers recorded in `web/tests/answers/<suite>/<state>/`, 9 MB in ten
  folders, which `tests/tier1/gui/test_gui_answers.py` holds to the server (VER-122). `uv run just web-answers
  <suite>/<state>` records one folder again, and `all` every folder; no answer is edited by hand.
- `gui/web/study.py:PHYSICS_SHOWN` labels three rows "Concentration, M", "Temperature, K" and "Bias, V"; Analysis's
  probes head their columns "r (nm)" and "z (nm)" (`suites/analysis.py:probes`).

**D4.**

- `gui/web/settings.py` registers `number_style` in the section `numbers`, *Units and numbers*, with the scope
  `both`; `gui/workbench/frame.py:look` reads it into `interface.py:Look`, whose `text` calls
  `gui/web/numbers.py:shown`. In `gui/`, 158 lines name the look and 41 call `shown`.
- `numbers.py:_BASE` holds `molar` as a unit that takes a prefix and `_SYMBOL` writes `elementary_charge` as `e`;
  `_PREFIXES` runs from 10⁻¹⁵ to 10¹², so a charge of one e, 1.6 × 10⁻¹⁹ C, has no prefix.
- A charge in e is written in several forms: the unit `e` of a text (`gui/web/meso.py`'s figures, `checks.py`), the
  joined text " e" of `gui/web/molecular.py:readout`, the compound `e nm⁻³` of `gui/web/meso.py:DENSITY_UNIT`, the
  probe's *Residues*, and `suites/meso.py:VOLUME_UNIT`, the overlay's level boxes and keys and the probe's text, a
  table's column units, the field `charge_change_e` of a charge edit, and a residue's colour scale, which saturates at
  one elementary charge (`gui/web/molview.py`).
- A view's values are arrays in display units: `scenes.py:display_of` and `suites/analysis.py` take the unit and
  the factor of a quantity from `core/quantities.py:DISPLAY` (15 places), which `plot/panels.py`, `plot/figures.py`
  and `plot/data.py` share for the command line's figures (13 places). `DISPLAY` shows a concentration in M and
  nothing else in a unit that is not SI.
- A number box sends the text typed (`web/src/frame/Form.tsx:TypedControl`). A served case field's text is read by
  `io/variables.py:typed_number(text, path)`, in the field's unit where it names none and converted exactly where it
  names one (`suites/served.py`). Other typed numbers have readers of their own: a colour bar's range
  (`scenes.py:_number`), a sweep axis's list (`suites/study.py:_axis`), a charge edit (`suites/molecular.py`), an
  overlay's level (`suites/meso.py:_level`) and Analysis's own fields (`suites/analysis.py`).
- The page writes no unit of its own: no literal of `web/src/` or `web/plugins/` names M, e or mol. In `gui/`,
  about 20 lines in 10 files write a concentration's unit and about 35 lines in 9 files a charge's.
- Every typed value of a case path but a sweep axis's list is read by `suites/served.py:number_typed`, which calls
  `typed_number`: Physics, Continuum, Meso and Molecular write through `typed`, `Exposing.write` reads an end of an
  exposed value's range, and Study's `_typed` an override and `_number` the ends of an axis's steps and of a sample's
  range. Each takes a number that is no text as it is, in the field's unit, so the form sends a switched box's
  number as text. `study.py:_axis` parts its box, a `text` with no unit, at the commas and calls
  `gui/web/study.py:parsed` on each part, which gives a number in the field's unit and leaves `150 mol/m^3` a text.
  The other readers parse with `float` and take no unit: `suites/molecular.py:_float`, `suites/meso.py:_float`,
  `suites/analysis.py:_floor_of` and `scenes.py:_number`.
- Boxes of a case path served with no unit: an exposed value's *Lowest* (`Exposing.section` gives *Highest* alone
  its unit), an axis's list (`_values_field`), its Start, Stop and Largest (`_steps_fields`) and a sample's Minimum
  and Maximum (`_range_fields`). Numbers of a case path written with no unit beside them: the Origin's choices, an
  open end's hint (`_open_end`), `range_text`, `value_text`, and `gui/web/study.py:text_of`'s in `_value_line`,
  `_sweep_lines`, a made axis's *Values* line, `value_hint` and `point_rows`. `axis_paths` puts the unit in a name,
  as "Concentration, M".
- A box with a unit can hold a text: Study's *Values* serves an expression such as `2 * v`, and
  `served.py:misread_field` the file's raw text. `io/variables.py:resolve` refuses an expression whose dimension is
  not its field's, so an expression carries its own units and is read alike under either setting.
- A charge edit's box, `edit.number` in `suites/molecular.py`, has the unit `e` and a step of 1, and its value,
  `charge.edits.<k>.charge_change_e`, can also be exposed, overridden and swept. The other charge a model exposes is
  `geometry.analyte.charge_e`, which no form of a model holds. `core/constants.py:ELEMENTARY_CHARGE` is 1.602176634 ×
  10⁻¹⁹ C, so no decimal number of coulombs typed at the workbench's figures is a whole number of elementary charges.
- A colour bar's typed range is no file's value: `scenes.py:colours_of` reads `<bar>.low`, `.high` and `.width` from
  the view's read, in the bar's coordinate, which the page holds.
- `DISPLAY["charge_density"]` is `C/m³`, so Analysis shows a space charge in C m⁻³ today. Charge map draws its
  lattice in C m⁻² and its deployed charge in C m⁻³ (`gui/web/meso.py:charge_scale`), and *Map range*
  (`meso.py:map_range`) reads in that unit against a power of ten, so neither changes. The overlay's levels and the
  probe read in `e nm⁻³`; one e nm⁻³ is 1.602 × 10⁸ C m⁻³. `suites/meso.py:_level` stores the typed number as it is.
- Library messages that state a concentration: a refused value and its bound (`fields.py:_bound`),
  `typed_number`'s "is not in M", `misread.py`'s "a concentration in M", and `io/models.py`'s refusals of an exposed
  value's range, whose numbers have no unit. The schema's own bounds on a concentration are 0.
- No other unit the workbench shows is outside SI and its accepted units: no Å, Da, °C or kT is written.
- A map's bar carries its `unit` (`web/src/scenes.d.ts`), and `map/view.ts:MapSource` adds the typed colours to each
  read. A bar's typed ends are kept per tab with no unit (`kept.bars`), and one end typed keeps the other as it was
  (`own.low ?? bar.low`). `gui/web/plane.py` writes Electrolyte's chart with the axis "concentration driver (M)".
  `suites/analysis.py:_floor_field` shows and reads a relative difference's floor in `display_of`'s unit.
- `io/variables.py:typed_number` reads a typed number as a `Fraction` and converts its unit exactly: of 4,009
  concentrations of up to six decimals, each written in mol m⁻³ and read back as `<number> mol/m^3`, every one gave
  the value it came from. The plain product by 1000 differed from the decimal one for 557 of them (0.07 × 1000 is
  70.00000000000001), and the product rounded to 15 significant figures for none.
- Neither the specification nor the guide names *Number style*: the design document's WB-21 holds the number rules.
  `gui/web/numbers.py` is tested in `tests/tier1/gui/test_gui_scenes.py` and `test_gui_frame_side.py`, and no test
  file of `tests/tier1/core/` reads `core/quantities.py`.

**D5.**

- `web/plugins/views/chrome.ts:strip` builds a toolbar of `StripTool`s, each one button; it has no menu. The plot's
  four tools `copy-csv`, `copy-latex`, `save-png` and `save-svg` are the last entries of the list in
  `plot/view.ts`; `table/view.ts` has `copy-csv` and `copy-latex`; `equations/view.ts` has `copy-latex`; `map/view.ts`,
  `molecule/view.ts` and `revolved/view.ts` have `save-png`.
- A copy says *Copied* beside the button that ran it (`StripTool.run(button)`, `COPIED_MS`).
- `web/plugins/views/icons.ts:ICONS` names each icon the strip draws, imported from `lucide-static` 1.89.0, whose
  build bundles only the icons named; `Download` is not among the 37 imported.

**D6.**

- `io/artefact.py:Artefact` carries `summary`, a mapping of what the stage recorded, with `hash`, `short_hash` and
  `created_at`. `gui/web/builds.py:BuiltModel.artefacts` returns the model's stored stages by name, kept for the
  read, and `builds.py:BUILDS` names the stage each tool builds to: for Density it is `symmetry`, whose build stores
  `density` too, a stage no tool names. Only `density`'s summary holds the `grid`, the kernel and the atom counts.
- A tool's *Built* section is hand-written: `gui/web/molecular.py:readout` and `gui/web/continuum.py:readout` pick
  figures from the summary (for the mesh: its elements and the least SICN and gamma), and
  `suites/molecular.py:built` and `suites/continuum.py:built` draw them. Not picked: the alignment's point group,
  axis and superposition; the density's `grid`; the region's `chord`, `junction_nm`, `edge_counts` and the rest of
  `geometry/region.py:summary`; the mesh's `sizing`, with the wall segments' ratios and the longest one's place.
- `forms.py:FormSection` has `folds` and `folded`, which any served form may set (WB-131).
- A tool row's tooltip is `ToolState.tip`, else its `word` (`web/src/frame/Rail.tsx`); Molecular's, Meso's and
  Continuum's `states` reads build `ToolState(state=state, word=word)` with no tip.

**D7.**

- `gui/workbench/scenes.py:MoleculeSwitch` has `id`, `label` and `on`. Two switches are sent: `suites/meso.py`'s
  *One subunit* and `suites/molecular.py`'s *Cut*. `molecule/view.ts:showSwitches` makes each a `StripTool` with no
  `icon`, which `chrome.ts:strip` draws as its label (`data-worded`).
- `map/draw.ts` draws a surface's contours as one line actor in `look.ink`, one device pixel wide, at
  `CONTOUR_OPACITY`, 0.6, lifted half a step above its surface.
- `docs/design/tokens.css` sets `--canvas-plot` and `--canvas-plot-ink`, which `map/view.ts:lookOf` reads: 17.8:1
  in the light theme and 13.6:1 in the dark one, both over 9:1, so the ink or the ground holds 3:1 on any fill.
- §5.3.5 says that a difference samples both runs over the overlap of their fluids' boxes.
  `plot/data.py:difference_grid` widens the close-up in r to where both fluids end and leaves z at the close-up's;
  `post/fields.py:fluid_box_nm` gives the overlap's ends in both. `scenes.py:difference` samples
  `post.fields.field_difference` over that box. At WP8.12 the whole overlap was 1.38 million cells, read in 3.0 s
  against 1.8 s (REV-8.12-4). `api/project/exports.py:_map` calls `difference_grid` too, with 250,000 cells, for a
  saved difference's figure and data, and both take their untyped colour ends from every cell sampled (`map_scale`;
  `_ends`), so cells added in the reservoirs would move the ends.
- `suites/analysis.py:quantities` lists `plot/data.py:qoi_rows`'s rows, whose names keep an ion as the record's key
  writes it, `currents (Na+)`; `core/quantities.py:ion_label` raises a trailing charge. `pipeline/run.py` prints the
  same rows on the command line.

**D8.**

- `web/src/frame/Properties.tsx:ViewForm` adds the active view's section, and `frame.css`'s stacked frame, below
  768 px, places `properties` above `views` in one column that the page scrolls. A press in a
  view makes it active (`platform/workspace.ts:setActive`, on `focusin`), which calls the listeners of
  `onProperties` before React draws the pane again.
- `gui/web/turn.py:Turn.taken(last=True)` waits until no call works or waits, and goes on at once where none does;
  `gui/workbench/app.py:_LAST` names the frame's `project`, `problems`, `changes`, `tree` and `marks` and Analysis's
  `tree`. `tests/tier1/gui/test_gui_turn.py` holds VER-124 (p) and (r) on a `Turn` of its own.
- The physics states file has the state `exposed`, and WP8.27's record lists no cut box over Physics's states. No
  `nicegui` and no `--classic` stand in `pyproject.toml` or `src/nanopnp/cli/`.

**D9.**

- `audit-ledger.md` has 125 lines in ten sections: 121 are `fixed` and 4 `ruled`, and none is open. Each fixed line's
  *Package* cell names the package, and most name the `VER-` assertion or the symbol that holds the fix.

### Implementation details

**Every item that changes a served text or form** records the answers its change reaches with
`uv run just web-answers <suite>/<state>` and edits none by hand; it finds the tests and the states files' keys that
name a changed text with Grep, and changes them with it. Run a browser file with `NANOPNP_REQUIRE_BROWSER=1` after
`uv run just web`.

**Item 1.** In `errors.py:_texts`, under `gui/`, read every call's keywords `help`, `held`, `empty`, `confirm`,
`aside`, `refusal` and `tip`, and the `lines` of a call named `FormNote`, with every rule of `STYLE_RULES`; read
`label` and `title` with the new set `NAME_RULES`: `semicolon`, `modal`, `code`, and the new rules `possessive` (the
text opens with *Its* or *Their*) and `clause` (it opens with *What*, *How*, *Where*, *Why* or *Which* and a space).
A text that is one word, or a formatted value alone, holds `code` alone. Delete `STYLE_LEFT_OUT` and `ALWAYS_RULES`.
Reword each text flagged; a text that must break a rule takes a row of `STYLE_EXEMPT` with its reason. The synthetic
package of `test_error_base.py` gains one text for each new site and rule, found at its line.

**Item 2.** `kit.cjs` gains `wordsOf`, evaluated in the page beside `cutBoxes` once per state in the light theme and
medium density. It collects each visible element's own text, its accessible name, its `title`, `data-tip` and
`placeholder`, and lists `{text, rule, where}` for: `code`, the pattern of `errors.py:_CODE`; `minus`, a
hyphen-minus before a digit, outside an `input`, a `textarea`, a `code` or a `pre` element; `possessive` and
`clause`, on an element whose role is heading, tab, button, columnheader or a form's label. The record's `words`
has `met`, `runs`, `failing` and `listed`, as `cut` has. `--only words` runs it alone.

**Items 3, 4 and 6.** The groups: (3) `gui/*.py`, `gui/workbench/*.py`, the modules of `gui/web/` that no suite
owns, `web/src/` and `web/plugins/{views,about,console}/`; (4) `suites/{molecular,meso,continuum}.py`,
`gui/web/{molecular,molview,layers,meso,checks,continuum,plane}.py` and their three plugins; (6)
`suites/{physics,study,analysis,library,served,console,views}.py`,
`gui/web/{physics,chart,study,runs,map,analysis,library,manifests}.py` and their four plugins. In each, read every
literal a user can see against *The words* of `docs/design/workbench.md`, run `--only words` over the group's states
files, and reword. Write a unit as D3 says: `PHYSICS_SHOWN`'s three labels lose theirs, and `suites/study.py`
writes each of their values with `look.text` and the unit of `fields.py:FIELDS`. Keep a term the glossary defines
(`gui/web/glossary.py`).

> **Outcome — numbers typeset, a file's text not read.** `study.py:text_of` typesets each number it writes, so
> *Manifest*, *Points* and the log do too, and `suites/study.py:_boxed` writes the plain text that a box is read back
> from. The mark `words` leaves out a text area, whose text is the user's file. Run again over the four suites' 80
> states, it lists none, where it had listed 27 states' texts.

**Item 7.** Item 3 split `plain` into `uncited(text)`, what `plain` did, and `numbers.py:typeset`, which writes each
number's minus sign and power of ten as typeset text does; `blocked.py:_reason` works on `uncited` already and
typesets the line it returns. `plain(text, paths=())` gains the step `labelled(text, paths)` between the two.
`labelled` puts `label_of(path)` in place of each whole token that is a dotted path of `case_fields()`, the longest
first, or a dotted path with a list index that `label_of` words; a token joined to a `/` or to more words by a point
is not whole, so a file's name stays. A path of one word is replaced only where it opens a line, before a colon or
*is*, and stands in `paths`, which a caller that holds a refusal gives as its `case_paths`. `blocked.py:_reason` picks
its line and rewrites the number by the case path, then passes that line through `labelled` before `typeset`.

> **Outcome — supplied inputs named, a linked CSV's columns kept.** Five blocks of `inputs` shared the labels *Path*,
> *Format*, *Artefact* and *Groups*, so `label_of` names the block as well (*Outline file*). `labelled` also takes a
> row of a table that is set by key and any dotted path the refusal holds. A linked CSV's refusal keeps its case
> paths, because they head the file's columns.

**Item 9.** `StripTool` gains `menu?: StripTool[]`: `strip` draws such a tool as a button with `aria-haspopup="menu"`
and `aria-expanded`, and its entries in a `role="menu"` list of `role="menuitem"` buttons under it, each with its
icon and label, as WAI-ARIA's menu button pattern says (Down, Up, Home, End, Escape, Tab closes). An entry's `run`
is given the menu's button. `icons.ts` gains `export: Download`. The plot's and the table's lists end with the one
tool `export`.

**Item 10.** `MoleculeSwitch.icon: str | None`; Meso sends `subunit` and Molecular `clip`, which `icons.ts` maps to
`ChartPie` and `Scissors` of `lucide-static`.

**Item 11.** A surface's contours are two line actors: the casing in `look.background`, three device pixels wide,
lifted a quarter step, and the core in `look.ink`, one wide, lifted a half; both opaque, so `CONTOUR_OPACITY` goes.

> **Outcome — a wider line.** The core is two pixels wide and the casing five. One pixel fell across two and was drawn
> as their grey, about 2.4:1 against a light fill, where two always cover a whole pixel in the ink.

**Item 12.** `builds.py:RECORDED` gives the stages a tool's build stores where they are more than its stage of
`BUILDS`: `density` gives `density` and `symmetry`. `BuiltModel.stage_records(tool)` returns, for each such stage the store
holds, its key and its rows, each a name, the raw value and a `Unit` or None: *Built* with `created_at`, *Stored as*
with `short_hash`, then each leaf of `summary` in its order, a nested key joined by ", ", underscores as spaces, a
`payload_digest` left out. A row's unit is that of the nearest key, the leaf's or one above it, that ends in a suffix
of `core/quantities.py:UNITS`, taken off that key, so each material under `material_charge_e` reads in e.
`forms.py:record_section(stages, look)` returns the folded `FormSection` titled *Record* with one `FormTable` a stage,
`id="record-<stage>"`, titled by `STAGE_TITLES` where there are two. It writes each raw value there and then with
`numbers.shown` and the look's figures and style, so a count keeps every digit and item 18 reaches it; a unit that
`numbers.py` does not know is written as its symbol. Each `states` read sets `tip` to the word, a comma and the short
hash of the tool's stage of `BUILDS`.

> **Outcome — ångström, degrees and long lists.** `BuiltModel.stage_records` is the name, since `MolecularModel` has a
> `record`. A key's `_A` is ångström in every stage before the solve, where `UNITS` reads ampere, so those lengths are
> written in metres. `_deg` and `_nm2` stand in `builds.py` alone, since `UNITS`' suffixes are left out of a
> definition's names. A list of over 24 numbers, as the outline's radius profile of 283, is one row of its count and
> ends, and each entry of a list of mappings has rows of its own. `suites/served.py` holds `states_of` and `recorded`,
> which the three suites share.

**Item 14.** `difference_grid` widens the box in z as it does in r. `plot/data.py:in_window(values, r_nm, z_nm,
window)` returns the values of the cells whose centres lie in the close-up; `scenes.py:difference` and
`exports.py:_map` take their untyped colour ends from those, a relative difference's percentile too, and draw and save
every cell; the bar is marked clipped where any cell drawn lies past an end. A relative difference's untyped floor
stays the library's, a share of the largest first value on the whole grid.

> **Outcome — the overlap itself, and a run's pane.** The box is `fluid_box_nm`'s own, where the close-up can reach
> past the fluid, in at most `GRID_CELLS` cells. An end is marked where a cell lies past it, a typed end too. A run's
> pane lists the same rows as *Quantities*, so it raises the ion's charge as well.

**Item 15.** `Properties.tsx` hears a press in `[data-region="views"]` in the capture phase, from `pointerdown` or
`keydown` to its end. Where the frame is stacked and a press is on, its listener of `workspace.onProperties`, which
runs before the draw, records that region's top and whether the active view's section is drawn. After the draw a
`useLayoutEffect` drops the record and, only where the section was added or taken away, scrolls the window by how far
the top moved. No `ResizeObserver` is used, so a fold opened, a note or a scroll moves nothing.
`Turn.taken(last=True)` first waits `GRACE_S`, 0.05 s, or until a call waits, and then as today.

> **Outcome — a call that comes ends the wait.** The grace ends once a call that does not go last comes, whether it
> waits or takes the free turn at once, and it counts towards the bound of `WAIT_S`.

**Item 17.** `core/quantities.py:in_si(symbol) -> tuple[str, float] | None`, over a table `SI`: `M` to `mol/m³` by
the inverse of `DISPLAY["concentration"].per_SI`, `e` to `C` by `ELEMENTARY_CHARGE`, `e/nm³` to `C/m³` by that
charge times 10²⁷, each with its source in a comment. The setting `units`, `Literal["natural", "si"]`, scope `both`,
is registered after `number_style` with the choices "Natural (0.15 M, −12 e)" and "SI (150 mol m⁻³, −1.92 aC)".
`Look.units` and `frame.py:look` carry it. `Look.unit(symbol) -> tuple[str, float]` gives the one unit that a column,
an axis, a bar's values or a box shows, and the factor of its values, both units as the workbench writes them. Under
`si`, in either number style, `M` gives `mol m⁻³` and 1000, `e nm⁻³` gives `C m⁻³`, and `e` gives `aC`, its factor
`in_si`'s times 10¹⁸; every other symbol, and each under `natural`, gives itself and 1. A single number's text is
`Look.text`'s, whose prefix is its own: −12 e reads `−1.92 aC` and one e `160 zC`.

**Item 18.** `numbers.shown(..., units="natural")`: under `si`, `molar` and `M` are written through `in_si` as
`mol m⁻³` with no prefix, `elementary_charge` and `e` as `C` with a prefix, `_PREFIXES` gaining 10⁻¹⁸ `a` and 10⁻²¹
`z`, and `e nm⁻³` as `C m⁻³`. `Look.text` passes its units. Every place of D4's grounding that joins a unit to a
number by hand goes through `look.text` or `look.unit`; `record_section` passes the look's units. Each number of a
case path that D4's grounding lists as written with no unit goes through `gui/web/study.py:text_at(look, path,
value)`, which is `text_of` of the value times the path's factor. *Manifest* names each row by the record's own key,
whose suffix is its unit, so its numbers stay as recorded.

Messages take the look too: `plain`, `uncited`, `served.py:refused` and `problem_words` have it as a required
argument, so that the type check finds each caller without it, and `blocked.py`'s functions take it in place of
`number`; `app.py` and `frame.py` pass `frame.look(opened)`. Under `si`, `uncited` writes through it the number of
"<path> is <number>" where the path's unit converts, `_bound`'s unit, each number followed by ` M` or ` e`, and the
unit alone after *in*. `io/models.py`'s refusals of a range write their unit after their numbers. `Misread.at_field`
and `said` become methods of the look: "a concentration in mol m⁻³".

> **Outcome — a topic of its own, and e beside its box.** A change of a setting under *Units and numbers* names
> `frame:numbers`, which every form, tree and view hears, because most of them did not hear `frame:settings` and a box
> would have kept the unit left. The texts beside a charge edit's box, as its hint and a refusal of what is typed in
> it, keep e as the box does (`fields.py:keeps_unit`); a sweep's *Points* and the table of exposed values, which hold no
> box, read in aC. `axis_paths` leaves out the unit already, so *Points* names it here. `bare` is what `uncited` did
> before, and *Manifest* takes it.

**Item 19.** `scenes.display_of(quantity, look)` returns `mol m⁻³` and the factor 1 for a concentration under `si`;
every caller passes the look, a reader of a typed value among them dividing by the same factor
(`suites/analysis.py:_floor_of`). Meso's overlay takes `look.unit(VOLUME_UNIT)`: the level's box, its hint and its two
keys multiply by the factor, and `_level`, given the look, divides the typed number by it. Charge map and *Map range*
stay (D4's grounding). The columns of *Residues*, of *Titratable groups* and the axis of *Net charge against pH* take
`look.unit`; the two ends of the molecule's charge bar are `look.text`'s, `≤ −160 zC` and `≥ +160 zC`. `plane.py`'s
driver axis and its values take `look.unit`. A map sends `<bar>.unit` with a typed range, and `scenes.py:colours_of`
leaves out a range whose unit is not the bar's. In `map/view.ts`, `BarKept` gains `unit`, set with each typed `low`,
`high` and `width`; once a read lands, before the form is drawn, the page drops those three from each bar whose kept
unit is not the bar's, or that kept none, and keeps its colour map and scale, so an end typed next is paired with the
bar's own. `plot/view.ts` keeps each typed range with its axis's title and drops it where the title is another.

> **Outcome — labels, and one unit a column.** A sweep's line named its other axes' values by the case's keys
> (`concentration_M=0.1`), which no unit setting reaches: it now reads `concentration 0.1 M` in both modes, through
> `web/analysis.py:group_words`. `Look.display` joins `core.quantities.shown` with the look's unit for every recorded
> key and field. A cell of *Residues* reads in its column's one unit, aC, where a prefix of its own would mix aC and zC.

**Item 20.** First, each box of a case path is served with its path's unit: the five that D4's grounding lists as
without one, but not an axis's *Count* or *With 0*. `axis_paths` then takes the look and leaves the unit out of an
axis's name, and *Points* heads its columns with it in brackets (D3). `fields.py:UNITS` gains `elementary_charge` as
`e`.

`FormField.reads: str | None` is the unit a bare number is read in, as `pint` parses it, and so is `Field.reads` in
`web/src/workbench-api.d.ts` and its copy in `examples/plugin/src/`. `ServedForm.shown_in(look)` returns the form with
each field whose unit is `M` or `e`, a table's fields among them, shown through `look.unit`: each number of `value`,
`default`, `min`, `max` and `step` multiplied and rounded to 15 significant figures (`float(f"{x:.15g}")`), a range's
both ends, `unit` the unit shown and `reads` `mol/m^3` or `aC`. In an axis's list each comma-parted value that is a
number is multiplied so. Any other text, an expression or a misread one, stays as written beside the unit shown, in
which a number typed in its place is read. A field with `keeps_unit`, which the dump leaves out, is passed over: a box
of a charge edit's value sets it, Molecular's and each of Study's and the exposed values'. Under `natural` the form
comes back unchanged. The seven places that serve a form call it. The server writes the hints, the Origin's labels,
whose choice values stay, `range_text` and the exposed values' table through `text_at` or `look.unit`.

`TypedControl` appends a space and `reads` to a committed text that is a number alone, and in a `text` box to each
comma-parted value that is one. `study.py:_axis` passes each part that `parsed` leaves a text through `_typed` with
the axis's path, except on a variable's or a model's axis, so `150 mol/m^3` is stored as 0.15. `served.py:typed`,
`Exposing.write` and `study.py`'s `_typed` and `_number` take the look and, under `si`, refuse a number that is no text
for a path whose unit `in_si` converts, a charge edit's value apart.

> **Outcome — a bracket ends the list.** A text that holds a bracket, as `max(v, 2, 3)`, is one expression whose commas
> part no values, so neither the server nor the page converts its numbers. The refusal is one function,
> `served.py:with_unit`, and names the text to send.

**Item 21.** The states `si` of `physics.states.json`, `charge-si` of `meso.states.json`, `built-si` of
`molecular.states.json` and `map-si` of `analysis.states.json`, each on a server of its own with the user setting
`units: si`.

> **Outcome — one solve at a time.** `map-si` is the second server of `analysis.states.json` that opens a solved
> project, and `render_workbench.py` built the two at once in two threads: NGSolve crashed, raised, or gave NaN. The
> script now builds one project at a time. The screens showed one fault: a plot cut a rule's words at its edge, so
> *Operating c, 1000 mol m⁻³* lost its unit. They are now an annotation, left of a line near the right edge
> (`plot/view.ts`).

**Items 23 to 25.** Run the kit as WP8.27's record says: `render_workbench.py --kit <out> --states <copy> --json
--only k1,k2,cut,words --state-ids <ids> --shots <out>/shots`, about five states a run, then `--only k3,k11` over
each file, on copies without `measures`. A run over about 4 minutes is handed back as a `RUN`. The walk reads the
whole workbench at 1440 × 900, 720 × 450 and 320 × 256, as WP8.28's walk did. The ledger's four workers take §2 and
§3, §4.1 to §4.3, §4.4 to §4.6, and §5 and §6; each returns, for every line, `holds` or `does not hold` with the
symbol or test it read, and changes no file.

### Work items

- [x] 1. `validation/errors.py`, the texts of `gui/` it flags, VER-88's row (D2); done when
  `tests/tier1/validation/test_error_base.py`, `tests/tier1/gui/test_gui_answers.py` and the land's push gate pass,
  with each file of `tests/gui/` that names a reworded text. **Executor:** main
- [x] 2. `.claude/scripts/gui/kit.cjs`'s mark `words` (D2); done when the code and review say so. **Executor:** main
- [x] 3. The frame's and the shared views' texts (D3); done when `tests/tier1/gui/test_gui_frame_side.py`,
  `test_gui_scenes.py`, `test_gui_settings.py`, `test_gui_answers.py`, `web/tests/frame/`, `web/tests/views/`,
  `tests/gui/frame/`, `tests/gui/views/` and `tests/gui/states/` pass. **Executor:** main
- [x] 4. Molecular's, Meso's and Continuum's texts (D3); done when the three suites'
  `tests/tier1/gui/test_gui_*_side.py`, `test_gui_answers.py`, `web/tests/suites/{molecular,meso,continuum}*.test.ts`
  and `tests/gui/suites/test_gui_{molecular,meso,continuum}.py` pass. **Executor:** main
- [x] 5. Compaction checkpoint. **Executor:** main
- [x] 6. Physics's, Study's, Analysis's and the Library's texts (D3); done when the four suites'
  `tests/tier1/gui/test_gui_*_side.py`, `test_gui_answers.py`,
  `web/tests/suites/{physics,study,analysis,library}*.test.ts` and
  `tests/gui/suites/test_gui_{physics,study,analysis,library}.py` pass. **Executor:** main
- [x] 7. `gui/web/fields.py:plain`, its callers that hold a refusal, `gui/web/blocked.py:_reason` (D3); done when
  VER-125 (a) in `tests/tier1/gui/test_gui_study_side.py`, `test_gui_answers.py`,
  `web/tests/frame/problems.refused.test.ts`, `web/tests/frame/project.refused.test.ts` and
  `tests/gui/states/test_gui_states_empty_refused.py` pass. **Executor:** main
- [x] 8. Close part 1 (D10); done when it lands and its pull request is open. **Executor:** main
- [x] 9. `web/plugins/views/{chrome.ts,icons.ts,views.css}`, `plot/view.ts`, `table/view.ts`, the states files' keys
  that press a copy (D5); done when VER-125 (i) in `web/tests/views/plot.test.ts` and `table.test.ts`, and
  `tests/gui/views/test_gui_views_others.py` pass. **Executor:** main
- [x] 10. `scenes.py:MoleculeSwitch`, `web/src/scenes.d.ts`, `icons.ts`, `suites/meso.py`, `suites/molecular.py`,
  `molecule/view.ts`, `docs/guide/plugins.md` (D7); done when VER-125 (b) in `tests/tier1/gui/test_gui_scenes.py`,
  (j) in `web/tests/views/molecule.test.ts`,
  `test_gui_answers.py` and `tests/gui/views/test_gui_views_others.py` pass. **Executor:** main
- [x] 11. `web/plugins/views/map/draw.ts` (D7); done when VER-125 (k) in `web/tests/views/map.test.ts` and
  `tests/gui/views/test_gui_views_map.py` pass.
  **Executor:** main
- [x] 12. `gui/web/builds.py`, `gui/workbench/forms.py`, `suites/{molecular,meso,continuum}.py` (D6); done when
  VER-125 (c) in `tests/tier1/gui/test_gui_{molecular,meso,continuum}_side.py`, `test_gui_answers.py`,
  `web/tests/suites/{molecular,meso,continuum}.test.ts` and `tests/gui/suites/test_gui_{molecular,meso,continuum}.py`
  pass. **Executor:** main
- [x] 13. Compaction checkpoint. **Executor:** main
- [x] 14. `plot/data.py:difference_grid`, `scenes.py:difference`, `api/project/exports.py:_map`,
  `suites/analysis.py:quantities` (D7); done when VER-125 (d) in `tests/tier1/gui/test_gui_analysis_side.py` and
  `tests/tier1/api/test_project_exports.py`, `test_gui_answers.py`, `web/tests/suites/analysis.test.ts` and
  `tests/gui/suites/test_gui_analysis.py` pass.
  **Executor:** main
- [x] 15. `web/src/frame/Properties.tsx`, `gui/web/turn.py`, VER-124 (p)'s text (D8); done when VER-125 (l) in
  `web/tests/frame/layout.test.ts`, VER-124 (p) in `tests/tier1/gui/test_gui_turn.py` and
  `tests/gui/frame/test_gui_frame.py` pass. **Executor:** main
- [x] 16. Close part 2 (D10); done when it lands and its pull request is open. **Executor:** main
- [x] 17. `core/quantities.py`, `gui/web/settings.py`, `gui/workbench/interface.py:Look`, `gui/workbench/frame.py:look`
  (D4); done when VER-125 (e) in `tests/tier1/core/test_si_units.py`, new, and
  `tests/tier1/gui/test_gui_settings.py` pass. **Executor:** main
- [x] 18. `gui/web/numbers.py`, `forms.py:record_section`, `gui/web/{fields,blocked,misread,study}.py`,
  `suites/served.py`, `io/models.py`'s two refusals of a range, and each text of a concentration or a charge in
  `gui/` (D4); done when VER-125 (f) in `tests/tier1/gui/test_gui_scenes.py`, `test_gui_molecular_side.py`,
  `test_gui_meso_side.py` and `test_gui_study_side.py`, `test_gui_answers.py` and `tests/tier1/api/test_models.py`
  pass. **Executor:** main
- [x] 19. `scenes.py:display_of` and `colours_of`, their callers in `suites/{analysis,meso,molecular}.py`,
  `gui/web/{meso,molview,plane}.py`, `map/view.ts`, `plot/view.ts` (D4); done when VER-125 (g) in
  `tests/tier1/gui/test_gui_analysis_side.py`, `test_gui_meso_side.py`, `test_gui_molecular_side.py` and
  `test_gui_physics_side.py`, (o) in `web/tests/views/map.test.ts`, `test_gui_answers.py`,
  `web/tests/views/plot.test.ts` and `tests/gui/views/test_gui_views_map.py` pass. **Executor:** main
- [x] 20. `gui/workbench/forms.py`, `suites/served.py`, `suites/study.py`'s sweep boxes and `_axis`,
  `gui/web/study.py:axis_paths`, the seven served forms, both `workbench-api.d.ts`, `web/src/frame/Form.tsx`,
  `docs/guide/plugins.md` (D4); done when VER-125 (h) in `tests/tier1/gui/test_gui_physics_side.py`,
  `test_gui_study_side.py`, `test_gui_molecular_side.py`, `test_gui_meso_side.py`, `test_gui_analysis_side.py` and
  `test_gui_scenes.py`, (m) in `web/tests/frame/form.test.ts`, `test_gui_answers.py` and
  `tests/gui/suites/test_gui_{physics,study}.py` pass. **Executor:** main
- [x] 21. The four states under *SI*, `docs/guide/workbench.md`'s settings (D4); done when VER-125 (n) in
  `tests/gui/suites/test_gui_physics.py` and the land's push gate pass. **Executor:** main
- [x] 22. Close part 3 (D10); done when it lands and its pull request is open. **Executor:** main
- [x] 23. The kit over the nine states files, each fault fixed, `docs/design/audit/wp8.16.json` (D1, D8); done when
  the code and review say so, and each test file of a fixed fault passes. **Executor:** main
- [x] 24. The criteria's walk, `docs/design/audit/wp8.16-criteria.md`, QR-16's row of the traceability matrix (D1);
  done when the code and review say so. **Executor:** main
Items 29 to 32 are built before item 25. The reviews of parts 1 to 3 left their points open
([part 1](../../code_reviews/wp8.16-2.md), [part 2](../../code_reviews/wp8.16-3.md),
[part 3](../../code_reviews/wp8.16-4.md)), and they were pulled into part 4 on 24 December 2026 (RUL-8.16-9 to
RUL-8.16-12). They take the next free numbers, so no other item's number moves.

- [x] 29. A difference of two runs draws the pore finely in a large reservoir: `plot/data.py:difference_grid`,
  `scenes.py:difference`, `api/project/exports.py:_map`, `plot/groups.py`, `map/draw.ts:cutsOf`, §5.3.5; done when
  VER-125 (d) in `tests/tier1/gui/test_gui_analysis_side.py` and `tests/tier1/api/test_project_exports.py`,
  `test_gui_answers.py`, `web/tests/views/map.test.ts` and `web/tests/suites/analysis.test.ts` pass. **Executor:** main
- [x] 30. *Copy LaTeX* gives a table that pdfLaTeX takes: `web/plugins/views/chrome.ts:latexText`, the guide; done when
  VER-103 (x) in `web/tests/views/table.test.ts` and `plot.test.ts` passes. **Executor:** main
- [x] 31. The four points of part 3's review: a swept variable's declared unit in Analysis, a variable declared in mM
  under *SI*, a typed colour end on a logarithmic scale, and a quoted number in a Physics box; done when VER-125 (g)
  and (h) in `tests/tier1/gui/test_gui_{analysis,study,physics}_side.py` and `test_gui_answers.py` pass.
  **Executor:** main
- [x] 32. The two points of part 1's review: VER-88 (e) reads a text that reaches a form through a constant, a variable
  or a position, and a refusal of `gui/` quotes a value in plain words; done when
  `tests/tier1/validation/test_error_base.py`, `test_gui_answers.py` and each test of a changed text pass.
  **Executor:** main

> **Outcome — item 29, measured.** `scenes.py:difference` over two analytic runs in a reservoir of 250 nm (a lumen of
> 3.5 nm; P2, no solve; one thread; median of 5): 737,924 cells, 0.030 nm across in the pore and 0.96 nm in the
> reservoirs, where the bound of 10⁶ even cells gave 0.36 nm everywhere. It takes 1.96 s against 2.20 s before with
> 3,218 elements, and 1.75 s against 3.11 s with 1,170, and sends 2.96 MB against 4.02 MB. The dense points of the
> close-up took 14.9 s and 3.8 GB on the coarse mesh until `post/fields.py:_parents` sized its buckets by the points as
> well as by the mesh; the buckets' size alters no value.

> **Outcome — a difference's colours turn on the close-up.** `map_scale` centres a bar on zero only where the values cross
> it, and since item 14 those values are the close-up's. The charged tube's difference of potential over two biases is
> below zero throughout it, −98.94 to −1.059 mV, and 0.015 mV above zero in the reservoir alone, so its map is drawn in
> viridis where it was blue to red. The digest's card `difference` asked the author which a difference should take, and
> the author marked it `change`: a difference is always centred on zero (RUL-8.16-16). `map_scale` takes `centred` for
> it, on the map and in the saved figure, so the example runs from −98.67 to 98.67 mV. The saved figure had stayed
> centred, so the two had differed since item 14. They still give a sign opposite colours by default, blue for a
> positive value on the map and red in the figure, on every map (REV-p973-1).

> **Outcome — item 30, not run through LaTeX.** No `pdflatex` stands in the build's environment, so no copied table was
> compiled. `latex.ts` holds a command for each sign that the texts of `src/nanopnp/` and the recorded answers write, and
> for the whole of Greek. A test reads every recorded table for a sign without one. A script that Latin letters do not
> cover, as a name in Chinese, is copied as it stands and needs LuaLaTeX or XeLaTeX.

> **Outcome — item 31, the units come from the sweep's plan.** A sweep's rows hold numbers alone, and its `plan.json`
> holds the case's variables, which `web/analysis.py:swept_units` reads. The names of a sweep and of its points in the
> tree took a variable's unit from its name too, and read the plan now. A quoted number is read in Molecular's and
> Continuum's boxes as well, and Study writes one in the unit shown.

> **Outcome — item 32, every literal read.** VER-88 (e) reads each literal text of two words or more under `gui/`, so it
> follows no constant to its form. It found 13 texts: seven of the glossary's meanings, Meso's note on a probe, the
> title of a map's layer and four refusals of a programming error, all reworded. Six rows of `STYLE_EXEMPT` name texts
> that no user reads, and a seventh the library's own words that `web/study.py` takes out. The `!r` of 45 quoted values
> is gone, and the console's own output keeps one.

> **Outcome — item 25, seven lines of 125.** 118 lines held, four of them by a ruling. Six were fixed: the style
> sheets' order, kept by a lint rule now; the frame's literal rows, gaps and paddings; two commands under *Plugins*;
> *Save prepared structure* beside *Build* (RUL-8.16-14); the value under the pointer on Analysis's maps (RUL-8.16-13);
> and a script of a 3D revolution's group, refused. The seventh, Lumino's private drag data, stays as a named exception,
> its patch a later chore's (RUL-8.16-15; REV-8.16-3). The largest value that a relative difference's floor counts from is
> kept with the runs, so that a value under the pointer does not sample the map's grid. The list of a box that finds a
> choice by typing had the fault that `a3e05f9` fixed for dialogs, and `web/tests/browser.ts:aim` accepts no press on an
> element's ancestor any more; no other test depended on it.

> **Outcome — item 25's measures, two faults of 203 states.** The whole kit was run again on the code of items 23 to 25
> and 29 to 32 (`docs/design/audit/wp8.16.json`). Two marks failed on Molecular, each by a fault of the page that its
> timing showed or hid. React Aria's announcement of a button that waits outlived the button by up to 7 s (K1), and Tab
> met the heads of a wide table twice where it outran the scroll's own event (K3). Both are fixed (VER-102 (r),
> VER-103 (aa)), and what they reach was measured again. CI's failure of VER-103 (a) was the test's: since item 30 the
> table's chunk imports the module `latex`, which the open *Case* table may ask for.

- [x] 25. The ledger's walk, `docs/design/audit/wp8.16-ledger.md`, `audit-ledger.md`'s status line (D9); done when
  the code and review say so. **Executor:** four `general-purpose` workers on Sonnet at high, one a group of
  sections, read by main
- [x] 26. Compaction checkpoint. **Executor:** main
- [x] 27. The records: each review item of the status line closed or carried, `changelog.d/wp8.16.md`,
  `docs/guide/workbench.md`, `docs/design/workbench.md`'s tools, the phase plan's entry and this plan's Outcomes;
  done when the code and review say so. **Executor:** main
- [x] 28. The digest (`/np-gui publish`) (D12); done when its marks are collected. **Executor:** main

> **Outcome — the cost, against the In brief's estimate.** It was about 5 sessions, 20 to 28 agent hours and about 8
> more touches. As the last land before the ship's records logged it (`usage.py --summary
> claude-happy-thompson-86we2s-part4`, which holds the whole carrying session): 4 sessions, 31 sub-agents, 12.7 agent
> hours, 18 touches; Fable 0.21 M out and 41 M cached, Opus 1.65 M and 320 M, Sonnet 0.15 M and 58 M, Haiku 0.03 M and
> 3 M.

### Verification

VER-125's row lists each assertion; items 1 and 15 amend VER-88 (e) and VER-124 (p). Each file runs as
`uv run pytest <file>` or `uv run just web-test <file>`, a browser file with `NANOPNP_REQUIRE_BROWSER=1`. The one
tolerance, 10⁻¹² relative, is criterion 8's; a concentration's factor is exact.

| Test file | Tier | Identifiers | How it gets its object, and its oracle |
|---|---|---|---|
| `tests/tier1/validation/test_error_base.py` | 1 | VER-88 (e) | A package written to `tmp_path`, one text a site and rule, each found at its line; the installed package gives none |
| `tests/tier1/core/test_si_units.py`, new | 1 | VER-125 (e) | `in_si` called; 1000 and `ELEMENTARY_CHARGE` × 10²⁷ written by hand |
| `tests/tier1/gui/test_gui_study_side.py` | 1 | VER-125 (a), (f), (h) | `plain` on a message built from each dotted path of `case_fields()`; the labels of `label_of`; a `Refusal` built with two lines. The forms of the state `solved`; a study written with an expression, one with a sweep of each form, and a continuum model written to expose an analyte's charge |
| `tests/tier1/gui/test_gui_scenes.py` | 1 | VER-125 (b), (d), (f), (h) | Models and looks built in the test; texts written by hand; `scenes.py:_number` through `colours_of` |
| `tests/tier1/gui/test_gui_{molecular,meso,continuum}_side.py` | 1 | VER-125 (c), (f), (g), (h) | The states `charged-tube` and `pore` that each file boots; the stage's `Artefact.summary` read from the store; the natural answer times the factor; the level the server holds |
| `tests/tier1/gui/test_gui_analysis_side.py` | 1 | VER-125 (d), (g), (h) | The state `solved`; `fluid_box_nm` of the two runs; the natural answer times 1000 |
| `tests/tier1/api/test_project_exports.py` | 1 | VER-125 (d) | The file's `grouped` project, its `pair-difference` group saved; `fluid_box_nm` of the two runs |
| `tests/tier1/gui/test_gui_physics_side.py` | 1 | VER-125 (g), (h) | The state `charged-tube`; the model's stored value |
| `tests/tier1/gui/test_gui_turn.py` | 1 | VER-124 (p) | A `Turn` of its own and threads; the order of the calls |
| `tests/tier1/gui/test_gui_answers.py` | 1 | VER-122 | The recorded answers equal the server's |
| `web/tests/views/{plot,table,molecule,map}.test.ts` | component | VER-125 (i), (j), (k), (o) | The recorded answers of `gallery/solved`, a bar's unit changed in the test for (o); the canvas's pixels; WCAG's contrast formula; the parameters of the read it sends |
| `web/tests/frame/{layout,form}.test.ts` | component | VER-125 (l), (m) | The page at 320 px by `window_.viewport`; the body of the write it sends |
| `tests/gui/suites/test_gui_physics.py` | browser | VER-125 (n) | A server on a copy of the fixture project with `units: si`; the model's file read from disk |
| `tests/gui/states/` | browser | VER-78 (a) | Each state of the states files, the four new ones among them, loads |
| `.claude/scripts/gui/kit.cjs`, a kept script | none | Criterion 4 | Every state of the nine files; K1, K2, `cut`, `words`, K3 and K11 met |

D4's *every box* has one assertion a point of failure in (h): each box whose case path
is a concentration, walked over every served form of the three states and found by its path, not by the unit it names,
so that a box served without one fails; each value of a sweep's list; a text that is no number; the number sent as no
text; each of the four readers of a bare number; and a charge edit's value in Molecular and in Study. A level's box is
(g)'s.

### Out of scope

- An empty or unbuilt state's next action and the guided route: WP8.17. The composer's chips: WP8.18.
- The measure on a graphics card: the chore of REV-258.
- A person with a screen reader (QR-10's observer): the author's.
- The command line's and the library's figures and tables under *SI*: the author's, by a later ruling; RUL-8.16-1
  keeps them in their units.
- A plugin's own field in M that its own write reads as a bare number: the plugin's, said in `docs/guide/plugins.md`
  by item 20.
- REV-8.15-2's measure on the big project again: WP8.19, the close, which runs the mark `big`.

### Open questions

None.
