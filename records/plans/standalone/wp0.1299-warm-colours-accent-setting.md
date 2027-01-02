# WP0.1299 — Warm colours and an accent setting

**Status: delivered, 2 January 2027; the merge takes `v0.11.0-alpha.2` where no other package merges first.** Drafted and completed by one helper on Opus 5.6 at `xhigh`, as recommended. The
findings of [its review](../../code_reviews/wp0.1299.md) were fixed by a helper on Fable 5.2 at high. It inherits
[the intake of the Monograph bundle](../sessions/monograph-intake.md).

**Delivered**, in two linked pull requests. Warm neutral colours in both themes of the workbench, the setting *Accent
colour*, three shipped fonts, and the mockup's surfaces, tools and dialogs (QR-16, WB-20, WB-21, WB-27, WB-171, WB-172;
VER-159, new; VER-102 and VER-103, amended; REV-15.03-2 closed). The logo, the documentation site, its figures and
explainers and the guide's nine pictures take the same neutrals. No result or project file changes.

Later packages inherit these constraints. A colour that a screen draws is a token of `docs/design/tokens.css`, and
VER-159 holds its pairs. Amber is held to contrast alone. A number that holds a thin space or a raised minus takes it from
Inter, which `--font-num` names second. A user's own theme keeps its old colours. Evidence:
[the audit](../../design/audit/wp0.1299.json) and [the round of pictures](../../design/warm-colours).

This package has no phase plan above it: the author's ruling sets its scope. `SPECIFICATION.md` governs; every
identifier here is a pointer into it, and where they disagree the plan is wrong.

## In brief

**What changes.** Warm neutral colours replace the workbench's cool greys in both themes. One surface runs through the
window, parted by thin lines, and dialogs look like frosted glass. Names are in a book typeface, and labels and numbers
in a typewriter-like one. A new setting changes the violet accent to amber. The logo, the documentation and its figures
take the same neutrals. No result or project file changes. A map saved as a picture is always in the light colours.

**Cost.** About 4 sessions, 18 to 27 agent hours and 12 times you act, from Phase 8's means of 1.7 sessions, 8.1 hours
and 11.6 touches a package. The program grows by about 0.6 MB of fonts. It arrives as two linked pull requests.

**What could go wrong.** A text could be hard to read: a test checks every pair of colours, and every screen is
measured. A number could be cut off in its new typeface: that measure lists each one. Amber lies close to the warning
colour, most of all under red-green colour blindness, so each warning keeps its sign and its word. Themes that you made
before keep their old colours, and no setting brings the old look back.

**Your call.** Two choices were made for you, as you asked. Should amber bring an ochre warning colour?
*Recommendation:* yes, because it still reads as a warning; the pictures show an olive beside it. May the program ship
fonts under the SIL Open Font Licence, which is new to it? *Recommendation:* yes, because it asks only that each font
keeps its licence, and the documentation's figures already use Inter under it.

> **Outcome — what the package took.** Measured by `usage.py --summary` before part 2 was made ready, against the
> estimate of 4 sessions, 18 to 27 agent hours and 12 times the author acts. Each build branch keeps a log. Part 2's
> holds the carrying session's whole total, part 1 included, and part 1's alone holds the first session (1 session, 0
> sub-agents, 1.1 agent hours, 7 touches; claude-sonnet-5-6 0.13 M out, 27 M cached). Together that is 4 sessions, 39
> sub-agents, 9.0 agent hours and 15 touches.
>
> - Measured (plan/warm-colours-accent-setting-part2): 3 sessions, 39 sub-agents, 7.9 agent hours, 8 touches;
>   claude-fable-5-2 0.12 M out, 24 M cached, claude-opus-5-6 0.47 M out, 54 M cached, claude-sonnet-5-6 0.67 M out,
>   127 M cached

## The request

The author's words, in the session of 1 January 2027:

> Perform an intake of the content in the `future-directions` branch (not to be merged), so we can determine what and
> how to incorporate it into the main project plan. The branding and design part goes first.

> Violet, with amber under a switch. Accent color should be a setting under appearance.

Asked "Shall I start the branding package now?": "Yes you may." Asked for it to be carried: "Please start it as np-carry
in a subsession". Added while the plan was drafted:

> Can you also add other design features from the monograph mockup, particurly to make it equally timelessly futuristic?

After the draft's three questions were answered (RUL-0.1299-1 to RUL-0.1299-3):

> Run the package autonomously from here.

**What that instruction does here.** Where a later step would put a further choice to the author, it takes its own
recommendation and records it as *decided by the plan, under the author's instruction*, which is no ruling. A step still
asks where a choice would change one of the answers already given, or cannot be undone.

## Scope

Ruled by the author (RUL-0.1299-1, RUL-0.1299-2).

**It delivers:**

1. Warm neutral colours in both themes of the workbench, with today's violet accent and status colours.
2. *Accent colour*, violet or amber, in *Appearance and accessibility*.
3. The mockup's look, as far as today's layout carries it: one surface parted by thin lines, tools without frames,
   rounder corners, dialogs of frosted glass, a serif for names and titles, and a monospaced face for section labels and
   numbers.
4. The three fonts of that look, shipped with the program. WB-21 says that Inter ships, and nothing ships it today.
5. The same neutral colours in the logo, the banners, the documentation site, its figures and its explainers, and the
   guide's nine pictures taken again.

**Completion criteria:**

1. Every shipped pair of colours meets WCAG 2.2 AA in both themes with both accents (VER-159 (a), (b)).
2. The violet accent stays apart from warning and error under simulated colour blindness (VER-159 (c)).
3. A chosen accent is drawn by the page and by each open view at once, and holds after a reload (VER-102 (e)).
4. A saved picture is still drawn on white, in the shipped light colours whatever theme is chosen (VER-103 (x)).
5. Every state of the nine states files, the shared views' among them, meets K1, K2 and `cut` in both themes, recorded
   in `records/design/audit/wp0.1299.json`.
6. One round of pictures is published for the author. The build does not wait for marks and hands back no `MARKS`. A
   *change* that the author marks, and says is in, before the ship's report is built or recorded.
7. `brand.py --check`, `figures.py --check` and `design_md.py --check` pass.

**Why a package.** It is no chore, because it held decisions for the author and takes more than one session. It is no
phase's work: Phase 16 makes figures, and the author wants the colours settled before it is planned.

**Overlap.** No other package is open on these files. Pull requests #1293, #1210 and #1209 update dependencies and touch
none of them, so they may merge before or after. Phases 12 and 16 plan their next packages on the result.

## Execution brief

It discharges VER-159 and the gap that the intake found in WB-21. It amends QR-16, WB-20, WB-21, WB-27, §2.6's NOTE on
the front end, VER-102 and VER-103, and closes REV-15.03-2. It depends on nothing open.

### Decisions

| Decision | Choice | Why/source |
|---|---|---|
| D1. Scope | The scope above | RUL-0.1299-1; ruled by the author |
| D2. The default colours | The guide's neutral tokens alone: `bg`, `panel`, `line`, `control-edge`, `ink`, `muted` and the canvases' grounds and inks. Two differ from the guide: the dark `control-edge` is `#767982`, and a plot's ground is the window's. A saved picture takes the shipped light colours on white, under a theme of the user's own too | The guide's edge is 2.82:1 on the violet selection, below the 3:1 of WB-24; one surface needs one ground; WB-26 asks for a saved picture on white with a colour bar outlined at 3:1, which a user's dark colours do not give, and a saved plot is so today; violet ruled by the author (RUL-0.1299-4) |
| D3. What amber changes | `accent`, `accent-ink`, `focus`, `sel` and `warn`, at the guide's values. The round shows an olive warning beside the ochre one | The smallest set that an accent reaches. Today's warning is 4.4 from amber, and the ochre 7.3; decided by the plan, under the author's instruction |
| D4. A theme of the user's own | Its own accent wins. *Accent colour* is then held and says so, and the page draws no amber: what such a theme leaves out is its base's, in violet. A theme that sets no accent takes the setting. *Duplicate this theme* copies the accent that is shown | RUL-0.1299-3; ruled by the author. A theme that holds `accent` and few other colours would else be drawn half in amber while the setting is held, so what it leaves out is decided by the plan |
| D5. How the accent is set | A user setting `accent`, drawn by `data-accent` on the root over blocks of `tokens.css`, and read by `theme.shipped(accent)` on the server | Theme, density and spacing work so, and T8 and AI13 keep a look with its user; decided by the plan |
| D6. The look | Surfaces, glass, serif and monospaced type, as *Implementation details* gives them. What is drawn inside a picture, such as an axis's ticks, stays in Inter, and so does a number within a sentence. No setting brings the old look back | RUL-0.1299-2; ruled by the author. The limits are decided by the plan: a picture's text is measured as it is drawn and matches the figures, and two faces within one sentence are restless |
| D7. Chrome warms, data does not | In figures, logo and explainers the neutral colours change. A colour that names an ion, a side, a term, a status or a value keeps its value, and so do the maps' ramps. The grey of what is not picked on a map warms, and a layer's default tint stays | Warming a ramp would change how a result reads, and the tint is a value of the project's file; decided by the plan |
| D8. The fonts | Inter, JetBrains Mono and Newsreader as unmodified files in `web/vendor/fonts/`, under the OFL-1.1, which a new NOTE of CON-09 admits for a font of the front end | A vendored file adds no package to update, as KaTeX and Mol* are kept. No ruling names the licence: the site's figures already take Inter under it (§2.6's NOTE on the documentation's scripts), and the In brief tells the author; decided by the plan, under the author's instruction |
| D9. The checks | VER-159, and K1, K2 and `cut` over every state of the nine states files. Amber is held to contrast alone. The round is published once, and the build goes on without waiting for its marks | 10 is five times the distance that is barely visible, and the least measured is 17.8. A glyph and a word tell each status (WB-20); decided by the plan, the last choice under the author's instruction |
| D10. Builders | Stretch 1 (items 1 to 3), stretch 2 (items 4 to 7), stretch 3 (items 8 to 10) and stretch 4 (items 11 to 15): Sonnet 5.6 at high | Screens, wording, documentation and drawing over designs already built, and each clause amended for the stretch's own behaviour; decided by the plan |
| D11. Lanes | Serial | By the author, at the package's start |
| D12. Delivery | A stack: part 1 (items 1 to 10: the workbench), part 2 (items 11 to 15: the logo, the documentation and the pictures), bottom to top | RUL-0.1299-1; ruled by the author (RUL-p986-1) |

> **Outcome — the light warning under amber is the olive.** The marks of round 2 chose `#5f5200` over D3's `#7a5400`
> ([the review](../../design/reviews/2027-01-02-warm-colours.md)). The dark theme keeps `#e8c454`. For protan vision the
> olive is nearer the error colour than the ochre, 3.2 against 5.2 in OKLab times 100. It stays, under the author's
> autonomy ([code review wp0.1299-6](../../code_reviews/wp0.1299-6.md), finding 3).

### Grounding

Checked at `f3ddd8f12`, and the fonts and numbers at `876dde4d5`. Distances are in OKLab times 100; colour blindness is
Machado et al. (2009) at full severity on linear RGB, which gives the intake's table again. The look was tried as styles
laid over the built workbench in the state `solved`, in both themes. What the review's fixes added was checked at
`dd4188b01`.

- **D2.** `docs/design/tokens.css` declares each dark colour twice, in the `prefers-color-scheme` block and in
  `:root[data-theme="dark"]`. With the values of *Implementation details*, the least text contrast is 4.60:1
  (`code-comment` on `sel`, light) and the least edge 3.16:1 (`control-edge` on `sel`, dark).
- **D2, canvases.** `BACKGROUNDS["near-black"]` in `gui/workbench/suites/molecular/read.py` is a second copy of
  `--canvas-3d`. `#0d0f13` is also a literal, `NEAR_BLACK`, in `test_gui_molecular_side.py` and in
  `web/tests/suites/molecular.test.ts`, and stands in 23 recorded answers.
- **D2, saved pictures.** `web/plugins/views/map/words.ts:inLight` sets `data-theme="light"` while the tokens are read
  and the furniture is painted, and `acts.ts:savePicture` fills the picture with `--canvas-plot`. Once that token is not
  white, neither is a saved map (WB-26). `inLight` leaves `data-user-theme` in place, so a user's own theme colours the
  saved map even today: on white, a copy of the dark theme would leave the colour bar's outline at 1.2:1 and the contours
  at 2.2:1. Nothing redraws on a change of the root's attributes. A plot is safe: it is saved in
  `plot/axes.ts:SAVED_COLOURS`.
- **D2, comments.** Most tokens carry a measured ratio in a trailing comment, which `design_md.py` copies into
  `DESIGN.md`'s *Role* column, and `--check` compares the copy alone. The new values change each: `--control-edge` would
  still say 3.9:1, 3.6:1 and 3.2:1 where it has 4.81:1, 4.49:1 and 4.21:1.
- **D3.** From amber to warning in the light theme, for normal, protan and deutan vision: today's `#8a5200` 4.4, 0.9,
  1.5; the ochre `#7a5400` 7.3, 0.3, 3.4; the olive `#5f5200` 12.1, 1.9, 7.4, at 6.6:1 or more. In the dark theme
  `#e8c454` is 9.2, 9.6, 7.7. Amber to error in the light theme is 7.3, 4.9, 0.5, which no warning changes.
- **D4.** `theme.py:duplicate` writes every colour of its source, so a theme made in the settings sets its own accent.
  A file written by hand may hold some colours only: `shown.py:chosen_theme` lays them over its base's shipped ones,
  and `theme.py:css` writes a rule for those alone. Under `data-accent="amber"`, a theme that sets `accent` alone would
  so keep amber's `focus`, `sel`, `accent-ink` and `warn`. The theme's rule, `:root[data-user-theme="…"][data-theme]`,
  has the specificity of an accent's dark block and comes later in the head (`state.ts:setTheme`), so a colour that a
  theme sets wins over an accent's; a theme that sets `warn` and no `accent` rests on that order.
  `views.py:_setting_held(id)` holds a setting by its id alone; its two callers, `frame/settings.py:setting` and
  `shown.py:listed_settings`, both have the settings to pass. `main.tsx:applySettings` has the chosen theme's answer,
  `views.py:ThemeView`, beside the settings.
- **D5, server.** `theme.py:_shipped` reads the two blocks by `text.index`, and only `#rrggbb` values.
  `:root[data-theme="dark"][data-accent="amber"]` contains the dark block's opener, so each opener is searched with its
  brace. `shown.py:chosen_theme` and `frame/settings.py:duplicate_theme` need the accent. `design_md.py:BLOCKS` matches
  whole lines and passes over a block that it does not name.
- **D5, page.** `main.tsx:applySettings` sets `data-density` and `data-spacing`. The four views redraw on the topic
  `theme`, which `state.ts:setTheme` emits only where the theme or the user's rule changed, so an accent alone would
  leave a map's outline in the old colour. The plugins' interface is unchanged.
- **D5, records.** `test_gui_settings.py:CHANGED` needs a value for each setting. 19 `settings.json` files under
  `web/tests/answers/` hold the list. `route.test.ts`'s VER-126 (l) measures the tokens under the dimming.
- **D6, surfaces.** `frame.css` fills the title bar, the panes, their footers and the bottom panel with `--panel`, and
  `views.css:.np-views` and `host.css:.lm-DockPanel-widget` do so for the views. `.np-Separator` paints its whole 4 px
  (`App.tsx:SEPARATOR_PX`). What marks a thing by `--bg` on a panel vanishes on the new ground. In `frame.css` three
  rules mark so at rest, `.np-GroupRow`, `.np-TableRow:nth-child(even)` and `.np-Switch-track`, and four under the
  pointer or while open: `.np-Button[data-hovered]`, which a `.np-Quiet` button with its clear edge shares,
  `.np-Tree [role="row"][data-hovered]`, `.np-MenuButton` and `.np-TableFold[data-hovered]`.
  `.np-TableRow:nth-child(even) .np-Quiet[data-hovered]` is their counterpart, `--panel` on a `--bg` row. Sixteen more
  rules fill with `var(--bg)`: in `host.css` (three, besides `body`), `assistant.css`, `sent.css`, `console.css`,
  `study.css` and `views.css`, and in the styles that `views/table/look.ts` and `views/chrome.ts` write. A switch's
  track stands in a dialog too (`Dialogs.tsx`), which keeps `--panel`, so a mark of `--panel` would vanish there as one
  of `--bg` does on a pane.
- **D6, masks.** Three rules of `frame.css` hide what lies under them, so each must be opaque and of its ground's
  colour: `.np-RowMenu::before`, which lays the row's colour over the end of its name, `--panel` at rest and `--bg` under
  the pointer; the first gradient of `.np-Rail > .np-RailScroll`, which hides the line under the pane's head; and
  `.np-RouteBody`'s, on the route's card.
- **D6, tools.** `views.css` gives each button of a strip a 3:1 edge. Its icon is drawn in `--ink`, which meets WCAG 2.2
  1.4.11 without the edge. A fill alone under the pointer is about 1.2:1. A pressed tool is marked by `--sel` and an
  inset `box-shadow`. `shoot.cjs:checkPage` takes as a selected item's marker a border, an outline or a fill alone
  (`edge`, `sideEdge`), and as an unselected control's its edge, or its fill where it has none. On `--bg`, `--sel` is
  between 1.05:1 and 1.37:1, and `--accent` 5.50:1 or more, in each theme with each accent. The tab in front is marked
  by a border today.
- **D6, glass.** `.np-Palette`, `.np-Sheet`, `.np-Ask`, `.np-Popover` and `.np-views-menu` write their own shadows, and
  so do `.np-Notice`, `.np-InfoBox`, `.np-RouteCard` and `.np-Drawer`, each with an edge of `--control-edge`. At 92%
  over flat black or white the least text contrast is 4.84:1 and the least edge 3.21:1; at 88% the edge is 2.81:1.
  `shoot.cjs:checkPage`'s `parse` reads `rgb()` and `rgba()` alone. In Chrome a `color-mix(in srgb, …)` computes to
  `color(srgb r g b / a)`, its channels from 0 to 1 and no alpha where it is opaque, so `background` would pass over the
  glass and measure a dialog's text on the scrim behind it, `#b6b5b1` in the light theme, where the quiet text is
  3.40:1. Once `parse` reads that form, `background` blends the glass with the elements that contain it, not with what
  lies behind it, so VER-159 (b) holds the worst case.
- **D6, serif.** At 16 px the head of Region shows *charged-tube* whole and the head of Overview cuts it. At 14 px no name
  that was tried is wider than today's 13 px Inter.
- **D6, numbers.** `frame.css` sets `.np-Num` and `.np-Number > .np-Input` in `--font-ui` on purpose (WB-21), and
  `views/table/look.ts:.np-views-num` and `plot.css:.np-views-plot-table` inherit it. A form's built value is a line of a
  row, `FormTable.tsx:.np-TableLine`, which also holds sentences. JetBrains Mono's figures are narrower than Inter's
  tabular ones, and its stop and letters are wider: `71.37 nm²` takes 4.98 em against 4.97, and `−4.165 × 10⁻¹⁶` 8.23
  against 7.24. The question to the author called the face wider throughout, which holds for powers of ten alone. Of the
  495 lines in the recorded answers, 172 are one number: the times sign stands between two thin spaces, U+2009, and a
  degree sign follows with no gap (`10.00°`, WB-21). `3.5.1`, a version, and `0 M to 5.3 M`, a range, are lines too.
- **D7, figures.** `plot/style.py`'s palettes are read by `docs/scripts/` alone, so no figure that a user saves changes.
- **D7, explainers.** The guide's box, `#f3f1ec`, leaves `term_1` and `term_2` at 4.38:1 and 4.39:1, below the 4.5 that
  `docs/design/figures.md` states; `#f7f5f0` gives 4.54:1 or more. A change of the dark `paper` or of `solid` changes
  `sweep.py:_look`, so `voltage-sweep*.svg` is drawn again after `explainers.py fetch`, which took in 80 files from a
  cloud session.
- **D7, site.** On `#f3f1ec`, Material's own code colours are thought to fall to between 4.37:1 and 4.55:1. Those values
  are from memory, as no installed file holds them. The workbench's `--code-*` tokens hold 4.91:1 or more there.
- **D7, ramps.** `geometry.py:_DIVERGING` and `_DIVERGING_DARK` stay. The dark middle stands 1.4:1 above the new canvas.
- **D7, greys.** `map/draw.ts:RECEDING`, the grey of what is not picked, is `#d8d8d8` and `#4a4d55`: 1.43:1 and 1.93:1
  on today's canvases, and 1.26:1 on the new light one. `NEUTRAL`, `#b9bcc2` in `gui/web/molview/tables.py` and
  `gui/web/layers.py`, is also the default of `io/project.py:Layer.tint`, and is drawn on the 3D view's near-black.
- **D8.** JetBrains Mono 2.304 has neither U+207B, the raised minus, nor U+202F, the narrow space, and Inter 4.1 has both,
  so `--font-num` names Inter second. Newsreader's Latin file has no Greek, which falls back to Georgia or the system's
  serif. `build.mjs` copies `web/vendor/katex/` by hand, and `vitest.config.mjs:FILES` serves it to the component tests.
  `test_gui_server.py:test_con09_the_vendored_libraries_are_unmodified` is parametrised over `molstar` and `katex`
  alone. For each it asks that the sha256 of every file, less `NOTICE.md` and each `LICENSE*`, stands in the folder's
  `NOTICE.md`. `src/nanopnp/THIRD-PARTY-LICENSES.md`, the installation's licence notice (CON-11), has a row for each of
  the two, and no test asks for a front-end library's row. This machine has Inter and JetBrains Mono installed, and a
  runner may not. A font is fetched by the browser and not by the page's `fetch`, which alone `page.ts:openPage` stands
  in for, and `openPage` returns once the page is ready. `main.tsx:start` awaits `store.start()`, then asks for the
  listing, a request that `server.pending()` counts, draws the suites' bar from it, and mounts the first view in
  `showSuite`.
- **D8, `DESIGN.md`.** It prints `--font-num`, `--radius` and the sentence on fonts of `design_md.py`, and no test or
  gate runs `design_md.py --check`.
- **The round.** Without `--kit`, `render_workbench.py` shoots its `layouts` and `boards` alone, whose views are
  stand-in pictures with a form: no strip of tools, no built value and no suite's own pane. `--kit <out> --states <file>
  --shots <dir>` writes `frame-<state>-<theme>.png` for each state, so two files' states of one name need two folders.
  The `MARKS` of `np-carry/SKILL.md` waits for the author's word that the marks are in.
- **Pictures.** No script takes `docs/guide/img/workbench-*.png`. They were shot from plain servers at 1440 × 900 in the
  light theme ([WP8.17's Outcome on item 18](../phase-8/wp8.17-the-guided-route-and-the-full-guide.md)), and again in
  commit `3138a83e2`.
- **Placeholders.** `frame.css` has the rule that REV-15.03-2 asks for on `.np-Input` alone. The table's filter box
  (`views/table/view.ts`) has another class, and `shoot.cjs` measures no placeholder.

### Implementation details

**Item 1, the tokens.** Each value that is not named here stays.

| Token | Light | Dark, in both dark blocks |
|---|---|---|
| `--bg`, `--canvas-plot` | `#f3f1ec` | `#101114` |
| `--panel` | `#faf9f5` | `#181a1f` |
| `--line` | `#dcd7cc` | `#2b2d34` |
| `--control-edge` | `#736e65` | `#767982` |
| `--ink`, `--canvas-plot-ink` | `#1a1917` | `#eceae4` |
| `--muted` | `#5c5951` | `#a3a098` |
| `--canvas-3d`, `--canvas-3d-ink` | `#101114`, `#eceae4` | not set, as now |

- `inLight` also takes `data-user-theme` off the root, so that the shipped light colours apply, and sets
  `--canvas-plot: #ffffff` and `--canvas-plot-ink: #1a1917` on the root's own style, which wins over every rule. It puts
  all three back where it gives the theme back. `data-accent` stays as the page has it.
- `SAVED_COLOURS` becomes `#ffffff`, `#1a1917` and `#dcd7cc`, and the fallbacks of `plot/axes.ts:colours` and
  `revolved/view.ts` the light values above. `GREY` becomes `#bcb8ae` and `#6d7078`, and `map/draw.ts:RECEDING`
  `#cfcbc1` and `#43454c`, which keep its step from the ground at 1.43:1 and 1.97:1. `NEUTRAL` stays.
  `BACKGROUNDS["near-black"]` and both `NEAR_BLACK` become `#101114`. The copies in
  `.claude/scripts/gui/digest.tpl.html` take the same neutrals.
- Each ratio in a trailing comment of `tokens.css` is measured again with the function of
  `test_gui_theme_colours.py`, in violet, and rewritten; item 2 does so for a comment that it writes. `DESIGN.md` is
  then built again.
- Before the first edit, shoot today's screens for the round's *before* crops into `B`,
  `"$(git rev-parse --git-common-dir)/np-wp0.1299-before"`. For each of `frame` (`layout-a`, `settings`, `new-study`),
  `continuum` (`region`), `analysis` (`map`), `molecular` (`view`), `study` (`overview`) and `gallery/views` (`map`), run
  `uv run python .claude/scripts/gui/render_workbench.py --kit B/<suite> --states .claude/scripts/gui/<suite>.states.json
  --state-ids <ids> --only cut --shots B/<suite>/shots`, and copy each PNG into `B/all/` with its states file's name
  before its own, as `views-frame-map-light.png`. A run that would take over 4 minutes, as `molecular`'s first, is a
  `RUN`.
- VER-159's matrices, rows first, on linear RGB and clipped to [0, 1]. Protan: 0.152286, 1.052583, −0.204868; 0.114503,
  0.786281, 0.099216; −0.003882, −0.048116, 1.051998. Deutan: 0.367322, 0.860646, −0.227968; 0.280085, 0.672501,
  0.047413; −0.011820, 0.042940, 0.968881. The test reads the glass's share of `--panel` from `tokens.css`.

**Item 2, the accent.** Three blocks follow the dark ones in `tokens.css`, each with the five tokens of D3:

- `:root[data-accent="amber"] {` with `#9e4808`, `#ffffff`, `#9e4808`, `#f5ebda` and `#7a5400` for `accent`,
  `accent-ink`, `focus`, `sel` and `warn`;
- inside the media query for dark, `:root[data-accent="amber"]:not([data-theme="light"]) {`, and after it
  `:root[data-theme="dark"][data-accent="amber"] {`, both with `#e2a04f`, `#18140d`, `#e2a04f`, `#2a2319` and `#e8c454`.

The setting stands after `theme`: `"accent"`, *Accent colour*, "Colour of selections, buttons and links. Amber looks
more like the warning colour than Violet does.", keywords `accent`, `violet`, `purple`, `amber`, `orange` and
`highlight`, scope `user`, default `"violet"`, choices *Violet* and *Amber*. `_setting_held(id, settings)` answers "Set
by your theme. Your choice here is used only with themes that have no accent colour of their own." for `accent` where
the chosen theme is the user's and its own `colours` hold `accent`. `shipped`, `load` and `duplicate`'s callers take the
accent, `"violet"` by default. `ThemeView` gains `accent`, the accent that the page draws with the chosen theme:
`"violet"` where the setting is so held, and the setting's otherwise. `chosen_theme` lays the theme's colours over
`shipped(<that accent>)`'s. `applySettings` passes it, or the setting's where no theme is chosen, to `setTheme(chosen,
user, accent)`, which sets `data-accent` for `"amber"`, removes it otherwise, and compares the accent before it returns
early. Record the answers folder by folder with `uv run just web-answers <suite>/<state>`, so that no command runs over
4 minutes.

**Item 4, the fonts.** `web/vendor/fonts/` holds these files, a `LICENSE.<name>` for each family and a `NOTICE.md` of
KaTeX's form, which gives each file's whole sha256. Each has its weights from its file.

| File | Source | sha256 begins |
|---|---|---|
| `InterVariable.woff2` (352 kB) | npm `inter-ui` 4.1.1, `variable/` | `693b77d4f32e` |
| `JetBrainsMono-Regular.woff2`, `-Medium.woff2` (186 kB) | The release 2.304 of `JetBrains/JetBrainsMono`, `fonts/webfonts/` | `a9cb1cd82332`, `086c48dfbea9` |
| `newsreader-latin-wght-normal.woff2` (62 kB) | npm `@fontsource-variable/newsreader` 6.0.3, `files/` | `d04b5b6a9344` |

- The `@font-face` rules stand in a new `web/fonts.css`, with `font-display: block`. `index.html` links it before the
  tokens; `build.mjs:copyShared` copies it, the folder to `fonts/` and the licences to `licences/`. `vitest.config.mjs`
  serves both, and `mount.ts:dress` and `page.ts` link the sheet. `.gitattributes` keeps the folder's bytes.
- `main.tsx` awaits `document.fonts.load` for each family, with `store.start()`, and goes on where one fails.
- `"fonts"` joins the parameters of `test_con09_the_vendored_libraries_are_unmodified`.
  `src/nanopnp/THIRD-PARTY-LICENSES.md` gains a row of KaTeX's form for each family: its version (for Newsreader, its
  package's), OFL-1.1, `nanopnp/gui/workbench/static/fonts/`, its licence text `licences/LICENSE.<name>`, and
  `web/vendor/fonts/` with its `NOTICE.md`.
- VER-159 (e) has a file of its own, `web/tests/frame/fonts.test.ts`, because it holds the page's start. It replaces
  `document.fonts.load` with one that waits for the test and then calls the browser's own, and starts
  `openPage("panes/charged-tube")` without awaiting it. It waits until the three families were asked for, the page's
  hook names the project, and no request has been in flight for two frames. A page that did not wait for the fonts has
  by then asked for the listing, which is a request, and drawn the suites' bar. So the test asserts that the bar holds
  no `.np-Suite`, the dock no `.lm-DockPanel-widget` and the body no `data-ready`. It then lets the fonts load, awaits
  the page, and asserts that `document.fonts` holds a loaded face of each family and that every `.woff2` in the page's
  resource timings has the page's origin.
- `--font-num` is `"JetBrains Mono", "Inter", ui-monospace, Menlo, Consolas, monospace`, and a new `--font-display` is
  `"Newsreader", "Iowan Old Style", Georgia, serif`.

**Item 5, the type.**

- **Serif:** `.np-PaneHead`, `.np-HeadName` and `.np-DialogTitle` at `--text-lg`, `.np-StartHead` at its size, each at
  weight 450. Where item 8's `cut` lists a pane's head, both head classes take `0.875rem`.
- **Monospaced labels:** `.np-SubHead` and `.np-SectionHead`, at weight 500.
- **Monospaced numbers:** `.np-Num`, `.np-Number > .np-Input`, `.np-Headline`, `.np-views-num` and its box, and the
  number cells of `.np-views-plot-table`. A line of `.np-TableLine` takes `np-Num` where its whole text is one number with
  at most a unit, as a function `isNumber` in `web/src/platform/words.ts` tells by
  `^−?(\d+(\.\d+)?(\u2009×\u200910[⁻⁰¹²³⁴-⁹]+)?|10[⁻⁰¹²³⁴-⁹]+)(°|\u202f[A-Za-zµμΩÅ%°][A-Za-zµμΩÅ°⁻⁰¹²³⁴-⁹/·]*)?$`.
  A unit that it does not know leaves its line in Inter. `form.test.ts` asserts it true for `0°`, `10.00°`, `1047`,
  `10⁻⁴`, `71.37 nm²`, `100.0 %`, `−4.165 × 10⁻¹⁶` and `1.568 × 10⁻¹⁸ e`, and false for `3.5.1`, `0 M to 5.3 M`,
  `0.001354° of 1° allowed`, `5.000 pm, 5.000 pm`, `1.2 nm below the membrane` and `6 elements`, each with U+202F before
  a unit and U+2009 around a times sign, and that a drawn line of each kind has and lacks the class. The readout under a
  view, the assistant's text and every picture stay in Inter.

**Item 6, the surfaces.**

- The title bar, the panes, their footers, the bottom panel, `.np-views` and the dock take `--bg`, and so does a rule
  that fills the whole of a column or a view: `.np-Assistant`, `.np-sent`, and `.np-library-matrix` with its two sticky
  cells. Cards, boxes that are typed in, buttons, menus and dialogs keep `--panel`.
- New tokens: `--radius` 8 px, compact 4 px; `--radius-float` 12 px, compact 8 px; `--glass:
  color-mix(in srgb, var(--panel) 92%, transparent)`; `--line-float: color-mix(in srgb, var(--ink) 22%, transparent)`;
  `--shadow-float` `0 12px 32px rgb(26 25 23 / 0.14)`, dark `0 16px 44px rgb(0 0 0 / 0.52)`; and two fills that show
  on a pane and in a dialog alike, `--tint: color-mix(in srgb, var(--ink) 4%, transparent)` and `--hover`, the same at
  8%, which `library.css` already names. The tint stands 1.08:1 from either ground, as `--bg` does from `--panel` today,
  and the least of the text, the accent and the statuses on either fill is 4.61:1.
- **Marks at rest** take `--tint`: `.np-GroupRow`, `.np-TableRow:nth-child(even)`, `.np-Switch-track` and `look.ts`'s
  `tr[data-even]`. The two `pre` of `assistant.css` and `sent.css` and the two boxes of `look.ts` take `--panel`.
- **Marks under the pointer or while open** take `--hover`: the four of `frame.css` that *Grounding* lists,
  `.lm-TabBar-tabCloseIcon`, `.np-TabMenu`, `.np-console-fold`, `.np-console-button`, `.np-views-icon-button` and
  `.np-views-next`. `.np-TableRow:nth-child(even) .np-Quiet[data-hovered]` goes, because `--hover` shows on a tinted
  row. The three rules of `study.css` stay, as the map's ground already is `--bg`.
- **A mask stays opaque.** `.np-RowMenu::before` takes `--bg` at rest and
  `color-mix(in srgb, var(--ink) 8%, var(--bg))` under the pointer, and the first gradient of `.np-RailScroll` takes
  `--bg`. `.np-RouteBody`'s keeps `--panel`.
- `.np-Separator` is clear, and its `::after` draws a 1 px line of `--line` in its middle, `--accent` under the pointer
  and the focus. `#workspace` has no inset, and the dock no border. A tab has no fill and one border alone: the tab in
  front has `border-bottom: 2px solid var(--accent)`, because the measure reads a top border first. The lines under a
  view's strips go.
- A strip's button has a clear edge and ground. Under the pointer, the focus and while its menu is open it takes the
  edge `--control-edge` with `--hover`. A pressed one keeps its `--sel` fill and takes
  `border-bottom: 2px solid var(--accent)` in place of its inset shadow, because the measure counts a border and no
  shadow.
- `shoot.cjs:checkPage`'s `parse` also reads `color(srgb r g b)` and `color(srgb r g b / a)`, its channels times 255,
  so that K2 measures on the glass, on the two fills and on a mask.
- The five floating classes of D6 take `--radius-float`, `--glass`, `--line-float` and `--shadow-float` with
  `backdrop-filter: blur(18px)`, and so does `.np-InfoBox`, with `--radius` for its small box. `.np-Notice` and
  `.np-RouteCard` take them without the glass and keep `--panel`: a blur over a moving 3D view is drawn again with each
  frame, and the card's own mask is opaque. `.np-Drawer` holds the panes, so it takes `--bg`, `--line-float` for its
  edge and `--shadow-float`, with neither glass nor rounder corners. Under `prefers-reduced-transparency: reduce` and
  `forced-colors: active`, `--glass` is `var(--panel)`.

**Item 9, the round.** At most 4 *feel* cards (Continuum dark and Analysis light in violet, Molecular dark and Study light
in amber) and these *detail* cards: the ochre warning beside the olive, a dialog, a strip's tools, a separator, a pane's
head, a built value, and *Accent colour* free and held. `earlier.render` is item 1's `B/all`, and a card's `before`
names its shot there with a `region` in pixels: `frame-frame-new-study` for the dialog, `views-frame-map` for the tools,
`frame-frame-layout-a` for the separator and the head, `continuum-frame-region` for the built value and
`frame-frame-settings` for the setting, each with its theme. The two cards of the warning have none. The olive is shown
in a theme of the user's own: duplicate the light theme under amber, then write `warn` `#5f5200` with
`frame/theme-colour`.

**Item 11, the logo and the site.**

- `brand.py`'s `LIGHT` and `DARK` take `ink` and `muted` as above, `membrane_fill` `#78736a` and `#8e8b82`, and
  `membrane_stroke` `#6d685f` and `#76736b`. `HEADER` stays.
- `brand.css`, light: `--md-default-bg-color` `#faf9f5`, `--md-default-fg-color` `#1a1917` and its `--light` `#5c5951`,
  `--md-code-bg-color` and `--np-surface` `#f3f1ec`, `--np-border` `#dcd7cc`, `--np-muted` `#5c5951`. Dark: `#101114`,
  `#eceae4`, `#a3a098`, `#181a1f`, `#2b2d34` and `#a3a098`, and the three translucent grounds of the same `#101114`. Each
  `--md-code-hl-*` that is under 4.5:1 on the built site takes the `--code-*` value of its kind. The header, the links
  and the badges stay violet.

**Item 12, the figures.** `style.py`, light and dark: `ink` `#1a1917`, `#eceae4`; `muted` `#5c5951`, `#a3a098`; `second`
`#736e65`, `#6e717a`; `scaffold` `#c8c3b8`, `#4c4e56`; `protein` `#cbc7bd`, `#464952`; `protein_edge` `#6d685f`, `#a3a098`;
`paper` `#ffffff`, `#101114`. `explainers.css`: `paper`, `solid` and `edge` as `paper`, `protein` and `second`; `box`
`#f7f5f0`, `#181a1f`. `accent`, `tint` and every ramp stay. Run `uv run docs/scripts/explainers.py fetch`, then
`uv run docs/scripts/figures.py`.

**Item 13, the pictures.** Each shows what its alternative text says, at 1440 × 900, light, violet, from
`nanopnp gui <project>` with a fresh `NANOPNP_CONFIG`. Molecular, Meso, Continuum and Physics use `pore.py`'s project with
the shipped ePNP-NS preset and one study; Study and Analysis `solved.py`'s; the Library `--state shared`; the route an
empty project with the example pore; the assistant `assisted.py`'s. The first build of `pore.py` takes about 12 minutes,
so it is a helper's `RUN`.

### Work items

**Part 1: the workbench.**

- [x] 1. The neutral tokens (D2, D7): `docs/design/tokens.css` with its comments' ratios, `DESIGN.md`, `map/words.ts`,
  `map/draw.ts`, `plot/axes.ts`, `revolved/view.ts`, `suites/molecular/read.py` and `digest.tpl.html`; the *before*
  shots; VER-159 (a), (c) and (d) for violet in the new `tests/tier1/gui/test_gui_theme_colours.py`; WB-27's row and
  VER-103 (x)'s clause, which says that a saved map takes the shipped light colours under any theme; the answers of
  `molecular/*`, `meso/*` and `project/*` recorded again. Done when that file, `test_gui_answers.py`, VER-106 (l) of
  `test_gui_molecular_side.py`, `web/tests/views/{map,plot,revolved,molecule}.test.ts`,
  `web/tests/suites/molecular.test.ts` and `web/tests/frame/route.test.ts` pass, and `design_md.py --check` does.
  **Executor:** main

  > **Outcome — the route dims by 10 %.** At 12 % the quiet text on a selection fell to 4.45:1 in the dark theme,
  > below VER-126 (l)'s 4.5:1 (`web/src/frame/frame.css`, `web/tests/frame/route.test.ts`).
- [x] 2. The accent setting (D3, D4, D5): `tokens.css` with its comments' ratios, `gui/web/{settings,theme}.py`,
  `gui/workbench/frame/{views,settings,shown}.py`, `state.ts` and `main.tsx`; the states `accent-amber` and `accent-held`
  in `frame.states.json`, each on a server of its own; VER-159 (a) and (d) for amber, and VER-126 (l)'s test under both
  accents; QR-16, VER-102 (e) and (x), WB-20 and a new WB row; *Colour themes* in `docs/guide/workbench.md`; every answer
  recorded again. Done when `test_gui_settings.py`, `test_gui_frame_side.py`, `test_gui_theme_colours.py`,
  `test_gui_answers.py`, `web/tests/frame/{settings,route}.test.ts` and `tests/gui/frame/test_gui_frame.py` pass.
  **Executor:** main
- [x] 3. Compaction checkpoint. **Executor:** main
- [x] 4. The fonts (D8): `web/vendor/fonts/`, `web/fonts.css`, `index.html`, `build.mjs`, `vitest.config.mjs`,
  `mount.ts`, `page.ts`, `main.tsx`, `.gitattributes`, the two font tokens and `DESIGN.md`;
  `src/nanopnp/THIRD-PARTY-LICENSES.md`; `"fonts"` in the CON-09 test of `tests/tier1/gui/test_gui_server.py`;
  VER-159 (e) in the new `web/tests/frame/fonts.test.ts`; §2.6's NOTE on the front end names the three. Done when
  `uv run just web` builds, `design_md.py --check` passes, and `test_gui_server.py`,
  `web/tests/frame/{fonts,layout,tools}.test.ts` and `web/tests/views/{plot,map}.test.ts` pass. **Executor:** main
- [x] 5. The type (D6): `frame.css`, `views/table/look.ts`, `plot.css`, `FormTable.tsx` and `platform/words.ts`; WB-21's
  row, *Look and feel* in `docs/design/workbench.md`, the sentence on fonts in `design_md.py` and `DESIGN.md`; one rule
  for every `::placeholder`, which `shoot.cjs:checkPage` measures, and REV-15.03-2 set to `fixed`. Done when
  `design_md.py --check`, `web/tests/frame/{form,layout,dialogs}.test.ts`, `web/tests/views/{table,plot}.test.ts` and
  `web/tests/suites/{study,analysis}.test.ts` pass. **Executor:** main

  > **Outcome — the heads are 14 px, and more takes each face.** The screen review found *charged-tube › Overview* cut at
  > `--text-lg`, so both head classes take `0.875rem`, at which it stands whole. A table's title takes the heads' serif,
  > and a count in the tree and a number in a column that also holds words take the monospace, because WB-21 names them.
- [x] 6. The surfaces, the tools and the glass (D6): `tokens.css`, `DESIGN.md`, `frame.css`, `host.css`,
  `assistant.css`, the style sheets of `web/plugins/`, `views/table/look.ts`, `views/chrome.ts` and
  `.claude/scripts/gui/shoot.cjs`; VER-159 (b); a new WB row. Done when `design_md.py --check`,
  `test_gui_theme_colours.py`, `web/tests/frame/{layout,stacking,route,dialogs}.test.ts`,
  `web/tests/views/{map,linked}.test.ts` and `tests/gui/frame/test_gui_tree.py` pass. **Executor:** main
- [x] 7. Compaction checkpoint. **Executor:** main
- [x] 8. The measures (D9): `render_workbench.py --kit <r> --states <file> --only k1,k2,cut --json` over the nine states
  files, the eight `.claude/scripts/gui/*.states.json` and `gallery/views.states.json`, each a `RUN`; each fault fixed
  where it stands; `records/design/audit/wp0.1299.json`. Done when it records K1, K2 and `cut` met in every state of
  the nine. **Executor:** main
- [x] 9. The round (D3, D6): `/np-gui render` and `publish` with the topic `warm-colours` and the cards above, handed back
  as `PUBLISH`. It is the stack's digest, so the ship publishes again only where a screen changed after it. Done when
  `records/design/warm-colours/round-1/` holds `picks.json` and `digest.json`, and the page is published. The build goes
  on without marks. **Executor:** main

  > **Outcome — round 1 is published.** It stands at <https://claude.ai/artifact/DnNq2DHARL7Tr5J3WbEch9>, with 4
  > *feel* and 9 *detail* cards, and held no marks when it was published on 2 January 2027.
- [x] 10. Close part 1 (D12); done when it lands and its pull request is open. **Executor:** main

**Part 2: the logo, the documentation and the pictures.**

- [x] 11. The logo and the site (D7): `brand.py` and the ten SVGs of `docs/assets/`, and `brand.css`. Done when
  `brand.py --check` and `uv run just docs` pass, and the built site's pages of a theme each were looked at.
  **Executor:** main

  > **Outcome — three more code colours were under 4.5:1.** On the built site in the light scheme, Material's keyword,
  > function, number and special colours measured 4.37:1 to 4.44:1 on `#f3f1ec`. The first three take `--code-keyword`,
  > `--code-name` and `--code-number`, and the special one, which marks an escape in a string, takes `--code-string`.
  > Every code text then measures 4.54:1 or more in the light scheme and 5.42:1 or more in the dark one, over 110 pages.
- [x] 12. The figures and the explainers (D7): `plot/style.py`, `explainers.css`, every figure of `docs/assets/figures/`,
  and the two tables of `docs/design/figures.md`. Done when `figures.py --check`, `tests/tier1/plot/test_style.py`,
  `tests/tier1/validation/test_explainer_figure.py` and `web/tests/explainers/` pass. **Executor:** main
- [x] 13. The guide's nine pictures. Done when each shows what its alternative text says, and `uv run just docs` passes.
  **Executor:** main

  > **Outcome — the pictures.** The four of ClyA come from the pore's project with its prepared model alone, renamed
  > `clya`, as the pictures before named it, with the shipped ePNP-NS preset and one study. Each is a PNG of 256 colours,
  > chosen so that the status marks and the colour bars keep their colours, which a median-cut palette lost. They were taken again from a build that holds the
  > fixes of part 1's review, and once more after the screen review, because each shows a pane's head.
  > The Mesh picture is zoomed to the pore's wall in the membrane, because in the whole map the edges hide the colour of
  > the protein, which its alternative texts name.
- [x] 14. The round's marks, with no `MARKS` hand-back, which would wait for the author. Where the helper's prompt
  carries the round's rows, because the author said that the marks are in, it takes `/np-gui collect` from its step 2:
  each *change* is built in this part or recorded as a review item, and a picture that it alters is taken again. Where
  it carries none, the item's Outcome says that no marks had arrived, and it closes. Done when the review's table is
  written or the Outcome says so. **Executor:** main

  > **Outcome — the marks arrived after the build.** The helper that built this item on 2 January 2027 was given none,
  > so nothing was collected or changed. The marks of round 2 arrived later that day, and the helper that shipped the
  > package collected them: [the review](../../design/reviews/2027-01-02-warm-colours.md). The one change is the light
  > warning under amber, now the olive.
- [x] 15. The records: `changelog.d/wp0.1299.md`, which tells a user with a theme of their own to copy a shipped one again
  for the warm colours; the ruling record's sidecar; the intake's status line; the glyphs that JetBrains Mono lacks, in
  `knowledge/07-software-stack/`. Done when `uv run pytest -m records` passes. **Executor:** main

### Verification

| Test | Tier | Identifiers | Oracle and tolerance | How it gets its object |
|---|---|---|---|---|
| `tests/tier1/gui/test_gui_theme_colours.py` | 1 | VER-159 (a) to (d); QR-16 | WCAG 2.2's formula at 4.5:1 and 3:1; OKLab and Machado et al. (2009) at 10 (D9) | `theme.shipped(accent)`, and the text of `theme.TOKENS` for the glass and the twin blocks |
| `web/tests/frame/fonts.test.ts` | component | VER-159 (e) | While the fonts' loading is held and the store's first reads are answered, the page shows no suite, mounts no view and is not ready; once let go, `document.fonts` holds a loaded face of each family, and each font file has the page's origin | `openPage`, started with `document.fonts.load` replaced (item 4) |
| `web/tests/views/map.test.ts` | component | VER-103 (x); WB-26 | The saved picture's corner is `#ffffff` in three cases: under the dark theme, under amber, and under a user's theme that sets every colour of the dark one. In the third, the margin of the axes also holds a pixel of the light ink, its channels under 200 together, as the test of today asserts | `mountView` with the recorded field; `state.setTheme` with a user's rule |
| `web/tests/views/plot.test.ts` | component | VER-103 (x) | The same for a saved plot, unchanged | As now |
| `web/tests/frame/settings.test.ts` | component | VER-102 (e); WB-37 | *Amber* sends one write; then the root's `--accent` is amber's, `theme` is emitted once, and a held setting shows its reason. With amber set, for a user's theme on a light and on a dark base (D4): one that sets `accent` leaves the root without `data-accent`, its computed `--accent` the theme's and its `--focus` the base's violet; one that sets `warn` alone keeps `data-accent="amber"`, its computed `--warn` the theme's and its `--accent` amber's | `openPage`, with the answers of the settings and of the chosen theme changed |
| `tests/tier1/gui/test_gui_frame_side.py` | 1 | VER-102 (x) | Under amber, a copy of each shipped theme holds amber's five colours; a write of `accent` is refused under a user's theme that sets it, and taken under one that does not. `chosen_theme` answers `accent` violet with the base's violet `focus`, `sel`, `accent-ink` and `warn` for a theme that holds `accent` alone, and amber with amber's for one that holds `bg` alone | The fixture `configured`, with a theme file written by hand |
| `tests/gui/frame/test_gui_frame.py` | browser | VER-102 (e) | The accent holds after a reload and stands in the user's file | `shared(servers, "empty")` |
| `tests/tier1/gui/test_gui_settings.py`, `test_gui_answers.py` | 1 | VER-78 (i), VER-122 | As now, with the new setting | As now |
| `web/tests/frame/route.test.ts` | component | VER-126 (l) | 4.5:1 and 3:1 under the dimming, with both accents | As now |
| `tests/tier1/gui/test_gui_server.py` | 1 | CON-09 | Each font's sha256 stands in its notice | `web/vendor/fonts/`, by the new parameter `"fonts"` |
| `web/tests/frame/form.test.ts` | component | WB-21 | `isNumber` on the fourteen texts of item 5, and the class of a drawn line of each kind | The function, and `openPage`'s form |
| `kit.cjs`'s K1, K2 and `cut` | measure | QR-16, WB-120 | No fault in any state, in both themes | The nine states files, `gallery/views.states.json` among them |
| `brand.py`, `figures.py`, `design_md.py --check` | docs | VER-45 | Byte or drawn equality with what is committed | As now |

### Out of scope

| What | Owner |
|---|---|
| The perspective switch, `np://` links, *Lab Card*, the run tape, floating widgets and panes over a full-window picture | The project round after v1.0, as the intake's §2 says |
| The split view of two variants | Phase 16's round |
| A badge of a run's class | WP12.06 |
| Soft studio light on a molecule | Phase 16's round (RUL-0.1299-2) |
| The speed-ups and the other items of the bundle | As the intake's §2 says |

Not wanted, so without an owner: a check of a user's own theme (AI1), a change of the themes that users have made, the
serif and the monospaced face in the documentation, and a setting for the old look.

### Open questions

None.
